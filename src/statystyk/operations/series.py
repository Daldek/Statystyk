"""Operations of the group ``series``: general statistics of a series.

The frequency analysis of annual maxima (``series frequency``), the Mann-Kendall trend
test with Sen's slope (``series trend``), the homogeneity tests (``series
homogeneity``), the harmonics of the annual cycle (``series harmonics``), the
seasonality of annual extremes (``series seasonality``), events beyond a threshold
(``series threshold-events``) and duration curves (``series duration-curve``). Every
operation loads its series from inline values or from a file
(:func:`statystyk.catalog.inputs.load_series`), drops missing values with a notice or
keeps them as gaps in the record, and composes the classes of the statistics modules;
their own warnings (short series, ...) become the notices of the returned
:class:`~szkarpawa.OperationOutput`. The functions are re-exported by
:mod:`statystyk.operations`.

Years are hydrological years (1 November - 31 October, named after the calendar year in
which they end, :mod:`statystyk._hydrological_year`). ``years`` choose the years of a
daily series (by default the whole record); a result that describes the period as a
whole carries the notice ``short_reference_period`` when it has fewer than 30 years with
values.

The annual maxima that ``series frequency`` and ``series homogeneity`` take from a daily
series, and the extremes of ``series seasonality``, are those of the hydrological years
that count: with a value on at least ``min_year_days`` days, and not cut by the ends of
the record (:func:`statystyk._hydrological_year.usable_years`, ADR-005). A calendar-year
export therefore loses its first and last hydrological year. The years left out, the
days of the years used and a more extreme value in a year left out are told in the
result and the notices.
"""

from __future__ import annotations

import math
import os
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, fields
from typing import Any, Literal

import numpy as np
from numpy.typing import NDArray
from szkarpawa import (
    CalculationError,
    InputDataError,
    InvalidParameterError,
    JsonResultMixin,
    Notice,
    OperationOutput,
    SzkarpawaError,
    capture_warnings,
    check_work,
    cite,
    year_bounds,
)

from statystyk._hydrological_year import (
    MIN_YEAR_DAYS,
    AnnualExtremes,
    YearDays,
    describe_years_left_out,
    hydrological_year,
)
from statystyk._types import EmpiricalFrequency
from statystyk.autocorrelation import serial_correlation
from statystyk.catalog.inputs import (
    Columns,
    Series,
    load_columns,
    load_half_years,
    load_series,
)
from statystyk.catalog.notices import notice
from statystyk.directions import (
    Convention,
    MeanVector,
    Rose,
    is_calm,
    mean_vector,
    rose,
    tens_in_sectors,
)
from statystyk.duration import (
    DEFAULT_PERCENTS,
    DurationCurve,
    duration_curve,
)
from statystyk.events import ThresholdEvents, threshold_events
from statystyk.extremes import (
    FIT_METHODS,
    FitMethod,
    FrequencyAnalysis,
    FrequencyAnalysisResult,
)
from statystyk.half_years import (
    HalfYearExtremes,
    HalfYearValues,
    annual_extremes_from_half_years,
)
from statystyk.harmonics import (
    MAX_HARMONICS,
    MIN_YEAR_VALUES,
    PERIOD_DAYS,
    AnnualCycle,
    annual_cycle,
)
from statystyk.homogeneity import (
    HomogeneityResult,
    homogeneity_tests,
    smallest_pettitt_p_value,
)
from statystyk.intervals import confidence_levels
from statystyk.joint import JointFrequency, joint_frequency
from statystyk.operations._analysis import (
    check_choice,
    check_open_unit_interval,
    dates_of,
    drop_missing,
    extremes_of_years,
    half_year_notices,
    load_valid_series,
    reference_period_notices,
    require_count,
    require_values,
    select_years,
    unnamed_time_notices,
)
from statystyk.operations._common import forbid_options
from statystyk.seasonality import (
    DatedExtreme,
    ExtremeSeasonality,
    dated_extremes,
    extreme_seasonality,
    half_year_extremes,
)
from statystyk.stationarity import MannKendallResult, mann_kendall_test

__all__ = [
    "DEFAULT_RETURN_PERIODS",
    "FrequencyResult",
    "HomogeneityAnalysis",
    "series_duration_curve",
    "series_frequency",
    "series_harmonics",
    "series_homogeneity",
    "series_joint_frequency",
    "series_mean_vector",
    "series_rose",
    "series_seasonality",
    "series_threshold_events",
    "series_trend",
]

DEFAULT_RETURN_PERIODS: tuple[float, ...] = (
    2.0,
    5.0,
    10.0,
    20.0,
    50.0,
    100.0,
    500.0,
    1000.0,
)
"""Return periods [years] used when none are given (the library default)."""

Distribution = Literal["all", "log_normal", "gev", "pearson3", "weibull"]

_DISTRIBUTIONS: tuple[str, ...] = ("all", "log_normal", "gev", "pearson3", "weibull")
_FIT_METHOD_CHOICES: tuple[str, ...] = (*FIT_METHODS, "all")
# Three parameters cannot be estimated from fewer than three annual values.
_MIN_ANNUAL_VALUES = 3
_MIN_TREND_VALUES = 3  # the Mann-Kendall test of the library needs 3 observations
_TREND_METHODS: tuple[str, ...] = ("mann_kendall",)  # series trend, option method
_NUMERIC_WARNINGS: tuple[type[Warning], ...] = (UserWarning, RuntimeWarning)
_DEFAULT_BIN_WIDTH = 10.0  # series duration-curve, bin_method "width"
_DEFAULT_BIN_COUNT = 40  # series duration-curve, bin_method "log"
# What a client of a server may ask for (szkarpawa.check_work)
_MAX_DAYS = 500_000  # series threshold-events: the longest daily series has 92,000
_MAX_BINS = 100_000  # series duration-curve: a bin of 0.01 cm for 10 m of levels
_MAX_CELLS = 100_000  # a table of 300 by 300 classes, or 277 classes in 360 sectors
_MAX_ANNUAL_VALUES = 5_000  # the 999 bootstrap samples of a fit are as long as it
_MAX_RETURN_PERIODS = 1_000  # each has a quantile in each of the 999 samples
_MAX_TREND_VALUES = 5_000  # the pairs of values grow with their square (ADR-0063)


# --- results --------------------------------------------------------------------------


@dataclass
class FrequencyResult(JsonResultMixin):
    """Flood frequency analysis of annual maxima.

    Attributes
    ----------
    n_years : int
        Number of annual maxima the distributions were fitted to.
    annual_maxima : list of float
        The sample: annual maxima in time order (derived from a daily series by
        hydrological year, from IMGW-PIB's half-years, or the values as
        given).
    hydrological_years : list of int or None
        Hydrological year of every annual maximum when they were derived from a daily
        series or the half-year file; ``None`` when the annual maxima were given
        directly.
    best_distribution : str
        ``distribution_name`` of the first entry of ``distributions`` (lowest AIC).
    distributions : list of FrequencyAnalysisResult
        Fitted distributions: parameters, quantiles for the return periods with the
        probability density at each [1/(m³/s)], goodness of fit (K-S,
        Anderson-Darling with the critical values of the fit from a parametric
        bootstrap for the L-moments, AIC) and the ``fit_method`` that gave them. One
        per distribution requested (all four for ``distribution="all"``), each by
        each of the four methods for ``fit_method="all"``; sorted by AIC (best first).
    empirical : EmpiricalFrequency
        Empirical frequency of the sample (Weibull plotting positions; values sorted
        descending, exceedance probabilities and return periods of exceedance).
    incomplete_years : list of int or None
        Hydrological years that were left out: of a daily series, because the record
        cuts them or fewer than ``min_year_days`` of their days have a value; of the
        half-year file, because one half-year has no maximum (empty when none was);
        ``None`` when the annual maxima were given directly.
    fit_method : str
        Method requested: ``"mle"``, ``"moments"``, ``"l_moments"``,
        ``"least_squares"`` or ``"all"`` (every item names its own).
    source : str
        Where the annual maxima come from: ``"daily"`` (a daily series),
        ``"half_years"`` (IMGW-PIB's half-year file) or ``"values"`` (given).
    years_with_missing_days : list of YearDays or None
        The years used of a daily series that have days without a value, with their
        days: such a maximum may be lower than the true one. ``None`` when the maxima
        do not come from a daily series.
    """

    n_years: int
    annual_maxima: list[float]
    hydrological_years: list[int] | None
    best_distribution: str
    distributions: list[FrequencyAnalysisResult]
    empirical: EmpiricalFrequency
    incomplete_years: list[int] | None = None
    fit_method: str = "l_moments"
    source: str = "values"
    years_with_missing_days: list[YearDays] | None = None


@dataclass
class HomogeneityAnalysis(HomogeneityResult):
    """Homogeneity tests of annual maxima, with where the maxima come from.

    The fields of :class:`~statystyk.homogeneity.HomogeneityResult` and:

    Attributes
    ----------
    source : str
        ``"daily"`` (the hydrological years of a daily series),
        ``"half_years"`` (IMGW-PIB's half-year file) or ``"values"`` (given).
    hydrological_years : list of int or None
        Hydrological year of every annual maximum when they were derived from a daily
        series or the half-year file; ``None`` for given values.
    incomplete_years : list of int or None
        Hydrological years that were left out, as of ``series frequency``.
    years_with_missing_days : list of YearDays or None
        The years used of a daily series that have days without a value, with their
        days; ``None`` when the maxima do not come from a daily series.
    """

    source: str = "values"
    hydrological_years: list[int] | None = None
    incomplete_years: list[int] | None = None
    years_with_missing_days: list[YearDays] | None = None


# --- helpers --------------------------------------------------------------------------


def _return_periods(return_periods_years: Sequence[float]) -> NDArray[np.float64]:
    """Return periods as an array; each must be a finite number above 1 year."""
    problem = {
        "option": "return_periods_years",
        "reason": "out_of_range",
        "value": str(return_periods_years),
    }
    try:
        periods = np.asarray(return_periods_years, dtype=np.float64)
    except (TypeError, ValueError):
        periods = np.array([np.nan])
    if (
        periods.ndim != 1
        or periods.size == 0
        or not np.all(np.isfinite(periods))
        or np.any(periods <= 1.0)
    ):
        raise InvalidParameterError(
            "Option 'return_periods_years': must be a non-empty list of finite "
            "numbers greater than 1",
            details=problem,
        )
    return periods


_YEAR_HINT = (
    "A hydrological year counts with a value on at least `min_year_days` days, unless "
    "the record begins or ends inside it; fill the gaps, provide a longer series or "
    "lower `min_year_days`."
)


def _require_years(
    extremes: AnnualExtremes,
    what: str,
    *,
    min_year_days: int,
    advice: str = "",
    minimum: int = _MIN_ANNUAL_VALUES,
) -> None:
    """Require ``minimum`` hydrological years that count (by default 3).

    Parameters
    ----------
    extremes : AnnualExtremes
        Annual extremes of the years of the series.
    what : str
        Name of the analysis for the message.
    min_year_days : int
        The least number of days with a value of a year that counts.
    advice : str, optional
        Sentence appended to the hint when years were skipped.
    minimum : int, optional
        Number of years required.

    Raises
    ------
    CalculationError
        If fewer are available (``details``: ``count``, ``minimum``, ``min_year_days``
        and, when years were left out, ``incomplete_years``).
    """
    count = len(extremes.years)
    if count >= minimum:
        return
    message = (
        f"{what} needs at least {minimum} hydrological years with annual values, got "
        f"{count}"
    )
    details: dict[str, Any] = {
        "count": count,
        "minimum": minimum,
        "min_year_days": min_year_days,
    }
    hint = "Provide a longer series."
    if extremes.left_out:
        message += f"; years left out: {describe_years_left_out(extremes)}"
        details["incomplete_years"] = extremes.incomplete_years
        hint = _YEAR_HINT
        if advice:
            hint = f"{hint} {advice}"
    raise CalculationError(message, details=details, hint=hint)


def _fit(what: str, fit: Callable[[], Any]) -> Any:
    """Run a fit; a numerical failure is a ``CalculationError``.

    Szkarpawa's errors pass unchanged (``InvalidParameterError`` is also a
    ``ValueError``, which would otherwise be reported as a numerical failure).
    """
    try:
        return fit()
    except SzkarpawaError:
        raise
    except (ArithmeticError, ValueError, RuntimeError) as exc:
        raise CalculationError(
            f"Fitting {what} failed: {exc}",
            details={"fit": what},
            hint="Check the series for constant or implausible values.",
        ) from exc


# --- half-years and periods -----------------------------------------------------------

_PARAMETERS: tuple[str, ...] = ("Q", "H", "T")


def _half_years_of_period(
    half_year_file: str | os.PathLike[str] | None,
    half_years: Sequence[Mapping[str, Any]] | None,
    parameter: str,
    first_year: int | None,
    last_year: int | None,
    **daily: object,
) -> HalfYearValues:
    """IMGW-PIB's half-year values of the period, of ``half_year_file`` or inline.

    ``half_years`` are the records of a JSON ``half_year_file``, read the same way
    (:func:`statystyk.catalog.inputs.load_half_years`). ``daily`` holds the options of
    a daily series, which the half-years exclude.
    """
    option = "half_year_file" if half_year_file is not None else "half_years"
    given = [name for name, value in daily.items() if value is not None]
    if given:
        raise InvalidParameterError(
            f"Give either a daily series or {option!r}, not both",
            details={"option": option, "reason": "conflict", "given": given},
            hint=f"Remove the options of the daily series or {option}.",
        )
    whole = load_half_years(half_year_file, parameter, records=half_years)
    half = whole.select(first_year, last_year)

    def known(values: HalfYearValues) -> NDArray[np.bool_]:
        parts = (values.winter, values.summer)
        found = np.isfinite(values.annual_mean)
        for part in parts:
            found |= np.isfinite(part.min) | np.isfinite(part.mean)
            found |= np.isfinite(part.max)
        return found

    if not known(half).any():
        present = whole.years[known(whole)]
        raise CalculationError(
            f"The half-years ({option}) have no value of {parameter} in the "
            f"hydrological years {first_year} to {last_year}",
            details={
                "reason": "no_values_in_period",
                "first_year": first_year,
                "last_year": last_year,
                "available": (
                    [int(present.min()), int(present.max())] if present.size else None
                ),
            },
            hint="Choose another parameter or years that the half-years cover.",
        )
    return half


# The variables of the frequency commands' half-year file.
_FREQUENCY_PARAMETERS: tuple[str, ...] = ("Q", "H")


def _half_year_extremes(
    half_year_file: str | os.PathLike[str] | None,
    half_years: Sequence[Mapping[str, Any]] | None,
    parameter: str,
    first_year: int | None,
    last_year: int | None,
    kind: Literal["max", "min"],
    **daily: object,
) -> HalfYearExtremes:
    """Annual extremes of the years of the period with both half-year values.

    ``daily`` holds the options of a daily series, which the half-years exclude.
    """
    half = _half_years_of_period(
        half_year_file, half_years, parameter, first_year, last_year, **daily
    )
    return annual_extremes_from_half_years(half, kind)


def _refuse_period_of_values(**period: object) -> None:
    """Refuse a period for values without dates: they have no hydrological years.

    Raises
    ------
    InvalidParameterError
        If one of the options of the ``period`` is given (``details.reason``
        ``not_applicable``).
    """
    for name, value in period.items():
        if value is not None:
            raise InvalidParameterError(
                f"Option {name!r} chooses the hydrological years of a daily series or "
                "of 'half_year_file'; values without dates have none",
                details={"option": name, "reason": "not_applicable"},
                hint=(
                    "Give the values of the years you want, or a daily series with "
                    "dates."
                ),
            )


def _refuse_annual_minima(series: Series) -> None:
    """Refuse annual values that their file calls minima, where maxima are fitted."""
    if series.statistic == "min":
        raise InputDataError(
            f"{series.source}: the series holds annual minima (statistic 'min'); this "
            "command fits annual maxima",
            details={"path": series.source, "reason": "annual_minima"},
            hint="Hand off the annual maxima; low flows: 'hydrolog stats low-flow'.",
        )


# --- flood frequency ------------------------------------------------------------------


def series_frequency(
    *,
    values: Sequence[float] | None = None,
    dates: Sequence[str] | None = None,
    input_file: str | os.PathLike[str] | None = None,
    value_column: str | None = None,
    date_column: str | None = None,
    half_year_file: str | os.PathLike[str] | None = None,
    half_years: Sequence[Mapping[str, Any]] | None = None,
    parameter: Literal["Q", "H"] = "Q",
    distribution: Distribution = "all",
    return_periods_years: Sequence[float] = DEFAULT_RETURN_PERIODS,
    fit_method: FitMethod | Literal["all"] = "l_moments",
    years: str | None = None,
    min_year_days: int = MIN_YEAR_DAYS,
    confidence_level: float | Sequence[float] = 0.95,
    attribution: list[str] | None = None,
) -> OperationOutput:
    """Flood frequency analysis (``series frequency``).

    Fits the log-normal, GEV, Pearson type III and Weibull distributions to the annual
    maxima and estimates the quantiles of the given return periods
    (:class:`statystyk.extremes.FrequencyAnalysis`). The series is the annual
    maxima themselves (no dates), a daily series with dates, from which the annual
    maxima of the hydrological years that count (``min_year_days``) are taken first, or
    IMGW-PIB's half-year characteristics, whose annual maximum is the larger of the
    winter and summer maxima of a year with both
    (:func:`statystyk.half_years.annual_extremes_from_half_years`).

    Parameters
    ----------
    values : sequence of float, optional
        Inline series: annual maxima, or daily values when ``dates`` is given.
    dates : sequence of str, optional
        ISO dates of daily ``values``; omit when ``values`` are annual maxima.
    input_file : str or os.PathLike, optional
        CSV or JSON file with the series (instead of ``values``).
    value_column : str, optional
        Column of ``input_file`` with the values.
    date_column : str, optional
        Column of ``input_file`` with the dates; omit for annual maxima.
    half_year_file : str or os.PathLike, optional
        Obserwator's export of IMGW-PIB's half-year characteristics
        (``pl.imgw.hydro_semiannual``), instead of the other series options.
    half_years : sequence of Mapping, optional
        The records of a JSON ``half_year_file`` inline, instead of it.
    parameter : {"Q", "H"}, optional
        The variable of the half-years (their columns), by default ``"Q"``.
    distribution : {"all", "log_normal", "gev", "pearson3", "weibull"}, optional
        Distribution to fit; ``"all"`` fits the four, by default ``"all"``. The fits
        are sorted by AIC.
    return_periods_years : sequence of float, optional
        Return periods [years], each greater than 1, by default
        ``DEFAULT_RETURN_PERIODS``.
    fit_method : {"mle", "moments", "l_moments", "least_squares", "all"}, optional
        Method that estimates the parameters (ADR-0021), by default ``"l_moments"``;
        ``"all"`` fits each distribution by each of the four methods.
    years : str, optional
        The hydrological years of a daily series or of ``half_year_file``
        (``"1991-2020"``, ``"1991-"``, ``"2024"``), by default those of the record; not
        for annual maxima without dates.
    min_year_days : int, optional
        The least number of days with a value of a hydrological year of a daily series
        that has an annual value, 1 to 366, by default 300, which is wider than the
        limits in use (ADR-005); 366 asks for every day, so that each maximum is known
        to be the highest of its year (KZGW, 2017). A year that the record begins or
        ends inside has none.
    confidence_level : float or sequence of float, optional
        Confidence level of the intervals of the quantiles, in (0, 1), or a list of
        distinct levels, by default 0.95.
    attribution : list of str, optional
        Lines of the providers of the series (ADR-0028), e.g. those of the hand-off
        it came from; the envelope carries them, with those of ``input_file`` or
        ``half_year_file``.

    Returns
    -------
    OperationOutput
        ``result`` is a :class:`FrequencyResult`; each fit carries
        ``intervals``, one per level in the order asked (bootstrap for L-moments,
        delta method for maximum likelihood). The notices report removed
        missing values, years left out or used with missing days
        (``record_cuts_years``, ``short_years_left_out``,
        ``years_with_one_half_left_out``, ``years_with_missing_days``),
        a left-out year with a higher maximum than every year used
        (``extreme_left_out``) and the
        warnings of the fit: a sample of fewer than 10 years (``small_sample``) or of
        fewer than the 30 years of the KZGW 2017 methodology (``short_record``), a
        K-S test that is not valid for fitted parameters (``ks_test_approximate``), a
        combination of a distribution and a method that gives it no parameters (also
        maximum likelihood whose likelihood has no maximum), left out when several
        are fitted (``distribution_left_out``), and annual maxima without density
        under a fitted distribution, whose AIC is then null (``outside_support``),
        critical values of A² that accept no fit (``ad_critical_values_inflated``),
        maximum-likelihood intervals too narrow for a short sample
        (``narrow_intervals``) and intervals or bounds that are not computed
        (``interval_not_computed``:
        moments and least squares, a nonregular fit, failed refits, a bound of a
        discharge below 0).

    Raises
    ------
    InvalidParameterError
        If the series options are inconsistent, ``distribution``, ``fit_method`` or
        ``parameter`` is not allowed, a return period is not greater than 1,
        ``years`` are not one period, a period is given for values
        without dates, or ``confidence_level`` is not a level in (0, 1) or a list
        of distinct levels (``details.reason`` ``wrong_type``, ``empty``,
        ``out_of_range``, ``duplicate_level``).
    NotFoundError, InputDataError
        If a file does not exist or cannot be read.
    CalculationError
        If fewer than 3 annual maxima are available, the period has no value, a fit
        fails numerically, or ``fit_method`` gives no parameters of the distribution
        requested (of none of the four for ``"all"``).
    """
    cite(attribution)
    first_year, last_year = year_bounds(years)
    check_choice("distribution", distribution, _DISTRIBUTIONS)
    check_choice("fit_method", fit_method, _FIT_METHOD_CHOICES)
    check_choice("parameter", parameter, _FREQUENCY_PARAMETERS)
    periods = _return_periods(return_periods_years)
    check_work(
        "return_periods_years", len(periods), _MAX_RETURN_PERIODS, "return periods"
    )
    levels = confidence_levels(confidence_level)
    notices: list[Notice] = []
    hydrological_years: list[int] | None = None
    incomplete_years: list[int] | None = None
    year_days: list[YearDays] | None = None
    source = "values"
    if half_year_file is not None or half_years is not None:
        half = _half_year_extremes(
            half_year_file,
            half_years,
            parameter,
            first_year,
            last_year,
            "max",
            values=values,
            dates=dates,
            input_file=input_file,
            value_column=value_column,
            date_column=date_column,
        )
        maxima = half.values
        require_count(
            len(maxima),
            _MIN_ANNUAL_VALUES,
            "Flood frequency analysis",
            unit="annual maxima",
        )
        hydrological_years = [int(year) for year in half.years]
        incomplete_years = half.incomplete_years
        notices = half_year_notices(half.left_out, half.values, "max")
        source = "half_years"
    else:
        series, notices = load_valid_series(
            values=values,
            dates=dates,
            input_file=input_file,
            value_column=value_column,
            date_column=date_column,
        )
        if series.dates is None:
            _refuse_period_of_values(years=years)
            _refuse_annual_minima(series)
            # the order of the maxima changes no fit
            notices.extend(
                item
                for item in unnamed_time_notices(series, annual=True)
                if item.code == "several_values_a_year"
            )
            maxima = series.values
            require_count(
                len(maxima),
                _MIN_ANNUAL_VALUES,
                "Flood frequency analysis",
                unit="annual maxima",
            )
            check_work("values", len(maxima), _MAX_ANNUAL_VALUES, "annual maxima")
        else:
            extremes, year_notices = extremes_of_years(
                series,
                select_years(series, first_year, last_year),
                "max",
                min_year_days,
            )
            _require_years(
                extremes,
                "Flood frequency analysis",
                min_year_days=min_year_days,
                advice="Annual maxima that are already extracted go without dates.",
            )
            maxima = extremes.values
            hydrological_years = [int(year) for year in extremes.years]
            incomplete_years = extremes.incomplete_years
            year_days = list(extremes.with_missing_days)
            notices.extend(year_notices)
            source = "daily"
    with capture_warnings(_NUMERIC_WARNINGS) as numeric:
        analysis = FrequencyAnalysis(
            maxima,
            periods,
            confidence_level=levels,
            # a stage (H of the half-years) may be below 0, a discharge may not
            discharge=not (source == "half_years" and parameter == "H"),
        )
        fitted: list[FrequencyAnalysisResult] = list(
            _fit(
                "the four flood frequency distributions"
                if distribution == "all"
                else f"the {distribution} distribution",
                lambda: analysis.fit_all(
                    fit_method=fit_method, distribution=distribution
                ),
            ).values()
        )
        empirical = analysis.empirical_frequency()
    result = FrequencyResult(
        n_years=len(maxima),
        annual_maxima=[float(value) for value in maxima],
        hydrological_years=hydrological_years,
        best_distribution=fitted[0].distribution_name,
        distributions=fitted,
        empirical=empirical,
        incomplete_years=incomplete_years,
        fit_method=fit_method,
        source=source,
        years_with_missing_days=year_days,
    )
    return OperationOutput(result, [*notices, *numeric])


def _check_percent(option: str, value: float) -> float:
    """Require a percentage in the open interval (0, 100)."""
    if not (math.isfinite(value) and 0.0 < value < 100.0):
        raise InvalidParameterError(
            f"Option {option!r}: must be a percentage in the open interval (0, 100), "
            f"got {value!r}",
            details={"option": option, "reason": "out_of_range", "value": str(value)},
        )
    return float(value)


def _check_days(min_duration_days: int, max_gap_days: int) -> None:
    """Require ``min_duration_days`` >= 1 and ``max_gap_days`` >= 0."""
    for option, value, minimum in (
        ("min_duration_days", min_duration_days, 1),
        ("max_gap_days", max_gap_days, 0),
    ):
        if value < minimum:
            raise InvalidParameterError(
                f"Option {option!r}: must be at least {minimum}, got {value}",
                details={
                    "option": option,
                    "reason": "out_of_range",
                    "minimum": minimum,
                    "value": str(value),
                },
            )


# --- events beyond a threshold, duration curves ---------------------------------------


def series_threshold_events(
    *,
    values: Sequence[float] | None = None,
    dates: Sequence[str] | None = None,
    input_file: str | os.PathLike[str] | None = None,
    value_column: str | None = None,
    date_column: str | None = None,
    threshold: float,
    direction: Literal["above", "below"] = "above",
    min_duration_days: int = 1,
    max_gap_days: int = 0,
    years: str | None = None,
    attribution: list[str] | None = None,
) -> OperationOutput:
    """Events and days beyond a threshold (``series threshold-events``).

    Lays the daily series on its calendar and finds the runs of days with a value at
    or above ``threshold`` (``direction="above"``) or below it (``"below"``): start,
    end, duration and peak of each, and the days beyond the threshold in each
    hydrological year (:func:`statystyk.events.threshold_events`; the threshold
    level method, Tallaksen and van Lanen, 2004). A day without a value ends a run
    unless ``max_gap_days`` bridges it.

    Parameters
    ----------
    values : sequence of float, optional
        Inline daily values in time order; needs ``dates``.
    dates : sequence of str, optional
        ISO dates ``YYYY-MM-DD``, strictly increasing, one per value.
    input_file : str or os.PathLike, optional
        CSV or JSON file with the series (instead of ``values`` and ``dates``).
    value_column : str, optional
        Column of ``input_file`` with the values.
    date_column : str, optional
        Column of ``input_file`` with the dates.
    threshold : float
        The threshold, in the unit of the series.
    direction : {"above", "below"}, optional
        Days at or above the threshold (default) or below it.
    min_duration_days : int, optional
        Shortest event reported [days], at least 1, by default 1.
    max_gap_days : int, optional
        Events parted by fewer days merge, at least 0, by default 0.
    years : str, optional
        The hydrological years of the period, ``"1991-2020"``, ``"1991-"``, ``"-2020"``
        or ``"2024"``, by default those of the record.
    attribution : list of str, optional
        Lines of the providers of the series (ADR-0028); the envelope carries them,
        with those of ``input_file``.

    Returns
    -------
    OperationOutput
        ``result`` is a :class:`~statystyk.events.ThresholdEvents`.

    Raises
    ------
    InvalidParameterError
        If the series options are inconsistent, ``threshold`` is not finite,
        ``direction`` is not allowed, ``min_duration_days`` is below 1,
        ``max_gap_days`` below 0 or ``years`` that are not one period.
    NotFoundError, InputDataError
        If the file does not exist or cannot be read.
    CalculationError
        If every value is missing or the period has no value.
    """
    cite(attribution)
    first_year, last_year = year_bounds(years)
    check_choice("direction", direction, ("above", "below"))
    if not math.isfinite(threshold):
        raise InvalidParameterError(
            f"Option 'threshold': must be a finite number, got {threshold!r}",
            details={
                "option": "threshold",
                "reason": "wrong_type",
                "value": str(threshold),
            },
        )
    _check_days(min_duration_days, max_gap_days)
    series = require_values(
        load_series(
            values=values,
            dates=dates,
            input_file=input_file,
            value_column=value_column,
            date_column=date_column,
            require_dates=True,
        )
    )
    series = select_years(series, first_year, last_year)
    days = dates_of(series)
    if days.size:
        span = int((days[-1] - days[0]) // np.timedelta64(1, "D")) + 1
        check_work("dates", span, _MAX_DAYS, "days from the first to the last")
    result: ThresholdEvents = threshold_events(
        series.values,
        days,
        threshold=threshold,
        direction=direction,
        min_duration_days=min_duration_days,
        max_gap_days=max_gap_days,
    )
    return OperationOutput(result)


def series_duration_curve(
    *,
    values: Sequence[float] | None = None,
    dates: Sequence[str] | None = None,
    input_file: str | os.PathLike[str] | None = None,
    value_column: str | None = None,
    date_column: str | None = None,
    years: str | None = None,
    month: int | None = None,
    exceedances_percent: Sequence[float] = DEFAULT_PERCENTS,
    bin_method: Literal["width", "log"] = "width",
    bin_width: float | None = None,
    bin_count: int | None = None,
    confidence_level: float | Sequence[float] = 0.95,
    attribution: list[str] | None = None,
) -> OperationOutput:
    """Duration curve with class frequencies (``series duration-curve``).

    The value equalled or exceeded on p % of the days of the period (or of one
    calendar month of it), from the Weibull plotting positions m / (n + 1) of the
    values ranked from the highest, interpolated between ranks, and the days of each
    class of values from the highest down with the cumulative days including higher
    and lower and their split by hydrological month
    (:func:`statystyk.duration.duration_curve`).

    Parameters
    ----------
    values : sequence of float, optional
        Inline daily values in time order; needs ``dates``.
    dates : sequence of str, optional
        ISO dates ``YYYY-MM-DD``, strictly increasing, one per value.
    input_file : str or os.PathLike, optional
        CSV or JSON file with the series (instead of ``values`` and ``dates``).
    value_column : str, optional
        Column of ``input_file`` with the values.
    date_column : str, optional
        Column of ``input_file`` with the dates.
    years : str, optional
        The hydrological years of the period, ``"1991-2020"``, ``"1991-"``, ``"-2020"``
        or ``"2024"``, by default those of the record.
    month : int, optional
        Only the days of this calendar month (1-12).
    exceedances_percent : sequence of float, optional
        Exceedance percentages of the table [%], each in (0, 100), by default 1, 5,
        10, 30, 50, 70, 90, 95, 99.
    bin_method : {"width", "log"}, optional
        Classes of equal width (default) or logarithmic classes.
    bin_width : float, optional
        Only for ``bin_method`` ``"width"``: the width of the classes in the unit of
        the series, positive, by default 10.
    bin_count : int, optional
        Only for ``bin_method`` ``"log"``: the number of logarithmic classes, at
        least 2, by default 40.
    confidence_level : float or sequence of float, optional
        Confidence level of the intervals of the median annual curve, in (0, 1), or a
        list of distinct levels, by default 0.95.
    attribution : list of str, optional
        Lines of the providers of the series (ADR-0028); the envelope carries them,
        with those of ``input_file``.

    Returns
    -------
    OperationOutput
        ``result`` is a :class:`~statystyk.duration.DurationCurve` with the median
        annual curve ``annual_median_values`` and its ``intervals``, one per level in
        the order asked (order statistics), both aligned with
        ``curve_exceedances_percent``; the notices report removed missing values, a
        period shorter than 30 years (``short_reference_period``) and intervals that
        are not computed (``interval_not_computed``).

    Raises
    ------
    InvalidParameterError
        If the series options are inconsistent, an option is out of its range,
        ``bin_width`` (``bin_count``) is given for logarithmic (equal-width) classes
        (``details.reason`` ``not_applicable``), or ``confidence_level`` is not a
        level in (0, 1) or a list of distinct levels (``details.reason`` ``wrong_type``,
        ``empty``, ``out_of_range``, ``duplicate_level``).
    NotFoundError, InputDataError
        If the file does not exist or cannot be read.
    CalculationError
        If every value is missing or the period (its ``month``) has no value.
    """
    cite(attribution)
    first_year, last_year = year_bounds(years)
    check_choice("bin_method", bin_method, ("width", "log"))
    for percent in exceedances_percent:
        _check_percent("exceedances_percent", percent)
    levels = confidence_levels(confidence_level)
    if len(exceedances_percent) == 0:
        raise InvalidParameterError(
            "Option 'exceedances_percent': must not be an empty list",
            details={"option": "exceedances_percent", "reason": "empty"},
        )
    if bin_method == "width":
        forbid_options({"bin_count": bin_count}, context="bin_method is 'width'")
        bin_count = _DEFAULT_BIN_COUNT
        bin_width = _DEFAULT_BIN_WIDTH if bin_width is None else bin_width
    else:
        forbid_options({"bin_width": bin_width}, context="bin_method is 'log'")
        bin_width = _DEFAULT_BIN_WIDTH
        bin_count = _DEFAULT_BIN_COUNT if bin_count is None else bin_count
    if not (math.isfinite(bin_width) and bin_width > 0):
        raise InvalidParameterError(
            f"Option 'bin_width': must be a positive number, got {bin_width!r}",
            details={
                "option": "bin_width",
                "reason": "out_of_range",
                "value": str(bin_width),
            },
        )
    if bin_count < 2:
        raise InvalidParameterError(
            f"Option 'bin_count': must be at least 2, got {bin_count}",
            details={"option": "bin_count", "reason": "out_of_range", "minimum": 2},
        )
    if month is not None and not 1 <= month <= 12:
        raise InvalidParameterError(
            f"Option 'month': must be a month 1 to 12, got {month}",
            details={"option": "month", "reason": "out_of_range", "value": str(month)},
        )
    series, notices = load_valid_series(
        values=values,
        dates=dates,
        input_file=input_file,
        value_column=value_column,
        date_column=date_column,
        require_dates=True,
    )
    series = select_years(series, first_year, last_year)
    dates_array = dates_of(series)
    if month is not None:
        months = dates_array.astype("datetime64[M]").astype(np.int64) % 12 + 1
        if not (months == month).any():
            raise CalculationError(
                f"No value in month {month} of the period",
                details={"reason": "no_values_in_month", "month": month},
                hint="Choose another month or a longer period.",
            )
    if bin_method == "width":
        span = float(np.max(series.values) - np.min(series.values))
        bins = min(span / bin_width, 1e18)
        check_work("bin_width", math.ceil(bins), _MAX_BINS, "classes")
    else:
        check_work("bin_count", bin_count, _MAX_BINS, "classes")
    with capture_warnings() as computed:
        result: DurationCurve = duration_curve(
            series.values,
            dates_array,
            month=month,
            exceedances_percent=exceedances_percent,
            bin_method=bin_method,
            bin_width=bin_width,
            bin_count=bin_count,
            confidence_level=levels,
        )
    notices.extend(computed)
    notices.extend(
        reference_period_notices(
            result.period_years, result.first_year, result.last_year
        )
    )
    return OperationOutput(result, notices)


# --- seasonality, harmonics -----------------------------------------------------------


def _harmonic_years_left_out(
    series: Series, kept: Sequence[int], harmonics: int
) -> list[Notice]:
    """Return the notices of the years with a value that have no fit of their own.

    A year with fewer than :data:`MIN_YEAR_VALUES` days with a value is short
    (``short_years_left_out``); one with as many that the fit refuses, its values all
    equal or a gap of ``PERIOD_DAYS / (2 harmonics)`` days or more, has none
    (``years_without_fit``).
    """
    present, counts = np.unique(
        hydrological_year(dates_of(series)[~np.isnan(series.values)]),
        return_counts=True,
    )
    left_out = [
        (int(year), int(count))
        for year, count in zip(present.tolist(), counts.tolist(), strict=True)
        if year not in kept
    ]
    short = [year for year, count in left_out if count < MIN_YEAR_VALUES]
    refused = [year for year, count in left_out if count >= MIN_YEAR_VALUES]
    notices: list[Notice] = []
    if short:
        notices.append(
            notice(
                "short_years_left_out",
                count=len(short),
                minimum=MIN_YEAR_VALUES,
                years=short,
            )
        )
    if refused:
        notices.append(
            notice(
                "years_without_fit",
                count=len(refused),
                harmonics=harmonics,
                max_gap_days=PERIOD_DAYS / (2 * harmonics),
                years=refused,
            )
        )
    return notices


def series_seasonality(
    *,
    values: Sequence[float] | None = None,
    dates: Sequence[str] | None = None,
    input_file: str | os.PathLike[str] | None = None,
    value_column: str | None = None,
    date_column: str | None = None,
    half_year_file: str | os.PathLike[str] | None = None,
    half_years: Sequence[Mapping[str, Any]] | None = None,
    parameter: Literal["Q", "H", "T"] = "Q",
    statistic: Literal["max", "min"] = "max",
    years: str | None = None,
    min_year_days: int = MIN_YEAR_DAYS,
    attribution: list[str] | None = None,
) -> OperationOutput:
    """Seasonality of the annual maxima or minima (``series seasonality``).

    The dates of the annual extremes as angles on the year: their mean date and
    concentration (Bayliss and Jones, 1993; Burn, 1997) and their shares in the
    winter (XI-IV) and the summer (V-X) half-year
    (:func:`statystyk.seasonality.extreme_seasonality`). The extremes are those of the
    hydrological years of a daily series that count (``min_year_days``), or
    IMGW-PIB's: the larger of the half-year maxima, the smaller of the minima
    (:func:`statystyk.seasonality.half_year_extremes`).

    Parameters
    ----------
    values : sequence of float, optional
        Inline daily values in time order; needs ``dates``.
    dates : sequence of str, optional
        ISO dates ``YYYY-MM-DD``, strictly increasing, one per value.
    input_file : str or os.PathLike, optional
        CSV or JSON file with the series (instead of ``values`` and ``dates``).
    value_column : str, optional
        Column of ``input_file`` with the values.
    date_column : str, optional
        Column of ``input_file`` with the dates.
    half_year_file : str or os.PathLike, optional
        Obserwator's export of IMGW-PIB's half-year characteristics
        (``pl.imgw.hydro_semiannual``), instead of a daily series.
    half_years : sequence of Mapping, optional
        The records of a JSON ``half_year_file`` inline, instead of it.
    parameter : {"Q", "H", "T"}, optional
        The variable, by default ``"Q"``; it picks the columns of the half-years.
    statistic : {"max", "min"}, optional
        The annual maxima (default) or minima.
    years : str, optional
        The hydrological years of the period, ``"1991-2020"``, ``"1991-"``, ``"-2020"``
        or ``"2024"``, by default those of the record.
    min_year_days : int, optional
        The least number of days with a value of a hydrological year of a daily series
        that has an annual value, 1 to 366, by default 300, which is wider than the
        limits in use (ADR-005); 366 asks for every day, so that each maximum is known
        to be the highest of its year (KZGW, 2017). A year that the record begins or
        ends inside has none.
    attribution : list of str, optional
        Lines of the providers of the series (ADR-0028); the envelope carries them,
        with those of ``input_file`` or ``half_year_file``.

    Returns
    -------
    OperationOutput
        ``result`` is a :class:`~statystyk.seasonality.ExtremeSeasonality`; the notices
        report removed missing values, years left out or used with missing days
        (``record_cuts_years``, ``short_years_left_out``,
        ``years_with_one_half_left_out``, ``years_with_missing_days``),
        a left-out year with a more extreme value (``extreme_left_out``), extremes
        without a date (``undated_extremes``) and a period shorter than 30 years
        (``short_reference_period``).

    Raises
    ------
    InvalidParameterError
        If the series options are inconsistent (a daily series with
        ``half_year_file`` or ``half_years``), an option is not allowed or
        ``years`` are not one period.
    NotFoundError, InputDataError
        If a file does not exist or cannot be read.
    CalculationError
        If every value is missing, the period has no value or no dated annual
        extreme (``details.reason`` ``no_complete_years``, ``no_dated_extremes``).
    """
    cite(attribution)
    first_year, last_year = year_bounds(years)
    check_choice("parameter", parameter, _PARAMETERS)
    check_choice("statistic", statistic, ("max", "min"))
    notices: list[Notice]
    extremes: list[DatedExtreme]
    left_out: list[int] | None = None
    year_days: list[YearDays] | None = None
    if half_year_file is not None or half_years is not None:
        half = _half_years_of_period(
            half_year_file,
            half_years,
            parameter,
            first_year,
            last_year,
            values=values,
            dates=dates,
            input_file=input_file,
            value_column=value_column,
            date_column=date_column,
        )
        extremes, undated = half_year_extremes(half, statistic)
        notices = half_year_notices(
            annual_extremes_from_half_years(half, statistic).left_out,
            np.array([item.value for item in extremes]),
            statistic,
        )
        if undated:
            notices.append(
                notice("undated_extremes", count=len(undated), years=undated)
            )
        if not extremes:
            raise CalculationError(
                f"The half-years have no dated annual {statistic}imum of "
                f"{parameter} in the period",
                details={
                    "reason": "no_dated_extremes",
                    "first_year": first_year,
                    "last_year": last_year,
                },
                hint=(
                    f"An annual {statistic}imum needs both half-years and the date "
                    f"column {parameter}_{statistic}_start."
                ),
            )
        source = "half_years"
    else:
        series, notices = load_valid_series(
            values=values,
            dates=dates,
            input_file=input_file,
            value_column=value_column,
            date_column=date_column,
            require_dates=True,
        )
        annual, year_notices = extremes_of_years(
            series,
            select_years(series, first_year, last_year),
            statistic,
            min_year_days,
        )
        notices.extend(year_notices)
        extremes = dated_extremes(annual)
        left_out = annual.incomplete_years
        year_days = list(annual.with_missing_days)
        if not extremes:
            raise CalculationError(
                "The period has no hydrological year with annual values: "
                f"{describe_years_left_out(annual)}",
                details={
                    "reason": "no_complete_years",
                    "incomplete_years": annual.incomplete_years,
                    "min_year_days": min_year_days,
                },
                hint=_YEAR_HINT,
            )
        source = "daily"
    result: ExtremeSeasonality = extreme_seasonality(
        extremes, statistic=statistic, parameter=parameter, source=source
    )
    result.incomplete_years = left_out
    result.years_with_missing_days = year_days
    notices.extend(
        reference_period_notices(
            result.period_years, result.first_year, result.last_year
        )
    )
    return OperationOutput(result, notices)


def series_harmonics(
    *,
    values: Sequence[float] | None = None,
    dates: Sequence[str] | None = None,
    input_file: str | os.PathLike[str] | None = None,
    value_column: str | None = None,
    date_column: str | None = None,
    harmonics: int = 2,
    years: str | None = None,
    attribution: list[str] | None = None,
) -> OperationOutput:
    """Harmonics of the annual cycle of a daily series (``series harmonics``).

    Least squares fit of the mean and ``harmonics`` harmonics of the year (period
    365.25 days) on the day of the hydrological year, over the whole period (the mean
    annual cycle) and in each hydrological year with at least 300 days with a value
    (:func:`statystyk.harmonics.annual_cycle`). Any daily variable: water or air
    temperature, discharge, stage.

    Parameters
    ----------
    values : sequence of float, optional
        Inline daily values in time order; needs ``dates``.
    dates : sequence of str, optional
        ISO dates ``YYYY-MM-DD``, strictly increasing, one per value.
    input_file : str or os.PathLike, optional
        CSV or JSON file with the series (instead of ``values`` and ``dates``).
    value_column : str, optional
        Column of ``input_file`` with the values.
    date_column : str, optional
        Column of ``input_file`` with the dates.
    harmonics : int, optional
        Number of harmonics, 1 to 4, by default 2.
    years : str, optional
        The hydrological years of the period, ``"1991-2020"``, ``"1991-"``, ``"-2020"``
        or ``"2024"``, by default those of the record.
    attribution : list of str, optional
        Lines of the providers of the series (ADR-0028); the envelope carries them,
        with those of ``input_file``.

    Returns
    -------
    OperationOutput
        ``result`` is a :class:`~statystyk.harmonics.AnnualCycle`; the notices report
        removed missing values, years with too few values for a fit of their own
        (``short_years_left_out``), years whose values the fit refuses
        (``years_without_fit``: all equal, or a gap the harmonics cannot span) and a
        period shorter than 30 years (``short_reference_period``).

    Raises
    ------
    InvalidParameterError
        If the series options are inconsistent, ``harmonics`` is not 1 to 4,
        ``years`` are not one period, or the spec ``harmonic_fit`` refuses the
        period (``details.reason`` ``precondition_failed``: a gap of ``365.25 / (2
        harmonics)`` days or more between the days with a value, ``year_covered``, or
        values all equal, ``values_not_all_equal``).
    NotFoundError, InputDataError
        If the file does not exist or cannot be read.
    CalculationError
        If every value is missing, the period has no value or fewer than
        ``4 harmonics + 2`` values (``details.reason`` ``too_few_values``).
    """
    cite(attribution)
    first_year, last_year = year_bounds(years)
    if isinstance(harmonics, bool) or not 1 <= harmonics <= MAX_HARMONICS:
        raise InvalidParameterError(
            f"Option 'harmonics': must be 1 to {MAX_HARMONICS}, got {harmonics!r}",
            details={
                "option": "harmonics",
                "reason": "out_of_range",
                "minimum": 1,
                "maximum": MAX_HARMONICS,
                "value": str(harmonics),
            },
        )
    series, notices = load_valid_series(
        values=values,
        dates=dates,
        input_file=input_file,
        value_column=value_column,
        date_column=date_column,
        require_dates=True,
    )
    series = select_years(series, first_year, last_year)
    needed = 4 * harmonics + 2
    if len(series) < needed:
        raise CalculationError(
            f"A fit of {harmonics} harmonic(s) needs at least {needed} values, got "
            f"{len(series)}",
            details={
                "reason": "too_few_values",
                "count": len(series),
                "minimum": needed,
            },
            hint="Provide a longer series or fewer harmonics.",
        )
    result: AnnualCycle = annual_cycle(series.values, dates_of(series), harmonics)
    notices.extend(
        _harmonic_years_left_out(series, [row.year for row in result.years], harmonics)
    )
    notices.extend(
        reference_period_notices(
            result.period_years, result.first_year, result.last_year
        )
    )
    return OperationOutput(result, notices)


# --- trend ----------------------------------------------------------------------------


def _dependence(
    values: NDArray[np.float64], change: NDArray[np.float64]
) -> list[Notice]:
    """Return the notice of a tested series whose values are not independent.

    ``change`` is what the test found, a trend's line or the levels of two parts: it
    correlates neighbouring values by itself and is taken out first
    (:func:`statystyk.autocorrelation.serial_correlation`).
    """
    found = serial_correlation(values, change)
    if found is None:
        return []
    return [
        notice(
            "serial_correlation",
            lag_one_correlation=found.correlation,
            upper_limit=found.upper_limit,
            values=len(values),
        )
    ]


def series_trend(
    *,
    values: Sequence[float] | None = None,
    value_years: Sequence[int] | None = None,
    input_file: str | os.PathLike[str] | None = None,
    value_column: str | None = None,
    year_column: str | None = None,
    alpha: float = 0.05,
    method: Literal["mann_kendall"] = "mann_kendall",
    attribution: list[str] | None = None,
) -> OperationOutput:
    """Test a series for a monotonic trend (``series trend``).

    ``method`` names the test; ``"mann_kendall"``, the only one and the default, is
    the command ``stats mann-kendall`` of Hydrolog 0.12.0, whose result it keeps.

    Non-parametric test for a monotonic trend in a series ordered in time (Mann,
    1945; Kendall, 1975): the S statistic, its variance corrected for tied values
    (Kendall, 1975; Hirsch, Slack and Smith, 1982; Gilbert, 1987, Eq. 16.3), the
    continuity-corrected Z score and the two-sided p-value (exact below 10 values,
    Gilbert, 1987, section 16.4.1; else from the normal distribution), with Sen's
    (1968) slope, Conover's (1980) intercept and, from 10 values, the
    100 (1 - alpha) % confidence interval of the slope (Gilbert, 1987) built on that
    variance
    (:func:`statystyk.stationarity.mann_kendall_test`). The slope is per year with the
    years of the values, otherwise per step of the series (a missing value keeps its
    step).

    Parameters
    ----------
    values : sequence of float, optional
        Inline series in time order, e.g. annual maxima.
    value_years : sequence of int, optional
        Years of the inline ``values`` (whole numbers, strictly increasing, gaps
        allowed).
    input_file : str or os.PathLike, optional
        CSV or JSON file with the series (instead of ``values``); rows in time order.
    value_column : str, optional
        Column of ``input_file`` with the values.
    year_column : str, optional
        Column of ``input_file`` with the years of the values.
    alpha : float, optional
        Significance level, in (0, 1), by default 0.05; the confidence interval of
        the slope covers 1 - alpha.
    method : {"mann_kendall"}, optional
        The test: the Mann-Kendall test with Sen's slope (the default).
    attribution : list of str, optional
        Lines of the providers of the series (ADR-0028); the envelope carries them,
        with those of ``input_file``.

    Returns
    -------
    OperationOutput
        ``result`` is a :class:`~statystyk.stationarity.MannKendallResult`; the
        notices report removed missing values and neighbouring values correlated beyond
        Sen's line (``serial_correlation``), with which the test finds too many trends.

    Raises
    ------
    InvalidParameterError
        If the series options are inconsistent, the years are not whole numbers
        increasing strictly, ``alpha`` is outside (0, 1) or ``method`` is not a test.
    NotFoundError, InputDataError
        If the file does not exist or cannot be read.
    CalculationError
        If fewer than 3 values are left.
    """
    cite(attribution)
    check_choice("method", method, _TREND_METHODS)
    level = check_open_unit_interval("alpha", alpha)
    series = load_series(
        values=values,
        years=value_years,
        input_file=input_file,
        value_column=value_column,
        year_column=year_column,
    )
    steps = np.arange(len(series)) if series.years is None else series.years
    times = steps[~np.isnan(series.values)].astype(np.float64)
    series, notices = drop_missing(series)
    require_count(len(series), _MIN_TREND_VALUES, "The Mann-Kendall test")
    check_work("values", len(series), _MAX_TREND_VALUES, "values")
    result: MannKendallResult = mann_kendall_test(
        series.values, alpha=level, times=times
    )
    line = (result.sen_slope or 0.0) * (times - times[0])
    notices.extend(unnamed_time_notices(series, annual=False))
    return OperationOutput(result, [*notices, *_dependence(series.values, line)])


# --- homogeneity ----------------------------------------------------------------------

_TESTS: tuple[str, ...] = ("mann_whitney", "kolmogorov_smirnov", "pettitt")


def series_homogeneity(
    *,
    values: Sequence[float] | None = None,
    dates: Sequence[str] | None = None,
    value_years: Sequence[int] | None = None,
    input_file: str | os.PathLike[str] | None = None,
    value_column: str | None = None,
    date_column: str | None = None,
    year_column: str | None = None,
    half_year_file: str | os.PathLike[str] | None = None,
    half_years: Sequence[Mapping[str, Any]] | None = None,
    parameter: Literal["Q", "H"] = "Q",
    split_year: int | None = None,
    alpha: float = 0.05,
    years: str | None = None,
    min_year_days: int = MIN_YEAR_DAYS,
    attribution: list[str] | None = None,
) -> OperationOutput:
    """Homogeneity tests of annual maxima (``series homogeneity``, ADR-0022).

    Splits the annual maxima in two at ``split_year`` (by default into halves) and
    compares the parts with the two-sided Mann-Whitney U test and the two-sample
    Kolmogorov-Smirnov test; Pettitt's test finds the most probable change point
    (:func:`statystyk.homogeneity.homogeneity_tests`). The series is the annual maxima
    themselves (no dates; their years, if given, name the split and the change
    point), a daily series with dates, whose annual maxima of the hydrological
    years that count (``min_year_days``) are taken first, or IMGW-PIB's half-year
    characteristics, whose annual maximum is the larger of the winter and summer
    maxima of a year with both.

    Parameters
    ----------
    values : sequence of float, optional
        Inline series: annual maxima, or daily values when ``dates`` is given.
    dates : sequence of str, optional
        ISO dates of daily ``values``; omit when ``values`` are annual maxima.
    value_years : sequence of int, optional
        Years of the annual maxima in ``values`` (whole numbers, strictly
        increasing); not with ``dates``.
    input_file : str or os.PathLike, optional
        CSV or JSON file with the series (instead of ``values``).
    value_column : str, optional
        Column of ``input_file`` with the values.
    date_column : str, optional
        Column of ``input_file`` with the dates; omit for annual maxima.
    year_column : str, optional
        Column of ``input_file`` with the years of the annual maxima; not with
        ``date_column``.
    half_year_file : str or os.PathLike, optional
        Obserwator's export of IMGW-PIB's half-year characteristics
        (``pl.imgw.hydro_semiannual``), instead of the other series options.
    half_years : sequence of Mapping, optional
        The records of a JSON ``half_year_file`` inline, instead of it.
    parameter : {"Q", "H"}, optional
        The variable of the half-years (their columns), by default ``"Q"``.
    split_year : int, optional
        First year of the second part; needs years (``value_years``, ``year_column``,
        the dates of a daily series or the half-years). By default the first half of
        the values, ``n // 2``, is the first part.
    alpha : float, optional
        Significance level of the tests, in (0, 1), by default 0.05.
    years : str, optional
        The hydrological years of a daily series or of ``half_year_file``
        (``1991-2020``, ``1991-``, ``-2020``, ``2024``), by default those of the
        record; not for annual maxima without dates.
    min_year_days : int, optional
        The least number of days with a value of a hydrological year of a daily series
        that has an annual value, 1 to 366, by default 300, which is wider than the
        limits in use (ADR-005); 366 asks for every day, so that each maximum is known
        to be the highest of its year (KZGW, 2017). A year that the record begins or
        ends inside has none.
    attribution : list of str, optional
        Lines of the providers of the series (ADR-0028); the envelope carries them,
        with those of ``input_file`` or ``half_year_file``.

    Returns
    -------
    OperationOutput
        ``result`` is a :class:`HomogeneityAnalysis`; the notices report removed
        missing values, years left out or used with missing days
        (``record_cuts_years``, ``short_years_left_out``,
        ``years_with_one_half_left_out``, ``years_with_missing_days``),
        a left-out year with a more extreme value (``extreme_left_out``), the tests
        that reject homogeneity at ``alpha`` (``homogeneity_rejected``), a series too
        short for Pettitt's test to reject at ``alpha`` (``pettitt_cannot_reject``) and
        neighbouring values correlated within the parts before and after Pettitt's
        change point (``serial_correlation``), with which the tests reject too often.

    Raises
    ------
    InvalidParameterError
        If the series options are inconsistent, ``alpha`` is outside (0, 1),
        ``parameter`` is not allowed, the years are not whole numbers or not strictly
        increasing, ``split_year`` is given without years or leaves a part empty,
        ``years`` are no period or are given for values without dates.
    NotFoundError, InputDataError
        If a file does not exist or cannot be read.
    CalculationError
        If fewer than 3 annual maxima are available, the period has no value or all
        the maxima are equal.
    """
    cite(attribution)
    level = check_open_unit_interval("alpha", alpha)
    check_choice("parameter", parameter, _FREQUENCY_PARAMETERS)
    first_year, last_year = year_bounds(years)
    notices: list[Notice] = []
    labels: NDArray[np.integer] | None
    hydrological_years: list[int] | None = None
    left_out: list[int] | None = None
    year_days: list[YearDays] | None = None
    source = "values"
    if half_year_file is not None or half_years is not None:
        half = _half_year_extremes(
            half_year_file,
            half_years,
            parameter,
            first_year,
            last_year,
            "max",
            values=values,
            dates=dates,
            value_years=value_years,
            input_file=input_file,
            value_column=value_column,
            date_column=date_column,
            year_column=year_column,
        )
        maxima, labels = half.values, half.years
        require_count(
            len(maxima), _MIN_ANNUAL_VALUES, "Homogeneity testing", unit="annual maxima"
        )
        hydrological_years = [int(year) for year in half.years]
        left_out = half.incomplete_years
        notices = half_year_notices(half.left_out, half.values, "max")
        source = "half_years"
    else:
        series, notices = load_valid_series(
            values=values,
            dates=dates,
            years=value_years,
            input_file=input_file,
            value_column=value_column,
            date_column=date_column,
            year_column=year_column,
        )
        if series.dates is None:
            _refuse_period_of_values(years=years)
            notices.extend(unnamed_time_notices(series, annual=True))
            maxima, labels = series.values, series.years
            require_count(
                len(maxima),
                _MIN_ANNUAL_VALUES,
                "Homogeneity testing",
                unit="annual maxima",
            )
        else:
            extremes, year_notices = extremes_of_years(
                series,
                select_years(series, first_year, last_year),
                "max",
                min_year_days,
            )
            _require_years(
                extremes,
                "Homogeneity testing",
                min_year_days=min_year_days,
                advice="Annual maxima that are already extracted go without dates.",
            )
            maxima, labels = extremes.values, extremes.years
            hydrological_years = [int(year) for year in extremes.years]
            left_out = extremes.incomplete_years
            year_days = list(extremes.with_missing_days)
            notices.extend(year_notices)
            source = "daily"
    if split_year is not None and labels is None:
        raise InvalidParameterError(
            "Option 'split_year' needs the years of the annual maxima",
            details={
                "option": "value_years" if input_file is None else "year_column",
                "reason": "missing_option",
            },
            hint=(
                "Give the years of the annual maxima (value_years, or year_column of "
                "the file) or a daily series with dates, or leave out split_year to "
                "split the series into halves."
            ),
        )
    with capture_warnings(_NUMERIC_WARNINGS) as numeric:
        tested: HomogeneityResult = homogeneity_tests(
            maxima, labels, split_year=split_year, alpha=level
        )
    result = HomogeneityAnalysis(
        **{item.name: getattr(tested, item.name) for item in fields(tested)},
        source=source,
        hydrological_years=hydrological_years,
        incomplete_years=left_out,
        years_with_missing_days=year_days,
    )
    rejected = [name for name in _TESTS if not getattr(result, name).homogeneous]
    if rejected:
        notices.append(notice("homogeneity_rejected", tests=rejected, alpha=level))
    smallest = smallest_pettitt_p_value(len(maxima))
    if smallest >= level:
        notices.append(
            notice(
                "pettitt_cannot_reject",
                values=len(maxima),
                smallest_p_value=smallest,
                alpha=level,
            )
        )
    change = tested.pettitt.change_point_index
    levels = np.repeat(
        [np.mean(maxima[:change]), np.mean(maxima[change:])],
        [change, len(maxima) - change],
    )
    notices.extend(_dependence(maxima, levels))
    return OperationOutput(result, [*notices, *numeric])


# --- directions and joint classes -----------------------------------------------------


def _of_input(error: InvalidParameterError, loaded: Columns) -> SzkarpawaError:
    """Return the error of a value as its input's: the option, or the file's row."""
    option = error.details.get("option")
    if option == "directions":  # the parameter of the statistics
        option = "directions_deg"
        error = InvalidParameterError(
            str(error).replace("'directions'", f"'{option}'"),
            details={**error.details, "option": option},
            hint=error.hint,
        )
    index = error.details.get("index")
    if not isinstance(option, str) or option not in loaded.columns or index is None:
        return error
    column = loaded.columns[option]
    row = int(index) + 1
    value = error.details.get("value")
    return InputDataError(
        f"{loaded.source}: row {row}, column {column!r}: {error}",
        details={
            "path": loaded.source,
            "reason": error.details.get("reason"),
            "column": column,
            "row": row,
            "value": value,
        },
        hint=error.hint,
    )


def _missing_pairs(missing: int, total: int) -> list[Notice]:
    if missing == 0:
        return []
    return [
        notice("missing_values_removed", missing=missing, total=total, first_date=None)
    ]


def _direction_columns(
    directions_deg: Sequence[float] | None,
    magnitudes: Sequence[float] | None,
    input_file: str | os.PathLike[str] | None,
    direction_column: str | None,
    magnitude_column: str | None,
    *,
    magnitudes_optional: bool,
) -> Columns:
    return load_columns(
        inline={"directions_deg": directions_deg, "magnitudes": magnitudes},
        input_file=input_file,
        columns={
            "directions_deg": ("direction_column", direction_column),
            "magnitudes": ("magnitude_column", magnitude_column),
        },
        optional=("magnitudes",) if magnitudes_optional else (),
        codes_kept=("directions_deg",),
        in_degrees=("directions_deg",),
    )


def series_rose(
    *,
    directions_deg: Sequence[float] | None = None,
    magnitudes: Sequence[float] | None = None,
    input_file: str | os.PathLike[str] | None = None,
    direction_column: str | None = None,
    magnitude_column: str | None = None,
    bounds: Sequence[float],
    sectors: int = 16,
    calm: float | None = None,
    convention: Convention = "from",
    attribution: list[str] | None = None,
) -> OperationOutput:
    """Count directions by sector and magnitudes by class (``series rose``).

    The rose of a wind, current or wave series (:func:`statystyk.directions.rose`):
    the pairs per direction sector (sector 0 centred on north) and magnitude class
    (``[b_k, b_(k+1))``, the last class open), the calms apart, with their shares of
    the pairs counted. A pair whose magnitude lies below ``calm`` is a calm whatever
    its direction; any other pair with a missing value is left out with a notice.
    Periods (years, seasons, months) and drawings are the callers': they call the
    command once per period.

    Parameters
    ----------
    directions_deg : sequence of float, optional
        Inline bearings from 0 to 360 degrees, clockwise from north.
    magnitudes : sequence of float, optional
        Inline magnitudes (speeds, heights), one per direction, at least 0.
    input_file : str or os.PathLike, optional
        CSV or JSON file with the two columns (instead of the inline lists).
    direction_column, magnitude_column : str, optional
        Columns of ``input_file`` with the directions and the magnitudes.
    bounds : sequence of float
        The lower bounds of the magnitude classes, strictly increasing, at least 0.
    sectors : int, optional
        The number of equal direction sectors, 4 to 360, by default 16.
    calm : float, optional
        A magnitude below it is a calm; by default none is.
    convention : {"from", "to"}, optional
        Whether the directions give where the quantity comes from (wind, waves; the
        default) or goes to (currents); it names the result.
    attribution : list of str, optional
        Lines of the providers of the data; the envelope carries them, with those of
        ``input_file``.

    Returns
    -------
    OperationOutput
        ``result`` is a :class:`~statystyk.directions.Rose`; the notices report the
        pairs left out for a missing value and directions given in tens of degrees,
        which fill the sectors unevenly (``directions_in_tens``).

    Raises
    ------
    InvalidParameterError
        If the sources are inconsistent, an inline value is refused or ``bounds``,
        ``sectors``, ``calm`` or ``convention`` is.
    NotFoundError, InputDataError
        If the file does not exist, cannot be read or holds a refused value.
    CalculationError
        If every pair is missing.
    """
    cite(attribution)
    loaded = _direction_columns(
        directions_deg,
        magnitudes,
        input_file,
        direction_column,
        magnitude_column,
        magnitudes_optional=False,
    )
    check_work("bounds", sectors * len(bounds), _MAX_CELLS, "classes in all sectors")
    try:
        result: Rose = rose(
            loaded.values["directions_deg"],
            loaded.values["magnitudes"],
            sectors=sectors,
            bounds=bounds,
            calm=calm,
            convention=convention,
        )
    except InvalidParameterError as error:
        raise _of_input(error, loaded) from None
    size = len(loaded.values["directions_deg"])
    notices = _missing_pairs(result.missing, size)
    speeds = loaded.values["magnitudes"]
    counted = ~(is_calm(speeds, calm) | np.isnan(speeds))
    tens = tens_in_sectors(loaded.values["directions_deg"][counted], sectors)
    if tens is not None:
        notices.append(
            notice(
                "directions_in_tens",
                sectors=sectors,
                most=tens.most,
                fewest=tens.fewest,
            )
        )
    return OperationOutput(result, notices)


def series_mean_vector(
    *,
    directions_deg: Sequence[float] | None = None,
    magnitudes: Sequence[float] | None = None,
    input_file: str | os.PathLike[str] | None = None,
    direction_column: str | None = None,
    magnitude_column: str | None = None,
    calm: float | None = None,
    convention: Convention = "from",
    attribution: list[str] | None = None,
) -> OperationOutput:
    """Average directions with magnitudes as vectors (``series mean-vector``).

    The resultant vector of a series (:func:`statystyk.directions.mean_vector`): the
    mean east and north components, the resultant direction and magnitude, the mean
    magnitude and the steadiness (persistence), their ratio. Without magnitudes every
    vector has length 1. A calm without a direction, a magnitude below ``calm`` or of
    0, is a vector of length 0; any other pair with a missing value is left out with a
    notice.

    Parameters
    ----------
    directions_deg : sequence of float, optional
        Inline bearings from 0 to 360 degrees, clockwise from north.
    magnitudes : sequence of float, optional
        Inline magnitudes, one per direction, at least 0; by default unit vectors.
    input_file : str or os.PathLike, optional
        CSV or JSON file with the columns (instead of the inline lists).
    direction_column, magnitude_column : str, optional
        Columns of ``input_file`` with the directions and the magnitudes (the latter
        optional).
    calm : float, optional
        A magnitude below it is a calm, as in :func:`series_rose`; by default only a
        magnitude of 0 is. Not without magnitudes.
    convention : {"from", "to"}, optional
        Whether the directions give where the quantity comes from (the default) or
        goes to; the resultant direction is in the same convention.
    attribution : list of str, optional
        Lines of the providers of the data.

    Returns
    -------
    OperationOutput
        ``result`` is a :class:`~statystyk.directions.MeanVector`; a notice reports
        the pairs left out.

    Raises
    ------
    InvalidParameterError
        If the sources are inconsistent, an inline value or ``convention`` is refused.
    NotFoundError, InputDataError
        If the file does not exist, cannot be read or holds a refused value.
    CalculationError
        If every pair is missing.
    """
    cite(attribution)
    loaded = _direction_columns(
        directions_deg,
        magnitudes,
        input_file,
        direction_column,
        magnitude_column,
        magnitudes_optional=True,
    )
    try:
        result: MeanVector = mean_vector(
            loaded.values["directions_deg"],
            loaded.values.get("magnitudes"),
            calm=calm,
            convention=convention,
        )
    except InvalidParameterError as error:
        raise _of_input(error, loaded) from None
    size = len(loaded.values["directions_deg"])
    return OperationOutput(result, _missing_pairs(result.missing, size))


def series_joint_frequency(
    *,
    x_values: Sequence[float] | None = None,
    y_values: Sequence[float] | None = None,
    input_file: str | os.PathLike[str] | None = None,
    x_column: str | None = None,
    y_column: str | None = None,
    x_bounds: Sequence[float],
    y_bounds: Sequence[float],
    attribution: list[str] | None = None,
) -> OperationOutput:
    """Count pairs of two magnitudes by their classes (``series joint-frequency``).

    The joint frequency table (scatter table) of two magnitudes
    (:func:`statystyk.joint.joint_frequency`), e.g. the significant wave height and
    the peak period: the pairs per class of each (``[b_k, b_(k+1))``, the last class
    open), their shares and the margins. Pairs with a missing value are left out with
    a notice.

    Parameters
    ----------
    x_values, y_values : sequence of float, optional
        Inline magnitudes, one pair per position.
    input_file : str or os.PathLike, optional
        CSV or JSON file with the two columns (instead of the inline lists).
    x_column, y_column : str, optional
        Columns of ``input_file`` with the two magnitudes.
    x_bounds, y_bounds : sequence of float
        The lower bounds of the classes of each magnitude, strictly increasing, at
        least 0.
    attribution : list of str, optional
        Lines of the providers of the data.

    Returns
    -------
    OperationOutput
        ``result`` is a :class:`~statystyk.joint.JointFrequency`; a notice reports the
        pairs left out.

    Raises
    ------
    InvalidParameterError
        If the sources are inconsistent, an inline value or the bounds are refused.
    NotFoundError, InputDataError
        If the file does not exist, cannot be read or holds a refused value.
    CalculationError
        If every pair is missing.
    """
    cite(attribution)
    loaded = load_columns(
        inline={"x_values": x_values, "y_values": y_values},
        input_file=input_file,
        columns={
            "x_values": ("x_column", x_column),
            "y_values": ("y_column", y_column),
        },
    )
    cells = len(x_bounds) * len(y_bounds)
    check_work("x_bounds", cells, _MAX_CELLS, "cells of the table")
    try:
        result: JointFrequency = joint_frequency(
            loaded.values["x_values"],
            loaded.values["y_values"],
            x_bounds=x_bounds,
            y_bounds=y_bounds,
        )
    except InvalidParameterError as error:
        raise _of_input(error, loaded) from None
    size = len(loaded.values["x_values"])
    return OperationOutput(result, _missing_pairs(result.missing, size))

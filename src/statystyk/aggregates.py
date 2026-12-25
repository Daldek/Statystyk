"""Daily and monthly statistics of a dated series (``aggregate daily|monthly``).

Statistics per day of the hydrological year (:func:`calculate_daily_statistics`,
1 November - 31 October) and per calendar month (:func:`calculate_monthly_statistics`),
the latter with the standard deviation, coefficient of variation and skewness of the
month's values and the confidence interval of its long-term mean. These four
estimators are the Tier A formulas of the module, each declared by its spec
(:data:`SPECS`, Nogat's computation standard); the calendar aggregations are its Tier
B formulas (:data:`TIER_B`). ``docs/FORMULAS.md`` shows their equations, ranges and
sources. Cut from Hydrolog 0.12.0's ``hydrolog.statistics.characteristic``, whose
characteristic values of the Polish hydrological system stay in Hydrolog.

Examples
--------
NIST's certified standard deviation of its data set NumAcc1, the largest coefficient
of variation and Fisher-Pearson skewness of four non-negative values, √4 and
2/√3, and the half-width of the 95 % interval of the mean of two values two apart,
the Student quantile of one degree of freedom:

>>> sample_standard_deviation([10000001.0, 10000003.0, 10000002.0])
1.0
>>> coefficient_of_variation([4.0, 0.0, 0.0, 0.0])
2.0
>>> round(fisher_pearson_skewness([4.0, 0.0, 0.0, 0.0]), 12)
1.154700538379
>>> round(mean_interval_half_width([100.0, 102.0], 0.95), 6)
12.706205
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from fractions import Fraction
from typing import Final

import numpy as np
from numpy.typing import NDArray
from scipy.stats import t as t_dist
from szkarpawa import (
    InvalidParameterError,
    JsonResultMixin,
    checked_inputs,
    checked_outputs,
)
from szkarpawa.nogat_formulas import (
    Constant,
    Constraint,
    FormulaSpec,
    Limit,
    Oracle,
    Output,
    Properties,
    Range,
    Scaling,
    Source,
    Symmetry,
    TierBSpec,
    Tolerance,
    Values,
    Variable,
    assert_within,
)

from statystyk._hydrological_year import hydrological_day_of_year


@dataclass
class DailyStatistics(JsonResultMixin):
    """Statistics per hydrological day-of-year.

    Attributes
    ----------
    day_of_year : NDArray[np.float64]
        Day numbers of the hydrological year (1 = 1 November, up to 366), those
        with a value. From 1 March a leap year's days are one higher than a common
        year's, so a day after 28 February pools two calendar dates (day 121 is 29
        February of a leap year and 1 March of a common one) and day 366 holds the
        31 October of leap years only (TIER_B ``daily_statistics``).
    max_values : NDArray[np.float64]
        Maximum value for each day across all years.
    mean_values : NDArray[np.float64]
        Mean value for each day across all years.
    median_values : NDArray[np.float64]
        Median value for each day across all years.
    min_values : NDArray[np.float64]
        Minimum value for each day across all years.
    count : NDArray[np.float64]
        Number of observations for each day.
    """

    day_of_year: NDArray[np.float64]
    max_values: NDArray[np.float64]
    mean_values: NDArray[np.float64]
    median_values: NDArray[np.float64]
    min_values: NDArray[np.float64]
    count: NDArray[np.float64]


@dataclass
class MonthlyStatistics(JsonResultMixin):
    """Monthly statistics with confidence intervals.

    An entry a spec refuses for the month's values is ``NaN`` (``null`` in JSON):
    every spread and the interval of a month with a single value, the interval of a
    month observed in one year, the coefficient of variation of a month with a value
    below zero or with values all zero, the skewness of a month of equal values.

    Attributes
    ----------
    months : NDArray[np.float64]
        Month numbers (1..12).
    max_values : NDArray[np.float64]
        Maximum value per month.
    mean_values : NDArray[np.float64]
        Mean value per month.
    median_values : NDArray[np.float64]
        Median value per month.
    min_values : NDArray[np.float64]
        Minimum value per month.
    std_values : NDArray[np.float64]
        Standard deviation per month (spec ``sample_standard_deviation``).
    cv_values : NDArray[np.float64]
        Coefficient of variation per month (spec ``coefficient_of_variation``):
        defined for a quantity with a true zero, such as discharge.
    skewness_values : NDArray[np.float64]
        Fisher-Pearson coefficient of skewness g1 per month (spec
        ``fisher_pearson_skewness``).
    ci_lower : NDArray[np.float64]
        Lower bound of the confidence interval of the long-term mean of the month:
        the mean of the month less the half-width of spec
        ``mean_interval_half_width`` on the means of the month in the separate years
        (see :func:`calculate_monthly_statistics`); below zero where the interval
        reaches there.
    ci_upper : NDArray[np.float64]
        Upper bound of that interval.
    confidence_level : float
        Confidence level used (e.g. 0.95).
    """

    months: NDArray[np.float64]
    max_values: NDArray[np.float64]
    mean_values: NDArray[np.float64]
    median_values: NDArray[np.float64]
    min_values: NDArray[np.float64]
    std_values: NDArray[np.float64]
    cv_values: NDArray[np.float64]
    skewness_values: NDArray[np.float64]
    ci_lower: NDArray[np.float64]
    ci_upper: NDArray[np.float64]
    confidence_level: float


def calculate_daily_statistics(
    daily_values: NDArray[np.float64],
    dates: NDArray[np.datetime64],
) -> DailyStatistics:
    """Compute statistics for each day of the hydrological year over the years.

    Groups the values by their day of the hydrological year
    (:func:`~statystyk._hydrological_year.hydrological_day_of_year`: 1 = 1
    November) and takes the maximum, mean, median, minimum and number of the values
    of each day. The days are counted, not dated: from 1 March a leap year's days
    are one higher than a common year's, so the statistics of a day after 28
    February pool two adjacent calendar dates (day 121: 29 February of the leap
    years and 1 March of the common ones; day 365: 30 October and 31 October) and
    day 366 holds the 31 October of the leap years only, as its ``count`` shows.

    Parameters
    ----------
    daily_values : NDArray[np.float64]
        Daily flow or stage values; every value counts (a ``NaN`` makes the
        statistics of its day ``NaN``: remove missing values first).
    dates : NDArray
        Corresponding dates (dtype datetime64[D]).

    Returns
    -------
    DailyStatistics
        Per-day statistics across all observed years.
    """
    day_numbers = hydrological_day_of_year(dates)
    unique_days = np.unique(day_numbers)

    max_vals = np.empty(len(unique_days), dtype=np.float64)
    mean_vals = np.empty(len(unique_days), dtype=np.float64)
    median_vals = np.empty(len(unique_days), dtype=np.float64)
    min_vals = np.empty(len(unique_days), dtype=np.float64)
    count_vals = np.empty(len(unique_days), dtype=np.float64)

    for i, day in enumerate(unique_days):
        mask = day_numbers == day
        day_vals = daily_values[mask]
        max_vals[i] = np.max(day_vals)
        mean_vals[i] = np.mean(day_vals)
        median_vals[i] = np.median(day_vals)
        min_vals[i] = np.min(day_vals)
        count_vals[i] = float(len(day_vals))

    return DailyStatistics(
        day_of_year=unique_days.astype(np.float64),
        max_values=max_vals,
        mean_values=mean_vals,
        median_values=median_vals,
        min_values=min_vals,
        count=count_vals,
    )


# --- the estimators of the monthly statistics (Tier A) --------------------------------

_UNIT: Final = "m3/s"
"""The unit of the samples in the documents: the formulas are homogeneous (their
scalings), so a sample in any unit gives its statistics in that unit."""

_NIST: Final = (
    "NIST/SEMATECH (2012). e-Handbook of Statistical Methods, National Institute of "
    "Standards and Technology"
)
_NIST_SCALE: Final = Source(
    citation=_NIST,
    locator="sect. 1.3.5.6, Measures of Scale: the standard deviation "
    "s = sqrt(sum((Y - mean)**2) / (N - 1))",
    url="https://www.itl.nist.gov/div898/handbook/eda/section3/eda356.htm",
)
_NIST_STRD: Final = Source(
    citation="NIST Statistical Reference Datasets, Univariate Summary Statistics: "
    "NumAcc1 to NumAcc4 (Simon and Lesage 1989), certified values",
    locator="sample standard deviation (denom. = n-1), exact",
    url="https://www.itl.nist.gov/div898/strd/univ/homepage.html",
)
_NIST_SKEWNESS: Final = Source(
    citation=_NIST,
    locator="sect. 1.3.5.11, Measures of Skewness and Kurtosis: the Fisher-Pearson "
    "coefficient of skewness g1 = sum((Y - mean)**3) / N / s**3, s with the "
    "divisor N",
    url="https://www.itl.nist.gov/div898/handbook/eda/section3/eda35b.htm",
)
_NIST_LIMITS: Final = Source(
    citation=_NIST,
    locator="sect. 1.3.5.2, Confidence Limits for the Mean: mean +- "
    "t(1 - alpha/2, N - 1) s / sqrt(N); the example of ZARR13.DAT",
    url="https://www.itl.nist.gov/div898/handbook/eda/section3/eda352.htm",
)
_DATAPLOT_CV: Final = Source(
    citation="NIST, Dataplot Reference Manual, vol. 2, Let Subcommands: COEFFICIENT "
    "OF VARIATION",
    locator="cv = s / mean; 'should typically only be used for data measured on a "
    "ratio scale'; 'if the mean value is near zero, the coefficient of variation is "
    "sensitive to small changes in the mean'",
    url="https://www.itl.nist.gov/div898/software/dataplot/refman2/auxillar/"
    "coefvari.htm",
)
_SCIPY_SKEW: Final = Source(
    citation="Virtanen, P. et al. (2020). SciPy 1.0: fundamental algorithms for "
    "scientific computing in Python. Nature Methods 17, 261-272",
    locator="scipy.stats.skew with bias=True, its default: the Fisher-Pearson "
    "coefficient g1 = m3 / m2**1.5",
    url="https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.skew.html",
)
_STUDENT: Final = Source(
    citation="Student (1908). The probable error of a mean. Biometrika 6(1), 1-25",
    locator="the distribution of the deviation of a sample's mean in units of its "
    "standard deviation",
    access="author-provided",
)
_YEARLY_MEANS: Final = Source(
    citation="Hydrolog, ADR-0049: exact small-sample p-values and intervals on "
    "independent values",
    locator="docs/decisions/0049-exact-small-sample-p-values-and-intervals-of-"
    "independent-values.md, decision 5: the interval on the means of the month in "
    "the separate years",
)
_WMO_MISSING: Final = Source(
    citation="WMO (2017). WMO Guidelines on the Calculation of Climate Normals. "
    "WMO-No. 1203, Geneva",
    locator="section 4.4.1 (a) and footnote 4, p. 7: a monthly mean is not calculated "
    "when 11 or more daily values are missing or 5 or more consecutive ones",
    url="https://library.wmo.int/idurl/4/55797",
)
_MISSING_DAYS: Final = Constant(
    name="missing_days", value=Fraction(11), unit="day", source=_WMO_MISSING
)
_MISSING_RUN: Final = Constant(
    name="missing_run", value=Fraction(5), unit="day", source=_WMO_MISSING
)
_KLODZKO: Final = Source(
    citation="IMGW-PIB, public hydrological data: codz_2010_01..12.csv, station "
    "150160180 Kłodzko (Nysa Kłodzka)",
    locator="the daily discharges of the hydrological year 2010, 4.93 to 96.0 m3/s "
    "(tests/oracles/characteristic/imgw_150160180_codz_2010.csv)",
    url="https://danepubliczne.imgw.pl/data/dane_pomiarowo_obserwacyjne/"
    "dane_hydrologiczne/",
)
_CATALOG: Final = Source(
    citation="Hydrolog, catalog command aggregate monthly",
    locator="src/hydrolog/catalog/groups/stats.py: confidence_level 0.95 by default, "
    "0.9 in its example",
)

_ANY_VALUE: Final = Range(
    test_low=-1.0e6,
    test_high=1.0e6,
    test_reason=(
        "the formulas are homogeneous in the unit of the sample (their scalings), so "
        "any bound tests their arithmetic: a million m3/s exceeds the discharge of "
        "every river, and a stage may lie below its gauge's zero, so the same bound "
        "holds below 0"
    ),
)
_RATIO_SCALE: Final = Range(
    low=0.0,
    test_high=1.0e6,
    test_reason=(
        "a million m3/s exceeds the discharge of every river; the formula is "
        "homogeneous (its scaling), so the bound tests its arithmetic"
    ),
)
_DAILY_FLOWS: Final = Range(low=4.93, high=96.0, source=_KLODZKO)
"""The daily discharges of Kłodzko in the hydrological year 2010."""

_EXACT: Final = Tolerance(
    abs=1e-300,
    rel=4.5e-16,
    reason="the statistics run on the sample scaled by a power of two, so doubling "
    "or negating it changes no rounding; a result below the normal floats keeps fewer "
    "bits",
)


def _values(description: str, physical: Range) -> Variable:
    return Variable(
        name="values",
        symbol="x_i",
        unit=_UNIT,
        kind="real_array",
        description=description,
        physical=physical,
        applicability="unstated",
        typical=_DAILY_FLOWS,
    )


def _enough(least: int, source: Source, name: str = "values") -> Constraint:
    """Return the precondition of at least ``least`` values of input ``name``."""
    sample = [1.0, 2.0, 4.0, 8.0]
    return Constraint(
        name="enough_values",
        cls="precondition",
        check=lambda x: x.array(name).size >= least,
        text=f"n >= {least}",
        source=source,
        satisfied={name: sample[: least + 1]},
        violated={name: sample[: least - 1]},
        boundary={name: sample[:least]},
    )


def _deviations(data: NDArray[np.float64]) -> tuple[NDArray[np.float64], float, int]:
    """Return the deviations of a sample from its mean, both scaled, and the scale.

    The sample is divided by the power of two that brings its largest magnitude into
    [½, 1): the division is exact, so the sums neither underflow nor overflow and
    the power multiplies them back. The deviations are taken from the mean twice,
    the second pass removing the rounding of the first mean, which a large mean
    makes large next to a small spread (the corrected two-pass algorithm).
    """
    largest = float(np.max(np.abs(data)))
    exponent = math.frexp(largest)[1] if largest > 0.0 else 0
    scaled = np.ldexp(data, -exponent)
    centre = float(np.mean(scaled))
    deviations = scaled - centre
    residual = float(np.mean(deviations))
    return deviations - residual, centre + residual, exponent


def _scaled_std(deviations: NDArray[np.float64]) -> float:
    """Return the standard deviation, divisor n - 1, of deviations from the mean."""
    return math.sqrt(float(np.sum(deviations**2)) / (deviations.size - 1))


def _exact_moments(values: Sequence[float]) -> tuple[Fraction, Fraction, Fraction]:
    """Return the mean and the central moments m2 and m3 of a sample, rationally."""
    exact = [Fraction(value) for value in values]
    n = len(exact)
    mean = sum(exact, Fraction(0)) / n
    m2 = sum(((v - mean) ** 2 for v in exact), Fraction(0)) / n
    m3 = sum(((v - mean) ** 3 for v in exact), Fraction(0)) / n
    return mean, m2, m3


def _exact_variance(values: Sequence[float]) -> Fraction:
    """Return the variance of a sample with the divisor n - 1, rationally."""
    n = len(values)
    return _exact_moments(values)[1] * n / (n - 1)


_RATIONAL_SAMPLES: Final = (
    (1.0, 2.0, 3.0, 4.0, 10.0),
    (0.1, 0.2, 0.3, 0.3, 0.7, 0.6),
    (8.25, 7.86, 7.72, 7.75, 7.6, 7.47, 7.35, 7.35, 7.12, 6.99),
    tuple(1.0e9 + value for value in (0.001, 0.002, 0.004, 0.0085, 0.016, 0.031)),
)
"""Samples of the exact oracles: integers, decimals with a tie, daily discharges of
Kłodzko and a large mean with a small spread (the trap of cancellation)."""


def _mirrored(x: Values) -> dict[str, object]:
    return {"values": -x.array("values")}


def _rational_std(run: Callable[..., Values]) -> None:
    for sample in _RATIONAL_SAMPLES:
        assert_within(
            run(values=list(sample)).real("std"),
            math.sqrt(_exact_variance(sample)),
            rel=1e-14,
            reason="the exact rational variance, rounded once to a float and once by "
            "its square root; the code's pairwise sums of ten values round within a "
            "few ulp",
        )


STANDARD_DEVIATION: Final = FormulaSpec(
    name="sample_standard_deviation",
    title="Standard deviation of a sample, with the divisor n - 1",
    function="statystyk.aggregates.sample_standard_deviation",
    family="statistic",
    equation="s = sqrt(sum((x - mean)**2) / (n - 1)) with mean = sum(x) / n",
    latex=(
        r"s = \sqrt{\frac{\sum_i (x_i - \bar{x})^2}{n - 1}},\quad "
        r"\bar{x} = \frac{1}{n}\sum_i x_i"
    ),
    variables=(
        _values(
            "The sample: the values of a calendar month over the years.", _ANY_VALUE
        ),
    ),
    outputs=(
        Output(
            name="std",
            unit=_UNIT,
            symbol="s",
            description="Standard deviation with the divisor n - 1.",
            physical=Range(low=0.0),
        ),
    ),
    sources=(_NIST_SCALE, _NIST_STRD),
    constraints=(
        _enough(
            2,
            Source(
                citation=_NIST,
                locator="sect. 1.3.5.6: the divisor N - 1 needs two values",
                url="https://www.itl.nist.gov/div898/handbook/eda/section3/eda356.htm",
            ),
        ),
    ),
    properties=Properties(
        units="homogeneous",
        scalings=(
            Scaling(
                name="unit_of_the_sample",
                inputs={"values": 1.0},
                outputs={"std": 1.0},
                tolerance=_EXACT,
            ),
        ),
        symmetries=(
            Symmetry(
                name="mirror",
                text="the negated sample has the same standard deviation",
                inputs=_mirrored,
                outputs=lambda out: {"std": out.real("std")},
                tolerance=_EXACT,
            ),
        ),
        limits=(
            Limit(
                name="exact_rational",
                text="the standard deviation of the definition in exact rational "
                "arithmetic",
                check=_rational_std,
            ),
            Limit(
                name="equal_values",
                text="equal values have no spread",
                inputs={"values": [7.25, 7.25, 7.25]},
                expected={"std": 0.0},
                tolerance=Tolerance(
                    abs=0.0,
                    reason="the deviations of equal values from their mean are "
                    "exactly zero",
                ),
            ),
        ),
    ),
    validation="none: the definition of a sample statistic",
    formula_version=1,
    status="referenced",
    conventions=(
        "the divisor n - 1 (NIST sect. 1.3.5.6; numpy.std with ddof=1)",
        "the sample in any unit; the standard deviation in its unit",
        "the deviations from the mean, centred twice, on the sample divided by a "
        "power of two; never the sums of powers E[x**2] - E[x]**2",
    ),
    traps={
        "singular_at_bound": "limit equal_values: the square root at a variance of "
        "0 is exactly 0",
        "gap_propagation": "type case values-nan_element: a gap is refused",
        "many_small_terms": "reference cases nist_strd_numacc2 to "
        "nist_strd_numacc4: 1001 values against the certified s",
        "moment_cancellation": "reference case nist_strd_numacc4: a mean of 1e7 "
        "with s = 0.1; limit exact_rational: a mean of 1e9 with a spread of 0.03",
    },
    reference_cases=("tests/fixtures/formulas/characteristic-cases.json",),
    oracles=(
        Oracle(
            kind="exact",
            description="the variance in exact rational arithmetic (fractions)",
            test="tests/unit/test_formulas_characteristic.py (limit exact_rational)",
        ),
        Oracle(
            kind="established",
            description="numpy.std with ddof=1",
            test="tests/unit/test_formulas_characteristic.py "
            "(test_the_estimators_are_numpys_and_scipys)",
            conventions=("numpy.std(ddof=1) has the divisor n - 1 of the spec",),
        ),
    ),
)


def sample_standard_deviation(
    values: NDArray[np.float64] | list[float] | tuple[float, ...],
) -> float:
    """Return the standard deviation of a sample, spec sample_standard_deviation.

    Parameters
    ----------
    values : array_like of float
        The sample.

    Returns
    -------
    float
        Its standard deviation.

    Raises
    ------
    InvalidParameterError
        If the spec refuses the sample: too short or not finite.
    """
    x = checked_inputs(STANDARD_DEVIATION, values=values)
    deviations, _, exponent = _deviations(x.array("values"))
    std = math.ldexp(_scaled_std(deviations), exponent)
    return checked_outputs(STANDARD_DEVIATION, {"std": std}).real("std")


def _rational_cv(run: Callable[..., Values]) -> None:
    for sample in _RATIONAL_SAMPLES:
        mean = _exact_moments(sample)[0]
        assert_within(
            run(values=list(sample)).real("cv"),
            math.sqrt(_exact_variance(sample) / mean**2),
            rel=1e-14,
            reason="the exact rational square of the coefficient, rounded once to a "
            "float and once by its square root; the code's pairwise sums round "
            "within a few ulp",
        )


COEFFICIENT_OF_VARIATION: Final = FormulaSpec(
    name="coefficient_of_variation",
    title="Coefficient of variation of a sample of a quantity with a true zero",
    function="statystyk.aggregates.coefficient_of_variation",
    family="statistic",
    equation="Cv = s / mean with s = sqrt(sum((x - mean)**2) / (n - 1)) and "
    "mean = sum(x) / n",
    latex=(
        r"C_v = \frac{s}{\bar{x}},\quad s = \sqrt{\frac{\sum_i (x_i - \bar{x})^2}"
        r"{n - 1}},\quad \bar{x} = \frac{1}{n}\sum_i x_i"
    ),
    variables=(
        _values(
            "The sample of a quantity with a true zero (a ratio scale), such as "
            "discharge: the values of a calendar month over the years.",
            _RATIO_SCALE,
        ),
    ),
    outputs=(
        Output(
            name="cv",
            unit="-",
            symbol="C_v",
            description="Coefficient of variation, a ratio (not in per cent).",
            physical=Range(low=0.0),
        ),
    ),
    sources=(_DATAPLOT_CV, _NIST_SCALE),
    constraints=(
        _enough(
            2,
            Source(
                citation=_NIST,
                locator="sect. 1.3.5.6: the divisor N - 1 of s needs two values",
                url="https://www.itl.nist.gov/div898/handbook/eda/section3/eda356.htm",
            ),
        ),
        Constraint(
            name="positive_mean",
            cls="precondition",
            check=lambda x: bool(np.any(x.array("values") > 0.0)),
            text="max(x) > 0, so that mean > 0",
            source=_DATAPLOT_CV,
            satisfied={"values": [0.0, 0.0, 1.0]},
            violated={"values": [0.0, 0.0, 0.0]},
        ),
    ),
    properties=Properties(
        units="homogeneous",
        scalings=(
            Scaling(
                name="unit_of_the_sample",
                inputs={"values": 1.0},
                outputs={},
                tolerance=_EXACT,
            ),
        ),
        limits=(
            Limit(
                name="exact_rational",
                text="the coefficient of the definition in exact rational arithmetic",
                check=_rational_cv,
            ),
            Limit(
                name="one_positive_value",
                text="one positive value among n - 1 zeros has the largest "
                "coefficient of n values not below zero, sqrt(n)",
                inputs={"values": [5.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
                expected={"cv": 3.0},
                tolerance=Tolerance(
                    rel=4.5e-16,
                    reason="one rounding of the square root of the exact 9 of the "
                    "scaled sums",
                ),
            ),
            Limit(
                name="equal_values",
                text="equal positive values have no relative spread",
                inputs={"values": [7.25, 7.25, 7.25]},
                expected={"cv": 0.0},
                tolerance=Tolerance(
                    abs=0.0,
                    reason="the deviations of equal values from their mean are "
                    "exactly zero",
                ),
            ),
        ),
    ),
    validation="none: the definition of a sample statistic",
    formula_version=1,
    status="oracle only",
    conventions=(
        "a ratio scale: values not below zero, of a quantity with a true zero such "
        "as discharge (Dataplot); the coefficient of a stage above an arbitrary gauge "
        "zero or of a temperature in degrees Celsius changes with the datum and is "
        "not defined here for values below zero",
        "the divisor n - 1 of the standard deviation; the coefficient as a ratio",
        "the deviations from the mean, centred twice, on the sample divided by a "
        "power of two",
    ),
    traps={
        "singular_at_bound": "constraint case positive_mean-violated: the mean 0 "
        "of zeros is refused before the division",
        "gap_propagation": "type case values-nan_element: a gap is refused",
        "moment_cancellation": "limit exact_rational: a mean of 1e9 with a spread "
        "of 0.03",
    },
    oracles=(
        Oracle(
            kind="exact",
            description="the square of the coefficient in exact rational arithmetic "
            "(fractions)",
            test="tests/unit/test_formulas_characteristic.py (limit exact_rational)",
        ),
        Oracle(
            kind="established",
            description="scipy.stats.variation with ddof=1",
            test="tests/unit/test_formulas_characteristic.py "
            "(test_the_estimators_are_numpys_and_scipys)",
            conventions=(
                "scipy.stats.variation(ddof=1) is std(ddof=1) / mean, the spec's",
            ),
        ),
    ),
)


def coefficient_of_variation(
    values: NDArray[np.float64] | list[float] | tuple[float, ...],
) -> float:
    """Return the coefficient of variation of a sample, spec coefficient_of_variation.

    Parameters
    ----------
    values : array_like of float
        The sample, of a quantity with a true zero.

    Returns
    -------
    float
        Its coefficient of variation, a ratio.

    Raises
    ------
    InvalidParameterError
        If the spec refuses the sample: too short, all zero, with a value below
        zero or not finite.
    """
    x = checked_inputs(COEFFICIENT_OF_VARIATION, values=values)
    deviations, centre, _ = _deviations(x.array("values"))
    cv = _scaled_std(deviations) / centre
    return checked_outputs(COEFFICIENT_OF_VARIATION, {"cv": cv}).real("cv")


def _rational_skewness(run: Callable[..., Values]) -> None:
    for sample in _RATIONAL_SAMPLES:
        _, m2, m3 = _exact_moments(sample)
        assert_within(
            run(values=list(sample)).real("skewness"),
            math.copysign(math.sqrt(m3**2 / m2**3), m3),
            abs=1e-12,
            reason="the exact rational skewness, its square rounded once; the third "
            "moment of deviations of both signs loses digits to cancellation, by at "
            "most n ulp of the sum of their absolute cubes over m2**1.5",
        )


SKEWNESS: Final = FormulaSpec(
    name="fisher_pearson_skewness",
    title="Fisher-Pearson coefficient of skewness g1 of a sample",
    function="statystyk.aggregates.fisher_pearson_skewness",
    family="statistic",
    equation="g1 = m3 / m2**1.5 with m_k = sum((x - mean)**k) / n",
    latex=(
        r"g_1 = \frac{m_3}{m_2^{3/2}},\quad m_k = \frac{1}{n}\sum_i (x_i - "
        r"\bar{x})^k"
    ),
    variables=(
        _values(
            "The sample: the values of a calendar month over the years.", _ANY_VALUE
        ),
    ),
    outputs=(
        Output(
            name="skewness",
            unit="-",
            symbol="g_1",
            description="Fisher-Pearson coefficient of skewness.",
            physical=Range(),
        ),
    ),
    sources=(_NIST_SKEWNESS, _SCIPY_SKEW),
    constraints=(
        _enough(
            2,
            Source(
                citation=_NIST,
                locator="sect. 1.3.5.11: a sample of one value has no s",
                url="https://www.itl.nist.gov/div898/handbook/eda/section3/eda35b.htm",
            ),
        ),
        Constraint(
            name="values_not_all_equal",
            cls="precondition",
            check=lambda x: bool(np.ptp(x.array("values")) > 0.0),
            text="min(x) < max(x)",
            source=Source(
                citation=_NIST,
                locator="sect. 1.3.5.11: g1 divides by s**3, 0 for equal values",
                url="https://www.itl.nist.gov/div898/handbook/eda/section3/eda35b.htm",
            ),
            satisfied={"values": [5.0, 5.0, 5.0, 6.0]},
            violated={"values": [5.0, 5.0, 5.0, 5.0]},
        ),
    ),
    properties=Properties(
        units="homogeneous",
        scalings=(
            Scaling(
                name="unit_of_the_sample",
                inputs={"values": 1.0},
                outputs={},
                tolerance=_EXACT,
            ),
        ),
        symmetries=(
            Symmetry(
                name="mirror",
                text="the negated sample has the negated skewness",
                inputs=_mirrored,
                outputs=lambda out: {"skewness": -out.real("skewness")},
                tolerance=_EXACT,
            ),
        ),
        limits=(
            Limit(
                name="exact_rational",
                text="the skewness of the definition in exact rational arithmetic",
                check=_rational_skewness,
            ),
            Limit(
                name="symmetric_sample",
                text="a sample symmetric about its mean has no skewness",
                inputs={"values": [1.0, 2.0, 3.0, 4.0, 5.0]},
                expected={"skewness": 0.0},
                tolerance=Tolerance(
                    abs=0.0,
                    reason="the cubes of the opposite deviations -2, -1, 1, 2 cancel "
                    "exactly",
                ),
            ),
            Limit(
                name="one_positive_value",
                text="one value apart from n - 1 equal ones has the largest skewness "
                "of n values, (n - 2) / sqrt(n - 1)",
                inputs={"values": [5.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
                expected={"skewness": 8.0 / 3.0},
                tolerance=Tolerance(
                    rel=2e-15,
                    reason="the moments of the scaled sample are sums of a few exact "
                    "binary fractions; m2**1.5 and the division round a few times",
                ),
            ),
        ),
    ),
    validation="none: the definition of a sample statistic",
    formula_version=1,
    status="oracle only",
    conventions=(
        "the Fisher-Pearson coefficient g1 of NIST sect. 1.3.5.11, the moments with "
        "the divisor n (scipy.stats.skew with bias=True), not the adjusted "
        "G1 = sqrt(n (n - 1)) / (n - 2) g1 of flood frequency analysis (Bulletin 17B)",
        "the sample in any unit; the skewness without one",
        "the deviations from the mean, centred twice, on the sample divided by a "
        "power of two",
    ),
    traps={
        "singular_at_bound": "constraint case values_not_all_equal-violated: m2 = 0 "
        "of equal values is refused before the division by m2**1.5",
        "gap_propagation": "type case values-nan_element: a gap is refused",
        "moment_cancellation": "limit exact_rational: a mean of 1e9 with a spread "
        "of 0.03",
    },
    oracles=(
        Oracle(
            kind="exact",
            description="the skewness in exact rational arithmetic (fractions)",
            test="tests/unit/test_formulas_characteristic.py (limit exact_rational)",
        ),
        Oracle(
            kind="established",
            description="scipy.stats.skew with bias=True",
            test="tests/unit/test_formulas_characteristic.py "
            "(test_the_estimators_are_numpys_and_scipys)",
            conventions=("scipy.stats.skew(bias=True) is the spec's g1",),
        ),
    ),
)


def fisher_pearson_skewness(
    values: NDArray[np.float64] | list[float] | tuple[float, ...],
) -> float:
    """Return the skewness coefficient of a sample, spec fisher_pearson_skewness.

    Parameters
    ----------
    values : array_like of float
        The sample.

    Returns
    -------
    float
        Its Fisher-Pearson coefficient of skewness.

    Raises
    ------
    InvalidParameterError
        If the spec refuses the sample: too short, all equal or not finite.
    """
    x = checked_inputs(SKEWNESS, values=values)
    deviations, _, _ = _deviations(x.array("values"))
    squares = deviations * deviations
    # The cubes are products, rounded alike on every platform and negated exactly
    # with the sample; numpy.power may call a vector pow that is neither.
    m2 = float(np.mean(squares))
    m3 = float(np.mean(squares * deviations))
    skewness = m3 / m2**1.5
    return checked_outputs(SKEWNESS, {"skewness": skewness}).real("skewness")


def _rational_half_width(run: Callable[..., Values]) -> None:
    """Assert the half-width of three means against its rational closed form.

    Two degrees of freedom: F(t) = 1/2 + t / (2 sqrt(2 + t**2)), so the upper
    quantile of the tail (1 - c) / 2 is t with t**2 = 2 c**2 / (1 - c**2).
    """
    samples = ((9.0, 10.0, 11.0), (0.1, 0.2, 0.7), _RATIONAL_SAMPLES[3][:3])
    for sample in samples:
        for level in (0.5, 0.9, 0.95, 0.99):
            exact = Fraction(level)
            square = 2 * exact**2 / (1 - exact**2) * _exact_variance(sample) / 3
            assert_within(
                run(yearly_means=list(sample), confidence_level=level).real(
                    "half_width"
                ),
                math.sqrt(square),
                rel=1e-13,
                reason="the closed form of the t quantile of two degrees of freedom "
                "and the variance in exact rational arithmetic; scipy's quantile, an "
                "inversion of the incomplete beta function, is good to about 1e-14",
            )


def _closed_forms(run: Callable[..., Values]) -> None:
    """Assert the quantiles of one and four degrees of freedom in closed form.

    One degree: t = tan(pi c / 2); four: the trigonometric form of Hill (1970),
    t = 2 sqrt(cos(acos(sqrt(a)) / 3) / sqrt(a) - 1) with a = 1 - c**2.
    """
    for level in (0.5, 0.9, 0.95, 0.99, 0.999):
        one = math.tan(math.pi * level / 2)
        alpha = (1 + level) * (1 - level)
        four = 2 * math.sqrt(math.cos(math.acos(math.sqrt(alpha)) / 3) / alpha**0.5 - 1)
        for sample, quantile in (
            ((100.0, 102.0), one),
            ((1.0, 2.0, 3.0, 4.0, 5.0), four),
        ):
            k = len(sample)
            spread = math.sqrt(_exact_variance(sample))
            assert_within(
                run(yearly_means=list(sample), confidence_level=level).real(
                    "half_width"
                ),
                quantile * spread / math.sqrt(k),
                rel=1e-12,
                reason="the closed forms in floating point: tan and the cosine of a "
                "third of an arc cosine round a few ulp, magnified near a level of 1 "
                "by their slopes",
            )


MEAN_INTERVAL: Final = FormulaSpec(
    name="mean_interval_half_width",
    title="Half-width of the Student t confidence interval of a mean of yearly means",
    function="statystyk.aggregates.mean_interval_half_width",
    family="statistic",
    equation="h = t(1 - alpha/2, k - 1) s / sqrt(k) with alpha = 1 - c and "
    "s = sqrt(sum((m - mean(m))**2) / (k - 1)) of the k yearly means m",
    latex=(
        r"h = t_{1 - \alpha/2,\,k - 1}\,\frac{s}{\sqrt{k}},\quad \alpha = 1 - c,"
        r"\quad s = \sqrt{\frac{\sum_j (m_j - \bar{m})^2}{k - 1}}"
    ),
    variables=(
        Variable(
            name="yearly_means",
            symbol="m_j",
            unit=_UNIT,
            kind="real_array",
            description="Independent values: the means of a calendar month in the "
            "separate years.",
            physical=_ANY_VALUE,
            applicability="unstated",
            typical=_DAILY_FLOWS,
        ),
        Variable(
            name="confidence_level",
            symbol="c",
            unit="-",
            description="Confidence level of the two-sided interval.",
            physical=Range(
                low=0.0, high=1.0, low_inclusive=False, high_inclusive=False
            ),
            applicability="unstated",
            typical=Range(low=0.9, high=0.95, source=_CATALOG),
        ),
    ),
    outputs=(
        Output(
            name="half_width",
            unit=_UNIT,
            symbol="h",
            description="Half-width of the interval around the long-term mean.",
            physical=Range(low=0.0),
        ),
    ),
    sources=(_NIST_LIMITS, _STUDENT, _YEARLY_MEANS),
    constraints=(
        _enough(
            2,
            Source(
                citation=_NIST,
                locator="sect. 1.3.5.2: N - 1 degrees of freedom need two values",
                url="https://www.itl.nist.gov/div898/handbook/eda/section3/eda352.htm",
            ),
            "yearly_means",
        ),
    ),
    properties=Properties(
        units="homogeneous",
        monotonic={"confidence_level": 1},
        scalings=(
            Scaling(
                name="unit_of_the_sample",
                inputs={"yearly_means": 1.0},
                outputs={"half_width": 1.0},
                tolerance=_EXACT,
            ),
        ),
        symmetries=(
            Symmetry(
                name="mirror",
                text="the negated means have the same half-width",
                inputs=lambda x: {
                    "yearly_means": -x.array("yearly_means"),
                    "confidence_level": x.real("confidence_level"),
                },
                outputs=lambda out: {"half_width": out.real("half_width")},
                tolerance=_EXACT,
            ),
        ),
        limits=(
            Limit(
                name="exact_rational",
                text="three means, two degrees of freedom: the closed-form quantile "
                "and the variance in exact rational arithmetic",
                check=_rational_half_width,
            ),
            Limit(
                name="closed_forms",
                text="one and four degrees of freedom: the quantiles tan(pi c / 2) "
                "and the trigonometric form of Hill (1970)",
                check=_closed_forms,
            ),
            Limit(
                name="equal_means",
                text="equal yearly means give an interval of no width",
                inputs={"yearly_means": [12.5, 12.5, 12.5]},
                expected={"half_width": 0.0},
                tolerance=Tolerance(
                    abs=0.0,
                    reason="the deviations of equal values from their mean are "
                    "exactly zero",
                ),
            ),
        ),
    ),
    validation="none: an interval estimate; the coverage holds for independent, about "
    "normal yearly means (Student 1908)",
    formula_version=1,
    status="referenced",
    conventions=(
        "two-sided, the upper quantile of the tail (1 - c) / 2 by scipy.stats.t.isf, "
        "the tail kept exact up to the largest level below 1",
        "s with the divisor k - 1, of the yearly means centred twice on their values "
        "divided by a power of two",
        "the interval of the long-term mean of a month is its mean of all values "
        "+- h (calculate_monthly_statistics, ADR-0049), not clipped at zero",
    ),
    assumptions=(
        "the yearly means of a month are independent and about normal; its daily "
        "values are not independent (ADR-0049)",
    ),
    traps={
        "singular_at_bound": "test_a_level_next_to_one_has_a_finite_half_width: the "
        "quantile grows without bound as c nears 1; at the largest float below 1 "
        "the tail 1 - c is exact and the half-width finite",
        "gap_propagation": "type case yearly_means-nan_element: a gap is refused",
        "moment_cancellation": "limit exact_rational: yearly means of 1e9 with a "
        "spread of 0.003",
    },
    reference_cases=("tests/fixtures/formulas/characteristic-cases.json",),
    oracles=(
        Oracle(
            kind="exact",
            description="the closed-form quantile of two degrees of freedom and the "
            "variance in exact rational arithmetic (fractions)",
            test="tests/unit/test_formulas_characteristic.py (limit exact_rational)",
        ),
        Oracle(
            kind="algorithm",
            description="the closed-form quantiles of one and four degrees of "
            "freedom against scipy's inversion of the incomplete beta function",
            test="tests/unit/test_formulas_characteristic.py (limit closed_forms)",
            conventions=(
                "both the upper quantile of the tail (1 - c) / 2 of Student's t",
            ),
        ),
    ),
)


def mean_interval_half_width(
    yearly_means: NDArray[np.float64] | list[float] | tuple[float, ...],
    confidence_level: float,
) -> float:
    """Return the half-width of the interval of a mean, spec mean_interval_half_width.

    Parameters
    ----------
    yearly_means : array_like of float
        Independent values: the means of a month in the separate years.
    confidence_level : float
        Confidence level of the two-sided interval.

    Returns
    -------
    float
        The half-width of the confidence interval of their mean.

    Raises
    ------
    InvalidParameterError
        If the spec refuses the inputs: too few means, a level outside its range or
        a value not finite.
    """
    x = checked_inputs(
        MEAN_INTERVAL, yearly_means=yearly_means, confidence_level=confidence_level
    )
    means = x.array("yearly_means")
    deviations, _, exponent = _deviations(means)
    tail = (1.0 - x.real("confidence_level")) / 2.0
    quantile = float(t_dist.isf(tail, means.size - 1))
    half_width = math.ldexp(
        quantile * _scaled_std(deviations) / math.sqrt(means.size), exponent
    )
    return checked_outputs(MEAN_INTERVAL, {"half_width": half_width}).real("half_width")


_UNDEFINED: Final = frozenset({"precondition_failed", "outside_physical_range"})
"""The refusals that leave a month's estimate undefined (``NaN``)."""
_LEVEL_PROBE: Final = (0.0, 1.0)
"""Yearly means the spec of the interval accepts, to check a level by it alone."""


def _defined(function: Callable[..., float], **inputs: object) -> float:
    """Return the estimate, ``NaN`` where its spec refuses the month's values."""
    try:
        return function(**inputs)
    except InvalidParameterError as refused:
        if (refused.details or {}).get("reason") in _UNDEFINED:
            return math.nan
        raise


def months_with_a_mean(
    dates: NDArray[np.datetime64],
) -> tuple[NDArray[np.datetime64], NDArray[np.bool_]]:
    """Tell which months of a daily series have days enough for a mean (Tier B).

    A month has a mean with fewer than 11 days missing and fewer than 5 missing in a
    row (WMO-No. 1203, 4.4.1); the days before the first and after the last date of the
    series count as missing.

    Parameters
    ----------
    dates : NDArray
        The days with a value (``datetime64``), in any order.

    Returns
    -------
    tuple of NDArray
        The months of the years with a value (``datetime64[M]``), ascending, and
        whether each has a mean.
    """
    days = np.unique(np.asarray(dates).astype("datetime64[D]"))
    months, first, counts = np.unique(
        days.astype("datetime64[M]"), return_index=True, return_counts=True
    )
    start = months.astype("datetime64[D]").astype(np.int64)
    after = (months + np.timedelta64(1, "M")).astype("datetime64[D]").astype(np.int64)
    number = days.astype(np.int64)
    # the days missing before each day of a month, and after its last one
    before = np.diff(number, prepend=number[:1]) - 1
    before[first] = number[first] - start
    longest = np.maximum(
        np.maximum.reduceat(before, first), after - 1 - number[first + counts - 1]
    )
    missing = after - start - counts
    enough = (missing < int(_MISSING_DAYS.value)) & (longest < int(_MISSING_RUN.value))
    return months, np.asarray(enough, dtype=np.bool_)


def calculate_monthly_statistics(
    daily_values: NDArray[np.float64],
    dates: NDArray[np.datetime64],
    confidence_level: float = 0.95,
) -> MonthlyStatistics:
    """Compute monthly statistics with t-Student confidence intervals.

    All values of a calendar month (over all years) form one sample of the maximum,
    mean, median and minimum, of the standard deviation (spec
    ``sample_standard_deviation``), the coefficient of variation (spec
    ``coefficient_of_variation``) and the skewness (spec ``fisher_pearson_skewness``).
    The confidence interval of the long-term mean of the month is the mean of all
    its values ± the half-width of spec ``mean_interval_half_width`` on the means of
    the month in the separate calendar years, one value per year, since the daily
    values of a month are strongly autocorrelated and not independent (the method
    of batch means, ADR-0049). A year whose month lacks 11 days or 5 in a row has no
    mean there (:func:`months_with_a_mean`): one day would weigh as much as a whole
    month. The interval is not clipped: a stage below its
    gauge's zero, or a mean poorly known, has a lower limit below zero.

    Parameters
    ----------
    daily_values : NDArray[np.float64]
        Daily flow or stage values.
    dates : NDArray
        Corresponding dates (dtype datetime64[D]).
    confidence_level : float, optional
        Confidence level for CI, by default 0.95. Must be in (0, 1).

    Returns
    -------
    MonthlyStatistics
        Monthly statistics including CV, skewness, and CI.

    Raises
    ------
    InvalidParameterError
        If spec ``mean_interval_half_width`` refuses confidence_level (outside the
        open interval (0, 1), not finite or not a number), or if some calendar month
        has no value (``details["missing_months"]`` lists them). Both errors are
        also ``ValueError``.

    Notes
    -----
    An entry a spec refuses for the values of a month is ``NaN`` (no warning is
    issued), while the maximum, mean, median and minimum are computed: a month with
    a single value has no standard deviation, coefficient of variation or skewness;
    a month with days enough for a mean in fewer than two years has no confidence
    interval; a month with a value below zero or with values all zero
    has no coefficient of variation (it is defined for a quantity with a true zero);
    a month of equal values has no skewness. Before 0.8.0 the interval of a month
    with one value was reported as the zero-width interval ``[mean, mean]``. Before
    0.9.0 the interval was built on the n daily values, as if they were independent,
    3 to 25 times too narrow; its lower limit was raised to zero, above the mean of
    a month of stages below the gauge's zero; the coefficient of variation of a mean
    of zero was 0 and that of values below zero a number; and the largest level
    below 1 gave an infinite upper limit.

    References
    ----------
    Student (1908): The probable error of a mean. Biometrika 6(1), 1-25.
    """
    level = checked_inputs(
        MEAN_INTERVAL, yearly_means=_LEVEL_PROBE, confidence_level=confidence_level
    ).real("confidence_level")
    values = np.asarray(daily_values, dtype=np.float64)
    year_months = dates.astype("datetime64[M]")
    months = year_months.astype(int) % 12 + 1
    known, enough = months_with_a_mean(dates)
    with_mean = known[enough]

    counts = np.bincount(months, minlength=13)[1:]  # observations of month 1..12
    missing = [month for month in range(1, 13) if counts[month - 1] == 0]
    if missing:
        raise InvalidParameterError(
            "Monthly statistics need values in every calendar month; "
            f"no values in month(s): {', '.join(str(month) for month in missing)}",
            details={"missing_months": missing},
            hint="Provide a series that covers at least one full year.",
        )

    max_vals = np.empty(12, dtype=np.float64)
    mean_vals = np.empty(12, dtype=np.float64)
    median_vals = np.empty(12, dtype=np.float64)
    min_vals = np.empty(12, dtype=np.float64)
    std_vals = np.empty(12, dtype=np.float64)
    cv_vals = np.empty(12, dtype=np.float64)
    skew_vals = np.empty(12, dtype=np.float64)
    ci_lo = np.empty(12, dtype=np.float64)
    ci_hi = np.empty(12, dtype=np.float64)

    for i, m in enumerate(range(1, 13)):
        mask = months == m
        month_vals = values[mask]
        max_vals[i] = np.max(month_vals)
        mean_vals[i] = np.mean(month_vals)
        median_vals[i] = np.median(month_vals)
        min_vals[i] = np.min(month_vals)
        std_vals[i] = _defined(sample_standard_deviation, values=month_vals)
        cv_vals[i] = _defined(coefficient_of_variation, values=month_vals)
        skew_vals[i] = _defined(fisher_pearson_skewness, values=month_vals)

        # the interval from the means of the month in the separate years
        of_month = year_months[mask]
        yearly = np.array(
            [
                np.mean(month_vals[of_month == month])
                for month in with_mean[with_mean.astype(int) % 12 == i]
            ]
        )
        half_width = (
            _defined(
                mean_interval_half_width, yearly_means=yearly, confidence_level=level
            )
            if yearly.size
            else math.nan
        )
        ci_lo[i] = mean_vals[i] - half_width
        ci_hi[i] = mean_vals[i] + half_width

    return MonthlyStatistics(
        months=np.arange(1, 13, dtype=np.float64),
        max_values=max_vals,
        mean_values=mean_vals,
        median_values=median_vals,
        min_values=min_vals,
        std_values=std_vals,
        cv_values=cv_vals,
        skewness_values=skew_vals,
        ci_lower=ci_lo,
        ci_upper=ci_hi,
        confidence_level=level,
    )


SPECS: Final = (STANDARD_DEVIATION, COEFFICIENT_OF_VARIATION, SKEWNESS, MEAN_INTERVAL)
"""The Tier A formulas of the module, in the order of ``docs/FORMULAS.md``."""

_ROCZNIK: Final = Source(
    citation="IMGW-PIB (2023). Rocznik Hydrologiczny 2022",
    locator="pp. 5-8: WQ, SQ, NQ the largest, mean and smallest value of a month, of "
    "the half-years Zima XI-IV and Lato V-X and of the year Rok XI-X; WWQ, SWQ, SSQ, "
    "SNQ, NNQ of a period; 'Wartości ekstremalne opracowane zostały na podstawie "
    "wszystkich dostępnych pomiarów i obserwacji' (p. 7)",
    url="https://danepubliczne.imgw.pl/data/dane_pomiarowo_obserwacyjne/Roczniki/"
    "Rocznik%20hydrologiczny/Rocznik%20Hydrologiczny%202022.pdf",
)

TIER_B: Final[tuple[TierBSpec, ...]] = (
    TierBSpec(
        name="daily_statistics",
        function="statystyk.aggregates.calculate_daily_statistics",
        definition="The maximum, mean, median, minimum and number of the values of "
        "each day of the hydrological year over the years.",
        convention="Days counted from 1 November (TIER_B hydrological_day_of_year): "
        "after 28 February a day pools two adjacent calendar dates of leap and common "
        "years (day 121: 29 February and 1 March) and day 366 holds leap years only; "
        "every value counts, a NaN makes its day's statistics NaN.",
        source=_ROCZNIK,
    ),
    TierBSpec(
        name="monthly_statistics",
        function="statystyk.aggregates.calculate_monthly_statistics",
        definition="The maximum, mean, median and minimum of all values of each "
        "calendar month; their standard deviation, coefficient of variation and "
        "skewness by the specs; the interval of the month's long-term mean, its mean "
        "+- the half-width of spec mean_interval_half_width on its yearly means, those "
        "of the years with days enough (months_with_a_mean).",
        convention="Calendar months and years; an estimate whose spec refuses the "
        "month's values is NaN; the interval is centred on the mean of all values "
        "of the month (ADR-0049) and not clipped.",
        source=_YEARLY_MEANS,
    ),
    TierBSpec(
        name="months_with_a_mean",
        function="statystyk.aggregates.months_with_a_mean",
        definition="The months of a daily series that have a mean: fewer than 11 days "
        "without a value and fewer than 5 in a row.",
        convention="WMO's rule of a monthly mean, as Meteorolog applies it to climate "
        "series; a day outside the series counts as missing. It decides only which "
        "years the interval of a month's long-term mean counts; every value enters "
        "the other statistics of the month.",
        source=_WMO_MISSING,
        constants=(_MISSING_DAYS, _MISSING_RUN),
    ),
)
"""The calendar aggregations of the module (CMP-2.2)."""

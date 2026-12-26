"""Helpers shared by the operations of the analysis groups.

Private module (not part of the public operation layer). It holds what the operations
of ``stats``, ``hydrometrics`` and ``network`` need:

* loading a series from inline values or a file, dropping its missing values with a
  notice (:func:`load_valid_series`) and requiring a minimum number of observations
  (:func:`require_count`) or a value at all (:func:`require_values`);
* the reference period of a dated series: the hydrological years ``first_year`` to
  ``last_year`` (:func:`check_years`, :func:`select_years`) and the notice of a period
  shorter than the recommended 30 years (:func:`reference_period_notices`);
* the annual extremes of the years that count and the notices of the others
  (:func:`extremes_of_years`, :func:`year_notices`);
* the checks the catalog applies to options (:func:`check_choice`,
  :func:`check_open_unit_interval`), repeated here because the operations are also
  called directly from Python, without the catalog in front of them.
"""

from __future__ import annotations

import math
import os
from collections.abc import Sequence
from typing import Any, Literal

import numpy as np
from numpy.typing import NDArray
from szkarpawa import CalculationError, InvalidParameterError, Notice

from statystyk._hydrological_year import (
    AnnualExtremes,
    YearLeftOut,
    annual_extremes,
    hydrological_year,
    record_cut_years,
)
from statystyk.catalog.inputs import Series, load_series
from statystyk.catalog.notices import notice
from statystyk.half_years import HalfYearLeftOut

__all__ = [
    "MIN_REFERENCE_YEARS",
    "check_choice",
    "check_open_unit_interval",
    "check_years",
    "dates_of",
    "drop_missing",
    "extremes_of_years",
    "load_valid_series",
    "reference_period_notices",
    "require_count",
    "require_values",
    "select_years",
    "year_notices",
]

MIN_REFERENCE_YEARS = 30
"""Recommended shortest reference period [years]: a climatological standard normal
(WMO-No. 1203, 2017) and the minimum for characteristic values."""


def check_choice(option: str, value: str, allowed: Sequence[str]) -> str:
    """Require ``value`` to be one of ``allowed``.

    Parameters
    ----------
    option : str
        Name of the option (reported in ``details``).
    value : str
        Value to check.
    allowed : sequence of str
        Allowed values.

    Returns
    -------
    str
        ``value``, unchanged.

    Raises
    ------
    InvalidParameterError
        If ``value`` is not allowed (``details``: ``option``, ``reason="not_allowed"``,
        ``allowed``, ``value``).
    """
    if value not in allowed:
        listed = ", ".join(allowed)
        raise InvalidParameterError(
            f"Option {option!r}: {value!r} is not one of: {listed}",
            details={
                "option": option,
                "reason": "not_allowed",
                "allowed": list(allowed),
                "value": str(value),
            },
            hint=f"Allowed values: {listed}.",
        )
    return value


def check_open_unit_interval(option: str, value: float) -> float:
    """Require ``0 < value < 1`` (a probability that is neither 0 nor 1).

    Parameters
    ----------
    option : str
        Name of the option (reported in ``details``).
    value : float
        Value to check.

    Returns
    -------
    float
        ``value`` as a ``float``.

    Raises
    ------
    InvalidParameterError
        If ``value`` is not a finite number in the open interval ``(0, 1)``
        (``details``: ``option``, ``reason``, ``value``).
    """
    try:
        number = float(value)
    except (TypeError, ValueError):
        number = math.nan
    if not (math.isfinite(number) and 0.0 < number < 1.0):
        raise InvalidParameterError(
            f"Option {option!r}: must be a number in the open interval (0, 1), "
            f"got {value!r}",
            details={"option": option, "reason": "out_of_range", "value": str(value)},
        )
    return number


def drop_missing(series: Series) -> tuple[Series, list[Notice]]:
    """Remove the missing values (``NaN``) of a series.

    Parameters
    ----------
    series : Series
        Series as loaded by :func:`statystyk.catalog.inputs.load_series`.

    Returns
    -------
    Series
        The series without missing values (dates stay aligned).
    list of Notice
        One ``missing_values_removed`` warning when values were removed (details
        ``missing``, ``total`` and ``first_date``, the date of the first missing value
        or ``None`` for a series without dates), else empty.

    Raises
    ------
    CalculationError
        If every value is missing.
    """
    missing = series.n_missing
    if missing == 0:
        return series, []
    if missing == len(series):
        raise CalculationError(
            f"All {missing} values of the series are missing; nothing to analyse",
            details={"n_values": len(series), "n_missing": missing},
            hint="Check the value column: it holds no numbers.",
        )
    first_date: str | None = None
    if series.dates is not None:
        first = int(np.flatnonzero(np.isnan(series.values))[0])
        first_date = str(series.dates[first])
    removed = notice(
        "missing_values_removed",
        missing=missing,
        total=len(series),
        first_date=first_date,
    )
    return series.without_missing(), [removed]


def load_valid_series(
    *,
    values: Sequence[object] | NDArray[Any] | None = None,
    dates: Sequence[object] | NDArray[Any] | None = None,
    years: Sequence[object] | NDArray[Any] | None = None,
    input_file: str | os.PathLike[str] | None = None,
    value_column: str | None = None,
    date_column: str | None = None,
    year_column: str | None = None,
    require_dates: bool = False,
) -> tuple[Series, list[Notice]]:
    """Load a series from inline values or a file and drop its missing values.

    Parameters
    ----------
    values, dates, years, input_file, value_column, date_column, year_column
        Source of the series, see :func:`statystyk.catalog.inputs.load_series`.
    require_dates : bool, optional
        Require dates (inline ``dates`` or ``date_column``), by default ``False``.

    Returns
    -------
    Series
        Series without missing values (its dates or years stay aligned).
    list of Notice
        Notice about the removed missing values, if any.

    Raises
    ------
    InvalidParameterError, NotFoundError, InputDataError
        As raised by :func:`statystyk.catalog.inputs.load_series`.
    CalculationError
        If every value of the series is missing.
    """
    series = load_series(
        values=values,
        dates=dates,
        years=years,
        input_file=input_file,
        value_column=value_column,
        date_column=date_column,
        year_column=year_column,
        require_dates=require_dates,
    )
    return drop_missing(series)


def require_count(count: int, minimum: int, what: str, *, unit: str = "values") -> None:
    """Require a minimum number of observations.

    Parameters
    ----------
    count : int
        Number of observations available.
    minimum : int
        Smallest number the computation can work with.
    what : str
        Name of the computation for the message (``"Mann-Kendall test"``).
    unit : str, optional
        What is counted (``"values"``, ``"annual maxima"``...).

    Raises
    ------
    CalculationError
        If ``count < minimum`` (``details``: ``count``, ``minimum``).
    """
    if count < minimum:
        raise CalculationError(
            f"{what} needs at least {minimum} {unit}, got {count}",
            details={"count": count, "minimum": minimum},
            hint="Provide a longer series.",
        )


def require_values(series: Series) -> Series:
    """Require at least one value in a series that keeps its missing values.

    Parameters
    ----------
    series : Series
        Series as loaded by :func:`statystyk.catalog.inputs.load_series`.

    Returns
    -------
    Series
        ``series``, unchanged.

    Raises
    ------
    CalculationError
        If every value is missing (``details``: ``n_values``, ``n_missing``).
    """
    if series.n_missing == len(series):
        raise CalculationError(
            f"All {len(series)} values of the series are missing; nothing to analyse",
            details={"n_values": len(series), "n_missing": series.n_missing},
            hint="Check the value column: it holds no numbers.",
        )
    return series


def check_years(first_year: int | None, last_year: int | None) -> None:
    """Require ``first_year`` not after ``last_year`` when both are given.

    Raises
    ------
    InvalidParameterError
        If ``first_year > last_year`` (``details``: ``option`` ``first_year``,
        ``reason`` ``out_of_range``, ``first_year``, ``last_year``).
    """
    if first_year is not None and last_year is not None and first_year > last_year:
        raise InvalidParameterError(
            f"Option 'first_year' ({first_year}) is after 'last_year' ({last_year})",
            details={
                "option": "first_year",
                "reason": "out_of_range",
                "first_year": first_year,
                "last_year": last_year,
            },
            hint="Give the first hydrological year of the period, then the last.",
        )


def in_years(first_year: int | None, last_year: int | None) -> str:
    """Return the hydrological years of a message, open at an end that is not given."""
    if first_year is None and last_year is None:
        return ""
    if last_year is None:
        return f" in the hydrological years from {first_year}"
    if first_year is None:
        return f" in the hydrological years to {last_year}"
    return f" in the hydrological years {first_year} to {last_year}"


def select_years(
    series: Series, first_year: int | None, last_year: int | None
) -> Series:
    """Keep the hydrological years ``first_year`` to ``last_year`` of a dated series.

    A hydrological year runs from 1 November to 31 October and is named after the
    year in which it ends. A missing bound keeps the years on that side.

    Parameters
    ----------
    series : Series
        A series with dates; it may hold missing values (``NaN``).
    first_year, last_year : int or None
        First and last hydrological year to keep.

    Returns
    -------
    Series
        The values and dates of those years, missing values kept.

    Raises
    ------
    InvalidParameterError
        If ``first_year`` is after ``last_year``.
    CalculationError
        If no day of those years has a value (``details.reason``
        ``no_values_in_period``, ``first_year``, ``last_year`` and ``available``,
        the first and last year with a value).
    """
    check_years(first_year, last_year)
    if series.dates is None:
        raise InvalidParameterError(
            "The series has no dates",
            details={"option": "dates", "reason": "missing_option"},
        )
    years = hydrological_year(series.dates)
    keep = np.ones(len(series), dtype=bool)
    if first_year is not None:
        keep &= years >= first_year
    if last_year is not None:
        keep &= years <= last_year
    known = ~np.isnan(series.values)
    if not (keep & known).any():
        present = years[known]
        available = [int(present.min()), int(present.max())] if present.size else None
        raise CalculationError(
            f"No value{in_years(first_year, last_year)}",
            details={
                "reason": "no_values_in_period",
                "first_year": first_year,
                "last_year": last_year,
                "available": available,
            },
            hint="Choose hydrological years that the series covers.",
        )
    if keep.all():
        return series
    return Series(
        values=series.values[keep], dates=series.dates[keep], source=series.source
    )


def reference_period_notices(
    period_years: int, first_year: int, last_year: int
) -> list[Notice]:
    """Return the notice of a reference period shorter than 30 years, if it is.

    Parameters
    ----------
    period_years : int
        Hydrological years with a value in the period.
    first_year, last_year : int
        The period.

    Returns
    -------
    list of Notice
        One ``short_reference_period`` notice (level ``info``) when ``period_years``
        is below :data:`MIN_REFERENCE_YEARS`, else none.
    """
    if period_years >= MIN_REFERENCE_YEARS:
        return []
    return [
        notice(
            "short_reference_period",
            years=period_years,
            first_year=first_year,
            last_year=last_year,
            minimum=MIN_REFERENCE_YEARS,
        )
    ]


def dates_of(series: Series) -> NDArray[np.datetime64]:
    """Return the dates of a series loaded with ``require_dates=True``.

    Parameters
    ----------
    series : Series
        The series.

    Returns
    -------
    NDArray[np.datetime64]
        Its dates.

    Raises
    ------
    InvalidParameterError
        If the series has no dates.
    """
    if series.dates is None:
        raise InvalidParameterError(
            "The series has no dates",
            details={"option": "dates", "reason": "missing_option"},
        )
    return series.dates


def extremes_of_years(
    record: Series,
    chosen: Series,
    statistic: Literal["max", "min"],
    min_year_days: int,
) -> tuple[AnnualExtremes, list[Notice]]:
    """Return the annual extremes of the chosen years and what the user must know.

    Parameters
    ----------
    record : Series
        The dated series as loaded, without its missing values: its ends tell which
        years are cut.
    chosen : Series
        Its years to take (:func:`select_years`).
    statistic : {"max", "min"}
        The annual maximum or minimum.
    min_year_days : int
        The least number of days with a value of a year that counts.

    Returns
    -------
    AnnualExtremes
        The years that count with their extremes, and those left out
        (:func:`~statystyk._hydrological_year.annual_extremes`).
    list of Notice
        The notices of the years (:func:`year_notices`).
    """
    days = dates_of(record)
    extremes = annual_extremes(
        chosen.values,
        dates_of(chosen),
        statistic,
        min_year_days=min_year_days,
        cut_years=record_cut_years(days),
    )
    return extremes, year_notices(extremes, statistic, days, min_year_days)


def unnamed_time_notices(series: Series, *, annual: bool) -> list[Notice]:
    """Return what a time that no option names says against the use of a file's rows.

    Parameters
    ----------
    series : Series
        A series without dates and years.
    annual : bool
        Whether each value is taken as the one of its year.

    Returns
    -------
    list of Notice
        ``several_values_a_year`` when ``annual`` values repeat their year, or have
        dates and are more than two a year (the maxima of calendar years may fall twice
        in a hydrological one); ``rows_not_in_time_order`` when a row is earlier than
        the one before.
    """
    time = series.unnamed_time
    if time is None:
        return []
    labels = time.labels
    dated = labels.dtype.kind == "M"
    years = np.unique(hydrological_year(labels) if dated else labels).size
    notices: list[Notice] = []
    if annual and labels.size > (2 * years if dated else years):
        notices.append(
            notice(
                "several_values_a_year",
                column=time.column,
                rows=int(labels.size),
                years=int(years),
            )
        )
    earlier = np.flatnonzero(labels[1:] < labels[:-1])
    if earlier.size:
        notices.append(
            notice(
                "rows_not_in_time_order", column=time.column, row=int(earlier[0]) + 2
            )
        )
    return notices


def year_notices(
    extremes: AnnualExtremes,
    statistic: Literal["max", "min"],
    record_days: NDArray[np.datetime64],
    min_year_days: int,
) -> list[Notice]:
    """Return the notices about the years used and left out.

    The years the record cuts (``record_cuts_years``), those with too few days
    (``short_years_left_out``), those used with days missing
    (``years_with_missing_days``), and years left out whose extreme goes beyond every
    year used (``extreme_left_out``).
    """
    notices: list[Notice] = []
    cut = [item.year for item in extremes.left_out if item.cut]
    short = [item.year for item in extremes.left_out if not item.cut]
    if cut:
        notices.append(
            notice(
                "record_cuts_years",
                years=cut,
                first_date=str(record_days.min()),
                last_date=str(record_days.max()),
            )
        )
    if short:
        notices.append(
            notice(
                "short_years_left_out",
                count=len(short),
                minimum=min_year_days,
                years=short,
            )
        )
    gaps = extremes.with_missing_days
    if gaps:
        notices.append(
            notice(
                "years_with_missing_days",
                count=len(gaps),
                total=len(extremes.years),
                years=[item.year for item in gaps],
                days_with_data=[item.days_with_data for item in gaps],
                fewest_days=min(item.days_with_data for item in gaps),
            )
        )
    beyond = _beyond(extremes.values, extremes.left_out, statistic)
    if beyond:
        notices.append(
            _extreme_left_out(
                beyond, statistic, [item.days_with_data for item in beyond]
            )
        )
    return notices


def half_year_notices(
    left_out: Sequence[HalfYearLeftOut],
    used: NDArray[np.float64],
    statistic: Literal["max", "min"],
) -> list[Notice]:
    """Return the notices about the years left out for a missing half-year.

    The years (``years_with_one_half_left_out``) and those whose known half-year goes
    beyond every value ``used`` (``extreme_left_out``; the days with a value are not
    known).
    """
    if not left_out:
        return []
    notices = [
        notice(
            "years_with_one_half_left_out",
            count=len(left_out),
            statistic=statistic,
            years=[item.year for item in left_out],
        )
    ]
    beyond = _beyond(used, left_out, statistic)
    if beyond:
        notices.append(_extreme_left_out(beyond, statistic, None))
    return notices


def _beyond[Year: (YearLeftOut, HalfYearLeftOut)](
    values: NDArray[np.float64],
    left_out: Sequence[Year],
    statistic: Literal["max", "min"],
) -> list[Year]:
    """Return the years left out that are more extreme than every value used."""
    if not values.size:
        return []
    if statistic == "max":
        highest = float(values.max())
        return [item for item in left_out if item.value > highest]
    lowest = float(values.min())
    return [item for item in left_out if item.value < lowest]


def _extreme_left_out(
    years: Sequence[YearLeftOut] | Sequence[HalfYearLeftOut],
    statistic: Literal["max", "min"],
    days_with_data: list[int] | None,
) -> Notice:
    return notice(
        "extreme_left_out",
        statistic=statistic,
        years=[item.year for item in years],
        values=[item.value for item in years],
        dates=[item.date for item in years],
        days_with_data=days_with_data,
    )

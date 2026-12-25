"""Operations of the group ``aggregate``: daily and monthly statistics of a series.

``aggregate daily`` gives the statistics of each day of the hydrological year over the
years of a dated series, ``aggregate monthly`` those of each calendar month with the
confidence interval of its long-term mean (:mod:`statystyk.aggregates`). Each
operation loads its series from inline values or from a file
(:func:`statystyk.catalog.inputs.load_series`) and drops missing values with a notice;
the functions are re-exported by :mod:`statystyk.operations`.
"""

from __future__ import annotations

import os
from collections.abc import Sequence

import numpy as np
from szkarpawa import CalculationError, OperationOutput, capture_warnings, cite

from statystyk.aggregates import (
    DailyStatistics,
    MonthlyStatistics,
    calculate_daily_statistics,
    calculate_monthly_statistics,
    months_with_a_mean,
)
from statystyk.catalog.notices import notice
from statystyk.operations._analysis import (
    check_open_unit_interval,
    dates_of,
    load_valid_series,
)

__all__ = ["aggregate_daily", "aggregate_monthly"]

_NUMERIC_WARNINGS: tuple[type[Warning], ...] = (UserWarning, RuntimeWarning)


def aggregate_daily(
    *,
    values: Sequence[float] | None = None,
    dates: Sequence[str] | None = None,
    input_file: str | os.PathLike[str] | None = None,
    value_column: str | None = None,
    date_column: str | None = None,
    attribution: list[str] | None = None,
) -> OperationOutput:
    """Statistics per day of the hydrological year (``aggregate daily``).

    For every day of the hydrological year (1 = 1 November) gives the maximum, mean,
    median, minimum and number of observations over all years of the series
    (:func:`statystyk.aggregates.calculate_daily_statistics`). The days are counted,
    not dated: from 1 March a leap year's days are one higher than a common year's,
    so a day after 28 February pools two calendar dates and day 366 holds the leap
    years only.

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
    attribution : list of str, optional
        Lines of the providers of the series (ADR-0028); the envelope carries them,
        with those of ``input_file``.

    Returns
    -------
    OperationOutput
        ``result`` is a :class:`~statystyk.aggregates.DailyStatistics`; the notices
        report removed missing values.

    Raises
    ------
    InvalidParameterError
        If the series options are inconsistent.
    NotFoundError, InputDataError
        If the file does not exist or cannot be read.
    CalculationError
        If every value is missing.
    """
    cite(attribution)
    series, notices = load_valid_series(
        values=values,
        dates=dates,
        input_file=input_file,
        value_column=value_column,
        date_column=date_column,
        require_dates=True,
    )
    result: DailyStatistics = calculate_daily_statistics(
        series.values, dates_of(series)
    )
    return OperationOutput(result, notices)


def aggregate_monthly(
    *,
    values: Sequence[float] | None = None,
    dates: Sequence[str] | None = None,
    input_file: str | os.PathLike[str] | None = None,
    value_column: str | None = None,
    date_column: str | None = None,
    confidence_level: float = 0.95,
    attribution: list[str] | None = None,
) -> OperationOutput:
    """Monthly statistics with a confidence interval (``aggregate monthly``).

    Per calendar month (1-12) gives the maximum, mean, median, minimum, standard
    deviation (``ddof=1``), coefficient of variation, skewness of all values of that
    month and the t-Student confidence interval of its long-term mean, built on the
    means of the month in the years with days enough for one
    (:func:`statystyk.aggregates.calculate_monthly_statistics`). The series must hold
    values in every calendar month.

    Parameters
    ----------
    values : sequence of float, optional
        Inline values in time order; needs ``dates``.
    dates : sequence of str, optional
        ISO dates ``YYYY-MM-DD``, strictly increasing, one per value.
    input_file : str or os.PathLike, optional
        CSV or JSON file with the series (instead of ``values`` and ``dates``).
    value_column : str, optional
        Column of ``input_file`` with the values.
    date_column : str, optional
        Column of ``input_file`` with the dates.
    confidence_level : float, optional
        Confidence level of the interval, in (0, 1), by default 0.95.
    attribution : list of str, optional
        Lines of the providers of the series (ADR-0028); the envelope carries them,
        with those of ``input_file``.

    Returns
    -------
    OperationOutput
        ``result`` is a :class:`~statystyk.aggregates.MonthlyStatistics`; the notices
        report removed missing values, months with a single value (they have no
        standard deviation, coefficient of variation, skewness or confidence
        interval: ``None`` in JSON), months with more values but all of one year
        (no confidence interval), years left out of the interval because their
        month lacks 11 days or 5 in a row, and numerical warnings. A month with a value
        below zero or with values all zero has no coefficient of variation
        (``None``): it is defined for a quantity with a true zero.

    Raises
    ------
    InvalidParameterError
        If the series options are inconsistent or ``confidence_level`` is outside
        (0, 1).
    NotFoundError, InputDataError
        If the file does not exist or cannot be read.
    CalculationError
        If every value is missing or a calendar month has no value
        (``details.missing_months``).
    """
    cite(attribution)
    confidence = check_open_unit_interval("confidence_level", confidence_level)
    series, notices = load_valid_series(
        values=values,
        dates=dates,
        input_file=input_file,
        value_column=value_column,
        date_column=date_column,
        require_dates=True,
    )
    dates_array = dates_of(series)
    months = dates_array.astype("datetime64[M]").astype(int) % 12 + 1
    # The library rejects a series without a month as an invalid parameter; as a
    # series that is too short (like require_count) it is a calculation error here.
    counts = np.bincount(months, minlength=13)[1:]  # observations of month 1..12
    absent = [month for month in range(1, 13) if counts[month - 1] == 0]
    if absent:
        raise CalculationError(
            "Monthly statistics need values in every calendar month; no values in "
            f"month(s): {', '.join(str(month) for month in absent)}",
            details={"missing_months": absent},
            hint="Provide a series that covers at least one full year.",
        )
    with capture_warnings(_NUMERIC_WARNINGS) as numeric:
        result: MonthlyStatistics = calculate_monthly_statistics(
            series.values, dates_array, confidence_level=confidence
        )
    single = [month for month in range(1, 13) if counts[month - 1] == 1]
    if single:
        notices.append(notice("single_value_month", months=single))
    years = dates_array.astype("datetime64[Y]").astype(int)
    one_year = [
        month
        for month in range(1, 13)
        if counts[month - 1] > 1 and np.unique(years[months == month]).size == 1
    ]
    if one_year:
        notices.append(notice("single_year_month", months=one_year))
    known, enough = months_with_a_mean(dates_array)
    calendar = known.astype(int) % 12 + 1
    in_years = np.bincount(calendar, minlength=13)
    with_mean = np.bincount(calendar[enough], minlength=13)
    short = [month for month in range(1, 13) if with_mean[month] < in_years[month] > 1]
    if short:
        notices.append(
            notice(
                "short_months_left_out",
                months=short,
                left_out=int(sum(in_years[m] - with_mean[m] for m in short)),
                without_interval=[m for m in short if with_mean[m] < 2],
            )
        )
    return OperationOutput(result, [*notices, *numeric])

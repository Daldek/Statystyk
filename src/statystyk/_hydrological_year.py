"""The hydrological year of IMGW-PIB (1 November - 31 October) and its calendar.

The hydrological year runs from 1 November to 31 October and is named after the
calendar year in which it ends; its winter half-year is November to April (XI-IV)
and its summer half-year May to October (V-X) (IMGW-PIB, ``hydrologia_info_ogolne.txt``
of its public hydrological data; Rocznik Hydrologiczny 2022, p. 5; ČHMÚ's
Hydrologická ročenka counts the year alike). These conventions are the Tier B
formulas of :data:`TIER_B` (Nogat's computation standard, CMP-2.2), shown with their
sources in ``docs/FORMULAS.md``.

Which years have annual values is one rule for every command (:func:`usable_years`,
ADR-005): a year with a value on at least :data:`MIN_YEAR_DAYS` days, unless the record
begins or ends inside it (:func:`record_cut_years`). Annual extremes
(:func:`annual_extremes`) are those of such years.

The default is wider than what the sources use. KZGW (2017, pp. 6-9) defines the annual
maximum as the highest value in the year and asks for 30 of them, without a rule for a
year with missing days; WMO-No. 1029 (2009, p. 27) reports limits of 5 or 10 % of
missing days (347 or 329 days with a value) and leaves the choice to the study; IMGW-PIB
publishes no characteristic of a period with a break. 366 takes only years with every
day.

Examples
--------
>>> import numpy as np
>>> days = np.array(["2019-11-01", "2020-02-29", "2020-10-31"], dtype="datetime64[D]")
>>> hydrological_year(days).tolist()
[2020, 2020, 2020]
>>> hydrological_day_of_year(days).tolist()
[1, 121, 366]
>>> days_in_hydrological_year(np.array([2020, 2021, 2100])).tolist()
[366, 365, 365]
>>> str(hydrological_year_start(2020))
'2019-11-01'
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from typing import Final, Literal, NamedTuple

import numpy as np
from numpy.typing import NDArray
from szkarpawa import InvalidParameterError, JsonResultMixin
from szkarpawa.nogat_formulas import Constant, FormulaSpec, Source, TierBSpec

_MAX_LISTED_YEARS = 10

FIRST_MONTH: Final = 11
"""November, the first month of the hydrological year."""

SUMMER_FIRST_MONTH: Final = 5
"""May, the first month of the summer half-year (V-X); the winter half-year is XI-IV."""

_IMGW_INFO: Final = Source(
    citation="IMGW-PIB, public hydrological data: hydrologia_info_ogolne.txt (file of "
    "2020-06-23)",
    locator="'rok hydrologiczny 2016 to okres od 1.11.2015 r. do 31.10.2016 r.'; "
    "'półrocze zimowe odpowiada okresowi 1.11.2015-30.04.2016, natomiast półrocze "
    "letnie - okresowi 1.05.2016-31.10.2016'",
    url="https://danepubliczne.imgw.pl/data/dane_pomiarowo_obserwacyjne/"
    "dane_hydrologiczne/hydrologia_info_ogolne.txt",
)
_STATION_ANALYSES: Final = Source(
    citation="Hydrolog, ADR-0029: station analyses for Obserwator",
    locator="docs/decisions/0029-station-analyses-for-obserwator.md: a day whose date "
    "is absent or whose value is empty has no value",
)
_ADR_005: Final = Source(
    citation="Statystyk, ADR-005: how complete a year must be to count",
    locator="points 1 and 2; ECA&D and Gudmundsson et al. (2018, Earth Syst. Sci. Data "
    "10, 787-804, sect. 3.1.3) ask for 350 days, 'very conservative rules which may be "
    "relaxed'; WMO-No. 1203, 4.4.1, sets no limit for an extreme",
)
_MIN_YEAR_DAYS: Final = Constant(
    name="min_year_days", value=Fraction(300), unit="day", source=_ADR_005
)
_FIRST_MONTH: Final = Constant(
    name="first_month",
    value=Fraction(FIRST_MONTH),
    unit="month",
    source=_IMGW_INFO,
)

MIN_YEAR_DAYS: Final = int(_MIN_YEAR_DAYS.value)
"""Days with a value a hydrological year needs for annual values, by default."""

SPECS: Final[tuple[FormulaSpec, ...]] = ()
"""No Tier A formula: the calendar is Tier B (:data:`TIER_B`)."""

TIER_B: Final[tuple[TierBSpec, ...]] = (
    TierBSpec(
        name="hydrological_year",
        function="statystyk._hydrological_year.hydrological_year",
        definition="The hydrological year of a date: its calendar year, one more for "
        "November and December.",
        convention="IMGW-PIB's year 1 November - 31 October, named after the calendar "
        "year in which it ends (2016 = 1.11.2015 - 31.10.2016); ČHMÚ's the same "
        "(Hydrologická ročenka České republiky 2010, introduction).",
        source=_IMGW_INFO,
        constants=(_FIRST_MONTH,),
    ),
    TierBSpec(
        name="hydrological_day_of_year",
        function="statystyk._hydrological_year.hydrological_day_of_year",
        definition="The day of a date in its hydrological year: the days since 1 "
        "November, plus one.",
        convention="1 November is day 1 and 29 February day 121; from 1 March a leap "
        "year's days are one higher than a common year's (1 March is day 122 or 121, "
        "31 October day 366 or 365): a day number names no calendar date.",
        source=_IMGW_INFO,
        constants=(_FIRST_MONTH,),
    ),
    TierBSpec(
        name="days_in_hydrological_year",
        function="statystyk._hydrological_year.days_in_hydrological_year",
        definition="The calendar days of a hydrological year: 366 when its name is a "
        "leap year, else 365.",
        convention="A year holds 29 February of the calendar year it is named after; "
        "leap years of the Gregorian calendar, a multiple of 4 but not of 100 unless "
        "of 400 (2000 leap, 2100 common).",
        source=_IMGW_INFO,
    ),
    TierBSpec(
        name="hydrological_year_start",
        function="statystyk._hydrological_year.hydrological_year_start",
        definition="The first day of a hydrological year: 1 November of the calendar "
        "year before its name.",
        convention="The year named after the calendar year in which it ends.",
        source=_IMGW_INFO,
        constants=(_FIRST_MONTH,),
    ),
    TierBSpec(
        name="daily_calendar",
        function="statystyk._hydrological_year.on_daily_calendar",
        definition="Every day from the first to the last date of a series, with its "
        "value.",
        convention="A day whose date is absent or whose value is NaN has no value "
        "(NaN); no value is filled in.",
        source=_STATION_ANALYSES,
    ),
    TierBSpec(
        name="record_cut_years",
        function="statystyk._hydrological_year.record_cut_years",
        definition="The hydrological years the ends of a record cut: the year of its "
        "first day with a value unless that is 1 November, and the year of its last "
        "day with a value unless that is 31 October.",
        convention="The record is the whole input, whatever years of it are asked for. "
        "A cut year has no annual minimum, mean or maximum: the days it lacks are a "
        "season, not a chance gap. A year inside the record with days without a value "
        "is not cut.",
        source=_IMGW_INFO,
        constants=(_FIRST_MONTH,),
    ),
    TierBSpec(
        name="usable_years",
        function="statystyk._hydrological_year.usable_years",
        definition="The hydrological years that have an annual minimum, mean and "
        "maximum: a value on at least min_year_days of their days, and not cut by the "
        "ends of the record.",
        convention="One limit for the three values. It counts days, wherever in the "
        "year the missing ones lie; a limit above the length of a year asks for "
        "every day. Tested on 40 complete records with real gaps laid on them: 300 "
        "days gave smaller errors of the mean annual minimum and maximum than 330 or "
        "350 days, every day or limits by season. The limit is wider than those in "
        "use: 5 or 10 % of missing days (WMO-No. 1029, p. 27), no gap at all in "
        "IMGW-PIB's characteristics; KZGW (2017, pp. 6-9) has no rule for a year with "
        "missing days.",
        source=_ADR_005,
        constants=(_MIN_YEAR_DAYS,),
    ),
    TierBSpec(
        name="annual_extremes",
        function="statystyk._hydrological_year.annual_extremes",
        definition="The maximum or the minimum of the days with a value of each "
        "hydrological year that counts (usable_years), dated by the first day it "
        "occurs.",
        convention="A year left out is reported with its days and the extreme of "
        "those days; a date given twice counts once.",
        source=_ADR_005,
    ),
)
"""The calendar of the hydrological year (CMP-2.2)."""


def hydrological_year(dates: NDArray[np.datetime64]) -> NDArray[np.int_]:
    """Assign hydrological year to each date.

    Parameters
    ----------
    dates : NDArray
        Array of dates (dtype datetime64[D] or similar).

    Returns
    -------
    NDArray[np.int_]
        Hydrological year for each date. Months XI–XII belong to the
        next calendar year's hydrological year.
    """
    months = dates.astype("datetime64[M]").astype(int) % 12 + 1
    years = dates.astype("datetime64[Y]").astype(int) + 1970
    # November and December belong to the next calendar year's hydrological year
    return np.where(months >= FIRST_MONTH, years + 1, years)


def hydrological_day_of_year(dates: NDArray[np.datetime64]) -> NDArray[np.int_]:
    """Compute day-of-year within the hydrological year.

    Parameters
    ----------
    dates : NDArray
        Array of dates (dtype datetime64[D]).

    Returns
    -------
    NDArray[np.int_]
        Day number (1 = 1 November, up to 365 or 366); from 1 March a leap year's
        days are one higher than a common year's (29 February is day 121).
    """
    hydro_years = hydrological_year(dates)
    # Start of each hydrological year is Nov 1 of the previous calendar year.
    # Construct Nov 1 by advancing 10 months from Jan 1 of (hydro_year - 1).
    prev_years = hydro_years - 1
    nov1 = prev_years.astype("U4").astype("datetime64[Y]") + np.timedelta64(
        FIRST_MONTH - 1, "M"
    )
    days: NDArray[np.int64] = (dates - nov1).astype(np.int64) + 1
    return days


def days_in_hydrological_year(years: NDArray[np.int_]) -> NDArray[np.int_]:
    """Count calendar days of hydrological years.

    Parameters
    ----------
    years : NDArray[np.int_]
        Hydrological years, named after the calendar year in which they end.

    Returns
    -------
    NDArray[np.int_]
        365, or 366 for a hydrological year that contains 29 February, that is
        when its name is a leap year (1 November 2019 - 31 October 2020 holds
        29 February 2020 and has 366 days).
    """
    names: NDArray[np.int_] = np.asarray(years, dtype=np.int_)
    leap = (names % 4 == 0) & ((names % 100 != 0) | (names % 400 == 0))
    days: NDArray[np.int_] = (365 + leap).astype(np.int_)
    return days


def hydrological_year_start(year: int) -> np.datetime64:
    """Return the first day of a hydrological year.

    Parameters
    ----------
    year : int
        Hydrological year, named after the calendar year in which it ends.

    Returns
    -------
    numpy.datetime64
        1 November of the calendar year before ``year`` (``datetime64[D]``).
    """
    return np.datetime64(f"{year - 1:04d}-{FIRST_MONTH:02d}-01", "D")


def on_daily_calendar(
    values: NDArray[np.float64], dates: NDArray[np.datetime64]
) -> tuple[NDArray[np.datetime64], NDArray[np.float64]]:
    """Lay a dated series on the calendar of its days.

    Parameters
    ----------
    values : NDArray[np.float64]
        Values of the series; ``NaN`` marks a missing value.
    dates : NDArray
        Their dates, strictly increasing (days may be absent).

    Returns
    -------
    tuple of NDArray
        Every day from the first to the last date (``datetime64[D]``) and its value,
        ``NaN`` on a day whose date is absent or whose value is missing.
    """
    days = np.asarray(dates).astype("datetime64[D]")
    first = days[0]
    count = int((days[-1] - first).astype(np.int64)) + 1
    daily = np.full(count, np.nan)
    daily[(days - first).astype(np.int64)] = np.asarray(values, dtype=np.float64)
    calendar: NDArray[np.datetime64] = first + np.arange(count)
    return calendar, daily


@dataclass(frozen=True)
class YearDays(JsonResultMixin):
    """The days with a value of a hydrological year.

    Attributes
    ----------
    year : int
        Hydrological year, named after the calendar year in which it ends.
    days_with_data : int
        Days of the year that have a value (not ``NaN``).
    days_in_year : int
        Calendar days of the year: 365, or 366 when it contains 29 February.
    """

    year: int
    days_with_data: int
    days_in_year: int


@dataclass(frozen=True)
class YearLeftOut(YearDays):
    """A hydrological year without annual values and the extreme of its days.

    Attributes
    ----------
    cut : bool
        Whether the record begins or ends inside the year; else it has too few days.
    value : float
        The maximum (minimum) of its days with a value.
    date : str
        ISO date of the first day with ``value``.
    """

    cut: bool
    value: float
    date: str


class UsableYears(NamedTuple):
    """The hydrological years of a series and which of them have annual values.

    Attributes
    ----------
    years : NDArray[np.int_]
        Every hydrological year with a value, in ascending order.
    days_with_data, days_in_year : NDArray[np.int_]
        The days of each with a value, and its calendar days.
    cut : NDArray[np.bool_]
        Whether the record begins or ends inside the year.
    used : NDArray[np.bool_]
        Whether the year has annual values: it is not cut and has enough days.
    """

    years: NDArray[np.int_]
    days_with_data: NDArray[np.int_]
    days_in_year: NDArray[np.int_]
    cut: NDArray[np.bool_]
    used: NDArray[np.bool_]

    def holds(self, dates: NDArray[np.datetime64]) -> NDArray[np.bool_]:
        """Return whether each date lies in a year that has annual values."""
        return np.isin(hydrological_year(dates), self.years[self.used])

    def with_missing_days(self) -> list[YearDays]:
        """Return the used years that have days without a value."""
        return self._days(self.used & (self.days_with_data < self.days_in_year))

    def _days(self, chosen: NDArray[np.bool_]) -> list[YearDays]:
        return [
            YearDays(int(self.years[at]), int(self.days_with_data[at]), int(length))
            for at, length in enumerate(self.days_in_year)
            if chosen[at]
        ]


class AnnualExtremes(NamedTuple):
    """Annual maxima or minima of the hydrological years of a series that count.

    Attributes
    ----------
    years : NDArray[np.int_]
        The hydrological years used, in ascending order.
    values : NDArray[np.float64]
        Extreme (maximum or minimum) of each year of ``years``.
    dates : NDArray[np.datetime64]
        The first day of each extreme.
    with_missing_days : tuple of YearDays
        The years of ``years`` with days without a value: their extremes may be milder
        than the true ones.
    left_out : tuple of YearLeftOut
        The years without annual values, in ascending order.
    """

    years: NDArray[np.int_]
    values: NDArray[np.float64]
    dates: NDArray[np.datetime64]
    with_missing_days: tuple[YearDays, ...]
    left_out: tuple[YearLeftOut, ...]

    @property
    def incomplete_years(self) -> list[int]:
        """List of int: the hydrological years left out, in ascending order."""
        return [item.year for item in self.left_out]


def record_cut_years(dates: NDArray[np.datetime64]) -> list[int]:
    """Return the hydrological years that a record begins or ends inside.

    Parameters
    ----------
    dates : NDArray
        The days of the whole record that have a value, at least one, in any order.

    Returns
    -------
    list of int
        The year of the first day unless that is 1 November, and the year of the last
        unless that is 31 October, in ascending order.
    """
    days = np.asarray(dates).astype("datetime64[D]")
    ends = np.array([days.min(), days.max()])
    first, last = hydrological_year(ends).tolist()
    cut = set()
    if ends[0] != hydrological_year_start(first):
        cut.add(first)
    if ends[1] + np.timedelta64(1, "D") != hydrological_year_start(last + 1):
        cut.add(last)
    return sorted(cut)


def usable_years(
    dates: NDArray[np.datetime64],
    *,
    min_year_days: int = MIN_YEAR_DAYS,
    cut_years: Sequence[int] | None = None,
) -> UsableYears:
    """Tell which hydrological years of a daily series have annual values.

    A year has an annual minimum, mean and maximum when at least ``min_year_days`` of
    its days have a value and the record does not begin or end inside it (ADR-005).

    Parameters
    ----------
    dates : NDArray
        The days with a value, in any order; a date given twice counts once.
    min_year_days : int, optional
        The least number of days with a value, 1 to 366, by default
        :data:`MIN_YEAR_DAYS` (300); 366 asks for every day of a year of 365 too, so
        that each annual maximum is known to be the highest of its year (KZGW, 2017).
    cut_years : sequence of int, optional
        The years the record cuts, when ``dates`` are chosen years of a longer record;
        by default those of ``dates`` (:func:`record_cut_years`).

    Returns
    -------
    UsableYears
        The years with a value, their days and which of them count.

    Raises
    ------
    InvalidParameterError
        If ``min_year_days`` is not a whole number from 1 to 366.
    """
    if (
        isinstance(min_year_days, bool)
        or not isinstance(min_year_days, int | np.integer)
        or not 1 <= min_year_days <= 366
    ):
        raise InvalidParameterError(
            "Option 'min_year_days': must be a whole number from 1 to 366, got "
            f"{min_year_days!r}",
            details={
                "option": "min_year_days",
                "reason": "out_of_range",
                "minimum": 1,
                "maximum": 366,
                "value": min_year_days,
            },
        )
    days = np.unique(np.asarray(dates).astype("datetime64[D]"))
    years, with_data = np.unique(hydrological_year(days), return_counts=True)
    length = days_in_hydrological_year(years)
    if cut_years is None:
        cut_years = record_cut_years(days) if days.size else []
    cut = np.isin(years, np.asarray(cut_years, dtype=np.int_))
    enough = with_data >= np.minimum(length, min_year_days)
    return UsableYears(years, with_data, length, cut, enough & ~cut)


def annual_extremes(
    values: NDArray[np.float64],
    dates: NDArray[np.datetime64],
    kind: Literal["max", "min"],
    *,
    min_year_days: int = MIN_YEAR_DAYS,
    cut_years: Sequence[int] | None = None,
) -> AnnualExtremes:
    """Annual maximum or minimum of every hydrological year of a series that counts.

    The years are those of :func:`usable_years`. The extreme of a year with missing
    days may be milder than the true one (a lower maximum, a higher minimum); such
    years are named with their days. A calendar-year export (1 January - 31 December)
    loses its first and last hydrological year, which the record cuts.

    Parameters
    ----------
    values : NDArray[np.float64]
        Daily values; ``NaN`` marks a missing day.
    dates : NDArray
        Dates of the values (``datetime64``), one per value.
    kind : {"max", "min"}
        Take the annual maximum or the annual minimum.
    min_year_days : int, optional
        The least number of days with a value, 1 to 366, by default 300; 366 asks for
        every day.
    cut_years : sequence of int, optional
        The years the record cuts, when the series is chosen years of a longer record;
        by default those of ``dates``.

    Returns
    -------
    AnnualExtremes
        The years used with their extremes and the years left out (no year that counts
        gives empty ``years`` and ``values``).

    Raises
    ------
    InvalidParameterError
        If ``min_year_days`` is not a whole number from 1 to 366.
    """
    flows = np.asarray(values, dtype=np.float64)
    known = ~np.isnan(flows)
    flows = flows[known]
    days = np.asarray(dates).astype("datetime64[D]")[known]
    counted = usable_years(days, min_year_days=min_year_days, cut_years=cut_years)

    # By year, then the most extreme value, then the earliest day: the first row of
    # each year is its extreme with its date.
    day_years = hydrological_year(days)
    order = np.lexsort((days, -flows if kind == "max" else flows, day_years))
    first = order[np.searchsorted(day_years[order], counted.years)]
    extremes, moments = flows[first], days[first]
    left_out = tuple(
        YearLeftOut(
            year=int(counted.years[at]),
            days_with_data=int(counted.days_with_data[at]),
            days_in_year=int(counted.days_in_year[at]),
            cut=bool(counted.cut[at]),
            value=float(extremes[at]),
            date=str(moments[at]),
        )
        for at in np.flatnonzero(~counted.used)
    )
    return AnnualExtremes(
        counted.years[counted.used],
        extremes[counted.used],
        moments[counted.used],
        tuple(counted.with_missing_days()),
        left_out,
    )


def describe_years_left_out(extremes: AnnualExtremes) -> str:
    """List the hydrological years left out by :func:`annual_extremes`.

    Parameters
    ----------
    extremes : AnnualExtremes
        Result of :func:`annual_extremes`.

    Returns
    -------
    str
        Each year left out with its days that have a value, for example
        ``"1991 (304 of 365 days), 2021 (61 of 365 days)"``; at most 10 years are
        listed, the rest is counted (``", and 3 more"``).
    """
    listed = ", ".join(
        f"{item.year} ({item.days_with_data} of {item.days_in_year} days)"
        for item in extremes.left_out[:_MAX_LISTED_YEARS]
    )
    hidden = len(extremes.left_out) - _MAX_LISTED_YEARS
    if hidden > 0:
        listed += f", and {hidden} more"
    return listed

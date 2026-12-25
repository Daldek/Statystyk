"""IMGW-PIB's half-year characteristics as annual extremes (an input of the series).

IMGW-PIB publishes, for each hydrological year of a station, the minimum, mean and
maximum of its winter (XI-IV) and summer (V-X) half-year with their dates (the file
``POLR`` of its public data, which Obserwator exports as ``pl.imgw.hydro_semiannual``).
``series frequency``, ``series homogeneity`` and ``series seasonality`` take their
annual extremes from them (:func:`annual_extremes_from_half_years`), read by
:func:`statystyk.catalog.inputs.load_half_years`. The characteristic values computed
from them (WQ ... NNQ) are Hydrolog's. Cut from Hydrolog 0.12.0's
``hydrolog.statistics.characteristic``.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final, Literal, NamedTuple

import numpy as np
from numpy.typing import NDArray
from szkarpawa import InvalidParameterError, JsonResultMixin
from szkarpawa.nogat_formulas import FormulaSpec, Source, TierBSpec

__all__ = [
    "SPECS",
    "TIER_B",
    "HalfYearExtremes",
    "HalfYearLeftOut",
    "HalfYearPart",
    "HalfYearValues",
    "annual_extremes_from_half_years",
    "has_values",
]


@dataclass(frozen=True)
class HalfYearPart(JsonResultMixin):
    """Published values of one half-year, one item per year of :class:`HalfYearValues`.

    Attributes
    ----------
    min, mean, max : NDArray[np.float64]
        The half-year's lowest, mean and highest value; ``NaN`` where missing.
    min_dates, max_dates : tuple of str or None
        ISO dates of the lowest and highest value; ``None`` where missing.
    """

    min: NDArray[np.float64]
    mean: NDArray[np.float64]
    max: NDArray[np.float64]
    min_dates: tuple[str | None, ...]
    max_dates: tuple[str | None, ...]


@dataclass(frozen=True)
class HalfYearValues(JsonResultMixin):
    """IMGW-PIB's half-year and annual characteristics of one variable.

    Attributes
    ----------
    years : NDArray[np.int64]
        Hydrological years, ascending.
    winter, summer : HalfYearPart
        The values of the winter (XI-IV) and the summer (V-X) half-year.
    annual_mean : NDArray[np.float64]
        The published annual mean of each year; ``NaN`` where missing.
    """

    years: NDArray[np.int64]
    winter: HalfYearPart
    summer: HalfYearPart
    annual_mean: NDArray[np.float64]

    def select(self, first_year: int | None, last_year: int | None) -> HalfYearValues:
        """Return the years from ``first_year`` to ``last_year`` (bounds optional)."""
        keep = np.ones(self.years.size, dtype=bool)
        if first_year is not None:
            keep &= self.years >= first_year
        if last_year is not None:
            keep &= self.years <= last_year
        rows = np.flatnonzero(keep).tolist()

        def part(values: HalfYearPart) -> HalfYearPart:
            return HalfYearPart(
                values.min[keep],
                values.mean[keep],
                values.max[keep],
                tuple(values.min_dates[row] for row in rows),
                tuple(values.max_dates[row] for row in rows),
            )

        return HalfYearValues(
            self.years[keep],
            part(self.winter),
            part(self.summer),
            self.annual_mean[keep],
        )


class HalfYearLeftOut(NamedTuple):
    """A hydrological year with the value of one half-year only.

    Attributes
    ----------
    year : int
        The hydrological year.
    value : float
        The maximum (minimum) of its known half-year.
    date : str
        ISO date of ``value``; where the file gives none, the ISO 8601 interval of the
        half-year (``"2018-11-01/2019-04-30"``).
    """

    year: int
    value: float
    date: str


class HalfYearExtremes(NamedTuple):
    """Annual maxima or minima of the years that have both half-year values.

    Attributes
    ----------
    years : NDArray[np.int64]
        Hydrological years with the winter and the summer value, ascending.
    values : NDArray[np.float64]
        The larger of the half-year maxima (the smaller of the minima) of each year.
    dates : tuple of str or None
        ISO date of each value, from the half-year it comes from; ``None`` where the
        file gives none.
    left_out : tuple of HalfYearLeftOut
        The years with the value of one half-year only, ascending.
    """

    years: NDArray[np.int64]
    values: NDArray[np.float64]
    dates: tuple[str | None, ...]
    left_out: tuple[HalfYearLeftOut, ...]

    @property
    def incomplete_years(self) -> list[int]:
        """List of int: the hydrological years left out, in ascending order."""
        return [item.year for item in self.left_out]


def _known_half(
    year: int, winter: bool, value: float, date: str | None
) -> HalfYearLeftOut:
    """Return the year left out with the value of its winter or its summer."""
    if date is None:
        date = (
            f"{year - 1}-11-01/{year}-04-30" if winter else f"{year}-05-01/{year}-10-31"
        )
    return HalfYearLeftOut(year, value, date)


def annual_extremes_from_half_years(
    half_years: HalfYearValues, kind: Literal["max", "min"]
) -> HalfYearExtremes:
    """Annual extremes of IMGW-PIB's half-year characteristics.

    The annual maximum is the larger of the winter (XI-IV) and the summer (V-X)
    maximum, the winter one when they are equal; the annual minimum the smaller of
    the minima. A year needs both half-year values: with one only, its annual
    extreme is unknown (the other half-year may hold it), so the year is left out and
    given in ``left_out`` with the value it has. These are the annual values of
    :func:`characteristic_values_from_half_years`.

    Parameters
    ----------
    half_years : HalfYearValues
        The published values of one variable.
    kind : {"max", "min"}
        Annual maxima or minima.

    Returns
    -------
    HalfYearExtremes
        The years with both half-years, their extremes and dates, and the years
        with one half-year only.

    Raises
    ------
    InvalidParameterError
        If ``kind`` is not ``"max"`` or ``"min"``.
    """
    if kind not in ("max", "min"):
        raise InvalidParameterError(
            f"kind must be 'max' or 'min', got {kind!r}",
            details={"option": "kind", "reason": "not_allowed", "value": str(kind)},
        )
    winter, summer = half_years.winter, half_years.summer
    if kind == "max":
        first, second = winter.max, summer.max
        first_dates, second_dates = winter.max_dates, summer.max_dates
        pick_first = first >= second
    else:
        first, second = winter.min, summer.min
        first_dates, second_dates = winter.min_dates, summer.min_dates
        pick_first = first <= second
    known_first, known_second = np.isfinite(first), np.isfinite(second)
    both = known_first & known_second
    rows = np.flatnonzero(both).tolist()
    return HalfYearExtremes(
        years=half_years.years[both].astype(np.int64),
        values=np.where(pick_first, first, second)[both].astype(np.float64),
        dates=tuple(
            first_dates[row] if pick_first[row] else second_dates[row] for row in rows
        ),
        left_out=tuple(
            _known_half(
                int(half_years.years[row]),
                bool(known_first[row]),
                float(first[row] if known_first[row] else second[row]),
                first_dates[row] if known_first[row] else second_dates[row],
            )
            for row in np.flatnonzero(known_first ^ known_second).tolist()
        ),
    )


def has_values(half_years: HalfYearValues) -> bool:
    """Return whether any half-year or annual value of the characteristics is known.

    Parameters
    ----------
    half_years : HalfYearValues
        The published values of one variable.

    Returns
    -------
    bool
        ``True`` when some minimum, mean or maximum of a half-year, or some annual
        mean, is a number (not ``NaN``).
    """
    parts = (half_years.winter, half_years.summer)
    arrays = [half_years.annual_mean]
    arrays += [array for part in parts for array in (part.min, part.mean, part.max)]
    return any(bool(np.isfinite(array).any()) for array in arrays)


_POLR: Final = Source(
    citation="IMGW-PIB, public hydrological data: POLR_publiczne_format.txt (file of "
    "2026-04-29)",
    locator="PLWSKP 13 winter half-year XI-IV, 14 summer half-year V-X, 15 year; "
    "PLWSKEX 1 minimum, 2 mean, 3 maximum; a value 99999.999 or NULL is a break in "
    "observations",
    url="https://danepubliczne.imgw.pl/data/dane_pomiarowo_obserwacyjne/"
    "dane_hydrologiczne/polroczne_i_roczne/POLR_publiczne_format.txt",
)

SPECS: Final[tuple[FormulaSpec, ...]] = ()
"""The module has no Tier A formula (CMP-1.1): see :data:`TIER_B`."""

TIER_B: Final[tuple[TierBSpec, ...]] = (
    TierBSpec(
        name="half_year_annual_extremes",
        function="statystyk.half_years.annual_extremes_from_half_years",
        definition="The annual maxima (minima) of IMGW-PIB's half-year "
        "characteristics: the larger (smaller) of the winter and the summer value of "
        "each year that has both.",
        convention="The winter value on a tie, dated from its half-year; a year with "
        "one half-year only is left out and named in incomplete_years.",
        source=_POLR,
    ),
)
"""The annual extremes of the half-year characteristics (CMP-2.2)."""

"""Statistics of directions with magnitudes: the direction rose and the mean vector.

A direction is a bearing in degrees, clockwise from north, 0 to 360 (360 is north, as
0). It is either where a quantity comes *from* (the wind, the waves) or where it goes
*to* (a current); the statistics are the same in both conventions, which only name the
result (``convention``). A magnitude (a speed, a wave height) is at least 0; ``NaN``
marks a missing value.

The *rose* (:func:`rose`) counts the pairs of direction and magnitude by direction
sector and magnitude class. The ``n`` equal sectors of width ``w = 360 / n`` are
centred on ``i w``, sector 0 on north: sector ``i`` covers ``[i w - w / 2, i w + w /
2)`` around the circle, closed on its anticlockwise edge. The classes are those of
:func:`statystyk.joint.class_indices`: ``[b_k, b_(k+1))``, the last one open. A pair
whose magnitude lies below the threshold ``calm`` is a calm: counted apart, in no
sector, whatever its direction (a station reports a calm without one). Every other
pair with a missing value is left out and counted as missing. The shares are fractions
of the pairs counted, calms included, so the shares of the table and of the calms add
up to 1. The prevailing sector is the one with the most pairs (WMO-No. 100: the modal
direction).

The *mean vector* (:func:`mean_vector`) adds the pairs as vectors: the mean east and
north components, the resultant direction and magnitude, the mean magnitude without
regard to direction and their ratio, the steadiness (or persistence), 1 when every
vector points the same way and 0 when they cancel (spec :data:`RESULTANT_VECTOR`).
Without magnitudes the vectors are unit vectors. A calm is what the rose calls a calm
(:func:`is_calm`), and a magnitude of 0 is one at any threshold; a calm without a
direction is a vector of length 0, not a missing value, so the mean magnitude of a wind
counts its calm hours.

The rose is Tier B of Nogat's computation standard (CMP-1.1), a count by the bounds the
caller gives (:data:`TIER_B`); the resultant vector is Tier A, a statistic
(:data:`SPECS`). ``docs/FORMULAS.md`` shows them.

Examples
--------
Five winds, one of them a calm, in four sectors and two speed classes:

>>> found = rose(
...     [350.0, 10.0, 95.0, 180.0, 0.0],
...     [3.0, 7.0, 2.0, 4.0, 0.2],
...     sectors=4,
...     bounds=[0.5, 5.0],
...     calm=0.5,
... )
>>> found.counts
[[1, 1], [1, 0], [1, 0], [0, 0]]
>>> found.calm_count, found.total, found.prevailing_direction
(1, 5, 0.0)

Two equal winds from the east and the north have a resultant from the north-east:

>>> mean = mean_vector([90.0, 0.0], [2.0, 2.0])
>>> round(mean.resultant_direction, 9), round(mean.steadiness, 12)
(45.0, 0.707106781187)

References
----------
WMO (2018): Guide to Climatological Practices, WMO-No. 100, sections 4.3 (wind roses),
    4.4.2 (the resultant vector; the prevailing direction) and 4.5.1 (the joint
    frequency of wind speed and direction).
U.S. EPA (2000): Meteorological Monitoring Guidance for Regulatory Modeling
    Applications, EPA-454/R-99-005, section 6.2.2 (vector computations).
American Meteorological Society: Glossary of Meteorology, entry persistence (also
    constancy, steadiness).
CF Standard Name Table, version 95: ``wind_from_direction``,
    ``sea_water_velocity_to_direction`` (the from and to conventions).
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any, Final, Literal, NamedTuple

import numpy as np
from numpy.typing import NDArray
from szkarpawa import (
    CalculationError,
    InvalidParameterError,
    JsonResultMixin,
    checked_inputs,
    checked_outputs,
)
from szkarpawa.nogat_formulas import (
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

from statystyk.joint import check_bounds, class_indices, numbers

__all__ = [
    "CONVENTIONS",
    "RESULTANT_VECTOR",
    "SPECS",
    "TIER_B",
    "MeanVector",
    "ResultantVector",
    "Rose",
    "TensInSectors",
    "is_calm",
    "mean_vector",
    "resultant_vector",
    "rose",
    "sector_indices",
    "tens_in_sectors",
]

Convention = Literal["from", "to"]
CONVENTIONS: Final[tuple[str, ...]] = ("from", "to")
"""The conventions of directions: where the quantity comes from, or goes to."""

_MIN_SECTORS: Final = 4
_MAX_SECTORS: Final = 360


def _convention(convention: str) -> Convention:
    if convention not in CONVENTIONS:
        raise InvalidParameterError(
            f"Option 'convention': {convention!r} is not one of: from, to",
            details={
                "option": "convention",
                "reason": "not_allowed",
                "allowed": list(CONVENTIONS),
                "value": convention,
            },
        )
    return "from" if convention == "from" else "to"


def _sectors(sectors: int) -> int:
    if (
        isinstance(sectors, bool)
        or not isinstance(sectors, int | np.integer)
        or not _MIN_SECTORS <= int(sectors) <= _MAX_SECTORS
    ):
        raise InvalidParameterError(
            f"Option 'sectors': must be a whole number from {_MIN_SECTORS} to "
            f"{_MAX_SECTORS}, got {sectors!r}",
            details={
                "option": "sectors",
                "reason": "out_of_range",
                "minimum": _MIN_SECTORS,
                "maximum": _MAX_SECTORS,
                "value": sectors,
            },
        )
    return int(sectors)


def _check_directions(directions: NDArray[np.float64]) -> None:
    """Refuse a direction outside [0, 360]; ``NaN`` is not checked."""
    outside = np.flatnonzero((directions < 0.0) | (directions > 360.0))
    if outside.size:
        index = int(outside[0])
        value = float(directions[index])
        raise InvalidParameterError(
            f"Option 'directions': {value:g} is not a bearing from 0 to 360 degrees",
            details={
                "option": "directions",
                "reason": "out_of_range",
                "index": index,
                "value": value,
            },
            hint="Remove the codes of a missing or variable direction first.",
        )


def _check_magnitudes(magnitudes: NDArray[np.float64]) -> None:
    """Refuse a negative magnitude; ``NaN`` is not checked."""
    negative = np.flatnonzero(magnitudes < 0.0)
    if negative.size:
        index = int(negative[0])
        value = float(magnitudes[index])
        raise InvalidParameterError(
            f"Option 'magnitudes': {value:g} is negative",
            details={
                "option": "magnitudes",
                "reason": "negative",
                "index": index,
                "value": value,
            },
        )


def _pairs(
    directions: Sequence[float] | NDArray[Any],
    magnitudes: Sequence[float] | NDArray[Any],
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    d = numbers("directions", directions)
    m = numbers("magnitudes", magnitudes)
    if d.size != m.size:
        raise InvalidParameterError(
            f"Options 'directions' and 'magnitudes': {d.size} and {m.size} values; "
            "give one magnitude per direction",
            details={
                "option": "magnitudes",
                "reason": "length_mismatch",
                "directions": int(d.size),
                "magnitudes": int(m.size),
            },
        )
    return d, m


def _check_calm(calm: float | None) -> None:
    """Refuse a calm threshold that is not a number of at least 0."""
    if calm is not None and not (math.isfinite(calm) and calm >= 0.0):
        raise InvalidParameterError(
            f"Option 'calm': must be a number of at least 0, got {calm!r}",
            details={"option": "calm", "reason": "out_of_range", "value": calm},
        )


def is_calm(magnitudes: NDArray[np.float64], calm: float | None) -> NDArray[np.bool_]:
    """Return which magnitudes are calms: those below the threshold.

    The one definition of a calm, by the magnitude alone, of the rose and of the mean
    vector.

    Parameters
    ----------
    magnitudes : numpy.ndarray
        The magnitudes; ``NaN`` is no calm.
    calm : float or None
        The threshold; ``None`` for no calms.

    Returns
    -------
    numpy.ndarray
        One flag per magnitude.
    """
    if calm is None:
        return np.zeros(magnitudes.size, dtype=bool)
    calms: NDArray[np.bool_] = magnitudes < calm
    return calms


def _nothing_left(size: int) -> CalculationError:
    return CalculationError(
        f"All {size} pairs of direction and magnitude are missing; nothing to count",
        details={"n_values": size, "n_missing": size},
    )


def sector_indices(directions: NDArray[np.float64], sectors: int) -> NDArray[np.intp]:
    """Return the sector of each direction among equal sectors, sector 0 on north.

    Sector ``i`` holds the directions of ``[i w - w/2, i w + w/2)`` around the circle,
    ``w = 360 / sectors``.

    Parameters
    ----------
    directions : numpy.ndarray
        Bearings from 0 to 360 degrees without ``NaN``; 360 is north.
    sectors : int
        The number of equal sectors; sector 0 is centred on north.

    Returns
    -------
    numpy.ndarray
        The index of the sector of each direction, ``0`` to ``sectors - 1``.
    """
    # i = floor((theta + w/2) / w) = floor((2 n theta + 360) / 720): with 2 n theta =
    # 720 q + r by numpy's exact divmod, i = q, or q + 1 from r = 360 on. Adding 360
    # first would round a direction an ulp below an edge onto it.
    quotient, remainder = np.divmod(2.0 * sectors * directions, 720.0)
    index = quotient.astype(np.intp) + (remainder >= 360.0)
    return index % sectors


class TensInSectors(NamedTuple):
    """How many of the directions 10, 20, ..., 360 the sectors of a rose hold.

    Attributes
    ----------
    most, fewest : int
        The largest and the smallest number of them in one sector.
    """

    most: int
    fewest: int


def tens_in_sectors(
    directions: NDArray[np.float64], sectors: int
) -> TensInSectors | None:
    """Tell whether directions given in tens of degrees fill the sectors unevenly.

    Parameters
    ----------
    directions : numpy.ndarray
        The bearings counted by a rose; ``NaN`` is not looked at.
    sectors : int
        The number of its equal sectors.

    Returns
    -------
    TensInSectors or None
        The uneven numbers of tens in the sectors, or ``None`` when some direction is
        no multiple of ten degrees, there is none, or the width of a sector is a
        multiple of ten degrees, so that each sector holds as many.
    """
    known = directions[~np.isnan(directions)]
    if known.size == 0 or np.any(known % 10.0 != 0.0) or 36 % sectors == 0:
        return None
    held = np.bincount(
        sector_indices(np.arange(10.0, 361.0, 10.0), sectors), minlength=sectors
    )
    return TensInSectors(int(held.max()), int(held.min()))


@dataclass
class Rose(JsonResultMixin):
    """The frequency table of directions by sector and magnitudes by class.

    Attributes
    ----------
    convention : str
        ``"from"`` (where the quantity comes from) or ``"to"`` (where it goes).
    sectors : int
        The number of equal direction sectors.
    sector_width : float
        The width of a sector [degrees].
    sector_centres : list of float
        The bearing of the centre of each sector, the first north (0).
    sector_edges : list of list of float
        The anticlockwise (included) and clockwise (excluded) edge of each sector
        [degrees, 0 to 360]; the first sector's lower edge lies west of north.
    class_bounds : list of float
        The lower bound of each magnitude class; the last class is open.
    counts : list of list of int
        Pairs per sector (rows) and class (columns), calms left out.
    shares : list of list of float
        ``counts`` over ``total``.
    sector_counts, class_counts : list of int
        The table's sums per sector and per class.
    sector_shares, class_shares : list of float
        Those sums over ``total``.
    calm : float or None
        The threshold below which a magnitude is a calm; ``None`` for no calms.
    calm_count : int
        Calms counted.
    calm_share : float
        ``calm_count`` over ``total``.
    total : int
        Pairs counted, calms included.
    missing : int
        Pairs left out for a missing value (a missing direction of a calm is no
        missing value).
    prevailing_sector : int or None
        The sector with the most pairs (the first of a tie); ``None`` when every pair
        is a calm.
    prevailing_direction : float or None
        The centre of the prevailing sector [degrees].
    """

    convention: str
    sectors: int
    sector_width: float
    sector_centres: list[float]
    sector_edges: list[list[float]]
    class_bounds: list[float]
    counts: list[list[int]]
    shares: list[list[float]]
    sector_counts: list[int]
    sector_shares: list[float]
    class_counts: list[int]
    class_shares: list[float]
    calm: float | None
    calm_count: int
    calm_share: float
    total: int
    missing: int
    prevailing_sector: int | None
    prevailing_direction: float | None


def rose(
    directions: Sequence[float] | NDArray[Any],
    magnitudes: Sequence[float] | NDArray[Any],
    *,
    sectors: int = 16,
    bounds: Sequence[float] | NDArray[Any],
    calm: float | None = None,
    convention: str = "from",
) -> Rose:
    """Count pairs of direction and magnitude by direction sector and magnitude class.

    Parameters
    ----------
    directions : array_like of float
        Bearings from 0 to 360 degrees, clockwise from north; ``NaN`` is missing.
    magnitudes : array_like of float
        The magnitude of each direction, at least 0; ``NaN`` is missing.
    sectors : int, optional
        The number of equal sectors, 4 to 360, by default 16; sector 0 is centred on
        north.
    bounds : array_like of float
        The lower bounds of the magnitude classes, strictly increasing and at least 0;
        the last class is open. A magnitude that is not a calm must reach the first.
    calm : float, optional
        A magnitude below it is a calm, counted apart whatever its direction; by
        default no pair is a calm.
    convention : {"from", "to"}, optional
        What the directions give: where the quantity comes from (the default) or goes
        to. It names the result and changes no count.

    Returns
    -------
    Rose
        The counts and shares by sector and class, their sums, the calms, the counts
        of pairs and the prevailing sector.

    Raises
    ------
    InvalidParameterError
        If the lists are not numbers of one length, a direction of a pair that is not
        a calm lies outside [0, 360], a magnitude is negative or, not a calm, lies
        below the first bound, or ``sectors``, ``bounds``, ``calm`` or ``convention``
        is refused.
    CalculationError
        If every pair is missing.
    """
    named = _convention(convention)
    n = _sectors(sectors)
    class_bounds = check_bounds("bounds", bounds)
    _check_calm(calm)
    d, m = _pairs(directions, magnitudes)
    _check_magnitudes(m)
    calms = is_calm(m, calm)
    counted = ~calms & ~np.isnan(m) & ~np.isnan(d)
    calm_count = int(calms.sum())
    total = calm_count + int(counted.sum())
    if total == 0:
        raise _nothing_left(int(m.size))
    # Checked on the whole lists, so an error's index is the pair's position.
    _check_directions(np.where(counted, d, np.nan))
    classes = class_indices("magnitudes", np.where(counted, m, np.nan), class_bounds)
    rows = sector_indices(d[counted], n)
    columns = classes[counted]
    counts = np.zeros((n, class_bounds.size), dtype=np.int64)
    np.add.at(counts, (rows, columns), 1)
    sector_counts = counts.sum(axis=1)
    class_counts = counts.sum(axis=0)
    width = 360.0 / n
    centres = [i * width for i in range(n)]
    edges = [
        [(2 * i - 1) * 180.0 / n % 360.0, (2 * i + 1) * 180.0 / n] for i in range(n)
    ]
    prevailing = int(np.argmax(sector_counts)) if sector_counts.sum() else None
    return Rose(
        convention=named,
        sectors=n,
        sector_width=width,
        sector_centres=centres,
        sector_edges=edges,
        class_bounds=class_bounds.tolist(),
        counts=counts.tolist(),
        shares=(counts / total).tolist(),
        sector_counts=sector_counts.tolist(),
        sector_shares=(sector_counts / total).tolist(),
        class_counts=class_counts.tolist(),
        class_shares=(class_counts / total).tolist(),
        calm=None if calm is None else float(calm),
        calm_count=calm_count,
        calm_share=calm_count / total,
        total=total,
        missing=int(m.size) - total,
        prevailing_sector=prevailing,
        prevailing_direction=None if prevailing is None else centres[prevailing],
    )


# --- the resultant vector (Tier A) ------------------------------------------------


class ResultantVector(NamedTuple):
    """The mean of vectors (spec ``resultant_vector``).

    Attributes
    ----------
    mean_east, mean_north : float
        The means of the east and north components of the vectors that point to the
        directions as given: of a wind given from where it blows, minus its u, v.
    resultant_direction : float
        The bearing of the mean vector [degrees, 0 to under 360].
    resultant_magnitude : float
        The length of the mean vector.
    mean_magnitude : float
        The mean magnitude without regard to direction.
    steadiness : float
        ``resultant_magnitude`` over ``mean_magnitude``, 0 to 1.
    """

    mean_east: float
    mean_north: float
    resultant_direction: float
    resultant_magnitude: float
    mean_magnitude: float
    steadiness: float


def _resultant(
    directions: NDArray[np.float64], magnitudes: NDArray[np.float64]
) -> tuple[float, float, float, float, float, float]:
    angles = np.deg2rad(directions)
    east = float(np.mean(magnitudes * np.sin(angles)))
    north = float(np.mean(magnitudes * np.cos(angles)))
    direction = math.degrees(math.atan2(east, north)) % 360.0
    if direction == 360.0:  # a tiny negative angle rounds up to the full circle
        direction = 0.0
    length = math.hypot(east, north)
    mean = float(np.mean(magnitudes))
    return east, north, direction, length, mean, length / mean


_EPA = Source(
    citation="U.S. EPA (2000). Meteorological Monitoring Guidance for Regulatory "
    "Modeling Applications, EPA-454/R-99-005. Office of Air Quality Planning and "
    "Standards, Research Triangle Park, NC",
    locator="section 6.2.2, Vector computations: eqs. 6.2.13 and 6.2.14, Ve = -(1/N) "
    "sum u_i sin(theta_i) and Vn = -(1/N) sum u_i cos(theta_i), the components of the "
    "flow of a wind given from where it blows; eq. 6.2.15, U_RV = (Ve^2 + Vn^2)^(1/2); "
    "eq. 6.2.16, the direction by ArcTan(Ve/Vn) or ATAN2(Ve, Vn), turned by FLOW, 180 "
    "degrees; eqs. 6.2.17 and 6.2.18, the unit vectors' components",
    url="https://www.epa.gov/sites/default/files/2020-10/documents/mmgrma_0.pdf",
)
_AMS_PERSISTENCE = Source(
    citation="American Meteorological Society. Glossary of Meteorology",
    locator="entry persistence, the sense also called constancy or steadiness: with "
    "respect to the long-term nature of the wind at a given location, the ratio of the "
    "magnitude of the mean wind vector to the average speed of the wind without regard "
    "to direction",
    url="https://glossary.ametsoc.org/wiki/Persistence",
)
_WMO_100 = Source(
    citation="WMO (2018). Guide to Climatological Practices, WMO-No. 100, 2018 "
    "edition. World Meteorological Organization, Geneva",
    locator="section 4.3: wind roses; section 4.4.2: the resultant vector from the "
    "means of the eastward and northward components, of zero magnitude for opposing "
    "directions of equal speed, and the prevailing direction, the modal value, for "
    "directions; section 4.5.1: the joint frequency of wind speed and direction as a "
    "contingency table",
    url="https://library.wmo.int/viewer/60113",
)
_CF = Source(
    citation="CF Standard Name Table, version 95. Climate and Forecast (CF) metadata "
    "conventions",
    locator="wind_from_direction and sea_surface_wave_from_direction: 'from_direction' "
    "is the direction from which the velocity vector comes; "
    "sea_water_velocity_to_direction (alias direction_of_sea_water_velocity): "
    "'to_direction' the direction towards which it is headed; both a bearing in the "
    "usual geographical sense, measured positive clockwise from due north",
    url="https://cfconventions.org/Data/cf-standard-names/current/build/"
    "cf-standard-name-table.html",
)
_METOFFICE_BEAUFORT = Source(
    citation="Met Office. Beaufort wind force scale",
    locator="the table of the scale: force 0, calm, below 1 knot, to force 12, "
    "hurricane, 64 knots or 33 m/s and more",
    url="https://www.metoffice.gov.uk/weather/guides/coast-and-sea/beaufort-scale",
)
_SPEED_REASON = (
    "no wind, current or wave on Earth reaches 10,000 m/s: the bound leaves room for "
    "magnitudes in any unit of speed"
)
_BASE_DIRECTIONS: Final = (350.0, 10.0, 20.0, 340.0, 5.0, 30.0, 200.0)
_BASE_MAGNITUDES: Final = (5.2, 6.1, 4.0, 7.3, 3.3, 2.5, 1.0)


def _fsum_components(run: Callable[..., Values]) -> None:
    rng = np.random.default_rng(20261207)
    samples = [(list(_BASE_DIRECTIONS), list(_BASE_MAGNITUDES))]
    for _ in range(200):
        size = int(rng.integers(1, 80))
        drawn = rng.uniform(0.0, 360.0, size)
        lengths = rng.uniform(0.0, 33.0, size)
        lengths[0] = max(lengths[0], 0.1)
        samples.append((drawn.tolist(), lengths.tolist()))
    for directions, magnitudes in samples:
        out = run(directions=directions, magnitudes=magnitudes)
        n = len(directions)
        angles = [math.radians(d) for d in directions]
        east = math.fsum(
            m * math.sin(a) for m, a in zip(magnitudes, angles, strict=True)
        )
        north = math.fsum(
            m * math.cos(a) for m, a in zip(magnitudes, angles, strict=True)
        )
        east, north = east / n, north / n
        scale = max(magnitudes)
        for name, expected in (("mean_east", east), ("mean_north", north)):
            assert_within(
                out.real(name),
                expected,
                abs=1e-14 * scale,
                reason="NumPy's pairwise sums of the components against math.fsum: a "
                "few ulps of the largest magnitude",
            )
        length = math.hypot(east, north)
        assert_within(
            out.real("resultant_magnitude"),
            length,
            abs=1e-14 * scale,
            reason="the length of components a few ulps apart",
        )
        if length < 1e-6 * scale:
            continue  # the direction of a near-zero vector is noise
        turn = math.degrees(math.atan2(east, north)) - out.real("resultant_direction")
        assert_within(
            (turn + 180.0) % 360.0 - 180.0,
            0.0,
            abs=1e-6,
            reason="atan2 of components a few ulps of the largest magnitude apart, "
            "over a length of at least 1e-6 of it: within 1e-8 radians",
        )


RESULTANT_VECTOR: Final[FormulaSpec] = FormulaSpec(
    name="resultant_vector",
    title="Resultant vector of directions with magnitudes and its steadiness",
    function="statystyk.directions.resultant_vector",
    family="statistic",
    equation="e = sum(m_i sin theta_i) / n, v = sum(m_i cos theta_i) / n; theta_R = "
    "atan2(e, v) mod 360; V = sqrt(e^2 + v^2); mbar = sum(m_i) / n; s = V / mbar",
    latex=r"\bar{e} = \frac{1}{n}\sum_i m_i \sin\theta_i,\quad \bar{v} = \frac{1}{n}"
    r"\sum_i m_i \cos\theta_i,\quad \theta_R = \operatorname{atan2}(\bar{e}, \bar{v}) "
    r"\bmod 360^\circ,\quad V = \sqrt{\bar{e}^2 + \bar{v}^2},\quad \bar{m} = "
    r"\frac{1}{n}\sum_i m_i,\quad s = \frac{V}{\bar{m}}",
    variables=(
        Variable(
            name="directions",
            symbol="theta_i",
            unit="degree",
            kind="real_array",
            description="The bearing of each vector, clockwise from north; 360 is "
            "north.",
            physical=Range(low=0.0, high=360.0),
            applicability="unstated",
            typical=Range(low=0.0, high=360.0, source=_CF),
        ),
        Variable(
            name="magnitudes",
            symbol="m_i",
            unit="m/s",
            kind="real_array",
            description="The magnitude of each vector, a speed or another length; the "
            "results' magnitudes are in its unit.",
            physical=Range(low=0.0, test_high=1.0e4, test_reason=_SPEED_REASON),
            applicability="unstated",
            typical=Range(low=0.0, high=33.0, source=_METOFFICE_BEAUFORT),
        ),
    ),
    outputs=(
        Output(
            name="mean_east",
            unit="m/s",
            symbol="e",
            description="The mean east component of the vectors.",
            physical=Range(),
        ),
        Output(
            name="mean_north",
            unit="m/s",
            symbol="v",
            description="The mean north component of the vectors.",
            physical=Range(),
        ),
        Output(
            name="resultant_direction",
            unit="degree",
            symbol="theta_R",
            description="The bearing of the mean vector, in the convention of the "
            "directions.",
            physical=Range(low=0.0, high=360.0, high_inclusive=False),
        ),
        Output(
            name="resultant_magnitude",
            unit="m/s",
            symbol="V",
            description="The length of the mean vector.",
            physical=Range(low=0.0),
        ),
        Output(
            name="mean_magnitude",
            unit="m/s",
            symbol="mbar",
            description="The mean magnitude without regard to direction.",
            physical=Range(low=0.0, low_inclusive=False),
        ),
        Output(
            name="steadiness",
            unit="-",
            symbol="s",
            description="The length of the mean vector over the mean magnitude: 1 when "
            "every vector points the same way, 0 when they cancel.",
            physical=Range(low=0.0, high=1.0),
            boundary_tolerance=1e-13,
        ),
    ),
    sources=(_EPA, _AMS_PERSISTENCE, _WMO_100, _CF),
    constraints=(
        Constraint(
            name="same_length",
            cls="physical",
            check=lambda x: x.array("directions").shape == x.array("magnitudes").shape,
            text="one magnitude per direction",
            source=_EPA,
            satisfied={"magnitudes": [5.2, 6.1, 4.0, 7.3, 3.3, 2.5, 1.0]},
            violated={"magnitudes": [5.2, 6.1, 4.0, 7.3, 3.3, 2.5]},
        ),
        Constraint(
            name="some_magnitude",
            cls="precondition",
            check=lambda x: bool(np.any(x.array("magnitudes") > 0.0)),
            text="some magnitude above 0: the mean magnitude divides the steadiness",
            source=_AMS_PERSISTENCE,
            satisfied={"magnitudes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0]},
            violated={"magnitudes": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
        ),
    ),
    properties=Properties(
        units="homogeneous",
        scalings=(
            Scaling(
                name="magnitudes_in_another_unit",
                inputs={"magnitudes": 1.0},
                outputs={
                    "mean_east": 1.0,
                    "mean_north": 1.0,
                    "resultant_magnitude": 1.0,
                    "mean_magnitude": 1.0,
                },
                tolerance=Tolerance(
                    rel=1e-15,
                    reason="doubling the magnitudes doubles every product and sum "
                    "exactly in binary",
                ),
            ),
        ),
        symmetries=(
            Symmetry(
                name="reversed_order",
                text="the vectors in reverse order give the same steadiness",
                inputs=lambda x: {
                    "directions": x.array("directions")[::-1].copy(),
                    "magnitudes": x.array("magnitudes")[::-1].copy(),
                },
                outputs=lambda out: {"steadiness": out.real("steadiness")},
                tolerance=Tolerance(
                    abs=1e-12,
                    reason="the same terms summed in another order: a few ulps of the "
                    "largest magnitude over the mean magnitude, per term",
                ),
            ),
        ),
        limits=(
            Limit(
                name="one_vector",
                text="a single vector is its own mean, with a steadiness of 1",
                inputs={"directions": [30.0], "magnitudes": [2.0]},
                expected={
                    "resultant_direction": 30.0,
                    "resultant_magnitude": 2.0,
                    "mean_magnitude": 2.0,
                    "steadiness": 1.0,
                },
                tolerance=Tolerance(
                    abs=1e-13,
                    reason="the sine and cosine of an angle and atan2 of them give it "
                    "back within a few ulps",
                ),
            ),
            Limit(
                name="opposite_vectors",
                text="two equal vectors in opposite directions cancel: V = 0 and s = 0 "
                "(WMO-No. 100, section 4.4.2)",
                inputs={"directions": [90.0, 270.0], "magnitudes": [3.0, 3.0]},
                expected={"resultant_magnitude": 0.0, "steadiness": 0.0},
                tolerance=Tolerance(
                    abs=1e-15,
                    reason="the sines and cosines of the rounded angles cancel to a "
                    "few 1e-16 of the magnitude",
                ),
            ),
            Limit(
                name="exact_sums",
                text="the components, length and direction are those of EPA's eqs. "
                "6.2.13 to 6.2.16, the signs of the components aside, with sums by "
                "math.fsum",
                check=_fsum_components,
            ),
        ),
    ),
    validation="none: a description of a series of vectors; EPA (2000) prescribes it "
    "for the hourly winds of regulatory monitoring, WMO-No. 100 for climate summaries",
    formula_version=1,
    status="oracle only",
    conventions=(
        "bearings in degrees clockwise from north, 0 to 360, 360 north as 0; the "
        "components are those of vectors that point to the directions as given, so "
        "the resultant direction is in their convention, from or to (CF): for winds "
        "given from where they blow it is where the mean wind blows from",
        "EPA's eqs. 6.2.13 and 6.2.14 have the opposite sign: the components of where "
        "a wind given from its origin blows to (u and v), which eq. 6.2.16 turns back "
        "by 180 degrees (FLOW); without the signs atan2 needs no turn, and the "
        "direction, length and steadiness are the same",
        "the direction atan2(e, v) taken into [0, 360); at e = v = 0 it has none and "
        "the formula gives 0, as scipy.stats.circmean does",
        "near V = 0 the direction is ill-conditioned: a rounding moves it; read it "
        "with the steadiness",
        "the unit vector mean of EPA's eqs. 6.2.17 and 6.2.18 is this formula with "
        "every magnitude 1",
    ),
    assumptions=(
        "the vectors are samples of equal weight: a regular series, one value per "
        "interval",
    ),
    traps={
        "singular_at_bound": "atan2 at e = v = 0 has no direction: limit "
        "opposite_vectors and test_cancelling_vectors_point_north",
        "gap_propagation": "type cases directions-nan_element and "
        "magnitudes-nan_element: a gap is refused",
        "many_small_terms": "test_many_vectors_keep_their_sums: 100,000 vectors "
        "against math.fsum of the components",
    },
    oracles=(
        Oracle(
            kind="algorithm",
            description="EPA's (2000) eqs. 6.2.13 to 6.2.16 with sums by math.fsum",
            test="tests/unit/test_formulas_directions.py (limit exact_sums)",
        ),
        Oracle(
            kind="established",
            description="scipy.stats.circmean of the unit vectors' angles (SciPy 1.18)",
            test="tests/unit/test_formulas_directions.py "
            "(test_the_unit_vector_direction_is_scipys)",
            conventions=(
                "circmean returns the mean angle in [0, 2 pi) counterclockwise from "
                "its zero; the bearing is that of the angle 90 degrees minus it",
            ),
        ),
    ),
    base={
        "directions": list(_BASE_DIRECTIONS),
        "magnitudes": list(_BASE_MAGNITUDES),
    },
)

SPECS: Final[tuple[FormulaSpec, ...]] = (RESULTANT_VECTOR,)
"""The Tier A formula of the module."""


def resultant_vector(
    directions: NDArray[np.float64] | Sequence[float],
    magnitudes: NDArray[np.float64] | Sequence[float],
) -> ResultantVector:
    """Return the mean of vectors and its steadiness, spec resultant_vector.

    Parameters
    ----------
    directions : array_like of float
        The bearing of each vector [degrees].
    magnitudes : array_like of float
        The magnitude of each vector.

    Returns
    -------
    ResultantVector
        The mean components, the resultant direction and magnitude, the mean
        magnitude and the steadiness.

    Raises
    ------
    InvalidParameterError
        If the vectors are refused by the spec: none, not finite, out of range, of
        different lengths or all of zero magnitude.
    """
    x = checked_inputs(RESULTANT_VECTOR, directions=directions, magnitudes=magnitudes)
    east, north, direction, length, mean, steadiness = _resultant(
        x.array("directions"), x.array("magnitudes")
    )
    out = checked_outputs(
        RESULTANT_VECTOR,
        {
            "mean_east": east,
            "mean_north": north,
            "resultant_direction": direction,
            "resultant_magnitude": length,
            "mean_magnitude": mean,
            "steadiness": steadiness,
        },
    )
    return ResultantVector(
        out.real("mean_east"),
        out.real("mean_north"),
        out.real("resultant_direction"),
        out.real("resultant_magnitude"),
        out.real("mean_magnitude"),
        out.real("steadiness"),
    )


@dataclass
class MeanVector(JsonResultMixin):
    """The mean vector of a series of directions with magnitudes.

    Attributes
    ----------
    convention : str
        ``"from"`` or ``"to"``: the convention of the directions and of
        ``resultant_direction``.
    unit_vectors : bool
        ``True`` when no magnitudes were given and every vector has length 1.
    calm : float or None
        The threshold below which a magnitude is a calm; ``None`` when none was given,
        and a calm is then a magnitude of 0.
    mean_east, mean_north : float
        The means of the east and north components of the vectors that point to the
        directions as given: of a wind given from where it blows, minus its u, v.
    resultant_direction : float or None
        The bearing of the mean vector [degrees]; ``None`` when every magnitude is 0.
    resultant_magnitude : float
        The length of the mean vector.
    mean_magnitude : float
        The mean magnitude without regard to direction (1 for unit vectors).
    steadiness : float or None
        ``resultant_magnitude`` over ``mean_magnitude``, 0 to 1 (also called the
        persistence or constancy); ``None`` when every magnitude is 0.
    count : int
        Pairs averaged, calms included.
    calm_count : int
        The calms among them, those with a direction and those without one.
    calms_without_direction : int
        The calms without a direction, counted as vectors of length 0.
    missing : int
        Pairs left out for a missing value (a missing direction of a calm is no
        missing value).
    """

    convention: str
    unit_vectors: bool
    calm: float | None
    mean_east: float
    mean_north: float
    resultant_direction: float | None
    resultant_magnitude: float
    mean_magnitude: float
    steadiness: float | None
    count: int
    calm_count: int
    calms_without_direction: int
    missing: int


def mean_vector(
    directions: Sequence[float] | NDArray[Any],
    magnitudes: Sequence[float] | NDArray[Any] | None = None,
    *,
    calm: float | None = None,
    convention: str = "from",
) -> MeanVector:
    """Average directions with magnitudes as vectors.

    A calm (:func:`is_calm`, and a magnitude of 0 at any threshold) whose direction is
    missing or is no bearing is a vector of length 0; one with a direction keeps its
    direction and magnitude. Every other pair with a missing value in either list is
    left out. Without magnitudes every vector has length 1 and none is a calm. The mean
    of the pairs left is :func:`resultant_vector`; when every magnitude is 0 the mean
    vector is zero and has no direction nor steadiness.

    Parameters
    ----------
    directions : array_like of float
        Bearings from 0 to 360 degrees, clockwise from north; ``NaN`` is missing.
    magnitudes : array_like of float, optional
        The magnitude of each direction, at least 0; ``NaN`` is missing. By default
        unit vectors.
    calm : float, optional
        A magnitude below it is a calm, as in :func:`rose`; by default only a magnitude
        of 0 is. Not without magnitudes.
    convention : {"from", "to"}, optional
        What the directions give: where the quantity comes from (the default) or goes
        to; the resultant direction is in the same convention.

    Returns
    -------
    MeanVector
        The mean components, the resultant direction and magnitude, the mean
        magnitude, the steadiness and the counts of pairs.

    Raises
    ------
    InvalidParameterError
        If the lists are not numbers of one length, a direction lies outside
        [0, 360] (but that of a calm), a magnitude is negative, or ``calm`` or
        ``convention`` is refused (``calm`` also without magnitudes).
    CalculationError
        If every pair is missing.
    """
    named = _convention(convention)
    _check_calm(calm)
    unit = magnitudes is None
    if unit and calm is not None:
        raise InvalidParameterError(
            "Option 'calm' needs magnitudes: a unit vector is no calm",
            details={"option": "calm", "reason": "not_applicable"},
            hint="Give the magnitudes, or leave out calm.",
        )
    d = numbers("directions", directions)
    m = np.ones_like(d) if magnitudes is None else _pairs(d, magnitudes)[1]
    _check_magnitudes(m)
    calms = is_calm(m, calm) | (m == 0.0)
    still = calms & ~((d >= 0.0) & (d <= 360.0))  # no bearing: NaN or a code
    d, m = np.where(still, 0.0, d), np.where(still, 0.0, m)
    keep = ~(np.isnan(d) | np.isnan(m))
    count = int(keep.sum())
    if count == 0:
        raise _nothing_left(int(d.size))
    _check_directions(np.where(keep, d, np.nan))
    d, m = d[keep], m[keep]
    missing = int(keep.size) - count
    calm_count, without_direction = int(calms.sum()), int(still.sum())
    if not (m > 0.0).any():
        return MeanVector(
            convention=named,
            unit_vectors=unit,
            calm=None if calm is None else float(calm),
            mean_east=0.0,
            mean_north=0.0,
            resultant_direction=None,
            resultant_magnitude=0.0,
            mean_magnitude=0.0,
            steadiness=None,
            count=count,
            calm_count=calm_count,
            calms_without_direction=without_direction,
            missing=missing,
        )
    found = resultant_vector(d, m)
    return MeanVector(
        convention=named,
        unit_vectors=unit,
        calm=None if calm is None else float(calm),
        mean_east=found.mean_east,
        mean_north=found.mean_north,
        resultant_direction=found.resultant_direction,
        resultant_magnitude=found.resultant_magnitude,
        mean_magnitude=found.mean_magnitude,
        steadiness=found.steadiness,
        count=count,
        calm_count=calm_count,
        calms_without_direction=without_direction,
        missing=missing,
    )


# --- the Tier B declarations (Nogat CMP-2.2) --------------------------------------

TIER_B: Final = (
    TierBSpec(
        name="direction_sectors",
        function="statystyk.directions.sector_indices",
        definition="The sector i of a bearing theta among n equal sectors of width "
        "w = 360 / n centred on i w: theta in [i w - w / 2, i w + w / 2) around the "
        "circle; with 2 n theta = 720 q + r, 0 <= r < 720, i = (q + [r >= 360]) mod n",
        convention="sector 0 centred on north; a sector closed on its anticlockwise "
        "edge and open on its clockwise one; 360 is north, as 0",
        source=_WMO_100,
    ),
    TierBSpec(
        name="direction_rose",
        function="statystyk.directions.rose",
        definition="The number of pairs of direction and magnitude in each direction "
        "sector and magnitude class (statystyk.joint.class_indices), the calms apart, "
        "their shares of the pairs counted, the sums per sector and per class and the "
        "prevailing sector, the one with the most pairs",
        convention="a magnitude below the calm threshold is a calm whatever its "
        "direction; any other pair with a missing value is left out and counted; the "
        "shares are fractions of the pairs counted, calms included; a tie of sectors "
        "goes to the first; from or to names the result and changes no count",
        source=_WMO_100,
    ),
    TierBSpec(
        name="tens_of_degrees",
        function="statystyk.directions.tens_in_sectors",
        definition="The largest and the smallest number of the directions 10, 20, ..., "
        "360 degrees in a sector, for directions that are all multiples of 10",
        convention="none when 360 / n is a multiple of 10: every sector then holds as "
        "many (16 sectors hold 3 or 2, and north, east, south and west count half as "
        "many directions again as the others)",
        source=Source(
            citation="Droppo, J.G. and Napier, B.A. (2008). Wind direction bias in "
            "generating wind roses and conducting sector-based air dispersion "
            "modeling. Journal of the Air & Waste Management Association 58(7), "
            "913-918",
            locator="the bias of directions reported in tens of degrees in a rose of "
            "16 sectors",
            url="https://www.osti.gov/biblio/943391",
        ),
    ),
    TierBSpec(
        name="mean_vector_of_a_series",
        function="statystyk.directions.mean_vector",
        definition="The resultant vector of the pairs of a series that have both "
        "values and of its calms without a direction, vectors of length 0; unit "
        "vectors without magnitudes; a zero vector without direction or steadiness "
        "when every magnitude is 0",
        convention="a calm as in direction_rose, a magnitude below the calm "
        "threshold, and a magnitude of 0 at any threshold; a calm with a direction "
        "keeps its direction and magnitude, one whose direction is missing or a code "
        "is a zero vector, whatever its magnitude below the threshold; any other pair "
        "with a missing value is left out and counted; the unit vector mean of EPA's "
        "eqs. 6.2.17 and 6.2.18 without magnitudes",
        source=_EPA,
    ),
)
"""The Tier B formulas of the module (CMP-2.2)."""

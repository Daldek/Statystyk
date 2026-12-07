"""Frequency tables of classes: the joint table of two magnitudes.

A magnitude falls in class ``k`` of the strictly increasing bounds ``b_0 < b_1 < ... <
b_n`` when ``b_k <= x < b_(k+1)``; the last class ``[b_n, inf)`` is open, and a value
below ``b_0`` belongs to no class and is refused (:func:`class_indices`). The joint
table counts the pairs of two magnitudes by their two classes (:func:`joint_frequency`):
the scatter diagram of significant wave height and peak period, for instance. A pair
with a missing value (``NaN``) in either magnitude is left out and counted as missing.
The direction rose of :mod:`statystyk.directions` classes its magnitudes the same way.

These are Tier B of Nogat's computation standard (CMP-1.1): the table counts by class
bounds the caller gives and estimates, fits or tests nothing. :data:`TIER_B` declares
them with their source; ``docs/FORMULAS.md`` shows them.

Examples
--------
Four pairs of wave height and period in two classes each:

>>> heights, periods = [0.2, 0.7, 1.4, 0.6], [3.0, 5.5, 6.0, 4.0]
>>> table = joint_frequency(heights, periods, x_bounds=[0.0, 0.5], y_bounds=[0.0, 5.0])
>>> table.counts
[[1, 0], [1, 2]]
>>> table.x_counts, table.y_counts, table.total
([1, 3], [2, 2], 4)

References
----------
WMO (1998): Guide to Wave Analysis and Forecasting, second edition, WMO-No. 702,
    section 9.3.3 (the joint distribution of height and period, the scatter table).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, Final

import numpy as np
from numpy.typing import NDArray
from szkarpawa._serialization import JsonResultMixin
from szkarpawa.exceptions import CalculationError, InvalidParameterError
from szkarpawa.nogat_formulas import FormulaSpec, Source, TierBSpec

__all__ = [
    "SPECS",
    "TIER_B",
    "JointFrequency",
    "check_bounds",
    "class_indices",
    "joint_frequency",
    "numbers",
]


def numbers(option: str, values: Sequence[float] | NDArray[Any]) -> NDArray[np.float64]:
    """Return a one-dimensional array of finite numbers or ``NaN``.

    Parameters
    ----------
    option : str
        Name of the argument (reported in ``details``).
    values : array_like of float
        The values; ``NaN`` marks a missing one.

    Returns
    -------
    numpy.ndarray
        The values as ``float64``.

    Raises
    ------
    InvalidParameterError
        If the values are not a one-dimensional list of numbers or one is infinite.
    """
    try:
        array = np.asarray(values, dtype=np.float64)
    except (TypeError, ValueError):
        raise InvalidParameterError(
            f"Option {option!r}: must be a list of numbers",
            details={"option": option, "reason": "type"},
        ) from None
    if array.ndim != 1:
        raise InvalidParameterError(
            f"Option {option!r}: must be a one-dimensional list of numbers",
            details={"option": option, "reason": "type"},
        )
    infinite = np.flatnonzero(np.isinf(array))
    if infinite.size:
        index = int(infinite[0])
        raise InvalidParameterError(
            f"Option {option!r}: item {index} is not finite",
            details={"option": option, "reason": "not_finite", "index": index},
        )
    return array


def check_bounds(
    option: str, bounds: Sequence[float] | NDArray[Any]
) -> NDArray[np.float64]:
    """Return the class bounds: at least one, finite, non-negative, strictly increasing.

    Parameters
    ----------
    option : str
        Name of the argument (reported in ``details``).
    bounds : array_like of float
        The lower bound of each class; the last class is open above.

    Returns
    -------
    numpy.ndarray
        The bounds as ``float64``.

    Raises
    ------
    InvalidParameterError
        If there is no bound, or a bound is missing, negative or not above the one
        before it.
    """
    array = numbers(option, bounds)
    if array.size == 0:
        raise InvalidParameterError(
            f"Option {option!r}: give at least one class bound",
            details={"option": option, "reason": "empty"},
        )
    if np.isnan(array).any() or (array < 0.0).any():
        raise InvalidParameterError(
            f"Option {option!r}: the class bounds are numbers of at least 0",
            details={"option": option, "reason": "out_of_range"},
        )
    if (np.diff(array) <= 0.0).any():
        raise InvalidParameterError(
            f"Option {option!r}: the class bounds must increase strictly",
            details={"option": option, "reason": "not_increasing"},
        )
    return array


def class_indices(
    option: str, values: NDArray[np.float64], bounds: NDArray[np.float64]
) -> NDArray[np.intp]:
    """Return the class of each value: ``k`` where ``bounds[k] <= value < bounds[k+1]``.

    Parameters
    ----------
    option : str
        Name of the argument of the values (reported in ``details``).
    values : numpy.ndarray
        Values, each at least ``bounds[0]``; a ``NaN`` is not checked and its index
        means nothing.
    bounds : numpy.ndarray
        Bounds checked by :func:`check_bounds`; the last class is open above.

    Returns
    -------
    numpy.ndarray
        The index of the class of each value, ``0`` to ``len(bounds) - 1``.

    Raises
    ------
    InvalidParameterError
        If a value lies below the first bound (``details.index`` is its position in
        ``values``, ``details.value`` the value).
    """
    below = np.flatnonzero(values < bounds[0])
    if below.size:
        index = int(below[0])
        value = float(values[index])
        raise InvalidParameterError(
            f"Option {option!r}: {value:g} lies below the first class bound "
            f"{float(bounds[0]):g}",
            details={
                "option": option,
                "reason": "below_first_bound",
                "index": index,
                "value": value,
            },
            hint="Start the bounds at 0 or at the smallest value.",
        )
    return np.searchsorted(bounds, values, side="right") - 1


def _same_length(first: str, a: NDArray[Any], second: str, b: NDArray[Any]) -> None:
    if a.size != b.size:
        raise InvalidParameterError(
            f"Options {first!r} and {second!r}: {a.size} and {b.size} values; give "
            "one pair per row",
            details={
                "option": second,
                "reason": "length_mismatch",
                first: int(a.size),
                second: int(b.size),
            },
        )


def _shares(counts: NDArray[np.int64], total: int) -> list[Any]:
    shares: list[Any] = (counts / total).tolist()
    return shares


@dataclass
class JointFrequency(JsonResultMixin):
    """The joint frequency table of two magnitudes.

    Attributes
    ----------
    x_bounds, y_bounds : list of float
        The lower bounds of the classes of each magnitude; the last class is open.
    counts : list of list of int
        Pairs per class of x (rows) and class of y (columns).
    shares : list of list of float
        ``counts`` over ``total``.
    x_counts, y_counts : list of int
        Pairs per class of x and per class of y (the table's margins).
    x_shares, y_shares : list of float
        The margins over ``total``.
    total : int
        Pairs counted.
    missing : int
        Pairs left out for a missing value in either magnitude.
    """

    x_bounds: list[float]
    y_bounds: list[float]
    counts: list[list[int]]
    shares: list[list[float]]
    x_counts: list[int]
    y_counts: list[int]
    x_shares: list[float]
    y_shares: list[float]
    total: int
    missing: int


def joint_frequency(
    x_values: Sequence[float] | NDArray[Any],
    y_values: Sequence[float] | NDArray[Any],
    *,
    x_bounds: Sequence[float] | NDArray[Any],
    y_bounds: Sequence[float] | NDArray[Any],
) -> JointFrequency:
    """Count pairs of two magnitudes by their classes.

    Parameters
    ----------
    x_values, y_values : array_like of float
        The magnitudes, one pair per position; ``NaN`` marks a missing value.
    x_bounds, y_bounds : array_like of float
        The lower bounds of the classes of each magnitude, strictly increasing and at
        least 0; class ``k`` is ``[b_k, b_(k+1))`` and the last one is open.

    Returns
    -------
    JointFrequency
        The counts and shares by the two classes, the margins and the counts of
        pairs.

    Raises
    ------
    InvalidParameterError
        If the values are not lists of numbers of the same length, the bounds are
        refused (:func:`check_bounds`) or a value lies below its first bound.
    CalculationError
        If every pair has a missing value.
    """
    x = numbers("x_values", x_values)
    y = numbers("y_values", y_values)
    _same_length("x_values", x, "y_values", y)
    xb = check_bounds("x_bounds", x_bounds)
    yb = check_bounds("y_bounds", y_bounds)
    keep = ~(np.isnan(x) | np.isnan(y))
    total = int(keep.sum())
    if total == 0:
        raise CalculationError(
            f"All {x.size} pairs have a missing value; nothing to count",
            details={"n_values": int(x.size), "n_missing": int(x.size)},
        )
    # Classed on the whole lists, so an error's index is the pair's position.
    rows = class_indices("x_values", np.where(keep, x, np.nan), xb)[keep]
    columns = class_indices("y_values", np.where(keep, y, np.nan), yb)[keep]
    counts = np.zeros((xb.size, yb.size), dtype=np.int64)
    np.add.at(counts, (rows, columns), 1)
    x_counts = counts.sum(axis=1)
    y_counts = counts.sum(axis=0)
    return JointFrequency(
        x_bounds=xb.tolist(),
        y_bounds=yb.tolist(),
        counts=counts.tolist(),
        shares=_shares(counts, total),
        x_counts=x_counts.tolist(),
        y_counts=y_counts.tolist(),
        x_shares=_shares(x_counts, total),
        y_shares=_shares(y_counts, total),
        total=total,
        missing=int(x.size) - total,
    )


# --- the Tier B declarations (Nogat CMP-2.2) --------------------------------------

_WMO_702 = Source(
    citation="WMO (1998). Guide to Wave Analysis and Forecasting, second edition, "
    "WMO-No. 702. World Meteorological Organization, Geneva",
    locator="section 9.3.3, Plotting the joint distribution of height and period: the "
    "joint frequency table or scatter table, data counted into bins of height and "
    "period and the totals divided by the grand total; the grand total given with it",
    url="https://www.jodc.go.jp/jodcweb/info/ioc_doc/JCOMM_Other/WMO702.pdf",
)

SPECS: Final[tuple[FormulaSpec, ...]] = ()
"""The module has no Tier A formula (CMP-1.1): see :data:`TIER_B`."""

TIER_B: Final = (
    TierBSpec(
        name="magnitude_classes",
        function="statystyk.joint.class_indices",
        definition="The class k of a magnitude x among the strictly increasing bounds "
        "b_0 < ... < b_n: b_k <= x < b_(k+1), the last class [b_n, inf) open",
        convention="classes closed below and open above, as a scatter diagram counts; "
        "a value below b_0 has no class and is refused, never put in the first",
        source=_WMO_702,
    ),
    TierBSpec(
        name="joint_frequency",
        function="statystyk.joint.joint_frequency",
        definition="The number of pairs (x, y) in each class of x and class of y, "
        "their shares of the pairs counted and the margins",
        convention="a pair with a missing value in either magnitude is left out and "
        "counted as missing; the shares are fractions of the pairs counted",
        source=_WMO_702,
    ),
)
"""The Tier B formulas of the module (CMP-2.2)."""

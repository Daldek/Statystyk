"""The lag-one serial correlation of a series and the check of a test's independence.

The trend and homogeneity tests take the values as independent. Correlated ones, a wet
year after a wet year, make them reject too often. The correlation of neighbouring
values with the limit it keeps for independent ones is declared by its spec
:data:`LAG_ONE_CORRELATION` (``lag_one_correlation``, :func:`lag_one_correlation`);
``docs/FORMULAS.md`` shows its equation, constants, ranges and sources.

A trend or a step correlates neighbouring values by itself, so
:func:`serial_correlation` takes the change the test found out of the series first and
answers only where the correlation of the rest is above its limit (:data:`TIER_B`).
The operations turn the answer into the notice ``serial_correlation``; the tests and
their p-values stay as they are.

References
----------
Yue, S., Pilon, P., Phinney, B., Cavadias, G. (2002). The influence of autocorrelation
    on the ability to detect trend in hydrological series. Hydrological Processes, 16,
    1807–1829.
Anderson, R.L. (1942). Distribution of the serial correlation coefficients. Annals of
    Mathematical Statistics, 13(1), 1–13.

Examples
--------
Each year repeats most of the year before it:

>>> import numpy as np
>>> levels = [4.0, 5.0, 6.0, 6.0, 7.0, 6.0, 5.0, 4.0, 3.0, 2.0, 2.0, 3.0]
>>> found = lag_one_correlation(levels)
>>> round(found.correlation, 3), round(found.upper_limit, 3)
(0.894, 0.382)

A straight line is correlated only by its trend, which the test looks for:

>>> line = np.arange(12.0)
>>> serial_correlation(line, line) is None
True
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from fractions import Fraction
from typing import Final, NamedTuple

import numpy as np
from numpy.typing import NDArray
from szkarpawa import checked_inputs, checked_outputs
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

from statystyk.aggregates import _deviations

__all__ = [
    "LAG_ONE_CORRELATION",
    "SPECS",
    "TIER_B",
    "LagOneCorrelation",
    "lag_one_correlation",
    "serial_correlation",
]


class LagOneCorrelation(NamedTuple):
    """The correlation of neighbouring values (spec ``lag_one_correlation``).

    Attributes
    ----------
    correlation : float
        The lag-one serial correlation coefficient.
    upper_limit : float
        The upper limit of the coefficient of independent values.
    """

    correlation: float
    upper_limit: float


_YUE: Final = (
    "Yue, S., Pilon, P., Phinney, B., Cavadias, G. (2002). The influence of "
    "autocorrelation on the ability to detect trend in hydrological series. "
    "Hydrological Processes 16, 1807-1829"
)
_YUE_URL: Final = "https://doi.org/10.1002/hyp.1095"
_YUE_R1: Final = Source(
    citation=_YUE,
    locator="eqs. 14a and 14b, p. 1813: r_k = [1/(n - k)] sum (X_t - mean)(X_(t+k) - "
    "mean) / {(1/n) sum (X_t - mean)^2}, after Salas et al. (1980)",
    url=_YUE_URL,
)
_YUE_LIMITS: Final = Source(
    citation=_YUE,
    locator="Appendix B, eq. B1, p. 1827: [-1 - 1.645 sqrt(n - 2)] / (n - 1) <= r1 <= "
    "[-1 + 1.645 sqrt(n - 2)] / (n - 1), the two-tailed test at 0.10, after Anderson "
    "(1942), Yevjevich (1972) and Salas et al. (1980)",
    url=_YUE_URL,
)
_YUE_DETRENDED: Final = Source(
    citation=_YUE,
    locator="steps 1 and 2, p. 1822: the series is detrended by Sen's slope and r1 "
    "computed from the rest",
    url=_YUE_URL,
)
_ANDERSON: Final = Source(
    citation="Anderson, R.L. (1942). Distribution of the serial correlation "
    "coefficients. Annals of Mathematical Statistics 13(1), 1-13",
    access="author-provided",
)
_QUANTILE: Final = Constant(
    name="normal_quantile",
    value=Fraction(1645, 1000),
    unit="-",
    symbol="z",
    source=_YUE_LIMITS,
)

_WAVE: Final = (4.0, 5.0, 6.0, 6.0, 7.0, 6.0, 5.0, 4.0, 3.0, 2.0, 2.0, 3.0)
"""Twelve values that rise and fall slowly: the base of the generated tests."""


def _lag_one(data: NDArray[np.float64]) -> LagOneCorrelation:
    n = data.size
    deviations, _, _ = _deviations(data)
    products = float(np.sum(deviations[1:] * deviations[:-1])) / (n - 1)
    variance = float(np.sum(deviations * deviations)) / n
    limit = (-1.0 + float(_QUANTILE.value) * math.sqrt(n - 2)) / (n - 1)
    return LagOneCorrelation(products / variance, limit)


def _exact_fractions(run: Callable[..., Values]) -> None:
    """Check the coefficient against its definition in exact rational arithmetic."""
    rng = np.random.default_rng(20261223)
    for n in (3, 4, 12, 31, 60):
        values = np.round(rng.gamma(2.0, 20.0, size=n), 2).tolist()
        exact = [Fraction(value) for value in values]
        mean = sum(exact, Fraction(0)) / n
        products = sum(
            ((exact[i] - mean) * (exact[i + 1] - mean) for i in range(n - 1)),
            Fraction(0),
        )
        squares = sum(((x - mean) ** 2 for x in exact), Fraction(0))
        assert_within(
            run(values=values).real("correlation"),
            float(products / (n - 1) / (squares / n)),
            abs=1e-14,
            reason="the definition in fractions, rounded once; the code's pairwise "
            "sums of up to sixty products round within a few ulp of the variance",
        )


LAG_ONE_CORRELATION: Final[FormulaSpec] = FormulaSpec(
    name="lag_one_correlation",
    title="Lag-one serial correlation coefficient and its upper limit for independent "
    "values",
    function="statystyk.autocorrelation.lag_one_correlation",
    family="statistic",
    equation="r1 = [sum_{t<n} (x_t - mean)(x_(t+1) - mean) / (n - 1)] / [sum_t (x_t - "
    "mean)^2 / n]; upper limit = [-1 + 1.645 sqrt(n - 2)] / (n - 1)",
    latex=r"r_1 = \frac{\frac{1}{n-1}\sum_{t=1}^{n-1}(x_t - \bar{x})(x_{t+1} - "
    r"\bar{x})}{\frac{1}{n}\sum_{t=1}^{n}(x_t - \bar{x})^2},\quad r_{1,u} = "
    r"\frac{-1 + 1.645\sqrt{n - 2}}{n - 1}",
    variables=(
        Variable(
            name="values",
            symbol="x_t",
            unit="m3/s",
            kind="real_array",
            description="The series in time order, one value per time step, in any "
            "unit.",
            physical=Range(
                test_low=-1.0e6,
                test_high=1.0e6,
                test_reason="the coefficient has no unit, so any bound tests its "
                "arithmetic: a million m3/s exceeds the discharge of every river, and "
                "a stage or the rest of a detrended series may lie below 0",
            ),
            applicability="unstated",
            typical=Range(
                low=0.81,
                high=111.0,
                source=Source(
                    citation="KZGW (2017). Aktualizacja metodyki obliczania przepływów "
                    "i opadów maksymalnych o określonym prawdopodobieństwie "
                    "przewyższenia dla zlewni kontrolowanych i niekontrolowanych, "
                    "załącznik 2 do OPZ (wersja ujednolicona)",
                    locator="tables 1.1, 1.2, 3.10 and 3.13: annual maxima of 0.81 to "
                    "111 m3/s, the series of the tests whose independence is checked",
                    url="https://kzgw.gov.pl/files/zam-pub/20170402-przeglad-i-"
                    "aktualizacja-map/zal-2-do-OPZ-ujednolicony-1.pdf",
                ),
            ),
        ),
    ),
    outputs=(
        Output(
            name="correlation",
            unit="-",
            symbol="r_1",
            description="The lag-one serial correlation coefficient.",
            physical=Range(),
        ),
        Output(
            name="upper_limit",
            unit="-",
            symbol="r_{1,u}",
            description="The limit the coefficient of independent values stays below "
            "in about 95 of 100 series.",
            physical=Range(),
        ),
    ),
    sources=(_YUE_R1, _YUE_LIMITS, _ANDERSON),
    constants=(_QUANTILE,),
    constraints=(
        Constraint(
            name="enough_values",
            cls="precondition",
            check=lambda x: x.array("values").size >= 3,
            text="n >= 3: the limit needs sqrt(n - 2) above 0",
            source=_YUE_LIMITS,
            satisfied={"values": [1.0, 2.0, 4.0, 8.0]},
            boundary={"values": [1.0, 2.0, 4.0]},
            violated={"values": [1.0, 2.0]},
        ),
        Constraint(
            name="values_not_all_equal",
            cls="precondition",
            check=lambda x: bool(np.min(x.array("values")) < np.max(x.array("values"))),
            text="min(x) < max(x): the variance divides the coefficient",
            source=_YUE_R1,
            satisfied={"values": [5.0, 5.0, 5.0, 6.0]},
            violated={"values": [5.0, 5.0, 5.0, 5.0]},
        ),
    ),
    properties=Properties(
        units="homogeneous",
        scalings=(
            Scaling(
                name="unit_of_the_series",
                inputs={"values": 1.0},
                outputs={},
                tolerance=Tolerance(
                    abs=1e-300,
                    reason="the series is divided by a power of two first, so "
                    "doubling it changes no rounding",
                ),
            ),
        ),
        symmetries=(
            Symmetry(
                name="reversed_series",
                text="the series in reverse order has the same coefficient",
                inputs=lambda x: {"values": x.array("values")[::-1].copy()},
                outputs=lambda out: {
                    "correlation": out.real("correlation"),
                    "upper_limit": out.real("upper_limit"),
                },
                tolerance=Tolerance(
                    abs=1e-9,
                    reason="the same terms summed in another order; the deviations of "
                    "a spread far below the values keep fewer digits",
                ),
            ),
        ),
        limits=(
            Limit(
                name="alternating_values",
                text="values that alternate between two levels: -1",
                inputs={"values": [1.0, 2.0] * 5},
                expected={"correlation": -1.0},
                tolerance=Tolerance(
                    abs=1e-15, reason="products and squares of 1/2, summed exactly"
                ),
            ),
            Limit(
                name="exact_fractions",
                text="the coefficient equals its definition in exact fractions",
                check=_exact_fractions,
            ),
        ),
    ),
    validation="none: a description of a series; Yue et al. (2002) apply it to annual "
    "discharges of Canadian rivers",
    formula_version=1,
    status="oracle only",
    conventions=(
        "the divisors n - 1 of the products and n of the squares (Yue et al.'s eq. "
        "14a); R's acf divides both by n, which gives (n - 1) / n of this coefficient",
        "neighbours are neighbouring values of the series as given: a gap in the "
        "years does not part them",
        "the upper limit of the two-tailed test at 0.10, that is of a one-tailed test "
        "at 0.05: only a positive correlation makes a test reject too often",
    ),
    assumptions=(
        "about normal values (Anderson 1942); a trend or a step in the series raises "
        "the coefficient too",
    ),
    traps={
        "moment_cancellation": "the variance of a spread far below the values: the "
        "deviations are centred twice (statystyk.aggregates), property "
        "reversed_series",
        "gap_propagation": "type case values-nan_element: a gap is refused",
        "singular_at_bound": "constraint case values_not_all_equal-violated: the "
        "variance 0 is refused before the division",
    },
    oracles=(
        Oracle(
            kind="exact",
            description="the definition in exact rational arithmetic (fractions)",
            test="tests/unit/test_formulas_autocorrelation.py (limit exact_fractions)",
        ),
        Oracle(
            kind="algorithm",
            description="the share of seeded independent normal series whose "
            "coefficient is above the limit, about 0.05",
            test="tests/unit/test_formulas_autocorrelation.py "
            "(test_independent_series_seldom_pass_the_limit)",
        ),
    ),
    base={"values": list(_WAVE)},
)

SPECS: Final[tuple[FormulaSpec, ...]] = (LAG_ONE_CORRELATION,)
"""The Tier A formula of the module."""

TIER_B: Final[tuple[TierBSpec, ...]] = (
    TierBSpec(
        name="independence_check",
        function="statystyk.autocorrelation.serial_correlation",
        definition="the lag_one_correlation of the series less the change its test "
        "found, given where it is above its upper limit: for series trend less Sen's "
        "line, for series homogeneity less the mean of each part of the series before "
        "and after Pettitt's change point",
        convention="a check of the test's assumption: it changes no p-value and no "
        "decision; none where the rest is constant or only the rounding of the values",
        source=_YUE_DETRENDED,
    ),
)
"""The Tier B formula of the module (Nogat CMP-2.2)."""


def lag_one_correlation(
    values: NDArray[np.float64] | Sequence[float],
) -> LagOneCorrelation:
    """Return the correlation of neighbouring values, spec lag_one_correlation.

    Parameters
    ----------
    values : array_like of float
        The series in time order.

    Returns
    -------
    LagOneCorrelation
        The coefficient and its upper limit for independent values.

    Raises
    ------
    InvalidParameterError
        If the series is refused by the spec: too short, all equal or not finite.
    """
    x = checked_inputs(LAG_ONE_CORRELATION, values=values)
    out = checked_outputs(LAG_ONE_CORRELATION, _lag_one(x.array("values"))._asdict())
    return LagOneCorrelation(out.real("correlation"), out.real("upper_limit"))


def serial_correlation(
    values: NDArray[np.float64], change: NDArray[np.float64]
) -> LagOneCorrelation | None:
    """Return the correlation left in a tested series when it is significant.

    Parameters
    ----------
    values : numpy.ndarray
        The tested series in time order, of at least three finite values.
    change : numpy.ndarray
        The change the test found, one value per value of the series: the line of a
        trend or the level of each part.

    Returns
    -------
    LagOneCorrelation or None
        The coefficient of ``values - change`` and its limit when the coefficient is
        above it, else ``None``; also ``None`` when the change leaves nothing but
        rounding.
    """
    with np.errstate(over="ignore", invalid="ignore"):
        rest = values - change
        spread = float(np.max(rest) - np.min(rest))
    if not math.isfinite(spread) or spread <= 1e-12 * float(np.max(np.abs(values))):
        return None
    found = lag_one_correlation(rest)
    return found if found.correlation > found.upper_limit else None

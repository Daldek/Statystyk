"""The lag-one correlation against its spec, and the notices of the tests' assumptions.

Range, type and property tests are generated from the spec (CMP-6.5); its limits hold
the exact oracle, the definition in fractions (CMP-6.2). The notices are checked where
the commands give them: on correlated series, not on independent ones nor on a trend or
a step alone.
"""

import math

import numpy as np
import pytest
from hypothesis import given
from szkarpawa.nogat_formulas import (
    Case,
    assert_limits,
    assert_properties,
    assert_property_contract,
    assert_within,
    range_cases,
    run_case,
    strategies,
    type_cases,
)
from szkarpawa.testing.formulas import ERRORS, as_standard

from statystyk import run_command
from statystyk.autocorrelation import (
    LAG_ONE_CORRELATION,
    lag_one_correlation,
    serial_correlation,
)
from statystyk.homogeneity import pettitt, smallest_pettitt_p_value
from statystyk.stationarity import mann_kendall

pytestmark = pytest.mark.formula


def _codes(command: str, **options: object) -> dict[str, dict[str, object]]:
    notices = run_command(command, **options).to_dict()["notices"]
    return {notice["code"]: notice["details"] for notice in notices}


def _series(correlation: float, count: int, length: int, seed: int) -> np.ndarray:
    """Series whose values each keep a share of the one before, of normal steps."""
    steps = np.random.default_rng(seed).normal(size=(count, length + 30))
    values = np.zeros_like(steps)
    for at in range(1, length + 30):
        values[:, at] = correlation * values[:, at - 1] + steps[:, at]
    return values[:, 30:]


@pytest.mark.parametrize(
    "case",
    [
        pytest.param(param.values[0], id=param.id)
        for param in range_cases(LAG_ONE_CORRELATION) + type_cases(LAG_ONE_CORRELATION)
    ],
)
def test_ranges_and_types(case: Case):
    run_case(LAG_ONE_CORRELATION, as_standard(lag_one_correlation), case, ERRORS)


def test_limits_and_oracles():
    assert_limits(LAG_ONE_CORRELATION, as_standard(lag_one_correlation), ERRORS)


@given(inputs=strategies(LAG_ONE_CORRELATION))
def test_properties(inputs):
    function = as_standard(lag_one_correlation)
    assert_property_contract(LAG_ONE_CORRELATION, function, inputs, ERRORS)
    assert_properties(LAG_ONE_CORRELATION, function, inputs, ERRORS)


def test_independent_series_seldom_pass_the_limit():
    """The limit is that of a one-tailed test at 0.05."""
    found = [lag_one_correlation(row) for row in _series(0.0, 2000, 30, 20261223)]
    share = float(np.mean([one.correlation > one.upper_limit for one in found]))

    assert_within(
        share,
        0.05,
        abs=3.0 * math.sqrt(0.05 * 0.95 / 2000),
        reason="three Monte Carlo errors of 2,000 seeded series; the approximation "
        "of the limit is within them at 30 values",
    )


def test_a_correlated_series_shows_too_many_trends_and_gets_the_notice():
    """The rates the notice states: without a trend, about 20 of 100 at 0.4."""
    rows = _series(0.4, 400, 60, 20261223)
    steps = np.arange(60.0)

    trends = float(np.mean([mann_kendall(row).p_value < 0.05 for row in rows]))
    marked = float(
        np.mean([serial_correlation(row, 0 * steps) is not None for row in rows])
    )

    assert 0.12 < trends < 0.25
    assert marked > 0.8


@pytest.mark.parametrize("command", ["series trend", "series homogeneity"])
def test_the_notice_names_the_correlation(command):
    slow = [5, 6, 7, 7.5, 8, 7, 6, 5, 4, 3, 3, 4, 5, 6, 7, 8, 8, 7, 6, 5]
    details = _codes(command, values=slow)["serial_correlation"]

    assert details["values"] == 20
    assert details["lag_one_correlation"] > details["upper_limit"] > 0.0


def test_a_trend_or_a_step_alone_is_no_correlation():
    noise = np.random.default_rng(5).normal(size=40)
    years = np.arange(1981, 2021)

    trend = (noise + 0.5 * np.arange(40)).tolist()
    step = (noise + 8.0 * (np.arange(40) >= 25)).tolist()

    assert "serial_correlation" not in _codes(
        "series trend", values=trend, value_years=years.tolist()
    )
    assert "serial_correlation" not in _codes("series homogeneity", values=step)


@pytest.mark.parametrize(
    "values", [[3.0] * 12, [0.1 * step for step in range(12)], [1.0, 2.0, 3.0]]
)
def test_a_line_leaves_only_rounding_and_no_notice(values):
    assert _codes("series trend", values=values) == {}


@pytest.mark.parametrize(("alpha", "first"), [(0.1, 10), (0.05, 11), (0.01, 16)])
def test_pettitts_shortest_series_that_can_be_rejected(alpha, first):
    """The smallest p-value is that of two halves apart, and passes alpha at first."""
    for n in range(3, 20):
        halves = [0.0] * (n // 2) + [1.0] * (n - n // 2)
        apart = np.array(halves) + 0.01 * np.arange(n)
        assert pettitt(apart).p_value == smallest_pettitt_p_value(n)

    assert (
        smallest_pettitt_p_value(first) < alpha <= smallest_pettitt_p_value(first - 1)
    )
    for n, told in ((first - 1, True), (first, False)):
        codes = _codes(
            "series homogeneity", values=[float(v) for v in range(n)], alpha=alpha
        )
        assert ("pettitt_cannot_reject" in codes) is told

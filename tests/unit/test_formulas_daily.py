"""The daily statistics of a station against the computation standard (Nogat CMP §6).

The values of the duration curve are a Tier A formula (spec ``exceedance_values``):
its range, type and property tests are generated from the spec (CMP-6.5), its
reference cases are those of ``tests/fixtures/formulas/daily-cases.json`` (CMP-6.1)
and its limits hold the exact rational oracle (CMP-6.2); NumPy's ``weibull`` quantile
is its established oracle (CMP-6.3). The generic strategies draw no day without a
value, so :func:`daily_series` draws series with gaps, ties and zeros for the
properties.

The threshold level method and the duration classes are Tier B (CMP-2.2): the
generator has no spec to work from, so their reference cases and their oracles (runs
found day by day in a loop, dates in :mod:`datetime`) are written here by hand, on
small samples, ties at the threshold, zeros, constant series and seeded series with
gaps (CMP-6.7).
"""

import math
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import hypothesis.strategies as st
import numpy as np
import pytest
from hypothesis import given
from szkarpawa import recording_formulas as recording
from szkarpawa.exceptions import InvalidParameterError
from szkarpawa.nogat_formulas import (
    Case,
    ReferenceCase,
    assert_case,
    assert_limits,
    assert_properties,
    assert_property_contract,
    assert_within,
    load_cases,
    range_cases,
    run_case,
    strategies,
    type_cases,
)
from szkarpawa.testing.formulas import ERRORS

from statystyk.duration import EXCEEDANCE_VALUES, duration_curve, exceedance_values
from statystyk.events import threshold_events, threshold_runs

pytestmark = pytest.mark.formula

CASES = Path(__file__).parents[1] / "fixtures" / "formulas" / "daily-cases.json"
SEED = 20261119


def _days(first: str, count: int) -> np.ndarray:
    return np.datetime64(first, "D") + np.arange(count)


# --- exceedance_values (Tier A) -------------------------------------------------------


@pytest.mark.parametrize(
    "case", range_cases(EXCEEDANCE_VALUES) + type_cases(EXCEEDANCE_VALUES)
)
def test_ranges_and_types(case: Case):
    run_case(EXCEEDANCE_VALUES, exceedance_values, case, ERRORS)


def test_limits_and_oracles():
    assert_limits(EXCEEDANCE_VALUES, exceedance_values, ERRORS)


@given(inputs=strategies(EXCEEDANCE_VALUES))
def test_properties(inputs):
    assert_property_contract(EXCEEDANCE_VALUES, exceedance_values, inputs, ERRORS)
    assert_properties(EXCEEDANCE_VALUES, exceedance_values, inputs, ERRORS)


@st.composite
def daily_series(draw) -> dict[str, np.ndarray]:
    """A series of 1 to 60 days with gaps (NaN), zeros and ties at a few flows, and
    percentages anywhere in (0, 100); a series without a value now and then."""
    value = st.one_of(
        st.just(0.0),
        st.just(math.nan),
        st.sampled_from([1.24, 4.93, 96.0, 522.0]),
        st.floats(min_value=0.0, max_value=600.0),
    )
    count = draw(st.integers(min_value=1, max_value=60))
    values = draw(st.lists(value, min_size=count, max_size=count))
    percent = st.floats(
        min_value=0.0, max_value=100.0, exclude_min=True, exclude_max=True
    )
    percents = draw(st.lists(percent, min_size=1, max_size=12))
    return {
        "values": np.array(values, dtype=np.float64),
        "exceedance_percent": np.array(percents, dtype=np.float64),
    }


@given(inputs=daily_series())
def test_properties_of_series_with_gaps(inputs):
    assert_property_contract(EXCEEDANCE_VALUES, exceedance_values, inputs, ERRORS)
    assert_properties(EXCEEDANCE_VALUES, exceedance_values, inputs, ERRORS)


@pytest.mark.parametrize(
    "case",
    load_cases(CASES, "exceedance_values"),
    ids=lambda case: case.case_id,
)
def test_reference_cases(case: ReferenceCase):
    assert_case(EXCEEDANCE_VALUES, exceedance_values, case, ERRORS)


@given(inputs=daily_series())
def test_the_values_are_numpys_weibull_quantiles(inputs):
    values, percents = inputs["values"], inputs["exceedance_percent"]
    known = values[~np.isnan(values)]
    if known.size == 0:
        return
    expected = np.quantile(known, 1.0 - percents / 100.0, method="weibull")
    spread = float(np.ptp(known))
    assert_within(
        exceedance_values(values, percents),
        expected,
        abs=1e-15 * ((known.size + 1) * spread + 4.0 * float(np.max(np.abs(known)))),
        reason="numpy's virtual index (1 - p / 100)(n + 1) - 1 and Hydrolog's "
        "(n + 1) p / 100 round apart by a few units in the last place of n + 1, "
        "which moves the interpolation by that times the spread; each interpolation "
        "rounds by a few units in the last place of the largest value",
    )


def test_gaps_are_left_out():
    """Trap gap_propagation: the days without a value are left out, never a NaN."""
    flows = np.random.default_rng(SEED).gamma(0.8, 12.0, 365)
    with_gaps = flows.copy()
    with_gaps[::7] = np.nan
    percents = [0.1, 10.0, 50.0, 70.0, 90.0, 95.0, 99.9]

    assert_within(
        exceedance_values(with_gaps, percents),
        exceedance_values(with_gaps[~np.isnan(with_gaps)], percents),
        abs=0.0,
        reason="the same values in the same order: the same arithmetic",
    )


def test_values_near_the_largest_float_do_not_overflow():
    """q(i+1) - q(i) of 1e308 and -1e308 overflows; the curve runs on scaled values."""
    found = exceedance_values([1.0e308, -1.0e308, 5.0], [10.0, 50.0, 70.0])

    assert_within(
        found,
        [1.0e308, 5.0, 5.0 + 0.8 * (-1.0e308 - 5.0)],
        rel=1e-15,
        reason="the scaled values give the curve within a few roundings",
    )


def test_the_formula_records_its_version():
    with recording() as used:
        exceedance_values([1.0, 2.0, 3.0], [50.0])

    assert used == {"exceedance_values": EXCEEDANCE_VALUES.formula_version}


# --- the threshold level method (Tier B) ----------------------------------------------


def _runs_by_loop(
    flags: list[bool], min_duration: int, max_gap: int
) -> list[tuple[int, int]]:
    """Runs found day by day: the open run grows over a flagged day that follows it
    directly or after fewer than ``max_gap`` other days."""
    runs: list[tuple[int, int]] = []
    start = end = -1
    for day, flag in enumerate(flags):
        if not flag:
            continue
        if start >= 0 and (day == end + 1 or day - end - 1 < max_gap):
            end = day
            continue
        if start >= 0:
            runs.append((start, end))
        start = end = day
    if start >= 0:
        runs.append((start, end))
    return [(first, last) for first, last in runs if last - first + 1 >= min_duration]


@pytest.mark.parametrize(
    "case", load_cases(CASES, "threshold_runs"), ids=lambda case: case.case_id
)
def test_reference_cases_of_the_runs(case: ReferenceCase):
    inputs: dict[str, Any] = dict(case.inputs)

    starts, ends = threshold_runs(
        np.array(inputs["beyond"], dtype=bool),
        min_duration_days=inputs["min_duration_days"],
        max_gap_days=inputs["max_gap_days"],
    )

    assert (starts.tolist(), ends.tolist()) == (
        case.expected["starts"],
        case.expected["ends"],
    )


@given(
    flags=st.lists(st.booleans(), max_size=200),
    min_duration=st.integers(min_value=1, max_value=10),
    max_gap=st.integers(min_value=0, max_value=6),
)
def test_the_runs_are_those_found_day_by_day(flags, min_duration, max_gap):
    starts, ends = threshold_runs(
        np.array(flags, dtype=bool),
        min_duration_days=min_duration,
        max_gap_days=max_gap,
    )

    assert list(zip(starts.tolist(), ends.tolist(), strict=True)) == _runs_by_loop(
        flags, min_duration, max_gap
    )


def _hydrological_year(day: date) -> int:
    return day.year + 1 if day.month >= 11 else day.year


def _seeded_record(count: int, seed: int) -> tuple[list[date], list[float]]:
    """Daily flows of ``count`` days from 2019-10-15 with NaN gaps and absent dates,
    rounded to 0.1 m3/s so that ties and values at a threshold occur."""
    rng = np.random.default_rng(seed)
    flows = np.round(rng.gamma(1.2, 2.0, count), 1)
    flows[rng.random(count) < 0.05] = np.nan
    flows[rng.random(count) < 0.03] = 0.0
    first = date(2019, 10, 15)
    kept = rng.random(count) >= 0.04  # the absent dates
    days = [first + timedelta(days=i) for i in range(count) if kept[i]]
    return days, [float(v) for v, keep in zip(flows, kept, strict=True) if keep]


def _calendar(days: list[date], values: list[float]) -> tuple[list[date], list[float]]:
    """Every day from the first to the last, NaN where none is given."""
    given_on = dict(zip(days, values, strict=True))
    span = (days[-1] - days[0]).days + 1
    every = [days[0] + timedelta(days=i) for i in range(span)]
    return every, [given_on.get(day, math.nan) for day in every]


@pytest.mark.parametrize(
    ("threshold", "direction", "min_duration", "max_gap"),
    [
        (2.4, "below", 1, 0),
        (2.4, "below", 5, 4),
        (4.0, "above", 2, 3),
        (0.0, "below", 1, 2),
    ],
)
def test_the_events_are_those_counted_on_the_calendar(
    threshold, direction, min_duration, max_gap
):
    days, values = _seeded_record(900, SEED)
    every, daily = _calendar(days, values)
    has = [not math.isnan(v) for v in daily]
    if direction == "above":
        beyond = [h and v >= threshold for h, v in zip(has, daily, strict=True)]
    else:
        beyond = [h and v < threshold for h, v in zip(has, daily, strict=True)]

    found = threshold_events(
        np.array(values),
        np.array(days, dtype="datetime64[D]"),
        threshold=threshold,
        direction=direction,
        min_duration_days=min_duration,
        max_gap_days=max_gap,
    )

    runs = _runs_by_loop(beyond, min_duration, max_gap)
    pick = max if direction == "above" else min
    expected = []
    for first, last in runs:
        window = [v for v in daily[first : last + 1] if not math.isnan(v)]
        peak = pick(window)
        at = next(i for i in range(first, last + 1) if daily[i] == peak)
        expected.append(
            (
                str(every[first]),
                str(every[last]),
                last - first + 1,
                sum(beyond[first : last + 1]),
                sum(not h for h in has[first : last + 1]),
                peak,
                str(every[at]),
                _hydrological_year(every[first]),
                first == 0 or not has[first - 1],
                last == len(daily) - 1 or not has[last + 1],
            )
        )
    assert [
        (
            e.start_date,
            e.end_date,
            e.duration_days,
            e.days_beyond,
            e.missing_days,
            e.peak,
            e.peak_date,
            e.hydrological_year,
            e.open_start,
            e.open_end,
        )
        for e in found.events
    ] == expected
    years = sorted(
        {_hydrological_year(d) for d, h in zip(every, has, strict=True) if h}
    )
    assert [
        (y.year, y.days_beyond, y.n_events, y.days_with_data, y.days)
        for y in found.years
    ] == [
        (
            year,
            sum(
                b
                for d, b in zip(every, beyond, strict=True)
                if _hydrological_year(d) == year
            ),
            sum(1 for first, _ in runs if _hydrological_year(every[first]) == year),
            sum(
                h
                for d, h in zip(every, has, strict=True)
                if _hydrological_year(d) == year
            ),
            (date(year, 11, 1) - date(year - 1, 11, 1)).days,
        )
        for year in years
    ]
    assert (found.n_days, found.n_missing_days, found.days_beyond) == (
        len(every),
        len(every) - sum(has),
        sum(beyond),
    )


def test_a_day_at_the_threshold_is_beyond_it_above_and_not_below():
    days = _days("2021-06-01", 3)

    above = threshold_events([5.0, 5.0, 4.9], days, threshold=5.0)
    below = threshold_events([5.0, 4.9, 5.0], days, threshold=5.0, direction="below")

    assert (above.days_beyond, below.days_beyond) == (2, 1)


# --- the duration classes (Tier B) ----------------------------------------------------


@pytest.mark.parametrize(
    "case", load_cases(CASES, "duration_classes"), ids=lambda case: case.case_id
)
def test_reference_cases_of_the_classes(case: ReferenceCase):
    inputs: dict[str, Any] = dict(case.inputs)
    values = inputs["values"]

    result = duration_curve(
        np.array(values),
        _days("2020-11-01", len(values)),
        bin_width=inputs["bin_width"],
    )

    assert [[c.lower, c.upper, c.days] for c in result.classes] == case.expected[
        "classes"
    ]


@pytest.mark.parametrize(
    "compute",
    [
        lambda v, d: threshold_events(v, d, threshold=1.0),
        lambda v, d: duration_curve(v, d),
    ],
    ids=["threshold_events", "duration_curve"],
)
def test_dates_that_do_not_increase_are_refused(compute):
    """Before 0.9.0 a repeated date let the later value overwrite the earlier (the
    events) or counted a day twice (the duration curve), without a word."""
    dates = np.array(["2021-01-01", "2021-01-02", "2021-01-02"], dtype="datetime64[D]")

    with pytest.raises(InvalidParameterError, match="increase strictly"):
        compute(np.array([1.0, 2.0, 3.0]), dates)

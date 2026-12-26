"""The seasonality and harmonics of a station against their specs (CMP §6).

Range, type and property tests are generated from the two specs (CMP-6.5); the limits
hold their oracles: the quadrant rules of Bayliss and Jones (1992), exact harmonic
signals and the normal equations in fractions (CMP-6.2). The generic strategies draw
the arrays of a series apart, so they rarely draw dates with their years or days of
the year with their values: the strategies below draw series the formulas compute,
for the properties. SciPy's ``circmean`` is the established oracle of the circular
mean (CMP-6.3).
"""

import csv
import gzip
import math
from datetime import date
from pathlib import Path

import hypothesis.strategies as st
import numpy as np
import pytest
from hypothesis import example, given
from scipy import stats as scipy_stats
from szkarpawa import InvalidParameterError
from szkarpawa import recording_formulas as recording
from szkarpawa.nogat_formulas import (
    Case,
    assert_limits,
    assert_properties,
    assert_property_contract,
    assert_within,
    range_cases,
    run_case,
    type_cases,
)
from szkarpawa.testing.formulas import ERRORS, strategies

from statystyk import run_command
from statystyk._hydrological_year import hydrological_day_of_year
from statystyk.harmonics import (
    HARMONIC_FIT,
    _normal_equations,
    harmonic_fit,
)
from statystyk.seasonality import (
    CIRCULAR_MEAN,
    _times_of,
    circular_mean,
    circular_mean_date,
)

pytestmark = pytest.mark.formula

FIXTURES = Path(__file__).parents[1] / "fixtures"
WARSZAWA = FIXTURES / "warszawa_okecie_1991_2020.csv.gz"

FORMULAS = (
    (CIRCULAR_MEAN, circular_mean),
    (HARMONIC_FIT, harmonic_fit),
)
PERIOD = 365.25


def _generated() -> list:
    return [
        pytest.param(spec, function, param.values[0], id=f"{spec.name}:{param.id}")
        for spec, function in FORMULAS
        for param in range_cases(spec) + type_cases(spec)
    ]


@pytest.mark.parametrize(("spec", "function", "case"), _generated())
def test_ranges_and_types(spec, function, case: Case):
    run_case(spec, function, case, ERRORS)


@pytest.mark.parametrize(
    ("spec", "function"), FORMULAS, ids=[spec.name for spec, _ in FORMULAS]
)
def test_limits_and_oracles(spec, function):
    assert_limits(spec, function, ERRORS)


@given(inputs=strategies(CIRCULAR_MEAN))
def test_properties_of_circular_mean(inputs):
    assert_property_contract(CIRCULAR_MEAN, circular_mean, inputs, ERRORS)
    assert_properties(CIRCULAR_MEAN, circular_mean, inputs, ERRORS)


@given(inputs=strategies(HARMONIC_FIT))
def test_properties_of_harmonic_fit(inputs):
    assert_property_contract(HARMONIC_FIT, harmonic_fit, inputs, ERRORS)
    assert_properties(HARMONIC_FIT, harmonic_fit, inputs, ERRORS)


# --- strategies of series the formulas compute -------------------------------------


@st.composite
def dates_on_their_years(draw) -> dict[str, list[float]]:
    """One to eighty dates of 1900-2100 as times in their years."""
    dates = draw(
        st.lists(
            st.dates(min_value=date(1900, 1, 1), max_value=date(2100, 12, 31)),
            min_size=1,
            max_size=80,
        )
    )
    elapsed, length = _times_of([str(day) for day in dates])
    return {"elapsed_days": elapsed, "year_days": length}


@st.composite
def annual_cycles(draw) -> dict[str, object]:
    """One to three hydrological years of a noisy annual cycle with a gap of up to
    250 days, which the precondition year_covered refuses beyond P / (2 K)."""
    rng = np.random.default_rng(draw(st.integers(0, 2**32 - 1)))
    years = draw(st.integers(1, 3))
    first = draw(st.integers(1952, 2090))
    dates = np.arange(
        np.datetime64(f"{first - 1}-11-01"), np.datetime64(f"{first + years - 1}-11-01")
    )
    day = hydrological_day_of_year(dates).astype(np.float64)
    t = day - 1.0
    values = draw(st.floats(-5.0, 20.0)) + draw(st.floats(0.0, 12.0)) * np.cos(
        2.0 * np.pi * (t - draw(st.floats(0.0, 365.0))) / PERIOD
    )
    values = values + rng.normal(0.0, draw(st.floats(0.0, 3.0)), values.size)
    gap = draw(st.integers(0, 250))
    start = draw(st.integers(0, 364))
    values[((t - start) % 365.0) < gap] = np.nan
    return {
        "day_of_year": day,
        "values": values,
        "n_harmonics": draw(st.integers(1, 4)),
    }


@given(inputs=dates_on_their_years())
def test_properties_of_dates(inputs):
    assert_property_contract(CIRCULAR_MEAN, circular_mean, inputs, ERRORS)
    assert_properties(CIRCULAR_MEAN, circular_mean, inputs, ERRORS)


@given(inputs=annual_cycles())
@example(  # the ci profile's counterexample: R2 of -245 before the fit was centred
    inputs={
        "day_of_year": np.arange(1.0, 366.0),
        "values": 2.00830802 + 1e-14 * np.cos(np.arange(365.0) / 58.1),
        "n_harmonics": 3,
    }
)
@example(  # the second: values of 1e-161, whose squares were subnormal
    inputs={
        "day_of_year": np.arange(1.0, 366.0),
        "values": 1e-161 * (1.0 + np.sin(np.arange(365.0) / 58.1)),
        "n_harmonics": 1,
    }
)
def test_properties_of_annual_cycles(inputs):
    assert_property_contract(HARMONIC_FIT, harmonic_fit, inputs, ERRORS)
    assert_properties(HARMONIC_FIT, harmonic_fit, inputs, ERRORS)


# --- the circular mean ----------------------------------------------------------------


def _random_dates(seed: int, size: int) -> list[str]:
    rng = np.random.default_rng(seed)
    days = np.datetime64("1951-01-01") + rng.integers(0, 365 * 70, size)
    return [str(day) for day in days]


AUDIT_DATES = [
    "2001-03-15",
    "2002-03-20",
    "2003-04-02",
    "2004-02-28",
    "2005-03-30",
    "2006-12-30",
    "2007-01-05",
]


@pytest.mark.parametrize("seed", range(12))
def test_the_mean_direction_is_scipys(seed):
    """scipy.stats.circmean of the same angles (CMP-6.3): both take the angles of
    Bayliss and Jones's half-day offset and give the direction in [0, 2 pi)."""
    dates = AUDIT_DATES if seed == 0 else _random_dates(seed, 3 + 5 * seed)
    elapsed, length = _times_of(dates)
    angles = 2.0 * np.pi * np.array(elapsed) / np.array(length)
    out = circular_mean(elapsed, length)
    expected = scipy_stats.circmean(angles, high=2.0 * np.pi, low=0.0) / (2.0 * np.pi)
    turn = (out.mean_fraction - expected + 0.5) % 1.0 - 0.5

    assert out.concentration > 1e-3
    assert_within(
        turn,
        0.0,
        abs=1e-12,
        reason="SciPy's mean of the unit vectors against NumPy's: a few ulps of the "
        "sums, turned by that over r",
    )


def test_the_audit_sample_and_hall_and_bloschls_convention():
    """The audit's seven dates give its scipy mean day; Hall and Blöschl (2018) put a
    date at its day D, not at D - 0.5, which moves the mean by about 0.0001 day."""
    mean = circular_mean_date(AUDIT_DATES)
    days = np.asarray(AUDIT_DATES, dtype="datetime64[D]")
    years = days.astype("datetime64[Y]")
    day = (days - years.astype("datetime64[D]")).astype(np.int64) + 1
    length = np.array([366 if d.startswith("2004") else 365 for d in AUDIT_DATES])
    hall = 2.0 * np.pi * day / length
    hall_day = (
        (math.atan2(np.mean(np.sin(hall)), np.mean(np.cos(hall))) % (2.0 * math.pi))
        * PERIOD
        / (2.0 * math.pi)
    )

    assert_within(
        [mean.mean_day, mean.concentration],
        [58.65241753873519, 0.8187674334145761],
        abs=1e-9,
        reason="the audit's scipy.stats.circmean of the same angles (case "
        "circular_mean_scipy_and_hall_bloschl), a few ulps apart",
    )
    assert mean.mean_date == "02-28"
    assert_within(
        hall_day - mean.mean_day,
        1e-4,
        abs=1e-5,
        reason="the offset of half a day on years of 365 and 366 days against the "
        "mean year: 0.5 (1 - 365.25 / L) per date, the audit's 0.0001 day",
    )


def test_no_direction_gives_a_fraction_in_the_year():
    """Trap singular_at_bound: opposite dates have no direction (Hall and Blöschl);
    r is the rounding left of zero and the direction stays a fraction of the year."""
    for elapsed, length in (
        ([0.5, 183.5], [366.0, 366.0]),
        ([10.0, 192.5], [365.0] * 2),
    ):
        out = circular_mean(elapsed, length)

        assert out.concentration < 4e-16
        assert 0.0 <= out.mean_fraction <= 1.0


def test_many_dates_keep_their_sums():
    """Trap many_small_terms: 100,000 dates, NumPy's pairwise sums against fsum."""
    elapsed, length = _times_of(_random_dates(20261119, 100_000))
    angles = [2.0 * math.pi * t / n for t, n in zip(elapsed, length, strict=True)]
    x = math.fsum(math.cos(a) for a in angles) / len(angles)
    y = math.fsum(math.sin(a) for a in angles) / len(angles)
    out = circular_mean(elapsed, length)

    assert_within(
        out.concentration,
        math.hypot(x, y),
        abs=1e-15,
        reason="pairwise sums of 100,000 terms of at most one: about log2(n) ulps",
    )


def test_small_samples_ties_and_constant_dates():
    """CMP-6.7: one date, repeated dates and a constant series."""
    one = circular_mean_date(["2010-06-15"])
    tied = circular_mean_date(["2010-06-15", "2011-06-15", "2009-06-15"])
    leap = circular_mean_date(["2010-06-15", "2012-06-14"])
    pair = circular_mean_date(["2010-06-15", "2011-06-15", "2010-12-15"])

    assert (one.mean_date, tied.mean_date, leap.mean_date) == ("06-15",) * 3
    assert_within(
        [one.concentration, tied.concentration],
        [1.0, 1.0],
        abs=4.5e-16,
        reason="the vector of one angle, or of one angle thrice, has the length of "
        "its rounded sine and cosine",
    )
    assert 0.9999 < leap.concentration < 1.0  # day 166 of 365 and of 366 days
    assert 0.0 < pair.concentration < 1.0 / 3.0 + 1e-3


# --- the harmonic fit -----------------------------------------------------------------


def _year() -> tuple[np.ndarray, np.ndarray]:
    day = np.arange(1.0, 366.0)
    return day, day - 1.0


def test_the_delegated_least_squares_recover_an_exact_signal():
    """The smoke case of numpy.linalg.lstsq (CMP-1.2), on its own."""
    dates = np.arange(np.datetime64("2014-11-01"), np.datetime64("2019-11-01"))
    t = hydrological_day_of_year(dates).astype(np.float64) - 1.0
    signal = (
        10.0
        + 5.0 * np.cos(2.0 * np.pi * (t - 100.0) / PERIOD)
        + 2.0 * np.cos(4.0 * np.pi * (t - 30.0) / PERIOD)
    )
    columns = [np.ones_like(t)]
    for k in (1, 2):
        columns += [
            np.cos(2 * np.pi * k * t / PERIOD),
            np.sin(2 * np.pi * k * t / PERIOD),
        ]
    a0, a1, b1, a2, b2 = np.linalg.lstsq(np.column_stack(columns), signal, rcond=None)[
        0
    ]

    assert_within(
        [a0, math.hypot(a1, b1), math.hypot(a2, b2)],
        [10.0, 5.0, 2.0],
        abs=1e-8,
        reason="least squares of an exact signal of 1,826 days: rounding only",
    )


def test_a_constant_series_is_refused():
    """R2 and the phases of a constant series do not exist; 0.8 gave r_squared null
    and phases of the rounding noise (day 366.1 of a cycle of 7.0)."""
    day, _ = _year()
    with pytest.raises(InvalidParameterError) as refused:
        harmonic_fit(day, np.full(365, 7.0), 2)

    assert refused.value.details["reason"] == "precondition_failed"
    assert refused.value.details["constraint"] == "values_not_all_equal"


def test_a_season_of_values_is_refused():
    """Trap unbounded_iteration: 121 days of a year leave a gap of 244 days, beyond
    P / 4 for two harmonics; 0.8 fitted them with amplitudes of 1.8 and 4.6 and the
    shares -0.63 and 1.47."""
    day, t = _year()
    rng = np.random.default_rng(1)
    values = 10 + 8 * np.cos(2 * np.pi * (t - 250) / PERIOD) + rng.normal(0, 1, 365)
    values[(day < 180) | (day > 300)] = np.nan
    with pytest.raises(InvalidParameterError) as refused:
        harmonic_fit(day, values, 2)

    assert refused.value.details["constraint"] == "year_covered"


def test_the_shares_of_a_year_with_a_gap_lie_between_zero_and_one():
    """A gap of 55 days, within P / 6 for three harmonics: 0.8 cut the whole fit and
    gave the second harmonic the share -2.6e-5; the nested fits give shares in [0, 1]
    that add up to R2."""
    day, t = _year()
    rng = np.random.default_rng(27)
    values = 10 + 8 * np.cos(2 * np.pi * (t - 250) / PERIOD) + rng.normal(0, 2, 365)
    start = int(rng.integers(0, 365))  # 272: the gap of the search for a negative share
    values[((t - start) % 365) < 55] = np.nan
    fit = harmonic_fit(day, values, 3)
    shares = [harmonic.explained_variance for harmonic in fit.harmonics]

    assert all(share is not None and 0.0 <= share <= 1.0 for share in shares)
    assert_within(
        math.fsum(share for share in shares if share is not None),
        fit.r_squared,
        abs=1e-14,
        reason="the shares are differences of nested R2 that add up to the last",
    )


def test_a_missing_harmonic_has_a_finite_phase():
    """Trap singular_at_bound: a pure annual cycle has no half-year harmonic; its
    phase is noise, but finite and on the half-year."""
    day, t = _year()
    fit = harmonic_fit(day, 4.0 + 3.0 * np.cos(2 * np.pi * (t - 80) / PERIOD), 2)
    second = fit.harmonics[1]

    assert second.amplitude < 1e-13
    assert 1.0 <= second.phase_day <= 1.0 + PERIOD / 2


def test_gaps_are_left_out_of_the_fit():
    """Trap gap_propagation: a NaN day is left out, as if it were not given."""
    day, t = _year()
    values = 5.0 + 2.0 * np.sin(2 * np.pi * t / PERIOD) + 0.1 * np.cos(t)
    values[::5] = np.nan
    kept = ~np.isnan(values)
    with_gaps = harmonic_fit(day, values, 2)
    without = harmonic_fit(day[kept], values[kept], 2)

    assert with_gaps == without


def test_thirty_years_of_temperature_match_the_normal_equations():
    """Trap many_small_terms: 10,958 days of Warszawa-Okęcie, LAPACK against the normal
    equations summed by math.fsum and solved in fractions."""
    with gzip.open(WARSZAWA, "rt", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    dates = np.array([row["date"] for row in rows], dtype="datetime64[D]")
    values = np.array([float(row["Tmean [degC]"]) for row in rows])
    day = hydrological_day_of_year(dates).astype(np.float64)
    fit = harmonic_fit(day, values, 2)
    exact = _normal_equations(day - 1.0, values, 2)

    assert_within(
        [fit.mean, *fit.amplitudes],
        [
            float(exact[0]),
            math.hypot(float(exact[1]), float(exact[2])),
            math.hypot(float(exact[3]), float(exact[4])),
        ],
        abs=1e-10,
        reason="10,958 rows of a design of condition near one: LAPACK within a few "
        "hundred ulps of the exact solution",
    )


def test_a_large_offset_keeps_the_amplitudes():
    """Trap moment_cancellation: a cycle on top of 1e6 keeps its amplitudes and R2."""
    day, t = _year()
    rng = np.random.default_rng(5)
    cycle = 3.0 * np.cos(2 * np.pi * (t - 40) / PERIOD) + rng.normal(0, 0.5, 365)
    near = harmonic_fit(day, cycle, 2)
    far = harmonic_fit(day, 1.0e6 + cycle, 2)

    assert_within(
        [far.mean - 1.0e6, *far.amplitudes, far.r_squared],
        [near.mean, *near.amplitudes, near.r_squared],
        abs=1e-8,
        reason="values of 1e6 round to 1.2e-10; the deviations from the mean keep "
        "the sum of squares",
    )


def test_small_samples_and_ties():
    """CMP-6.7: the fewest values a fit takes and a day repeated over years."""
    day = np.array([1, 37, 73, 109, 145, 181, 217, 253, 289, 325], dtype=float)
    values = 10.0 + 4.0 * np.cos(2 * np.pi * (day - 1 - 120) / PERIOD)
    fewest = harmonic_fit(day, values, 2)
    tied = harmonic_fit(np.concatenate([day, day]), np.concatenate([values, values]), 2)

    assert_within(
        [fewest.mean, fewest.amplitudes[0], tied.mean, tied.amplitudes[0]],
        [10.0, 4.0, 10.0, 4.0],
        abs=1e-12,
        reason="an exact cycle on ten days, and the same days twice",
    )


def test_a_year_the_fit_refuses_is_named():
    """series harmonics names a year with enough days but a gap the harmonics cannot
    span (notice years_without_fit), apart from a short one (short_years_left_out)."""
    days = np.datetime64("2019-11-01") + np.arange(731 + 250)
    t = np.arange(days.size) % 365
    values = 8.0 + 6.0 * np.cos(2 * np.pi * (t - 200) / PERIOD)
    kept = np.ones(days.size, dtype=bool)
    kept[366 + 30 : 366 + 30 + 62] = False  # 62 days of 2021 missing: a gap of 63
    result = run_command(
        "series harmonics",
        values=values[kept].tolist(),
        dates=[str(day) for day in days[kept]],
        harmonics=3,
    ).to_dict()
    notices = {notice["code"]: notice["details"] for notice in result["notices"]}

    assert [row["year"] for row in result["result"]["years"]] == [2020]
    assert notices["years_without_fit"] == {
        "count": 1,
        "harmonics": 3,
        "max_gap_days": PERIOD / 6,
        "years": [2021],
    }
    assert notices["short_years_left_out"]["years"] == [2022]


def test_the_formulas_record_their_versions():
    day, t = _year()
    with recording() as used:
        circular_mean([100.5], [365.0])
        harmonic_fit(day, np.cos(2 * np.pi * t / PERIOD), 1)

    assert used == {spec.name: spec.formula_version for spec, _ in FORMULAS}


def test_the_mean_of_the_last_and_the_first_day_is_the_start_of_the_year():
    """The two midnights are the same: 0, not the full circle a rounding gave."""
    found = circular_mean_date(["2001-12-31", "2002-01-01"])
    assert (found.mean_date, found.mean_day) == ("01-01", 0.5)


def test_a_harmonic_that_peaks_on_the_first_day_has_its_phase_there():
    """A rounding below 0 gave the full circle, day 366.25 (and 183.6 of the second)."""
    day = np.arange(1, 366)
    angle = 2.0 * np.pi * (day - 1) / 365.25
    for amplitude in np.arange(1, 60) * 0.37:
        values = 10.0 + amplitude * (np.cos(angle) + np.cos(2.0 * angle))
        fit = harmonic_fit(day, values, 2)
        for harmonic, period in zip(fit.harmonics, (365.25, 182.625), strict=True):
            assert 1.0 <= harmonic.phase_day < 1.0 + period

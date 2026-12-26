"""The resultant vector against its spec, and the rose and joint table (CMP §6).

Range, type and property tests are generated from the spec (CMP-6.5); its limits hold
the algorithm oracle, EPA's (2000) sums by ``math.fsum`` (CMP-6.2), and SciPy's
``circmean`` is the established oracle of the unit vectors' direction (CMP-6.3). The
rose and the joint table are Tier B: their counts are checked against hand counts of
the sector and class edges.
"""

import math

import numpy as np
import pytest
from hypothesis import given
from scipy import stats as scipy_stats
from szkarpawa import CalculationError, InvalidParameterError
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
from statystyk.directions import (
    RESULTANT_VECTOR,
    mean_vector,
    resultant_vector,
    rose,
    sector_indices,
    tens_in_sectors,
)
from statystyk.joint import joint_frequency
from statystyk.operations.series import series_rose

pytestmark = pytest.mark.formula


@pytest.mark.parametrize(
    "case",
    [
        pytest.param(param.values[0], id=param.id)
        for param in range_cases(RESULTANT_VECTOR) + type_cases(RESULTANT_VECTOR)
    ],
)
def test_ranges_and_types(case: Case):
    run_case(RESULTANT_VECTOR, resultant_vector, case, ERRORS)


def test_limits_and_oracles():
    assert_limits(RESULTANT_VECTOR, resultant_vector, ERRORS)


@given(inputs=strategies(RESULTANT_VECTOR))
def test_properties_of_resultant_vector(inputs):
    assert_property_contract(RESULTANT_VECTOR, resultant_vector, inputs, ERRORS)
    assert_properties(RESULTANT_VECTOR, resultant_vector, inputs, ERRORS)


# --- the resultant vector -------------------------------------------------------------


@pytest.mark.parametrize("seed", range(12))
def test_the_unit_vector_direction_is_scipys(seed):
    """scipy.stats.circmean of the unit vectors' angles (CMP-6.3): circmean measures
    counterclockwise from east, so the bearing is 90 degrees minus its angle."""
    rng = np.random.default_rng(seed)
    directions = rng.vonmises(1.0, 2.0, 5 + 7 * seed) % (2.0 * np.pi)
    bearings = np.rad2deg(directions)
    out = resultant_vector(bearings, np.ones_like(bearings))
    angle = scipy_stats.circmean(np.deg2rad(90.0 - bearings), high=2.0 * np.pi, low=0.0)
    expected = (90.0 - np.rad2deg(angle)) % 360.0
    turn = (out.resultant_direction - expected + 180.0) % 360.0 - 180.0

    assert out.steadiness > 0.1
    assert_within(
        turn,
        0.0,
        abs=1e-9,
        reason="SciPy's mean of the unit vectors against NumPy's sums: a few ulps of "
        "the sums, turned by that over the length of at least 0.1, in degrees",
    )


def test_a_quarter_turn_turns_the_components():
    """Directions turned by 90 degrees give the east component as the north one and
    the north one, negated, as the east one; the steadiness stays."""
    directions = np.array([350.0, 10.0, 20.0, 340.0, 5.0, 30.0, 200.0])
    magnitudes = np.array([5.2, 6.1, 4.0, 7.3, 3.3, 2.5, 1.0])
    here = resultant_vector(directions, magnitudes)
    there = resultant_vector((directions + 90.0) % 360.0, magnitudes)

    assert_within(
        [there.mean_east, there.mean_north, there.steadiness],
        [here.mean_north, -here.mean_east, here.steadiness],
        abs=1e-13,
        reason="the sine and cosine of angles turned by a quarter, a few ulps of the "
        "magnitudes",
    )


def test_cancelling_vectors_have_no_length():
    """Trap singular_at_bound: opposite equal vectors leave a length of the rounding
    and a direction that is still a bearing."""
    for directions in ([90.0, 270.0], [0.0, 180.0], [45.0, 165.0, 285.0]):
        out = resultant_vector(directions, [4.0] * len(directions))

        assert out.resultant_magnitude < 1e-15
        assert 0.0 <= out.resultant_direction < 360.0


def test_many_vectors_keep_their_sums():
    """Trap many_small_terms: 100,000 vectors, NumPy's pairwise sums against fsum."""
    rng = np.random.default_rng(20261207)
    directions = rng.uniform(0.0, 360.0, 100_000)
    magnitudes = rng.uniform(0.0, 20.0, 100_000)
    out = resultant_vector(directions, magnitudes)
    angles = np.deg2rad(directions)
    east = math.fsum(magnitudes * np.sin(angles)) / directions.size
    north = math.fsum(magnitudes * np.cos(angles)) / directions.size

    assert_within(
        [out.mean_east, out.mean_north],
        [east, north],
        abs=1e-13,
        reason="pairwise sums of 100,000 terms of at most 20: about log2(n) ulps of "
        "the largest",
    )


def test_north_and_full_circle_are_one_bearing():
    """360 is north: a resultant on north is 0, never 360."""
    out = resultant_vector([360.0, 0.0, 359.0, 1.0], [1.0, 1.0, 1.0, 1.0])

    assert out.resultant_direction == 0.0 or out.resultant_direction < 1e-12
    assert_within(
        out.steadiness,
        (2.0 + 2.0 * math.cos(math.radians(1.0))) / 4.0,
        abs=1e-15,
        reason="four unit vectors on north and one degree either side",
    )


# --- the mean vector of a series ------------------------------------------------------


def test_missing_pairs_are_left_out_and_counted():
    out = mean_vector([90.0, math.nan, 0.0, 180.0], [2.0, 3.0, 2.0, math.nan])

    assert (out.count, out.missing, out.unit_vectors) == (2, 2, False)
    assert_within(
        [out.resultant_direction, out.mean_magnitude],
        [45.0, 2.0],
        abs=1e-12,
        reason="two equal vectors east and north",
    )


def test_unit_vectors_without_magnitudes():
    out = mean_vector([0.0, 90.0, 180.0, 0.0], convention="to")

    assert (out.convention, out.unit_vectors, out.count) == ("to", True, 4)
    assert_within(
        [out.mean_magnitude, out.resultant_direction, out.steadiness],
        [1.0, 45.0, math.sqrt(2.0) / 4.0],
        abs=1e-12,
        reason="unit vectors north, east, south and north: (1/4, 1/4)",
    )


def test_a_calm_without_a_direction_is_a_zero_vector():
    """Eight hours of 5 m/s from the west and two of a calm: a mean speed of 4 m/s."""
    speeds = [5.0] * 8 + [0.0, 0.0]
    without = mean_vector([270.0] * 8 + [math.nan, 999.0], speeds)
    north = mean_vector([270.0] * 8 + [0.0, 0.0], speeds)

    assert (without.count, without.missing) == (10, 0)
    assert (without.calm_count, without.calms_without_direction) == (2, 2)
    assert (north.calm_count, north.calms_without_direction) == (2, 0)
    for found in (without, north):
        assert_within(
            [found.mean_magnitude, found.resultant_magnitude, found.steadiness],
            [4.0, 4.0, 1.0],
            abs=1e-14,
            reason="40 m/s over ten hours, all from one direction",
        )
    assert without.resultant_direction == north.resultant_direction


def test_the_mean_vector_and_the_rose_count_the_same_pairs():
    """One calm threshold, one definition: the same pairs, calms and missing ones."""
    rng = np.random.default_rng(20261223)
    d = np.where(rng.random(500) < 0.2, np.nan, rng.uniform(0.0, 360.0, 500))
    m = np.where(rng.random(500) < 0.1, np.nan, np.round(rng.weibull(1.5, 500), 1))

    vector = mean_vector(d, m, calm=0.5)
    table = rose(d, m, bounds=[0.5], calm=0.5)

    assert (vector.count, vector.calm_count, vector.missing) == (
        table.total,
        table.calm_count,
        table.missing,
    )
    assert vector.calms_without_direction == int(np.sum((m < 0.5) & np.isnan(d)))
    # Above the threshold a missing direction stays missing.
    assert mean_vector([math.nan, 90.0], [0.5, 1.0], calm=0.5).missing == 1


def test_unit_vectors_have_no_calms():
    assert mean_vector([0.0, 90.0]).calm_count == 0
    with pytest.raises(InvalidParameterError) as error:
        mean_vector([0.0, 90.0], calm=0.5)

    assert error.value.details == {"option": "calm", "reason": "not_applicable"}


def test_zero_magnitudes_have_no_direction():
    out = mean_vector([10.0, 200.0], [0.0, 0.0])

    assert (out.resultant_direction, out.steadiness) == (None, None)
    assert (out.resultant_magnitude, out.mean_magnitude) == (0.0, 0.0)


@pytest.mark.parametrize(
    ("directions", "magnitudes", "reason"),
    [
        ([10.0, 361.0], [1.0, 1.0], "out_of_range"),
        ([10.0, -1.0], [1.0, 1.0], "out_of_range"),
        ([10.0, 20.0], [1.0, -0.5], "negative"),
        ([10.0, 20.0], [1.0], "length_mismatch"),
        ([10.0, math.inf], [1.0, 1.0], "not_finite"),
    ],
)
def test_the_mean_vector_refuses_bad_pairs(directions, magnitudes, reason):
    with pytest.raises(InvalidParameterError) as error:
        mean_vector(directions, magnitudes)

    assert error.value.details["reason"] == reason


def test_every_pair_missing_is_a_calculation_error():
    with pytest.raises(CalculationError):
        mean_vector([math.nan, 10.0], [1.0, math.nan])
    with pytest.raises(CalculationError):
        rose([math.nan], [math.nan], bounds=[0.0])


# --- the rose -------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("sectors", "direction", "sector"),
    [
        (16, 0.0, 0),
        (16, 360.0, 0),
        (16, 11.25, 1),  # the clockwise edge of sector 0 is the next one's
        (16, math.nextafter(11.25, 0.0), 0),
        (16, 348.75, 0),  # the anticlockwise edge of sector 0 is its own
        (16, math.nextafter(348.75, 0.0), 15),
        (8, 22.5, 1),
        (8, 337.5, 0),
        (36, 5.0, 1),
        (36, 355.0, 0),
        (36, math.nextafter(5.0, 0.0), 0),
        (4, 45.0, 1),
        (4, 315.0, 0),
        (7, 360.0 / 14.0, 1),
    ],
)
def test_a_sector_is_closed_on_its_anticlockwise_edge(sectors, direction, sector):
    assert sector_indices(np.array([direction]), sectors).tolist() == [sector]


def test_the_rose_against_a_hand_count():
    """Hand count of twelve winds in eight sectors, three classes from 0.5 m/s and
    calms below 0.5 m/s: a calm without direction, one with 0, the open last class,
    both edges of a class and of a sector, a missing speed and a missing direction."""
    directions = [0.0, 22.5, 45.0, 90.0, 180.0, 359.0, math.nan, 0.0, 200.0]
    speeds = [0.5, 2.0, 4.0, 10.0, 3.9, 6.0, 0.2, 0.0, math.nan]
    directions += [math.nan, 337.5, 270.0]
    speeds += [3.0, 1.0, 25.0]
    found = rose(directions, speeds, sectors=8, bounds=[0.5, 2.0, 4.0], calm=0.5)

    assert found.counts == [
        [2, 0, 1],  # 0 at 0.5 and 337.5 at 1.0; 359 at 6.0
        [0, 1, 1],  # 22.5 at 2.0; 45 at 4.0 (45 is sector 1: [22.5, 67.5))
        [0, 0, 1],  # 90 at 10.0
        [0, 0, 0],
        [0, 1, 0],  # 180 at 3.9
        [0, 0, 0],
        [0, 0, 1],  # 270 at 25.0
        [0, 0, 0],
    ]
    assert (found.calm_count, found.total, found.missing) == (2, 10, 2)
    assert found.sector_counts == [3, 2, 1, 0, 1, 0, 1, 0]
    assert found.class_counts == [2, 2, 4]
    assert (found.prevailing_sector, found.prevailing_direction) == (0, 0.0)
    assert found.sector_edges[0] == [337.5, 22.5]
    assert_within(
        sum(found.sector_shares) + found.calm_share,
        1.0,
        abs=1e-15,
        reason="the shares of 10 pairs add to one within the rounding of nine sums",
    )


def test_the_convention_names_the_rose_and_changes_no_count():
    here = rose([10.0, 100.0], [1.0, 2.0], sectors=4, bounds=[0.0])
    there = rose([10.0, 100.0], [1.0, 2.0], sectors=4, bounds=[0.0], convention="to")

    assert (here.convention, there.convention) == ("from", "to")
    assert here.counts == there.counts


def test_a_rose_of_calms_has_no_prevailing_sector():
    found = rose([0.0, math.nan], [0.1, 0.2], bounds=[0.5], calm=0.5)

    assert (found.calm_count, found.prevailing_sector) == (2, None)
    assert found.calm_share == 1.0


@pytest.mark.parametrize(
    ("arguments", "option", "reason"),
    [
        ({"bounds": [1.0]}, "magnitudes", "below_first_bound"),
        ({"bounds": [0.0, 0.0]}, "bounds", "not_increasing"),
        ({"bounds": []}, "bounds", "empty"),
        ({"bounds": [-1.0]}, "bounds", "out_of_range"),
        ({"bounds": [0.0], "sectors": 3}, "sectors", "out_of_range"),
        ({"bounds": [0.0], "sectors": 361}, "sectors", "out_of_range"),
        ({"bounds": [0.0], "calm": -0.1}, "calm", "out_of_range"),
        ({"bounds": [0.0], "convention": "towards"}, "convention", "not_allowed"),
    ],
)
def test_the_rose_refuses_bad_options(arguments, option, reason):
    with pytest.raises(InvalidParameterError) as error:
        rose([10.0, 20.0], [0.5, 2.0], **arguments)

    assert (error.value.details["option"], error.value.details["reason"]) == (
        option,
        reason,
    )


def test_a_calm_direction_is_not_read():
    """A calm's direction may be anything, even out of range; another pair's not."""
    found = rose([999.0, 10.0], [0.0, 1.0], bounds=[0.5], calm=0.5)

    assert (found.calm_count, found.sector_counts[0]) == (1, 1)
    with pytest.raises(InvalidParameterError):
        rose([999.0, 10.0], [1.0, 1.0], bounds=[0.5], calm=0.5)


def test_directions_in_tens_fill_sixteen_sectors_unevenly():
    """A wind as often from each ten degrees: north, east, south and west get 3 of 36
    directions, the others 2."""
    tens = [10.0 * k for k in range(1, 37)]
    found = rose(tens, [1.0] * 36, bounds=[0.0])

    assert (max(found.sector_counts), min(found.sector_counts)) == (3, 2)
    assert tens_in_sectors(np.array(tens), 16) == (3, 2)
    for even in (4, 12, 18, 36):
        assert tens_in_sectors(np.array(tens), even) is None
    assert tens_in_sectors(np.array([10.0, 11.0]), 16) is None
    assert tens_in_sectors(np.array([math.nan]), 16) is None


def test_the_rose_tells_of_directions_in_tens():
    """The direction of a calm is not read, so its code does not hide the tens."""
    options = {
        "directions_deg": [10.0, 20.0, 350.0, 7.0],
        "magnitudes": [2.0, 2.0, 2.0, 0.1],
        "bounds": [0.5],
        "calm": 0.5,
    }
    codes = {
        sectors: [
            notice["code"]
            for notice in run_command(
                "series rose", sectors=sectors, **options
            ).to_dict()["notices"]
        ]
        for sectors in (16, 36)
    }

    assert codes == {16: ["directions_in_tens"], 36: []}


# --- the joint table ------------------------------------------------------------------


def test_the_joint_table_against_a_hand_count():
    """Wave heights in 0.5 m classes against peak periods in 2 s classes: the edges
    go to the upper class, the last classes are open and a missing pair is counted."""
    heights = [0.0, 0.49, 0.5, 1.2, 3.0, math.nan, 0.7]
    periods = [2.0, 1.9, 4.0, 5.9, 12.0, 6.0, math.nan]
    found = joint_frequency(
        heights, periods, x_bounds=[0.0, 0.5, 1.0], y_bounds=[0.0, 2.0, 4.0, 6.0]
    )

    assert found.counts == [[1, 1, 0, 0], [0, 0, 1, 0], [0, 0, 1, 1]]
    assert (found.total, found.missing) == (5, 2)
    assert (found.x_counts, found.y_counts) == ([2, 1, 2], [1, 1, 2, 1])
    assert_within(
        sum(sum(row) for row in found.shares),
        1.0,
        abs=1e-15,
        reason="five shares of fifths",
    )


def test_the_joint_table_refuses_a_value_below_its_first_bound():
    with pytest.raises(InvalidParameterError) as error:
        joint_frequency([0.2, 1.0], [5.0, 3.0], x_bounds=[0.0], y_bounds=[4.0])

    assert error.value.details == {
        "option": "y_values",
        "reason": "below_first_bound",
        "index": 1,
        "value": 3.0,
    }


def test_a_direction_without_a_magnitude_says_nothing_of_the_tens():
    directions = [10.0, 20.0, 30.0, 15.0]
    output = series_rose(
        directions_deg=directions,
        magnitudes=[5.0, 6.0, 7.0, float("nan")],
        bounds=[0.0, 5.0],
        sectors=16,
    )
    assert "directions_in_tens" in [item.code for item in output.notices]

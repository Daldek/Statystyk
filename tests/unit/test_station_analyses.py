"""Station analyses of plan 2026-11-13 (S1): hand-computed series for each method."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
from szkarpawa.exceptions import InvalidParameterError

from statystyk.duration import duration_curve
from statystyk.events import threshold_events, threshold_runs
from statystyk.tool import TOOL

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


def days(first: str, count: int) -> np.ndarray:
    return np.datetime64(first, "D") + np.arange(count)


class TestThresholdRuns:
    def test_runs_merge_across_gaps_shorter_than_the_limit(self):
        beyond = np.array([1, 1, 0, 0, 1, 0, 0, 0, 0, 1, 1, 1], dtype=bool)
        starts, ends = threshold_runs(beyond, min_duration_days=1, max_gap_days=3)
        # the gap of 2 days merges, the gap of 4 does not
        assert starts.tolist() == [0, 9]
        assert ends.tolist() == [4, 11]

    def test_zero_gap_merges_nothing_and_the_duration_filters(self):
        beyond = np.array([1, 0, 1, 1, 1, 0, 1], dtype=bool)
        starts, ends = threshold_runs(beyond, min_duration_days=2, max_gap_days=0)
        assert (starts.tolist(), ends.tolist()) == ([2], [4])


class TestThresholdEvents:
    def test_a_missing_day_ends_an_event_and_peaks_are_dated(self):
        values = np.array([1.0, 5.0, 7.0, np.nan, 6.0, 2.0, 5.0])
        result = threshold_events(values, days("2020-10-30", 7), threshold=5.0)
        assert [e.start_date for e in result.events] == [
            "2020-10-31",
            "2020-11-03",
            "2020-11-05",
        ]
        first = result.events[0]
        assert (first.duration_days, first.peak, first.peak_date) == (
            2,
            7.0,
            "2020-11-01",
        )
        assert first.open_end and not first.open_start
        # 2020-10-31 is in hydrological year 2020, 2020-11-03 in 2021
        assert [(y.year, y.days_beyond, y.n_events) for y in result.years] == [
            (2020, 1, 1),
            (2021, 3, 2),
        ]
        assert result.n_missing_days == 1

    def test_below_counts_values_under_the_threshold_and_bridges_gaps(self):
        values = np.array([0.5, 2.0, 0.2, 3.0, 0.8])
        result = threshold_events(
            values,
            days("2021-01-01", 5),
            threshold=1.0,
            direction="below",
            max_gap_days=2,
        )
        assert result.n_events == 1
        event = result.events[0]
        assert (event.duration_days, event.days_beyond, event.peak) == (5, 3, 0.2)


class TestDurationCurve:
    def test_classes_from_a_multiple_of_the_width_with_cumulative_days(self):
        values = np.array([31.0, 38.0, 45.0, 45.0, 52.0])
        dates = np.array(
            ["2020-11-01", "2020-12-01", "2021-01-01", "2021-05-01", "2021-10-31"],
            dtype="datetime64[D]",
        )
        result = duration_curve(values, dates, bin_width=10.0)
        assert [(c.lower, c.days) for c in result.classes] == [
            (50.0, 1),
            (40.0, 2),
            (30.0, 2),
        ]
        assert [c.days_with_higher for c in result.classes] == [1, 3, 5]
        assert [c.days_with_lower for c in result.classes] == [5, 4, 2]
        assert result.classes[1].months == [0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0]
        # 30-40 and 40-50 hold two days each: the lower one is modal
        assert result.modal_class is not None
        assert result.modal_class.lower == 30.0

    @pytest.mark.parametrize(
        ("options", "option"),
        [
            ({"bin_method": "width", "bin_count": 20}, "bin_count"),
            ({"bin_method": "log", "bin_width": 10}, "bin_width"),
        ],
    )
    def test_an_option_of_the_other_bin_method_is_refused(self, options, option):
        with pytest.raises(InvalidParameterError) as caught:
            TOOL.run_command(
                "series duration-curve",
                {
                    "input_file": str(FIXTURES / "station_daily.csv"),
                    "value_column": "Q",
                    "date_column": "date",
                    **options,
                },
            )
        assert caught.value.details == {"option": option, "reason": "not_applicable"}


@pytest.mark.parametrize(
    ("command", "options", "option", "index"),
    [
        (
            "series duration-curve",
            {"exceedance_percents": [50, 100]},
            "exceedance_percents",
            1,
        ),
    ],
)
def test_an_exceedance_percentage_of_100_is_refused_by_the_catalog(
    command, options, option, index
):
    """The declared range is the computation's open interval (0, 100): the catalog
    declared an inclusive maximum of 100, which the commands refuse (research
    flood-frequency §4.1); it refuses 100 before the command runs."""
    with pytest.raises(InvalidParameterError) as caught:
        TOOL.run_command(
            command,
            {
                "input_file": str(FIXTURES / "station_daily.csv"),
                "value_column": "Q",
                "date_column": "date",
                **options,
            },
        )
    details = caught.value.details
    assert (details["option"], details["reason"], details["exclusive_maximum"]) == (
        option,
        "exclusive_maximum",
        100,
    )
    assert details.get("index") == index
    schema = TOOL.get_command(command).option(option).json_schema(tool=TOOL.name)
    bound = schema if index is None else schema["items"]
    assert (bound["exclusiveMaximum"], "maximum" in bound) == (100, False)

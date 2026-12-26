"""Tests of the hydrological years that have annual values and of their extremes."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from statystyk import (
    InvalidParameterError,
    YearDays,
    annual_extremes,
    days_in_hydrological_year,
    hydrological_year,
    hydrological_year_start,
    record_cut_years,
    usable_years,
)
from statystyk._hydrological_year import describe_years_left_out

CASES = json.loads(
    (Path(__file__).parents[1] / "data" / "hydrological_year.json").read_text("utf-8")
)
"""Nogat's reference cases of DAT-3.4, a copy of ``standards/reference/``."""


def _days(first: str, last: str) -> np.ndarray:
    """Every day from ``first`` to ``last`` inclusive (ISO dates)."""
    return np.arange(np.datetime64(first), np.datetime64(last) + np.timedelta64(1, "D"))


class TestNogatsReferenceCases:
    """DAT-3.4: year N runs from 1 November N-1 to 31 October N."""

    @pytest.mark.parametrize("case", CASES["days"], ids=lambda case: case["date"])
    def test_the_year_of_a_day(self, case):
        day = np.array([case["date"]], dtype="datetime64[D]")
        assert hydrological_year(day).tolist() == [case["hydro_year"]]

    @pytest.mark.parametrize("case", CASES["years"], ids=lambda c: str(c["hydro_year"]))
    def test_the_ends_and_the_days_of_a_year(self, case):
        year = case["hydro_year"]
        end = hydrological_year_start(year + 1) - np.timedelta64(1, "D")
        assert str(hydrological_year_start(year)) == case["start"]
        assert str(end) == case["end"]
        assert days_in_hydrological_year(np.array([year])).tolist() == [case["days"]]


class TestDaysInHydrologicalYear:
    @pytest.mark.parametrize("year", [1900, 1999, 2000, 2019, 2020, 2021, 2024, 2100])
    def test_equals_the_number_of_calendar_days_between_1_nov_and_31_oct(self, year):
        counted = len(_days(f"{year - 1}-11-01", f"{year}-10-31"))
        assert days_in_hydrological_year(np.array([year]))[0] == counted

    def test_the_year_with_29_february_has_366_days(self):
        assert days_in_hydrological_year(np.array([2019, 2020, 2021])).tolist() == [
            365,
            366,
            365,
        ]

    def test_century_years_are_leap_years_only_when_divisible_by_400(self):
        assert days_in_hydrological_year(np.array([1900, 2000, 2100])).tolist() == [
            365,
            366,
            365,
        ]


class TestUsableYears:
    """ADR-005: enough days with a value, and not cut by the ends of the record."""

    def test_a_calendar_year_series_loses_its_first_and_last_hydrological_year(self):
        """1991-01-01 .. 2020-12-31: HY 1991 has 304 days, more than the limit of 300,
        but the record begins inside it; HY 2021 is November and December."""
        dates = _days("1991-01-01", "2020-12-31")
        result = annual_extremes(np.ones(len(dates)), dates, "max")
        assert result.years.tolist() == list(range(1992, 2021))
        assert result.incomplete_years == [1991, 2021]
        first, last = result.left_out
        assert (first.days_with_data, first.days_in_year, first.cut) == (304, 365, True)
        assert (last.days_with_data, last.days_in_year, last.cut) == (61, 365, True)

    def test_whole_years_are_used_leap_year_included(self):
        dates = _days("2019-11-01", "2023-10-31")  # HY 2020 (366 days) .. HY 2023
        for limit in (1, 300, 366):
            result = annual_extremes(
                np.ones(len(dates)), dates, "min", min_year_days=limit
            )
            assert result.years.tolist() == [2020, 2021, 2022, 2023]
            assert (result.left_out, result.with_missing_days) == ((), ())

    @pytest.mark.parametrize("how", ["absent date", "nan value"])
    @pytest.mark.parametrize(("missing", "used"), [(65, True), (66, False)])
    def test_a_year_needs_300_days(self, how, missing, used):
        dates = _days("2019-11-01", "2023-10-31")
        values = np.arange(len(dates), dtype=float)
        day = int(np.flatnonzero(dates == np.datetime64("2021-03-15"))[0])
        gap = slice(day, day + missing)
        if how == "absent date":
            values, dates = np.delete(values, gap), np.delete(dates, gap)
        else:
            values[gap] = np.nan
        result = annual_extremes(values, dates, "max")
        assert (2021 in result.years) is used
        if used:
            assert result.with_missing_days == (YearDays(2021, 300, 365),)
            assert result.left_out == ()
        else:
            [left_out] = result.left_out
            assert (left_out.year, left_out.days_with_data) == (2021, 299)
            assert (left_out.cut, left_out.date) == (False, "2021-10-31")

    def test_366_asks_for_every_day_of_a_common_and_a_leap_year(self):
        dates = _days("2019-11-01", "2022-10-31")
        keep = dates != np.datetime64("2020-02-29")
        years = usable_years(dates[keep], min_year_days=366)
        assert years.years[years.used].tolist() == [2021, 2022]
        assert years.days_with_data.tolist() == [365, 365, 365]

    def test_a_duplicated_date_counts_once(self):
        dates = _days("2020-11-01", "2021-10-31")
        twice = np.concatenate([np.delete(dates, 10), dates[[100]]])
        assert len(twice) == 365  # as many values as days, yet one is absent
        assert usable_years(twice).days_with_data.tolist() == [364]
        assert not usable_years(twice, min_year_days=366).used.any()

    def test_the_cut_years_of_a_longer_record_are_given(self):
        """Years chosen from a longer record: a gap at their edge cuts nothing."""
        dates = _days("2020-11-05", "2022-10-31")
        assert record_cut_years(dates) == [2021]
        assert usable_years(dates).used.tolist() == [False, True]
        assert usable_years(dates, cut_years=[]).used.tolist() == [True, True]

    def test_holds_tells_the_days_of_the_years_used(self):
        dates = _days("2020-06-01", "2021-10-31")
        inside = usable_years(dates).holds(dates)
        assert dates[inside][0] == np.datetime64("2020-11-01")

    @pytest.mark.parametrize("limit", [0, 367, 300.0, True])
    def test_a_limit_that_is_no_number_of_days_is_refused(self, limit):
        with pytest.raises(InvalidParameterError) as caught:
            usable_years(_days("2020-11-01", "2021-10-31"), min_year_days=limit)
        assert caught.value.details["option"] == "min_year_days"


class TestExtremes:
    @staticmethod
    def _series():
        """Three whole hydrological years (2021-2023) plus November 2023."""
        dates = _days("2020-11-01", "2023-11-30")
        values = np.full(len(dates), 5.0)
        for day, value in (
            ("2021-03-10", 12.0),
            ("2021-09-10", 2.0),
            ("2022-03-10", 15.0),
            ("2022-09-10", 1.0),
            ("2023-03-10", 11.0),
            ("2023-09-10", 3.0),
            ("2023-11-20", 99.0),  # the stub HY 2024: a flood the maxima must ignore
            ("2023-11-21", -9.0),  # ... and a dip the minima must ignore
        ):
            values[int(np.flatnonzero(dates == np.datetime64(day))[0])] = value
        return values, dates

    def test_maxima_of_the_whole_years_only(self):
        values, dates = self._series()
        result = annual_extremes(values, dates, "max")
        assert result.years.tolist() == [2021, 2022, 2023]
        assert result.values.tolist() == [12.0, 15.0, 11.0]
        assert result.dates.astype(str).tolist() == [
            "2021-03-10",
            "2022-03-10",
            "2023-03-10",
        ]
        [stub] = result.left_out
        assert (stub.year, stub.value, stub.date) == (2024, 99.0, "2023-11-20")

    def test_minima_of_the_whole_years_only(self):
        values, dates = self._series()
        result = annual_extremes(values, dates, "min")
        assert result.years.tolist() == [2021, 2022, 2023]
        assert result.values.tolist() == [2.0, 1.0, 3.0]

    def test_the_order_of_the_input_does_not_matter(self):
        values, dates = self._series()
        shuffled = np.random.default_rng(3).permutation(len(dates))
        straight = annual_extremes(values, dates, "max")
        mixed = annual_extremes(values[shuffled], dates[shuffled], "max")
        assert mixed.years.tolist() == straight.years.tolist()
        assert mixed.values.tolist() == straight.values.tolist()
        assert mixed.left_out == straight.left_out

    def test_a_series_shorter_than_a_year_has_no_extremes(self):
        dates = _days("2021-01-01", "2021-04-10")
        result = annual_extremes(np.ones(len(dates)), dates, "max")
        assert result.years.size == 0 and result.values.size == 0
        assert result.incomplete_years == [2021]


class TestMessages:
    def test_a_long_list_is_cut_after_ten_years(self):
        # one day in each of 15 calendar years
        dates = np.array(
            [f"{year}-06-15" for year in range(2001, 2016)], dtype="datetime64[D]"
        )
        result = annual_extremes(np.ones(len(dates)), dates, "max")
        listed = describe_years_left_out(result)
        assert listed.startswith("2001 (1 of 365 days), 2002 (1 of 365 days)")
        assert "2010 (1 of 365 days)" in listed
        assert "2011" not in listed
        assert listed.endswith(", and 5 more")

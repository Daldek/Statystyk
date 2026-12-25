"""Station regime analyses: published worked examples.

Sources of the expected values:

* Sen's slope, its interval and the Mann-Kendall S: Gilbert, R.O. (1987), Statistical
  Methods for Environmental Pollution Monitoring, Example 16.5 (pp. 218-219) and
  Exercises 16.1-16.3 with their answers (p. 224).
* Without a published example (computed by hand in the comments): the circular mean
  date, the harmonics of an exact sinusoid.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
import pytest
from szkarpawa import CalculationError, InvalidParameterError

from statystyk import operations
from statystyk.harmonics import annual_cycle
from statystyk.seasonality import circular_mean_date
from statystyk.stationarity import sen_slope
from statystyk.tool import TOOL


def days(first: str, count: int) -> list[str]:
    start = np.datetime64(first, "D")
    return [str(day) for day in start + np.arange(count)]


def envelope(command: str, **options: Any) -> dict[str, Any]:
    return TOOL.run_command(command, options).to_dict()


def direct(name: str, **options: Any) -> tuple[dict[str, Any], list[str]]:
    """Call an operation in Python: inline values may be None (missing)."""
    output = getattr(operations, name)(**options)
    return output.result.to_dict(), [notice.code for notice in output.notices]


class TestSenSlope:
    def test_gilbert_example_16_5_with_two_values_in_a_time_period(self):
        times = np.array([1, 1, 1, 2, 3, 3, 4, 5], dtype=float)
        data = np.array([10, 22, 21, 30, 22, 30, 40, 40], dtype=float)
        estimate = sen_slope(data, times, var_s=58.1, alpha=0.10)
        # 24 slopes (the pairs of one time period have none), median 5.5; the 90 %
        # interval interpolates between the 5th and 6th and the 19th and 20th slopes
        assert estimate.n_slopes == 24
        assert estimate.slope == 5.5
        assert estimate.lower == pytest.approx(2.6, abs=0.05)
        assert estimate.upper == pytest.approx(9.3, abs=0.05)

    def test_gilbert_exercises_16_1_to_16_3(self):
        # the two values below the detection limit at half of it, 0.25 (Exercise 16.2b)
        values = [0.25, 1.1, 0.25, 3, 1.5, 1.2, 4]
        document = envelope(
            "series trend", values=values, value_years=[1, 2, 3, 4, 5, 6, 7], alpha=0.10
        )["result"]
        assert document["s_statistic"] == 12  # 16 - 4 (Exercise 16.1)
        # Exercise 16.1: the two NDs are one group of 2 tied values, Var(S) = 44.3 - 1
        assert document["var_s"] == pytest.approx(43.3, abs=0.05)
        assert document["z_score"] == pytest.approx(1.67, abs=0.005)
        assert document["sen_slope"] == pytest.approx(0.33, abs=0.005)  # 16.2 (b)
        # Conover's intercept: median(x) - slope * median(t) = 1.2 - 4/3
        assert document["sen_intercept"] == pytest.approx(1.2 - 4 / 3)
        # Exercise 16.3 leaves the correction out on purpose (the tied values were NDs
        # assigned to be equal): its 90 % interval is built on Var(S) = 44.3
        estimate = sen_slope(
            np.array(values, dtype=float), np.arange(1.0, 8.0), var_s=44.3, alpha=0.10
        )
        assert estimate.lower == pytest.approx(0.0, abs=0.005)
        assert estimate.upper == pytest.approx(0.94, abs=0.005)

    def test_gilbert_exercise_16_2a_drops_the_missing_values(self):
        document, codes = direct(
            "series_trend",
            values=[None, 1.1, None, 3, 1.5, 1.2, 4],
            value_years=[1, 2, 3, 4, 5, 6, 7],
        )
        assert document["sen_slope"] == pytest.approx(0.23, abs=0.005)
        assert codes == ["missing_values_removed"]

    def test_without_years_the_slope_is_per_step_and_a_gap_keeps_its_step(self):
        document, _ = direct("series_trend", values=[1.0, None, 3.0, 4.0])
        # times 0, 2, 3: every pair has the slope 1 (as 0, 1, 2 the median is 1.5)
        assert document["sen_slope"] == 1.0
        assert document["sen_intercept"] == pytest.approx(3.0 - 1.0 * 2)

    def test_years_move_the_intercept_not_the_slope(self):
        values = [3.0, 4.5, 4.0, 6.2, 5.9, 7.1]
        per_step = envelope("series trend", values=values)["result"]
        per_year = envelope(
            "series trend", values=values, value_years=list(range(2001, 2007))
        )["result"]
        assert per_year["sen_slope"] == per_step["sen_slope"]
        assert per_year["sen_intercept"] == pytest.approx(
            per_step["sen_intercept"] - 2001 * per_step["sen_slope"]
        )

    def test_a_short_series_has_no_interval(self):
        document = envelope("series trend", values=[3.0, 4.5, 4.0, 6.2])["result"]
        # N' = 6 slopes, C = 1.96 sqrt(8.67) = 5.77: the ranks 0.11 and 6.9 are outside
        assert document["sen_slope_lower"] is None
        assert document["sen_slope_upper"] is None

    def test_years_must_increase(self):
        with pytest.raises(InvalidParameterError) as caught:
            TOOL.run_command(
                "series trend",
                {"values": [1.0, 2.0, 3.0], "value_years": [2001, 2001, 2002]},
            )
        assert caught.value.details["option"] == "value_years"


class TestSeasonality:
    def test_the_mean_of_dates_symmetric_about_a_day(self):
        mean = circular_mean_date(["2001-03-22", "2001-04-11"])  # days 81 and 101
        # the mean angle is that of day 91 (1 April) of the common year, read back on
        # a year of 365.25 days: (91 - 0.5) * 365.25 / 365 + 0.5
        assert mean.mean_day == pytest.approx(90.5 * 365.25 / 365 + 0.5)
        assert mean.mean_date == "04-01"
        assert mean.concentration == pytest.approx(math.cos(2 * math.pi * 10 / 365))

    def test_the_mean_crosses_the_new_year(self):
        mean = circular_mean_date(["2000-12-27", "2001-01-06"])
        assert mean.mean_date == "01-01"
        assert mean.concentration > 0.99

    def test_the_years_of_a_daily_series_with_their_first_dates(self):
        dates = days("2019-11-01", 731)  # 2020 (366 days) and 2021
        values = [1.0] * 731
        values[100] = values[150] = 9.0  # 2020-02-09 and 2020-03-30: the first counts
        values[500] = 7.0  # 2021-03-15
        del dates[700], values[700]  # 2021-10-01 absent: 2021 is incomplete
        result = envelope(
            "series seasonality", values=values, dates=dates, min_year_days=366
        )
        document = result["result"]
        assert document["years"] == [{"year": 2020, "value": 9.0, "date": "2020-02-09"}]
        assert (document["winter_share"], document["summer_share"]) == (1.0, 0.0)
        assert [n["code"] for n in result["notices"]] == [
            "short_years_left_out",
            "short_reference_period",
        ]

    def test_no_complete_year_is_a_calculation_error(self):
        with pytest.raises(CalculationError) as caught:
            TOOL.run_command(
                "series seasonality",
                {"values": [1.0] * 100, "dates": days("2019-11-01", 100)},
            )
        assert caught.value.details["reason"] == "no_complete_years"

    def test_half_years_give_the_larger_maximum_and_name_undated_ones(self, tmp_path):
        path = tmp_path / "half.csv"
        path.write_text(
            "year,period,Q_min,Q_mean,Q_max,Q_max_start\n"
            "2020,winter,1.0,5.0,40.0,2020-03-01T07:00:00\n"
            "2020,summer,0.5,4.0,90.0,2020-06-24\n"
            "2021,winter,2.0,6.0,50.0,2021-02-02\n"
            "2021,summer,1.0,5.0,30.0,\n"
            "2022,winter,2.0,6.0,50.0,2022-01-10\n"
            "2022,summer,1.0,5.0,70.0,\n",
            encoding="utf-8",
        )
        result = envelope("series seasonality", half_year_file=str(path))
        document = result["result"]
        # 2021: the dated winter maximum is the larger; 2022: the larger summer one has
        # no date and is left out
        assert document["years"] == [
            {"year": 2020, "value": 90.0, "date": "2020-06-24"},
            {"year": 2021, "value": 50.0, "date": "2021-02-02"},
        ]
        assert document["source"] == "half_years"
        assert document["winter_share"] == 0.5
        undated = result["notices"][0]
        assert (undated["code"], undated["details"]["years"]) == (
            "undated_extremes",
            [2022],
        )


class TestHarmonics:
    def test_an_exact_sinusoid_is_recovered(self):
        dates, steps = [], []
        for year, length in ((2020, 366), (2021, 365), (2022, 365)):
            dates.append(np.datetime64(f"{year - 1}-11-01") + np.arange(length))
            steps.append(np.arange(length, dtype=float))  # t = 0 on 1 November
        t = np.concatenate(steps)
        values = 10 + 7 * np.cos(2 * np.pi * (t - 200) / 365.25)
        values += 0.5 * np.cos(4 * np.pi * (t - 30) / 365.25)
        cycle = annual_cycle(values, np.concatenate(dates), 2)
        fit = cycle.period
        first, second = fit.harmonics
        assert fit.mean == pytest.approx(10.0)
        assert first.amplitude == pytest.approx(7.0)
        assert first.phase_day == pytest.approx(201.0)  # t = 200 is day 201
        assert second.amplitude == pytest.approx(0.5)
        assert second.phase_day == pytest.approx(31.0)
        assert fit.r_squared == pytest.approx(1.0)
        assert first.explained_variance is not None
        assert second.explained_variance is not None
        assert first.explained_variance + second.explained_variance == pytest.approx(
            1.0
        )
        # the half-year harmonic adds its variance 0.5²/2 of the total 7²/2 + 0.5²/2
        assert second.explained_variance == pytest.approx(0.25 / 49.25, rel=0.01)
        assert [row.year for row in cycle.years] == [2020, 2021, 2022]

    def test_a_year_with_too_few_values_has_no_fit_of_its_own(self):
        dates = days("2019-11-01", 366 + 250)  # 2020 whole, 250 days of 2021
        values = [5 + 3 * math.sin(index / 58.1) for index in range(366 + 250)]
        result = envelope("series harmonics", values=values, dates=dates, harmonics=1)
        document = result["result"]
        assert [row["year"] for row in document["years"]] == [2020]
        assert document["period"]["n_values"] == 616
        left_out = result["notices"][0]
        assert left_out["code"] == "short_years_left_out"
        assert left_out["details"] == {"count": 1, "minimum": 300, "years": [2021]}

    def test_too_few_values_and_too_many_harmonics(self):
        with pytest.raises(CalculationError) as caught:
            TOOL.run_command(
                "series harmonics",
                {"values": [1.0] * 9, "dates": days("2020-01-01", 9), "harmonics": 2},
            )
        assert caught.value.details == {
            "reason": "too_few_values",
            "count": 9,
            "minimum": 10,
        }
        with pytest.raises(InvalidParameterError):
            TOOL.run_command(
                "series harmonics",
                {"values": [1.0] * 30, "dates": days("2020-01-01", 30), "harmonics": 5},
            )

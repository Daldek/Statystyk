"""Tests for the analysis operations and their catalog declarations.

Groups: ``series`` and ``aggregate``. Every operation is compared with the direct use of
the library class it composes, run through ``run_command`` where the envelope
(notices, JSON) matters, and driven with the file fixtures of ``tests/fixtures``.
"""

from __future__ import annotations

import dataclasses
import importlib
import inspect
import json
from pathlib import Path

import numpy as np
import pytest
from szkarpawa import CalculationError, Command, InputDataError, InvalidParameterError

from statystyk.aggregates import (
    calculate_daily_statistics,
    calculate_monthly_statistics,
)
from statystyk.catalog.inputs import load_series, read_table
from statystyk.extremes import FIT_METHODS, FrequencyAnalysis
from statystyk.homogeneity import HomogeneityResult, homogeneity_tests
from statystyk.operations import (
    aggregate_daily,
    aggregate_monthly,
    series_duration_curve,
    series_frequency,
    series_homogeneity,
    series_seasonality,
    series_trend,
)
from statystyk.operations.series import _fit
from statystyk.stationarity import mann_kendall_test
from statystyk.tool import TOOL

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURES = REPO_ROOT / "tests" / "fixtures"
OBSERWATOR_EXPORT = FIXTURES / "obserwator_series_export.csv"
DAILY_FLOWS = FIXTURES / "daily_flows_3y.csv"
# A synthetic station of 15 complete hydrological years (2009-2023): the interval of the
# median annual duration curve needs more complete years (6) than the three of
# daily_flows_3y.csv.
DAILY_FLOWS_15Y = FIXTURES / "daily_flows_15y.csv"
ANNUAL_MAXIMA = FIXTURES / "annual_maxima.csv"

GROUPS = ("series", "aggregate")


def _declared(name: str) -> Command:
    """Declaration of a command of the catalog."""
    return TOOL.get_command(name)


def run(name: str, **options):
    """Run a catalog command by name and return its ``CommandResult``."""
    return TOOL.run_command(_declared(name), options)


def _daily(path: Path = DAILY_FLOWS):
    """The daily series of a fixture file (values and dates)."""
    return load_series(input_file=path, value_column="Q", date_column="date")


def _json_roundtrip(result) -> dict:
    """A result as the plain JSON document a client receives."""
    return json.loads(result.to_json())


def _boundary_series():
    """Four hydrological years of daily values with peaks on the 31 Oct / 1 Nov edge.

    Baseline 5.0 from 2019-11-01 to 2023-10-31. Peaks sit on the last day of one
    hydrological year and the first day of the next, so the annual maxima tell the
    Nov-Oct hydrological year from the calendar year.
    """
    dates = np.arange(
        np.datetime64("2019-11-01"), np.datetime64("2023-11-01"), dtype="datetime64[D]"
    )
    values = np.full(len(dates), 5.0)

    def put(day: str, value: float) -> None:
        values[int(np.flatnonzero(dates == np.datetime64(day))[0])] = value

    for day, value in (
        ("2020-10-31", 10.0),  # last day of HY 2020
        ("2020-11-01", 8.0),  # first day of HY 2021
        ("2021-10-31", 6.0),  # last day of HY 2021 (below the 8.0 of the same year)
        ("2021-11-01", 9.0),  # first day of HY 2022
        ("2022-06-15", 7.0),
        ("2022-11-01", 5.5),  # first day of HY 2023
        ("2023-03-01", 5.2),
    ):
        put(day, value)
    return values.tolist(), [str(day) for day in dates]


def _calendar_year_series(first_year: int = 1991, last_year: int = 2020):
    """Daily values of a calendar-year export (1 January - 31 December), as lists.

    Baseline 5.0 and a flood on every 15 March (10 + y % 7). The hydrological years
    ``first_year`` ... ``last_year`` hold one, but the first lacks November and
    December of the year before and the year ``last_year + 1`` holds only November and
    December of ``last_year``: baseline, no flood.
    """
    dates = np.arange(
        np.datetime64(f"{first_year}-01-01"),
        np.datetime64(f"{last_year + 1}-01-01"),
        dtype="datetime64[D]",
    )
    values = np.full(len(dates), 5.0)
    for year in range(first_year, last_year + 1):
        values[dates == np.datetime64(f"{year}-03-15")] = 10.0 + year % 7
    return values.tolist(), [str(day) for day in dates]


# --- declarations of the groups -------------------------------------------------------


def _commands_of_groups() -> tuple[Command, ...]:
    return tuple(c for c in TOOL.commands() if c.name.split()[0] in GROUPS)


def _function(command: Command):
    """The operation function that a command declares (``function`` dotted path)."""
    module, _, attribute = command.function.rpartition(".")
    return getattr(importlib.import_module(module), attribute)


@pytest.mark.parametrize("command", _commands_of_groups(), ids=lambda c: c.name)
class TestDeclarations:
    """The declarations agree with the operations they describe."""

    def test_declared_defaults_equal_the_python_defaults(self, command):
        """An option default is the default of the operation parameter."""
        parameters = inspect.signature(_function(command)).parameters
        for option in command.options:
            if option.default is None:
                continue
            python_default = parameters[option.name].default
            assert option.normalize(option.default) == option.normalize(python_default)

    def test_options_without_default_are_optional_or_required_in_python(self, command):
        """Required options are parameters without default; the others have one."""
        parameters = inspect.signature(_function(command)).parameters
        for option in command.options:
            has_default = parameters[option.name].default is not inspect.Parameter.empty
            assert has_default != option.required, option.name


# --- series input ---------------------------------------------------------------------


class TestObserwatorExport:
    """The Obserwator ``export_series`` CSV loads and runs without preprocessing."""

    # 14 days from 2023-11-01 (hydrological year 2024); 2023-11-08 and -09 are missing.
    VALID_Q = [2.5, 2.7, 3.0, 3.6, 4.8, 7.1, 11.4, 7.9, 5.6, 4.4, 3.5, 3.0]

    def test_the_column_name_may_carry_its_unit(self):
        plain = run(
            "aggregate daily",
            input_file=str(OBSERWATOR_EXPORT),
            value_column="Q",
            date_column="date",
        )
        full = run(
            "aggregate daily",
            input_file=str(OBSERWATOR_EXPORT),
            value_column="Q [m3/s]",
            date_column="date",
        )
        assert plain.result.to_dict() == full.result.to_dict()

    def test_daily_statistics(self):
        result = run(
            "aggregate daily",
            input_file=str(OBSERWATOR_EXPORT),
            value_column="Q",
            date_column="date",
        ).result
        # November days only: hydrological days 1-14 without 8 and 9
        assert result.day_of_year.tolist() == [1, 2, 3, 4, 5, 6, 7, 10, 11, 12, 13, 14]
        assert result.count.tolist() == [1.0] * 12
        assert result.max_values.tolist() == self.VALID_Q

    def test_trend_test_on_the_valid_values(self):
        result = run(
            "series trend", input_file=str(OBSERWATOR_EXPORT), value_column="Q"
        )
        # The two missing days keep their steps: Sen's slope is per row of the file.
        steps = np.array([0, 1, 2, 3, 4, 5, 6, 9, 10, 11, 12, 13], dtype=float)
        assert result.result == mann_kendall_test(np.array(self.VALID_Q), times=steps)
        assert result.notices[0].code == "missing_values_removed"

    def test_a_partial_year_is_no_annual_maximum_for_frequency(self):
        """14 days of HY 2024 (2 of them missing): not a year that counts."""
        with pytest.raises(CalculationError) as caught:
            run(
                "series frequency",
                input_file=str(OBSERWATOR_EXPORT),
                value_column="Q",
                date_column="date",
            )
        assert caught.value.details == {
            "count": 0,
            "minimum": 3,
            "min_year_days": 300,
            "incomplete_years": [2024],
        }
        assert "2024 (12 of 366 days)" in str(caught.value)

    def test_months_without_data_stop_the_monthly_statistics(self):
        with pytest.raises(CalculationError) as caught:
            run(
                "aggregate monthly",
                input_file=str(OBSERWATOR_EXPORT),
                value_column="Q",
                date_column="date",
            )
        assert caught.value.details["missing_months"] == [
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8,
            9,
            10,
            12,
        ]


class TestSeriesInput:
    """Inline values and files give the same series; bad inputs are told apart."""

    def test_inline_and_file_are_the_same_series(self, tmp_path):
        series = _daily()
        inline = run(
            "aggregate monthly",
            values=series.values.tolist(),
            dates=[str(day) for day in series.dates],
        )
        from_file = run(
            "aggregate monthly",
            input_file=str(DAILY_FLOWS),
            value_column="Q",
            date_column="date",
        )
        assert inline.result.to_dict() == from_file.result.to_dict()

    def test_semicolon_csv_with_decimal_comma(self, tmp_path):
        path = tmp_path / "flows.csv"
        path.write_text(
            "Data;Przepływ\n2022-01-01;1,5\n2022-01-02;2,5\n2022-01-03;4,0\n",
            encoding="utf-8",
        )
        result = run(
            "aggregate daily",
            input_file=str(path),
            value_column="Przepływ",
            date_column="Data",
        ).result
        assert result.mean_values.tolist() == [1.5, 2.5, 4.0]

    def test_dates_are_required_for_dated_statistics(self):
        with pytest.raises(InvalidParameterError) as caught:
            aggregate_daily(values=[1.0, 2.0, 3.0])
        assert caught.value.details["option"] == "dates"

    def test_missing_value_column_is_a_data_error(self):
        with pytest.raises(InputDataError) as caught:
            run(
                "aggregate daily",
                input_file=str(DAILY_FLOWS),
                value_column="Qmax",
                date_column="date",
            )
        assert caught.value.details["reason"] == "missing_column"

    def test_a_column_without_numbers_is_a_calculation_error(self, tmp_path):
        path = tmp_path / "empty.csv"
        path.write_text("date,Q\n2022-01-01,\n2022-01-02,NA\n", encoding="utf-8")
        with pytest.raises(CalculationError, match="All 2 values"):
            run(
                "aggregate daily",
                input_file=str(path),
                value_column="Q",
                date_column="date",
            )


# --- aggregate: daily, monthly --------------------------------------------------------


class TestDailyMonthly:
    """``aggregate daily`` and ``aggregate monthly``."""

    def test_daily_statistics_equal_the_library(self):
        series = _daily()
        direct = calculate_daily_statistics(series.values, series.dates)
        result = run(
            "aggregate daily",
            input_file=str(DAILY_FLOWS),
            value_column="Q",
            date_column="date",
        ).result
        for field in dataclasses.fields(direct):
            np.testing.assert_array_equal(
                getattr(result, field.name), getattr(direct, field.name)
            )
        assert len(result.day_of_year) == 366

    def test_monthly_statistics_equal_the_library(self):
        series = _daily()
        direct = calculate_monthly_statistics(series.values, series.dates, 0.9)
        result = run(
            "aggregate monthly",
            input_file=str(DAILY_FLOWS),
            value_column="Q",
            date_column="date",
            confidence_level=0.9,
        )
        for field in dataclasses.fields(direct):
            np.testing.assert_array_equal(
                getattr(result.result, field.name), getattr(direct, field.name)
            )
        assert result.result.confidence_level == 0.9
        assert result.notices == ()

    def test_a_month_with_one_value_has_undefined_dispersion_and_a_notice(self):
        dates = [f"2022-{month:02d}-15" for month in range(1, 13)]
        values = [float(month) for month in range(1, 13)]
        result = run("aggregate monthly", values=values, dates=dates)
        document = _json_roundtrip(result)["result"]
        assert document["mean_values"] == values
        for field in (
            "std_values",
            "cv_values",
            "skewness_values",
            "ci_lower",
            "ci_upper",
        ):
            assert document[field] == [None] * 12, field
        assert [n.code for n in result.notices] == ["single_value_month"]
        assert result.notices[0].details == {"months": list(range(1, 13))}
        assert result.notices[0].message.startswith(
            "Month(s) 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, and 2 more hold a single value"
        )

    def test_only_the_months_with_one_value_are_named_in_the_notice(self):
        dates = [f"2022-{month:02d}-15" for month in range(1, 13)]
        dates += [f"2023-{month:02d}-15" for month in range(1, 12)]  # not December
        values = [float(month) for month in range(1, 13)] + [
            float(month) + 2.0 for month in range(1, 12)
        ]
        result = run("aggregate monthly", values=values, dates=dates)
        document = _json_roundtrip(result)["result"]
        assert document["std_values"][:11] != [None] * 11
        assert document["std_values"][11] is None
        assert document["ci_lower"] == [None] * 12
        assert [n.code for n in result.notices] == [
            "single_value_month",
            "short_months_left_out",
        ]
        assert result.notices[1].details == {
            "months": list(range(1, 12)),
            "left_out": 22,
            "without_interval": list(range(1, 12)),
        }
        assert result.notices[0].details == {"months": [12]}
        assert result.notices[0].message.startswith("Month(s) 12 hold a single value")

    @pytest.mark.parametrize("level", [0.0, 1.0, -0.2, 1.5])
    def test_confidence_level_must_be_inside_zero_one(self, level):
        with pytest.raises(InvalidParameterError) as caught:
            aggregate_monthly(
                values=[1.0] * 12,
                dates=[f"2022-{m:02d}-01" for m in range(1, 13)],
                confidence_level=level,
            )
        assert caught.value.details["option"] == "confidence_level"


# --- series: frequency ----------------------------------------------------------------


def _annual_maxima() -> np.ndarray:
    return load_series(input_file=ANNUAL_MAXIMA, value_column="Qmax").values


class TestFrequency:
    """``series frequency``."""

    def test_all_distributions_equal_fit_all(self):
        maxima = _annual_maxima()
        periods = np.array([10.0, 50.0, 100.0])
        direct = FrequencyAnalysis(maxima, periods)
        expected = direct.fit_all(fit_method="mle")
        result = run(
            "series frequency",
            input_file=str(ANNUAL_MAXIMA),
            value_column="Qmax",
            return_periods_years=[10, 50, 100],
            fit_method="mle",
        ).result
        assert [d.distribution_name for d in result.distributions] == list(expected)
        for fitted, reference in zip(
            result.distributions, expected.values(), strict=False
        ):
            assert fitted.to_dict() == reference.to_dict()
        assert result.best_distribution == next(iter(expected))
        assert result.n_years == 35
        assert result.annual_maxima == maxima.tolist()
        assert result.hydrological_years is None
        assert result.empirical.to_dict() == direct.empirical_frequency().to_dict()

    @pytest.mark.parametrize(
        ("name", "method"),
        [
            ("log_normal", "fit_log_normal"),
            ("gev", "fit_gev"),
            ("pearson3", "fit_pearson3"),
            ("weibull", "fit_weibull"),
        ],
    )
    def test_a_single_distribution_equals_its_fit(self, name, method):
        maxima = _annual_maxima()
        reference = getattr(FrequencyAnalysis(maxima), method)(fit_method="mle")
        result = run(
            "series frequency",
            input_file=str(ANNUAL_MAXIMA),
            value_column="Qmax",
            distribution=name,
            fit_method="mle",
        ).result
        assert len(result.distributions) == 1
        assert result.best_distribution == name
        assert result.distributions[0].to_dict() == reference.to_dict()
        assert result.distributions[0].return_periods.tolist() == [
            2.0,
            5.0,
            10.0,
            20.0,
            50.0,
            100.0,
            500.0,
            1000.0,
        ]

    def test_quantiles_grow_with_the_return_period(self):
        result = run(
            "series frequency",
            input_file=str(ANNUAL_MAXIMA),
            value_column="Qmax",
            distribution="gev",
        ).result
        quantiles = result.distributions[0].quantiles
        assert np.all(np.diff(quantiles) > 0)

    def test_a_daily_series_is_reduced_to_annual_maxima_of_hydrological_years(self):
        values, dates = _boundary_series()
        result = run("series frequency", values=values, dates=dates, distribution="gev")
        assert result.result.hydrological_years == [2020, 2021, 2022, 2023]
        # 10.0 on 31 Oct 2020 belongs to HY 2020 and 8.0 on 1 Nov 2020 to HY 2021
        assert result.result.annual_maxima == [10.0, 8.0, 9.0, 5.5]
        assert result.result.n_years == 4

    def test_annual_maxima_are_the_maxima_of_the_hydrological_years(self):
        series = _daily()
        result = run(
            "series frequency",
            input_file=str(DAILY_FLOWS),
            value_column="Q",
            date_column="date",
            distribution="log_normal",
        ).result
        assert result.hydrological_years == [2022, 2023, 2024]
        maxima = []
        for year in (2022, 2023, 2024):
            # a hydrological year runs from 1 November of the year before to 31 October
            within = (series.dates >= np.datetime64(f"{year - 1}-11-01")) & (
                series.dates < np.datetime64(f"{year}-11-01")
            )
            maxima.append(float(series.values[within].max()))
        assert result.annual_maxima == maxima

    def test_short_samples_are_reported_as_notices(self):
        few = run(
            "series frequency", values=[100, 120, 90, 150, 130], distribution="gev"
        )
        assert {n.code for n in few.notices} == {
            "small_sample",
            "ks_test_approximate",
            "ad_critical_values_inflated",  # refits of five values exclude some
        }
        small = next(n for n in few.notices if n.code == "small_sample")
        assert small.level == "warning"
        assert small.details == {"years": 5, "minimum": 10}
        twenty = run(
            "series frequency", values=list(range(100, 120)), distribution="gev"
        )
        assert "small_sample" not in {n.code for n in twenty.notices}
        short = next(n for n in twenty.notices if n.code == "short_record")
        assert short.details == {"years": 20, "minimum": 30}
        assert "KZGW (2017)" in short.message

    def test_a_record_of_30_years_is_not_short(self):
        """KZGW (2017): a flood frequency analysis wants 30 annual maxima or more."""
        short = run(
            "series frequency", values=list(range(100, 129)), distribution="gev"
        )
        assert [n.details for n in short.notices if n.code == "short_record"] == [
            {"years": 29, "minimum": 30}
        ]
        enough = run(
            "series frequency", values=list(range(100, 130)), distribution="gev"
        )
        assert "short_record" not in {n.code for n in enough.notices}

    def test_missing_annual_maxima_are_dropped_with_a_notice(self, tmp_path):
        path = tmp_path / "maxima.csv"
        path.write_text(
            "year,Qmax\n2000,100\n2001,\n2002,150\n2003,120\n2004,130\n",
            encoding="utf-8",
        )
        result = run(
            "series frequency",
            input_file=str(path),
            value_column="Qmax",
            distribution="gev",
        )
        assert result.result.annual_maxima == [100.0, 150.0, 120.0, 130.0]
        assert result.notices[0].code == "missing_values_removed"

    @pytest.mark.parametrize("periods", [[1], [0.5, 10], [0, 10], [10, float("nan")]])
    def test_return_periods_must_exceed_one_year(self, periods):
        with pytest.raises(InvalidParameterError) as caught:
            series_frequency(values=[1.0, 2.0, 3.0, 4.0], return_periods_years=periods)
        assert caught.value.details["option"] == "return_periods_years"

    def test_fewer_than_three_maxima_are_a_calculation_error(self):
        with pytest.raises(CalculationError) as caught:
            series_frequency(values=[10.0, 20.0])
        assert caught.value.code == "calculation_error"
        assert caught.value.details == {"count": 2, "minimum": 3}

    def test_unknown_distribution(self):
        with pytest.raises(InvalidParameterError) as caught:
            series_frequency(values=[1.0, 2.0, 3.0], distribution="gumbel")
        assert caught.value.details["allowed"][0] == "all"

    def test_a_distribution_the_method_cannot_fit_is_left_out_with_a_notice(self):
        left_skewed = [0.5, *[10.0] * 8, 10.5]  # skewness below Weibull's -1.14
        output = run("series frequency", values=left_skewed, fit_method="moments")
        assert output.result.fit_method == "moments"
        fitted = [d.distribution_name for d in output.result.distributions]
        assert fitted == [name for name in fitted if name != "weibull"]
        assert len(fitted) == 3
        left_out = [n for n in output.notices if n.code == "distribution_left_out"]
        assert [n.details["distribution"] for n in left_out] == ["weibull"]
        assert left_out[0].details["reason"] == "out_of_range"
        assert left_out[0].details["fit_method"] == "moments"

    def test_a_method_that_fits_no_distribution_is_a_calculation_error(self):
        with pytest.raises(CalculationError) as caught:
            series_frequency(values=[5.0] * 4, fit_method="l_moments")
        assert caught.value.details["reasons"] == dict.fromkeys(
            ["log_normal", "gev", "pearson3", "weibull"], "constant_values"
        )

    def test_a_single_distribution_the_method_cannot_fit_is_an_error(self):
        with pytest.raises(InvalidParameterError) as caught:
            series_frequency(
                values=[0.5, *[10.0] * 8, 10.5],
                distribution="weibull",
                fit_method="l_moments",
            )
        assert caught.value.details["reason"] == "precondition_failed"
        assert caught.value.details["constraint"] == "l_moments_within_distribution"

    def test_a_fit_without_density_at_a_maximum_has_a_null_aic_and_a_notice(self):
        floods = [95.0, 102.0, 110.0, 118.0, 125.0, 133.0, 140.0, 152.0, 170.0]
        floods += [215.0, 290.0]
        output = run("series frequency", values=floods, fit_method="l_moments")
        distributions = output.result.to_dict()["distributions"]
        assert [d["distribution_name"] for d in distributions][2:] == [
            "pearson3",
            "weibull",
        ]
        assert [d["aic"] for d in distributions][2:] == [None, None]
        outside = [n for n in output.notices if n.code == "outside_support"]
        assert [n.details["distribution"] for n in outside] == ["pearson3", "weibull"]
        assert all(95.0 in n.details["values"] for n in outside)

    def test_unknown_fit_method(self):
        with pytest.raises(InvalidParameterError) as caught:
            series_frequency(values=[1.0, 2.0, 3.0], fit_method="median")
        assert caught.value.details["option"] == "fit_method"

    def test_the_default_fit_method_is_l_moments(self):
        output = run(
            "series frequency", input_file=str(ANNUAL_MAXIMA), value_column="Qmax"
        )
        assert output.result.fit_method == "l_moments"
        assert {d.fit_method for d in output.result.distributions} == {"l_moments"}

    def test_all_fits_each_distribution_by_each_method_ranked_by_aic(self):
        output = run(
            "series frequency",
            input_file=str(ANNUAL_MAXIMA),
            value_column="Qmax",
            fit_method="all",
        )
        result = output.result
        assert result.fit_method == "all"
        pairs = {(d.distribution_name, d.fit_method) for d in result.distributions}
        assert len(result.distributions) == len(pairs) == 16
        assert {method for _, method in pairs} == set(FIT_METHODS)
        aics = [d.aic for d in result.distributions]
        assert aics == sorted(aics)
        assert result.best_distribution == result.distributions[0].distribution_name
        items = result.to_dict()["distributions"]
        assert all(item["fit_method"] in FIT_METHODS for item in items)

    def test_all_with_one_distribution_fits_it_by_each_method(self):
        output = run(
            "series frequency",
            input_file=str(ANNUAL_MAXIMA),
            value_column="Qmax",
            distribution="gev",
            fit_method="all",
        )
        fitted = output.result.distributions
        assert {d.distribution_name for d in fitted} == {"gev"}
        assert sorted(d.fit_method for d in fitted) == sorted(FIT_METHODS)

    def test_all_leaves_out_each_combination_without_parameters(self):
        # skewness below Weibull's -1.14; the likelihood of the GEV and of Pearson III
        # grows without limit as their upper bound reaches the largest value
        left_skewed = [0.5, *[10.0] * 8, 10.5]
        output = run("series frequency", values=left_skewed, fit_method="all")
        fitted = {
            (d.distribution_name, d.fit_method) for d in output.result.distributions
        }
        left_out = [n for n in output.notices if n.code == "distribution_left_out"]
        expected = {
            ("weibull", "moments"): "out_of_range",
            ("weibull", "l_moments"): "out_of_range",
            ("weibull", "least_squares"): "out_of_range",
            ("gev", "mle"): "unbounded_likelihood",
            ("pearson3", "mle"): "unbounded_likelihood",
            # the Weibull likelihood grows with its shape, beyond the 50 searched
            ("weibull", "mle"): "unbounded_likelihood",
            # the least squares of Pearson III lie beyond the skewness of -9
            ("pearson3", "least_squares"): "not_converged",
        }
        assert {
            (n.details["distribution"], n.details["fit_method"]): n.details["reason"]
            for n in left_out
        } == expected
        assert fitted.isdisjoint(expected)

    def test_dates_and_values_must_match(self):
        with pytest.raises(InvalidParameterError) as caught:
            series_frequency(values=[1.0, 2.0, 3.0], dates=["2020-01-01", "2020-01-02"])
        assert caught.value.details["reason"] == "length_mismatch"

    def test_a_calendar_year_series_uses_complete_hydrological_years_only(self):
        """Regression: 1991-2020 gave 31 "years", the last holding Nov-Dec 2020 only.

        The stub years were 1991 (no November-December 1990; maximum 12.0) and 2021
        (November-December 2020; the baseline 5.0 as "annual maximum", far below the
        10-16 of the whole years), and nothing told the user.
        """
        values, dates = _calendar_year_series()
        result = run(
            "series frequency",
            values=values,
            dates=dates,
            distribution="gev",
            fit_method="mle",
        )
        sample = result.result
        years = list(range(1992, 2021))
        assert sample.hydrological_years == years
        assert sample.annual_maxima == [10.0 + year % 7 for year in years]
        assert sample.n_years == 29
        assert sample.incomplete_years == [1991, 2021]
        assert sample.years_with_missing_days == []
        notice = next(n for n in result.notices if n.code == "record_cuts_years")
        assert notice.level == "warning"
        assert notice.details == {
            "years": [1991, 2021],
            "first_date": "1991-01-01",
            "last_date": "2020-12-31",
        }
        direct = FrequencyAnalysis(np.array(sample.annual_maxima)).fit_gev(
            fit_method="mle"
        )
        assert sample.distributions[0].to_dict() == direct.to_dict()

    @pytest.mark.parametrize("how", ["absent date", "nan value"])
    def test_a_year_with_a_missing_day_is_used_and_named_with_its_days(self, how):
        values, dates = _calendar_year_series()
        day = dates.index("2005-04-02")
        if how == "absent date":
            del values[day], dates[day]
        else:
            values[day] = float("nan")
        options = {"values": values, "dates": dates, "distribution": "gev"}
        output = series_frequency(**options)
        assert 2005 in output.result.hydrological_years
        assert output.result.incomplete_years == [1991, 2021]
        document = output.result.to_dict()["years_with_missing_days"]
        assert document == [{"year": 2005, "days_with_data": 364, "days_in_year": 365}]
        notices = {n.code: n.details for n in output.notices}
        assert notices["years_with_missing_days"] == {
            "count": 1,
            "total": 29,
            "years": [2005],
            "days_with_data": [364],
            "fewest_days": 364,
        }
        assert ("missing_values_removed" in notices) == (how == "nan value")

        strict = series_frequency(**options, min_year_days=366)
        assert strict.result.n_years == 28
        assert strict.result.incomplete_years == [1991, 2005, 2021]
        [short] = [n for n in strict.notices if n.code == "short_years_left_out"]
        assert (short.details["minimum"], short.details["years"]) == (366, [2005])

    def test_a_flood_of_a_year_left_out_is_named(self):
        """Neither a cut year's nor a short year's highest flood goes in silence."""
        values, dates = _calendar_year_series()
        values[dates.index("1991-06-01")] = 500.0  # the record begins in January 1991
        at = dates.index("2005-01-01")
        values[at + 100] = 400.0
        for gap in range(at, at + 80):
            values[gap] = float("nan")
        values[dates.index("2010-01-05")] = float("nan")
        output = series_frequency(values=values, dates=dates, distribution="gev")
        assert max(output.result.annual_maxima) < 20.0
        [told] = [n for n in output.notices if n.code == "extreme_left_out"]
        assert told.details == {
            "statistic": "max",
            "years": [1991, 2005],
            "values": [500.0, 400.0],
            "dates": ["1991-06-01", "2005-04-11"],
            "days_with_data": [304, 285],
        }
        assert "maximum" in told.message

        # used, the flood of 2005 is in the sample; the cut year never is
        lower = series_frequency(
            values=values, dates=dates, distribution="gev", min_year_days=280
        )
        assert max(lower.result.annual_maxima) == 400.0
        [told] = [n for n in lower.notices if n.code == "extreme_left_out"]
        assert told.details["years"] == [1991]

    @staticmethod
    def _half_years(**winter_of_2019):
        """Five years; 2019 has no winter maximum and no summer minimum."""
        rows = [
            {
                "year": year,
                "period": part,
                "Q_min": 1.0 + 0.1 * (year % 4),
                "Q_min_start": f"{year}-{month}-10",
                "Q_mean": 5.0,
                "Q_max": 20.0 + 3.0 * (year % 3) + 2.0 * (part == "summer"),
                "Q_max_start": f"{year}-{month}-20",
            }
            for year in range(2016, 2021)
            for part, month in (("winter", "03"), ("summer", "07"))
        ]
        winter, summer = rows[6], rows[7]
        winter.update(Q_max=None, Q_max_start=None, **winter_of_2019)
        summer.update(Q_max=90.0, Q_min=None, Q_min_start=None)
        return rows

    @pytest.mark.parametrize(
        "command", [series_frequency, series_homogeneity, series_seasonality]
    )
    def test_a_year_left_out_for_a_missing_half_is_named_with_its_flood(self, command):
        output = command(half_years=self._half_years())
        told = {n.code: n.details for n in output.notices}
        assert told["years_with_one_half_left_out"] == {
            "count": 1,
            "statistic": "max",
            "years": [2019],
        }
        assert told["extreme_left_out"] == {
            "statistic": "max",
            "years": [2019],
            "values": [90.0],
            "dates": ["2019-07-20"],
            "days_with_data": None,
        }

    def test_the_minimum_of_a_known_half_is_dated_by_the_file_or_by_its_half(self):
        def told(rows):
            output = series_seasonality(half_years=rows, statistic="min")
            return {n.code: n for n in output.notices}

        assert "extreme_left_out" not in told(self._half_years(Q_min=1.05))
        dated = told(self._half_years(Q_min=0.2))["extreme_left_out"]
        assert (dated.details["values"], dated.details["dates"]) == (
            [0.2],
            ["2019-03-10"],
        )
        undated = told(self._half_years(Q_min=0.2, Q_min_start=None))
        assert undated["extreme_left_out"].details["dates"] == ["2018-11-01/2019-04-30"]
        assert "0.2 on 2018-11-01/2019-04-30" in undated["extreme_left_out"].message

    def test_a_milder_extreme_of_a_year_left_out_is_not_named(self):
        values, dates = _calendar_year_series()
        output = series_frequency(values=values, dates=dates)
        assert "extreme_left_out" not in {n.code for n in output.notices}

    def test_without_enough_years_the_error_names_those_left_out(self):
        values, dates = _calendar_year_series(2000, 2001)  # HY 2000 and 2002 are stubs
        with pytest.raises(CalculationError) as caught:
            series_frequency(values=values, dates=dates)
        assert caught.value.details == {
            "count": 1,
            "minimum": 3,
            "min_year_days": 300,
            "incomplete_years": [2000, 2002],
        }
        assert "2002 (61 of 365 days)" in str(caught.value)
        assert caught.value.hint

    def test_annual_maxima_given_directly_have_no_incomplete_years(self):
        result = series_frequency(values=[10.0, 12.0, 11.0, 15.0])
        assert result.result.incomplete_years is None
        assert result.result.hydrological_years is None

    def test_result_is_json(self):
        document = _json_roundtrip(
            run(
                "series frequency",
                input_file=str(ANNUAL_MAXIMA),
                value_column="Qmax",
                distribution="gev",
            )
        )
        assert document["result"]["distributions"][0]["distribution_name"] == "gev"
        assert document["result"]["hydrological_years"] is None
        assert document["result"]["incomplete_years"] is None
        assert document["notices"][0]["code"] == "ks_test_approximate"
        assert "details" not in document["notices"][0]


def _nested(intervals, estimates) -> None:
    """The narrower level's bounds lie inside the wider one's, around the estimates."""
    by_level = sorted(intervals, key=lambda entry: entry.confidence_level)
    for narrow, wide in zip(by_level, by_level[1:], strict=False):
        assert np.all(np.asarray(wide.ci_lower) <= np.asarray(narrow.ci_lower))
        assert np.all(np.asarray(narrow.ci_upper) <= np.asarray(wide.ci_upper))
    for entry in intervals:
        assert np.all(np.asarray(entry.ci_lower) <= np.asarray(estimates))
        assert np.all(np.asarray(estimates) <= np.asarray(entry.ci_upper))


_DAILY_15Y = {
    "input_file": str(DAILY_FLOWS_15Y),
    "value_column": "Q",
    "date_column": "date",
}


class TestConfidenceLevels:
    """``confidence_level`` of the two commands with ``intervals`` (ECO-091)."""

    def test_frequency_gives_each_fit_the_levels_in_the_order_asked(self):
        result = run(
            "series frequency",
            input_file=str(ANNUAL_MAXIMA),
            value_column="Qmax",
            distribution="gev",
            return_periods_years=[10, 100],
            confidence_level=[0.68, 0.95],
        ).result
        (fit,) = result.distributions
        assert [entry.confidence_level for entry in fit.intervals] == [0.68, 0.95]
        assert {entry.ci_method for entry in fit.intervals} == {"parametric_bootstrap"}
        _nested(fit.intervals, fit.quantiles)

    def test_one_level_is_one_interval_and_the_default_is_95_percent(self):
        common = {
            "input_file": str(ANNUAL_MAXIMA),
            "value_column": "Qmax",
            "distribution": "log_normal",
            "fit_method": "mle",
        }
        asked = run("series frequency", **common, confidence_level=0.9).result
        default = run("series frequency", **common).result
        (fit,) = asked.distributions
        assert [(e.confidence_level, e.ci_method) for e in fit.intervals] == [
            (0.9, "delta")
        ]
        (fit,) = default.distributions
        assert [e.confidence_level for e in fit.intervals] == [0.95]

    def test_duration_curve_gives_the_median_annual_curve_its_levels_in_order(self):
        envelope = run(
            "series duration-curve", **_DAILY_15Y, confidence_level=[0.95, 0.5]
        ).to_dict()
        result = envelope["result"]
        percents = result["curve_exceedances_percent"]
        assert len(result["annual_median_values"]) == len(percents)
        assert [e["confidence_level"] for e in result["intervals"]] == [0.95, 0.5]
        for entry in result["intervals"]:
            assert entry["ci_method"] in ("order_statistics", None)
            for bounds in (entry["ci_lower"], entry["ci_upper"]):
                assert bounds is None or len(bounds) == len(percents)

    @pytest.mark.parametrize("name", ["series frequency", "series duration-curve"])
    def test_a_level_given_twice_is_refused_before_the_series_is_read(self, name):
        with pytest.raises(InvalidParameterError) as caught:
            run(
                name,
                input_file="missing.csv",
                value_column="Q",
                date_column="date",
                confidence_level=[0.95, 0.68, 0.95],
            )
        details = caught.value.details
        assert (details["option"], details["reason"]) == (
            "confidence_level",
            "duplicate_level",
        )

    @pytest.mark.parametrize(
        ("value", "reason"),
        [(1.0, "out_of_range"), ([0.9, 0], "out_of_range")],
    )
    def test_the_catalog_refuses_a_level_outside_0_1(self, value, reason):
        with pytest.raises(InvalidParameterError) as caught:
            run("series frequency", **_DAILY_15Y, confidence_level=value)
        assert caught.value.details["reason"] == reason

    @pytest.mark.parametrize(
        ("value", "reason"),
        [
            (1.5, "out_of_range"),
            ([0.9, 0.0], "out_of_range"),
            ([], "empty"),
            ("0.9", "wrong_type"),
        ],
    )
    def test_the_operations_refuse_what_is_no_list_of_levels(self, value, reason):
        """A Python caller passes no catalog: the operation checks the levels."""
        for operation in (
            series_frequency,
            series_duration_curve,
        ):
            with pytest.raises(InvalidParameterError) as caught:
                operation(**_DAILY_15Y, confidence_level=value)
            assert caught.value.details["reason"] == reason, operation


class TestFitErrorClassification:
    """A numerical failure of a fit is a calculation error, a Szkarpawa error is not."""

    def test_a_numerical_failure_is_a_calculation_error(self):
        def failing():
            raise FloatingPointError("overflow")

        with pytest.raises(CalculationError) as caught:
            _fit("the test distribution", failing)
        assert caught.value.code == "calculation_error"
        assert caught.value.details == {"fit": "the test distribution"}

    def test_an_invalid_parameter_error_keeps_its_code(self):
        """It is also a ``ValueError``, which must not read as a numerical failure."""

        def invalid():
            raise InvalidParameterError("bad input", details={"option": "x"})

        with pytest.raises(InvalidParameterError) as caught:
            _fit("the test distribution", invalid)
        assert caught.value.code == "validation_error"
        assert caught.value.details == {"option": "x"}


# --- series: trend --------------------------------------------------------------------


class TestTrend:
    """``series trend``."""

    @pytest.mark.parametrize(
        ("values", "direction"),
        [
            (list(np.arange(1.0, 21.0)), "increasing"),
            (list(np.arange(20.0, 0.0, -1.0)), "decreasing"),
            ([3.0, 1.0, 2.0, 3.0, 1.0, 2.0, 3.0, 1.0, 2.0], "none"),
        ],
    )
    def test_equals_the_library_test(self, values, direction):
        result = run("series trend", values=values, alpha=0.05)
        assert result.result == mann_kendall_test(np.array(values), alpha=0.05)
        assert result.result.trend_direction == direction

    def test_a_monotonic_series_has_the_maximum_s_statistic(self):
        result = run("series trend", values=list(np.arange(1.0, 21.0))).result
        assert result.s_statistic == 20 * 19 / 2
        assert result.trend_detected

    def test_alpha_decides_the_detection(self):
        values = [1.0, 2.0, 1.5, 3.0, 2.5, 4.0, 3.5, 5.0]
        strict = run("series trend", values=values, alpha=0.001).result
        loose = run("series trend", values=values, alpha=0.2).result
        assert strict.p_value == loose.p_value
        assert not strict.trend_detected
        assert loose.trend_detected
        assert loose.significance_level == 0.2

    def test_file_input_of_the_annual_maxima(self):
        result = run("series trend", input_file=str(ANNUAL_MAXIMA), value_column="Qmax")
        assert result.result == mann_kendall_test(_annual_maxima())

    @pytest.mark.parametrize("alpha", [0.0, 1.0, -0.1, 2.0])
    def test_alpha_must_be_inside_zero_one(self, alpha):
        with pytest.raises(InvalidParameterError) as caught:
            series_trend(values=[1.0, 2.0, 3.0], alpha=alpha)
        assert caught.value.details["option"] == "alpha"

    def test_fewer_than_three_values_are_a_calculation_error(self):
        with pytest.raises(CalculationError) as caught:
            series_trend(values=[1.0, 2.0])
        assert caught.value.details == {"count": 2, "minimum": 3}


def _tests_of(result: HomogeneityResult) -> HomogeneityResult:
    """Return the library's tests in a command's result (it adds ``source``...)."""
    names = [item.name for item in dataclasses.fields(HomogeneityResult)]
    return HomogeneityResult(**{name: getattr(result, name) for name in names})


class TestHomogeneity:
    """``series homogeneity``."""

    # A step after five years: Mann-Whitney and K-S reject at 0.05, Pettitt (p 0.066)
    # only at 0.1.
    STEP = [52.0, 48.0, 55.0, 50.0, 47.0, 81.0, 86.0, 79.0, 90.0, 84.0]

    def test_annual_maxima_with_a_year_column_equal_the_library_tests(self):
        output = run(
            "series homogeneity",
            input_file=str(ANNUAL_MAXIMA),
            value_column="Qmax",
            year_column="year",
            split_year=2000,
        )
        years = read_table(ANNUAL_MAXIMA).numbers("year").astype(np.int64)
        assert _tests_of(output.result) == homogeneity_tests(
            _annual_maxima(), years, split_year=2000
        )
        assert output.notices == ()

    def test_a_daily_series_is_tested_by_its_annual_maxima(self):
        values, dates = _calendar_year_series(1991, 2020)
        output = run("series homogeneity", values=values, dates=dates, split_year=2001)
        years = np.arange(1992, 2021)
        assert _tests_of(output.result) == homogeneity_tests(
            10.0 + years % 7, years, split_year=2001
        )
        assert (output.result.split_index, output.result.split_year) == (9, 2001)
        assert [item.code for item in output.notices] == ["record_cuts_years"]
        assert output.result.incomplete_years == [1991, 2021]

    def test_the_tests_that_reject_are_named_in_a_notice(self):
        strict = run("series homogeneity", values=self.STEP, alpha=0.05).notices
        loose = run("series homogeneity", values=self.STEP, alpha=0.1).notices
        assert (strict[0].code, strict[0].details) == (
            "homogeneity_rejected",
            {"tests": ["mann_whitney", "kolmogorov_smirnov"], "alpha": 0.05},
        )
        assert loose[0].details["tests"] == [
            "mann_whitney",
            "kolmogorov_smirnov",
            "pettitt",
        ]

    def test_a_missing_value_leaves_out_its_year(self, tmp_path):
        cells = [*self.STEP[:3], "", *self.STEP[3:]]
        path = tmp_path / "maxima.csv"
        rows = zip(range(2001, 2012), cells, strict=True)
        path.write_text(
            "year,Qmax\n" + "".join(f"{year},{cell}\n" for year, cell in rows),
            encoding="utf-8",
        )
        output = run(
            "series homogeneity",
            input_file=str(path),
            value_column="Qmax",
            year_column="year",
        )
        kept = np.array([2001, 2002, 2003, *range(2005, 2012)])
        assert _tests_of(output.result) == homogeneity_tests(np.array(self.STEP), kept)
        assert output.result.pettitt.change_point_year == 2007
        assert output.notices[0].code == "missing_values_removed"

    @pytest.mark.parametrize(
        ("series", "option"),
        [
            ({"values": STEP}, "value_years"),
            ({"input_file": str(ANNUAL_MAXIMA), "value_column": "Qmax"}, "year_column"),
        ],
    )
    def test_split_year_needs_the_years(self, series, option):
        with pytest.raises(InvalidParameterError) as caught:
            series_homogeneity(**series, split_year=2005)
        assert caught.value.details == {"option": option, "reason": "missing_option"}

    def test_a_split_year_that_leaves_a_part_empty_is_refused(self):
        with pytest.raises(InvalidParameterError) as caught:
            series_homogeneity(
                values=self.STEP, value_years=list(range(2001, 2011)), split_year=2011
            )
        assert (caught.value.details["option"], caught.value.details["reason"]) == (
            "split_year",
            "out_of_range",
        )

    @pytest.mark.parametrize("alpha", [0.0, 1.0])
    def test_alpha_must_be_inside_zero_one(self, alpha):
        with pytest.raises(InvalidParameterError) as caught:
            series_homogeneity(values=self.STEP, alpha=alpha)
        assert caught.value.details["option"] == "alpha"

    def test_fewer_than_three_annual_maxima_are_a_calculation_error(self):
        with pytest.raises(CalculationError) as caught:
            series_homogeneity(values=[1.0, 2.0])
        assert caught.value.details == {"count": 2, "minimum": 3}

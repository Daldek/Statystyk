"""The public library API (Nogat AGI-7.1): the names other tools import.

Hydrolog, Meteorolog and Oceanolog compute with Statystyk's functions on their own
arrays; the 36 names they take are public in ``statystyk.__all__``, imported from
``statystyk`` itself, and each keeps the behaviour below. The modules behind them may
change without notice. That every name imports, that importing the package stays cheap
(AGI-7.3) and that a consumer type-checks is ``test_tool_contract.py``.
"""

from __future__ import annotations

import math
import warnings

import numpy as np
import pytest

import statystyk
from statystyk import (
    MIN_YEAR_DAYS,
    NOTICES,
    AnnualExtremes,
    ConfidenceInterval,
    EmpiricalFrequency,
    FittedParameters,
    FrequencyResult,
    InvalidParameterError,
    LowFlowEmpiricalFrequency,
    UsableYears,
    YearDays,
    YearLeftOut,
    annual_extremes,
    check_bounds,
    compute_non_exceedance_positions,
    compute_plotting_positions,
    confidence_levels,
    exceedance_values,
    fit_l_moments,
    fit_maximum_likelihood,
    gev_quantiles,
    interval_entries,
    intervals_not_computed,
    joint_frequency,
    mean_vector,
    quantile_interval_delta,
    record_cut_years,
    rose,
    sector_indices,
    series_frequency,
    tens_in_sectors,
    threshold_runs,
    usable_years,
)

LIBRARY = {
    # Hydrolog (TOOL for the server its GUI mounts)
    "TOOL",
    "ConfidenceInterval",
    "EmpiricalFrequency",
    "FittedParameters",
    "LowFlowEmpiricalFrequency",
    "compute_non_exceedance_positions",
    "compute_plotting_positions",
    "confidence_levels",
    "exceedance_values",
    "fit_l_moments",
    "fit_maximum_likelihood",
    "gev_quantiles",
    "interval_entries",
    "intervals_not_computed",
    "quantile_interval_delta",
    "threshold_runs",
    "MIN_YEAR_DAYS",
    "AnnualExtremes",
    "UsableYears",
    "YearDays",
    "YearLeftOut",
    "annual_extremes",
    "record_cut_years",
    "usable_years",
    "days_in_hydrological_year",
    # Meteorolog (with threshold_runs)
    "check_bounds",
    "hydrological_year",
    "hydrological_year_start",
    "mean_vector",
    "rose",
    "tens_in_sectors",
    # Oceanolog (with threshold_runs, mean_vector and rose)
    "FrequencyResult",
    "NOTICES",
    "joint_frequency",
    "sector_indices",
    "series_frequency",
}
"""The names Hydrolog, Meteorolog and Oceanolog import (dependency audit, E03)."""

MAXIMA = [10.0, 12.0, 9.0, 15.0, 11.0, 13.0, 20.0, 14.0, 10.5, 16.0]


@pytest.fixture(autouse=True)
def _quiet():
    """The notices of a formula (CMP-3) are not what these tests keep."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        yield


class TestAll:
    def test_the_library_is_public(self):
        assert len(LIBRARY) == 36
        assert set(statystyk.__all__) >= LIBRARY

    def test_tool_is_the_catalog_that_a_server_imports_by_its_ref(self):
        from szkarpawa import Tool, load_tool

        assert isinstance(statystyk.TOOL, Tool)
        assert statystyk.TOOL.name == "statystyk"
        assert load_tool(statystyk.TOOL.ref) is statystyk.TOOL

    def test_dir_lists_the_public_names(self):
        assert set(statystyk.__all__) <= set(dir(statystyk))

    def test_an_unknown_name_is_an_attribute_error(self):
        with pytest.raises(AttributeError):
            statystyk.no_such_name  # type: ignore[attr-defined]  # noqa: B018


class TestFrequency:
    def test_plotting_positions_sort_descending_with_weibull(self):
        frequency = compute_plotting_positions([3.0, 1.0, 2.0])

        assert isinstance(frequency, EmpiricalFrequency)
        assert frequency.to_dict() == {
            "values_sorted": [3.0, 2.0, 1.0],
            "exceedance_prob": [0.25, 0.5, 0.75],
            "return_periods": [4.0, 2.0, pytest.approx(4 / 3)],
        }

    def test_non_exceedance_positions_sort_ascending(self):
        frequency = compute_non_exceedance_positions([3.0, 1.0, 2.0])

        assert isinstance(frequency, LowFlowEmpiricalFrequency)
        assert frequency.values_ascending.tolist() == [1.0, 2.0, 3.0]
        assert frequency.non_exceedance_probabilities.tolist() == [0.25, 0.5, 0.75]

    def test_gev_quantiles_with_zero_shape_are_gumbel(self):
        quantiles = gev_quantiles(0.0, 10.0, 2.0, [2.0, 100.0])

        expected = [10.0 - 2.0 * math.log(-math.log(1.0 - 1.0 / t)) for t in (2, 100)]
        assert quantiles.tolist() == pytest.approx(expected, rel=1e-12)

    def test_fit_maximum_likelihood_gives_named_parameters(self):
        fitted = fit_maximum_likelihood(MAXIMA, "gev")

        assert isinstance(fitted, FittedParameters)
        assert fitted._fields == ("shape", "loc", "scale")
        assert fitted.scale > 0
        assert min(MAXIMA) < fitted.loc < max(MAXIMA)

    def test_fit_l_moments_gives_the_moments_of_the_sample(self):
        """The mean of the fitted GEV (SciPy's sign of the shape) is the sample's."""
        fitted = fit_l_moments(MAXIMA, "gev")

        assert isinstance(fitted, FittedParameters)
        shape, loc, scale = fitted
        mean = loc + scale * (1 - math.gamma(1 + shape)) / shape
        assert mean == pytest.approx(sum(MAXIMA) / len(MAXIMA))

    def test_series_frequency_of_annual_maxima(self):
        output = series_frequency(
            values=MAXIMA, distribution="gev", return_periods_years=[2.0, 100.0]
        )

        result = output.result
        assert isinstance(result, FrequencyResult)
        assert result.n_years == len(MAXIMA)
        assert result.best_distribution == "gev"
        assert result.distributions[0].distribution_name == "gev"
        assert isinstance(result.empirical, EmpiricalFrequency)

    def test_series_frequency_takes_its_former_names_and_warns(self):
        with pytest.warns(DeprecationWarning, match="return_periods_years"):
            former = series_frequency(
                values=MAXIMA, distribution="gev", return_periods=[2.0, 100.0]
            )
        current = series_frequency(
            values=MAXIMA, distribution="gev", return_periods_years=[2.0, 100.0]
        )
        assert former.result.to_dict() == current.result.to_dict()


class TestYears:
    def test_the_years_that_count_and_their_extremes(self):
        days = np.arange(np.datetime64("2019-11-01"), np.datetime64("2022-02-01"))
        flows = np.ones(days.size)
        flows[[100, 400, 800]] = [7.0, 5.0, 9.0]
        flows[450:460] = np.nan
        extremes = annual_extremes(flows, days, "max")

        assert MIN_YEAR_DAYS == 300
        assert isinstance(extremes, AnnualExtremes)
        assert (extremes.years.tolist(), extremes.values.tolist()) == (
            [2020, 2021],
            [7.0, 5.0],
        )
        assert extremes.with_missing_days == (YearDays(2021, 355, 365),)
        assert extremes.left_out == (
            YearLeftOut(2022, 92, 365, cut=True, value=9.0, date="2022-01-09"),
        )
        assert record_cut_years(days) == [2022]
        years = usable_years(days)
        assert isinstance(years, UsableYears)
        assert years.used.tolist() == [True, True, False]


class TestIntervals:
    def test_confidence_levels_are_a_tuple(self):
        assert confidence_levels(0.9) == (0.9,)
        assert confidence_levels([0.9, 0.95]) == (0.9, 0.95)

    def test_a_level_outside_zero_and_one_is_refused_by_its_option(self):
        with pytest.raises(InvalidParameterError) as caught:
            confidence_levels(1.5, option="level")

        assert caught.value.details["option"] == "level"

    def test_interval_entries_one_per_level(self):
        entries = interval_entries(
            [0.9], "delta", np.array([[1.0, 2.0]]), np.array([[3.0, 4.0]])
        )

        assert [e.to_dict() for e in entries] == [
            {
                "confidence_level": 0.9,
                "ci_method": "delta",
                "ci_lower": [1.0, 2.0],
                "ci_upper": [3.0, 4.0],
                "ci_samples": None,
            }
        ]

    def test_intervals_not_computed_have_no_bounds(self):
        (entry,) = intervals_not_computed([0.9])

        assert isinstance(entry, ConfidenceInterval)
        assert entry.confidence_level == 0.9
        assert entry.ci_method is None
        assert entry.ci_lower is None
        assert entry.ci_upper is None

    def test_the_delta_interval_holds_the_quantile(self):
        fitted = fit_maximum_likelihood(MAXIMA, "gev")
        periods = [2.0, 100.0]

        delta = quantile_interval_delta(
            MAXIMA, "gev", *fitted, periods, [0.9], "discharge", "maxima"
        )

        quantiles = gev_quantiles(*fitted, periods)
        assert delta.lower.shape == delta.upper.shape == (1, 2)
        assert np.all(delta.lower[0] < quantiles)
        assert np.all(quantiles < delta.upper[0])


class TestDurationAndEvents:
    def test_exceedance_values_of_a_duration_curve(self):
        values = exceedance_values(np.arange(1.0, 11.0), [10.0, 50.0, 90.0])

        assert values.tolist() == pytest.approx([9.9, 5.5, 1.1])

    def test_threshold_runs_merge_gaps_shorter_than_the_limit(self):
        beyond = np.array([True, True, False, True, True])

        starts, ends = threshold_runs(beyond, max_gap_days=2)

        assert (starts.tolist(), ends.tolist()) == ([0], [4])

    def test_threshold_runs_drop_runs_shorter_than_the_minimum(self):
        beyond = np.array([True, True, False, False, True, True, True])

        starts, ends = threshold_runs(beyond, min_duration_days=3)

        assert (starts.tolist(), ends.tolist()) == ([4], [6])


class TestDirections:
    def test_mean_vector_of_two_unit_directions(self):
        vector = mean_vector([0.0, 90.0], [1.0, 1.0])

        assert vector.resultant_direction == pytest.approx(45.0)
        assert vector.resultant_magnitude == pytest.approx(math.sqrt(0.5))
        assert vector.count == 2

    def test_sector_indices_put_north_in_sector_zero(self):
        directions = np.array([0.0, 90.0, 180.0, 270.0, 359.0, 44.0, 46.0])

        assert sector_indices(directions, 4).tolist() == [0, 1, 2, 3, 0, 0, 1]

    def test_tens_in_sectors_tells_of_an_uneven_rose(self):
        tens = np.array([10.0, 90.0, np.nan, 360.0])

        assert tens_in_sectors(tens, 16) == (3, 2)
        assert tens_in_sectors(tens, 12) is None
        assert tens_in_sectors(np.array([10.0, 95.0]), 16) is None

    def test_rose_counts_by_sector_and_class(self):
        table = rose(
            [0.0, 90.0, 95.0], [1.0, 3.0, 5.0], sectors=4, bounds=[0.0, 2.0, 4.0]
        )

        assert table.counts == [[1, 0, 0], [0, 1, 1], [0, 0, 0], [0, 0, 0]]
        assert table.prevailing_direction == 90.0

    def test_joint_frequency_counts_pairs_by_classes(self):
        table = joint_frequency(
            [0.5, 1.5, 1.6],
            [10.0, 20.0, 20.0],
            x_bounds=[0.0, 1.0, 2.0],
            y_bounds=[0.0, 15.0, 25.0],
        )

        assert table.counts == [[1, 0, 0], [0, 2, 0], [0, 0, 0]]
        assert table.total == 3

    def test_check_bounds_returns_increasing_floats(self):
        assert check_bounds("bounds", [0, 1, 2]).tolist() == [0.0, 1.0, 2.0]

    def test_check_bounds_refuses_bounds_that_do_not_increase(self):
        with pytest.raises(InvalidParameterError) as caught:
            check_bounds("bounds", [2, 1])

        assert caught.value.details["option"] == "bounds"


def test_notices_extend_the_framework_registry():
    """Oceanolog extends Szkarpawa's registry with Statystyk's own notices."""
    from szkarpawa import FRAMEWORK_NOTICES

    assert set(FRAMEWORK_NOTICES.keys()) <= set(NOTICES.keys())
    assert {"small_sample", "interval_not_computed"} <= set(NOTICES.keys())

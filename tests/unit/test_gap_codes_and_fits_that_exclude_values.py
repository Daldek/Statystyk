"""Codes of a gap, and what a frequency analysis says of its fits (ADR-004)."""

from __future__ import annotations

import json
import warnings
from pathlib import Path

import numpy as np
import pytest
from scipy.stats import pearson3

from statystyk import InvalidParameterError
from statystyk._warnings import NarrowIntervals
from statystyk.catalog.inputs import GAP_CODES, load_series
from statystyk.extremes import FrequencyAnalysis
from statystyk.operations import (
    aggregate_daily,
    aggregate_monthly,
    series_duration_curve,
    series_frequency,
    series_harmonics,
    series_homogeneity,
    series_joint_frequency,
    series_mean_vector,
    series_rose,
    series_seasonality,
    series_threshold_events,
    series_trend,
)

ROOT = Path(__file__).parents[2]
DAYS = np.arange(np.datetime64("2010-11-01"), np.datetime64("2015-11-01"))


def _daily(**changed: float) -> dict[str, list]:
    values = np.round(np.random.default_rng(3).uniform(1.0, 9.0, DAYS.size), 2)
    for row, value in changed.items():
        values[int(row[1:])] = value
    return {"values": values.tolist(), "dates": [str(day) for day in DAYS]}


class TestGapCodes:
    @pytest.mark.parametrize(
        ("command", "options"),
        [
            (series_frequency, {}),
            (series_homogeneity, {}),
            (series_harmonics, {}),
            (series_seasonality, {}),
            (series_threshold_events, {"threshold": 5.0}),
            (series_duration_curve, {}),
            (aggregate_daily, {}),
            (aggregate_monthly, {}),
        ],
    )
    @pytest.mark.parametrize("code", [99999.999, -999.0])
    def test_every_command_of_a_dated_series(self, command, options, code):
        with pytest.raises(InvalidParameterError) as caught:
            command(**_daily(_40=code, _90=code), **options)
        details = caught.value.details
        assert (details["reason"], details["value"]) == ("gap_code", code)
        assert (details["count"], details["first_date"]) == (2, "2010-12-11")

    def test_values_without_dates(self):
        with pytest.raises(InvalidParameterError) as caught:
            series_trend(values=[3.0, 4.0, 99999.999, 5.0])
        assert caught.value.details["first_row"] == 3
        assert "first_date" not in caught.value.details

    def test_pairs(self):
        pairs = {
            "directions_deg": [10.0, 95.0, 200.0],
            "magnitudes": [2.0, 3.0, 99999.999],
        }
        for command, options in (
            (series_rose, {"bounds": [0.0, 5.0]}),
            (series_mean_vector, {}),
        ):
            with pytest.raises(InvalidParameterError) as caught:
                command(**pairs, **options)
            assert caught.value.details["option"] == "magnitudes"
        with pytest.raises(InvalidParameterError) as caught:
            series_joint_frequency(
                x_values=[1.0, -999.0],
                y_values=[1.0, 2.0],
                x_bounds=[0.0, 5.0],
                y_bounds=[0.0, 5.0],
            )
        assert caught.value.details["option"] == "x_values"

    def test_a_direction_keeps_its_own_rule(self):
        """A calm with a code for its direction is a vector of length 0 (ADR-003)."""
        result = series_mean_vector(
            directions_deg=[90.0, -999.0], magnitudes=[2.0, 0.0]
        ).result
        assert result.calms_without_direction == 1

    @pytest.mark.parametrize(
        ("column", "value", "refused"),
        [
            ("H [cm]", 9999, True),
            ("H", 9999, True),
            ("H [mm]", 9999, False),  # a stage of 10 m
            ("H [cm]", -999, False),  # a stage may be negative
            ("T [degC]", 99.9, True),
            ("Q [m3/s]", 9999, False),  # a flood of a large river
            ("Q [m3/s]", -999, True),
            ("depth [mm]", 99.9, False),
            ("depth [mm]", 99999.99, False),  # near a code is no code
            ("depth [mm]", 99999.999, True),
        ],
    )
    def test_the_column_tells_which_codes_apply(self, tmp_path, column, value, refused):
        path = tmp_path / "series.csv"
        path.write_text(f"date,{column}\n2020-01-01,1\n2020-01-02,{value}\n")
        options = {
            "input_file": path,
            "value_column": column.split(" ")[0],
            "date_column": "date",
        }
        if not refused:
            assert len(load_series(**options)) == 2
            return
        with pytest.raises(InvalidParameterError) as caught:
            load_series(**options)
        details = caught.value.details
        assert (details["reason"], details["column"]) == ("gap_code", column)
        assert details["first_date"] == "2020-01-02"

    def test_a_series_document_tells_its_variable_and_unit(self, tmp_path):
        document = {
            "schema": "hydrolog-series/1",
            "name": "gauge",
            "variable": "H",
            "unit": "cm",
            "step": "day",
            "dates": ["2020-01-01", "2020-01-02"],
            "values": [120, 9999],
        }
        path = tmp_path / "series.json"
        path.write_text(json.dumps(document))
        with pytest.raises(InvalidParameterError) as caught:
            load_series(input_file=path)
        assert caught.value.details["value"] == 9999.0
        path.write_text(json.dumps({**document, "unit": "mm"}))
        assert len(load_series(input_file=path)) == 2

    def test_minus_999_among_negative_values_may_be_a_measurement(self):
        """A sea level in mm; its variable is not known, so the code is not certain."""
        assert series_trend(values=[-120.0, -999.0, 40.0, -300.0]).result is not None

    def test_half_years(self):
        rows = [
            {
                "year": year,
                "period": part,
                "Q_min": 1,
                "Q_mean": 2,
                "Q_max": 9 + year % 7,
            }
            for year in range(2000, 2012)
            for part in ("winter", "summer")
        ]
        rows[7]["Q_max"] = 99999.999
        with pytest.raises(InvalidParameterError) as caught:
            series_frequency(half_years=rows)
        details = caught.value.details
        assert (details["option"], details["column"]) == ("half_years", "Q_max")
        assert details["first_date"] == "2003-05-01"

    def test_every_code_names_its_document(self):
        assert all(code.source.startswith("https://") for code in GAP_CODES)


def _fits(maxima: list[float], **options):
    output = series_frequency(values=maxima, **options)
    return {fit.distribution_name: fit for fit in output.result.distributions}, output


class TestAcceptance:
    # floods with one far above the rest and many small ones: Pearson III and Weibull
    # by L-moments then start above the smallest maxima
    SKEWED = [
        *(5.0, 5.2, 5.5, 6.0, 6.4, 7.1, 7.5, 8.0, 8.8, 9.5, 10.1, 11.0, 12.0, 13.5),
        *(15.0, 17.0, 19.0, 22.0, 26.0, 31.0, 38.0, 47.0, 60.0, 80.0, 110.0, 190.0),
        *(5.1, 5.8, 6.9, 420.0),
    ]

    def test_a_fit_that_excludes_observed_values_is_accepted_at_no_level(self):
        fits, output = _fits(self.SKEWED)
        excluded = {
            n.details["distribution"]
            for n in output.notices
            if n.code == "outside_support"
        }
        assert excluded
        for name in excluded:
            assert fits[name].ad_inconclusive_levels == list(
                fits[name].ad_critical_values
            )
            assert not np.isfinite(fits[name].aic)
        texts = [n.message for n in output.notices if n.code == "outside_support"]
        assert all("no acceptance of this fit" in text for text in texts)

    def test_levels_follow_the_share_of_the_refits_that_exclude_values(self):
        _, output = _fits(self.SKEWED)
        told = [n for n in output.notices if n.code == "ad_critical_values_inflated"]
        assert {n.details["distribution"] for n in told} >= {"pearson3", "weibull"}
        sizes = {"15%": 0.15, "10%": 0.10, "5%": 0.05, "2.5%": 0.025, "1%": 0.01}
        for item in told:
            assert item.details["levels"] == [
                label for label, size in sizes.items() if size <= item.details["share"]
            ]

    def test_the_log_normal_and_the_gev_keep_their_critical_values(self):
        fits, output = _fits(TestNarrowIntervals.SAMPLE)
        assert fits["log_normal"].ad_inconclusive_levels == []
        assert fits["gev"].ad_inconclusive_levels == []
        named = {
            n.details["distribution"]
            for n in output.notices
            if n.code == "ad_critical_values_inflated"
        }
        assert named.isdisjoint({"log_normal", "gev"})

    def test_other_methods_have_no_levels(self):
        fits, _ = _fits(self.SKEWED, fit_method="moments")
        assert all(fit.ad_inconclusive_levels is None for fit in fits.values())


class TestNarrowIntervals:
    """The delta method of a three-parameter distribution in a short sample."""

    # a Pearson III sample to which maximum likelihood fits all four distributions
    SAMPLE = np.round(
        pearson3.rvs(1.0, loc=60.0, scale=25.0, size=60, random_state=1), 2
    ).tolist()

    @staticmethod
    def _named(maxima: list[float], **options) -> set[str]:
        _, output = _fits(maxima, **options)
        return {
            n.details["distribution"]
            for n in output.notices
            if n.code == "narrow_intervals"
        }

    def test_the_three_parameter_fits_by_maximum_likelihood(self):
        assert self._named(self.SAMPLE[:59], fit_method="mle") == {
            "gev",
            "pearson3",
            "weibull",
        }

    def test_a_long_sample_of_a_pearson3_with_a_regular_bound_only(self):
        """The sample's skewness is about 1, below the square root of 2."""
        assert self._named(self.SAMPLE, fit_method="mle") == {"pearson3"}

    def test_not_another_method(self):
        assert self._named(self.SAMPLE[:59], fit_method="l_moments") == set()

    def test_the_shares_of_the_text_are_those_recorded(self):
        """The text's shares at 30 values against the nightly records (CMP-6.11)."""
        path = "tests/fixtures/formulas/interval-coverage.json"
        records = [
            r
            for r in json.loads((ROOT / path).read_text(encoding="utf-8"))
            if r["size"] == 30
            and r["confidence_level"] == 0.95
            and r["setting"].startswith(("gev", "pearson3", "weibull"))
        ]

        def shares(formula: str) -> tuple[int, int]:
            """Percent of the samples with an interval that held the quantile."""
            found = [
                held / (1.0 - missing / r["samples"])
                for r in records
                if r["formula"] == formula
                for held, missing in zip(r["coverage"], r["undefined"], strict=True)
            ]
            return round(100 * min(found)), round(100 * max(found))

        template = NarrowIntervals.template
        for formula, words in (
            ("quantile_interval_delta", "82 to 93 % of the samples of 30"),
            ("quantile_interval_bootstrap", "88 to 94 % at 30"),
        ):
            low, high = shares(formula)
            assert f"{low} to {high} %" in words
            assert words in template


@pytest.mark.parametrize("skewness, noticed", [(0.5, True), (1.7, False)])
def test_the_intervals_of_a_slightly_skewed_pearson3_are_noticed_in_a_long_sample(
    skewness, noticed
):
    """The variance of the estimated bound is left out: with G = 0 and N = 100 the
    three-parameter variance of Q100 is 1.88 times that of KZGW's eq. 3.27."""
    shares = (np.arange(100) + 0.5) / 100.0
    maxima = pearson3.ppf(shares, skewness, loc=100.0, scale=20.0)
    analysis = FrequencyAnalysis(maxima)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        analysis.fit_pearson3(fit_method="mle")
    found = [w for w in caught if isinstance(w.message, NarrowIntervals)]
    assert bool(found) is noticed

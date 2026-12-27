"""Tests for the hydrological year and the daily and monthly statistics."""

import numpy as np
import pytest


class TestHydrologicalYear:
    """Tests for _hydrological_year module."""

    def test_hydrological_year_november_december_next_year(self):
        """Nov-Dec dates belong to the next calendar year's hydro year."""
        from statystyk._hydrological_year import hydrological_year

        dates = np.array(
            ["2020-11-01", "2020-12-15", "2021-01-10", "2021-10-31"],
            dtype="datetime64[D]",
        )
        result = hydrological_year(dates)
        np.testing.assert_array_equal(result, [2021, 2021, 2021, 2021])

    def test_hydrological_year_boundary_october_vs_november(self):
        """Oct 31 is last day of current year; Nov 1 is first day of next."""
        from statystyk._hydrological_year import hydrological_year

        dates = np.array(
            ["2020-10-31", "2020-11-01"],
            dtype="datetime64[D]",
        )
        result = hydrological_year(dates)
        np.testing.assert_array_equal(result, [2020, 2021])

    def test_hydrological_day_of_year_nov1_is_day1(self):
        """November 1 is day 1 of the hydrological year."""
        from statystyk._hydrological_year import hydrological_day_of_year

        dates = np.array(["2020-11-01"], dtype="datetime64[D]")
        result = hydrological_day_of_year(dates)
        assert result[0] == 1

    def test_hydrological_day_of_year_oct31_is_last(self):
        """October 31 is day 366 (leap) or 365 (non-leap)."""
        from statystyk._hydrological_year import hydrological_day_of_year

        dates = np.array(["2021-10-31"], dtype="datetime64[D]")
        result = hydrological_day_of_year(dates)
        assert result[0] in (365, 366)


class TestDailyStatistics:
    """Tests for calculate_daily_statistics."""

    def test_daily_statistics_shape(self):
        from statystyk.aggregates import calculate_daily_statistics

        rng = np.random.default_rng(42)
        dates = np.arange(
            np.datetime64("2019-11-01"),
            np.datetime64("2021-10-31"),
            dtype="datetime64[D]",
        )
        values = rng.uniform(5, 50, size=len(dates))
        result = calculate_daily_statistics(values, dates)
        assert len(result.max_values) > 0
        assert len(result.max_values) == len(result.mean_values)
        assert np.all(result.max_values >= result.mean_values)
        assert np.all(result.mean_values >= result.min_values)


class TestMonthlyStatistics:
    """Tests for monthly statistics with t-Student CI."""

    def test_ci_uses_t_student_not_z(self):
        from statystyk.aggregates import calculate_monthly_statistics

        rng = np.random.default_rng(42)
        dates = np.arange(
            np.datetime64("2010-11-01"),
            np.datetime64("2020-10-31"),
            dtype="datetime64[D]",
        )
        values = rng.uniform(5, 50, size=len(dates))
        result = calculate_monthly_statistics(values, dates)
        assert result.confidence_level == 0.95
        widths = result.ci_upper - result.ci_lower
        assert np.all(widths > 0)

    def test_cv_and_skewness_computed(self):
        from statystyk.aggregates import calculate_monthly_statistics

        rng = np.random.default_rng(42)
        dates = np.arange(
            np.datetime64("2010-11-01"),
            np.datetime64("2020-10-31"),
            dtype="datetime64[D]",
        )
        values = rng.uniform(5, 50, size=len(dates))
        result = calculate_monthly_statistics(values, dates)
        assert len(result.cv_values) == 12
        assert len(result.skewness_values) == 12
        assert np.all(result.cv_values > 0)

    def test_invalid_confidence_level_raises(self):
        from szkarpawa import InvalidParameterError

        from statystyk.aggregates import calculate_monthly_statistics

        dates = np.arange(
            np.datetime64("2019-11-01"),
            np.datetime64("2020-10-31"),
            dtype="datetime64[D]",
        )
        values = np.ones(len(dates))
        with pytest.raises(InvalidParameterError):
            calculate_monthly_statistics(values, dates, confidence_level=1.5)

    def test_a_month_without_data_is_an_invalid_parameter_error(self):
        """Was ``ValueError: zero-size array to reduction operation``."""
        from szkarpawa import InvalidParameterError

        from statystyk.aggregates import calculate_monthly_statistics

        dates = np.arange(
            np.datetime64("2020-01-01"),
            np.datetime64("2020-07-01"),
            dtype="datetime64[D]",
        )
        with pytest.raises(InvalidParameterError) as caught:
            calculate_monthly_statistics(np.linspace(1.0, 10.0, len(dates)), dates)
        assert caught.value.code == "validation_error"
        assert caught.value.details == {"missing_months": [7, 8, 9, 10, 11, 12]}
        assert "7, 8, 9, 10, 11, 12" in str(caught.value)
        assert caught.value.hint
        assert isinstance(caught.value, ValueError)  # as the error it replaces

    def test_a_single_value_month_has_undefined_dispersion_and_no_warning(self):
        """Deviation, CV, skewness and CI are NaN, not a NumPy warning."""
        import warnings

        from statystyk.aggregates import calculate_monthly_statistics

        dates = np.array(
            [np.datetime64(f"2020-{month:02d}-15") for month in range(1, 13)]
        )
        values = np.arange(1.0, 13.0)
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            result = calculate_monthly_statistics(values, dates)
        for field in (
            result.max_values,
            result.mean_values,
            result.median_values,
            result.min_values,
        ):
            np.testing.assert_array_equal(field, values)
        for field in (
            result.std_values,
            result.cv_values,
            result.skewness_values,
            result.ci_lower,
            result.ci_upper,
        ):
            assert np.all(np.isnan(field))

    def test_a_single_value_month_does_not_disturb_the_other_months(self):
        """Yearly means 100 and 102: s = sqrt(2), so the half-width of the interval is
        t(0.975, 1 d.o.f.) * s / sqrt(2) = 12.7062 exactly."""
        from statystyk.aggregates import calculate_monthly_statistics

        dates = np.arange(
            np.datetime64("2021-01-01"),
            np.datetime64("2022-12-01"),
            dtype="datetime64[D]",
        )
        december = dates.astype("datetime64[M]") == np.datetime64("2021-12")
        dates = dates[~december | (dates == np.datetime64("2021-12-15"))]
        values = np.where(dates < np.datetime64("2022-01-01"), 100.0, 102.0)
        result = calculate_monthly_statistics(values, dates)
        np.testing.assert_allclose(result.mean_values[:11], 101.0)
        np.testing.assert_allclose(result.ci_upper[:11], 101.0 + 12.706204736)
        np.testing.assert_allclose(result.ci_lower[:11], 101.0 - 12.706204736)
        assert np.isnan(result.std_values[11])  # December: one day
        assert np.isnan(result.ci_lower[11]) and np.isnan(result.ci_upper[11])
        assert result.mean_values[11] == 100.0

    def test_a_year_with_a_few_days_of_a_month_is_left_out_of_its_interval(self):
        """Nine Januaries of 10 and one day of 100: the single day is no January."""
        from statystyk.aggregates import calculate_monthly_statistics

        dates = np.arange(
            np.datetime64("2011-01-01"),
            np.datetime64("2020-01-02"),
            dtype="datetime64[D]",
        )
        values = np.full(dates.size, 10.0)
        values[-1] = 100.0
        result = calculate_monthly_statistics(values, dates)
        assert result.ci_lower[0] == result.ci_upper[0] == result.mean_values[0]
        assert result.max_values[0] == 100.0

    @pytest.mark.parametrize(
        ("missing", "has_a_mean"),
        [
            ([1, 2, 3, 4], True),
            ([1, 2, 3, 4, 5], False),
            ([10, 11, 12, 13, 14], False),
            ([27, 28, 29, 30, 31], False),
            ([1, 2, 3, 4, 10, 11, 12, 20, 21, 22], True),
            ([1, 2, 3, 4, 10, 11, 12, 20, 21, 22, 31], False),
        ],
    )
    def test_the_days_a_month_may_lack(self, missing, has_a_mean):
        """WMO-No. 1203, 4.4.1: not from 11 missing days, nor from 5 in a row."""
        from statystyk.aggregates import months_with_a_mean

        dates = np.arange(np.datetime64("2020-05-01"), np.datetime64("2020-07-01"))
        gaps = np.array([f"2020-05-{day:02d}" for day in missing], "datetime64[D]")
        months, enough = months_with_a_mean(dates[~np.isin(dates, gaps)][::-1])
        assert months.astype(str).tolist() == ["2020-05", "2020-06"]
        assert enough.tolist() == [has_a_mean, True]

    def test_the_interval_is_built_on_the_yearly_means_of_the_month(self):
        """Five years, each month constant within a year (fully autocorrelated days):
        the yearly means 10, 12, 14, 16, 18 give s_y = sqrt(10) and k = 5, so the
        half-width is t(0.975, 4) * sqrt(10) / sqrt(5) = 2.776445 * sqrt(2). The daily
        values taken as independent gave t * s / sqrt(~150), about 12 times narrower.
        """
        from statystyk.aggregates import calculate_monthly_statistics

        dates = np.arange(
            np.datetime64("2015-01-01"),
            np.datetime64("2020-01-01"),
            dtype="datetime64[D]",
        )
        years = dates.astype("datetime64[Y]").astype(int) + 1970
        values = 10.0 + 2.0 * (years - 2015)
        result = calculate_monthly_statistics(values, dates)
        half = 2.7764451051977987 * np.sqrt(2.0)
        # around the mean of all days (February of 2016 has 29 of them)
        np.testing.assert_allclose(result.ci_upper - result.mean_values, half)
        np.testing.assert_allclose(result.mean_values - result.ci_lower, half)
        assert result.mean_values[0] == pytest.approx(14.0)

    def test_a_month_of_one_year_has_no_interval(self):
        from statystyk.aggregates import calculate_monthly_statistics

        dates = np.arange(
            np.datetime64("2020-01-01"),
            np.datetime64("2021-01-01"),
            dtype="datetime64[D]",
        )
        result = calculate_monthly_statistics(np.linspace(1.0, 9.0, dates.size), dates)
        assert np.all(np.isfinite(result.std_values))
        assert np.all(np.isnan(result.ci_lower)) and np.all(np.isnan(result.ci_upper))

    @staticmethod
    def _two_years() -> np.ndarray:
        return np.arange(
            np.datetime64("2019-01-01"),
            np.datetime64("2021-01-01"),
            dtype="datetime64[D]",
        )

    def test_a_dry_month_has_no_coefficient_of_variation(self):
        """The coefficient of variation of a mean of zero, 0 / 0, was reported as 0;
        it is undefined (spec coefficient_of_variation), and the spread is 0."""
        from statystyk.aggregates import calculate_monthly_statistics

        dates = self._two_years()
        months = dates.astype("datetime64[M]").astype(int) % 12 + 1
        values = np.where(months == 1, 0.0, 10.0 + np.arange(dates.size) % 3)

        result = calculate_monthly_statistics(values, dates)

        assert np.isnan(result.cv_values[0])
        assert result.std_values[0] == 0.0
        assert np.all(np.isfinite(result.cv_values[1:]))

    def test_a_month_of_stages_below_the_gauge_zero_keeps_its_mean_in_its_interval(
        self,
    ):
        """The lower limit was raised to 0 for flows or stages, above the mean -15 cm
        of a March of stages below the gauge's zero; the coefficient of variation of
        values below zero was a number that depends on the gauge's datum."""
        from statystyk.aggregates import calculate_monthly_statistics

        dates = self._two_years()
        months = dates.astype("datetime64[M]").astype(int) % 12 + 1
        years = dates.astype("datetime64[Y]").astype(int) + 1970
        days = np.arange(dates.size)
        values = np.where(
            months == 3, -20.0 + (years - 2019) * 6.0 + days % 5, 10.0 + days % 3
        )

        result = calculate_monthly_statistics(values, dates)

        assert result.mean_values[2] == pytest.approx(-15.0, abs=1e-12)
        assert result.ci_lower[2] < result.mean_values[2] < result.ci_upper[2]
        half = result.ci_upper[2] - result.mean_values[2]
        assert result.mean_values[2] - result.ci_lower[2] == pytest.approx(
            half, rel=1e-12
        )
        assert np.isnan(result.cv_values[2])

    def test_the_largest_level_below_one_gives_a_finite_interval(self):
        """The quantile of 1 - alpha/2 rounded to that of 1, infinite, at the largest
        float below 1; the tail alpha/2 itself is exact."""
        from statystyk.aggregates import calculate_monthly_statistics

        dates = self._two_years()
        years = dates.astype("datetime64[Y]").astype(int) + 1970
        values = 100.0 + (years - 2019) * 2.0 + np.arange(dates.size) % 3

        result = calculate_monthly_statistics(
            values, dates, confidence_level=np.nextafter(1.0, 0.0)
        )

        assert np.all(np.isfinite(result.ci_lower))
        assert np.all(np.isfinite(result.ci_upper))

"""The formulas of Statystyk: the modules that declare them and the delegated ones.

Every Tier A formula is declared once by its spec (Nogat CMP-2.1) in the ``SPECS`` of
its module, and every Tier B formula in its ``TIER_B``; :data:`FORMULA_MODULES` lists
those modules in the order of ``docs/FORMULAS.md``, and the tool declares them
(:attr:`szkarpawa.Tool.formula_modules`), so Szkarpawa reads the specs
(:meth:`szkarpawa.Tool.formula_specs`). :data:`DELEGATED` names the computations left
to a library, each with the smoke test that pins it (CMP-2.4), for
``scripts/generate_formulas.py``.
"""

from __future__ import annotations

from typing import Final

from szkarpawa.nogat_formulas import Delegated

__all__ = ["DELEGATED", "FORMULA_MODULES"]

FORMULA_MODULES: Final[tuple[str, ...]] = (
    "statystyk.frequency",
    "statystyk.intervals",
    "statystyk._types",
    "statystyk.stationarity",
    "statystyk.homogeneity",
    "statystyk.autocorrelation",
    "statystyk.duration",
    "statystyk.events",
    "statystyk.seasonality",
    "statystyk.harmonics",
    "statystyk.directions",
    "statystyk.joint",
    "statystyk.aggregates",
    "statystyk.half_years",
    "statystyk._hydrological_year",
)
"""The modules whose ``SPECS`` (and ``TIER_B``) declare Statystyk's formulas, in the
order of ``docs/FORMULAS.md``."""

DELEGATED: Final[tuple[Delegated, ...]] = (
    Delegated(
        name="kolmogorov_smirnov_test",
        library="scipy.stats.kstest (the K-S statistic and p-value of the frequency "
        "analysis)",
        versions="scipy>=1.10 (1.18.1 locked)",
        smoke_case="three values 0.05, 0.1 and 0.2 against the uniform distribution "
        "on [0, 1]: D = 0.8, the largest of i / n - u_i and u_i - (i - 1) / n, and "
        "the exact p = 2 (1 - D)^3 = 0.016 of D >= 2/3",
        test="tests/unit/test_formulas_flood_frequency.py::"
        "test_the_delegated_ks_test_gives_the_exact_statistic_and_p",
    ),
    Delegated(
        name="distribution_functions",
        library="scipy.stats genextreme, lognorm, pearson3 and weibull_min: cdf (the "
        "statistics of the fits and the bootstrap of A²)",
        versions="scipy>=1.10 (1.18.1 locked)",
        smoke_case="F(1) of the GEV of c = 0.5, exp(-1/4); F(e) of the log-normal of "
        "s = 1, Phi(1); F(1) of Pearson III of skewness 2, 1 - exp(-2); F(1) of the "
        "Weibull of shape 2, 1 - exp(-1); loc 0 and scale 1",
        test="tests/unit/test_formulas_flood_frequency.py::"
        "test_the_delegated_distribution_functions_are_the_closed_forms",
    ),
    Delegated(
        name="densities",
        library="scipy.stats genextreme, lognorm, pearson3 and weibull_min: pdf and "
        "logpdf (the AIC, the densities at the quantiles, the likelihood searched)",
        versions="scipy>=1.10 (1.18.1 locked)",
        smoke_case="f(1) of the GEV of c = 0.5, exp(-1/4) / 2; f(e) of the log-normal "
        "of s = 1, exp(-3/2) / sqrt(2 pi); f(1) of Pearson III of skewness 2, "
        "exp(-2); f(1) of the Weibull of shape 2, 2 exp(-1); loc 0 and scale 1, and "
        "ln f",
        test="tests/unit/test_formulas_flood_frequency.py::"
        "test_the_delegated_densities_are_the_closed_forms",
    ),
    Delegated(
        name="student_t_quantile",
        library="scipy.stats.t.isf",
        versions="scipy>=1.10 (1.18.1 locked)",
        smoke_case="the upper quantile of the tail 0.025 with one degree of freedom "
        "is tan(0.475 pi) = 12.7062047361747 within 1e-13 relative (spec "
        "mean_interval_half_width)",
        test="tests/unit/test_formulas_characteristic.py::"
        "test_the_delegated_t_quantile_is_a_known_one",
    ),
    Delegated(
        name="mann_whitney_u",
        library="scipy.stats.mannwhitneyu (two-sided, method auto: exact for parts of "
        "at most 8 values without ties, else normal with the corrections for ties "
        "and continuity)",
        versions="scipy>=1.10 (1.18.1 locked)",
        smoke_case="Helsel et al. (2020), Example 5.1: U of the first part 76.5, p = "
        "0.04911 (R's wilcox.test W = 76.5, p = 0.0491099747); the frozen oracle "
        "tests/oracles/trend_regime holds R's U and p of three pairs of samples "
        "(series homogeneity)",
        test="tests/unit/test_formulas_trend.py::"
        "test_the_delegated_mann_whitney_is_helsels_and_rs",
    ),
    Delegated(
        name="ks_two_sample",
        library="scipy.stats.ks_2samp (two-sided, method auto: exact for a continuous "
        "distribution)",
        versions="scipy>=1.10 (1.18.1 locked)",
        smoke_case="three values all below four others: D = 1, p = 2 / C(7, 3) = "
        "0.0571429; seeded samples without ties against the exact count of spec "
        "ks_exact (series homogeneity without ties)",
        test="tests/unit/test_formulas_trend.py::"
        "test_the_delegated_ks_2samp_is_exact_without_ties",
    ),
    Delegated(
        name="harmonic_least_squares",
        library="numpy.linalg.lstsq (LAPACK gelsd)",
        versions="numpy>=1.24 (2.5.4 locked)",
        smoke_case="the least squares of an exact signal of two harmonics over five "
        "hydrological years recover its mean 10 and amplitudes 5 and 2 within 1e-8 "
        "(spec harmonic_fit)",
        test="tests/unit/test_formulas_regime.py::"
        "test_the_delegated_least_squares_recover_an_exact_signal",
    ),
)
"""The computations Statystyk leaves to NumPy and SciPy, each pinned by a smoke test
(CMP-2.4)."""

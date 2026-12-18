"""Maximum likelihood of the frequency analysis (the fix of 2026-11-18, Nogat CMP-9.2).

``fit_method="mle"`` of :class:`FrequencyAnalysis` (GEV, Pearson III, Weibull)
searches the maximum of the likelihood on the standardised sample from the L-moments'
estimate, over the shapes short of the limit where the density is infinite at a bound
(Smith 1985). Up to 0.8.1 it called scipy's ``fit``, which starts from the scale 1 and
stopped far from the maximum on samples of hundreds of m³/s (Hydrolog's sample
FLOODS11: Q100 2.5e12 m³/s). The evidence (Nogat CMP-6): the frozen R oracle of
``tests/oracles`` (evd, extRemes, ismev, lmomco), the comparison's cases (Coles' Port
Pirie, FLOODS11), SciPy's sign of the GEV shape (CMP-6.3), the preconditions, and
seeded samples of 30 fits against an independent search (Powell's method on the raw
values). Each tolerance gives its reason.
"""

import csv
import warnings
from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray
from scipy.optimize import minimize
from scipy.stats import genextreme, norm, pearson3, weibull_min
from szkarpawa.exceptions import CalculationError, InvalidParameterError

from statystyk import run_command
from statystyk.extremes import FrequencyAnalysis

ORACLES = Path(__file__).resolve().parents[1] / "oracles"
RETURN_PERIODS = np.array([2.0, 5.0, 10.0, 20.0, 50.0, 100.0, 500.0, 1000.0])
_SCIPY = {"gev": genextreme, "pearson3": pearson3, "weibull": weibull_min}


def _oracle(name: str) -> list[dict[str, str]]:
    """Rows of a frozen-oracle CSV of tests/oracles, without its comment header."""
    with (ORACLES / name).open(encoding="utf-8") as stream:
        return list(csv.DictReader(row for row in stream if not row.startswith("#")))


def _samples() -> dict[str, NDArray[np.float64]]:
    values: dict[str, list[float]] = {}
    for row in _oracle("frequency_ml_samples.csv"):
        values.setdefault(row["dataset"], []).append(float(row["value"]))
    return {dataset: np.array(sample) for dataset, sample in values.items()}


SAMPLES = _samples()
R_FITS = _oracle("frequency_ml_r.csv")


def _r_parameters(row: dict[str, str]) -> tuple[float, float, float]:
    """Scipy's ``(shape, loc, scale)`` of a row of frequency_ml_r.csv.

    A GEV row holds Coles' xi, which is scipy's -c
    (:func:`test_scipy_gev_shape_is_minus_coles_xi`); the Pearson III and Weibull rows
    are written in scipy's parameters.
    """
    shape = float(row["shape"])
    if row["distribution"] == "gev":
        shape = -shape
    return shape, float(row["loc"]), float(row["scale"])


def _log_likelihood(distribution, sample, shape, loc, scale) -> float:
    return float(
        np.sum(_SCIPY[distribution].logpdf(sample, shape, loc=loc, scale=scale))
    )


def _fit(distribution, sample, return_periods=RETURN_PERIODS):
    """The maximum-likelihood fit of ``distribution`` and its log-likelihood."""
    with warnings.catch_warnings():
        # small_sample, short_record, ks_test_approximate
        warnings.simplefilter("ignore")
        analysis = FrequencyAnalysis(sample, return_periods)
        result = getattr(analysis, f"fit_{distribution}")(fit_method="mle")
    shape = result.parameters.get("shape", result.parameters.get("skew"))
    loc, scale = result.parameters["loc"], result.parameters["scale"]
    return result, _log_likelihood(distribution, sample, shape, loc, scale)


def _coles_gev_cdf(z, mu, sigma, xi):
    """Coles (2001, eq. 3.2): G(z) = exp{-[1 + xi (z - mu) / sigma]^(-1/xi)}, xi ≠ 0."""
    return np.exp(-np.power(1.0 + xi * (z - mu) / sigma, -1.0 / xi))


@pytest.mark.parametrize("xi", [-0.43, -0.05, 0.05, 0.43])
def test_scipy_gev_shape_is_minus_coles_xi(xi):
    """Scipy's ``genextreme`` with c = -xi is the GEV of Coles and of R (CMP-6.3).

    evd, extRemes and ismev (and the oracle CSV) give Coles' xi, Hydrolog's ``shape``
    is scipy's c: every comparison below turns one into the other by this sign.
    """
    mu, sigma = 120.0, 26.7
    z = mu + sigma * np.linspace(-2.0, 2.0, 9)  # inside the support for |xi| < 0.5
    # one function written in two forms: equal to rounding
    np.testing.assert_allclose(
        genextreme.cdf(z, -xi, loc=mu, scale=sigma),
        _coles_gev_cdf(z, mu, sigma, xi),
        rtol=1e-12,
        atol=0.0,
    )


# --- the frozen R oracle (tests/oracles) ----------------------------------------------

_GEV_DATASETS = sorted(
    {row["dataset"] for row in R_FITS if row["distribution"] == "gev"}
)


def _regular(row: dict[str, str]) -> bool:
    """Whether lmomco's shape lies short of the limit where the likelihood is unbounded.

    Pearson III with |skewness| < 2 and Weibull with a shape above 1 (Smith 1985).
    """
    shape = _r_parameters(row)[0]
    return abs(shape) < 2.0 if row["distribution"] == "pearson3" else shape > 1.0


_LMOMCO = [row for row in R_FITS if row["source"] == "lmomco::mle2par"]
_LMOMCO_REGULAR = [
    pytest.param(row, id=f"{row['dataset']}-{row['distribution']}")
    for row in _LMOMCO
    if _regular(row)
]
_LMOMCO_SINGULAR = [
    pytest.param(row, id=f"{row['dataset']}-{row['distribution']}")
    for row in _LMOMCO
    if not _regular(row)
]


@pytest.mark.parametrize("dataset", _GEV_DATASETS)
def test_gev_reaches_the_maximum_of_three_r_packages(dataset):
    """No R implementation finds a more likely GEV, and the quantiles agree.

    The log-likelihood may fall short of the best of evd, extRemes and ismev by 1e-6
    (it lies above it on every sample, by up to 2.5e-6). The likelihood is flat along
    a ridge: on floods11 the three, within 3e-5 of one another, differ by up to 1.2 %
    in the quantiles, so those agree with the most likely R fit within 0.5 %
    (Hydrolog's differ by 0.17 % at most, at T = 1000 on floods11).
    """
    sample = SAMPLES[dataset]
    rows = [r for r in R_FITS if r["dataset"] == dataset and r["distribution"] == "gev"]
    best = max(rows, key=lambda row: float(row["loglik"]))
    shape, loc, scale = _r_parameters(best)

    result, log_likelihood = _fit("gev", sample)

    assert log_likelihood >= float(best["loglik"]) - 1e-6
    np.testing.assert_allclose(
        result.quantiles,
        genextreme.isf(1.0 / RETURN_PERIODS, shape, loc=loc, scale=scale),
        rtol=5e-3,
        atol=0.0,
    )


@pytest.mark.parametrize("row", _LMOMCO_REGULAR)
def test_pearson3_and_weibull_reach_the_maximum_of_lmomco(row):
    """Where lmomco's maximum is regular, Hydrolog's is at least as likely.

    Tolerances as for the GEV: 1e-6 of log-likelihood (Hydrolog's lies above
    lmomco's on every sample, by up to 1.2e-5) and 0.5 % of the quantiles (Hydrolog's
    differ by 0.05 % at most).
    """
    sample = SAMPLES[row["dataset"]]
    shape, loc, scale = _r_parameters(row)

    result, log_likelihood = _fit(row["distribution"], sample)

    assert log_likelihood >= float(row["loglik"]) - 1e-6
    np.testing.assert_allclose(
        result.quantiles,
        _SCIPY[row["distribution"]].isf(
            1.0 / RETURN_PERIODS, shape, loc=loc, scale=scale
        ),
        rtol=5e-3,
        atol=0.0,
    )


@pytest.mark.parametrize("row", _LMOMCO_SINGULAR)
def test_a_singular_maximum_of_lmomco_is_refused(row):
    """lmomco stops at the singularity, where the likelihood grows without limit.

    Its Pearson III of skewness 2.62 (floods11) and 2.50 (gev_c-0.1_n30) and its
    Weibull of shape 0.87 (floods11) put the lower bound at the smallest value, where
    their density is infinite (scipy's log-likelihood of that Weibull is infinite,
    lmomco reports 658): there is no maximum to report.
    """
    sample = SAMPLES[row["dataset"]]

    with pytest.raises(InvalidParameterError) as caught:
        _fit(row["distribution"], sample)

    assert caught.value.code == "validation_error"
    assert caught.value.details["reason"] == "precondition_failed"
    assert caught.value.details["constraint"] == "likelihood_has_a_maximum"
    assert caught.value.details["fit_method"] == "mle"


# --- the comparison's cases -----------------------------------------------------------


def test_port_pirie_is_coles_fit():
    """Coles (2001, sect. 3.4.1): the annual maximum sea levels at Port Pirie [m].

    Coles prints (mu, sigma, xi) = (3.87, 0.198, -0.050) and a log-likelihood of 4.34;
    the OpenTURNS 1.28 example of the same fit prints mu 3.875, sigma 0.198, xi -0.050,
    the log-likelihood 4.339056652316124 and the 10- and 100-year return levels 4.29617
    and 4.68814 m (case COLES-PORTPIRIE-GEV-ML). Tolerances: half a unit of the last
    printed digit of the parameters (CMP-6.1); 1e-5 of log-likelihood and 2e-4 of the
    return levels, the agreement of two independent optimisers on this optimum.
    """
    result, log_likelihood = _fit("gev", SAMPLES["portpirie"], np.array([10.0, 100.0]))

    parameters = result.parameters
    assert parameters["shape"] > 0.0  # c = -xi: an upper bound, a light tail
    assert -parameters["shape"] == pytest.approx(-0.050, abs=5e-4)
    assert parameters["loc"] == pytest.approx(3.875, abs=5e-4)
    assert parameters["scale"] == pytest.approx(0.198, abs=5e-4)
    assert log_likelihood == pytest.approx(4.339056652316124, abs=1e-5)
    np.testing.assert_allclose(result.quantiles, [4.29617, 4.68814], rtol=2e-4, atol=0)


def test_floods11_gev_is_the_maximum_of_r():
    """Hydrolog's own sample of 11 annual maxima [m3/s] (case FLOODS11-GEV-ML-FAILURE).

    Up to 0.8.1 scipy's ``fit`` stopped at c = -6.26 with the log-likelihood -61.547 and
    Q100 = 2.5e12, Q1000 = 4.7e18 m³/s. evd, extRemes and ismev agree on xi 0.428,
    loc 120.2, scale 26.7 and the log-likelihood -56.13304, and extRemes gives the
    quantiles below (printed to 0.001). Tolerances: 1e-5 of log-likelihood (its printed
    precision), 1 % of parameters and quantiles (the three R fits differ by up to 1.2 %
    at T = 1000). Pearson III and Weibull have no maximum here and are left out of the
    ranking, which they led with AIC 102.3 and 107.8 at their singularity.
    """
    sample = SAMPLES["floods11"]

    result, log_likelihood = _fit("gev", sample)

    parameters = result.parameters
    assert log_likelihood == pytest.approx(-56.13304, abs=1e-5)
    assert -parameters["shape"] == pytest.approx(0.428, rel=1e-2)
    assert parameters["loc"] == pytest.approx(120.2, rel=1e-2)
    assert parameters["scale"] == pytest.approx(26.7, rel=1e-2)
    extremes = [130.835, 176.449, 221.394, 280.422, 389.502, 505.015, 949.825, 1258.095]
    np.testing.assert_allclose(result.quantiles, extremes, rtol=1e-2, atol=0)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        ranked = FrequencyAnalysis(sample).fit_all(fit_method="mle")
    assert list(ranked) == ["gev", "log_normal"]


# --- preconditions ------------------------------------------------------------------


@pytest.mark.parametrize(
    ("distribution", "count", "minimum"),
    [("gev", 3, 4), ("pearson3", 3, 4), ("weibull", 3, 4), ("log_normal", 2, 3)],
)
def test_maximum_likelihood_needs_more_values_than_parameters(
    distribution, count, minimum
):
    """Up to 0.8.1 three maxima [95, 150, 290] gave a GEV with Q100 = 1.7e21 m³/s."""
    with pytest.raises(InvalidParameterError) as caught:
        _fit(distribution, np.array([95.0, 150.0, 290.0])[:count])

    details = caught.value.details
    assert (details["reason"], details["constraint"]) == (
        "precondition_failed",
        "enough_values",
    )
    assert (details["distribution"], details["fit_method"]) == (distribution, "mle")
    assert f">= {minimum}" in details["text"]


@pytest.mark.parametrize("distribution", ["log_normal", "gev", "pearson3", "weibull"])
def test_maximum_likelihood_needs_values_not_all_equal(distribution):
    """Up to 0.8.1 [100] * 4 gave a GEV of scale 1e-24 and a Weibull Q100 of 7e30."""
    with pytest.raises(InvalidParameterError) as caught:
        _fit(distribution, np.full(4, 100.0))

    assert caught.value.details["constraint"] == "values_not_all_equal"


def test_the_log_normal_by_maximum_likelihood_needs_values_above_zero():
    with pytest.raises(InvalidParameterError) as caught:
        _fit("log_normal", np.array([0.0, 95.0, 150.0, 290.0]))

    assert caught.value.details["constraint"] == "positive_values"


def test_series_frequency_fits_what_three_maxima_allow():
    """Three maxima fit the two-parameter log-normal only; the others are named."""
    output = run_command(
        "series frequency",
        values=[95.0, 150.0, 290.0],
        fit_method="mle",
        return_periods=[100],
    ).to_dict()

    result = output["result"]
    assert [d["distribution_name"] for d in result["distributions"]] == ["log_normal"]
    assert result["best_distribution"] == "log_normal"
    # the closed form, to rounding: exp(mean of ln x + z(0.99) · sd of ln x, divisor n)
    logs = np.log([95.0, 150.0, 290.0])
    q100 = np.exp(logs.mean() + norm.ppf(0.99) * logs.std())
    assert result["distributions"][0]["quantiles"] == [pytest.approx(q100, rel=1e-9)]
    left_out = {
        notice["details"]["distribution"]: notice["details"]["reason"]
        for notice in output["notices"]
        if notice["code"] == "distribution_left_out"
    }
    assert left_out == dict.fromkeys(("gev", "pearson3", "weibull"), "too_few_values")


def test_series_frequency_refuses_constant_maxima_by_maximum_likelihood():
    with pytest.raises(CalculationError) as caught:
        run_command("series frequency", values=[100.0] * 4, fit_method="mle")

    assert caught.value.details == {
        "fit_method": "mle",
        "reasons": dict.fromkeys(
            ("log_normal", "gev", "pearson3", "weibull"), "constant_values"
        ),
    }


@pytest.mark.parametrize("bad", [np.nan, np.inf, -np.inf])
def test_a_value_that_is_not_finite_is_refused(bad):
    """Infinity gave a NaN L-skewness or a raw scipy error up to 0.8.1."""
    values = np.array([95.0, 102.0, bad, 118.0, 125.0])

    with pytest.raises(InvalidParameterError) as flood:
        FrequencyAnalysis(values)

    assert flood.value.details == {"option": "annual_maxima", "reason": "not_finite"}


# --- seeded samples against an independent search -----------------------------------

# Powell's method on the raw values: another algorithm, another parametrisation and
# another start than Hydrolog's Nelder-Mead on the standardised sample.
_POWELL = {"xtol": 1e-8, "ftol": 1e-10, "maxiter": 50_000, "maxfev": 100_000}


def _powell_gev(sample: NDArray[np.float64]) -> tuple[float, float]:
    """``(c, log-likelihood)`` of the GEV's maximum likelihood by Powell's method.

    From the L-moments' estimate with its shape held below 0.9 and its location moved
    so that the sample lies 5 % of its standard deviation inside the bound; the shape
    stays below 1, beyond which the likelihood is unbounded.
    """
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        start = FrequencyAnalysis(sample).fit_gev(fit_method="l_moments")
    c, loc, scale = (start.parameters[key] for key in ("shape", "loc", "scale"))
    c = min(c, 0.9)
    margin = 0.05 * float(np.std(sample))
    if c > 0.0:  # upper bound loc + scale / c
        loc = max(loc, float(sample.max()) + margin - scale / c)
    elif c < 0.0:  # lower bound loc + scale / c
        loc = min(loc, float(sample.min()) - margin - scale / c)

    def minus_log_likelihood(point: NDArray[np.float64]) -> float:
        if point[0] >= 1.0:
            return 1e300
        with np.errstate(all="ignore"):
            value = -_log_likelihood(
                "gev", sample, point[0], point[1], np.exp(point[2])
            )
        return value if np.isfinite(value) else 1e300

    found = minimize(
        minus_log_likelihood,
        np.array([c, loc, np.log(scale)]),
        method="Powell",
        options=_POWELL,
    )
    return float(found.x[0]), -float(found.fun)


@pytest.mark.slow
def test_seeded_gev_samples_reach_the_maximum_of_an_independent_search():
    """30 samples of 30 GEV maxima (c -0.1, loc 1000, scale 400 m³/s).

    Of such samples scipy's ``fit`` stopped short of the maximum in 72 of 100 (Q100 up
    to 1.2e19 m³/s). Every one now fits, at least as likely as Powell's maximum
    (tolerance 1e-6 of log-likelihood; the gaps are below 1e-12).
    """
    rng = np.random.default_rng(20261118)
    short = []
    for draw in range(30):
        sample = genextreme.rvs(
            -0.1, loc=1000.0, scale=400.0, size=30, random_state=rng
        )
        _, log_likelihood = _fit("gev", sample)
        _, powell = _powell_gev(sample)
        if log_likelihood < powell - 1e-6:
            short.append((draw, powell - log_likelihood))
    assert short == []

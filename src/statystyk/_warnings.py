"""Warnings of Statystyk's statistics, with a stable code and structured details.

The statistics report a non-fatal observation (a short sample, an interval not
computed...) with ``warnings.warn`` of a subclass of
:class:`szkarpawa.SzkarpawaWarning`. Each observation has a subclass whose name is its
code in CamelCase (:class:`SmallSample` has the code ``small_sample``), and an instance
is made from its details, the values that its English message holds::

    warnings.warn(SmallSample(years=6, minimum=10), stacklevel=2)

Inside an operation :func:`szkarpawa.capture_warnings` turns a captured warning into a
notice with its code, message and details; the registry
:data:`statystyk.catalog.notices.NOTICES` lists every code with its level, template and
detail keys. The framework's own warnings (``outside_applicability``, ``deprecated``...)
are Szkarpawa's.

The module is a leaf: it imports only Szkarpawa's base and the standard library.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, ClassVar, Final

from szkarpawa import SzkarpawaWarning, render

__all__ = [
    "STATYSTYK_WARNINGS",
    "AdCriticalValuesInflated",
    "DistributionLeftOut",
    "IncompleteYears",
    "IntervalNotComputed",
    "KsTestApproximate",
    "NarrowIntervals",
    "OutsideSupport",
    "ShortRecord",
    "SmallSample",
]


class SmallSample(SzkarpawaWarning):
    """A frequency analysis sample has fewer years than its estimates need.

    Details: ``years`` in the sample and the ``minimum`` number of years.
    """

    template = (
        "Only {years} year(s) in the sample, fewer than {minimum}: the frequency "
        "estimates may be unreliable."
    )
    keys = ("years", "minimum")


class ShortRecord(SzkarpawaWarning):
    """A flood frequency sample is shorter than KZGW (2017) requires.

    Details: ``years`` in the sample and the ``minimum`` number of years.
    """

    template = (
        "KZGW (2017) requires at least {minimum} years of data for flood frequency "
        "analysis; the sample has {years}."
    )
    keys = ("years", "minimum")


class KsTestApproximate(SzkarpawaWarning):
    """The Kolmogorov-Smirnov test of a fitted distribution is approximate.

    The parameters are estimated from the same data, so the critical values do not
    apply. No details.
    """

    template = (
        "Kolmogorov-Smirnov test critical values are invalid when parameters are "
        "estimated from the same data. Use AIC for model selection. A² above a "
        "critical value of its fit (L-moments fits only) speaks against the fit; A² "
        "below one speaks for it only at the levels that ad_inconclusive_levels does "
        "not name, which for Pearson III and Weibull are often none."
    )
    keys = ()


class DistributionLeftOut(SzkarpawaWarning):
    """A fit method gives no parameters of a distribution, which is left out.

    Details: the ``distribution``, the ``fit_method``, the ``reason`` (the
    ``details.reason`` of the fit's error) and the ``cause``, that error's message.
    """

    template = "{cause}; the distribution is left out."
    keys = ("distribution", "fit_method", "reason", "cause")


class OutsideSupport(SzkarpawaWarning):
    """Annual maxima have no density under a fitted distribution.

    Details: the ``distribution``, the ``fit_method`` that fitted it and the annual
    maxima (``values``) outside its support; its log-likelihood is -inf, so its AIC is
    infinite (null in JSON). A distribution under which an observed value cannot occur
    is not the values' distribution, whatever its K-S or A² says.
    """

    template = (
        "The {distribution} distribution fitted by {fit_method} gives no density to "
        "the annual maxima {values}: under it they could not have occurred. Its AIC is "
        "undefined (null) and it ranks last; a K-S or an A² below a critical value is "
        "no acceptance of this fit."
    )
    keys = ("distribution", "fit_method", "values")


class AdCriticalValuesInflated(SzkarpawaWarning):
    """The critical values of A² cannot accept a fit at some levels.

    They come from samples drawn from the fitted distribution and fitted again. Where a
    refit gives no density to a value of its own sample, that sample's A² holds the
    constant that stands for ln 0 (``cdf_clip`` of the spec ``anderson_darling``) and
    raises the critical values: at the levels up to the share of such samples they
    measure the constant, not the fit. Details: the ``distribution``, the ``share`` of
    those samples and the ``levels`` it reaches.
    """

    template = (
        "The {distribution} distribution fitted again to samples drawn from it gives "
        "no density to some of their values in {share:.0%} of the samples, which "
        "raises the critical values of A² at the levels {levels}: an A² below them "
        "does not show that the fit is good. Compare the fits by AIC and against the "
        "plotting positions."
    )
    keys = ("distribution", "share", "levels")


class IntervalNotComputed(SzkarpawaWarning):
    """An interval of an estimate, or one bound of it, is not computed (null).

    The entries of ``intervals`` (ECO-091) whose method, bounds and samples are null,
    or the bounds a discharge or a precipitation cannot take. Details: the ``reason``,
    the ``confidence_levels`` it concerns, the ``distribution`` and ``fit_method`` of
    the fit (``None`` for the median annual flow-duration curve), the
    ``return_periods`` [years] whose bound is null (``below_physical_range`` only, else
    ``None``), and for ``too_few_complete_years`` the ``complete_years`` of the series
    and the ``required_years`` of each level (else ``None``). The reasons:

    - ``fit_method``: the method of moments and least squares have no interval;
    - ``bootstrap_failures``: fewer bootstrap samples of an L-moments fit could be
      refitted than the spec ``quantile_interval_bootstrap`` needs;
    - ``nonregular_fit``: a maximum-likelihood GEV whose likelihood is not regular
      (spec ``quantile_interval_delta``);
    - ``too_few_complete_years``: the median annual flow-duration curve has fewer
      complete hydrological years than its order statistics need at the level;
    - ``below_physical_range``: a bound of a discharge or a precipitation below 0.
    """

    template = (
        "The interval at confidence level(s) {confidence_levels} is not computed "
        "(null): {reason}."
    )
    keys = (
        "reason",
        "confidence_levels",
        "distribution",
        "fit_method",
        "return_periods",
        "complete_years",
        "required_years",
    )
    _texts: ClassVar[Mapping[str, str]] = {
        "fit_method": (
            "The {distribution} distribution fitted by {fit_method} has no "
            "confidence interval (an L-moments fit has the parametric bootstrap, a "
            "maximum-likelihood fit the delta method): its intervals at confidence "
            "level(s) {confidence_levels} are null."
        ),
        "bootstrap_failures": (
            "Too few bootstrap samples of the {distribution} distribution fitted by "
            "{fit_method} could be refitted: its intervals at confidence level(s) "
            "{confidence_levels} are not computed (null)."
        ),
        "nonregular_fit": (
            "The likelihood of the {distribution} distribution fitted by {fit_method} "
            "is not regular at its estimate (a GEV shape xi of -0.5 or less, scipy's "
            "c of 0.5 or more, or an observed information that is not positive "
            "definite): its intervals at confidence level(s) {confidence_levels} are "
            "not computed (null)."
        ),
        "too_few_complete_years": (
            "The median annual flow-duration curve has {complete_years} complete "
            "hydrological year(s); its interval at confidence level(s) "
            "{confidence_levels} needs {required_years}: not computed (null)."
        ),
        "below_physical_range": (
            "Bounds of the {distribution} distribution fitted by {fit_method} at the "
            "return periods {return_periods} and confidence level(s) "
            "{confidence_levels} lie below 0, which a discharge or a precipitation "
            "never takes: they are left out (null)."
        ),
    }

    @classmethod
    def message_of(cls, details: Mapping[str, Any]) -> str:
        """Return the message worded for its ``reason``, else the template."""
        text = cls._texts.get(str(details["reason"]))
        return render(cls.template if text is None else text, details)


class NarrowIntervals(SzkarpawaWarning):
    """The maximum-likelihood intervals of a short sample are narrower than they say.

    The delta method takes the estimator as normal with its asymptotic variance, which
    a three-parameter distribution (GEV, Pearson III, Weibull) is far from in a short
    sample. The shares in the text are simulated (ADR-004): among the samples whose
    interval could be computed, the lowest and the highest over the three distributions
    and the return periods of 2 to 1000 years. Details: the ``distribution``, the
    ``years`` in the sample and the ``minimum`` number of years without this warning.
    """

    template = (
        "The intervals of the {distribution} distribution fitted by mle are too narrow "
        "for {years} values, fewer than {minimum}, most for long return periods: in "
        "simulated samples the 0.95 interval held the true quantile in 82 to 93 % of "
        "the samples of 30 values and in 68 to 93 % of those of 15. The bootstrap "
        "intervals of l_moments held it in 88 to 94 % at 30 values."
    )
    keys = ("distribution", "years", "minimum")


class IncompleteYears(SzkarpawaWarning):
    """Hydrological years with a day without a value were skipped.

    Details: ``skipped`` and ``total`` years, the skipped ``years`` and, for each of
    them, ``days_with_data`` and ``days_in_year`` (lists in the order of ``years``).
    """

    template = (
        "Skipped {skipped} of {total} hydrological year(s) that are incomplete (a "
        "value is needed for every day of the year): {years}"
    )
    keys = ("skipped", "total", "years", "days_with_data", "days_in_year")


STATYSTYK_WARNINGS: Final[tuple[type[SzkarpawaWarning], ...]] = (
    SmallSample,
    ShortRecord,
    KsTestApproximate,
    DistributionLeftOut,
    OutsideSupport,
    AdCriticalValuesInflated,
    IntervalNotComputed,
    NarrowIntervals,
    IncompleteYears,
)
"""Every warning of Statystyk's statistics, in the order of the registry of notices."""

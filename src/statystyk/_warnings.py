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
    "DistributionLeftOut",
    "IncompleteYears",
    "IntervalNotComputed",
    "KsTestApproximate",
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
        "estimated from the same data. Use AIC, or A² against the critical values "
        "of its fit (L-moments fits only), for model selection."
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
    infinite (null in JSON).
    """

    template = (
        "The {distribution} distribution fitted by {fit_method} gives no density to "
        "the annual maxima {values}: its AIC is undefined (null) and it ranks last."
    )
    keys = ("distribution", "fit_method", "values")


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
    IntervalNotComputed,
    IncompleteYears,
)
"""Every warning of Statystyk's statistics, in the order of the registry of notices."""

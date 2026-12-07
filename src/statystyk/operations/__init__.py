"""Operation layer: one public function per catalog command.

Every command of the catalog (:data:`statystyk.tool.TOOL`) calls exactly one function
of this package (``Command.function`` = ``"statystyk.operations.<name>"``). The
functions are the Python surface for Retman's handlers, so each one is

* public and documented (NumPy docstring, English),
* fully type-hinted, keyword-only, with ``Literal`` for choices,
* taking JSON-friendly inputs (numbers, strings, lists, paths as ``str``) whose names
  equal the catalog options,
* returning a :class:`~szkarpawa.OperationOutput` with its notices.

Operations compose the classes and functions of the statistics modules; they contain
no new statistics. Series are loaded with :mod:`statystyk.catalog.inputs`.

Layout: one module per command group, named like its group module of
:mod:`statystyk.catalog` (``operations/series.py`` implements
``catalog/series.py``). Operation functions are named ``<group>_<command>``
(``series_trend``); they are re-exported here, so
``function="statystyk.operations.<name>"`` resolves to this package, and listed in
``__all__``.
"""

from __future__ import annotations

from statystyk.operations.aggregate import aggregate_daily, aggregate_monthly
from statystyk.operations.series import (
    DEFAULT_RETURN_PERIODS,
    FrequencyResult,
    HomogeneityAnalysis,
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

__all__ = [
    "DEFAULT_RETURN_PERIODS",
    "FrequencyResult",
    "HomogeneityAnalysis",
    "aggregate_daily",
    "aggregate_monthly",
    "series_duration_curve",
    "series_frequency",
    "series_harmonics",
    "series_homogeneity",
    "series_joint_frequency",
    "series_mean_vector",
    "series_rose",
    "series_seasonality",
    "series_threshold_events",
    "series_trend",
]

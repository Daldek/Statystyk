"""The declaration of Statystyk as a tool on Szkarpawa (:data:`TOOL`).

Statystyk declares its catalog (the groups ``series`` and ``aggregate``), its notices,
typical ranges, formula modules, providers' lines and guide once; Szkarpawa makes from
it the Python functions of AGI-2.1, the command line (``statystyk``), the MCP server
(``statystyk mcp``), the REST server (``statystyk server``) and the agent guides. Every
name it publishes carries the prefix ``statystyk``: ``statystyk-result/1``,
``statystyk_<group>_<verb>``, ``STATYSTYK_*`` and ``[statystyk]`` of ``nogat.toml``.
"""

from __future__ import annotations

from typing import Final

from szkarpawa import CONFIG_GROUP, META_GROUP, Tool

from statystyk import __version__
from statystyk._attribution import Attribution
from statystyk._former_names import REMOVED_IN
from statystyk._formulas import FORMULA_MODULES
from statystyk._polish import ERROR_TEXTS_PL
from statystyk._ranges import TYPICAL_RANGES
from statystyk.catalog.notices import NOTICES
from statystyk.guide import GUIDE

__all__ = ["TOOL"]

TOOL: Final = Tool(
    name="statystyk",
    title="Statystyk",
    version=__version__,
    package="statystyk",
    ref="statystyk.tool:TOOL",
    summary=(
        "General statistics of a series: frequency of annual maxima, trend, "
        "homogeneity, harmonics, seasonality, threshold events, duration curves, "
        "daily and monthly statistics, direction roses, mean vectors and joint "
        "frequency tables."
    ),
    summary_pl=(
        "Statystyka ogólna szeregu: częstość maksimów rocznych, trend, jednorodność, "
        "harmoniki, sezonowość, epizody progowe, krzywe czasu trwania, statystyki "
        "dobowe i miesięczne, róże kierunków, wektory średnie i tablice częstości "
        "łącznej."
    ),
    groups=(
        "statystyk.catalog.series",
        "statystyk.catalog.aggregate",
        CONFIG_GROUP,
        META_GROUP,
    ),
    notices=NOTICES,
    ranges=TYPICAL_RANGES,
    formula_modules=FORMULA_MODULES,
    attribution=Attribution.from_lines,
    port=8071,
    # the options renamed under Nogat AGI §3 keep their old names for one minor
    removed_in=REMOVED_IN,
    error_texts_pl=ERROR_TEXTS_PL,
    guide=GUIDE,
    # The command line shows the bounds of the first level of `intervals` beside the
    # quantiles of `series frequency` and the median annual curve of
    # `series duration-curve`, as Hydrolog 0.12.0 did (szkarpawa 0.2.0).
    interval_estimates=("quantiles", "annual_median_values"),
    mcp_instructions=(
        "Statystyk computes offline on numbers or local CSV/JSON files: a station's "
        "series exported by Obserwator, or a hydrolog-series/1 document handed off by "
        "Archiwista. Dated series are read by hydrological years (November to "
        "October)."
    ),
)
"""Statystyk."""

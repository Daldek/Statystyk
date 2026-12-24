"""The agent guide of Statystyk: its texts, flows and the place of its templates.

Szkarpawa renders ``AGENTS.md``, ``llms.txt`` and the compact block for a consumer's
``AGENTS.md`` from the templates of ``statystyk/_data/agents`` and from the catalog
(``statystyk commands guide --format agents|llms|agents-md-block``); this module gives
what only Statystyk can say. The guides in the repository's root are derived files:
regenerate them, never edit them by hand.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Final

from szkarpawa import Flow, Guide, Step

__all__ = ["GUIDE"]

_SERIES: Final = "/data/statystyk/q_daily.csv"
_HALF_YEARS: Final = "/data/statystyk/q_half_years.csv"
_WIND: Final = "/data/statystyk/wind_hourly.csv"
_MAXIMA: Final = [312.0, 287.5, 401.2, 355.9, 298.4, 420.7, 389.1, 450.3, 433.8, 470.2]
_EXAMPLE: Final[tuple[str, Mapping[str, object]]] = (
    "series trend",
    {"values": _MAXIMA},
)

GUIDE: Final = Guide(
    templates=("statystyk", "_data", "agents"),
    group_titles={
        "series": "Statistics of a series",
        "aggregate": "Daily and monthly statistics",
        "config": "Effective settings",
        "commands": "The command catalog and this guide",
    },
    principles=(
        "**Discover, do not guess:** `{cmd:commands list}` lists the commands, "
        "`{cmd:commands schema}` (option `{opt:command}`) gives options, units, bounds "
        "and examples; in MCP use `tools/list`.",
        "**Files, not arrays:** give a long series as a CSV/JSON file "
        "(`{opt:input_file}` with `{opt:value_column}` and `{opt:date_column}`), not "
        "a long list.",
        "**Years:** a dated series is read by hydrological years (1 November to 31 "
        "October, named after the year they end in); `{opt:first_year}` and "
        "`{opt:last_year}` choose them.",
        "**Errors by code:** decide by `code`, `details.option` and `details.reason` "
        "(or the exit code), fix the argument as `hint` says and call again; never "
        "present an error as a result.",
        "**Absolute paths in allowed directories:** MCP refuses (`forbidden`) files "
        "outside `--allow-dir`, and every path option without it.",
        "**Read `notices`:** non-fatal warnings (a short series, years left out, a "
        "flood in one of them, an interval not computed); pass them on with the "
        "result.",
        "**Other sources:** series come from Obserwator (CSV) and Archiwista "
        "(`hydrolog-series/1`, also in a hand-off); Statystyk computes offline.",
    ),
    error_advice={
        "validation_error": "wrong or missing option: fix `details.option` (`hint`)",
        "not_found": "unknown command (`details.suggestions`) or input file",
        "conflict": "output file exists: another `output` or `force`",
        "missing_dependency": "optional extra missing: install it (`hint`)",
        "data_error": "malformed input file: see `details.path`, `details.reason`",
        "io_error": "output cannot be written: check `details.path`",
        "forbidden": "path outside allowed directories (`details.allowed_dirs`)",
        "calculation_error": "valid input, no result: change the data",
        "cancelled": "interrupted (Ctrl+C): nothing half written; run again",
        "terminated": "ended by SIGTERM: nothing half written; run again",
        "internal_error": "bug in Statystyk: report command, options, version",
    },
    example=_EXAMPLE,
    block_commands=(
        ("commands list", {}),
        ("commands schema", {"command": "series frequency"}),
        _EXAMPLE,
        (
            "series frequency",
            {"input_file": _SERIES, "value_column": "Q", "date_column": "date"},
        ),
        (
            "aggregate monthly",
            {"input_file": _SERIES, "value_column": "Q", "date_column": "date"},
        ),
    ),
    flows=(
        Flow(
            "Frequency of annual maxima from an Obserwator CSV export",
            "Obserwator's daily discharge CSV (`Q [m3/s]`, `date`) loads as it is.",
            (
                Step(
                    "Obserwator: export one station (`CODE` from `obserwator stations "
                    "find`).",
                    external=(
                        "obserwator series export --dataset pl.imgw.hydro_daily "
                        f"--station CODE --variables Q --format csv --output {_SERIES}"
                    ),
                ),
                Step(
                    "the annual maxima of the hydrological years (Nov-Oct) are "
                    "a homogeneous sample when no test rejects it (each test's "
                    "`homogeneous`: `mann_whitney`, `kolmogorov_smirnov`, `pettitt`).",
                    "series homogeneity",
                    {"input_file": _SERIES, "value_column": "Q", "date_column": "date"},
                ),
                Step(
                    "the distributions fitted to them: `best_distribution`, "
                    "`distributions[].quantiles` with their `intervals`; under 30 "
                    "years adds a notice.",
                    "series frequency",
                    {
                        "input_file": _SERIES,
                        "value_column": "Q",
                        "date_column": "date",
                        "return_periods": [10, 50, 100],
                    },
                ),
            ),
        ),
        Flow(
            "Seasonality and trend of IMGW-PIB's annual extremes",
            "Obserwator exports IMGW-PIB's half-year characteristics "
            "(`pl.imgw.hydro_semiannual`); their annual maxima carry dates.",
            (
                Step(
                    "Obserwator: export the half-years of one station.",
                    external=(
                        "obserwator series export --dataset pl.imgw.hydro_semiannual "
                        f"--station CODE --format csv --output {_HALF_YEARS}"
                    ),
                ),
                Step(
                    "the mean date and concentration of the annual maxima "
                    "(`mean_date`, `concentration`).",
                    "series seasonality",
                    {"half_year_file": _HALF_YEARS, "parameter": "Q"},
                ),
                Step(
                    "a monotonic trend of a series of annual values with Sen's slope "
                    "(`trend_detected`, `sen_slope`).",
                    "series trend",
                    {"values": _MAXIMA},
                ),
            ),
        ),
        Flow(
            "A wind rose and the mean wind of one month",
            "An hourly series of wind direction (where it blows from) and speed; the "
            "caller cuts the period (a month, a season) and calls once per period.",
            (
                Step(
                    "the shares of the hours by sector and speed class, calms below "
                    "0.5 m/s apart (`shares`, `calm_share`, `prevailing_direction`).",
                    "series rose",
                    {
                        "input_file": _WIND,
                        "direction_column": "wind_direction",
                        "magnitude_column": "wind_speed",
                        "bounds": [0.5, 2.0, 4.0, 6.0, 8.0, 10.0],
                        "calm": 0.5,
                    },
                ),
                Step(
                    "the resultant wind and its steadiness (`resultant_direction`, "
                    "`steadiness`, in the `convention` of the directions).",
                    "series mean-vector",
                    {
                        "input_file": _WIND,
                        "direction_column": "wind_direction",
                        "magnitude_column": "wind_speed",
                    },
                ),
            ),
        ),
    ),
    external_tools=("obserwator",),
)
"""The guide of Statystyk."""

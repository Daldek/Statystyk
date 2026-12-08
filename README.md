# Statystyk: general statistics of a series for engineers, researchers and AI agents

Statystyk computes the general statistics of a series: the frequency of annual maxima
with quantile intervals, a monotonic trend (Mann-Kendall with Sen's slope),
homogeneity tests, harmonics of the annual cycle, the seasonality of annual extremes,
events above or below a threshold, duration curves, daily and monthly statistics, and
the direction rose, mean vector and joint frequency table of wind, currents or waves.
Python library, CLI (`statystyk`), MCP server (`statystyk mcp`) and REST server
(`statystyk server`), all generated from one command catalog by the framework
[Szkarpawa](https://github.com/Daldek/Szkarpawa); it runs offline.

These statistics were Hydrolog's `stats` commands until Hydrolog `0.12.0`; Statystyk
was cut from it with their git history, under neutral names
([ADR-001](docs/decisions/001-the-cut-from-hydrolog.md)). Its results equal Hydrolog
`0.12.0`'s on the same inputs.

## When to use

- frequency analysis of annual maxima: GEV, log-normal, Pearson III and Weibull fitted
  by maximum likelihood, moments, L-moments or least squares, quantiles for return
  periods with their confidence intervals, K-S, Anderson-Darling and AIC, the empirical
  plotting positions (`series frequency`);
- a monotonic trend of a series (Mann-Kendall, with Sen's slope and its interval;
  `series trend`), the homogeneity of annual maxima (Mann-Whitney U, Kolmogorov-Smirnov,
  Pettitt; `series homogeneity`);
- the annual cycle of a daily series (`series harmonics`), the mean date and
  concentration of annual maxima or minima (`series seasonality`), events above or
  below a threshold (`series threshold-events`), duration curves with their classes
  (`series duration-curve`);
- statistics per day of the year and per month, the latter with the interval of the
  mean (`aggregate daily`, `aggregate monthly`);
- the rose of directions with magnitudes by sector and class with calms apart (`series
  rose`), their mean vector and steadiness (`series mean-vector`), and the joint table
  of two magnitudes such as wave height and period (`series joint-frequency`); the
  directions given where the wind or waves come from, or where a current goes to.

A dated series is read by hydrological years (1 November to 31 October, named after
the year they end in). `series frequency`, `series homogeneity` and `series
seasonality` also take IMGW-PIB's half-year characteristics, as Obserwator exports
them.

## When not to use

- Measurement series of IMGW-PIB and ČHMÚ: use
  [Obserwator](https://github.com/Daldek/Obserwator) (`obserwator series export` writes
  the CSV that `--input-file` reads) or [Archiwista](https://github.com/Daldek/Archiwista)
  (its hand-off of `hydrolog-series/1`).
- Hydrological quantities (characteristic flows WQ to NNQ, low flows and their
  sequences, baseflow, the flow regime, runoff volumes, hydrographs, routing): use
  [Hydrolog](https://github.com/Daldek/Hydrolog).
- Meteorological statistics (precipitation, SPI, spells, temperature, snow cover):
  Hydrolog's `meteo` group.

## Install

Python 3.12 or newer. The current release is `v0.2.1` (2026-12-08). Statystyk is not
on PyPI; it depends on Szkarpawa by its tag
(`szkarpawa @ git+https://github.com/Daldek/Szkarpawa@v0.4.0`, Nogat REL-5.1).

```sh
uv tool install "git+https://github.com/Daldek/Statystyk.git@v0.2.1"                    # CLI: statystyk
uv add "statystyk @ git+https://github.com/Daldek/Statystyk.git@v0.2.1"                  # Python library
uv tool install "statystyk[all] @ git+https://github.com/Daldek/Statystyk.git@v0.2.1"    # CLI with MCP and REST
```

With pip: `pip install "statystyk @ git+https://github.com/Daldek/Statystyk.git@v0.2.1"`.
Without extras the library, the CLI and every command run on NumPy, SciPy and
Szkarpawa.

| Extra | Brings | Needed for |
|---|---|---|
| `mcp` | `szkarpawa[mcp]` (MCP SDK v2) | the MCP server, `statystyk mcp` |
| `server` | `szkarpawa[server]` (Starlette, uvicorn) | the REST server, `statystyk server` |
| `all` | both | everything |

## Quick start

**CLI.** `--json` prints one `statystyk-result/1` document on stdout and nothing else;
without it the CLI prints a summary, in Polish by default (`--lang en` for English).
A flag is the option name with `-` for `_`; `statystyk <group> <verb> --help` lists
the options.

```bash
statystyk series trend --values 312,287.5,401.2,355.9,298.4,420.7,389.1,450.3,433.8,470.2 --json
```

```json output
{
  "schema": "statystyk-result/1",
  "tool": "statystyk",
  "version": "...",
  "command": "series trend",
  "check": false,
  "status": "ok",
  "result": {
    "schema": "statystyk-series-trend/1",
    "s_statistic": 29.0,
    "var_s": 125.0,
    "z_score": 2.5043961347997645,
    "p_value": 0.012266061386212971,
    "p_value_method": "normal",
    "trend_detected": true,
    "trend_direction": "increasing",
    "significance_level": 0.05,
    "sen_slope": 17.577777777777776,
    "sen_intercept": 316.04999999999995,
    "sen_slope_lower": 6.013032792312248,
    "sen_slope_upper": 32.81087858148655
  },
  "computation_version": 1,
  "formula_versions": {"mann_kendall": 1, "sen_interval": 1, "sen_slope": 1},
  "notices": [],
  "inputs": {"values": [312.0, 287.5, "..."], "alpha": 0.05, "method": "mann_kendall"}
}
```

`result` is the document of the command (its own `schema`; values keep the unit of the
input), `computation_version` the version of the command's computation, `notices` the
non-fatal warnings and `inputs` the options after normalization. A long series is a
file: an Obserwator export of daily discharge loads unchanged.

```bash
statystyk series frequency --input-file /data/q_daily.csv --value-column Q --date-column date --return-periods 10,50,100 --json
```

**Python.** `run_command` takes the command name (or its `operation_id`) and the
options as keyword arguments and returns the same envelope; an error raises a
`statystyk.SzkarpawaError` subclass.

```python
import statystyk

envelope = statystyk.run_command(
    "series trend", values=[312.0, 287.5, 401.2, 355.9, 298.4, 420.7, 389.1, 450.3, 433.8, 470.2]
)
result = envelope.to_dict()["result"]
print(result["trend_detected"], result["sen_slope"])
```

```text output
True 17.577777777777776
```

`list_commands`, `command_schema`, `validate_command`, `check_command`,
`format_command` and `parse_command` complete the catalog API. The typed function of
each command is in `statystyk.operations`; the classes and functions behind them
(`statystyk.extremes.FrequencyAnalysis`, `statystyk.stationarity.mann_kendall_test`,
...) are described in [docs/USAGE.md](docs/USAGE.md).

## Capabilities

Twelve analyses in two groups, all offline. The MCP tool is the `operation_id`; every
command is also `statystyk.run_command("<command>", **options)` and
`POST /api/v1/<group>/<verb>`.

| Task | CLI command | MCP tool | Hydrolog `0.12.0` |
|---|---|---|---|
| Quantiles of annual maxima for return periods, with intervals | `series frequency` | `statystyk_series_frequency` | `stats flood-frequency` |
| Monotonic trend (Mann-Kendall) and Sen's slope | `series trend` | `statystyk_series_trend` | `stats mann-kendall` |
| Homogeneity of annual maxima (Mann-Whitney U, K-S, Pettitt) | `series homogeneity` | `statystyk_series_homogeneity` | `stats homogeneity` |
| Harmonics of the annual cycle of a daily series | `series harmonics` | `statystyk_series_harmonics` | `stats harmonics` |
| Mean date and concentration of annual maxima or minima | `series seasonality` | `statystyk_series_seasonality` | `stats seasonality` |
| Events and days above or below a threshold | `series threshold-events` | `statystyk_series_threshold_events` | `stats threshold-events` |
| Duration curve with class counts and the modal class | `series duration-curve` | `statystyk_series_duration_curve` | `stats duration-curve` |
| Rose of directions by sector and magnitude class, calms apart | `series rose` | `statystyk_series_rose` | – |
| Mean vector of directions with magnitudes and its steadiness | `series mean-vector` | `statystyk_series_mean_vector` | – |
| Joint frequency table of two magnitudes (e.g. Hm0 and Tp) | `series joint-frequency` | `statystyk_series_joint_frequency` | – |
| Statistics per day of the hydrological year | `aggregate daily` | `statystyk_aggregate_daily` | `stats daily` |
| Monthly statistics with the interval of the mean | `aggregate monthly` | `statystyk_aggregate_monthly` | `stats monthly` |
| Effective settings and their sources | `config show` | `statystyk_config_show` | `config show` |
| Run catalog calls of a JSON Lines file in one process (writes a file with `--output`) | `commands batch` | `statystyk_commands_batch` | `commands batch` |
| Render AGENTS.md, llms.txt or a block (writes a file with `--output`) | `commands guide` | `statystyk_commands_guide` | `commands guide` |
| List the commands | `commands list` | `statystyk_commands_list` | `commands list` |
| Options, units, rules and examples of a command | `commands schema` | `statystyk_commands_schema` | `commands schema` |

Statystyk has no alias of Hydrolog's names; Hydrolog maps `hydrolog stats <old>` to
these commands through its `0.14.x`.

## Computation versions and the reference corpus

Each command publishes an integer `computation_version` (Nogat CMP-2.9), 1 for every
command of this release, in `commands list`, `commands schema` and every envelope. It
is raised whenever the command's result or error for the same input and options can
change, so a consumer that stores results knows which ones to compute again. The
reference corpus `tests/reference/<group>/<verb>.json` (`szkarpawa.testing.corpus`)
holds recorded cases of every command with their canonical results; the tests fail
when a result changes under an unchanged version.

## For AI agents

- [llms.txt](llms.txt) and [AGENTS.md](AGENTS.md) state the scope, the workflow, the
  error codes and typical flows (frequency from an Obserwator export, seasonality and
  trend of IMGW-PIB's annual extremes); both are generated from the command catalog.
  `statystyk commands guide --format agents` (or `llms`) prints them;
  `--format agents-md-block --inject AGENTS.md` puts a compact block into another
  repository's AGENTS.md.
- The catalog is served by the tool: `statystyk commands list` and
  `statystyk commands schema --command "series frequency"`; in MCP the tools
  `statystyk_commands_list` and `statystyk_commands_schema`; `--schema` after any
  command prints its description instead of running it.
- Work in four steps: discover, check, run, read. A result is a `statystyk-result/1`
  envelope, an error a `statystyk-error/1` document. The analyses write no file;
  `commands guide` and `commands batch` write one with `--output`, `--check` returns
  the plan and an existing file is replaced only with `--force`.

## MCP server

`statystyk mcp` (extra `mcp`) serves the catalog over stdio: one tool per command, named
by its `operation_id`, with its input schema and the envelope as output. Replace
`/path/to/data` with the directory that holds your input files.

Claude Code:

```sh
claude mcp add statystyk -- uvx --from "statystyk[mcp] @ git+https://github.com/Daldek/Statystyk.git@v0.2.1" statystyk mcp --allow-dir /path/to/data
```

Cursor (`.cursor/mcp.json`; VS Code's `.vscode/mcp.json` has the key `servers` and
`"type": "stdio"`):

```json
{
  "mcpServers": {
    "statystyk": {
      "command": "uvx",
      "args": [
        "--from", "statystyk[mcp] @ git+https://github.com/Daldek/Statystyk.git@v0.2.1",
        "statystyk", "mcp", "--allow-dir", "/path/to/data"
      ]
    }
  }
}
```

- `--allow-dir DIR` (repeatable): the only directories in which tools read files;
  without it every path option is refused (`forbidden`), while values given inline
  still work.
- `--allow-writes`: lets `commands guide` and `commands batch` write inside the allowed
  directories; without it they run as `check` and return the plan.
- `--tools FAMILIES`: comma-separated families, a command group (`series`,
  `aggregate`, `config`, `commands`) or `core` (`series frequency`, `commands list`,
  `commands schema`).

## REST server

`statystyk server` (extra `server`) serves the catalog over HTTP on `127.0.0.1:8070`
(`--host`, `--port`): each command at `/api/v1/<group>/<verb>` (`POST` with the
options as a JSON object for the analyses) answering the `statystyk-result/1`
envelope, errors as `application/problem+json`, `GET /api/v1/server`
(`nogat-server/1`), `GET /api/v1/openapi.json` and the jobs of `commands batch` at
`POST /api/v1/jobs` (`nogat-job/1`). The server takes no file path: the data come in
the request (`values` and `dates`, or `half_years`). `commands batch` and `config show`
need the key `STATYSTYK_API_KEY` in the header `X-API-Key`.

```bash
curl -s -X POST http://127.0.0.1:8070/api/v1/series/trend -H 'Content-Type: application/json' -d '{"values": [312, 287.5, 401.2, 355.9, 298.4, 420.7, 389.1, 450.3, 433.8, 470.2]}'
```

## Errors and exit codes

An error exits with a registry code and, with `--json`, ends stderr with a
`statystyk-error/1` JSON line (`code`, `title`, `message`, `hint`, `details`,
`exit_code`); Python raises `statystyk.SzkarpawaError` subclasses with the same `code`,
`details` and `hint`, MCP returns the document in an `isError` result and REST in a
problem document. The shared registry:
[ERROR_REGISTRY.md](https://github.com/Daldek/Nogat/blob/main/standards/ERROR_REGISTRY.md).

| Code | Exit | Typical cause |
|---|---|---|
| `validation_error` | 2 | missing, unknown or out-of-range option |
| `not_found` | 3 | unknown command or missing input file |
| `conflict` | 4 | the output file of `commands guide` or `commands batch` exists |
| `missing_dependency` | 6 | the extra `mcp` or `server` is not installed |
| `data_error` | 7 | malformed CSV or JSON, a missing column |
| `forbidden` | 12 | a path outside `--allow-dir` |
| `calculation_error` | 13 | valid input without a result (too few values, no fit) |

Also `internal_error` (1), `io_error` (9), `cancelled` (130) and `terminated` (143).

```python
import json

import statystyk

try:
    statystyk.run_command("series trend", values=[1.0, 2.0], alpha=1.5)
except statystyk.SzkarpawaError as error:
    print(json.dumps({"code": error.code, "exit_code": error.exit_code, "details": error.details}))
```

```json output
{"code": "validation_error", "exit_code": 2, "details": {"option": "alpha", "reason": "exclusive_maximum", "exclusive_maximum": 1, "value": 1.5}}
```

## Data and settings

Statystyk downloads nothing, needs no account and keeps no store or cache. Input is
numbers or local files: CSV (comma or semicolon) and JSON tables, `hydrolog-series/1`
alone or in Archiwista's `nogat-handoff/1`, and IMGW-PIB's half-year characteristics as
Obserwator exports them. The data keep the licence of their source; the providers'
lines of an input (its attribution columns, a hand-off's `attribution` and
`terms_notice`, or the option `attribution`) are carried into the envelope, to pass on
with the result. A command writes only the file named by `--output`.

Settings (`lang`, `log_level`, `data_dir`, `state_dir`, `request_limit`,
`request_window`) come from, in order: the command-line option, `STATYSTYK_<KEY>`,
`NOGAT_<KEY>`, `nogat.toml` (section `[statystyk]`, then `[nogat]`) in the user config
directory or at `NOGAT_CONFIG`, then the default. The variables: `STATYSTYK_LANG`,
`STATYSTYK_LOG_LEVEL`, `STATYSTYK_DATA_DIR`, `STATYSTYK_STATE_DIR`,
`STATYSTYK_REQUEST_LIMIT`, `STATYSTYK_REQUEST_WINDOW` (each before its `NOGAT_<KEY>`),
`NOGAT_CONFIG`, and the server's key `STATYSTYK_API_KEY` or `STATYSTYK_API_KEY_FILE`;
[.env.example](.env.example) describes each. `statystyk config show` prints every
setting with its source.

## Documentation

- [Usage guide](docs/USAGE.md): the inputs, each command, the Python modules, the
  interfaces, Hydrolog's names
- [Specification](docs/SPEC.md): what each command computes and returns
- [Changelog](CHANGELOG.md): changes per release
- [Decisions](docs/DECISIONS.md): Statystyk's records and the inherited ones of Hydrolog
- [Formulas](docs/FORMULAS.md): the formulas with their ranges and sources, generated
  from their specs
- [Progress](docs/PROGRESS.md): the state of the work

## Development

[CLAUDE.md](CLAUDE.md) holds the instructions for working on the repository; set up
with `uv sync --locked --all-extras` and run `scripts/gate.sh` before every commit:
ruff format and check, mypy, the tests with coverage and the commit checks. See also
[CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

## Status, licence, author

Alpha: release `0.2.1` (tag `v0.2.1`). Semantic versioning applies: in
0.y a minor release may break the public interface, from 1.0.0 only a major one.
Licence: MIT. Author: Piotr de Bever ([Daldek](https://github.com/Daldek)). Statystyk
is part of the [Nogat](https://github.com/Daldek/Nogat) ecosystem and follows its
standard 1.8.

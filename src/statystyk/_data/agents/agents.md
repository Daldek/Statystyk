# Statystyk - guide for agents

> Generated from the command catalog: `statystyk commands guide --format agents`. Do not edit it by hand.

## Purpose and scope

Statystyk is a Python library, the `statystyk` CLI, an MCP server and a REST server for the general statistics of a series: the frequency of annual maxima (GEV, log-normal, Pearson III and Weibull fitted by four methods, quantiles with their intervals), a monotonic trend (Mann-Kendall with Sen's slope), homogeneity tests, harmonics of the annual cycle, the seasonality of annual extremes, events above or below a threshold, duration curves and daily and monthly statistics. All interfaces come from one command catalog, on the framework Szkarpawa.

Use it on numbers or local CSV/JSON files; it computes offline, with no network and no keys. A dated series is read by hydrological years (1 November to 31 October). Not for:

- measurement series of IMGW-PIB and ČHMÚ: Obserwator exports them (`obserwator series export`), Archiwista hands them off (`hydrolog-series/1`);
- hydrological quantities (characteristic flows WQ to NNQ, low flows, baseflow, the flow regime, runoff volumes, hydrographs, routing): use Hydrolog;
- meteorological statistics (precipitation, SPI, spells, air temperature, snow cover): use Meteorolog (`meteorolog climate`).

## Install

Python >= 3.12: `pip install "statystyk @ git+https://github.com/Daldek/Statystyk.git@v0.3.0"`. Extras: `mcp` (the MCP server), `server` (the REST server), `all`.

## Interfaces

- Python: <!-- statystyk:python_example --> (keyword arguments are the options). Also `check_command`, `validate_command`, `list_commands`, `command_schema`, `format_command` and `parse_command` of `statystyk`. `run_command` returns the envelope (`to_dict()`, `to_json()`); errors raise `statystyk.SzkarpawaError` subclasses (`code`, `hint`, `details`).
- CLI: `statystyk <group> <verb> --option value --json`, e.g. <!-- statystyk:cli_example -->. A flag is `--` and the option name with `-` for `_`; lists are comma-separated (`--return-periods 10,50,100`), objects JSON text. `--json` prints the envelope on one line of stdout; `--lang pl|en` only changes human output.
- MCP: `statystyk mcp --allow-dir DIR [--allow-writes] [--tools FAMILIES]`. `--allow-dir` can be repeated; `--tools` selects families (a command group or `core`). A tool is named like the `operation_id`, its arguments are the options.
- REST: `statystyk server [--host HOST] [--port PORT]` (127.0.0.1:8071): `POST /api/v1/<group>/<verb>` with the options as a JSON object, `GET /api/v1/server` (`nogat-server/1`) and `GET /api/v1/openapi.json`. The server takes no file path: give `values` and `dates` (or `half_years`) in the request.
- Settings: `statystyk config show` prints each setting with its source.

## Workflow rules

Discover (`statystyk commands list`, then `statystyk commands schema --command "<name>"`), check (`--check` first for a command that writes a file: `commands guide`, `commands batch` with `output`; the analyses write none), run, read `result` and `notices`.

Rules:

<!-- statystyk:rules -->

## Result envelope

A command returns `statystyk-result/1`: `schema`, `tool` (`statystyk`), `version`, `command`, `check` (true for a `--check` plan), `status` (`ok`; `partial` or `failed`, with `items`, for a batch with failed calls; a failing command raises an error), `result`, `computation_version`, `formula_versions`, `notices`, `inputs`, and `attribution` and `terms_notice` when the input carries providers' lines.

- `result`: the values of the command with its own `schema` (`statystyk-<group>-<verb>/1`); values keep the unit of the input; `NaN` and infinities are `null`.
- `computation_version`: an integer per command, raised whenever its result for the same input and options can change; store it with a result to know which results to compute again.
- `notices`: non-fatal `{level, code, message}` entries, values in `details`.
- `inputs`: the options after normalization (defaults filled in, paths absolute).

## Error codes

Errors are `statystyk-error/1` documents (`schema`, `code`, `title`, `message`, `hint`, `details`, `exit_code`, `command`; with `--json` the last line of stderr). The code is the same in Python, the CLI exit code, MCP and REST. Registry: https://github.com/Daldek/Nogat/blob/main/standards/ERROR_REGISTRY.md

<!-- statystyk:errors -->

## Command index

One line per command: name, `operation_id`, summary.

<!-- statystyk:index -->

## Typical flows

CLI lines; in MCP call the tool `operation_id` with the same options as arguments. Paths under `/data/` are examples: give your own (absolute, inside an allowed directory). `obserwator` lines are another tool.

<!-- statystyk:flows -->

## Things not to do

- Do not fit frequencies to annual maxima that `series homogeneity` finds inhomogeneous, and do not drop the `short_record` or `small_sample` notice of a short sample.
- Do not repeat a call unchanged after `validation_error`, `data_error` or `calculation_error`, and do not parse `message` or `hint`: decide by `code`, `details.option`, `details.reason` or the exit code.
- Do not call Hydrolog's former names here (`stats flood-frequency`, `stats mann-kendall`, `stats daily`): they are `series frequency`, `series trend`, `aggregate daily` and so on (`docs/USAGE.md`).

## Working on this repository

Gate: `scripts/gate.sh`. To add a command:

1. Write the operation in `src/statystyk/operations/<group>.py` and export it in `src/statystyk/operations/__init__.py`.
2. Declare `Command` and `Option` in `src/statystyk/catalog/<group>.py`; a new group goes into `groups` in `src/statystyk/tool.py` and its title into `group_titles` in `src/statystyk/guide.py`.
3. Record its reference cases (`tests/reference`) and regenerate the guides: `statystyk commands guide --format agents --output AGENTS.md --force` and `statystyk commands guide --format llms --output llms.txt --force`.

Developing this repository? Read CLAUDE.md.

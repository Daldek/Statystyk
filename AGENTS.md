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

- Python: `statystyk.run_command("series trend", values=[312.0, 287.5, 401.2, 355.9, 298.4, 420.7, 389.1, 450.3, 433.8, 470.2])` (keyword arguments are the options). Also `check_command`, `validate_command`, `list_commands`, `command_schema`, `format_command` and `parse_command` of `statystyk`. `run_command` returns the envelope (`to_dict()`, `to_json()`); errors raise `statystyk.SzkarpawaError` subclasses (`code`, `hint`, `details`).
- CLI: `statystyk <group> <verb> --option value --json`, e.g. `statystyk series trend --values 312,287.5,401.2,355.9,298.4,420.7,389.1,450.3,433.8,470.2 --json`. A flag is `--` and the option name with `-` for `_`; lists are comma-separated (`--return-periods 10,50,100`), objects JSON text. `--json` prints the envelope on one line of stdout; `--lang pl|en` only changes human output.
- MCP: `statystyk mcp --allow-dir DIR [--allow-writes] [--tools FAMILIES]`. `--allow-dir` can be repeated; `--tools` selects families (a command group or `core`). A tool is named like the `operation_id`, its arguments are the options.
- REST: `statystyk server [--host HOST] [--port PORT]` (127.0.0.1:8071): `POST /api/v1/<group>/<verb>` with the options as a JSON object, `GET /api/v1/server` (`nogat-server/1`) and `GET /api/v1/openapi.json`. The server takes no file path: give `values` and `dates` (or `half_years`) in the request.
- Settings: `statystyk config show` prints each setting with its source.

## Workflow rules

Discover (`statystyk commands list`, then `statystyk commands schema --command "<name>"`), check (`--check` first for a command that writes a file: `commands guide`, `commands batch` with `output`; the analyses write none), run, read `result` and `notices`.

Rules:

1. **Discover, do not guess:** `commands list` lists the commands, `commands schema` (option `command`) gives options, units, bounds and examples; in MCP use `tools/list`.
2. **Files, not arrays:** give a long series as a CSV/JSON file (`input_file` with `value_column` and `date_column`), not a long list.
3. **Years:** a dated series is read by hydrological years (1 November to 31 October, named after the year they end in); `first_year` and `last_year` choose them.
4. **Errors by code:** decide by `code`, `details.option` and `details.reason` (or the exit code), fix the argument as `hint` says and call again; never present an error as a result.
5. **Absolute paths in allowed directories:** MCP refuses (`forbidden`) files outside `--allow-dir`, and every path option without it.
6. **Read `notices`:** non-fatal warnings (a short series, years left out, a flood in one of them, an interval not computed); pass them on with the result.
7. **Other sources:** series come from Obserwator (CSV) and Archiwista (`hydrolog-series/1`, also in a hand-off); Statystyk computes offline.

## Result envelope

A command returns `statystyk-result/1`: `schema`, `tool` (`statystyk`), `version`, `command`, `check` (true for a `--check` plan), `status` (`ok`; `partial` or `failed`, with `items`, for a batch with failed calls; a failing command raises an error), `result`, `computation_version`, `formula_versions`, `notices`, `inputs`, and `attribution` and `terms_notice` when the input carries providers' lines.

- `result`: the values of the command with its own `schema` (`statystyk-<group>-<verb>/1`); values keep the unit of the input; `NaN` and infinities are `null`.
- `computation_version`: an integer per command, raised whenever its result for the same input and options can change; store it with a result to know which results to compute again.
- `notices`: non-fatal `{level, code, message}` entries, values in `details`.
- `inputs`: the options after normalization (defaults filled in, paths absolute).

## Error codes

Errors are `statystyk-error/1` documents (`schema`, `code`, `title`, `message`, `hint`, `details`, `exit_code`, `command`; with `--json` the last line of stderr). The code is the same in Python, the CLI exit code, MCP and REST. Registry: https://github.com/Daldek/Nogat/blob/main/standards/ERROR_REGISTRY.md

| Code | Exit | What to do |
|---|---|---|
| `internal_error` | 1 | bug in Statystyk: report command, options, version |
| `validation_error` | 2 | wrong or missing option: fix `details.option` (`hint`) |
| `not_found` | 3 | unknown command (`details.suggestions`) or input file |
| `conflict` | 4 | output file exists: another `output` or `force` |
| `missing_dependency` | 6 | optional extra missing: install it (`hint`) |
| `data_error` | 7 | malformed input file: see `details.path`, `details.reason` |
| `io_error` | 9 | output cannot be written: check `details.path` |
| `forbidden` | 12 | path outside allowed directories (`details.allowed_dirs`) |
| `calculation_error` | 13 | valid input, no result: change the data |
| `cancelled` | 130 | interrupted (Ctrl+C): nothing half written; run again |
| `terminated` | 143 | ended by SIGTERM: nothing half written; run again |

## Command index

One line per command: name, `operation_id`, summary.

### series: Statistics of a series
- `series duration-curve` (`statystyk_series_duration_curve`): Compute the duration curve of a daily series with class counts and the modal class
- `series frequency` (`statystyk_series_frequency`): Compute flood quantiles for return periods from annual maxima
- `series harmonics` (`statystyk_series_harmonics`): Fit harmonics of the annual cycle of a daily series (mean, amplitude, day of maximum)
- `series homogeneity` (`statystyk_series_homogeneity`): Test annual maxima for homogeneity (Mann-Whitney U, Kolmogorov-Smirnov, Pettitt)
- `series joint-frequency` (`statystyk_series_joint_frequency`): Count the joint frequency table of two magnitudes by class
- `series mean-vector` (`statystyk_series_mean_vector`): Compute the mean vector of directions and its steadiness
- `series rose` (`statystyk_series_rose`): Count a direction rose: pairs of direction and magnitude by sector
- `series seasonality` (`statystyk_series_seasonality`): Compute the mean date and concentration of the annual maxima or minima
- `series threshold-events` (`statystyk_series_threshold_events`): Find the events and days above or below a threshold in a daily series
- `series trend` (`statystyk_series_trend`): Test a series for a monotonic trend (Mann–Kendall) and estimate Sen's slope
### aggregate: Daily and monthly statistics
- `aggregate daily` (`statystyk_aggregate_daily`): Compute day-of-year statistics over all years of a daily series
- `aggregate monthly` (`statystyk_aggregate_monthly`): Compute monthly statistics with a t-Student confidence interval of the mean
### config: Effective settings
- `config show` (`statystyk_config_show`): Show the effective settings of the tool and the source of each.
### commands: The command catalog and this guide
- `commands batch` (`statystyk_commands_batch`): Run catalog calls (a JSON Lines file or inline) in one process.
- `commands guide` (`statystyk_commands_guide`): Render the agent guide (AGENTS.md, llms.txt, block) from the catalog.
- `commands list` (`statystyk_commands_list`): List the catalog commands: name, operation id and summary.
- `commands schema` (`statystyk_commands_schema`): Return options, result and rules of one command or a catalog page.

## Typical flows

CLI lines; in MCP call the tool `operation_id` with the same options as arguments. Paths under `/data/` are examples: give your own (absolute, inside an allowed directory). `obserwator` lines are another tool.

### 1. Frequency of annual maxima from an Obserwator CSV export
Obserwator's daily discharge CSV (`Q [m3/s]`, `date`) loads as it is.
1. `obserwator series export --dataset pl.imgw.hydro_daily --station CODE --variables Q --format csv --output /data/statystyk/q_daily.csv` - Obserwator: export one station (`CODE` from `obserwator stations find`).
2. `statystyk series homogeneity --input-file /data/statystyk/q_daily.csv --value-column Q --date-column date` - the annual maxima of the hydrological years (Nov-Oct) are a homogeneous sample when no test rejects it (each test's `homogeneous`: `mann_whitney`, `kolmogorov_smirnov`, `pettitt`).
3. `statystyk series frequency --input-file /data/statystyk/q_daily.csv --value-column Q --date-column date --return-periods 10,50,100` - the distributions fitted to them: `best_distribution`, `distributions[].quantiles` with their `intervals`; under 30 years adds a notice.
### 2. Seasonality and trend of IMGW-PIB's annual extremes
Obserwator exports IMGW-PIB's half-year characteristics (`pl.imgw.hydro_semiannual`); their annual maxima carry dates.
1. `obserwator series export --dataset pl.imgw.hydro_semiannual --station CODE --format csv --output /data/statystyk/q_half_years.csv` - Obserwator: export the half-years of one station.
2. `statystyk series seasonality --half-year-file /data/statystyk/q_half_years.csv --parameter Q` - the mean date and concentration of the annual maxima (`mean_date`, `concentration`).
3. `statystyk series trend --values 312,287.5,401.2,355.9,298.4,420.7,389.1,450.3,433.8,470.2` - a monotonic trend of a series of annual values with Sen's slope (`trend_detected`, `sen_slope`).
### 3. A wind rose and the mean wind of one month
An hourly series of wind direction (where it blows from) and speed; the caller cuts the period (a month, a season) and calls once per period.
1. `statystyk series rose --input-file /data/statystyk/wind_hourly.csv --direction-column wind_direction --magnitude-column wind_speed --bounds 0.5,2,4,6,8,10 --calm 0.5` - the shares of the hours by sector and speed class, calms below 0.5 m/s apart (`shares`, `calm_share`, `prevailing_direction`).
2. `statystyk series mean-vector --input-file /data/statystyk/wind_hourly.csv --direction-column wind_direction --magnitude-column wind_speed` - the resultant wind and its steadiness (`resultant_direction`, `steadiness`, in the `convention` of the directions).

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

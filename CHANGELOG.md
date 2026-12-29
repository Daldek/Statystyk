# Changelog

All notable changes to Statystyk. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow
[Semantic Versioning](https://semver.org/) (Nogat REL-1.1).

## [0.6.1] - 2026-12-29

Update public servers to this release.

### Fixed

- The REST server bounds the work of a call. A client that asks for far more than any
  use of a command gets a `validation_error`, `too_much_work`, with the `count` and the
  `maximum`:

  | Command | Limit on the server |
  |---|---|
  | `series frequency` | 5,000 annual maxima, 1,000 return periods |
  | `series trend` | 5,000 values; it refused more before too, after minutes of computing |
  | `series duration-curve` | 100,000 classes |
  | `series rose`, `series joint-frequency` | 100,000 cells of the table |
  | `series threshold-events` | 500,000 days from the first date to the last |

  The command line, Python and MCP over stdio have no such limit, and no result changes.
- Szkarpawa `v0.9.0` → `v0.9.1`: an unexpected failure of the REST server answers one
  fixed sentence with an `error_id`, no longer the exception's text, in which a path of
  the server could stand; the server's log has the cause under that id. The memory of
  the server is bounded: of request bodies, of answers and of the results of ended jobs
  ([Szkarpawa's
  changelog](https://github.com/Daldek/Szkarpawa/blob/v0.9.1/CHANGELOG.md)).

## [0.6.0] - 2026-12-27

### Fixed

- A `nogat.toml` that is not valid TOML, not UTF-8 or cannot be read is told: the notice
  `settings_file_ignored` with the `problem`. The defaults hold, as before; nothing said so.
- In `commands schema` `--output`, `--force`, `--check`, `--limit`, `--cursor` and the options of `commands` have a `label`, their name for a person, in English and in
  Polish (Nogat AGI-2.3), which a form shows.
- `homogeneity_tests` in Python refuses an `alpha` outside (0, 1), as the command does: 5, meant as 5 %, called every series not homogeneous.
- `series rose`: a direction whose magnitude is missing no longer keeps the notice `directions_in_tens` away.
- The refusal of open years without a value reads `from 2025`, not `2025 to None`, and `exceedances_percent` of `series_duration_curve`
  may be a NumPy array.
- The components `mean_east` and `mean_north` of `series mean-vector` are minus u and v for
  a wind given from where it blows: the texts said that EPA's (2000) equations have the same
  sign. The direction, the length and the steadiness are EPA's.
- **`aggregate monthly`: the confidence interval of a month's mean leaves out the years
  whose month lacks 11 or more days, or 5 or more in a row** (WMO-No. 1203, 4.4.1), with
  the notice `short_months_left_out`. One day of a January weighed as much as a whole one:
  nine Januaries of 10 m³/s and a single day of 100 gave -10 to 31. The maximum, mean and
  the other statistics still count every value. A series that is not daily has no
  interval any more. `computation_version` 4.
- **`series frequency`: the critical values of A² need 990 of the 999 refits**, as the
  intervals do; from fewer they are null (`interval_not_computed`, `bootstrap_failures`).
  The samples that cannot be refitted are not a random part, so a handful of refits gave
  critical values of no meaning. The `computation_version` is raised.
- The intervals of a GEV fit by `mle` are computed for a sample with one value hundreds of
  times the others: the step of the location in the information was not of the size of the
  scale, and the fit was called not regular. Other intervals move by less than 1e-6.
- `statystyk.frequency.akaike_information_criterion` counts three parameters for a
  log-normal of a location other than 0 (`formula_version` 2); it was 2 too small.
  Statystyk's own fits have the location 0: no command changes.
- The appendix of Hosking and Wallis (1997) with the GEV is A.6.
- The Polish errors read more plainly: a wrong period lists `winter`, `summer` and `annual` with what they mean, a repeated one says
  „okres”, and a command is „polecenie”.
- The cards of the formulas no longer name design decisions and rules of the Nogat standard by number; they say what the rule is.

### The data model: the new names are written (Nogat DAT, AGI-4.1)

| Before | Now | To do |
|---|---|---|
| `series duration-curve`: `exceedance_percents`, `curve_exceedance_percents` | `exceedances_percent`, `curve_exceedances_percent` | read the new fields; `computation_version` is 4 |
| the options replaced by the convention of the command line | gone; `--years` of `series trend` and `homogeneity` no longer takes the years of the values | use the names of the table below |
| `first_year`, `last_year` of `series homogeneity` | `years` | the old ones work until 0.7.0 |
- The envelope has `provenance.inputs`: the SHA-256 of the input file, its variable and
  unit, and the provider, station, dataset and version a hand-off names (DAT-7.1).
- No number of a result changed.

## [0.5.2] - 2026-12-26

### The data model: both names are read (Nogat DAT)

- `hydrological_year`, `hydrological_year_start` and `days_in_hydrological_year` are
  public: the year that ends on 31 October, for every tool (DAT-3.4). They pass Nogat's
  reference cases.
- A series may carry `provider_year`, the year as its provider counts it: a column beside
  `year`, which the statistics keep using.
- A series `hydrolog-series/1` may name its `provider`, `station_code` (or `station`),
  `dataset` and `interval`. A field the reader does not know no longer refuses the file:
  it is passed over, with the notice `unknown_field` when the series is a file of its own.
- The schema of `statystyk-series-duration-curve/1` names `exceedances_percent` and
  `curve_exceedances_percent` beside `exceedance_percents` and
  `curve_exceedance_percents`, which are `deprecated` in it and still written (Nogat
  AGI-4.1).

## [0.5.1] - 2026-12-26

A patch for dates at the turn of the year. **After the upgrade, compute again** each
`series seasonality` whose `mean_day` is 365.75, and each `series harmonics` with a
`phase_day` of 366.25 (of the second harmonic 183.625, of the third 122.75, of the fourth
92.3125). Every other result stays as it is.

### Fixed

- **`series seasonality` and `series harmonics`: a mean date or a maximum at the very start
  of the year is that day, not the end of the year.** A rounding put it at 366.25 instead of
  1: 31 December and 1 January had the mean date 12-31 and `mean_day` 365.75, now 01-01 and
  0.5. Real maxima are rarely there. `formula_version` 2 of `circular_mean` and
  `harmonic_fit`; `computation_version` 6 of `series seasonality` and 4 of
  `series harmonics`.

## [0.5.0] - 2026-12-26

### Documentation

- USAGE and SPEC of 0.4.0 gave three `computation_version`s one too low: in 0.4.0 `series
  homogeneity` has 5, `series frequency` and `series seasonality` 4. Whoever compares a
  stored result with the number in the text, and not with `commands list`, keeps results
  that have to be computed again. All of them are one higher now (Fixed, below).
- The examples use `--return-periods-years`, and the example of an error has the reason the
  program gives, `out_of_range`.

### Names of options: one convention (Nogat AGI §3, DEV-8.2)

| Old | New | Commands |
|---|---|---|
| `--first-year`, `--last-year` | `--years`: `1991-2020`, `1991-`, `-2020`, `2024` | `series frequency`, `threshold-events`, `duration-curve`, `seasonality`, `harmonics` |
| `--years` (the years of the values) | `--value-years` | `series trend`, `homogeneity` |
| `--directions` | `--directions-deg` | `series rose`, `mean-vector` |
| `--exceedance-percents` | `--exceedances-percent` | `series duration-curve` |
| `--return-periods` | `--return-periods-years` | `series frequency` |

- The old names work until 0.6.0 in the command line, `run_command`, MCP and REST; each
  use says so (`deprecated`). `inputs` of a result has the new names.
- `series homogeneity` keeps `first_year` and `last_year` until then: its `years` were
  those of the values, and one name cannot mean both at once.
- `statystyk.series_frequency` takes `years` in place of `first_year` and `last_year`,
  and `return_periods_years` in place of `return_periods`; the old names work until 0.6.0
  with a `DeprecationWarning`.
- `details.reason` of a wrong option is one the tools share: `missing_option`,
  `wrong_type`, `out_of_range`, `not_allowed`.
- `--attribution` takes a line per flag and never splits it at commas.
- A person at the command line reads the notices and the errors in Polish or English
  (`--lang`); the notices go to stderr.
- No result changes.
- **From the framework, Szkarpawa 0.8, in every interface:**
  - an option of one value given twice is refused (`repeated_option`, exit 2); the last value won
    without a word. Give it once;
  - `config show --json`: a setting has `name` in place of `detail`, its source is `env` in place of
    `environment`, and a credential has no `present`. Read `name` and the credential's `state`;
  - an unknown group or command is `validation_error`, `unknown_command`, exit 2; it was `not_found`,
    exit 3. Branch on the reason, not on the exit code.

### Fixed

- **`series frequency` says that the intervals of a Pearson III fit by `mle` are too
  narrow in a long sample too** (`narrow_intervals`) when its skewness lies between -1.41
  and 1.41. The formula of KZGW (2017, eq. 3.27) holds the bound of the distribution at
  its estimate; at a skewness of 0 the 0.95 interval holds the 100-year value in 85 % of
  the samples and the 1000-year one in 73 %, however long they are. The notice came below
  60 values only. The numbers do not change; releases up to 0.4.0 are affected. The
  bootstrap intervals of `l_moments`, the default, are not.
- The JSON of Obserwator's `series export --format json` (`obserwator-series-export/1`) loads
  as its CSV does, with the units and the providers' lines. The options said „CSV or JSON” of
  that export, but its JSON was refused (`data_error`, `shape`).
- What a file says against its use is no longer passed over
  ([ADR-006](docs/decisions/006-what-a-file-says-against-its-use.md)); every release so far
  did:
  - `series frequency` refuses a `hydrolog-series/1` of annual minima (`annual_minima`),
    which it fitted as maxima.
  - `series rose` and `series mean-vector` refuse directions in another unit than degrees
    (`wind_direction [rad]`, `unit_mismatch`), which they read as degrees.
  - The notice `several_values_a_year` of `series frequency` and `series homogeneity`: a
    daily file without `date_column`, whose every day was taken as an annual maximum.
  - The notice `rows_not_in_time_order` of `series trend` and `series homogeneity`: a file
    sorted from the newest year gives the trend the wrong sign unless `year_column` or
    `date_column` is given.
  - A column with decimal points and a number such as `1,234` is refused
    (`thousands_separator`); it was read as 1.234.
- `computation_version` rises by one for every command; no other number changes.

### Changed

- The code between two releases carries the development version `0.5.0.dev0` (Nogat REL-1.1); it
  called itself 0.4.0, a release it is not. The install commands of the documents name the
  last release until the next one.

## [0.4.0] - 2026-12-24

### Added

- The settings `port`, `hosts` and `job_limit` of `statystyk server`, and the keys of its
  clients (Nogat AGI-6.13): `keys/statystyk-front.key` or the file
  `STATYSTYK_FRONT_KEY_FILE` names. `config show` gives each credential's `state`,
  `files`, `source` and `hidden`.
- `series mean-vector` takes `calm`, the calm threshold of `series rose`, and returns
  `calm`, `calm_count` and `calms_without_direction`.
- Notices that say when a result needs care: `serial_correlation` (`series trend`,
  `series homogeneity`: the values are not independent, so the tests reject too often),
  `pettitt_cannot_reject` (`series homogeneity`: the series is too short for Pettitt's
  test at `alpha`) and `directions_in_tens` (`series rose`: directions in tens of degrees
  fill the sectors unevenly). The formula `lag_one_correlation` is behind the first.
- USAGE, "Reading a test": what a p-value does not say, independence, short series and
  the choice of the split.
- `ad_inconclusive_levels` of each fit of `series frequency` and the notice
  `ad_critical_values_inflated`: the levels at which an A² below its critical value is no
  acceptance of the fit, which for Pearson III and Weibull are often all.
- The notice `narrow_intervals` (`series frequency`): the maximum-likelihood intervals of a
  GEV, Pearson III or Weibull fit to fewer than 60 values are too narrow.
- `usable_years`, `record_cut_years`, `annual_extremes`, `MIN_YEAR_DAYS` and their results
  `UsableYears`, `AnnualExtremes`, `YearDays` and `YearLeftOut` in `statystyk.__all__`: which
  hydrological years have annual values, one rule for the tools.
- `fit_l_moments` in `statystyk.__all__`, which Hydrolog's tests compare with, and
  `tens_in_sectors`, which tells of directions in tens that favour some sectors of a rose.
- Szkarpawa's contract suite runs on Statystyk (`tests/contract/test_tool_contract.py`):
  the error of every command on the command line (Nogat ERR-3), the MCP server and the
  OpenAPI document against the catalog (AGI-5.13, AGI-6.6), the library (AGI-7.1)
  and the server against Tuga's conformance suite (AGI-6.13).

### Changed

- **A hydrological year of a daily series counts from 300 days with a value** in `series
  frequency`, `series homogeneity` and `series seasonality`; it needed every day. The option
  `min_year_days` moves the limit, `366` asks for every day as before. A year that the
  record begins or ends inside still never counts. The years used with missing days come
  with their days (`years_with_missing_days`), and a year left out with a higher maximum
  than every year used is named (`extreme_left_out`). The notice `incomplete_years` gives
  way to `record_cuts_years` and `short_years_left_out`; the field stays. The default is
  wider than the limits in use (WMO-No. 1029 reports 5 or 10 % of missing days; KZGW 2017
  has no rule), and neither source asked for complete years, as the texts said. To do: set
  `366` for a study that needs whole years, and compute stored
  results of series with gaps again ([ADR-005](docs/decisions/005-how-complete-a-year-must-be-to-count.md)).
- **A year of IMGW-PIB's half-years left out for a missing half is told** in `series
  frequency`, `series homogeneity` and `series seasonality`: the notice
  `years_with_one_half_left_out` names these years, and `extreme_left_out` each whose known
  half-year is above every year used (for minima: below), with its value and date;
  `days_with_data` is then `null`. They were left out without a notice. The results do not
  change. The message of `extreme_left_out` no longer gives the days, which stay in its
  details.
- **`statystyk server` listens on `127.0.0.1:8071`**, the port Nogat's registry gives
  Statystyk (HUB-2.10), instead of 8070, which is Hydrolog's. To do: open the new address,
  or keep the old one with `--port`, `STATYSTYK_PORT` or `port` in `[statystyk]`.
- **The run key of the server comes from a file only** (Nogat DEV-13.1). To do: move it to
  `~/.config/nogat/keys/statystyk-api.key`, mode `0600`, or to the file
  `STATYSTYK_API_KEY_FILE` names, and unset `STATYSTYK_API_KEY`, which now stops the
  server and `config show`; a blank `STATYSTYK_API_KEY_FILE` stops them too.
- The server is that of Szkarpawa 0.7.0, whose CHANGELOG lists each
  change: it answers `403` for a host that is not `localhost`, a loopback address,
  `--host` or in `hosts`, `429` above 300 requests of a client in 60 s, and `api` of
  `nogat-server/1` is relative (`../v1`). To do: name a public name, a container's name
  or the address behind `--host 0.0.0.0` in `hosts`; raise `request_limit` for a client
  that sends more.
- **`series mean-vector` counts calms without a direction as vectors of length 0**; they
  were left out as missing. The mean and the resultant magnitude of such a series are
  lower, by the share of its calms without a direction; the direction and the steadiness
  are the same. A magnitude of 0 is always a calm. A pair with a missing direction and a
  magnitude that is no calm stays missing.
- **A provider's code of a gap is refused** in every series, the half-years and the
  magnitudes of pairs: IMGW-PIB's 99999.999, 9999 (a column `H` in cm) and 99.9 (`T` in
  degC), GRDC's -999 (`Q`, or a series of an unnamed variable without other negative
  values). They were computed with. The error is `validation_error` with `details.reason`
  `gap_code`, the count and the first date. To do: leave the cell empty (`null` inline)
  where there is no value ([ADR-004](docs/decisions/004-codes-of-a-gap-and-what-a-fit-may-claim.md)).
- The notices `outside_support` and `ks_test_approximate` say when a low K-S or A² is no
  acceptance of a fit.
- `computation_version` 5 for `series homogeneity`, 4 for `series frequency` and `series
  seasonality`, 3 for `series mean-vector`, `series rose` and `series trend`, 2 for the other
  commands of a series: compute stored results again. Numbers change in `series
  mean-vector` and, for a daily series with gaps, in the first three; the others change
  notices, fields and errors.
- The install commands of the README, USAGE and the agent guides name the
  release that runs (they named `v0.2.1`); the contract suite compares them with it.
- Statystyk imports only Szkarpawa's public names (Nogat AGI-7.1); it needs
  Szkarpawa 0.7.0, whose changes come with it: a page of `commands schema` ends
  before 20,000 characters.
- The description of `aggregate daily` is within the 600 characters an MCP tool has.
- Szkarpawa is pinned at its release tag `v0.7.0` (Nogat REL-5.3).

### Fixed

- FORMULAS, `annual_duration_curves`: a year with a missing day is no longer said to be
  left out as for the annual extremes, which take years from 300 days.
- The documentation of the homogeneity tests no longer recommends Pettitt's
  `change_point_year` as `split_year`: the p-values of the other two tests are then too
  small.
- FORMULAS: the step of the harmonics' time at the turn of a leap year (0.25 days, not
  1.25), and the mean date of single leap-year dates from March to August, one day late.

### Documentation

- The README links the Polish handbook of applied hydrology in Hydrolog's repository,
  which explains the formulas of Statystyk.

## [0.3.0] - 2026-12-23

### Added

- The library API other tools import, public in `statystyk.__all__` and imported from
  `statystyk` itself (Nogat AGI-7.1): `TOOL`, `EmpiricalFrequency`,
  `LowFlowEmpiricalFrequency`, `compute_plotting_positions`,
  `compute_non_exceedance_positions`, `exceedance_values`, `FittedParameters`,
  `fit_maximum_likelihood`, `gev_quantiles`, `ConfidenceInterval`,
  `confidence_levels`, `interval_entries`, `intervals_not_computed`,
  `quantile_interval_delta`, `threshold_runs`, `mean_vector`, `rose`,
  `sector_indices`, `check_bounds`, `joint_frequency`, `series_frequency`,
  `FrequencyResult` and `NOTICES`. Each is loaded on first use, so importing the
  package still loads no numerical library; `tests/contract/test_public_api.py` keeps
  their behaviour. The modules they live in stay private.
- `interface/`, the snapshot of Statystyk's public interfaces (Nogat AGI-4.5): its
  catalog, command line, MCP tools, OpenAPI and routes, library, configuration
  defaults and error codes, written by Szkarpawa (`uv run python -m
  szkarpawa.testing.interface write --tool statystyk.tool:TOOL --directory
  interface`); the gate fails while it is stale
  (`tests/contract/test_interface_snapshot.py`).

### Changed

- Statystyk takes Szkarpawa's formula checks, `FORMULA_ERRORS` and `JsonResultMixin`
  from `szkarpawa`, not from its private `_formulas` and `_serialization` (needs
  Szkarpawa 0.6.0).
- Szkarpawa is pinned at its release tag `v0.6.0` (Nogat REL-5.3).

## [0.2.2] - 2026-12-18

### Changed

- The working documents (progress note, plans) are kept outside the repository and the
  documentation is neutral (Nogat ECO-116, DOC-1.9).

## [0.2.1] - 2026-12-08

A patch that only re-pins Szkarpawa to `v0.4.0` (a command replaced by another
program's command, for Hydrolog `0.14.0`'s aliases), so that Statystyk installs beside
the tools on Szkarpawa `0.4.0`: one environment holds one Szkarpawa. Statystyk
declares no `replaced_by`; its catalog, interfaces and results are unchanged. A hotfix
from `v0.2.0` by Nogat REL-2.4. A tool pins
`statystyk @ git+https://github.com/Daldek/Statystyk@v0.2.1` (Nogat REL-5.1).

### Changed

- Szkarpawa `v0.3.0` → `v0.4.0` in the dependencies and the extras `mcp`, `server` and
  `all`; `uv.lock` updated.

## [0.2.0] - 2026-12-07

The direction rose, the mean vector and the joint frequency table for Meteorolog and
Oceanolog; new public API, so a minor (REL-1.1). Still on Szkarpawa `v0.3.0`. A tool
pins `statystyk @ git+https://github.com/Daldek/Statystyk@v0.2.0` (Nogat REL-5.1).

### Added

- The direction rose, the mean vector and the joint frequency table, the statistics
  Meteorolog (the wind) and Oceanolog (currents, waves) share
  ([ADR-002](docs/decisions/002-direction-rose-mean-vector-joint-frequency.md)):
  - `series rose`: pairs of direction and magnitude by equal direction sector (sector
    0 centred on north, closed on its anticlockwise edge; 4 to 360 sectors, 16 by
    default) and magnitude class `[b_k, b_k+1)` (`bounds`, the last class open), calms
    below `calm` counted apart whatever their direction, shares of all pairs, the
    prevailing sector; `convention` `from` or `to` names the result;
  - `series mean-vector`: the mean east and north components, the resultant
    direction and magnitude, the mean magnitude and the steadiness (persistence);
    unit vectors without magnitudes;
  - `series joint-frequency`: the joint table of two magnitudes by class (the scatter
    table of wave height and period) with its margins;
  - each with `computation_version` 1, a result schema `statystyk-series-<verb>/1` and
    its reference corpus (22 cases).
- The Python modules `statystyk.directions` (`rose`, `mean_vector`, `sector_indices`,
  the Tier A formula `resultant_vector`) and `statystyk.joint` (`joint_frequency`,
  `class_indices`, `check_bounds`), and `statystyk.catalog.inputs.load_columns`, which
  reads several numeric columns inline or from one file.

## [0.1.0] - 2026-12-07

The first release of Statystyk: the general statistics of a series cut from Hydrolog
`0.12.0` (`cf9e0e1`) with their git history, on the framework Szkarpawa `v0.3.0`
([ADR-001](docs/decisions/001-the-cut-from-hydrolog.md)). On the inputs they share,
its results equal Hydrolog `0.12.0`'s. A tool depends on it by this tag, `statystyk @
git+https://github.com/Daldek/Statystyk@v0.1.0` (Nogat REL-5.1). An individual
release by Nogat REL-2.1.

### Added

- Nine commands, each with `computation_version` 1 and a result schema
  `statystyk-<group>-<verb>/1`, from the CLI (`statystyk`), the MCP server
  (`statystyk mcp`), the REST server (`statystyk server`, `/api/v1/<group>/<verb>`)
  and Python (`statystyk.run_command`):
  - `series frequency`: quantiles of annual maxima for return periods (GEV,
    log-normal, Pearson III, Weibull; maximum likelihood, moments, L-moments, least
    squares) with their intervals and goodness of fit;
  - `series trend`: the Mann-Kendall test with Sen's slope and its interval;
  - `series homogeneity`: Mann-Whitney U, two-sample Kolmogorov-Smirnov and Pettitt,
    with the parts before and after the split;
  - `series harmonics`: harmonics of the annual cycle of a daily series;
  - `series seasonality`: the mean date and concentration of annual maxima or minima;
  - `series threshold-events`: events and days above or below a threshold;
  - `series duration-curve`: the duration curve with class counts, the modal class and
    the interval of the median annual curve;
  - `aggregate daily`: statistics per day of the hydrological year;
  - `aggregate monthly`: monthly statistics with the confidence interval of the mean.
- The framework's commands `config show` and `commands list|schema|guide|batch`, the
  envelope `statystyk-result/1`, the error document `statystyk-error/1` and the
  settings `STATYSTYK_*` (Szkarpawa).
- The Python modules `statystyk.frequency`, `extremes` (`FrequencyAnalysis`),
  `intervals`, `homogeneity`, `stationarity`, `harmonics`, `seasonality`, `events`,
  `duration`, `aggregates` (the daily and monthly statistics and the four estimators:
  standard deviation, coefficient of variation, skewness, interval of the mean),
  `half_years` (`HalfYearPart`, `HalfYearValues`, `HalfYearExtremes`,
  `annual_extremes_from_half_years`, `has_values`), `operations` (one function per
  command) and `catalog.inputs` (`Series`, `SeriesColumns`, `Table`, `read_table`,
  `load_series`, `load_half_years`).
- Inputs: values inline, CSV and JSON tables (an Obserwator export loads unchanged),
  `hydrolog-series/1` alone or in a `nogat-handoff/1`, and IMGW-PIB's half-year
  characteristics (`half_year_file`, `half_years`, `parameter`) for `series frequency`,
  `series homogeneity` and `series seasonality`; a dated series is read by
  hydrological years (1 November to 31 October).
- The reference corpus `tests/reference/<group>/<verb>.json`, which guards the
  computation versions (`szkarpawa.testing.corpus`, Nogat CMP-2.9): 96 cases, six of
  `series frequency` flagged `iterative` (their fits call an iterative optimizer, so
  their floats are compared within 1e-6 across machines, the others within 1e-12).
- `AGENTS.md`, `llms.txt` and the block for a consumer's `AGENTS.md`, generated from the
  catalog (`statystyk commands guide`).

### Changed (from Hydrolog `0.12.0`)

- Command names (option A in AGI-3.1's shape, ADR-001): `stats flood-frequency` →
  `series frequency`, `stats mann-kendall` → `series trend`, `stats homogeneity` →
  `series homogeneity`, `stats harmonics` → `series harmonics`, `stats seasonality` →
  `series seasonality`, `stats threshold-events` → `series threshold-events`,
  `stats duration-curve` → `series duration-curve`, `stats daily` → `aggregate daily`,
  `stats monthly` → `aggregate monthly`; the operation ids
  (`statystyk_<group>_<verb>`), the operations (`series_frequency`, ...,
  `aggregate_monthly`), the result schemas (`hydrolog-stats-flood-frequency/1` →
  `statystyk-series-frequency/1`, ...) and the routes follow. Statystyk has no alias
  of the former names; Hydrolog maps `hydrolog stats <old>` to them through `0.14.x`.
- `series trend` has the option `method`, whose one choice and default
  `mann_kendall` gives Hydrolog's result unchanged.
- `hydrolog.statistics.FloodFrequencyAnalysis` is `statystyk.extremes.FrequencyAnalysis`
  and `hydrolog.operations.FloodFrequencyResult` is
  `statystyk.operations.FrequencyResult`; the other modules keep their names under
  `statystyk` (`hydrolog.statistics.characteristic` is `statystyk.aggregates` and
  `statystyk.half_years`).
- `statystyk.seasonality.half_year_extremes` takes the annual extremes from
  `annual_extremes_from_half_years` instead of Hydrolog's
  `characteristic_values_from_half_years`, which stays in Hydrolog; the extremes and
  their dates are the same.
- Errors are Szkarpawa's classes (`statystyk.SzkarpawaError` for `HydrologError`),
  with the same codes, exit codes and details.

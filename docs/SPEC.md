# Statystyk — specification

**Date:** 2026-12-13
**Status:** living specification of version `0.6.1` (tag `v0.6.1`, 2026-12-29): the
general statistics cut from Hydrolog `0.12.0`;
decisions: [DECISIONS.md](DECISIONS.md); usage: [USAGE.md](USAGE.md); formulas:
[FORMULAS.md](FORMULAS.md) (generated from the specs).
**Dependency:** Szkarpawa `v0.9.1` (git tag, Nogat REL-5.1): the `Tool` declaration,
the catalog and dispatch, the envelope `statystyk-result/1`, the error registry, the
CLI, the MCP and REST servers, the guides, the formula machinery and
`szkarpawa.testing` (corpus, formulas). NumPy and SciPy for the computations.
**Standard:** Nogat 1.8 (DEVELOPMENT_STANDARDS, AGENT_INTERFACE, COMPUTATIONS).

Document conventions: names of the code, options and fields in `code`; „ADR-001” is
Statystyk's record, „ADR-00NN” (four digits) Hydrolog's, inherited; „CMP-”, „AGI-”,
„DEV-”, „ECO-” are Nogat's requirements and decisions.

## 1. Purpose and users

### 1.1 Problem

Hydrolog `0.12.0` held the general statistics of a series (frequency, trend,
homogeneity, harmonics, seasonality, threshold events, duration curves, daily and
monthly statistics) beside its hydrology. Obserwator calls them for every station's
series, and meteorology (Meteorolog) and oceanography (Oceanolog) need the same
statistics without Hydrolog's domain. Nogat ECO-105 makes them a tool of their own that
the domain tools use and that uses no domain.

### 1.2 Purpose

Statystyk computes the general statistics of a series, offline, from numbers or local
files, through four interfaces with one catalog (Python, CLI, MCP, REST). Its results
for the moved commands equal Hydrolog `0.12.0`'s on the same inputs, and
each command publishes a `computation_version` so that stored results can be carried
across releases (CMP-2.9).

### 1.3 Boundaries

Statystyk is not:

- a source of data: it fetches nothing (Obserwator exports series, Archiwista hands
  them off);
- a hydrological tool: the characteristic values WQ to NNQ, low flows and their
  sequences, baseflow, the regime, signatures, runoff volumes, rating curves and
  everything about watersheds stay in Hydrolog ([ADR-001](decisions/001-the-cut-from-hydrolog.md));
- a meteorological one: precipitation, SPI, spells, temperature and snow statistics
  are Meteorolog's;
- a store: it writes no file but the one named by `--output` of `commands guide` and
  `commands batch`, and keeps no cache;
- a GUI: people use Hydrolog's or Obserwator's.

Two domain traces are kept on purpose ([ADR-001](decisions/001-the-cut-from-hydrolog.md)): IMGW-PIB's half-year inputs of
three commands and the hydrological year (1 November to 31 October) of dated series.

### 1.4 Users and modes

| User | Mode |
|---|---|
| An engineer or researcher | CLI, Python |
| An AI agent | MCP (`statystyk mcp`), CLI with `--json`, the guides `AGENTS.md`, `llms.txt` |
| Obserwator | its registry runs `statystyk series ...` and stores the envelopes |
| Hydrolog | its statistics use the library; its GUI serves the REST API |
| Meteorolog, Oceanolog | the library (`statystyk.<module>`) |
| A web client, Latarnik | REST (`statystyk server`) |

## 2. Glossary

| Term | Meaning |
|---|---|
| Hydrological year | 1 November to 31 October, named after the year in which it ends |
| Year that counts | a hydrological year with a value on at least `min_year_days` days (300) that the record neither begins nor ends inside ([ADR-005](decisions/005-how-complete-a-year-must-be-to-count.md)) |
| Annual maxima (minima) | the largest (smallest) value of each year that counts, or of each year of IMGW-PIB's half-years |
| Half-years | IMGW-PIB's characteristics of the winter (XI–IV) and summer (V–X) half-year of each year: minimum, mean, maximum, with dates (`pl.imgw.hydro_semiannual`) |
| Envelope | the document `statystyk-result/1` a command returns |
| Result schema | the id of a command's document, `statystyk-<group>-<verb>/1` |
| Notice | a non-fatal warning in the envelope, `{level, code, message, details}` |
| Formula spec | the declaration of a formula (Tier A) or a calendar or run (Tier B) by Nogat's computation standard, with its version |
| Computation version | an integer per command, raised whenever its result for the same input can change (CMP-2.9) |
| Reference corpus | recorded cases per command with their canonical results, `tests/reference/` |
| Providers' lines | `attribution` and `terms_notice`, the lines a data provider's terms require (DEV §20) |

## 3. Use cases

- **UC-01. Frequency of a station's floods.** An Obserwator export of daily discharge →
  `series homogeneity` (is the sample homogeneous?) → `series frequency` (quantiles of
  `T` = 10, 50, 100 years with 95 % intervals; the best distribution by AIC).
- **UC-02. Trend of annual values.** Annual maxima with their years → `series trend`
  (Mann-Kendall, Sen's slope per year with its interval).
- **UC-03. Season of floods.** IMGW-PIB's half-years → `series seasonality` (mean date,
  concentration, winter and summer shares).
- **UC-04. Regime of a series.** A daily series → `series harmonics`, `aggregate
  daily`, `aggregate monthly`, `series duration-curve`.
- **UC-05. Exceedances.** A daily series and a threshold → `series threshold-events`
  (events, days beyond, per year).
- **UC-06. A registry of results.** Obserwator stores envelopes and recomputes a result
  only when the command's `computation_version` differs from the stored one (C3).
- **UC-07. An agent.** Discovers the commands (`commands list`, `commands schema`),
  checks, runs, reads `result` and `notices` (AGI-8).

## 4. Commands

Every command has a `computation_version`, which `statystyk commands schema` gives
([ADR-003](decisions/003-calms-in-the-mean-vector-and-notices-of-a-tests-assumptions.md),
[ADR-004](decisions/004-codes-of-a-gap-and-what-a-fit-may-claim.md), [ADR-005](decisions/005-how-complete-a-year-must-be-to-count.md)), refuses a provider's code of a gap (`gap_code`), and has a route
`/api/v1/<group>/<verb>` (`POST` for the analyses) and the errors `validation_error`,
`not_found`, `data_error`, `calculation_error` and `forbidden`. Every analysis takes the
providers' lines as `attribution` (a list of lines) besides those of its input. The
input of a series is one of the groups below (the catalog's `one_of`): inline
values, or a file with its columns, or IMGW-PIB's half-years.

### 4.1 `series frequency` (Hydrolog's `stats flood-frequency`)

- **Input:** `values` (annual maxima, or daily values with `dates`), or `input_file`
  with `value_column` (and `date_column` for a daily series), or `half_year_file` /
  `half_years` with `parameter` (`Q`, `H`); `years` of the period.
- **Options:** `distribution` (`all`, `log_normal`, `gev`, `pearson3`, `weibull`;
  default `all`), `fit_method` (`mle`, `moments`, `l_moments`, `least_squares`, `all`;
  default `l_moments`), `return_periods_years` (each > 1; default 2, 5, 10, 20, 50, 100,
  500, 1000), `confidence_level` (one or a list in (0, 1); default 0.95),
  `min_year_days` (1 to 366; default 300: the days with a value of a year that counts,
  wider than the limits in use; 366 for a study that needs whole years).
- **Result `statystyk-series-frequency/1`:** `n_years`, `annual_maxima`,
  `hydrological_years`, `incomplete_years` (left out), `years_with_missing_days` (used,
  with their days), `source`, `fit_method`,
  `best_distribution` (lowest AIC), `distributions[]` (`distribution_name`,
  `fit_method`, `parameters`, `return_periods`, `quantiles`, `densities`,
  `exceedance_probabilities`, `ks_statistic`, `ks_p_value`, `ks_valid`,
  `ad_statistic`, `ad_critical_values` (L-moments fits only, by a parametric
  bootstrap, ADR-0048), `ad_inconclusive_levels` (the levels at which an A² below the
  critical value is no acceptance, [ADR-004](decisions/004-codes-of-a-gap-and-what-a-fit-may-claim.md)), `aic`, `intervals[]` with `confidence_level`, `ci_method`,
  `ci_lower`, `ci_upper`, `ci_samples`), `empirical` (`values_sorted`,
  `exceedance_prob`, `return_periods`).
- **Rules:** the annual maxima of a daily series come from the hydrological years that count (`min_year_days`);
  the estimators refuse a sample by the preconditions of their specs and a distribution
  that cannot be fitted is left out with a notice (ADR-0021, ADR-0055); intervals by a
  bootstrap for L-moments and the delta method for maximum likelihood, none for
  moments and least squares (ADR-0074). Typical range: at least 30 years (KZGW 2017).
- **Notices:** `short_record` (< 30 years), `small_sample` (< 10), `ks_test_approximate`,
  `distribution_left_out`, `outside_support`, `ad_critical_values_inflated`,
  `narrow_intervals`, `interval_not_computed`, `missing_values_removed` and those of the
  years: `record_cuts_years`, `short_years_left_out`, `years_with_missing_days`, for the
  half-years `years_with_one_half_left_out`, and `extreme_left_out`.

### 4.2 `series trend` (Hydrolog's `stats mann-kendall`)

- **Input:** `values` (3 to 5,000, in time order) with optional `value_years`, or
  `input_file` with `value_column` and optional `year_column`.
- **Options:** `alpha` (default 0.05), `method` (`mann_kendall`, the one choice and
  default; Hydrolog's result unchanged).
- **Result `statystyk-series-trend/1`:** `s_statistic`, `var_s` (with the correction
  for ties), `z_score`, `p_value`, `p_value_method` (`exact` below 10 values,
  `normal` otherwise, ADR-0049), `trend_detected` (`p_value` < `alpha`),
  `trend_direction`, `significance_level`, `sen_slope`, `sen_intercept`,
  `sen_slope_lower`, `sen_slope_upper` (the interval of 1 − `alpha`; `null` below 10
  values).
- **Notices:** `missing_values_removed`, `serial_correlation` (the lag-1 correlation of
  the values less Sen's line is above the limit of independent values, formula
  `lag_one_correlation`).

### 4.3 `series homogeneity` (Hydrolog's `stats homogeneity`)

- **Input:** as `series frequency`, and `value_years` or `year_column` for annual
  values; its period is `years`.
- **Options:** `split_year` (the first year of the second part; default: the first
  `n // 2` values form the first part), `alpha` (default 0.05), `min_year_days` (4.1).
- **Result `statystyk-series-homogeneity/1`:** `n_years`, `split_index`, `split_year`,
  `before` and `after` (`first_year`, `last_year`, `n`, `mean`, `median`; ADR-0079),
  `mann_whitney` and `kolmogorov_smirnov` (`statistic`, `p_value`, `homogeneous`),
  `pettitt` (also `change_point_index`, `change_point_year`), `significance_level`,
  `source`, `hydrological_years`, `incomplete_years`, `years_with_missing_days`.
- **Rules:** a test is homogeneous when its p-value is at least `alpha`; the K-S p is
  exact, but with ties only while the product of the parts' sizes is below 10,000; the
  Mann-Whitney p is exact when a part has at most 8 values and there are no ties, else
  normal (ADR-0022, ADR-0049).
- **Notices:** `homogeneity_rejected`, `pettitt_cannot_reject` (too few values for
  Pettitt's test at `alpha`), `serial_correlation` (as in `series trend`, of the values
  less the mean of each part around Pettitt's change point),
  `missing_values_removed` and those of the years as in 4.1.

### 4.4 `series harmonics` (Hydrolog's `stats harmonics`)

- **Input:** a daily series (`values` and `dates`, or `input_file` with
  `value_column` and `date_column`); `years` of the period.
- **Options:** `harmonics` (1 to 4; default 2).
- **Result `statystyk-series-harmonics/1`:** `n_harmonics`, `period_days` (365.25),
  `first_year`, `last_year`, `period_years`, `period` (`mean`, `harmonics[]` with
  `amplitude`, `phase_day` counted from 1 November and `explained_variance`,
  `r_squared`, `n_values`) and `years[]` (the same per year, with `year`).
- **Notices:** `short_years_left_out`, `years_without_fit`, `short_reference_period`.

### 4.5 `series seasonality` (Hydrolog's `stats seasonality`)

- **Input:** a daily series, or `half_year_file` / `half_years`; `parameter` (`Q`,
  `H`, `T`), `years` of the period.
- **Options:** `statistic` (`max`, `min`; default `max`), `min_year_days` (4.1).
- **Result `statystyk-series-seasonality/1`:** `statistic`, `parameter`, `source`
  (`daily`, `half_years`), `first_year`, `last_year`, `period_years`, `years[]`
  (`year`, `value`, `date`), `mean_day` (from 1 January), `mean_date`,
  `concentration` (0 to 1), `winter_share`, `summer_share`, `incomplete_years`,
  `years_with_missing_days`.
- **Rules:** a daily series gives the years that count (`min_year_days`); the extreme of the half-years
  is the larger maximum (the winter one on a tie) or the smaller minimum, dated by its
  half-year (`statystyk.half_years.annual_extremes_from_half_years`).
- **Notices:** `undated_extremes`, `short_reference_period` and those of the years as in 4.1.

### 4.6 `series threshold-events` (Hydrolog's `stats threshold-events`)

- **Input:** a daily series; `years` of the period.
- **Options:** `threshold` (required, in the unit of the series), `direction`
  (`above`: values ≥ threshold, default; `below`: values < threshold),
  `min_duration_days` (default 1), `max_gap_days` (default 0).
- **Result `statystyk-series-threshold-events/1`:** the options, `first_year`,
  `last_year`, `period_years`, `n_days`, `n_missing_days`, `days_beyond`, `n_events`,
  `max_duration_days`, `events[]` (`start_date`, `end_date`, `duration_days`,
  `days_beyond`, `missing_days`, `peak`, `peak_date`, `hydrological_year`,
  `open_start`, `open_end`), `years[]` (`year`, `days_beyond`, `n_events`,
  `days_with_data`, `days`).
- **Rules:** an event counts in the year in which it starts.

### 4.7 `series duration-curve` (Hydrolog's `stats duration-curve`)

- **Input:** a daily series; `years` of the period, `month` (1 to 12).
- **Options:** `exceedances_percent` (default 1, 5, 10, 30, 50, 70, 90, 95, 99),
  `bin_method` (`width`, `log`; default `width`), `bin_width` (default 10),
  `bin_count` (default 40), `confidence_level` (default 0.95).
- **Result `statystyk-series-duration-curve/1`:** `first_year`, `last_year`,
  `period_years`, `month`, `n_values`, `min`, `max`, `mean`, `median`,
  `exceedances_percent`, `values`, `curve_exceedances_percent`, `curve_values`,
  `bin_method`, `bin_width`, `bin_count`, `classes[]` (`lower`, `upper`, `days`,
  `share_percent`, `days_with_higher`, `days_with_lower`, `months`), `modal_class`,
  `annual_median_values`, `intervals[]` (of the median annual curve: order statistics
  of the complete years, ADR-0074).
- **Notices:** `interval_not_computed`, `short_reference_period`.

### 4.8 `aggregate daily` (Hydrolog's `stats daily`)

- **Input:** a daily series.
- **Result `statystyk-aggregate-daily/1`:** `day_of_year`, `min_values`,
  `mean_values`, `median_values`, `max_values`, `count`, per day of the hydrological
  year over all years; days without values are not in the arrays.

### 4.9 `aggregate monthly` (Hydrolog's `stats monthly`)

- **Input:** a daily series with values in all twelve months (else
  `calculation_error`).
- **Options:** `confidence_level` (default 0.95).
- **Result `statystyk-aggregate-monthly/1`:** `months`, `min_values`, `mean_values`,
  `median_values`, `max_values`, `std_values`, `cv_values`, `skewness_values`,
  `ci_lower`, `ci_upper` (Student's t on the yearly means of the month, ADR-0049; a year
  whose month lacks 11 or more days or 5 in a row is left out, WMO-No. 1203, 4.4.1),
  `confidence_level`.
- **Notices:** `single_value_month`, `single_year_month`, `short_months_left_out`.

### 4.10 `series rose` (new in `0.2.0`, ADR-002)

- **Input:** `directions_deg` and `magnitudes` inline, or `input_file` with
  `direction_column` and `magnitude_column`.
- **Options:** `bounds` (required; strictly increasing, at least 0), `sectors` (4 to
  360, default 16), `calm` (default none), `convention` (`from`, `to`; default
  `from`).
- **Result `statystyk-series-rose/1`:** `convention`, `sectors`, `sector_width`,
  `sector_centres`, `sector_edges`, `class_bounds`, `counts` and `shares` (sector ×
  class), `sector_counts`, `sector_shares`, `class_counts`, `class_shares`, `calm`,
  `calm_count`, `calm_share`, `total`, `missing`, `prevailing_sector`,
  `prevailing_direction`.
- **Rules:** sector 0 centred on north, each closed on its anticlockwise edge, 360 is
  north; a direction outside [0, 360] of a pair that is not a calm is refused; class
  `[b_k, b_k+1)`, the last open, a non-calm magnitude below `b_0` refused; a magnitude
  below `calm` is a calm whatever its direction; shares of all pairs counted, calms
  included. A column in another unit than degrees is refused (`unit_mismatch`).
  **Notices:** `missing_values_removed`, `directions_in_tens` (every
  direction in a sector is a multiple of 10 degrees, the sectors' width is not).

### 4.11 `series mean-vector` (new in `0.2.0`, ADR-002)

- **Input:** `directions_deg` (with optional `magnitudes`) inline, or `input_file` with
  `direction_column` (and optional `magnitude_column`).
- **Options:** `calm` (as in `series rose`; default none, not without magnitudes),
  `convention` (`from`, `to`; default `from`).
- **Result `statystyk-series-mean-vector/1`:** `convention`, `unit_vectors`, `calm`,
  `mean_east`, `mean_north`, `resultant_direction` (`null` when every magnitude is
  0), `resultant_magnitude`, `mean_magnitude`, `steadiness` (`null` likewise), `count`,
  `calm_count`, `calms_without_direction`, `missing`. **Rules:** a magnitude below
  `calm`, or of 0, is a calm; one whose direction is missing or a code is a vector of
  length 0; any other pair with a missing value is left out. Formula
  `resultant_vector` (Tier A). **Notices:** `missing_values_removed`.

### 4.12 `series joint-frequency` (new in `0.2.0`, ADR-002)

- **Input:** `x_values` and `y_values` inline, or `input_file` with `x_column` and
  `y_column`.
- **Options:** `x_bounds`, `y_bounds` (required; strictly increasing, at least 0).
- **Result `statystyk-series-joint-frequency/1`:** `x_bounds`, `y_bounds`, `counts`
  and `shares` (x class × y class), `x_counts`, `y_counts`, `x_shares`, `y_shares`,
  `total`, `missing`. **Notices:** `missing_values_removed`.

### 4.13 The framework's commands

`config show`, `commands list`, `commands schema`, `commands guide` and `commands
batch` are Szkarpawa's, the same in every tool on it (AGI-2.4, AGI-3.8, DEV-18.6).

## 5. Inputs

| Input | Read by | Notes |
|---|---|---|
| `values`, `dates`, `value_years` | every analysis | inline; dates ISO `YYYY-MM-DD`, strictly increasing |
| CSV | `input_file` | comma or semicolon, a header row; a column found by its name without the unit (`Q` → `Q [m3/s]`); Obserwator's export unchanged, its attribution columns read as providers' lines |
| JSON table | `input_file` | records, columns or a list of numbers |
| `hydrolog-series/1` | `input_file` | columns `date` or `year` and the variable (ADR-0068) |
| `nogat-handoff/1` | `input_file` | its payload `hydrolog-series/1`; its `attribution` and `terms_notice` the lines of the run; another payload is refused (`handoff_payload`) |
| IMGW-PIB half-years | `half_year_file`, `half_years` | `frequency`, `homogeneity`, `seasonality`; `parameter` picks the columns (ADR-0030 of Hydrolog) |

Malformed input is `data_error` with `details.path` and `details.reason`; a path
outside the MCP server's `--allow-dir` is `forbidden`; the REST server refuses every
path option.

## 6. Architecture

```
statystyk/
├── tool.py         # TOOL: the Tool of Szkarpawa (groups, notices, ranges, formula modules, guide)
├── catalog/        # series.py, aggregate.py (Command, Option); inputs.py (readers); notices.py
├── operations/     # one function per command (series.py, aggregate.py, _analysis.py, _common.py)
├── frequency.py, extremes.py, intervals.py         # fits, FrequencyAnalysis, quantile intervals
├── stationarity.py, homogeneity.py                 # Mann-Kendall, Sen; the homogeneity tests
├── autocorrelation.py                              # the lag-1 correlation of a tested series
├── harmonics.py, seasonality.py, events.py, duration.py, aggregates.py, half_years.py
├── directions.py, joint.py                         # the rose and the mean vector; the joint table
├── _types.py, _hydrological_year.py                # plotting positions; the hydrological year
├── _formulas.py, _ranges.py, _warnings.py, _attribution.py
├── guide.py, _data/agents/                         # the guide's texts and templates
├── schemas/        # the JSON Schemas of the result documents (generated)
└── cli.py          # main(): szkarpawa.cli.main(TOOL)
```

Szkarpawa makes the Python functions (`statystyk.run_command`, ...), the CLI, the MCP
server and the REST server from `TOOL`; Statystyk adds no interface code of its own.
Every published name carries the prefix `statystyk` (`statystyk-result/1`,
`statystyk_<group>_<verb>`, `STATYSTYK_*`, `[statystyk]` of `nogat.toml`).

## 7. Computation standard

- **Formulas.** Each Tier A formula (an estimator, a test, a quantile function) is
  declared once by its `FormulaSpec` in the `SPECS` of its module, each Tier B
  formula (a calendar, a run) by its `TierBSpec` in `TIER_B`; `_formulas.FORMULA_MODULES`
  lists the modules and `DELEGATED` the computations left to SciPy with their smoke
  tests (CMP-2.4). [`docs/FORMULAS.md`](FORMULAS.md) and `formulas/<name>.toml` are generated from
  them (`scripts/generate_formulas.py`); the envelope's `formula_versions` names the
  version of each spec a run used (ADR-0063 of Hydrolog).
- **Generated tests.** `szkarpawa.testing.formulas` runs Nogat's range, type and
  property tests on each spec (CMP-6.5, CMP-6.9); frozen oracles (R's `lmomco`,
  `extRemes`, the trend and regime data sets) are in `tests/oracles/`; the simulated
  coverage of the intervals runs nightly, never in the gate (CMP-6.11).
- **Computation versions.** `computation_version` per command (C1); a moved command
  keeps its version. It is raised whenever the result or
  error for the same input and options can change: a formula, a default, input
  handling, a dependency's numerics; a new option whose default keeps the result
  needs none, a new output field does.
- **Reference corpus.** `tests/reference/<group>/<verb>.json` holds, per command, its
  version and cases with their canonical result and SHA-256 (C2,
  `szkarpawa.testing.corpus`). The check compares the values: non-float values must be
  identical, floats within the case's bound, a relative 1e-12, or 1e-6 for a case its
  recording author flags `iterative` (the six `series frequency` cases of iterative
  fits); the SHA-256 identifies the recording and is not compared. A changed result
  under an unchanged version fails the tests and names the command; a dependency
  update whose cases all hold may be recorded again without a bump, in a commit that
  names the dependency.

## 8. Settings

From the command-line option, `STATYSTYK_<KEY>`, `NOGAT_<KEY>`, `nogat.toml`
(`[statystyk]`, then `[nogat]`, at `NOGAT_CONFIG` or in the user config directory), then
the default (DEV-18.1): `lang` (`pl`), `log_level` (`warning`), `data_dir`, `state_dir`
(the REST server's logs in `<state_dir>/statystyk/logs`), and those of the REST server:
`port` (8071; only `STATYSTYK_PORT` or `[statystyk]`), `hosts` (none), `request_limit`
(300), `request_window` (60), `job_limit` (2). Credentials from key files only
(DEV-13.1): the server's run key, `keys/statystyk-api.key` or the file
`STATYSTYK_API_KEY_FILE` names, and the keys of its clients, `keys/statystyk-front.key`
or the file `STATYSTYK_FRONT_KEY_FILE` names. `config show` lists each with its source;
`.env.example` describes them.

## 9. Non-functional requirements

- Offline: no network request in any command.
- Deterministic: the same input and options give the same result on the same
  dependencies; the bootstrap intervals use fixed seeds.
- Machine output is English JSON (`NaN` and infinities as `null`); human output Polish
  by default, English with `--lang en`.
- Errors carry the codes of Nogat's registry, the same in Python, the CLI's exit code,
  MCP and REST.
- The guides `AGENTS.md` (at most 200 lines and 16 KiB) and `llms.txt` are generated
  from the catalog and compared byte for byte in the tests.
- Python 3.12 or newer; `mypy --strict` on `src/`; coverage at least 80 %.

## 10. Versions

`0.1.0` is the first release, tagged on 2026-12-07; `0.2.0` (2026-12-07) adds the
rose, the mean vector and the joint table ([ADR-002](decisions/002-direction-rose-mean-vector-joint-frequency.md)); `0.2.1` (2026-12-08) only re-pins
Szkarpawa `v0.4.0`; `0.2.2` (2026-12-18) re-pins `v0.5.0`; `0.3.0` (2026-12-23) makes
the library that other tools import public; `0.4.0` (2026-12-24) counts a hydrological
year from 300 days with a value; `0.5.0` (2026-12-26) gives the options the names of one
convention; `0.5.1` (2026-12-26) puts a mean date or a maximum at the start of the year on
that day, not on the last one; `0.5.2` (2026-12-26) reads a document under the former and
the present names of its fields; `0.6.0` (2026-12-27) writes the present names of the fields and takes the former names of options no more; `0.6.1` (2026-12-29) bounds the work a client of the server may ask for. Semantic versioning (REL-1.1):
in 0.y a minor release may break the interface. A new command, option or optional
result field is additive within a result schema's `/1` (AGI-4.1); a removed or renamed
one is a new schema version and a minor release of 0.y.

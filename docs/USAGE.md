# Statystyk: usage guide

Task-oriented guide to Statystyk's commands, their inputs, the Python modules behind
them and the interfaces. Installation and the first run are in the
[README](../README.md); what each command computes and returns, field by field, in
[SPEC.md](SPEC.md); the formulas with their sources in [FORMULAS.md](FORMULAS.md).

1. [Interfaces](#1-interfaces)
2. [Inputs](#2-inputs)
3. [The analyses](#3-the-analyses)
4. [The daily and monthly statistics](#4-the-daily-and-monthly-statistics)
5. [Results, notices and versions](#5-results-notices-and-versions)
6. [Python modules](#6-python-modules)
7. [Batches, MCP and REST](#7-batches-mcp-and-rest)
8. [Hydrolog's names](#hydrologs-names)

## 1. Interfaces

Every command exists four times, generated from one catalog by Szkarpawa:

| Interface | Form |
|---|---|
| CLI | `statystyk series frequency --input-file FILE --value-column Q --date-column date --json` |
| Python | `statystyk.run_command("series frequency", input_file=FILE, value_column="Q", date_column="date")` |
| MCP | the tool `statystyk_series_frequency` with the options as arguments (`statystyk mcp --allow-dir DIR`) |
| REST | `POST /api/v1/series/frequency` with the options as a JSON object (`statystyk server`) |

A CLI flag is the option name with `-` for `_`; lists are comma-separated
(`--return-periods 10,50,100`) and objects JSON text. `--json` prints the
`statystyk-result/1` envelope; without it the CLI prints a summary in Polish (`--lang
en` for English). `statystyk <group> <verb> --help` lists the options,
`statystyk commands schema --command "<name>"` gives them with units, bounds, rules
and examples, and `--check` validates a call without running it.

## 2. Inputs

### Values inline

`values` is a list of numbers in time order. Without `dates` it is a series of annual
values (`series frequency`, `series homogeneity` and `series trend` take annual maxima);
with `dates` (ISO `YYYY-MM-DD`, strictly increasing, as many as `values`) a daily
series. `series trend` and `series homogeneity` take `value_years` instead of dates, so that
Sen's slope is per year and `split_year` can be given.

```bash
statystyk series homogeneity --values 312,287.5,401.2,355.9,298.4,420.7,389.1,450.3,433.8,470.2 --value-years 2001,2002,2003,2004,2005,2006,2007,2008,2009,2010 --split-year 2006 --json
```

### Files

`input_file` names a CSV file (comma or semicolon, a header row) or a JSON file (a
list of records, an object of columns, a list of numbers). `value_column` names the
value column; the name without the unit in square brackets is enough (`Q` finds
`Q [m3/s]`). `date_column` names ISO dates of a daily series, `year_column` the years
of annual values. Obserwator's export of daily discharge loads unchanged:

```bash
obserwator series export --dataset pl.imgw.hydro_daily --station CODE --variables Q --format csv --output /data/q_daily.csv
statystyk series frequency --input-file /data/q_daily.csv --value-column Q --date-column date --json
```

A JSON file whose `schema` is `hydrolog-series/1` (Archiwista's series of a station) is
read as the two columns `date` or `year` and its variable (`Q`, `H`, `P`); the same
series inside Archiwista's hand-off `nogat-handoff/1` is read as well, with the
hand-off's `attribution` and `terms_notice` as the lines of the run (Hydrolog's
ADR-0068). Missing values (empty cells, `null`, `NaN`) are removed before the analysis
with the notice `missing_values_removed`.

Without `date_column` or `year_column` every value counts as the one of its year, in the
order of the rows. When a column `date`, `time` or `year` of the file says otherwise, the
notices `several_values_a_year` (`series frequency`, `series homogeneity`) and
`rows_not_in_time_order` (`series trend`, `series homogeneity`) tell it: name the column and
run again. A `hydrolog-series/1` of annual minima is refused by `series frequency`
(`annual_minima`), and a column of directions in another unit than degrees by `series rose`
and `series mean-vector` (`unit_mismatch`)
([ADR-006](decisions/006-what-a-file-says-against-its-use.md)).

A column with decimal points and a number such as `1,234` is refused
(`thousands_separator`): write numbers without a separator of thousands.

A provider's code of a gap is a number, not a missing value, and is refused
(`validation_error`, `details.reason` `gap_code`, with its count and first date):
IMGW-PIB's 99999.999 in any series, its 9999 in a column `H` in cm and 99.9 in a column
`T` in degC, GRDC's -999 in a column `Q` or in a series of an unnamed variable without
other negative values. Leave the cell empty, or `null`, where there is no value.

### IMGW-PIB's half-years

`series frequency`, `series homogeneity` and `series seasonality` also take IMGW-PIB's
half-year and annual characteristics, the dataset `pl.imgw.hydro_semiannual` that
Obserwator exports: `half_year_file` (CSV or JSON), or `half_years`, the same records
inline (for REST, which takes no path). `parameter` (`Q` or `H`; also `T` for
seasonality) picks their columns. The annual maximum of a year is the larger of the
winter (November to April) and summer (May to October) maxima, the annual minimum the
smaller of the minima. A year with one half-year only is left out, because the other may
hold its extreme: the notice `years_with_one_half_left_out` names these years, and
`extreme_left_out` each of them whose known half-year is above every year used (for minima:
below), with its value and date. Where the file gives no date, it is the interval of the
half-year (`2018-11-01/2019-04-30`).

```bash
obserwator series export --dataset pl.imgw.hydro_semiannual --station CODE --format csv --output /data/q_half_years.csv
statystyk series seasonality --half-year-file /data/q_half_years.csv --parameter Q --json
```

### Hydrological years

A dated series is read by hydrological years: 1 November to 31 October, named after
the year in which they end (the year 2024 runs from 1 November 2023). `years`
chooses the period, one range: `1991-2020`, `1991-`, `-2020` or `2024`; by default every
year with a value. A reference period shorter than 30 years adds the notice
`short_reference_period`.

**Which years have annual values** ([ADR-005](decisions/005-how-complete-a-year-must-be-to-count.md)).
The annual maxima (minima) of a daily series come from the years with a value on at least
`min_year_days` days, by default 300; `366` asks for every day. A year that the record
begins or ends inside never counts. The result and the notices say what was done:

- `incomplete_years` lists the years left out; the notices `record_cuts_years` and
  `short_years_left_out` say why;
- `years_with_missing_days` lists the years used that lack days, with their number of days.
  Such a maximum may be lower than the true one. The notice of the same name gives the
  lowest number;
- the notice `extreme_left_out` names a year left out whose maximum is above that of every
  year used, with its value and date. A flood was measured that the result does not know:
  lower `min_year_days`, or judge the year by hand.

**The default is wider than what is in use.** KZGW (2017, pp. 6-9), the Polish methodology of
design floods, takes the highest discharge of each year and asks for 30 years or more; it has
no rule for a year with missing days. WMO-No. 1029 (p. 27) reports limits of 5 or 10 % of
missing days (347 or 329 days with a value) for low flows and leaves the choice to the study.
IMGW-PIB publishes no characteristic of a period with a break. In a study by these sources set
`min_year_days` yourself: `366` when each maximum must be known to be the highest of its year,
or `347` or `329`. Against 366 the default gains years, and floods that were measured, and
gave smaller errors in a test on 40 complete records; it loses that certainty. Raise the limit
for a gauge known to fail in floods.

### The providers' lines

The lines that a data provider's terms require (IMGW-PIB, ČHMÚ) come from the input:
the attribution columns of an Obserwator export, the `attribution` and `terms_notice`
of a hand-off, or the option `attribution`. They return in the envelope's
`attribution` and `terms_notice`; pass them on with the result (Hydrolog's ADR-0028).

## 3. The analyses

### Frequency of annual maxima: `series frequency`

Fits distributions to annual maxima and gives their quantiles for return periods.

- `distribution`: `all` (default), `gev`, `log_normal`, `pearson3`, `weibull`.
- `fit_method`: `l_moments` (default), `mle`, `moments`, `least_squares` or `all`
  (Hydrolog's ADR-0021, ADR-0055).
- `return_periods_years`: default 2, 5, 10, 20, 50, 100, 500, 1000 years.
- `confidence_level`: the level of the quantiles' `intervals`, one or a list (default
  0.95): a parametric bootstrap for L-moments, the delta method for maximum
  likelihood, none for moments and least squares (Hydrolog's ADR-0074).

```bash
statystyk series frequency --input-file /data/q_daily.csv --value-column Q --date-column date --return-periods 10,50,100 --confidence-level 0.9 --json
```

Read `best_distribution` (lowest AIC), then `distributions[]`: each with
`parameters`, `quantiles` for `return_periods_years`, `intervals`, `ks_statistic` and
`ks_p_value` (indicative), `ad_statistic` with `ad_critical_values` (L-moments only,
Hydrolog's ADR-0048) and `aic`; `empirical` holds the plotting positions of the sample.
Fewer than 30 years add `short_record` (KZGW 2017), fewer than 10 `small_sample`.

What the goodness of fit does not say:

- **`outside_support`: the fit excludes maxima that were observed.** Under it they could
  not have occurred, so do not use it, however low its K-S or A². It is common for
  Pearson III and Weibull, whose lower bound may lie above the smallest maxima.
- **A² above a critical value speaks against the fit. Below one it speaks for the fit only
  at the levels that `ad_inconclusive_levels` does not list.** The critical values come
  from samples fitted again; when the refits exclude values of their own samples (notice
  `ad_critical_values_inflated`), the critical values are far too high to reject anything.
  For Pearson III and Weibull this is the rule, for the GEV and the log-normal an exception.
  Compare such fits by `aic` and with the plotting positions of `empirical`.
- **The intervals of a maximum-likelihood fit are too narrow in a short sample** (notice
  `narrow_intervals`, fewer than 60 values): at 30 values a 0.95 interval of a GEV,
  Pearson III or Weibull fit held the true quantile in 82 to 93 % of the simulated samples,
  at 15 values in 68 to 93 %. The default `l_moments` held it in 88 to 94 % at 30 values.
  Pearson III of a skewness between -1.41 and 1.41 has the notice in a sample of any length:
  KZGW's formula leaves out the variance of the estimated bound, and at a skewness of 0 the
  0.95 interval holds the 100-year value in 85 % of the samples, the 1000-year one in 73 %.

### Trend: `series trend`

The Mann-Kendall test of a monotonic trend with Sen's slope and its confidence
interval. `method` has one choice, `mann_kendall`, its default. Below 10 values the
p-value is exact and no slope interval is given (Hydrolog's ADR-0049).

```bash
statystyk series trend --input-file /data/annual_maxima.csv --value-column Qmax --year-column year --json
```

Read `trend_detected` (the p-value below `alpha`), `trend_direction`, `p_value` and
`p_value_method`, `sen_slope` (per year with years, per step without them) and
`sen_slope_lower`, `sen_slope_upper`. The notice `serial_correlation` says that the
values are not independent ([Reading a test](#reading-a-test)).

### Homogeneity: `series homogeneity`

Mann-Whitney U, the two-sample Kolmogorov-Smirnov test and Pettitt's test of annual
maxima (Hydrolog's ADR-0022, ADR-0079). `split_year` is the first year of the second
part; by default the first half of the values (`n // 2`) is the first part.

```bash
statystyk series homogeneity --input-file /data/q_daily.csv --value-column Q --date-column date --json
```

Read each test's `homogeneous` (`mann_whitney`, `kolmogorov_smirnov`, `pettitt`; false
when its p-value is below `alpha`), Pettitt's `change_point_year`, and `before` and
`after`, the parts' years, count, mean and median. The notice `pettitt_cannot_reject`
says that the series is too short for Pettitt's test, `serial_correlation` that its
values are not independent.

### Reading a test

- **The p-value** is the probability of a statistic at least as extreme as the one found
  if there were no change. It is not the probability that there is none, and it does not
  say how large the change is: read `sen_slope` with its interval, or `before` and
  `after`. A p-value above `alpha`, `homogeneous: true` included, only says that the
  test found nothing; it does not prove a series without change.
- **Independence.** The tests take the values as independent. Annual maxima mostly are;
  daily and monthly values, and annual means of large rivers, are not. Correlated values
  give trends and changes that are not there: in simulated series of 30 to 60 values
  without any change the Mann-Kendall test finds a trend at `alpha` 0.05 in about 10 of
  100 series at a lag-1 correlation of 0.2, in 20 at 0.4 and in 30 at 0.6. The notice
  `serial_correlation` comes when neighbouring values are correlated beyond the change
  the test found; it also comes when the series holds a change of another shape, such as
  a trend in the homogeneity tests. Without the notice a weak correlation is still
  possible, above all in a short series. Statystyk offers no test for correlated values:
  take annual values, or do not rely on the decision.
- **Short series.** Few values seldom reject. Pettitt's p-value is an approximation that
  is too large for short series: the test cannot reject at 0.05 below 11 values, nor at
  0.01 below 16 (the notice `pettitt_cannot_reject`), and at 30 values without a change
  it rejects at 0.05 in 2 to 3 series of 100.
- **The split.** Take `split_year` from a known event (a reservoir, a moved gauge), set
  before looking at the values. A split read from the values, from a plot or from
  `change_point_year`, compares the parts that differ most: in series without any change
  the Mann-Whitney test then rejects at 0.05 in about 30 of 100 (Helsel et al., 2020,
  section 12.6.3). Pettitt's own p-value counts the search.
- **A trend or a step.** The tests answer to both: a steady trend also gives a change
  point near the middle. Look at the plot, and at the history of the station, before
  naming a cause. With many stations or many tests some rejections, about `alpha` of
  them, come by chance.

### Harmonics: `series harmonics`

Fits 1 to 4 harmonics (`harmonics`, default 2) of the annual cycle to a daily series,
over the whole period and per year.

```bash
statystyk series harmonics --input-file /data/q_daily.csv --value-column Q --date-column date --json
```

Read `period`: its `mean`, `harmonics[]` (`amplitude`, `phase_day` counted from 1
November, `explained_variance`) and `r_squared`, and the same per year in `years[]`;
years with too few values are named in the notices `short_years_left_out` or
`years_without_fit`.

### Seasonality: `series seasonality`

The circular mean date and the concentration of the dates of the annual maxima
(`statistic` `max`, default) or minima (`min`), from a daily series or from IMGW-PIB's
half-years.

```bash
statystyk series seasonality --input-file /data/q_daily.csv --value-column Q --date-column date --statistic max --json
```

Read `mean_date` and `mean_day` (counted from 1 January), `concentration` (0 spread
evenly, 1 one date) and `winter_share`, `summer_share`.

### Threshold events: `series threshold-events`

Events of consecutive days at or above (`direction` `above`) or below (`below`) a
`threshold` in the unit of the series; `min_duration_days` drops shorter events,
`max_gap_days` merges events parted by fewer days. An event counts in the year it
starts.

```bash
statystyk series threshold-events --input-file /data/q_daily.csv --value-column Q --date-column date --threshold 10 --min-duration-days 2 --json
```

Read `n_events`, `days_beyond`, `max_duration_days`, `events[]` and `years[]`.

### Duration curve: `series duration-curve`

The flow (or stage) duration curve of a daily series, optionally of one calendar
`month`: values at `exceedances_percent`, the curve, the classes of `bin_method`
`width` (`bin_width`, e.g. 10 cm for H) or `log` (`bin_count`, for Q) with the modal
class, and the median annual curve with its `intervals` (order statistics of the
complete years, Hydrolog's ADR-0074).

```bash
statystyk series duration-curve --input-file /data/q_daily.csv --value-column Q --date-column date --bin-method log --json
```

### Direction rose: `series rose`

Pairs of a direction (degrees clockwise from north, 0 to 360, 360 north) and a
magnitude (a speed, a wave height) counted by `sectors` equal sectors (16 by default,
sector 0 centred on north, each closed on its anticlockwise edge) and by the classes
`[b_k, b_k+1)` of `bounds` (the last class open; Statystyk has no default bounds, the
Beaufort scale or 0.1 m/s steps are the caller's). A magnitude below `calm` is a calm,
counted apart whatever its direction (an empty cell, 0 or a code); any other pair with
a missing value is left out with `missing_values_removed`. `shares` are fractions of
all pairs counted, calms included. `convention` says whether the directions are where
the quantity comes `from` (wind, waves) or goes `to` (currents); it names the result
and changes no count. A period (a month, a season, a depth) is one call
([ADR-002](decisions/002-direction-rose-mean-vector-joint-frequency.md)). Directions
given in tens of degrees need 12, 18 or 36 sectors: 16 sectors hold three of them in the
north, east, south and west and two elsewhere, so a wind from everywhere seems to prefer
the four (the notice `directions_in_tens`).

```bash
statystyk series rose --input-file /data/wind.csv --direction-column wind_direction --magnitude-column wind_speed --bounds 0.5,2,4,6,8,10 --calm 0.5 --json
```

### Mean vector: `series mean-vector`

The means of the east and north components of the vectors, the resultant direction
(in the convention of the directions) and magnitude, the mean magnitude and the
steadiness (persistence), their ratio: 1 when every vector points one way, 0 when they
cancel. Without `magnitudes` (or `magnitude_column`) the vectors are unit vectors. A
calm, a magnitude below `calm` as in `series rose` or of 0, that has no direction counts
as a vector of length 0 (`calms_without_direction`), so the mean speed of a wind holds
its calm hours; give both commands the same `calm` and they count the same pairs
([ADR-003](decisions/003-calms-in-the-mean-vector-and-notices-of-a-tests-assumptions.md)). When every magnitude is 0 the direction and the steadiness are `null`.

```bash
statystyk series mean-vector --input-file /data/current.csv --direction-column HCDT --magnitude-column HCSP --convention to --json
```

### Joint frequency table: `series joint-frequency`

The pairs of two magnitudes by the classes of `x_bounds` (rows) and `y_bounds`
(columns), with their shares and the margins: the scatter table of the significant
wave height and the peak period, for instance (WMO-No. 702, 9.3.3).

```bash
statystyk series joint-frequency --input-file /data/waves.csv --x-column VHM0 --y-column VTPK --x-bounds 0,0.5,1,1.5,2 --y-bounds 0,2,4,6,8,10 --json
```

## 4. The daily and monthly statistics

`aggregate daily` gives the minimum, mean, median, maximum and count of every day of
the hydrological year over all years; `aggregate monthly` the minimum, mean, median,
maximum, standard deviation, coefficient of variation and skewness of each calendar
month, with the confidence interval of the long-term mean of the month at
`confidence_level` (a Student t interval on the yearly means of the month, Hydrolog's
ADR-0049). A year whose month lacks 11 or more days, or 5 or more in a row, has no mean
there (WMO-No. 1203, 4.4.1) and is left out of the interval, with the notice
`short_months_left_out`; its values enter the other statistics. Every month needs values, else `calculation_error`; a month with one value
or values of one year leaves its spread or interval `null` with a notice.

```bash
statystyk aggregate daily --input-file /data/q_daily.csv --value-column Q --date-column date --json
statystyk aggregate monthly --input-file /data/q_daily.csv --value-column Q --date-column date --json
```

## 5. Results, notices and versions

A command returns `statystyk-result/1`: `result` with its own `schema`
(`statystyk-<group>-<verb>/1`, JSON Schemas in `src/statystyk/schemas/`),
`computation_version`, `formula_versions` (the version of each formula spec used),
`notices`, `inputs` (the options after normalization) and, when the input carries them,
`attribution` and `terms_notice`. Values keep the unit of the input; `NaN` and
infinities are `null`. An error is a `statystyk-error/1` document with a code of
Nogat's registry; in Python it is raised as a `statystyk.SzkarpawaError` subclass.

`notices` are non-fatal warnings (`level`, `code`, `message`, `details`); decide by
`code`. The statistics' own codes: `missing_values_removed`, `record_cuts_years`,
`short_years_left_out`, `years_with_missing_days`, `years_with_one_half_left_out`,
`extreme_left_out`, `short_reference_period`, `years_without_fit`,
`undated_extremes`, `single_value_month`, `single_year_month`, `homogeneity_rejected`,
`pettitt_cannot_reject`, `serial_correlation`, `directions_in_tens`,
`small_sample`, `short_record`, `ks_test_approximate`, `distribution_left_out`,
`outside_support`, `ad_critical_values_inflated`, `narrow_intervals`,
`interval_not_computed`; the framework adds
`outside_applicability` and others (`statystyk commands schema` lists each command's).

`computation_version` is an integer per command (Nogat CMP-2.9): 4 for
`series homogeneity`, 3 for `series frequency`, `series seasonality`, `series trend`,
`series rose` and `series mean-vector`, 2 for the others. It is raised whenever the command's result or error for the same input
and options can change: store it with a result and compute again when it differs. The
reference corpus `tests/reference/<group>/<verb>.json` guards it.

## 6. Python modules

The public names are those of `statystyk.__all__` (Nogat AGI-7.1), imported from
`statystyk` itself and loaded on first use: `run_command` and the other catalog
functions, the error classes, `TOOL`, and the library other tools compute with on their
own arrays:

- frequencies: `series_frequency` (`FrequencyResult`), `compute_plotting_positions`
  (`EmpiricalFrequency`), `compute_non_exceedance_positions`
  (`LowFlowEmpiricalFrequency`), `fit_l_moments`, `fit_maximum_likelihood`
  (`FittedParameters`), `gev_quantiles`;
- their intervals: `quantile_interval_delta`, `confidence_levels`, `interval_entries`,
  `intervals_not_computed` (`ConfidenceInterval`);
- series: `exceedance_values` of a duration curve, `threshold_runs`;
- directions: `rose`, `mean_vector`, `sector_indices`, `joint_frequency`, `check_bounds`;
- `NOTICES`, the registry of the notices.

The computations behind them are in the modules below, which may change in any release:
import from them only with a pinned version. `statystyk.operations` has one typed
function per command (`series_trend`, ..., `series_rose`, `aggregate_monthly`).

| Module | Contents |
|---|---|
| `statystyk.extremes` | `FrequencyAnalysis` (fits of annual maxima, `fit_gev`, `fit_log_normal`, `fit_pearson3`, `fit_weibull`, `fit_all`), `FrequencyAnalysisResult` |
| `statystyk.frequency` | the estimators (`fit_l_moments`, `fit_moments`, `fit_maximum_likelihood`, `fit_least_squares`), quantile functions, `anderson_darling`, `akaike_information_criterion`, sample moments and L-moments |
| `statystyk.intervals` | the quantile intervals (`quantile_interval_bootstrap`, `quantile_interval_delta`) |
| `statystyk.stationarity` | `mann_kendall_test`, `sen_slope`, `sen_interval` |
| `statystyk.homogeneity` | `homogeneity_tests`, `pettitt`, `ks_exact` |
| `statystyk.autocorrelation` | `lag_one_correlation`, `serial_correlation` |
| `statystyk.harmonics` | `harmonic_fit`, `annual_cycle` |
| `statystyk.seasonality` | `circular_mean`, `extreme_seasonality`, `dated_extremes`, `half_year_extremes` |
| `statystyk.events` | `threshold_events`, `threshold_runs` |
| `statystyk.directions` | `rose`, `mean_vector`, `resultant_vector`, `sector_indices` |
| `statystyk.joint` | `joint_frequency`, `class_indices`, `check_bounds` |
| `statystyk.duration` | `duration_curve`, `exceedance_values`, `annual_median_interval` |
| `statystyk.aggregates` | `calculate_daily_statistics`, `calculate_monthly_statistics`, `sample_standard_deviation`, `coefficient_of_variation`, `fisher_pearson_skewness`, `mean_interval_half_width` |
| `statystyk.half_years` | `HalfYearValues`, `annual_extremes_from_half_years`, `has_values` |
| `statystyk.catalog.inputs` | `load_series`, `load_columns`, `read_table`, `load_half_years` |

Each formula is declared by its spec (Nogat's computation standard) in the `SPECS` or
`TIER_B` of its module; [FORMULAS.md](FORMULAS.md) is generated from them.

```python
import numpy as np

from statystyk.catalog.inputs import load_half_years, load_series
from statystyk.extremes import FrequencyAnalysis
from statystyk.half_years import annual_extremes_from_half_years
from statystyk.homogeneity import homogeneity_tests
from statystyk.stationarity import mann_kendall_test

maxima = np.array([312.0, 287.5, 401.2, 355.9, 298.4, 420.7, 389.1, 450.3, 433.8, 470.2])

gev = FrequencyAnalysis(maxima, np.array([10.0, 100.0])).fit_gev(fit_method="l_moments")
print(gev.distribution_name, gev.quantiles.round(1).tolist())  # gev [468.4, 509.0]

trend = mann_kendall_test(maxima, alpha=0.05)
print(trend.trend_detected, round(trend.sen_slope, 3))  # True 17.578

tests = homogeneity_tests(maxima, np.arange(2001, 2011), split_year=2006)
print(tests.mann_whitney.homogeneous, tests.pettitt.change_point_year)  # False 2006

series = load_series(input_file="q_daily.csv", value_column="Q", date_column="date")
half_years = load_half_years("q_half_years.csv", "Q")
extremes = annual_extremes_from_half_years(half_years, "max")
print(extremes.years, extremes.values, extremes.dates, extremes.incomplete_years)
```

The classes emit Python warnings (`statystyk._warnings`: `ShortRecord`,
`SmallSample`, `KsTestApproximate`, ...) where a command emits notices.

## 7. Batches, MCP and REST

`commands batch` runs catalog calls of a JSON Lines file (`input_file`, one
`{"command": ..., "options": {...}}` per line) or inline (`calls`) in one process; the
envelope's `items` hold each call's outcome, `status` is `partial` or `failed` when
calls fail. With `--output` it writes the outcomes to a file (`--check` plans,
`--force` replaces).

`statystyk mcp --allow-dir DIR [--allow-writes] [--tools FAMILIES]` serves the commands
as MCP tools over stdio; paths must be absolute and inside an allowed directory
(`forbidden` otherwise). `statystyk server [--host HOST] [--port PORT]` serves
`/api/v1/<group>/<verb>`, `GET /api/v1/server` and `GET /api/v1/openapi.json`; it takes
no path, so give `values` and `dates` or `half_years`, and `commands batch` and
`config show` need the server's key ([below](#rest-server)). MCP client configurations
are [below](#mcp-server) too.

## Hydrolog's names

Statystyk was cut from Hydrolog `0.12.0` ([ADR-001](decisions/001-the-cut-from-hydrolog.md)).
The options and results are unchanged; the names are not, and Statystyk keeps no alias
(Hydrolog maps `hydrolog stats <old>` to these commands through `0.14.x`).

| Hydrolog `0.12.0` | Statystyk |
|---|---|
| `stats flood-frequency`, `hydrolog_stats_flood_frequency`, `hydrolog-stats-flood-frequency/1` | `series frequency`, `statystyk_series_frequency`, `statystyk-series-frequency/1` |
| `stats mann-kendall` | `series trend` (new option `method`, default `mann_kendall`) |
| `stats homogeneity` | `series homogeneity` |
| `stats harmonics` | `series harmonics` |
| `stats seasonality` | `series seasonality` |
| `stats threshold-events` | `series threshold-events` |
| `stats duration-curve` | `series duration-curve` |
| `stats daily` | `aggregate daily` |
| `stats monthly` | `aggregate monthly` |
| `hydrolog.operations.stats_flood_frequency`, ... | `statystyk.operations.series_frequency`, ... |
| `hydrolog.operations.FloodFrequencyResult` | `statystyk.operations.FrequencyResult` |
| `hydrolog.statistics.FloodFrequencyAnalysis` (`high_flows`) | `statystyk.extremes.FrequencyAnalysis` |
| `hydrolog.statistics.<module>` | `statystyk.<module>` |
| `hydrolog.statistics.characteristic` (daily, monthly, half-years) | `statystyk.aggregates`, `statystyk.half_years` |
| `hydrolog.catalog.inputs` | `statystyk.catalog.inputs` |
| `hydrolog.HydrologError` | `statystyk.SzkarpawaError` |
| `HYDROLOG_*` settings | `STATYSTYK_*` |

The operation ids and result schemas of the other commands follow the same pattern:
`hydrolog_stats_<verb>` → `statystyk_<group>_<verb>`, `hydrolog-stats-<verb>/1` →
`statystyk-<group>-<verb>/1`.

## Installation options

Statystyk is not on PyPI; install it from its tag.
It needs Python 3.12 or newer. For a Python project use
`uv add "statystyk @ git+https://github.com/Daldek/Statystyk.git@v0.4.0"`;
for the CLI with MCP and REST dependencies use
`uv tool install "statystyk[all] @ git+https://github.com/Daldek/Statystyk.git@v0.4.0"`.
With pip: `pip install "statystyk @ git+https://github.com/Daldek/Statystyk.git@v0.4.0"`.
The optional extras are `mcp` (MCP SDK), `server` (Starlette and uvicorn), and `all`
(both); the ordinary install runs every analysis without them.

## For AI agents

- [llms.txt](../llms.txt) and [AGENTS.md](../AGENTS.md) state the scope, the workflow, the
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
claude mcp add statystyk -- uvx --from "statystyk[mcp] @ git+https://github.com/Daldek/Statystyk.git@v0.4.0" statystyk mcp --allow-dir /path/to/data
```

Cursor (`.cursor/mcp.json`; VS Code's `.vscode/mcp.json` has the key `servers` and
`"type": "stdio"`):

```json
{
  "mcpServers": {
    "statystyk": {
      "command": "uvx",
      "args": [
        "--from", "statystyk[mcp] @ git+https://github.com/Daldek/Statystyk.git@v0.4.0",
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

`statystyk server` (extra `server`) serves the catalog over HTTP on `127.0.0.1:8071`
(`--host`, `--port`): each command at `/api/v1/<group>/<verb>` (`POST` with the options
as a JSON object for the analyses) answering the `statystyk-result/1` envelope, errors
as `application/problem+json`, `GET /api/v1/server` (`nogat-server/1`),
`GET /api/v1/openapi.json` and the jobs of `commands batch` at `POST /api/v1/jobs`
(`nogat-job/1`). The server takes no file path: the data come in the request (`values`
and `dates`, or `half_years`). `commands batch` and `config show` need the run key in
the header `X-API-Key`: the value alone in `~/.config/nogat/keys/statystyk-api.key`
(Linux; mode `0600`), else in the file `STATYSTYK_API_KEY_FILE` names; without a key
they answer `401`.

The port is the setting `port`, else 8071. The server answers for `localhost`, the
loopback addresses and `--host`; name in `hosts` a public name, a container's name or
the address behind `--host 0.0.0.0`, or it answers `403`. One client gets
`request_limit` requests in `request_window` seconds and `job_limit` active jobs, else
`429`. With `keys/statystyk-front.key` (else the file `STATYSTYK_FRONT_KEY_FILE` names),
a line `<client> <64 hexadecimal digits>` per key, every request but `/health` needs
`Authorization: Bearer <key>`, each key has the limits for itself, and `commands batch`
and `config show` answer `403`. A key in a variable, a blank `*_FILE` variable or a file
open to others stops the start. These rules are Szkarpawa's ([its
guide](https://github.com/Daldek/Szkarpawa/blob/main/docs/USAGE.md#the-server)).

```bash
curl -s -X POST http://127.0.0.1:8071/api/v1/series/trend -H 'Content-Type: application/json' -d '{"values": [312, 287.5, 401.2, 355.9, 298.4, 420.7, 389.1, 450.3, 433.8, 470.2]}'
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
| `validation_error` | 2 | unknown command; missing, unknown or out-of-range option |
| `not_found` | 3 | missing input file (`path_missing`) |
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

Settings (`lang`, `log_level`, `data_dir`, `state_dir` and the server's `port`, `hosts`,
`request_limit`, `request_window`, `job_limit`) come from, in order: the command-line
option, `STATYSTYK_<KEY>`, `NOGAT_<KEY>`, `nogat.toml` (section `[statystyk]`, then
`[nogat]`) in the user config directory or at `NOGAT_CONFIG`, then the default;
[.env.example](../.env.example) describes each variable. `port` is Statystyk's own:
`STATYSTYK_PORT` or `[statystyk]`, no shared key. The server's keys stand in files
([REST server](#rest-server)). `statystyk config show` prints every setting with its
source.


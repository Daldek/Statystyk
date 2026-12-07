# 001. The cut from Hydrolog `0.12.0`: the general statistics with their history, neutral names, no aliases

- Status: accepted
- Date: 2026-12-07
- Deciders: Fable, under the author's delegation (the names, 2026-12-07); the plan
  approved by Fable on 2026-12-06
- Builds on: Nogat's plan
  [`2026-12-06-computation-tools`](https://github.com/Daldek/Nogat/blob/main/docs/plans/2026-12-06-computation-tools.md),
  step S1 and its question 4; Nogat ECO-105 (the family of computation tools), ECO-106
  (the framework Szkarpawa), ECO-107 (computation versions, CMP-2.9) and ECO-108
  (Hydrolog's aliases through `0.14.x`)

## Context

Hydrolog `0.12.0` carried, beside its hydrology, a statistics package of about 31,500
lines (`hydrolog.statistics`) that imported only Hydrolog's infrastructure and that no
hydrological package imported. Its modules fall into three domains: general statistics
(`frequency`, `intervals`, `homogeneity`, `stationarity`, `harmonics`, `seasonality`,
`events`, `duration`, `_types`), meteorology and hydrology (`characteristic`,
`low_flows`, `high_flows`, `baseflow`, `regime`, `signatures`, `volumes`,
`_hydrological_year`). Obserwator `v3.6.0` calls Hydrolog's `stats` commands 83 times,
71 of them general (`mann-kendall` 28, `threshold-events` 20, `flood-frequency` 6, ...).

The plan makes the general part a tool of its own, Statystyk, that Hydrolog, Meteorolog
and Oceanolog use and that uses no domain (ECO-105), on the framework cut from Hydrolog
in step F1, Szkarpawa (ECO-106), with an integer `computation_version` per command
guarded by a reference corpus (C1, C2; ECO-107). Step S1 is Statystyk `0.1.0`: the
general statistics cut from Hydrolog `0.12.0` with their git history, neutral names
(question 4), C1 and C2; its check is that, on the corpus inputs it shares with
Hydrolog, its results equal Hydrolog `0.12.0`'s for each moved command.

Question 4 was first decided (Fable, 2026-12-06) as one-word names (`statystyk
frequency`, `statystyk trend`, ...). Szkarpawa `0.1.0` and Nogat AGI-1.6 and AGI-3.1
shape every command as `<group> <verb>`: one word cannot be a command there.

## Decision

1. **The cut keeps the history.** `git filter-repo` cut Hydrolog's tag `v0.12.0`
   (`cf9e0e1`) to the general statistics, the operations and catalog of their
   commands, their infrastructure (inputs, notices, warnings, typical ranges, provider
   lines), result schemas, tests, fixtures and oracles: 197 commits of Hydrolog. The
   first commit of Statystyk, `b18e1a1`, only renames, so `git log --follow` reaches
   each file's Hydrolog history.
2. **What moved.** `hydrolog.statistics.{frequency, intervals, homogeneity,
   stationarity, harmonics, seasonality, events, duration, _types,
   _hydrological_year}` → `statystyk.<same>`; `high_flows` → `statystyk.extremes`;
   from `characteristic`, the daily and monthly statistics with their four estimators
   (standard deviation, coefficient of variation, skewness, interval of the mean) →
   `statystyk.aggregates`, and IMGW-PIB's half-years (`HalfYearPart`,
   `HalfYearValues`, `HalfYearExtremes`, `annual_extremes_from_half_years`,
   `has_values`) → `statystyk.half_years`; `hydrolog.operations.stats` →
   `statystyk.operations` (`series`, `aggregate`); of `hydrolog.catalog.inputs` the
   readers of a series and a table; the notices, warnings, typical ranges and provider
   lines the statistics use. The framework (`_formulas`, `exceptions`,
   `nogat_formulas`, the envelope, the CLI, MCP and REST) is Szkarpawa's.
3. **What stayed in Hydrolog.** The characteristic values of the Polish hydrological
   system (WQ to NNQ, `calculate_characteristic_values`,
   `characteristic_values_from_half_years`), low flows (their frequency of minima and
   their sequences), baseflow, the regime, signatures, runoff volumes, the meteorological
   statistics (Meteorolog's in step M1), and everything outside the statistics.
4. **Names: option A in AGI-3.1's shape** (Fable under the author's delegation,
   2026-12-07). The analyses take the one real group `series` with the verbs Hydrolog
   already used; the daily and monthly statistics keep the group `aggregate`:

   | Hydrolog `0.12.0` | Statystyk |
   |---|---|
   | `stats flood-frequency` | `series frequency` |
   | `stats mann-kendall` | `series trend` (option `method`, `mann_kendall` its one choice and default) |
   | `stats homogeneity` | `series homogeneity` |
   | `stats harmonics` | `series harmonics` |
   | `stats seasonality` | `series seasonality` |
   | `stats threshold-events` | `series threshold-events` |
   | `stats duration-curve` | `series duration-curve` |
   | `stats daily` | `aggregate daily` |
   | `stats monthly` | `aggregate monthly` |

   The operation id is `statystyk_<group>_<verb>` (`-` as `_`), the result schema
   `statystyk-<group>-<verb>/1`, the route `/api/v1/<group>/<verb>`, the corpus file
   `tests/reference/<group>/<verb>.json`. One real group and no invented verbs keep the
   paths predictable. `series trend` keeps the method as an option because its default
   gives Hydrolog's result unchanged (C1).
5. **No aliases in Statystyk.** A new tool has no past. The aliases live in Hydrolog
   (its step H1): `hydrolog stats <old>` dispatches to Statystyk through `0.14.x` with
   the notice `deprecated`, removed in `0.15.0` (ECO-108).
6. **IMGW-PIB's half-years and the hydrological year are kept.** `series frequency`,
   `series homogeneity` and `series seasonality` keep `half_year_file`, `half_years`
   and `parameter`, and a dated series is read by hydrological years (1 November to
   31 October, named after the year they end in), so that the results equal Hydrolog
   `0.12.0`'s on the shared corpus inputs and Obserwator (its step O1) and Hydrolog's
   aliases (H1) can dispatch the same options.
   With the characteristic values left in Hydrolog, `series seasonality` takes the
   dated annual extremes of the half-years from `annual_extremes_from_half_years`
   (`statystyk.seasonality.half_year_extremes`) instead of from
   `characteristic_values_from_half_years`; the same values, dates, left-out years
   and errors, shown equal to Hydrolog `0.12.0` on every half-year case of the
   comparison and of Hydrolog's corpus (step F2).
7. **`FloodFrequencyAnalysis` is `FrequencyAnalysis`** (and the operations'
   `FloodFrequencyResult` is `FrequencyResult`): the fits are of any annual maxima, not
   only floods. The result fields are unchanged.
8. **`computation_version` 1 for every moved command.** A command moved by A keeps its
   version (C1), and none was published before; the corpus records each command at 1.

## Consequences

- Statystyk `0.1.0` has nine analyses and the framework's five commands; its results on
  the shared inputs equal Hydrolog `0.12.0`'s, which the corpus and the oracles kept
  from Hydrolog check.
- Consumers move by name: Obserwator's registry (O1) calls `statystyk series ...` and
  reads `statystyk-series-*/1`; until then Hydrolog's aliases answer the old names.
- The code, tests and docs keep four-digit references to Hydrolog's records
  (`ADR-0063`), listed in [DECISIONS.md](../DECISIONS.md); Statystyk's own records
  have three digits.
- A year start other than 1 November, or calendar years, needs a new option later; its
  default must keep today's result (C1), or the command's version is raised.
- The IMGW-PIB specific inputs are a domain trace in a general tool, accepted for
  equality with Hydrolog and for its consumers.

## Rejected alternatives

- **One-word commands** (`statystyk frequency`, the first answer to question 4): they
  conflict with AGI-1.6 and AGI-3.1 and with Szkarpawa's `<group> <verb>`. Making each
  word a group with an invented verb (`frequency fit`, `trend test`) was not taken
  either: the paths would be unpredictable and the verbs carry no meaning.
- **Dropping the half-year inputs** (a purely general tool): results on IMGW-PIB's
  half-years would differ from Hydrolog `0.12.0`'s or be impossible, and Obserwator
  and Hydrolog's aliases could not pass the same options.
- **A new year-start option now**: no consumer asks for it, and S1 moves the code
  without new results; it can come later under C1.

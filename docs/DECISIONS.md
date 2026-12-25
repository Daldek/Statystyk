# Decisions

Architecture decision records (DOC-8.1). One file per decision in
[decisions/](decisions/); new records get the next number.

Statystyk numbers its records with three digits (`ADR-001`). A four-digit reference
(`ADR-0063`) in the code, the tests or the docs is one of Hydrolog's records,
inherited with the code cut from Hydrolog `0.12.0` ([ADR-001](decisions/001-the-cut-from-hydrolog.md)):
it stays valid for what moved here unless a record of Statystyk replaces it, and it is
read in Hydrolog's repository, not copied.

| ID | Title | Status | Date |
|---|---|---|---|
| [001](decisions/001-the-cut-from-hydrolog.md) | The cut from Hydrolog `0.12.0`: the general statistics with their history, the group `series` and `aggregate` (option A), no aliases, IMGW-PIB's half-years and the hydrological year kept, `FrequencyAnalysis`, `computation_version` 1 | accepted | 2026-12-07 |
| [002](decisions/002-direction-rose-mean-vector-joint-frequency.md) | The direction rose, the mean vector and the joint frequency table: sectors from north closed anticlockwise, classes `[b_k, b_k+1)`, calms by magnitude alone, `from`/`to`, the Tier A resultant vector, `series rose`, `series mean-vector`, `series joint-frequency` | accepted | 2026-12-07 |
| [003](decisions/003-calms-in-the-mean-vector-and-notices-of-a-tests-assumptions.md) | Calms without a direction are zero vectors of the mean vector, by the rose's definition of a calm; the notices `serial_correlation`, `pettitt_cannot_reject` and `directions_in_tens` | accepted | 2026-12-23 |
| [004](decisions/004-codes-of-a-gap-and-what-a-fit-may-claim.md) | Codes of a gap, and what a fit of a distribution may claim: the providers' codes (`GAP_CODES`) are refused by name, `ad_inconclusive_levels` and `ad_critical_values_inflated` where a low A² accepts no fit, `narrow_intervals` for maximum likelihood below 60 values, `tens_in_sectors` public | accepted | 2026-12-24 |
| [005](decisions/005-how-complete-a-year-must-be-to-count.md) | How complete a year must be to count: annual values from 300 days with a value (`min_year_days`), none in a year the record cuts, the days of the years used and a higher flood of a year left out are told, `usable_years`, `record_cut_years` and `annual_extremes` public | accepted | 2026-12-24 |
| [006](decisions/006-what-a-file-says-against-its-use.md) | What a file says against its use: annual minima refused by `series frequency`, the notices `several_values_a_year` and `rows_not_in_time_order`, directions in another unit than degrees and a separator of thousands refused | accepted | 2026-12-25 |

## Inherited records of Hydrolog

The records of Hydrolog that decided the statistics which moved here. Their command
names are Hydrolog's (`stats flood-frequency` is `series frequency` here, `stats
mann-kendall` is `series trend`; [docs/USAGE.md](USAGE.md#hydrologs-names)).

| ID | Title | Date |
|---|---|---|
| [ADR-0020](https://github.com/Daldek/Hydrolog/blob/main/docs/decisions/0020-a-stations-series-through-the-handoff.md) | A station's series through the hand-off: `hydrolog-series/1` | 2026-11-05 |
| [ADR-0021](https://github.com/Daldek/Hydrolog/blob/main/docs/decisions/0021-fit-methods-of-flood-frequency.md) | Fit methods of flood frequency: maximum likelihood, moments, L-moments and least squares | 2026-11-06 |
| [ADR-0022](https://github.com/Daldek/Hydrolog/blob/main/docs/decisions/0022-homogeneity-tests.md) | Homogeneity tests of annual maxima: Mann-Whitney U, two-sample Kolmogorov-Smirnov and Pettitt | 2026-11-06 |
| [ADR-0028](https://github.com/Daldek/Hydrolog/blob/main/docs/decisions/0028-the-providers-lines-in-every-product.md) | The providers' lines in every product: `attribution` and `terms_notice` | 2026-11-13 |
| [ADR-0031](https://github.com/Daldek/Hydrolog/blob/main/docs/decisions/0031-regime-seasonality-harmonics-sens-slope-and-baseflow.md) | Regime, seasonality, harmonics, Sen's slope and baseflow of a station (here: seasonality, harmonics and Sen's slope) | 2026-11-13 |
| [ADR-0048](https://github.com/Daldek/Hydrolog/blob/main/docs/decisions/0048-anderson-darling-critical-values-by-a-parametric-bootstrap.md) | Anderson-Darling critical values of each L-moments fit by a parametric bootstrap | 2026-11-18 |
| [ADR-0049](https://github.com/Daldek/Hydrolog/blob/main/docs/decisions/0049-exact-small-sample-p-values-and-intervals-of-independent-values.md) | The exact Mann-Kendall p below 10 values, the exact K-S p with ties, the monthly interval on yearly means | 2026-11-18 |
| [ADR-0055](https://github.com/Daldek/Hydrolog/blob/main/docs/decisions/0055-the-frequency-estimators-refuse-by-preconditions-and-search-within-bounds.md) | The frequency estimators refuse by the preconditions of their specs and search bounded shapes | 2026-11-19 |
| [ADR-0063](https://github.com/Daldek/Hydrolog/blob/main/docs/decisions/0063-the-station-statistics-by-specs.md) | The station statistics by specs: Tier A estimators and tests, Tier B calendars and runs | 2026-11-19 |
| [ADR-0068](https://github.com/Daldek/Hydrolog/blob/main/docs/decisions/0068-a-stations-series-as-an-input-file.md) | A station's series as an `input_file`: `hydrolog-series/1`, alone or in Archiwista's hand-off | 2026-11-21 |
| [ADR-0074](https://github.com/Daldek/Hydrolog/blob/main/docs/decisions/0074-intervals-of-the-quantiles-and-of-the-median-annual-flow-duration-curve.md) | Intervals of the quantiles and of the median annual flow-duration curve | 2026-11-25 |
| [ADR-0079](https://github.com/Daldek/Hydrolog/blob/main/docs/decisions/0079-the-parts-of-the-homogeneity-tests-and-the-short-months-of-a-winter.md) | The parts of the homogeneity tests (`before` and `after`) | 2026-12-05 |

Other four-digit references in the code are Hydrolog's records too, for example
ADR-0030 (IMGW-PIB's half-years in the frequency commands) and ADR-0050 (formulas
declared by specs, whose machinery is now Szkarpawa's); they are in Hydrolog's
[DECISIONS.md](https://github.com/Daldek/Hydrolog/blob/main/docs/DECISIONS.md).

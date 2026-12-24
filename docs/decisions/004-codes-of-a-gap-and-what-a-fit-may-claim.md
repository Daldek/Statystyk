# 004. Codes of a gap, and what a fit of a distribution may claim

- Status: accepted
- Date: 2026-12-24
- Deciders: Statystyk's maintainer
- Builds on: Hydrolog's ADR-0048 (the critical values of A²), ADR-0074 (the intervals of
  the quantiles) and ADR-0085 (the same codes in Hydrolog)

## Context

An independent check of the computations found the formulas right and three places where
a result says more than it knows:

- A file may carry the code its provider writes where it has no value. IMGW-PIB's
  99999.999 became the highest annual maximum, GRDC's -999 the lowest value of a series.
- A distribution fitted by L-moments may give no density to some of the maxima it was
  fitted to. Pearson III does so for 6 of the 65 maxima of the Kaczawa at Świerzawa: floods
  that happened are impossible under it. Its A² of 11.8 still lay below the 5 % critical
  value, 70. The refits of the bootstrap have the same fault, and each such value adds the
  constant that stands for ln 0 to A². On 13 gauges of CAMELS-PL a refit excludes a value of
  its own sample in 3 to 44 % of the samples for Pearson III, 12 to 42 % for Weibull, at
  most 0.5 % for the GEV and never for the log-normal.
- The intervals of a maximum-likelihood fit (the delta method) are too narrow in short
  samples, which only the simulated coverage in FORMULAS told.

## Decision

1. **A code of a gap is refused by its name**: `validation_error` with `details.reason`
   `gap_code`, `value`, `count`, `first_row`, `first_date` and the `provider` and `source`
   of the code. One list, `GAP_CODES` of `statystyk.catalog.inputs`: 99999.999 (IMGW-PIB,
   every variable), 9999 for a stage in cm and 99.9 for a water temperature in degC
   (IMGW-PIB, daily), -999 for a discharge (GRDC). A value is a code only when it equals the
   number.
2. **The column tells the variable.** One named `Q`, `H` or `T`, with its unit suffix, has
   the codes of that variable. Of any other series Statystyk does not know the variable:
   99999.999 is a code, and -999 when no other value of the series is below 0, as a sea level
   may be -999 mm. A range is not checked for the same reason. Directions keep the rule of
   [ADR-003](003-calms-in-the-mean-vector-and-notices-of-a-tests-assumptions.md).
3. **A fit that excludes an observed value is accepted at no level.** `outside_support` says
   that the value could not have occurred under it and that a low K-S or A² is no acceptance.
4. **`ad_inconclusive_levels`** of each L-moments fit lists the levels at which an A² below
   the critical value is no acceptance: all when the fit excludes an observed value, else
   those not above the share of the bootstrap samples whose refit excludes a value of its own
   sample. The notice `ad_critical_values_inflated` gives the share and the levels. The rule
   follows the share, not the name of the distribution. An A² above a critical value still
   speaks against the fit. The statistic, its critical values, the AIC and the order of the
   fits do not change, and no test is added.
5. **The notice `narrow_intervals`** of a GEV, Pearson III or Weibull fit by maximum
   likelihood to fewer than 60 values. The share of samples whose 0.95 interval held the
   true quantile, over the return periods of 2 to 1000 years:

   | Values | Pearson III | Weibull | GEV |
   |---|---|---|---|
   | 15 | 0.68-0.86 | 0.74-0.89 | 0.80-0.93 |
   | 20 | 0.79-0.89 | 0.83-0.90 | 0.75-0.93 |
   | 30 | 0.82-0.93 | 0.87-0.92 | 0.83-0.92 |
   | 45 | 0.84-0.90 | 0.93-0.94 | 0.87-0.95 |
   | 60 | 0.86-0.94 | 0.92-0.94 | 0.86-0.94 |

   30 and 60 values are the 1000 samples of the nightly records, 15, 20 and 45 a
   simulation of 400 samples with their settings (seed 20261224). The shares are of the
   samples whose interval could be computed; the records in FORMULAS count the others as
   misses, so they are lower. The check named Pearson III and Weibull only, from those lower
   shares; the GEV is as narrow. The bootstrap of the L-moments, the default, holds the
   quantile in 0.88 to 0.94 at 30 values.
6. `tens_in_sectors` is public (`statystyk.__all__`), so a tool that draws a rose tells its
   users of directions in tens by the same rule.
7. `computation_version` rises by one for every command of a series: each can refuse a code.

## Consequences

- A GUI reads `ad_inconclusive_levels` before it words the comparison of A² with a critical
  value: at a level of the list a low A² is "not decided", never "accepted".
- A series with a true 99999.999, or a true -999 and no other negative value, is refused.

## Alternatives considered

- **No critical values for such fits**, or a bounded statistic (Kolmogorov's D) with the same
  bootstrap, which does reject them: a change of the statistics, left to a decision of its
  own.
- **Codes read as gaps**: a number dropped in silence hides a file that was read wrongly.

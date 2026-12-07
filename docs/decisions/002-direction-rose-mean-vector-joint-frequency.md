# 002. The direction rose, the mean vector and the joint frequency table

- Status: accepted
- Date: 2026-12-07
- Deciders: Statystyk's owner with Meteorolog's and Oceanolog's developers, under
  Nogat's plan approved by Fable on 2026-12-06 (delegated by the author) and its design
  W added by the author on 2026-12-07
- Builds on: Nogat's plan
  [`2026-12-06-computation-tools`](https://github.com/Daldek/Nogat/blob/main/docs/plans/2026-12-06-computation-tools.md),
  design W (W1 the wind rose and mean vector, W2 the current rose and persistence, W4
  the wave rose and the joint table of Hm0 and Tp) and A (dependencies go one way:
  Meteorolog and Oceanolog use Statystyk); [ADR-001](001-the-cut-from-hydrolog.md)

## Context

Meteorolog (step M1) needs the wind rose and the mean wind with its steadiness;
Oceanolog (step X1) the current rose by depth, the persistence of currents, the wave
rose and the scatter table of significant wave height and peak period. The counting is
the same in all of them: pairs of a direction and a magnitude by direction sector and
magnitude class, calms apart, and the resultant of the pairs as vectors. Two copies
would be two definitions of a sector's edge, a calm and a share, and two fixes per
defect. Meteorolog and Oceanolog may depend on Statystyk and on nothing of each other
(plan, design A), so the shared statistic belongs here, as a general one.

## Decision

1. **Library.** `statystyk.directions.rose(directions, magnitudes, *, sectors=16,
   bounds, calm=None, convention="from")`, `statystyk.directions.mean_vector(directions,
   magnitudes=None, *, convention="from")` and `statystyk.joint.joint_frequency(x_values,
   y_values, *, x_bounds, y_bounds)`, with plain results (integer counts, float shares,
   lists): `Rose`, `MeanVector`, `JointFrequency`.
2. **Sectors.** `n` equal sectors (4 to 360) of width `w = 360 / n`, sector 0 centred
   on north; sector `i` covers `[i w - w/2, i w + w/2)` around the circle, closed on its
   anticlockwise edge. 360 is north, as 0. A direction outside [0, 360] is refused, not
   wrapped, so a code of a missing or variable direction (990, 999) never becomes a
   sector. The sector is computed exactly: `2 n theta = 720 q + r` by NumPy's divmod,
   `i = q + [r >= 360] mod n`; adding the half sector first would round a direction an
   ulp below an edge onto it.
3. **Classes.** Strictly increasing bounds `b_0 < ... < b_n`, at least 0; class `k` is
   `[b_k, b_(k+1))` and the last `[b_n, inf)` is open. A value below `b_0` that is not a
   calm is refused, never put in the first class. Statystyk ships no default bounds:
   the Beaufort scale, 0.1 m/s steps of currents or 0.5 m steps of wave height are the
   domain tools' defaults.
4. **Calms** (Meteorolog's request). A pair whose magnitude is below `calm` (strictly)
   is a calm whatever its direction, which is not read: a station reports a calm
   without a direction, with 0 or with a code. Every other pair with a missing value is
   left out and counted (`missing`, the notice `missing_values_removed`). The shares are
   fractions of all pairs counted, calms included, so the table's shares and the calm
   share add up to 1. The prevailing sector is the one with the most pairs, the first
   of a tie, none when every pair is a calm.
5. **Convention.** `from` (the wind, waves: CF `*_from_direction`) or `to` (currents:
   CF `sea_water_velocity_to_direction`) names the result and changes no count; the
   resultant direction is in the convention of the directions.
6. **Mean vector.** The means of `m sin theta` and `m cos theta`, the resultant
   direction `atan2` in [0, 360), its length, the mean magnitude and the steadiness
   (the persistence or constancy of the AMS Glossary), their ratio; unit vectors without
   magnitudes (EPA's unit vector mean). When every magnitude is 0 the resultant is zero
   and has no direction nor steadiness (`None`). The resultant vector is a Tier A
   formula, `resultant_vector`, oracle only (EPA-454/R-99-005, section 6.2.2, with sums
   by `math.fsum`; `scipy.stats.circmean`); the sectors, the rose, the series' mean
   vector and the joint table are Tier B.
7. **Commands.** `series rose`, `series mean-vector` and `series joint-frequency`,
   each `computation_version` 1 with a result schema `statystyk-series-<verb>/1` and its
   reference corpus. A command takes the pairs inline or from one file
   (`direction_column` and `magnitude_column`, or `x_column` and `y_column`;
   `statystyk.catalog.inputs.load_columns`); a refused value of a file is a
   `data_error` with its row and column. Periods (year, season, month, depth) and
   drawings stay in the callers: one call per period.
8. **Release.** New public API: Statystyk `0.2.0` (REL-1.1), which Meteorolog and
   Oceanolog pin.

## Consequences

- The definitions of a sector's edge, a calm and a share live once; Meteorolog's and
  Oceanolog's roses agree by construction, and Obserwator's GUI (O3) can read them
  alike.
- Weights for irregular sampling are not offered: one regular series per table
  (Meteorolog's and Oceanolog's need). A weighted rose would be a new option whose
  default keeps today's results.
- The directional spread and the swell/wind-sea split need spectra, which the in situ
  product lacks (plan W4); nothing of them is here.

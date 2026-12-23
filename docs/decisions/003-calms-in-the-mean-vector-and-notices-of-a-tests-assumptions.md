# 003. Calms in the mean vector and the notices of a test's assumptions

- Status: accepted
- Date: 2026-12-23
- Deciders: Statystyk's maintainer
- Builds on: [ADR-002](002-direction-rose-mean-vector-joint-frequency.md), whose point 6
  it changes; Hydrolog's ADR-0022 and ADR-0049 (the homogeneity and trend tests)

## Context

An independent check of the computations found every number right by its declared rule,
and four places where a reader of the result is misled:

- A station reports a calm without a direction. `series rose` counts it; `series
  mean-vector` left it out as missing. Eight hours of 5 m/s and two hours of calm gave a
  mean speed of 5 m/s, not 4.
- The trend and homogeneity tests take the values as independent and said so only in
  their formulas. In 1,000 simulated series each of 30 and 60 values without any change,
  the Mann-Kendall test finds a trend at alpha 0.05 in 10 % of them at a lag-1
  correlation of 0.2, in 17 to 20 % at 0.4 and in 29 to 31 % at 0.6; Pettitt's test in
  8, 18 to 23 and 35 to 42 %.
- Pettitt's approximate p-value cannot go below 0.066 for 10 values, so `homogeneous:
  true` said nothing about the series.
- Directions given in tens of degrees fill 16 sectors unevenly: north, east, south and
  west hold three of them, the other sectors two (Droppo and Napier, 2008).

## Decision

1. **One definition of a calm**, `statystyk.directions.is_calm`: a magnitude below the
   threshold `calm`. `mean_vector` and `series mean-vector` get the option `calm` of the
   rose. A calm without a direction, or with a code outside [0, 360], is a vector of
   length 0; one with a direction keeps its direction and magnitude. A magnitude of 0 is
   a calm at any threshold, also without one, as a vector of length 0 needs no
   direction. With the same threshold above 0 the rose and the mean vector count the
   same pairs. A missing direction of any other pair stays missing. The result gives
   `calm`, `calm_count` and `calms_without_direction`.
2. **The notice `serial_correlation`** of `series trend` and `series homogeneity`: the
   lag-1 correlation of the series is above the upper limit of independent values
   (Yue et al., 2002, eq. B1, after Anderson, 1942; the Tier A formula
   `lag_one_correlation`). A trend or a step correlates neighbours by itself, so the
   change the test found is taken out first: Sen's line, or the means before and after
   Pettitt's change point. No prewhitening and no modified test is added, and no p-value
   changes.
3. **The notice `pettitt_cannot_reject`** of `series homogeneity`: the smallest p-value
   the number of values allows is not below `alpha`.
4. **The notice `directions_in_tens`** of `series rose`: every direction counted in a
   sector is a multiple of 10 degrees and the width of the sectors is not. The counts are
   not corrected.
5. `computation_version` 2 for the four commands, whose results or notices change.

## Consequences

- The mean and the resultant magnitude of a series with calms without a direction fall
  by the share of those calms; the resultant direction and the steadiness stay.
- A calm of 0.3 m/s without a direction counts as 0, not 0.3 m/s: its vector is unknown.
- The notice of the correlation errs on the side of silence at 30 values (it comes in
  about half of the series correlated at 0.4, in nine of ten at 60), and it also comes
  for a change of another shape than the test's: a trend in `series homogeneity`, a step
  in `series trend`.
- The library functions `rose` and `mean_vector` give no notices: a tool that calls them
  tells its users of directions in tens itself.

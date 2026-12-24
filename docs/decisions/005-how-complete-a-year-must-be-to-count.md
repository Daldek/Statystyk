# 005. How complete a year must be to count

- Status: accepted
- Date: 2026-12-24
- Deciders: Statystyk's maintainer
- Replaces: the rule of complete years of Hydrolog's ADR-0021, ADR-0022 and ADR-0063 for
  annual extremes; Hydrolog's ADR-0087 takes the same rule there

## Context

`series frequency`, `series homogeneity` and `series seasonality` took the annual maxima of
a daily series from years with a value on every day. Hydrolog's characteristic values took
years with any number of days. Both ends err. At one gauge the highest flood of the record,
in May 2010, was not in the flood frequency because 33 other days of that year are missing;
at others a year of a few weeks raised the mean annual minimum by tens of percent.

The complete years were said to follow KZGW (2017) for floods and WMO-No. 1029 (2009) for
low flows. Both were read again for this record, and **neither asks for complete years**:

- **KZGW (2017)**, the Polish methodology of design floods, defines the annual maximum as the
  highest value of the discharge in the year ("najwyższa w roku wartość przepływu chwilowego
  lub dobowego", p. 6), asks for 30 or more of them (pp. 7 and 9) and completes a shorter
  series by regression on another gauge (p. 63). It has no rule for a year with missing days.
  Read to the letter, a year with a gap has no maximum known to be its highest.
- **WMO-No. 1029** (p. 27) leaves the limit to the study: "for a single year's daily data,
  thresholds of 5 per cent (more than 18 days of data missing) or 10 per cent are often
  used", so 347 or 329 days, and the timing of the missing days "should be carefully
  considered". It warns that gaps gather in the extreme flows (section 3.3.4).
- **IMGW-PIB** publishes no characteristic of a half-year or year with a break.

Other sources differ too. ECA&D asks for 350 days, and Gudmundsson et al. (2018) take it for discharge
as "very conservative rules which may be relaxed". WMO-No. 1203 (4.4.1) sets no limit for an
extreme. The United Kingdom's NRFA flags old records with more than 25 % missing and keeps an
incomplete year whose maximum is high. None gives a tested number for
discharge.

It was tested. Real gaps of other gauges were laid on 30 % of the years of 40 complete
records of four providers, 20 times each. The root mean square error, in %:

| A year counts with | Mean annual minimum | Mean annual maximum | 100-year flood (GEV) |
|---|---|---|---|
| any number of days | 40.1 | 5.0 | 6.0, on average 2.8 too low |
| **300 days** | **4.3** | **3.6** | **7.7** |
| 330 days | 5.1 | 4.4 | 9.1 |
| 350 days | 6.1 | 5.2 | 10.2 |
| every day | 8.3 | 5.8 | 11.7 |
| a gap that holds at most 10 % of the gauge's extremes | 4.9 | 4.0 | 8.3 |

A year lost adds more error than a gap in it. A limit by season brings nothing over one by
days and needs ten good years to know the season.

## Decision

1. **A hydrological year has an annual minimum, mean and maximum when at least 300 of its
   days have a value.** One limit for the three. The option `min_year_days` (1 to 366) moves
   it; 366 asks for every day of the year. **The default is wider than what the sources above
   use** (329 to 350 days, or no gap), by the test and not by a source. A study that must
   rest only on maxima known to be the highest of their year, as KZGW (2017) defines them, or
   on characteristics as IMGW-PIB publishes them, sets 366; 347 and 329 are the limits
   WMO-No. 1029 reports. Every text that names the default says so.
2. **A year that the record begins or ends inside has none**, however many days it has: its
   missing days are a season, the same one in every record that starts in January. The
   record is the whole input, not the years asked for.
3. **The years used with missing days are given with their days**
   (`years_with_missing_days` in the result; the notice names the lowest number), so a reader
   can judge a maximum of a year that lost 60 days. `incomplete_years` lists the years left
   out, as before.
4. **A flood does not disappear in silence.** A year left out whose maximum is above that of
   every year used (for minima: below) is named by the notice `extreme_left_out` with its
   value, its date and its days. IMGW-PIB's half-years follow it: a year with one half-year
   only is named by `years_with_one_half_left_out`, and by `extreme_left_out` when its known
   half-year is beyond every year used.
5. **One place.** `usable_years`, `record_cut_years`, `annual_extremes` and `MIN_YEAR_DAYS`
   are public, and Hydrolog takes them from here. The notices of the years
   (`record_cuts_years`, `short_years_left_out`, `years_with_one_half_left_out`,
   `years_with_missing_days`, `extreme_left_out`) have one text in both tools; they replace `incomplete_years`, which
   told neither why a year was left out nor what it held.
6. The median annual duration curve keeps complete years: its interval counts independent
   whole curves. `series harmonics` keeps its own limit (300 values, ADR-0031). A sum needs
   every day.

## Consequences

- Records with gaps gain years; a record without gaps does not change. Of 2,772 gauges with
  ten or more years 705 gain at least one, the 100-year flood moves by more than 5 % at
  3.3 %, and 28 reach ten years that count for the first time.
- `computation_version` rises for the three commands.

## The strongest case against

Gauges fail in floods. With half of the gaps moved onto the annual maximum, the mean annual
maximum is 2.3 % too low at 300 days, 0.5 % at 350. The whole error is still smaller at 300
(5.3 against 6.1 %). Whoever knows that a gauge fails in floods raises `min_year_days`.

And 300 is the project's own number. Against every day of the year (366) it gains years and
floods that were measured (28 of the 2,772 gauges reach ten years only with it) and
halves the error of the mean annual minimum in the test; it loses the certainty that each
annual maximum is the highest of its year.

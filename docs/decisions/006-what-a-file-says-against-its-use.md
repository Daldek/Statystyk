# ADR-006: What a file says against its use

Status: accepted · Date: 2026-12-25

## Context

A file may say that its numbers are not what a command takes them for, and the commands
passed over it:

- `series frequency` with a daily export and without `date_column` fitted the
  distributions to every day as if each were an annual maximum: 4383 "years" of 12;
- `series trend` on a file sorted from the newest year gave the slope the wrong sign;
- annual minima (`statistic` `min` of a `hydrolog-series/1`) were fitted as maxima;
- directions in radians (`[rad]`) were read as degrees, all of them in the sector of north.
- a column with decimal points and a `1,234` was read with a decimal comma: 1.234.

## Decision

1. **Annual minima are refused by `series frequency`**: `data_error`, `details.reason`
   `annual_minima`. The document names them itself. The tests of `series trend` and
   `series homogeneity` hold for minima too and take them.
2. **A time that no option names is told, not used.** When neither `date_column` nor
   `year_column` is given and the file has a column `date`, `time` or `year` with a time in
   every row, two warnings may follow: `several_values_a_year` (`series frequency`,
   `series homogeneity`) when the years repeat, or when dates are more than two a
   hydrological year, and `rows_not_in_time_order` (`series trend`, `series homogeneity`).
   The result stays: peaks above a threshold or an order of the user's own are possible.
3. **A column of directions in another unit than degrees is refused** (`unit_mismatch`), by
   `series rose` and `series mean-vector`. Every other command keeps the unit of its input
   and has nothing to compare.
4. **Numbers with both marks**: a column with decimal points and a `1,234`, or with decimal
   commas and a `1.234`, is refused (`thousands_separator`). A column of whole numbers with
   `1,234` and no point stays 1.234: nothing in it tells one comma from the other.
5. `computation_version` rises by one for every command: the last rule holds for each file.
   No other number changes.

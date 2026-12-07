<!-- BEGIN statystyk -->
## Statystyk

Statystyk computes the general statistics of a series locally: frequency of annual maxima with quantile intervals, Mann-Kendall trend with Sen's slope, homogeneity, harmonics, seasonality of annual extremes, threshold events, duration curves, daily and monthly statistics. A dated series is read by hydrological years (November to October). Not for fetching series (use Obserwator) or hydrological quantities such as characteristic flows, low flows or baseflow (use Hydrolog).

Rule: discover, check, run, read.

1. Discover: `statystyk commands list`, then `statystyk commands schema --command NAME`; do not guess options.
2. Check: add `--check` to a command that writes a file (`commands guide`, `commands batch` with `--output`); an existing file is replaced only with `--force`.
3. Run with `--json`: the result is a `statystyk-result/1` envelope with the command's `computation_version`, an error a `statystyk-error/1` document (decide by `code`).
4. Read `result` and `notices`; pass the notices on.

<!-- statystyk:block_commands -->

Update this block: `statystyk commands guide --format agents-md-block --inject AGENTS.md`.
Full guide: https://raw.githubusercontent.com/Daldek/Statystyk/main/AGENTS.md
<!-- END statystyk -->

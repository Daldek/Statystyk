# Statystyk: statistics of measured series for engineers and researchers

## What it is

Statystyk computes the statistics of a measured series: the frequency of annual
maxima with return-period quantiles, trends, homogeneity, harmonics, seasonality,
threshold events, duration curves, daily and monthly statistics, direction roses,
mean vectors and joint frequency tables. It reads numbers or local files that you
exported and downloads nothing. Engineers and researchers use it through its CLI,
its Python library or its MCP and REST servers.

## Installation

Prerequisites: Git and [uv](https://docs.astral.sh/uv/getting-started/installation/).

```sh
uv tool install "git+https://github.com/Daldek/Statystyk.git@v0.5.0"
statystyk --version
```

## First use

1. List the commands: `statystyk commands list`.
2. See the options of one command: `statystyk commands schema --command "series trend"`.
3. Test a series for a trend:

   ```sh
   statystyk series trend --values 312,287.5,401.2,355.9,298.4,420.7,389.1,450.3,433.8,470.2 --json
   ```

4. Compute flood quantiles from your own dated CSV series:

   ```sh
   statystyk series frequency --input-file q_daily.csv --value-column Q --date-column date --return-periods-years 10,50,100 --json
   ```

## More

- [Usage guide](https://github.com/Daldek/Statystyk/blob/main/docs/USAGE.md)
- [Handbook of applied hydrology](https://github.com/Daldek/Hydrolog/blob/main/docs/podrecznik/README.md) (Polish), with Statystyk's formulas explained
- [Changelog](https://github.com/Daldek/Statystyk/blob/main/CHANGELOG.md)
- [Licence](https://github.com/Daldek/Statystyk/blob/main/LICENSE)

MIT licence · Author: Piotr de Bever ([Daldek](https://github.com/Daldek))

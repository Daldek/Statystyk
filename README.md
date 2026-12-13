# Statystyk: general statistics of a series for engineers and researchers

Statystyk analyses time series: trends, extremes, homogeneity, seasonal patterns and
duration curves, plus direction roses and joint frequency tables. Use its CLI or Python
library with measurements already exported to a local file; it does not fetch data.

## Install

1. Install Python 3.12 or newer, Git and [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Install the tagged release (not on PyPI):

   ```sh
   uv tool install "git+https://github.com/Daldek/Statystyk.git@v0.2.1"
   ```

3. Check the installed tool:

   ```sh
   statystyk --version
   statystyk commands list
   ```

For the Python library or optional MCP/REST servers, see the [usage guide](docs/USAGE.md).

## First use

```sh
statystyk commands schema --command "series trend"
statystyk series trend --values 312,287.5,401.2,355.9,298.4,420.7,389.1,450.3,433.8,470.2 --json
statystyk series frequency --input-file /data/q_daily.csv --value-column Q --date-column date --return-periods 10,50,100 --json
```

Replace `/data/q_daily.csv` with your own dated CSV series. See the [usage guide](docs/USAGE.md)
for file formats, options, worked examples and the other interfaces.

## More

- [Usage guide](docs/USAGE.md) · [Changelog](CHANGELOG.md) · [MIT licence](LICENSE)
- [Specification](docs/SPEC.md) · [Decisions](docs/DECISIONS.md) · [Formulas](docs/FORMULAS.md)

Author: Piotr de Bever ([Daldek](https://github.com/Daldek)).

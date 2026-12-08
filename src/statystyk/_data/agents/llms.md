# Statystyk

> A Python library, CLI, MCP server and REST server for the general statistics of a series: the frequency of annual maxima with quantile intervals, the Mann-Kendall trend with Sen's slope, homogeneity tests, harmonics of the annual cycle, the seasonality of annual extremes, threshold events, duration curves, daily and monthly statistics. It computes offline on numbers or local CSV/JSON files.

Statystyk does not fetch measurement series, which Obserwator exports to CSV and Archiwista hands off as `hydrolog-series/1`, and it computes no hydrological quantities (characteristic flows, low flows, baseflow, hydrographs), which Hydrolog does. A dated series is read by hydrological years (1 November to 31 October).

Interfaces: Python (<!-- statystyk:python_example -->), the CLI (`statystyk <group> <verb> --option value --json`), the MCP server (`statystyk mcp --allow-dir DIR`; a tool is an `operation_id`) and the REST server (`statystyk server`, `POST /api/v1/<group>/<verb>`). Install with `pip install "statystyk @ git+https://github.com/Daldek/Statystyk.git@v0.2.1"`; the extras are `mcp`, `server` and `all`.

Work in four steps: discover (`statystyk commands list`, `statystyk commands schema --command NAME`), check (`--check` for commands that write a file), run, read (`result`, `notices`). A result is a `statystyk-result/1` envelope with the command's `computation_version`; an error is a `statystyk-error/1` document whose `code` is one of: <!-- statystyk:error_codes -->.

Command groups: <!-- statystyk:group_names -->.

## Documentation

- [AGENTS.md](https://raw.githubusercontent.com/Daldek/Statystyk/main/AGENTS.md): the full guide for agents: interfaces, envelope, error codes, command index, typical flows
- [README.md](https://raw.githubusercontent.com/Daldek/Statystyk/main/README.md): what Statystyk is for, installation, quick start and MCP client configuration
- [Usage](https://raw.githubusercontent.com/Daldek/Statystyk/main/docs/USAGE.md): task-oriented guide to the commands, the inputs and the Python modules, and the names of Hydrolog 0.12.0
- [Specification](https://raw.githubusercontent.com/Daldek/Statystyk/main/docs/SPEC.md): what each command computes, its inputs, results, notices and versions
- [Changelog](https://raw.githubusercontent.com/Daldek/Statystyk/main/CHANGELOG.md): changes per release

## Optional

- [Formulas](https://raw.githubusercontent.com/Daldek/Statystyk/main/docs/FORMULAS.md): the formulas of the computation standard, with their ranges and sources
- [Decisions](https://raw.githubusercontent.com/Daldek/Statystyk/main/docs/DECISIONS.md): architecture decision records

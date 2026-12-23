# Statystyk: instructions for agents developing the project

Statystyk computes the general statistics of a series (frequency of annual maxima,
trend, homogeneity, harmonics, seasonality, threshold events, duration curves, daily
and monthly statistics, direction roses, the mean vector and joint frequency tables).
Profile `tool` (DEV-1.1), on the framework Szkarpawa (pinned by its tag `v0.4.0`):
Statystyk declares `statystyk.tool.TOOL` and Szkarpawa makes its
Python API, CLI (`statystyk`), MCP server (`statystyk mcp`), REST server
(`statystyk server`) and agent guides. It computes offline and keeps no store. It was
cut from Hydrolog `0.12.0` with its git history (ADR-001). User documentation:
[README.md](README.md). Nogat standard 1.8:
[DEVELOPMENT_STANDARDS](https://github.com/Daldek/Nogat/blob/main/standards/DEVELOPMENT_STANDARDS.md),
[AGENT_INTERFACE](https://github.com/Daldek/Nogat/blob/main/standards/AGENT_INTERFACE.md),
[COMPUTATIONS](https://github.com/Daldek/Nogat/blob/main/standards/COMPUTATIONS.md).

## Critical rules

- Work on a topic branch `<type>/<topic>` from `develop`; Conventional Commits in English
  (DEV-4.1); no AI attribution (DEV-4.3); git identity set per repository (DEV-4.2).
- Without the author's approval in the session never merge, tag, publish or rewrite
  shared history (DEV-3.3).
- Run `scripts/gate.sh` before every commit and do not commit while it fails (DEV-7.6).
- The catalog (`src/statystyk/catalog/series.py`, `aggregate.py`) is the single source of
  the Python API, CLI, MCP tools, REST routes and guides (AGI-1.1). Add a command
  there; the interfaces are Szkarpawa's, never Statystyk's code.
- A change of a command's result or error for the same input and options raises its
  `computation_version` and records the corpus again in the same commit (CMP-2.9); a
  new option whose default keeps the result needs no bump, a new output field does.
- A change of a command, option, result schema or error code is a public-interface
  change: start with a plan (DEV-17.4) and record the decision as an ADR (three digits,
  `docs/decisions/NNN-*.md`). Four-digit references (`ADR-0063`) are Hydrolog's records,
  inherited ([docs/DECISIONS.md](docs/DECISIONS.md)).
- Generated files are never edited by hand (DEV-10.4): `AGENTS.md`, `llms.txt`,
  `docs/FORMULAS.md`, `formulas/*.toml`, `src/statystyk/schemas/*.json`, `interface/`;
  regenerate them (Environment and commands). Contract tests compare them with their
  generators.
- Nothing of a domain beyond what ADR-001 keeps (IMGW-PIB's half-years, the
  hydrological year) belongs here: hydrology stays in Hydrolog, meteorology goes to
  Meteorolog. Statystyk carries no alias of Hydrolog's former names.
- Code, docstrings, commits and docs are English (DEV-2.1), NumPy docstrings; the
  Polish texts of the catalog and the guide stand beside the English ones.
- Errors use the registry codes only (ERR-1), finer precision in `details.reason`; the
  classes are Szkarpawa's (`statystyk.SzkarpawaError`).

## Environment and commands

```bash
uv sync --locked --all-extras        # environment in .venv (DEV-6.2, DEV-6.3)
scripts/gate.sh                      # ruff format, ruff check, mypy, pytest + coverage, commits
uv run pytest tests/unit -q          # a part of the tests
uv run pytest -m nightly             # the simulated coverage of the intervals (CMP-6.11), never in the gate
uv run statystyk --help              # the CLI
uv run statystyk mcp --allow-dir .   # the MCP server (stdio, extra [mcp])
STATYSTYK_API_KEY=k uv run statystyk server --port 18072   # the REST server /api/v1 (extra [server])
# regenerate after changing the formulas, the catalog or the results:
uv run scripts/generate_formulas.py          # docs/FORMULAS.md, formulas/*.toml (--check: stale?)
uv run scripts/generate_result_schemas.py    # src/statystyk/schemas/*.json
# the reference corpus (tests/reference/<group>/<verb>.json, C2):
uv run python -m szkarpawa.testing.corpus check --tool statystyk.tool:TOOL --directory tests/reference
uv run python -m szkarpawa.testing.corpus record --tool statystyk.tool:TOOL --directory tests/reference
# regenerate the guides after changing the catalog, src/statystyk/guide.py or the templates:
uv run statystyk commands guide --format agents --output AGENTS.md --force
uv run statystyk commands guide --format llms --output llms.txt --force
# the interface snapshot (Nogat AGI-4.5) after changing the catalog, the CLI, the server or __all__:
uv run python -m szkarpawa.testing.interface write --tool statystyk.tool:TOOL --directory interface
```

Record the corpus only for a new command or a raised version (or a dependency update
whose cases all hold, named in the commit): a float holds within its case's bound, a
relative 1e-12, or 1e-6 for a case flagged `iterative` (Szkarpawa `v0.3.0`). Python
3.12 or newer. The tests are
offline; the tests marked `nightly` are deselected by default and by the gate: before
each release run `uv run pytest -m nightly`, then `uv run scripts/generate_formulas.py`,
and commit `tests/fixtures/formulas/interval-coverage.json` with `docs/FORMULAS.md`.
Tests never use the developer's settings or `nogat.toml`. Coverage floor 80 %.

## Code map

```
src/statystyk/
├── tool.py          # TOOL: the Tool of Szkarpawa (groups, notices, ranges, formula modules, guide)
├── cli.py           # main(): szkarpawa.cli.main(TOOL)
├── __init__.py      # run_command, check_command, validate_command, list_commands, command_schema,
│                    # format_command, parse_command; Szkarpawa's error classes
├── catalog/         # series.py, aggregate.py (Command, Option); inputs.py (series, tables,
│                    # hydrolog-series/1, hand-offs, half-years); notices.py; _series.py, _attribution.py
├── operations/      # one function per command: series.py, aggregate.py; _analysis.py, _common.py
├── frequency.py     # estimators, quantile functions, goodness of fit (specs)
├── extremes.py      # FrequencyAnalysis (Hydrolog's FloodFrequencyAnalysis)
├── intervals.py     # quantile intervals: bootstrap, delta method
├── stationarity.py, homogeneity.py, autocorrelation.py, harmonics.py, seasonality.py, events.py, duration.py
├── directions.py, joint.py   # the direction rose and the mean vector; the joint table (ADR-002)
├── aggregates.py    # daily and monthly statistics, four estimators
├── half_years.py    # IMGW-PIB's half-years and their annual extremes
├── _types.py, _hydrological_year.py   # plotting positions; the hydrological year
├── _formulas.py     # FORMULA_MODULES, DELEGATED
├── _ranges.py, _warnings.py, _attribution.py
├── guide.py, _data/agents/            # the guide's texts and flows; templates of AGENTS.md, llms.txt, block
└── schemas/         # JSON Schemas of the results (generated)
tests/{unit,contract}  tests/reference (the corpus)  tests/fixtures  tests/oracles (frozen)
scripts/  gate.sh, check-commits.sh, generate_formulas.py, generate_result_schemas.py
```

## Documentation map

| For | Read |
|---|---|
| What each command computes | [docs/SPEC.md](docs/SPEC.md) |
| Using it | [docs/USAGE.md](docs/USAGE.md), [README.md](README.md) |
| Why it is the way it is | [docs/DECISIONS.md](docs/DECISIONS.md) (and Hydrolog's inherited records) |
| Formulas and sources | [docs/FORMULAS.md](docs/FORMULAS.md) (generated) |
| Changes for users | [CHANGELOG.md](CHANGELOG.md) |
| Why it exists | Nogat ECO-105 to ECO-108 |

## Session workflow

Start (DEV-17.1): read this file and the progress note, run `git status` and
`git log --oneline -10`, confirm the branch, list the open GitHub issues labelled
`request`. The progress note and the plans are kept outside the repository (ECO-116);
the host's local agent configuration says where. Work on a topic branch from `develop`
(DEV-3.1). End: update the progress note (DEV-17.3) and the CHANGELOG (DOC-7.2) before
the last commit. Change only this repository (DEV-17.5); a need in another project is a
`request` issue there.

## Cross-project context

Registry entry: [ecosystem.yaml](https://github.com/Daldek/Nogat/blob/main/ecosystem.yaml)
(Statystyk). Depends on Szkarpawa (tag). Inputs come from Obserwator (CSV exports,
IMGW-PIB's half-years) and Archiwista (`hydrolog-series/1`, `nogat-handoff/1`).
Consumers, each pinning `v0.2.1`: Hydrolog (its aliases `hydrolog stats <old>` through
`0.14.x` and its GUI), Meteorolog and Oceanolog. Planned: Obserwator (its registry),
Retman and Latarnik. Statystyk `v0.2.1` is a
member of Nogat's release set `v0.9.0`, which installs it with Hydrolog.

## Deviations

- DEV-7.3: the tests have one relaxed mypy override (untyped test functions); `src/` is
  `strict`.
- DEV-8.2: the options and fields of a series carry no unit in their names (`values`,
  `threshold`, `quantiles`): a statistic keeps the unit of its input, which Statystyk
  does not know.

# Statystyk: progress

Version `0.1.0.dev0` on `develop` (REL-1.1); not released. Remote
`https://github.com/Daldek/Statystyk`. Step S1 of Nogat's plan
`docs/plans/2026-12-06-computation-tools.md`, approved by Fable on 2026-12-06
(delegated by the author); the command names decided by Fable on 2026-12-07 under the
author's delegation (question 4, option A; [ADR-001](decisions/001-the-cut-from-hydrolog.md)).

## Status

| Component | State | Note |
|---|---|---|
| The cut from Hydrolog `0.12.0` | done | `git filter-repo` from `v0.12.0` (`cf9e0e1`), 197 commits of history; `b18e1a1` the first own commit, renames only |
| Port to Szkarpawa | done, under review | `statystyk.tool.TOOL` on Szkarpawa `v0.3.0`; the framework's modules removed, imports on `szkarpawa` |
| Nine commands | done, under review | `series frequency|trend|homogeneity|harmonics|seasonality|threshold-events|duration-curve`, `aggregate daily|monthly`; `computation_version` 1 each |
| Reference corpus (C2) | done, under review | `tests/reference/<group>/<verb>.json`: 96 cases (the catalog examples, Hydrolog's F2 cases of the same commands, branch cases), each equal to Hydrolog `0.12.0`'s canonical result |
| Equality with Hydrolog `0.12.0` | done | 52 cases run by both programs and the 65 cases of Hydrolog's corpus (F2): all equal (canonical result, notices, errors; attribution too); the human CLI output of the 21 examples equal |
| Tests | done | 3,172 passed, 8 skipped (declared reference discrepancies), coverage 96.65 %; Hydrolog's tests of the moved code adapted, those of Hydrolog-only code deleted |
| Generated files | done | `AGENTS.md`, `llms.txt`, `docs/FORMULAS.md`, `formulas/*.toml`, the nine result schemas, each from its generator |
| Docs | done | README, SPEC, USAGE, DECISIONS (ADR-001 and the inherited records), CHANGELOG, CLAUDE, SECURITY, `.env.example` |
| Gate and CI | done | gate green on Szkarpawa `v0.2.0` (3,172 passed); on GitHub the corpus failed on other CPUs for six `series frequency` cases of iterative fits (Nelder-Mead, brentq; relative up to 2e-8), now flagged `iterative` (Fable's rule of 2026-12-07, Szkarpawa `v0.3.0`: 1e-6 for such a case, 1e-12 otherwise), recorded values kept |

## Next

- [ ] The gate green on the port; review; release `0.1.0` and tag `v0.1.0` with the
  author's approval (REL-6.6: the release set pins one Szkarpawa).
- [ ] H1 (Hydrolog `0.14.0`): Hydrolog depends on Statystyk; `hydrolog stats <old>` for
  the nine commands become aliases with the notice `deprecated` through `0.14.x`,
  removed in `0.15.0`; its GUI on Statystyk's library.
- [ ] M1 (Meteorolog `0.1.0`): the meteorological statistics on Statystyk.
- [ ] X1 (Oceanolog `0.1.0`): its general analyses on Statystyk, after S1's tag.
- [ ] O1 (Obserwator): its registry calls `statystyk series ...` and fingerprints results
  by `(program, command, computation_version)` (C3).
- [ ] R1 (Retman, Latarnik): the routes of Statystyk.

## Open questions

- None of Statystyk's own. A year start other than 1 November, if a consumer asks, is
  a new option whose default keeps today's results (ADR-001).

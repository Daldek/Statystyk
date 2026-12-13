# Statystyk: progress

The current release is 0.2.1 (tag `v0.2.1`, 2026-12-08), a patch by Nogat REL-2.4 from
`hotfix/szkarpawa-0.4.0` off `v0.2.0` (`8b20610`) that only re-pins Szkarpawa to
`v0.4.0`, approved by the author on 2026-12-08. Before it: 0.2.0 (tag `v0.2.0`,
2026-12-07), an individual release by Nogat REL-2.1 from `chore/release-0.2.0` off
`develop` (`67c3400`): `series rose`, `series mean-vector` and `series
joint-frequency` for Meteorolog and Oceanolog ([ADR-002](decisions/002-direction-rose-mean-vector-joint-frequency.md)), new API, so a minor. The
first, 0.1.0 (tag `v0.1.0`), came from `chore/release-0.1.0` off `develop`
(`be865d1`), requested by the author on 2026-12-07. Repository
`https://github.com/Daldek/Statystyk`; tools pin
`git+https://github.com/Daldek/Statystyk@v0.2.1` (REL-5.1). Step S1 of
Nogat's plan `docs/plans/2026-12-06-computation-tools.md`, approved by Fable on
2026-12-06 (delegated by the author); the command names decided by Fable on 2026-12-07
under the author's delegation (question 4, option A;
[ADR-001](decisions/001-the-cut-from-hydrolog.md)).

## Status

| Component | State | Note |
|---|---|---|
| The cut from Hydrolog `0.12.0` | done | `git filter-repo` from `v0.12.0` (`cf9e0e1`), 197 commits of history; `b18e1a1` the first own commit, renames only |
| Port to Szkarpawa | done | `statystyk.tool.TOOL` on Szkarpawa `v0.4.0` (since 0.2.1; `v0.3.0` before); the framework's modules removed, imports on `szkarpawa` |
| Nine commands | done | `series frequency|trend|homogeneity|harmonics|seasonality|threshold-events|duration-curve`, `aggregate daily|monthly`; `computation_version` 1 each |
| Roses, mean vector, joint table ([ADR-002](decisions/002-direction-rose-mean-vector-joint-frequency.md)) | done | `series rose|mean-vector|joint-frequency` for Meteorolog (W1) and Oceanolog (W2, W4), agreed with both on 2026-12-07; the Tier A `resultant_vector` (oracle only), 22 corpus cases |
| Reference corpus (C2) | done | `tests/reference/<group>/<verb>.json`: 118 cases; the 96 of the nine commands (the catalog examples, Hydrolog's F2 cases of the same commands, branch cases) each equal to Hydrolog `0.12.0`'s canonical result, the 22 of the rose, the mean vector and the joint table ([ADR-002](decisions/002-direction-rose-mean-vector-joint-frequency.md)) Statystyk's own |
| Equality with Hydrolog `0.12.0` | done | 52 cases run by both programs and the 65 cases of Hydrolog's corpus (F2): all equal (canonical result, notices, errors; attribution too); the human CLI output of the 21 examples equal |
| Tests | done | 3,342 passed, 8 skipped (declared reference discrepancies), coverage 96.66 %; Hydrolog's tests of the moved code adapted, those of Hydrolog-only code deleted |
| Generated files | done | `AGENTS.md`, `llms.txt`, [`docs/FORMULAS.md`](FORMULAS.md), `formulas/*.toml`, the twelve result schemas, each from its generator |
| Docs | done | README, [SPEC](SPEC.md), [USAGE](USAGE.md), [DECISIONS](DECISIONS.md) ([ADR-001](decisions/001-the-cut-from-hydrolog.md), [ADR-002](decisions/002-direction-rose-mean-vector-joint-frequency.md) and the inherited records), CHANGELOG, CLAUDE, SECURITY, `.env.example` |
| Gate and CI | done | 0.2.1: gate green on `hotfix/szkarpawa-0.4.0` (Szkarpawa `v0.4.0`; 3,342 passed, 8 skipped, 96.66 %, as 0.2.0); 0.2.0: gate green on `chore/release-0.2.0` (Szkarpawa `v0.3.0`; 3,342 passed, 96.66 %); 0.1.0: gate green on `develop` `be865d1` (3,172 passed, 96.65 %) and CI green there; the six `series frequency` cases of iterative fits (Nelder-Mead, brentq; relative up to 2e-8 across CPUs) are flagged `iterative` (Fable's rule of 2026-12-07, Szkarpawa `v0.3.0`: 1e-6 for such a case, 1e-12 otherwise), recorded values kept |

## Next

- [x] H1 (Hydrolog `0.14.0`, 2026-12-08): Hydrolog depends on Statystyk; `hydrolog stats
  <old>` for the nine commands are aliases with the notice `deprecated` through
  `0.14.x`, removed in `0.15.0`; its GUI on Statystyk's library. Hydrolog `0.14.2`
  pins `v0.2.1`.
- [x] M1 (Meteorolog `0.1.0`, 2026-12-08): the meteorological statistics and the wind
  rose on Statystyk `v0.2.0`; Meteorolog `0.1.1` pins `v0.2.1`.
- [x] X1 (Oceanolog `0.1.0`, 2026-12-08): its general analyses, the current and wave
  roses on Statystyk `v0.2.0`; Oceanolog `0.1.1` and `0.2.0` pin `v0.2.1`.
- [x] Nogat's release set `v0.9.0` (2026-12-13) installs Statystyk `v0.2.1` with
  Hydrolog `v0.14.2`.
- [ ] O1 (Obserwator): its registry calls `statystyk series ...` and fingerprints results
  by `(program, command, computation_version)` (C3).
- [ ] R1 (Retman, Latarnik): the routes of Statystyk.

## Open questions

- None of Statystyk's own. A year start other than 1 November, if a consumer asks, is
  a new option whose default keeps today's results ([ADR-001](decisions/001-the-cut-from-hydrolog.md)).

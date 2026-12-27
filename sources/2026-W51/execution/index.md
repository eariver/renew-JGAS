# Survey Production execution index — 2026-W51

This file records run context and navigation. Read current machine facts from `sources/2026-W51/production-state.json` and its typed pointers; the sections below are not a live State summary.

## Current authority

- Issue / edition: `2026-W51`
- Research Profile: `WEEKLY`
- Publication Profile: `WEEKLY_MAGAZINE`
- Work branch: `weekly/2026-W51-v2-work`
- Start-of-run reviewed `main`: `6b5a7fa3769098fe29e28cfe4e1cb9cab534a6e6`
- Run started: `2026-12-27T22:31:42Z`
- Initial requested stop (historical): `ARCHITECTURE_REVIEW`
- Initial objective: see `sessions/w51-init-20261227.md`, Starting authority.
- Execution mode/transport: see each session's Deterministic execution transport section.
- Production Profile: `sources/2026-W51/production-profile.json`
- Production State: `sources/2026-W51/production-state.json`

## Human Gates

- Machine review history path, relative to `sources/2026-W51`: `gates/review-index.json`
- Before the first decision, the history may be absent; absence or NOT_CONFIGURED is not approval.
- Pending review target: follow the version-bound session/review presentation and State-bound stage artifacts; do not infer it from an old approval.
- Active approvals: follow `human_gate_provenance` in Production State, not the newest historical approval.

## Publication Candidate

- Follow the exact named publication artifact in State-bound checkpoints or active Preview approval.
- Candidate/PDF bytes and review validity must be checked by existing Core before action.

## Grok/X

- Profile applicability policy: `REQUIRED_BY_PROFILE`
- Intake mode: Human-placed DailyX observation corpus at `origin/main:human/x-source_intake/` (no separate Grok Drive task run)
- Imported DailyX Raw: `external/x/dailyx/raw/2026-12-13_0700.md` through `2026-12-19_0700.md` (7 exact-byte files, SHA-256 verified against `git show origin/main:human/x-source_intake/<name>`); observation periods cover `2026-12-12 07:00 JST` through `2026-12-19 07:00 JST`; W51 cutoff is `2026-12-19 08:00 JST` (from `2026-12-18T18:00:00-05:00`), leaving a 07:00-08:00 JST boundary gap; `2026-12-20_0700.md` was not copied or used. DailyX remains `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY`
- Latest result disposition: raw DailyX import only (7 files; no DailyX provenance or X Source Intake v2 disposition yet)
- Non-X collectors: `arxiv-api-2026-W51-20261227T223156Z`, `github-releases-2026-W51-20261227T223352Z`, and `official-pages-2026-W51-20261227T223401Z` all `success` with 0 errors; combined report `collectors/source-intake-report.json`; raw provenance `raw-index.json` PASS 42/42

## Deviations

- Observation: DailyX observation periods end at 07:00 JST while the W51 cutoff is 08:00 JST; the 07:00-08:00 JST boundary interval is not covered by DailyX and no Dec 20 post-cutoff corpus was used.
- Local invocation note: `scripts/source_intake.py --output-root .` wrote a stray root `source-intake-report.json`; it was removed and the truthful combined edition report was written from the actual successful `collector-run.json` files.

## Shared Core defects

- None recorded at initialization.

## Sessions

- `sessions/w51-init-20261227.md`

## Final disposition

See session records and Production State. Initial execution disposition is recorded in `sessions/w51-init-20261227.md`.

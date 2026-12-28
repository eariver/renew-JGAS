# Survey Production execution index — 2026-W52

This file records run context and navigation. Read current machine facts from `sources/2026-W52/production-state.json` and its typed pointers; the sections below are not a live State summary.

## Current authority

- Issue / edition: `2026-W52`
- Research Profile: `WEEKLY`
- Publication Profile: `WEEKLY_MAGAZINE`
- Work branch: `weekly/2026-W52-v2-work`
- Start-of-run reviewed `main`: `89328fac55658bf3100d21d3a792e7360de41778`
- Run started: `2026-12-28T11:31:21Z`
- Initial requested stop (historical): `ARCHITECTURE_REVIEW`
- Initial objective: see `sessions/w52-init-20261228.md`, Starting authority.
- Execution mode/transport: see each session's Deterministic execution transport section.
- Production Profile: `sources/2026-W52/production-profile.json`
- Production State: `sources/2026-W52/production-state.json`

## Human Gates

- Machine review history path, relative to `sources/2026-W52`: `gates/review-index.json`
- Before the first decision, the history may be absent; absence or NOT_CONFIGURED is not approval.
- Pending review target: follow the version-bound session/review presentation and State-bound stage artifacts; do not infer it from an old approval.
- Active approvals: follow `human_gate_provenance` in Production State, not the newest historical approval.

## Publication Candidate

- Follow the exact named publication artifact in State-bound checkpoints or active Preview approval.
- Candidate/PDF bytes and review validity must be checked by existing Core before action.

## Grok/X

- Profile applicability policy: `REQUIRED_BY_PROFILE`
- Intake mode: Human-placed DailyX observation corpus at `origin/main:human/x-source_intake/` (no separate Grok Drive task run)
- Imported DailyX Raw: `external/x/dailyx/raw/2026-12-20_0700.md` through `2026-12-26_0700.md` (7 exact-byte files, SHA-256 verified against `git show origin/main:human/x-source_intake/<name>`); observation periods cover `2026-12-19 07:00 JST` through `2026-12-26 07:00 JST`; W52 cutoff is `2026-12-26 08:00 JST` (from `2026-12-25T18:00:00-05:00`), leaving a 07:00-08:00 JST boundary gap; no post-cutoff corpus was copied or used. DailyX remains `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY`
- Latest result disposition: DailyX raw import complete (7 files); non-X collectors `arxiv-api-2026-W52-20261228T113133Z`, `github-releases-2026-W52-20261228T113325Z`, and `official-pages-2026-W52-20261228T113337Z` all `success` with 0 errors; combined report `collectors/source-intake-report.json`; raw provenance `raw-index.json` PASS 42/42

## Deviations

- Observation: DailyX observation periods end at 07:00 JST while the W52 cutoff is 08:00 JST; the 07:00-08:00 JST boundary interval is not covered by DailyX and no post-cutoff corpus was used.
- Local invocation note: `scripts/source_intake.py --output-root .` wrote a stray root `source-intake-report.json`; it was removed and the truthful combined edition report was written from the actual successful `collector-run.json` files.

## Shared Core defects

- None recorded.

## Sessions

- `sessions/w52-init-20261228.md`

## Final disposition

See session records and Production State. Latest session stopped at `ISSUE_INITIALIZED` (`next_action=stage:discovery`, `terminal_reason=null`, both Human gates `pending`); no Discovery or Screening started.

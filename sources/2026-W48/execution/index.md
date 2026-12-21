# Survey Production execution index — 2026-W48

This file records run context and navigation. Read current machine facts from `sources/2026-W48/production-state.json` and its typed pointers; the sections below are not a live State summary.

## Current authority

- Issue / edition: `2026-W48`
- Research Profile: `WEEKLY`
- Publication Profile: `WEEKLY_MAGAZINE`
- Work branch: `weekly/2026-W48-v2-work`
- Start-of-run reviewed `main`: `16e1feee8be6ba926021af1ee08984078f8765c6`
- Run started: `2026-12-21T16:21:44Z`
- Initial requested stop (historical): `ARCHITECTURE_REVIEW`
- Initial objective: see `sessions/w48-init-20261221.md`, Starting authority.
- Execution mode/transport: see each session's Deterministic execution transport section.
- Production Profile: `sources/2026-W48/production-profile.json`
- Production State: `sources/2026-W48/production-state.json`

## Human Gates

- Machine review history path, relative to `sources/2026-W48`: `gates/review-index.json`
- Before the first decision, the history may be absent; absence or NOT_CONFIGURED is not approval.
- Pending review target: follow the version-bound session/review presentation and State-bound stage artifacts; do not infer it from an old approval.
- Active approvals: follow `human_gate_provenance` in Production State, not the newest historical approval.

## Publication Candidate

- Follow the exact named publication artifact in State-bound checkpoints or active Preview approval.
- Candidate/PDF bytes and review validity must be checked by existing Core before action.

## Grok/X

- Profile applicability policy: `REQUIRED_BY_PROFILE`
- Intake mode: Human-placed DailyX observation corpus (no separate Grok Drive task run under the renewal policy)
- Imported DailyX Raw: `external/x/dailyx/raw/2026-11-22_0700.md` through `2026-11-28_0700.md` (7 exact-byte files from `origin/main:human/x-source_intake/`); observation periods cover `2026-11-21 07:00 JST` through `2026-11-28 07:00 JST`, with the W48 cutoff at `2026-11-28 08:00 JST` boundary note recorded in session; DailyX remains `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY`
- Latest result disposition: raw import complete for initialization; no Discovery/Screening disposition yet

## Deviations

- None material at initialization; see session `sessions/w48-init-20261221.md` for the DailyX 07:00/08:00 JST cutoff boundary observation and the removed stray root `source-intake-report.json` invocation note.

## Shared Core defects

- None recorded at initialization.

## Sessions

- `sessions/w48-init-20261221.md`

## Final disposition

See session records and Production State. Initial execution disposition is recorded in `sessions/w48-init-20261221.md`.

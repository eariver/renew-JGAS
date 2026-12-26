# Survey Production execution index — 2026-W50

This file records run context and navigation. Read current machine facts from `sources/2026-W50/production-state.json` and its typed pointers; the sections below are not a live State summary.

## Current authority

- Issue / edition: `2026-W50`
- Research Profile: `WEEKLY`
- Publication Profile: `WEEKLY_MAGAZINE`
- Work branch: `weekly/2026-W50-v2-work`
- Start-of-run reviewed `main`: `cf6fb5455670d99fdffc2e942af8be50262a0237`
- Run started: `2026-12-26T09:59:30Z`
- Initial requested stop (historical): `ARCHITECTURE_REVIEW`
- Initial objective: see `sessions/w50-init-20261226.md`, Starting authority.
- Execution mode/transport: see each session's Deterministic execution transport section.
- Production Profile: `sources/2026-W50/production-profile.json`
- Production State: `sources/2026-W50/production-state.json`

## Human Gates

- Machine review history path, relative to `sources/2026-W50`: `gates/review-index.json`
- Before the first decision, the history may be absent; absence or NOT_CONFIGURED is not approval.
- Pending review target: follow the version-bound session/review presentation and State-bound stage artifacts; do not infer it from an old approval.
- Active approvals: follow `human_gate_provenance` in Production State, not the newest historical approval.

## Publication Candidate

- Follow the exact named publication artifact in State-bound checkpoints or active Preview approval.
- Candidate/PDF bytes and review validity must be checked by existing Core before action.

## Grok/X

- Profile applicability policy: `REQUIRED_BY_PROFILE`
- Intake mode: Human-placed DailyX observation corpus (no separate Grok Drive task run under the renewal policy)
- Imported DailyX Raw: `external/x/dailyx/raw/2026-12-06_0700.md` through `2026-12-12_0700.md` (7 exact-byte files from `origin/main:human/x-source_intake/`); observation periods cover `2026-12-05 07:00 JST` through `2026-12-12 07:00 JST`, with the W50 cutoff at `2026-12-12 08:00 JST` boundary note recorded in session; DailyX remains `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY`
- Latest result disposition: DailyX provenance `COMPLETE_IMPORT` (7 files, discovery_ids bound to 40 Discovery records) and X Source Intake v2 `COMPLETE`/`NOT_REQUIRED` validated; DailyX used as discovery/community signal only and primary/official pages captured for key events (see session actions)

## Deviations

- See session `sessions/w50-init-20261226.md`: DailyX 07:00/08:00 JST cutoff boundary observation; removed stray root `source-intake-report.json` invocation note; Midjourney official Version 9 page HTTP 403 truthful capture (no primary mirror); DeepMind AlphaFold Kinome gzip capture followed by decoded recapture; W49 HOLD/INSPECT fresh recheck captures byte-identical with no W50 signal.

## Shared Core defects

- None recorded.

## Sessions

- `sessions/w50-init-20261226.md`

## Final disposition

See session records and Production State. Latest session stopped at `EVIDENCE_REVIEWED` (`next_action=stage:selection`) before Selection/Architecture/Human Gate; see `sessions/w50-init-20261226.md` Actions/End state for exact artifact hashes and validation results.

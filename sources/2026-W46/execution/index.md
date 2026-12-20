# Survey Production execution index — 2026-W46

This file records run context and navigation. Read current machine facts from `sources/2026-W46/production-state.json` and its typed pointers; the sections below are not a live State summary.

## Current authority

- Issue / edition: `2026-W46`
- Research Profile: `WEEKLY`
- Publication Profile: `WEEKLY_MAGAZINE`
- Work branch: `weekly/2026-W46-v2-work`
- Start-of-run reviewed `main`: `6d8f64d4d0e48a31107d4de1d6c23501f8498f77`
- Run started: `2026-12-20T12:30:59Z`
- Initial requested stop (historical): `ARCHITECTURE_REVIEW`
- Initial objective: see `sessions/w46-init-20261220.md`, Starting authority.
- Execution mode/transport: see each session's Deterministic execution transport section.
- Production Profile: `sources/2026-W46/production-profile.json`
- Production State: `sources/2026-W46/production-state.json`

## Human Gates

- Machine review history path, relative to `sources/2026-W46`: `gates/review-index.json`
- Before the first decision, the history may be absent; absence or NOT_CONFIGURED is not approval.
- Pending review target: follow the version-bound session/review presentation and State-bound stage artifacts; do not infer it from an old approval.
- Active approvals: follow `human_gate_provenance` in Production State, not the newest historical approval.
- Review dossier: `reviews/architecture-r1.md` (presented for genuine Human `ARCHITECTURE_REVIEW`; Human decision PENDING, no approval recorded or inferred).

## Publication Candidate

- Follow the exact named publication artifact in State-bound checkpoints or active Preview approval.
- Candidate/PDF bytes and review validity must be checked by existing Core before action.

## Grok/X

- Profile applicability policy: `REQUIRED_BY_PROFILE`
- Intake mode: Human-placed DailyX observation corpus (no separate Grok Drive task run under the renewal policy)
- DailyX provenance: `external/x/dailyx/dailyx-source-provenance-v0.1.json` (`COMPLETE_IMPORT`, `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY`); X intake manifest: `external/x/x-source-intake-v2.json` (`decision=NOT_REQUIRED`, `runs=[]`, `status=COMPLETE`)
- Imported DailyX Raw: `external/x/dailyx/raw/2026-11-08_0700.md` through `2026-11-14_0700.md` (7 exact-byte files); actual file-metadata observation windows cover `2026-11-07 07:00 JST` through `2026-11-14 07:00 JST`, with the W46 cutoff at `2026-11-14 08:00 JST` boundary note recorded in session
- Latest result disposition: Discovery 37 records (`discovery-accepted-v2.json`), Screening 37 decisions (`KEEP=20`, `MAYBE=6`, `INSPECT=1`, `DROP=10`), Evidence 27 records (`VERIFIED=19`, `PARTIAL=8`), Selection 27 Matrix candidates (`SELECTED=24` [14 `PRIMARY`, 10 `SUPPORTING`], `HOLD=2`, `INSPECT=1`), Architecture `PROPOSED` (6 packages), State `ARCHITECTURE_ESTABLISHED` (`next_action=ARCHITECTURE_REVIEW`, `terminal_reason=HUMAN_GATE_REACHED`; `architecture_review=pending`, `publication_preview=pending`)
- Latest Drive task-file path/reference: none (DailyX repository placement mode; no `grok-task.md` run recorded)

## Deviations

- None material. Captured primary pages sometimes include later updates/metadata dates (e.g., Gemini 4 Hydrogen page updated 2026-11-16; METR PDF metadata 2026-11-23) and are recorded as per-record limitations. DailyX 07:00 JST window ends one hour before W46 cutoff; the 07:00-08:00 JST gap is noted and no Nov 15 corpus was used. Negative-space and W45 recheck items are recorded in Discovery/Screening as DROP where not promoted.

## Shared Core defects

- None recorded in `2026-W46`; no shared-Core edits/changes were made in this edition stage.

## Sessions

- `sessions/w46-init-20261220.md`

## Final disposition

See session records and Production State. Current disposition is `ARCHITECTURE_ESTABLISHED` (`next_action=ARCHITECTURE_REVIEW`, `terminal_reason=HUMAN_GATE_REACHED`), stopped at Human `ARCHITECTURE_REVIEW` pending with no approval recorded; details and exact Gate-input hashes are recorded in `sessions/w46-init-20261220.md` and `reviews/architecture-r1.md`.

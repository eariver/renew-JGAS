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
- Active Architecture Review approval: `gates/architecture-approval.json`（SHA-256 `7bdfa95404a0248dee1a03288fb8561f18e421b82faf848bfa400c1af1e9f723`）, recorded for reviewed commit `6d6f8ecaefd2d01fa8b30bd230ae124a69d9921f` at `2026-12-20T15:05:19Z`; review record `gates/reviews/architecture-r1.json`, index `gates/review-index.json`. Human gates in State: `architecture_review=approved`, `publication_preview=pending`.
- Review dossier / historical records: `reviews/architecture-r1.md` (Human decision now `APPROVED`; no changes requested, regeneration boundary not applicable); `sessions/w46-init-20261220.md` (Drafting/Synthesis and DRAFT_COMPLETE actions; no publication render/PDF/candidate produced).

## Publication Candidate

- Follow the exact named publication artifact in State-bound checkpoints or active Preview approval.
- Candidate/PDF bytes and review validity must be checked by existing Core before action.

## Grok/X

- Profile applicability policy: `REQUIRED_BY_PROFILE`
- Intake mode: Human-placed DailyX observation corpus (no separate Grok Drive task run under the renewal policy)
- DailyX provenance: `external/x/dailyx/dailyx-source-provenance-v0.1.json` (`COMPLETE_IMPORT`, `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY`); X intake manifest: `external/x/x-source-intake-v2.json` (`decision=NOT_REQUIRED`, `runs=[]`, `status=COMPLETE`)
- Imported DailyX Raw: `external/x/dailyx/raw/2026-11-08_0700.md` through `2026-11-14_0700.md` (7 exact-byte files); actual file-metadata observation windows cover `2026-11-07 07:00 JST` through `2026-11-14 07:00 JST`, with the W46 cutoff at `2026-11-14 08:00 JST` boundary note recorded in session
- Latest result disposition: Discovery 37 records (`discovery-accepted-v2.json`), Screening 37 decisions (`KEEP=20`, `MAYBE=6`, `INSPECT=1`, `DROP=10`), Evidence 27 records (`VERIFIED=19`, `PARTIAL=8`), Selection 27 Matrix candidates (`SELECTED=24` [14 `PRIMARY`, 10 `SUPPORTING`], `HOLD=2`, `INSPECT=1`), Architecture `PROPOSED` (6 packages, `ARCHITECTURE_REVIEW=approved`), Draft `DRAFT_COMPLETE` (6 Draft Packages/Results, Profile Synthesis established with 1,092-character `current_interpretation`), State `DRAFT_COMPLETE` (`next_action=stage:reader-publication-validation`, `terminal_reason=null`; `architecture_review=approved`, `publication_preview=pending`)
- Latest Drive task-file path/reference: none (DailyX repository placement mode; no `grok-task.md` run recorded)

## Deviations

- None material. Captured primary pages sometimes include later updates/metadata dates (e.g., Gemini 4 Hydrogen page updated 2026-11-16; METR PDF metadata 2026-11-23) and are recorded as per-record limitations. DailyX 07:00 JST window ends one hour before W46 cutoff; the 07:00-08:00 JST gap is noted and no Nov 15 corpus was used. Negative-space and W45 recheck items are recorded in Discovery/Screening as DROP where not promoted. Canonical Core retains State `target_gate=ARCHITECTURE_REVIEW` after approval and DRAFT_COMPLETE (not null, matching W45); no manual override was made.

## Shared Core defects

- None recorded in `2026-W46`; no shared-Core edits/changes were made in this edition stage.

## Sessions

- `sessions/w46-init-20261220.md`

## Final disposition

See session records and Production State. Current disposition is `DRAFT_COMPLETE` (`architecture_review=approved`, `publication_preview=pending`, `next_action=stage:reader-publication-validation`, `terminal_reason=null`), stopped before publication rendering/PDF/candidate. Details, approval hashes, Draft Package/Result and Profile Synthesis hashes, and exact timestamps are recorded in `sessions/w46-init-20261220.md`; the Human decision is in `reviews/architecture-r1.md`.

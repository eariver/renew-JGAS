# Survey Production execution index — 2026-W47

This file records run context and navigation. Read current machine facts from `sources/2026-W47/production-state.json` and its typed pointers; the sections below are not a live State summary.

## Current authority

- Issue / edition: `2026-W47`
- Research Profile: `WEEKLY`
- Publication Profile: `WEEKLY_MAGAZINE`
- Work branch: `weekly/2026-W47-v2-work`
- Start-of-run reviewed `main`: `bd1b5237b849365c248062595534e2b5d292d7b6`
- Run started: `2026-12-20T23:54:45Z`
- Initial requested stop (historical): `ARCHITECTURE_REVIEW`
- Initial objective: see `sessions/w47-init-20261220.md`, Starting authority.
- Execution mode/transport: see each session's Deterministic execution transport section.
- Production Profile: `sources/2026-W47/production-profile.json`
- Production State: `sources/2026-W47/production-state.json`

## Human Gates

- Machine review history path, relative to `sources/2026-W47`: `gates/review-index.json`
- Before the first decision, the history may be absent; absence or NOT_CONFIGURED is not approval.
- Pending review target: follow the version-bound session/review presentation and State-bound stage artifacts; do not infer it from an old approval.
- Active approvals: follow `human_gate_provenance` in Production State, not the newest historical approval.
- Review dossier: `reviews/architecture-r1.md` (Human decision `APPROVED`; no changes requested, regeneration boundary not applicable). Architecture Review r1 recorded via canonical Human Gate tooling at `2026-12-21T14:04:09Z` against reviewed commit `fe09be0047f136320f3bf917663923fcdab08f0e`: `gates/architecture-approval.json` SHA-256 `34fba936487e40b7d4db78e6fa83bcb0507c45892de43b541ca868b408653716`, `gates/reviews/architecture-r1.json` SHA-256 `3a8b8edfe39d62e759da7f63728fced34316fb8f050f3f4a3fc23997377396e3`, `gates/review-index.json` SHA-256 `ccf49ec1ff710fa487a2442a09c4835dde045b924296b7f465cc8f1e9cbce68e`. State Human gates: `architecture_review=approved`, `publication_preview=pending`; Publication Preview approval not recorded or inferred.

## Publication Candidate

- Follow the exact named publication artifact in State-bound checkpoints or active Preview approval.
- Candidate/PDF bytes and review validity must be checked by existing Core before action.

## Grok/X

- Profile applicability policy: `REQUIRED_BY_PROFILE`
- Intake mode: Human-placed DailyX observation corpus (no separate Grok Drive task run under the renewal policy)
- DailyX provenance: `external/x/dailyx/dailyx-source-provenance-v0.1.json` (`COMPLETE_IMPORT`, `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY`); X intake manifest: `external/x/x-source-intake-v2.json` (`decision=NOT_REQUIRED`, `runs=[]`, `status=COMPLETE`)
- Imported DailyX Raw: `external/x/dailyx/raw/2026-11-15_0700.md` through `2026-11-21_0700.md` (7 exact-byte files); observation periods cover `2026-11-14 07:00 JST` through `2026-11-21 07:00 JST`, with the W47 cutoff at `2026-11-21 08:00 JST` boundary note recorded in session
- Latest result disposition: Discovery 40 records (`discovery-accepted-v2.json`, graph SHA-256 `7d31f32b93bd7a9b6c24bbedb76680b50f7b8692127f35b4e0ec217c96dbccdd`), Screening 40 decisions (`KEEP=18`, `MAYBE=10`, `INSPECT=1`, `DROP=11`; accepted result set `a48d916740c5af3a14e486888467c6c7ef8ea42fac2f0af0572a195069b68bb3`), Evidence 29 records (`VERIFIED=22`, `PARTIAL=7`; `MATERIAL=13`, `CONTEXT=16`), Materiality Ledger 40 rows (13 MATERIAL, 16 CONTEXT, 11 EXCLUDED), Completeness `LIMITED` (3 obligations SATISFIED, 9 residual limitations, closure null), Selection 29 Matrix candidates (`SELECTED=26` [13 `PRIMARY`, 13 `SUPPORTING`], `HOLD=2`, `INSPECT=1`, `REJECT=0`), Architecture `PROPOSED` (5 packages, canonical closing-summary fields present; approved Architecture bytes unchanged), Draft `DRAFT_COMPLETE` (5 Draft Packages/Results; Profile Synthesis `current_interpretation` 2,206 chars), State `DRAFT_COMPLETE` (`next_action=stage:reader-publication-validation`, `terminal_reason=null`; `architecture_review=approved`, `publication_preview=pending`)
- Latest Drive task-file path/reference: none (DailyX repository placement mode; no `grok-task.md` run recorded)

## Deviations

- No shared-Core edits. Observation: DailyX 07:00 JST observation window ends one hour before W47 08:00 JST cutoff (no Nov 22 corpus used); captured pages include post-window updates/recheck dates (Gemini 4 Neon page updated 2026-11-23, FastFrames Atom updated 2026-11-26, DeepMind Mass Spec page dated 2026-11-25 post-cutoff and unused, Liquid AI d1 2026-10-07 pre-window, Runway 2026-11-11 and Mistral 2026-11-05 rechecks); Artificial Analysis leaderboard exact scores unverified (PARTIAL/CONTEXT). See session `sessions/w47-init-20261220.md` for details. Local authoring QA correction: first edition-local drafting input contained the reader-facing prose guard phrase `昇格させ`; corrected to neutral wording and reran canonical drafting/synthesis before stage validation; final prose guard scan has zero matches and no canonical authority bytes were changed by the correction.

## Shared Core defects

- None recorded; no shared-Core changes were made in this edition stage.

## Sessions

- `sessions/w47-init-20261220.md`

## Final disposition

See session records and Production State. Current disposition is `DRAFT_COMPLETE` (`next_action=stage:reader-publication-validation`, `terminal_reason=null`, `architecture_review=approved`, `publication_preview=pending`, `machine_checkpoints.draft=passed`); stopped before publication rendering/PDF/candidate and without Publication Preview approval. Architecture Review r1 approval, Drafting/Synthesis artifacts, stage validation/checkpoint, and exact hashes are recorded in `sessions/w47-init-20261220.md`, `reviews/architecture-r1.md`, and Production State.

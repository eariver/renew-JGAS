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
- DailyX provenance: `external/x/dailyx/dailyx-source-provenance-v0.1.json` (`COMPLETE_IMPORT`, `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY`); X intake manifest: `external/x/x-source-intake-v2.json` (`decision=NOT_REQUIRED`, `runs=[]`, `status=COMPLETE`)
- Latest result disposition: Discovery 40 BASE records (`discovery-accepted-v2.json`, graph SHA-256 `928fe8b241c92c43507d7aae21fade61333a2681708f3f79859a178c61369e88`), Screening 40 decisions (`KEEP=22`, `MAYBE=2`, `INSPECT=4`, `DROP=12`; accepted result set `8a0acc4cc2ae4e72a6a7bc1e472f1de9f3322b5d0b9edcfb899dca0f525ff9ca`), Evidence 28 records (`VERIFIED=16`, `PARTIAL=11`, `NEEDS_MORE=1`; `MATERIAL=12`, `CONTEXT=15`, `HOLD=1`), Materiality Ledger 40 rows (12 MATERIAL, 15 CONTEXT, 1 HOLD, 12 EXCLUDED), Completeness `LIMITED` (current-relevance SATISFIED, technical-significance LIMITATION, carry-over LIMITATION; 12 residual limitations; closure null); Selection 28 Matrix candidates (`SELECTED=22` [12 PRIMARY, 10 SUPPORTING], `HOLD=3`, `INSPECT=3`, `REJECT=0`) across 5 packages; Architecture `PROPOSED` (`architecture-v2.json` SHA-256 `35c50ae7f397bd702264fc5dd75dc0b5a0f0948853e992cfd18935ddb862ed17`), Review Summary `READY_FOR_ARCHITECTURE_REVIEW` (SHA-256 `721d488fc8d6d528d2cf072a4f250f450a941e949ab6b33d163bccd078883b8e`), Attention 37 items not truncated (SHA-256 `0688c71afa7f59c2fb3ff0ac69d7b9b8ddb819f3d0e41ab9f6ade173ce8295ce`); State `ARCHITECTURE_ESTABLISHED` (SHA-256 `d0d1117cc6ff3b422c10963eacdaf8d577e845433b94201e7c7d901e63576389`), `next_action=ARCHITECTURE_REVIEW`, `terminal_reason=HUMAN_GATE_REACHED`, both Human gates `pending`; Architecture Review r1 dossier `execution/reviews/architecture-r1.md` Human decision `PENDING`

## Deviations

- See session `sessions/w48-init-20261221.md` for the DailyX 07:00/08:00 JST cutoff boundary observation, the removed stray root `source-intake-report.json` invocation note, two truthful HTTP 403 primary-capture failures (Axios and Business Wire; not used as factual Evidence), post-cutoff page edits/entries, and negative-space/W47 recheck handling. Primary captures: 28 URL fetches (26 HTTP 200, 2 HTTP 403) under `collectors/primary/runs/20261221T162858Z/`; Raw provenance 70/70 PASS.

## Shared Core defects

- None recorded; no shared-Core changes were made. DailyX remains `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY`; Axios primary capture failure is held NEEDS_MORE/HOLD rather than promoted.

## Sessions

- `sessions/w48-init-20261221.md`

## Final disposition

See session records and Production State. Execution disposition through Architecture is `ARCHITECTURE_ESTABLISHED` (`next_action=ARCHITECTURE_REVIEW`, `terminal_reason=HUMAN_GATE_REACHED`, Human gates `architecture_review=pending` and `publication_preview=pending`); stopped at `ARCHITECTURE_REVIEW` pending with Human decision not inferred. Details are recorded in `sessions/w48-init-20261221.md` and the Human-facing Architecture Review dossier `reviews/architecture-r1.md`.

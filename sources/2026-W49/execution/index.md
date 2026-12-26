# Survey Production execution index — 2026-W49

This file records run context and navigation. Read current machine facts from `sources/2026-W49/production-state.json` and its typed pointers; the sections below are not a live State summary.

## Current authority

- Issue / edition: `2026-W49`
- Research Profile: `WEEKLY`
- Publication Profile: `WEEKLY_MAGAZINE`
- Work branch: `weekly/2026-W49-v2-work`
- Start-of-run reviewed `main`: `e5fe8f04bfed0ad3a32db0eccdffe1580129df73`
- Run started: `2026-12-26T04:48:44Z`
- Initial requested stop (historical): `ARCHITECTURE_REVIEW`
- Initial objective: see `sessions/w49-init-20261226.md`, Starting authority.
- Execution mode/transport: see each session's Deterministic execution transport section.
- Production Profile: `sources/2026-W49/production-profile.json`
- Production State: `sources/2026-W49/production-state.json`

## Human Gates

- Machine review history path, relative to `sources/2026-W49`: `gates/review-index.json`
- Before the first decision, the history may be absent; absence or NOT_CONFIGURED is not approval.
- Pending review target: follow the version-bound session/review presentation and State-bound stage artifacts; do not infer it from an old approval.
- Active approvals: follow `human_gate_provenance` in Production State, not the newest historical approval.

## Publication Candidate

- Follow the exact named publication artifact in State-bound checkpoints or active Preview approval.
- Candidate/PDF bytes and review validity must be checked by existing Core before action.

## Grok/X

- Profile applicability policy: `REQUIRED_BY_PROFILE`
- Intake mode: Human-placed DailyX observation corpus (no separate Grok Drive task run under the renewal policy)
- Imported DailyX Raw: `external/x/dailyx/raw/2026-11-29_0700.md` through `2026-12-05_0700.md` (7 exact-byte files from `origin/main:human/x-source_intake/`); observation periods cover `2026-11-28 07:00 JST` through `2026-12-05 07:00 JST`, with the W49 cutoff at `2026-12-05 08:00 JST` boundary note recorded in session; DailyX remains `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY`
- Latest result disposition: DailyX provenance `COMPLETE_IMPORT` and X Source Intake v2 manifest `COMPLETE` (`NOT_REQUIRED`, no Grok Drive run); 40 Discovery records accepted, 40 Screening decisions accepted (KEEP=27, INSPECT=2, DROP=11), 29 Evidence Cards accepted (22 VERIFIED, 7 PARTIAL; 9 MATERIAL, 20 CONTEXT), Materiality Ledger 40 rows and Completeness LIMITED validated; State `EVIDENCE_REVIEWED`, next action `stage:selection` (stopped before Selection/Architecture)

## Deviations

- At initialization: none material; DailyX 07:00/08:00 JST cutoff boundary, removed stray root `source-intake-report.json`, and transient arXiv HTTP 429 retries resolved by run `arxiv-api-2026-W49-20261226T052425Z`.
- Capture failures recorded truthfully: Fujitsu official URL HTTP 429/Vercel challenge (same official release PDF via Nikkei Press Room fallback); first GlobeNewswire NVIDIA Israel HTTP 403 (official NVIDIA newsroom fallback); Axios direct recheck HTTP 403 (no new text). See session `sessions/w49-init-20261226.md` and primary run-ledgers.
- Post-window capture observations retained: Qwen4 model-card 2026-12-07 update note, arXiv 2612.07885v2 2026-12-09 update, dynamic MiniMax AA values (43 vs DailyX 47), and Cogentic README 2026-12-02 entries captured 2026-12-26.

## Shared Core defects

- None recorded.

## Sessions

- `sessions/w49-init-20261226.md`

## Final disposition

See session records and Production State. Current run stopped at `EVIDENCE_REVIEWED` (`next_action=stage:selection`) before Selection/Architecture; exact State/evidence/completeness bytes are recorded in the session and stage-validation/checkpoint paths.

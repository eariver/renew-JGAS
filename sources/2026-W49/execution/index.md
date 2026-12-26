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
- Pending review target: `ARCHITECTURE_REVIEW` with Gate inputs `architecture-v2.json`, `architecture-review-summary-v2.json`, `architecture-review-attention-v2.json` and dossier `reviews/architecture-r1.md`; Human decision `PENDING` (do not infer it from an old approval).
- Active approvals: follow `human_gate_provenance` in Production State, not the newest historical approval. Current `architecture_review=pending`, `publication_preview=pending`, both provenance entries `null`.

## Publication Candidate

- Follow the exact named publication artifact in State-bound checkpoints or active Preview approval.
- Candidate/PDF bytes and review validity must be checked by existing Core before action.

## Grok/X

- Profile applicability policy: `REQUIRED_BY_PROFILE`
- Intake mode: Human-placed DailyX observation corpus (no separate Grok Drive task run under the renewal policy)
- Imported DailyX Raw: `external/x/dailyx/raw/2026-11-29_0700.md` through `2026-12-05_0700.md` (7 exact-byte files from `origin/main:human/x-source_intake/`); observation periods cover `2026-11-28 07:00 JST` through `2026-12-05 07:00 JST`, with the W49 cutoff at `2026-12-05 08:00 JST` boundary note recorded in session; DailyX remains `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY`
- Latest result disposition: DailyX provenance `COMPLETE_IMPORT` and X Source Intake v2 manifest `COMPLETE` (`NOT_REQUIRED`, no Grok Drive run); 40 Discovery records accepted, 40 Screening decisions accepted (KEEP=27, INSPECT=2, DROP=11), 29 Evidence Cards accepted (22 VERIFIED, 7 PARTIAL; 9 MATERIAL, 20 CONTEXT), Materiality Ledger 40 rows and Completeness LIMITED (current-relevance SATISFIED, technical-significance/carry-over LIMITATION; 13 residual limitations; closure null) validated.
- Selection/Architecture: 29 Matrix candidates (`SELECTED=24` [9 PRIMARY, 15 SUPPORTING], `HOLD=3`, `INSPECT=2`, `REJECT=0`) across 5 packages; Architecture `PROPOSED` (`architecture-v2.json` SHA-256 `26582fbb0a3a2819b7f973728c16a74d24c7c15d787ed7131687be38a64e379a`), Review Summary `READY_FOR_ARCHITECTURE_REVIEW` (SHA-256 `64eade878729674703aa540eb0c39e7dde6211a3130571271a02a5012676a3d9`), Attention 29 items not truncated (SHA-256 `92d82ed00e2c09282cb38da00fda9e27b7c6114d7e66bd819789e5eb1a393cbe`), canonical closing-summary fields present; Human decision `PENDING` (no approval recorded).
- Review dossier / session: `reviews/architecture-r1.md` (Human `ARCHITECTURE_REVIEW` decision `PENDING`); `sessions/w49-init-20261226.md` (full execution history through `ARCHITECTURE_ESTABLISHED`).

## Deviations

- At initialization: none material; DailyX 07:00/08:00 JST cutoff boundary, removed stray root `source-intake-report.json`, and transient arXiv HTTP 429 retries resolved by run `arxiv-api-2026-W49-20261226T052425Z`.
- Capture failures recorded truthfully: Fujitsu official URL HTTP 429/Vercel challenge (same official release PDF via Nikkei Press Room fallback); first GlobeNewswire NVIDIA Israel HTTP 403 (official NVIDIA newsroom fallback); Axios direct recheck HTTP 403 (no new text). See session `sessions/w49-init-20261226.md` and primary run-ledgers.
- Post-window capture observations retained: Qwen4 model-card 2026-12-07 update note, arXiv 2612.07885v2 2026-12-09 update, dynamic MiniMax AA values (43 vs DailyX 47), and Cogentic README 2026-12-02 entries captured 2026-12-26.

## Shared Core defects

- None recorded.

## Sessions

- `sessions/w49-init-20261226.md`

## Final disposition

See session records and Production State. Current run stopped at `ARCHITECTURE_ESTABLISHED` (`next_action=ARCHITECTURE_REVIEW`, `terminal_reason=HUMAN_GATE_REACHED`, `architecture_review=pending`, `publication_preview=pending`, `human_gate_provenance.architecture_review=null`, `human_gate_provenance.publication_preview=null`) with Architecture `PROPOSED` and Human `ARCHITECTURE_REVIEW` decision `PENDING`. No approval, drafting, or Publication Preview action has been recorded or inferred. Exact State/Gate-input/dossier bytes and stage-validation/checkpoint paths are recorded in `sessions/w49-init-20261226.md`, `reviews/architecture-r1.md`, and Production State.

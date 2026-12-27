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
- Latest result disposition: DailyX provenance `COMPLETE_IMPORT` (7 files, discovery_ids bound to 40 Discovery records) and X Source Intake v2 `COMPLETE`/`NOT_REQUIRED` validated; DailyX used as discovery/community signal only and primary/official pages captured for key events (see session actions)
- Non-X collectors: `arxiv-api-2026-W51-20261227T223156Z`, `github-releases-2026-W51-20261227T223352Z`, and `official-pages-2026-W51-20261227T223401Z` all `success` with 0 errors; combined report `collectors/source-intake-report.json`; primary captures added under `collectors/primary/runs/20261227T223855Z` and `20261227T223947Z`; raw provenance `raw-index.json` PASS 85/85
- Discovery/Screening/Evidence: Discovery acceptance 40 BASE records (`discovery/discovery-accepted-v2.json` SHA-256 `7e94824db8ed63e7653847904e977342d8c4a7e0b576dbb421bf2f5e477acc69`); Screening accepted 40 decisions (KEEP=28, INSPECT=2 [π1, Perplexity Engineering], DROP=10; 30 non-DROP Evidence tasks; acceptance SHA-256 `09e6c227fe4e68aa59050a8fa0c95ee84a4f391f22cadae5fedf18778425fc6b`); Evidence accepted 30 Cards (28 VERIFIED, 2 PARTIAL; 15 MATERIAL, 15 CONTEXT; acceptance SHA-256 `76e27c8e7c66717ad5c5c22df7a269c107ad437bdec26fca0890ec5e1c3243dd`), Edition Views acceptance SHA-256 `332c80c04e825dd70d92b3e46e8f90749912de8f935f62785c724764340e30b9`, Materiality Ledger 40 rows (15 MATERIAL, 15 CONTEXT, 10 EXCLUDED; SHA-256 `8fb1215cd3e6b75cb5103d17b8668564dfdd12b8561c907bfb272ba1e55939ab`), Profile Completeness LIMITED (weekly:current-relevance SATISFIED, weekly:technical-significance LIMITATION, weekly:carry-over LIMITATION; closure null; SHA-256 `0549aff78bdc977a98a41468cbbe90a7ca7f2ff3eac63f4f5e3c2c14f480f015`)

## Deviations

- Observation: DailyX observation periods end at 07:00 JST while the W51 cutoff is 08:00 JST; the 07:00-08:00 JST boundary interval is not covered by DailyX and no Dec 20 post-cutoff corpus was used.
- Local invocation note: `scripts/source_intake.py --output-root .` wrote a stray root `source-intake-report.json`; it was removed and the truthful combined edition report was written from the actual successful `collector-run.json` files.
- Primary capture failures recorded truthfully: Physical Intelligence pi.website HTTP 429 Vercel Security Checkpoint; Perplexity Engineering blog/help HTTP 403 Cloudflare; Midjourney Version 9 recheck HTTP 403 Cloudflare. π1 and Perplexity Engineering remain PARTIAL/CONTEXT/INSPECT; Midjourney V9 remains W50 INSPECT authority. Primary captures were made 2026-12-27 after the W51 window; some pages include later updates (FlashProve 2026-12-22, Helium 2026-12-23, Skydive 2026-12-18).

## Shared Core defects

- None recorded.

## Sessions

- `sessions/w51-init-20261227.md`

## Final disposition

See session records and Production State. Latest session stopped at `EVIDENCE_REVIEWED` (`next_action=stage:selection`, `terminal_reason=null`) with Human gates `architecture_review=pending` and `publication_preview=pending`; stopped before Selection/Architecture/Human Gate. Discovery 40 records; Screening KEEP=28/INSPECT=2/DROP=10; Evidence 30 Cards (28 VERIFIED, 2 PARTIAL; 15 MATERIAL, 15 CONTEXT); Completeness `LIMITED` (current-relevance SATISFIED, technical-significance/carry-over LIMITATION); raw-index 85/85; primary capture runs `20261227T223855Z` and `20261227T223947Z`; exact artifact/checkpoint hashes recorded in `sessions/w51-init-20261227.md`.

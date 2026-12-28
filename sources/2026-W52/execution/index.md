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
- Imported DailyX Raw: `external/x/dailyx/raw/2026-12-20_0700.md` through `2026-12-26_0700.md` (7 exact-byte files, SHA-256 verified against `git show origin/main:human/x-source_intake/<name>`); file-metadata observation period covers `2026-12-19 07:00 JST` through `2026-12-26 07:00 JST`; W52 window starts `2026-12-19 08:00 JST` (one-hour overlap with W51's final 07:00-08:00 JST hour) and cutoff is `2026-12-26 08:00 JST` (one-hour 07:00-08:00 JST boundary gap); no post-cutoff corpus was copied or used. DailyX remains `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY`
- Latest result disposition: DailyX raw import complete (7 files) with provenance `external/x/dailyx/dailyx-source-provenance-v0.1.json` COMPLETE_IMPORT and `external/x/x-source-intake-v2.json` COMPLETE/NOT_REQUIRED validated through `survey_x_intake_v2.py`; non-X collectors `arxiv-api-2026-W52-20261228T113133Z`, `github-releases-2026-W52-20261228T113325Z`, `official-pages-2026-W52-20261228T113337Z` all `success` with 0 errors; primary capture run `20261228T114227Z` (43 sources: 39 HTTP 200, 4 recorded failures) with `run-ledger.json`; raw provenance `raw-index.json` PASS 85/85; Discovery 40 all-BASE accepted; Screening 40 decisions (KEEP=32, INSPECT=1, DROP=7); Evidence 33 Cards (32 VERIFIED, 1 PARTIAL; 14 MATERIAL, 19 CONTEXT); Materiality Ledger 40 rows (14 MATERIAL, 19 CONTEXT, 7 EXCLUDED); Profile Completeness LIMITED (current-relevance SATISFIED, technical-significance LIMITATION, carry-over LIMITATION; closure null)

## Deviations

- Observation: DailyX observation periods cover `2026-12-19 07:00 JST` through `2026-12-26 07:00 JST`; W52 window start is `2026-12-19 08:00 JST` (one-hour overlap with W51's final hour) and cutoff is `2026-12-26 08:00 JST` (one-hour 07:00-08:00 JST gap). No post-cutoff corpus was used.
- Primary capture failures recorded truthfully: Physical Intelligence π1 blog/PDF HTTP 429 Vercel Security Checkpoint; Perplexity for Engineering blog/help HTTP 403 Cloudflare shells; Mistral Vibe official Mistral X post returned a JavaScript-only shell and no official blog write-up was found, so it remains INSPECT/PARTIAL/CONTEXT.
- Observation: primary captures were made 2026-12-28 after the window; some pages include post-cutoff updates (e.g., Anthropic golden-library dateModified 2026-12-26; HF Leaderboard v0.2/Dec 24 corrections).
- Local invocation note: `scripts/source_intake.py --output-root .` wrote a stray root `source-intake-report.json`; it was removed and the truthful combined edition report was written from the actual successful `collector-run.json` files.

## Shared Core defects

- None recorded.

## Sessions

- `sessions/w52-init-20261228.md`

## Final disposition

See session records and Production State. Latest session stopped at `EVIDENCE_REVIEWED` (`next_action=stage:selection`, `terminal_reason=null`, both Human gates `pending`); Selection, Architecture and Human Gates not started.

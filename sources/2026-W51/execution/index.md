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

- Machine review history path, relative to `sources/2026-W51`: `gates/review-index.json` (SHA-256 `763b84e1c5fb64f31908cca1280e0273bd7b49b0533854ca3ad7f2f011f6da0b`).
- Before the first decision, the history may be absent; absence or NOT_CONFIGURED is not approval.
- Historical `ARCHITECTURE_REVIEW` r1 decision `APPROVED` recorded via canonical Human Gate tooling against exact reviewed commit `0c6d5ee96ceaac31b49b3da579d3258d216a9569` (review record `gates/reviews/architecture-r1.json` SHA-256 `2d4b65166a39d45e1a8807adf40d8e01b25acc345af4a853277e858981ec097e`); dossier `execution/reviews/architecture-r1.md` SHA-256 `f62e5bed787c0fe0cd03f314dd86957f6a71b72f8b3bd8b70c06e41bf89e9675` (47,104 bytes) Human decision `APPROVED` (no changes requested; regeneration boundary not applicable).
- Active approvals: follow `human_gate_provenance` in Production State, not the newest historical approval. Current `architecture_review=approved` (provenance `gates/architecture-approval.json` SHA-256 `731b7b3d4941381155d5ff8952d6fa7e0230a8f7723c3e11938d8655b0fce508`), `publication_preview=pending` (provenance `null`); no Publication Preview approval has been recorded or inferred.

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
- Selection/Architecture: Matrix 30 candidates (`MATERIAL=15`, `CONTEXT=15`; `VERIFIED=28`, `PARTIAL=2`; SHA-256 `02c810e4a43ec3a137cc158d8fad39e824232890dc2813786a1318634e59fe22`); Candidate Selection `SELECTED=28` (`PRIMARY=15`, `SUPPORTING=13`), `HOLD=0`, `INSPECT=2` (`w51-physical-intelligence-pi1`, `w51-perplexity-engineering`), `REJECT=0` (SHA-256 `59f2ed7938a99d96e2f0f87bd65f823866a85defbf5935bf367bc1f4c4c8de61`) across 5 packages (`P1-frontier-open-models-inference`, `P2-enterprise-agents-applications`, `P3-real-time-media-music`, `P4-ai-for-science-robotics-research`, `P5-safety-security-verification-governance`) with unique `drafting_order` 1–5; Architecture `PROPOSED` (`architecture-v2.json` SHA-256 `18fcbc46180b3abca9d8f3d6d9342b302fc939ece8d139212e511ca3e2f8855c`), Review Summary `READY_FOR_ARCHITECTURE_REVIEW` (SHA-256 `9a9413996901163b8a4923126d56e8ba160a209edc803f6e346399dd0a33ab3f`), Attention 24 items not truncated (SHA-256 `225f78205e6b84ae67005a89664593f9e7b1ab0d7621a1169b33cb420c0d205c`), canonical closing-summary fields present; stage validation `EVIDENCE_REVIEWED-report.json` PASS (`4fc9c714a57980321ef24adef704f76f11f4fb6d03ff5caa86749af576aaf448`), `SELECTION_COMPLETE-report.json` PASS (`b69966ae7d49d15334032a60e4d7297bfee3e03a1783883572e4c40749b586fe`); Human `ARCHITECTURE_REVIEW` r1 `APPROVED` (recorded 2026-12-28T06:32:00Z against exact reviewed commit `0c6d5ee96ceaac31b49b3da579d3258d216a9569`; approval record SHA-256 `731b7b3d4941381155d5ff8952d6fa7e0230a8f7723c3e11938d8655b0fce508`, no changes requested)
- Drafting/Synthesis: 5 Draft Packages/Results (`draft/v2/packages/<package_id>/draft-package.json` and `draft-result.json`) across all 5 approved packages (15 PRIMARY, 13 SUPPORTING, 28 selected candidates; P1 `f2cc80200142d32e62a0663178b6c7d5208bbc2c72b1134776859a0ed03ac826`/`4307ea42961193c8d19ebb11c8559089cebfbc56cae7ea56ac4d35385eddbe8b`, P2 `4196f26f2e791cf5794430956f19dd5faaa6f79bad0148d7156d2eba7c5dd3b5`/`72235cc9f4b54e02156a32e91b4fcec47ed6edb9fad33c192018a2b2bce9a84f`, P3 `d52446deeea7005ed4b8202f064b8ef91edb533ca9153f59532443c536d7e106`/`582ad64ce8404c48e8e8f725ddab16d0ef4cea73bbdc08489e848a85ae5da61d`, P4 `5f11c53107c936ba10cb584029081414b71b2d6a4faea473c33f9e1a0014a9c7`/`9a39c4cf6fa5654123a731552c3d08c91af0ba2d096c25357e61964582e8ae82`, P5 `0fdc89606bb5e5fae168b0220ad09adf64a9149c07199d28153bd6d42102588a`/`4db0471ba351efca21256fbd9e81cc520c72156c984e9cf8f5d236d002e67485`); Profile Synthesis Input/Result (`draft/v2/profile-synthesis-input.json` SHA-256 `86da622bec16e2db28a1334204a59219cd72c8af1fb1fd8ebe035a8673c5c047`, `draft/v2/profile-synthesis-result.json` SHA-256 `09d6b9009ea7ed518469bb3b03c7be936a9a9fb5232c775473570795430f06e8`; `current_interpretation` exact 10,280 chars across all 5 packages, 5 signals, `carry_over_summary` 1,160 chars), interactive archive and authored input `7f355d57e44e710b4a5babe54ab60e5503c13221770d895ce058504ce43aa3d2`; stage validation `ARCHITECTURE_ESTABLISHED-report.json` PASS (recorded_at `2026-12-28T06:37:27Z`, SHA-256 `cbb5022f6c13c0bae664ea49f8c8f6412c3debc8b9b820c8b332610fb56d99fd`), review `ARCHITECTURE_ESTABLISHED-reviews.json` SHA-256 `ca3487de3a02e09d071519f33d345a43ecfefd06e14f266efa454a3c333d8847`, checkpoint `orchestration/v2/checkpoints/ARCHITECTURE_ESTABLISHED.json` SHA-256 `bc737bb58f59f4d4d05c6866451e1fb488932f35b75955fd0fd57ebf558de9f0`; canonical closing-summary fields in `architecture-v2.json` unchanged; State `DRAFT_COMPLETE` (SHA-256 `da97133a70931eb27d5a555a730e40def0629480fc5d3115709c5e0e9ebdc904`) at `next_action=stage:reader-publication-validation`

## Deviations

- Observation: DailyX observation periods end at 07:00 JST while the W51 cutoff is 08:00 JST; the 07:00-08:00 JST boundary interval is not covered by DailyX and no Dec 20 post-cutoff corpus was used.
- Local invocation note: `scripts/source_intake.py --output-root .` wrote a stray root `source-intake-report.json`; it was removed and the truthful combined edition report was written from the actual successful `collector-run.json` files.
- Primary capture failures recorded truthfully: Physical Intelligence pi.website HTTP 429 Vercel Security Checkpoint; Perplexity Engineering blog/help HTTP 403 Cloudflare; Midjourney Version 9 recheck HTTP 403 Cloudflare. π1 and Perplexity Engineering remain PARTIAL/CONTEXT/INSPECT; Midjourney V9 remains W50 INSPECT authority. Primary captures were made 2026-12-27 after the W51 window; some pages include later updates (FlashProve 2026-12-22, Helium 2026-12-23, Skydive 2026-12-18).

## Shared Core defects

- None recorded.

## Sessions

- `sessions/w51-init-20261227.md`

## Final disposition

See session records and Production State. Latest session stopped at `DRAFT_COMPLETE` (`next_action=stage:reader-publication-validation`, `terminal_reason=null`) with `architecture_review=approved` (Human `ARCHITECTURE_REVIEW` r1 approval recorded against exact reviewed commit `0c6d5ee96ceaac31b49b3da579d3258d216a9569`, approval record SHA-256 `731b7b3d4941381155d5ff8952d6fa7e0230a8f7723c3e11938d8655b0fce508`) and `publication_preview=pending` (`human_gate_provenance.publication_preview=null`); Architecture Review r1 dossier `execution/reviews/architecture-r1.md` SHA-256 `f62e5bed787c0fe0cd03f314dd86957f6a71b72f8b3bd8b70c06e41bf89e9675` Human decision `APPROVED` (no changes requested; regeneration boundary not applicable). Discovery 40 BASE records; Screening KEEP=28/INSPECT=2/DROP=10; Evidence 30 Cards (28 VERIFIED, 2 PARTIAL; 15 MATERIAL, 15 CONTEXT); Matrix/Selection 30/28 SELECTED (15 PRIMARY, 13 SUPPORTING), 0 HOLD, 2 INSPECT; Completeness `LIMITED` (current-relevance SATISFIED, technical-significance/carry-over LIMITATION); Drafting/Synthesis 5 Draft Packages/Results with Profile Synthesis `current_interpretation` 10,280 chars across all 5 packages, stage validation `ARCHITECTURE_ESTABLISHED-report.json` PASS (SHA-256 `cbb5022f6c13c0bae664ea49f8c8f6412c3debc8b9b820c8b332610fb56d99fd`), checkpoint `ARCHITECTURE_ESTABLISHED.json` SHA-256 `bc737bb58f59f4d4d05c6866451e1fb488932f35b75955fd0fd57ebf558de9f0`; raw-index 85/85; primary capture runs `20261227T223855Z` and `20261227T223947Z`; no publication render, PDF, Candidate, or Publication Preview approval was produced or inferred. Exact artifact/checkpoint hashes recorded in `sessions/w51-init-20261227.md`, `execution/reviews/architecture-r1.md`, and `orchestration/v2/`.

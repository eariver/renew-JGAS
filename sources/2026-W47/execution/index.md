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
- Review dossier (Architecture): `reviews/architecture-r1.md` (Human decision `APPROVED`; no changes requested, regeneration boundary not applicable). Architecture Review r1 recorded via canonical Human Gate tooling at `2026-12-21T14:04:09Z` against reviewed commit `fe09be0047f136320f3bf917663923fcdab08f0e`: `gates/architecture-approval.json` SHA-256 `34fba936487e40b7d4db78e6fa83bcb0507c45892de43b541ca868b408653716`, `gates/reviews/architecture-r1.json` SHA-256 `3a8b8edfe39d62e759da7f63728fced34316fb8f050f3f4a3fc23997377396e3`, `gates/review-index.json` SHA-256 `ccf49ec1ff710fa487a2442a09c4835dde045b924296b7f465cc8f1e9cbce68e`. State Human gates: `architecture_review=approved`, `publication_preview=pending`; Publication Preview approval not recorded or inferred.
- Review dossier (Publication Preview r1): `reviews/publication-r1.md` (Human decision `PENDING`; `human_gate_provenance.publication_preview=null`; no approval, Freeze, or Release recorded or inferred).

## Publication Candidate

- Exact Candidate: `sources/2026-W47/publication/v2/publication-candidate-v2.json` — SHA-256 `228bc0c44bf114e1f08a81619a183efad526362508969611d789682a37b51d8c` (byte_count 1,506; `status=READY_FOR_PUBLICATION_PREVIEW`; `candidate_sha256=b35fc6f5d37401452ae7a7adc9ff5173df4c12a556241d48aea721a6bbd42a2b`); bound PDF `surveys/weekly/2026-W47/main.pdf` — SHA-256 `9fe70b11a6ae113cbe91f1892edcd3294a55d382cb6aebb4260f7ade3a4315ce` (16 pypdf pages, 370,857 bytes); source `surveys/weekly/2026-W47/main.tex` — SHA-256 `e5fc9e3a430ee9a125001109f14b46263f681efc2541d1bda23253cc0e7faa42`.
- Follow the exact named publication artifact in State-bound checkpoints or active Preview approval.
- Candidate/PDF bytes and review validity must be checked by existing Core before action.

## Grok/X

- Profile applicability policy: `REQUIRED_BY_PROFILE`
- Intake mode: Human-placed DailyX observation corpus (no separate Grok Drive task run under the renewal policy)
- DailyX provenance: `external/x/dailyx/dailyx-source-provenance-v0.1.json` (`COMPLETE_IMPORT`, `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY`); X intake manifest: `external/x/x-source-intake-v2.json` (`decision=NOT_REQUIRED`, `runs=[]`, `status=COMPLETE`)
- Imported DailyX Raw: `external/x/dailyx/raw/2026-11-15_0700.md` through `2026-11-21_0700.md` (7 exact-byte files); observation periods cover `2026-11-14 07:00 JST` through `2026-11-21 07:00 JST`, with the W47 cutoff at `2026-11-21 08:00 JST` boundary note recorded in session
- Latest result disposition: Discovery 40 records (`discovery-accepted-v2.json`, graph SHA-256 `7d31f32b93bd7a9b6c24bbedb76680b50f7b8692127f35b4e0ec217c96dbccdd`), Screening 40 decisions (`KEEP=18`, `MAYBE=10`, `INSPECT=1`, `DROP=11`; accepted result set `a48d916740c5af3a14e486888467c6c7ef8ea42fac2f0af0572a195069b68bb3`), Evidence 29 records (`VERIFIED=22`, `PARTIAL=7`; `MATERIAL=13`, `CONTEXT=16`), Materiality Ledger 40 rows (13 MATERIAL, 16 CONTEXT, 11 EXCLUDED), Completeness `LIMITED` (3 obligations SATISFIED, 9 residual limitations, closure null), Selection 29 Matrix candidates (`SELECTED=26` [13 `PRIMARY`, 13 `SUPPORTING`], `HOLD=2`, `INSPECT=1`, `REJECT=0`), Architecture `PROPOSED` (5 packages, canonical closing-summary fields present; approved Architecture bytes unchanged), Draft `DRAFT_COMPLETE` (5 Draft Packages/Results; Profile Synthesis `current_interpretation` 2,206 chars; edition-local layout/text corrected), Reader publication `VALIDATED_DRAFT` (`surveys/weekly/2026-W47/main.tex` SHA-256 `e5fc9e3a430ee9a125001109f14b46263f681efc2541d1bda23253cc0e7faa42`; `main.pdf` SHA-256 `9fe70b11a6ae113cbe91f1892edcd3294a55d382cb6aebb4260f7ade3a4315ce`, 16 pypdf pages, 370,857 bytes), Publication Candidate `READY_FOR_PUBLICATION_PREVIEW` (`publication-candidate-v2.json` SHA-256 `228bc0c44bf114e1f08a81619a183efad526362508969611d789682a37b51d8c`; `candidate_sha256=b35fc6f5d37401452ae7a7adc9ff5173df4c12a556241d48aea721a6bbd42a2b`), State `RELEASE_CANDIDATE` (`next_action=PUBLICATION_PREVIEW`, `terminal_reason=HUMAN_GATE_REACHED`; `architecture_review=approved`, `publication_preview=pending`, `machine_checkpoints.publication_preview=pending`, `freeze=pending`, `release=pending`; State SHA-256 `59a6c5690b2ebe0bb585b701db5437a41a3b124e0ee3d758ab27f8d32e4a1be5`); stage validation `VALIDATED_DRAFT-report.json` PASS (SHA-256 `a3c8ac1088dc58a2fe955b15ba54fc2d5f494695cb2704a04f9c537982acb358`, recorded_at `2026-12-21T14:40:00Z`), review `VALIDATED_DRAFT-reviews.json` SHA-256 `8624b060367e7d775db122923fc132585fa39dfbb68c4077d96c315a25e540ec`, checkpoint `VALIDATED_DRAFT.json` SHA-256 `c3878da12668b9976654a525294a9cc1268c2379f94006ebe6752eb5ced518d5` (recorded_at `2026-12-21T14:40:18Z`); Human Publication Preview decision `PENDING`
- Latest Drive task-file path/reference: none (DailyX repository placement mode; no `grok-task.md` run recorded)

## Deviations

- No shared-Core edits. Observation: DailyX 07:00 JST observation window ends one hour before W47 08:00 JST cutoff (no Nov 22 corpus used); captured pages include post-window updates/recheck dates (Gemini 4 Neon page updated 2026-11-23, FastFrames Atom updated 2026-11-26, DeepMind Mass Spec page dated 2026-11-25 post-cutoff and unused, Liquid AI d1 2026-10-07 pre-window, Runway 2026-11-11 and Mistral 2026-11-05 rechecks); Artificial Analysis leaderboard exact scores unverified (PARTIAL/CONTEXT). See session `sessions/w47-init-20261220.md` for details. Local authoring QA correction: first edition-local drafting input contained the reader-facing prose guard phrase `昇格させ`; corrected to neutral wording and reran canonical drafting/synthesis before stage validation; final prose guard scan has zero matches and no canonical authority bytes were changed by the correction. Edition-local publication layout/text repair: first real PDF build exposed a non-Japanese glyph `术` (missing-character warning) in P3 Codex sandbox block, a P2 deck overfull hbox, and a three-line P1 section heading overlapping the kicker; restored approved `ARCHITECTURE_ESTABLISHED` State from commit `fe09be00` and re-applied the existing genuine Architecture approval unchanged (no new Human decision), fixed authored drafting input text/layout (P3 `工程技术解説`→`エンジニアリング技術解説`; P2 deck shortened; P1 headline/heading block restored to `フロンティアモデル更新: GPT-6.2・Gemini・Qwen4・MAI`), reran canonical drafting/stage validation/advance to corrected `DRAFT_COMPLETE` at `2026-12-21T14:30:33Z`, then completed reader-publication validation to `VALIDATED_DRAFT` at `2026-12-21T14:34:34Z`; Draft Package hashes, Architecture, Evidence, Selection, gates/approval, and exact 2,206-char `current_interpretation` unchanged.

## Shared Core defects

- None recorded; no shared-Core changes were made in this edition stage.

## Sessions

- `sessions/w47-init-20261220.md`

## Final disposition

See session records and Production State. Current disposition is `RELEASE_CANDIDATE` (`next_action=PUBLICATION_PREVIEW`, `terminal_reason=HUMAN_GATE_REACHED`, `architecture_review=approved`, `publication_preview=pending`, `human_gate_provenance.publication_preview=null`, `machine_checkpoints.publication_preview=pending`, `freeze=pending`, `release=pending`; State SHA-256 `59a6c5690b2ebe0bb585b701db5437a41a3b124e0ee3d758ab27f8d32e4a1be5`); stopped at `PUBLICATION_PREVIEW` with Publication Preview decision `PENDING` and without recording approval, Freeze, or Release. Architecture Review r1 approval, Drafting/Synthesis artifacts, reader-publication validation artifacts, Publication Candidate/r1 dossier, stage validations/checkpoints, and exact hashes are recorded in `sessions/w47-init-20261220.md`, `reviews/architecture-r1.md`, `reviews/publication-r1.md`, and Production State.

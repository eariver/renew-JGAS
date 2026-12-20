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
- Active approvals: follow `human_gate_provenance` in Production State, not the newest historical approval. Architecture Review r1 is recorded as approved in `gates/architecture-approval.json`（SHA-256 `7bdfa95404a0248dee1a03288fb8561f18e421b82faf848bfa400c1af1e9f723`, reviewed commit `6d6f8ecaefd2d01fa8b30bd230ae124a69d9921f` at `2026-12-20T15:05:19Z`）; Publication Preview r1 is recorded as approved in `gates/publication-preview-approval.json`（SHA-256 `5c38aee4c082218e78cb8b254788728f96b9ba2440f85111382e00121a5458de`, reviewed commit `a23b38fd3a1b2846dc3ebe6f0ed3f1903ef29b80` at `2026-12-20T16:18:55Z`）. Human gates in State: `architecture_review=approved`, `publication_preview=approved`.
- Review dossier / historical records: `reviews/architecture-r1.md` (Human decision `APPROVED`; no changes requested, regeneration boundary not applicable); `reviews/publication-r1.md` (Publication Preview r1 dossier, Human decision `APPROVED`; no changes requested, regeneration boundary not applicable); `sessions/w46-init-20261220.md` (full execution history through Drafting/Synthesis, edition-local layout repair and re-derived DRAFT_COMPLETE, reader-publication validation through VALIDATED_DRAFT, Publication Candidate build and RELEASE_CANDIDATE transition, genuine Publication Preview approval, Freeze, merge, public Release, provenance PR merge, and final RELEASED state).

## Publication Candidate

- Active canonical Candidate: `publication/v2/publication-candidate-v2.json` — SHA-256 `4c108fa207625a66b6a303946c28f70453e7710ddcce3a5d15448d7bf9d3f1a7`（`status=READY_FOR_PUBLICATION_PREVIEW`, `candidate_sha256=f79f34bfbb7e9bb2fba33fae79408181dc6c410e33fe00149ff3c23638df7612`, 1,506 bytes）, bound to exact reader manuscript `publication/v2/reader-manuscript-v2.json` (SHA-256 `6b550099f70e38b5e9c8f1d8d850c2f4c258842e8c79e60adfc7b3614b47fc6e`), source `surveys/weekly/2026-W46/main.tex` (SHA-256 `8d0fbdaff2c8f4ffc5996f829e84ece7373d0044f5988265d41399302d40296d`), real 15-page/372,280-byte PDF `surveys/weekly/2026-W46/main.pdf` (SHA-256 `bd00dfcd89b037bca2bf4e992107598384d422f26d4029724807260d1ae51c5e`), deterministic quality bundle, semantic-editorial review, visual review, and reader-surface gate all PASS.
- Stage validation `VALIDATED_DRAFT` -> `RELEASE_CANDIDATE`: `orchestration/v2/stage-validation/VALIDATED_DRAFT-report.json` PASS (SHA-256 `563dec82537b0e194dffc68bc8654961a1b7d06b38ea955cc6a6b966d8a8ff65`), review `orchestration/v2/stage-reviews/VALIDATED_DRAFT-reviews.json` (SHA-256 `7ddaaaf7f52097321df411e7cca6e533e972e4252b999b9b15b5d4ce0f0df861`), checkpoint `orchestration/v2/checkpoints/VALIDATED_DRAFT.json` (SHA-256 `2029d19ce911f652c5ee9cdb844a294e6a318beb6126faade585acf85c912d94`).
- Human decision on Publication Preview r1 is `APPROVED`（reviewed commit `a23b38fd3a1b2846dc3ebe6f0ed3f1903ef29b80`, review reference `chat: Human APPROVED 2026-W46 Publication Preview r1 (OKです、承認します。)`）; Freeze record `publication/v2/freeze-record-v2.json` (SHA-256 `4f0e8b00baa0d51770cca81f1f233f4f8b7aa0a978c7b7b4c18e3e50288617ad`), Release Manifest `publication/v2/release-manifest-v2.json` (SHA-256 `adca6cfbcf2b1abecff7f3908c6265d0af3473a1e77ad9d3c83cfb65418fb90f`, `release_identity=weekly/2026-W46`), and Release/State provenance are complete; see `reviews/publication-r1.md` and session record.

## Grok/X

- Profile applicability policy: `REQUIRED_BY_PROFILE`
- Intake mode: Human-placed DailyX observation corpus (no separate Grok Drive task run under the renewal policy)
- DailyX provenance: `external/x/dailyx/dailyx-source-provenance-v0.1.json` (`COMPLETE_IMPORT`, `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY`); X intake manifest: `external/x/x-source-intake-v2.json` (`decision=NOT_REQUIRED`, `runs=[]`, `status=COMPLETE`)
- Imported DailyX Raw: `external/x/dailyx/raw/2026-11-08_0700.md` through `2026-11-14_0700.md` (7 exact-byte files); actual file-metadata observation windows cover `2026-11-07 07:00 JST` through `2026-11-14 07:00 JST`, with the W46 cutoff at `2026-11-14 08:00 JST` boundary note recorded in session
- Latest result disposition: Discovery 37 records (`discovery-accepted-v2.json`), Screening 37 decisions (`KEEP=20`, `MAYBE=6`, `INSPECT=1`, `DROP=10`), Evidence 27 records (`VERIFIED=19`, `PARTIAL=8`), Selection 27 Matrix candidates (`SELECTED=24` [14 `PRIMARY`, 10 `SUPPORTING`], `HOLD=2`, `INSPECT=1`), Architecture `PROPOSED` (6 packages, `ARCHITECTURE_REVIEW=approved`), Draft `DRAFT_COMPLETE` (6 Draft Packages/Results; layout-corrected headlines; Profile Synthesis established with 1,092-character `current_interpretation`), reader-publication validation `VALIDATED_DRAFT` (validated Weekly source `surveys/weekly/2026-W46/main.tex` SHA-256 `8d0fbdaff2c8f4ffc5996f829e84ece7373d0044f5988265d41399302d40296d`; real 15-page/372,280-byte LuaLaTeX/Biber PDF `surveys/weekly/2026-W46/main.pdf` SHA-256 `bd00dfcd89b037bca2bf4e992107598384d422f26d4029724807260d1ae51c5e`; deterministic QA bundle, semantic-editorial review, visual review, and reader-surface gate all PASS), Publication Candidate `READY_FOR_PUBLICATION_PREVIEW` (`publication/v2/publication-candidate-v2.json` SHA-256 `4c108fa207625a66b6a303946c28f70453e7710ddcce3a5d15448d7bf9d3f1a7`), Publication Preview r1 approved on reviewed commit `a23b38fd3a1b2846dc3ebe6f0ed3f1903ef29b80`, Freeze/Release Manifest `weekly/2026-W46` validated, public Release published with exact 372,280-byte PDF SHA-256 `bd00dfcd89b037bca2bf4e992107598384d422f26d4029724807260d1ae51c5e`, provenance merged, State lifecycle `RELEASED` (`terminal_reason=COMPLETE`, `next_action=null`, both Human gates approved; State SHA-256 `151d0bef643d3a863cb73436c5c500f68deca1cec9e212330a812299522826c7`)
- Latest Drive task-file path/reference: none (DailyX repository placement mode; no `grok-task.md` run recorded)

## Deviations

- Edition-local layout-only repair (not a shared-Core defect): the first rendered publication PDF showed five of six section headlines wrapping to three lines with the blue section kicker overlapping the last heading line under jlreq's 3-line section block, and the four-paragraph closing summary left a near-empty page 14. Restored the approved `ARCHITECTURE_ESTABLISHED` State bytes (SHA-256 `8d76f311d85f42342a06991c1a9cc5d10eb67c6ceb8611468b71a3e6c22a6480`), re-applied the existing approval via canonical `approve-architecture` without altering approval bytes or seeking a new Human decision, shortened edition-local draft headlines/heading blocks and condensed the closing summary to three substantive paragraphs preserving the exact approved `current_interpretation`, and re-ran canonical drafting/stage validation/advance to a layout-corrected `DRAFT_COMPLETE` at `2026-12-20T15:40:23Z`. No shared-Core, script, schema, config, or template edits were made; earlier draft metadata and DRAFT_COMPLETE report/checkpoint from commit `588edc5` are superseded by the current edition-local artifacts recorded in the session.
- Captured primary pages sometimes include later updates/metadata dates (e.g., Gemini 4 Hydrogen page updated 2026-11-16; METR PDF metadata 2026-11-23) and are recorded as per-record limitations. DailyX 07:00 JST window ends one hour before W46 cutoff; the 07:00-08:00 JST gap is noted and no Nov 15 corpus was used. Negative-space and W45 recheck items are recorded in Discovery/Screening as DROP where not promoted. Canonical Core retains State `target_gate=ARCHITECTURE_REVIEW` after approval and later local stages (not null, matching W45); no manual override was made.

- Release workflow permission recovery (technical only, no new approval): run `50649487540` completed exact-byte publication and provenance checkpoint/state writes but its final `gh pr create` step failed with `GraphQL: GitHub Actions is not permitted to create or approve pull requests (createPullRequest)`. Operator created PR #2 from exact workflow-pushed branch `release-record/2026-W46-50649487540` and merged normally as `bd900ae30bbb77d1822f658ee071ca983e9b9de0`; approved bytes and Release asset bytes were unchanged.

## Shared Core defects

- None recorded in `2026-W46`; no shared-Core edits/changes were made in this edition stage.

## Sessions

- `sessions/w46-init-20261220.md`

## Final disposition

See session records and Production State. Final disposition is `RELEASED` (`terminal_reason=COMPLETE`); release references and final actions are recorded in `sessions/w46-init-20261220.md`.

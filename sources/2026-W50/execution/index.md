# Survey Production execution index — 2026-W50

This file records run context and navigation. Read current machine facts from `sources/2026-W50/production-state.json` and its typed pointers; the sections below are not a live State summary.

## Current authority

- Issue / edition: `2026-W50`
- Research Profile: `WEEKLY`
- Publication Profile: `WEEKLY_MAGAZINE`
- Work branch: `weekly/2026-W50-v2-work`
- Start-of-run reviewed `main`: `cf6fb5455670d99fdffc2e942af8be50262a0237`
- Run started: `2026-12-26T09:59:30Z`
- Initial requested stop (historical): `ARCHITECTURE_REVIEW`
- Initial objective: see `sessions/w50-init-20261226.md`, Starting authority.
- Execution mode/transport: see each session's Deterministic execution transport section.
- Production Profile: `sources/2026-W50/production-profile.json`
- Production State: `sources/2026-W50/production-state.json`

## Human Gates

- Machine review history path, relative to `sources/2026-W50`: `gates/review-index.json`
- Before the first decision, the history may be absent; absence or NOT_CONFIGURED is not approval.
- Historical `ARCHITECTURE_REVIEW` r1 decision `APPROVED` recorded via canonical Human Gate tooling against exact reviewed commit `40e39bef5b93653e0089d954196cd6befad63d72` (review record `gates/reviews/architecture-r1.json` SHA-256 `1ec58a5c4eefcfb7e5878c2b7b55e8d2df44ccf2b55206c13b91e27b5e85ed94`); dossier `execution/reviews/architecture-r1.md` Human decision `APPROVED`.
- Active approvals: follow `human_gate_provenance` in Production State, not the newest historical approval. Current `architecture_review=approved` (provenance `gates/architecture-approval.json` SHA-256 `0878bea39d488d6bd94d16e55512db2e0481ce076cc11e6b649cd1904f9bdce3`), `publication_preview=pending` (provenance `null`); no Publication Preview approval has been recorded or inferred.

## Publication Candidate

- Follow the exact named publication artifact in State-bound checkpoints or active Preview approval.
- Candidate/PDF bytes and review validity must be checked by existing Core before action.
- Current publication validation status: State is `RELEASE_CANDIDATE` (`next_action=PUBLICATION_PREVIEW`, `terminal_reason=HUMAN_GATE_REACHED`) with `architecture_review=approved`, `publication_preview=pending`, `human_gate_provenance.publication_preview=null`; Publication Candidate `sources/2026-W50/publication/v2/publication-candidate-v2.json` SHA-256 `a8203b1a8587f2f7dccacf32a7935a12c11cd5cae0cce7be2939b414365aa669` (1,506 bytes; `status=READY_FOR_PUBLICATION_PREVIEW`; `candidate_sha256=7461b519ea5e223f191da265f70a59be910c0b22671e74a412148467c3bc4373`), validated source `surveys/weekly/2026-W50/main.tex` SHA-256 `eacca3f41d19e1fad5b93d3aa38e3c6dc68c9ebeb6717782d4c011b5b00237cc`, real 20-page/410,626-byte PDF `surveys/weekly/2026-W50/main.pdf` SHA-256 `38e69f184bb129fdaeb0499c88ce3448d7a91debfa1393415f5315e36592a9df`; stage validation `orchestration/v2/stage-validation/VALIDATED_DRAFT-report.json` PASS (SHA-256 `5a0fe79a250d526b17317d1bc527f0197903d40cdcda40a2d64477ff88326874`); Publication Preview r1 dossier `execution/reviews/publication-r1.md` SHA-256 `349b7e4b3e2f669a7165ce75f1b562d59aa2c738ce2460f5c79c58d9fb91051f` with Human decision `PENDING`; no Publication Preview approval has been recorded or inferred.

## Grok/X

- Profile applicability policy: `REQUIRED_BY_PROFILE`
- Intake mode: Human-placed DailyX observation corpus (no separate Grok Drive task run under the renewal policy)
- Imported DailyX Raw: `external/x/dailyx/raw/2026-12-06_0700.md` through `2026-12-12_0700.md` (7 exact-byte files from `origin/main:human/x-source_intake/`); observation periods cover `2026-12-05 07:00 JST` through `2026-12-12 07:00 JST`, with the W50 cutoff at `2026-12-12 08:00 JST` boundary note recorded in session; DailyX remains `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY`
- Latest result disposition: DailyX provenance `COMPLETE_IMPORT` (7 files, discovery_ids bound to 40 Discovery records) and X Source Intake v2 `COMPLETE`/`NOT_REQUIRED` validated; DailyX used as discovery/community signal only and primary/official pages captured for key events (see session actions)
- Selection/Architecture: 32 Matrix candidates (`SELECTED=30` [10 PRIMARY, 20 SUPPORTING], `HOLD=1` PocketRL, `INSPECT=1` Midjourney V9, `REJECT=0`) across 5 packages (`P1-frontier-models-inference-systems`, `P2-enterprise-agents-platforms`, `P3-multimodal-image-speech`, `P4-ai-for-science-neuroscience`, `P5-safety-security-governance`); Architecture `PROPOSED` (`architecture-v2.json` SHA-256 `ead581c29096b25cbb2dc6ba56b52e579e71e344c2ba13cc7684849202fee514`), Review Summary `READY_FOR_ARCHITECTURE_REVIEW` (SHA-256 `80ae4e1fb8b09786a6a72358ece8031453f72cee7d56a2ebf88e22e7dea0784d`), Attention 19 items not truncated (SHA-256 `17f8c9c1717b0061716cead7e17d055e3b4c42bf1148d9b855af8754528cc68d`), canonical closing-summary fields present; stage validation `EVIDENCE_REVIEWED-report.json` PASS (`9d0fc9c1ddbe5ca5b3a269a0d1390dfb22d648d92daac934767b9e3d5762c76b`) and `SELECTION_COMPLETE-report.json` PASS (`63500ae5f7fcc98a0e5e2a2a90798df2deb7435e2373178ff4e20d74c03fc9fe`).
- Drafting/Synthesis: 5 Draft Packages/Results across all approved packages (10 PRIMARY, 20 SUPPORTING, 30 selected candidates; `draft/v2/packages/<package_id>/draft-package.json` and `draft-result.json`), Profile Synthesis Input/Result (`draft/v2/profile-synthesis-input.json` SHA-256 `80f20ac39e106538095e66136f08da4270e27fc8ea00288685ffd790b9a35163`, `draft/v2/profile-synthesis-result.json` SHA-256 `81e1435460783ea34d82d577e6f4d5e91f8bdcfefcbbc2474c775645f4eaddc0`; `current_interpretation` exact 7,281 chars across all 5 packages), interactive archive `draft/v2/interactive-drafting-synthesis-input.json` SHA-256 `80c5a1ae84d5f50b396585d605209817338a6de0d0af0e051f35f595d37b5bc0`; stage validation `ARCHITECTURE_ESTABLISHED-report.json` PASS (recorded_at `2026-12-27T11:03:31Z`, SHA-256 `f8e3bfb83b9d044a729262f821921bf553cfb803a81dbdac507d0cb7ced2a478`), review `ARCHITECTURE_ESTABLISHED-reviews.json` SHA-256 `2df2360ae0fa6d74ef8d764f957b9bda34b47dee48fd1bb0a4fa5dad9e1aad9b`, checkpoint `orchestration/v2/checkpoints/ARCHITECTURE_ESTABLISHED.json` SHA-256 `d20d3381bc4f90b6a2c459270853634bc25bf4449ab711199426176dc746af93`; canonical closing-summary fields in `architecture-v2.json` unchanged; State `DRAFT_COMPLETE` (SHA-256 `164701086586143e2ea6e70e60b9f365a10b712a82f620eaff7c21b68348a0ad`) at `next_action=stage:reader-publication-validation`.

## Deviations

- See session `sessions/w50-init-20261226.md`: DailyX 07:00/08:00 JST cutoff boundary observation; removed stray root `source-intake-report.json` invocation note; Midjourney official Version 9 page HTTP 403 truthful capture (no primary mirror); DeepMind AlphaFold Kinome gzip capture followed by decoded recapture; W49 HOLD/INSPECT fresh recheck captures byte-identical with no W50 signal.
- Edition-local publication layout correction: an initial pre-commit PDF build spilled the long cover deck/frontmatter onto extra sparse pages; the edition-local authored cover/lede/scope notes were tightened (no facts, boundaries, approved Architecture/Evidence, or exact 7,281-character `current_interpretation` changed) and the surface, semantic review, source, and PDF were regenerated. Final PDF is 20 pages (soft target 18, max 24) with no blank/sparse filler pages.

## Shared Core defects

- None recorded.

## Sessions

- `sessions/w50-init-20261226.md`

## Final disposition

See session records and Production State. Latest session stopped at `RELEASE_CANDIDATE` (`next_action=PUBLICATION_PREVIEW`, `terminal_reason=HUMAN_GATE_REACHED`) with `architecture_review=approved` (Human `ARCHITECTURE_REVIEW` r1 approval recorded against exact reviewed commit `40e39bef5b93653e0089d954196cd6befad63d72`) and `publication_preview=pending` (`human_gate_provenance.publication_preview=null`); reader-facing source, real 20-page `main.pdf` SHA-256 `38e69f184bb129fdaeb0499c88ce3448d7a91debfa1393415f5315e36592a9df`, deterministic QA bundle, semantic-editorial and visual reviews, reader-surface gate, Publication Candidate SHA-256 `a8203b1a8587f2f7dccacf32a7935a12c11cd5cae0cce7be2939b414365aa669`, and Publication Preview r1 dossier `execution/reviews/publication-r1.md` SHA-256 `349b7e4b3e2f669a7165ce75f1b562d59aa2c738ce2460f5c79c58d9fb91051f` are complete with exact artifact hashes recorded in `sessions/w50-init-20261226.md`, `orchestration/v2/stage-validation/DRAFT_COMPLETE-report.json` (SHA-256 `e63c62df5b0c7d39c0c563f72adf6c94643b8235f8f7508b1b552a45df3cdafe`), and `orchestration/v2/stage-validation/VALIDATED_DRAFT-report.json` (SHA-256 `5a0fe79a250d526b17317d1bc527f0197903d40cdcda40a2d64477ff88326874`). Publication Preview Human decision is `PENDING`; no approval, Freeze, or Release has been recorded or inferred.

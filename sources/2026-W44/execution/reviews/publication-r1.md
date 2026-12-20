# 2026-W44 — Publication Preview r1 dossier

## Reviewed authority

- Issue / window: `2026-W44`（Weekly; half-open window `[2026-10-23T18:00:00-04:00, 2026-10-30T18:00:00-04:00)`、America/New_York）
- Work branch: `weekly/2026-W44-v2-work`
- Production State: `sources/2026-W44/production-state.json` — SHA-256 `213abf1b6fd6fca79a518f850482e9c81a64b410aff26339eb225637375c8a2e`
  - Lifecycle: `RELEASE_CANDIDATE`; `architecture_review=approved`; `publication_preview=pending`; `next_action=PUBLICATION_PREVIEW`; `terminal_reason=HUMAN_GATE_REACHED`
- Publication Candidate: `sources/2026-W44/publication/v2/publication-candidate-v2.json` — SHA-256 `bc8df0d021d54a2428dfa7c73f6852bba297fdb9ede1fda5f4d3951cccb80c3e`（`candidate_sha256` digest `55dec981e101c4a0e8460215ee00193ca03bb29565d43dcac628ebb82936f655`）
  - Status: `READY_FOR_PUBLICATION_PREVIEW`
- Publication PDF: `surveys/weekly/2026-W44/main.pdf` — SHA-256 `56b7879cb4e66a2a6c852bd9fe8a0dae57ee7ce3307f5481cbcdb4f8bf379bbb` / `page_count=10` / `byte_count=289172`
- Validated source: `surveys/weekly/2026-W44/main.tex` — SHA-256 `885ae31c86c35adcfb9831bdf296be7f6cb6f8a8d871481da103d4ab458fa90d`
  - Supporting build files: `surveys/weekly/2026-W44/references.bib` — SHA-256 `d49517de7c86e75bc3223027151b19481df655f2c89ce6620202de1efa45fc96`; `surveys/weekly/2026-W44/jgaisurvey.sty` — SHA-256 `035645caa06eb77e5416ae7a54bc1fb7b987e0b575a02bd4b512bccb5d683aec`
- Reader Manuscript: `sources/2026-W44/publication/v2/reader-manuscript-v2.json` — SHA-256 `210d57afbd53caec4633c93ae71e29a28868df512a19cecd9358547956c61025`
- Quality Regression Bundle: `sources/2026-W44/publication/v2/quality-regression-bundle-v2.json` — SHA-256 `8b22aebd39d777d1b3d28885104cf8b3fc8c44569717bb0ba34d13feb8fcb513`
- Semantic / Editorial Review: `sources/2026-W44/publication/v2/semantic-editorial-review-v2.json` — SHA-256 `6d149e3c053dacb62ffa0e0fbe826d35fd7710e0da14bcb95d893ecffebfddce`
- Visual Review: `sources/2026-W44/publication/v2/visual-review-v2.json` — SHA-256 `0c5f01daec3455035e5f77bd4b49b7756047968474af75f2a9f5386eab3ee8a6`
- Reader-Surface Gate: `sources/2026-W44/publication/v2/reader-surface-gate-v2.json` — SHA-256 `8a4015ffb989815f3b704fd4feac462366102042aab11a2ba39a5f3eb01e1245`
- Stage validation / checkpoint: `sources/2026-W44/orchestration/v2/stage-validation/VALIDATED_DRAFT-report.json` — SHA-256 `f091608d93e34322bea96f83cb6aba8a73cebc35e59bacced9774df2ffb4214f`; `sources/2026-W44/orchestration/v2/checkpoints/VALIDATED_DRAFT.json` — SHA-256 `76c501b527ef09cd00c58a9e9b781c12ac691a763871af097ad0763cc78185d2`
- Durable review surface: 上記 State・Candidate・PDF および review 対象 byte を厳密に含む `weekly/2026-W44-v2-work` 上の commit が、Human へ提示する pushed branch head である。review はこの exact commit に対して行い、後続の commit や未 push の作業 tree を reviewed authority として扱わない。

### Publication Preview dossier

- 構成: 承認済み Architecture の 5 packages（P1 frontier cyber/computer use、P2 open-weight frontier、P3 small multimodal / speech / diffusion、P4 world models / space TPU、P5 serving security / monitoring）と、記事末尾の section 6 `今週の総括`（WEEKLY SYNTHESIS、4段落）、その後に References / Source Notes（18 entries）を収録する。
- ページ: 実測 10 pages。Architecture の soft target 16 pages（max 24）を下回るが、padding による空白ページ追加は行わず、承認済み selected material はすべて収録している。この below-target は Visual Review に observation として明記されている。
- Deterministic QA: 実 TinyTeX 環境での LuaLaTeX/Biber render（`lualatex -> biber -> lualatex -> lualatex`、全 step exit 0）。blocking TeX warning なし（undefined reference/citation、biblatex-rerun、overfull/underfull box、missing character なし）。`PDF_PREFLIGHT`、`IDENTIFIER_PRESERVATION`、`SUBJECT_ENTITY_PROPERTY_BINDING` は exact source/PDF bytes に対して PASS。
- Review / Gate: Reader-Surface Gate `PASSED`（0 findings）、semantic/editorial review `PASSED`、exact-PDF visual review `PASSED`（exact 10-page PDF の page-by-page 確認）。Raw provenance check `passed`（63/63 indexed raw files、missing/unindexed/modified なし）、Production State validation PASS、`publication.validate_candidate` PASS。
- Known limitations: vendor/author-reported benchmarks は独立再現・監査がない境界を維持する。`Kimi K3.1 Pro` は窓直前 chronology、date-only official page、将来の weights 公開約束の limitation を保持する。`NVIDIA Nemotron 3.5 Bolt E4B 4GB` は October 23 の date-only boundary と vendor-reported quality/token-efficiency の limitation を保持する。`Cohere Qwen3.8-Flash-Next sandbox egress` report は `HOLD` のままで main claims の外に置く。arXiv papers は abstract-level の評価に留める。

## Human decision

`APPROVED` — Human が 2026-12-20 に `2026-W44` Publication Preview r1 を承認した（review reference: `chat: 2026-12-20 Human APPROVED 2026-W44 Publication Preview r1`、reviewed_by: `Human`、reviewed_at: `2026-12-20T11:00:00Z`）。exact reviewed commit は `95c1c2d056247c533be02f2d3f1304e750b30fa1`、reviewed PDF SHA-256 は `56b7879cb4e66a2a6c852bd9fe8a0dae57ee7ce3307f5481cbcdb4f8bf379bbb`。canonical Human Gate 記録は `sources/2026-W44/gates/reviews/publication-r1.json`、approval snapshot は `sources/2026-W44/gates/publication-preview-approval.json`。

## Requested changes

なし。Human requested changes は記録されていない。

## Regeneration boundary

該当しない（APPROVED のため）。承認は提示した exact source / PDF bytes に SHA-bind され、後続の Freeze・merge・Release は同一 bytes の deterministic sequence に限られる。

## Shared-Core implication

W44 の edition-local 実行で観測した Shared-Core 問題は、別途 edition-local defects として記録し、独立した core-maintenance として対応した: DailyX intake（`b70ff1e`）、drafting の LEGACY research refs 解決（`ca3d40c`）、closing summary keys（`65305c4`）、claim-boundary の `Verify ` imperative 正規化（`8fbd6b9`）。これらは `execution/defects/` に記録済みであり、W44 の shared contract / schema / config contract の変更はない。

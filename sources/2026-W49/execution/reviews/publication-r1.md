# 2026-W49 — Publication Preview r1 dossier

## Reviewed authority

- Issue: `2026-W49`（Weekly; `WEEKLY_MAGAZINE`; window `[2026-11-27T18:00:00-05:00, 2026-12-04T18:00:00-05:00)`, America/New_York; cutoff `2026-12-04T18:00:00-05:00`）
- Work branch: `weekly/2026-W49-v2-work`; Publication Candidate build 時の HEAD: `8c27ffe276b9cd199f5d7a0157c026659314aa64`
- Production Profile: `sources/2026-W49/production-profile.json` — SHA-256 `5d7f6a694e912ebb860201d081453d486a1289966fb40593cf51dc69d526eca2`（2,371 bytes）
- Production State: `sources/2026-W49/production-state.json` — SHA-256 `63571a08d40dd427d99fe8bd15d98ff7b03971766ee8bec633c5fd7ba190f48e`（5,956 bytes）
  - `lifecycle_state=RELEASE_CANDIDATE`; `next_action=PUBLICATION_PREVIEW`; `terminal_reason=HUMAN_GATE_REACHED`
  - `human_gates.architecture_review=approved`; `human_gates.publication_preview=pending`; `human_gate_provenance.architecture_review` → `sources/2026-W49/gates/architecture-approval.json` SHA-256 `04ccc0dfc8fc1989e24d3dc686f68ea8fd8d75dd51dfd6fa5b56b44aab2cfbd1`; `human_gate_provenance.publication_preview=null`
  - `target_gate=ARCHITECTURE_REVIEW` は canonical State の既存値をそのまま保持しており、手作業で変更していない。`human_gates` も手作業で変更していない。
  - `machine_checkpoints`: `discovery`〜`validation` は `passed`、`publication_preview` / `freeze` / `release` は `pending`
- Architecture authority: `sources/2026-W49/architecture-v2.json` — SHA-256 `26582fbb0a3a2819b7f973728c16a74d24c7c15d787ed7131687be38a64e379a`（`PROPOSED` のまま immutable 保持）; Human approval `sources/2026-W49/gates/architecture-approval.json` — SHA-256 `04ccc0dfc8fc1989e24d3dc686f68ea8fd8d75dd51dfd6fa5b56b44aab2cfbd1`
- Publication Candidate: `sources/2026-W49/publication/v2/publication-candidate-v2.json` — SHA-256 `74598d93465b353fce221e36a9737129c4a4e1266bb7690d96d16386d9ed8098`（1,506 bytes; `status=READY_FOR_PUBLICATION_PREVIEW`; `candidate_sha256=fb236b706f3e5614115dce92c9b73c3a0381ac463dd1a6aedb04d620d4bcc34b`）
  - Reader Manuscript: `sources/2026-W49/publication/v2/reader-manuscript-v2.json` — SHA-256 `865a62def84224385905e6c1c9908873f07256bbaf63217065b9d649d5a5522d`（32,697 bytes; `manifest_sha256=9c6a788b97af2af42ece7080043b94451e95b8b8f2ff7381e4045be6cdb998a9`）
  - Source: `surveys/weekly/2026-W49/main.tex` — SHA-256 `94c6f27f4de3fb484fb62e5274212b9fde05ffa529e63bd7e1c93d183969f982`（69,029 bytes）
  - PDF: `surveys/weekly/2026-W49/main.pdf` — SHA-256 `d73a249b52f4df0583e18ad5c55db9b5931e014225865b52e29716424ea57c3f`（17 pages; 387,641 bytes; `storage=REPOSITORY_FILE`; `actions_artifact=null`）
  - Quality Bundle: `sources/2026-W49/publication/v2/quality-regression-bundle-v2.json` — SHA-256 `c621d6a7f3909313d42827f2796e7bd601cc68b6fb3eea74545d308de906da79`（2,708 bytes; `bundle_sha256=2025bfb2981fb093b49f9e349f8e418177d792fe7439f2f051c575a2df9069ab`）
  - Semantic/editorial review: `sources/2026-W49/publication/v2/semantic-editorial-review-v2.json` — SHA-256 `9e1f0bdf8f65d88ff41a48b68732c5dc37a07b07a6b5ff3e0f82277464290180`（14,783 bytes; `review_sha256=b4a4a36c632ff54817e674cc98ba270bf98ac42dfefe2e673c6235a98769a8ff`）
  - Visual review: `sources/2026-W49/publication/v2/visual-review-v2.json` — SHA-256 `c0b70f6a684174d92c31f100ede2d5aef626aae23dc4fb9de0f33d05b46e8ef4`（4,016 bytes; `review_sha256=db5f278c95f183523a0b69d65090c2604218e48a43e09429467110db3494f877`）
- Reader-surface gate: `sources/2026-W49/publication/v2/reader-surface-gate-v2.json` — SHA-256 `94903c2410b03331a4eff87ea88015e91030d028e96422cc3b86d2be6caa5e2b`（5,026 bytes; `status=PASSED`; `summary.verdict=PASSED`; `findings=[]`; `gate_sha256=55753ba3a4d7fa56a6d02a8edb4d50575b57fdb236a0d567a9eb019f1b9b0a6a`）
- Related validated publication provenance:
  - `sources/2026-W49/publication/v2/reader-surface-input-v2.json` — SHA-256 `fe01545f447d32fe9d29c2e0220277d5e06dc60183029173f9b427a8dee9c060`（99,682 bytes）
  - `sources/2026-W49/publication/v2/reader-surface-semantic-review-v2.json` — SHA-256 `e563c2bebcf93949419e70ac13726c2357018921d696abace54fed560f11b0a2`（`review_sha256=a15a0f3ea5355898219e92d917631d7da217cc41d2bd758565a6b7b472d20e0f`; PASS）
  - `sources/2026-W49/publication/v2/validated-source-manifest.json` — SHA-256 `96e56dc45f076825a146fbbef6fd872d28d6ddc3a10bd7969986fca616c2a234`（`receipt_sha256=1afa051d81cf1ee440221fa2f0f508a6d7d536f1c7e62af444bb9b11f32ce96f`）
  - `sources/2026-W49/publication/v2/tex-build-logs/r1/04-lualatex.log` および `surveys/weekly/2026-W49/main.log` — SHA-256 `9f14210ec81b5c1c5aa8523ac697149f98b7603e30231a49e21d73c55c22658f`
  - `sources/2026-W49/publication/v2/quality/pdf-preflight.json` — SHA-256 `a2336d94b18999fb4e7f4052d98d49f3b21272d429e409cc3cb9d7db83ee345a`; `identifier-preservation.json` — SHA-256 `98491412af68326764160572c0816012d9917e6eb857a914c68db9278c71f183`; `subject-entity-property-binding.json` — SHA-256 `dd67828a84e1a49f6b1cdd996b55d85e608929d0ef4a45e6bc63802a94660178`
- Stage validation / advance:
  - `sources/2026-W49/orchestration/v2/stage-validation/VALIDATED_DRAFT-report.json` — SHA-256 `82d4a3cb5cab6621798cea484520e47fff9797088b38259a80458190ec07d16a`（PASS; `from_state=VALIDATED_DRAFT`; `to_state=RELEASE_CANDIDATE`; `recorded_at=2026-12-26T06:40:08Z`; `production_state.sha256=92133b91ad3f31a3cc0cac9ebef471d33226f1a550197c91e0100ffbcfe86067`; `implementation_commit_sha=8c27ffe276b9cd199f5d7a0157c026659314aa64`; artifact は exact Publication Candidate SHA-256 `74598d93465b353fce221e36a9737129c4a4e1266bb7690d96d16386d9ed8098`）
  - `sources/2026-W49/orchestration/v2/stage-reviews/VALIDATED_DRAFT-reviews.json` — SHA-256 `9da9883fdbcab3e73ea368d93a9ae87c4c6a2f5be6894b36bc5fef711414b0bb`（`CORE_STAGE_CONTRACT` deterministic PASS; `result_path` exact）
  - `sources/2026-W49/orchestration/v2/checkpoints/VALIDATED_DRAFT.json` — SHA-256 `555eace5ba027527b05e6cc9ab6866419d164e5e844fa72d086e054c7aacb98f`（`recorded_at=2026-12-26T06:40:24Z`）
  - 前段の validation checkpoint は `sources/2026-W49/orchestration/v2/checkpoints/DRAFT_COMPLETE.json` — SHA-256 `7dc64dc6c6319b139198a499cec8aafa21a02d80d86588fbca991db69d1834bd` として State の provenance に保持されている。
- Durable review surface: 本 dossier、Production State、Publication Candidate、PDF、source、reader-manuscript、quality bundle、semantic/visual review、reader-surface gate、stage validation report/review/checkpoint の exact bytes は、`weekly/2026-W49-v2-work` 上のこれらを含む exact pushed commit に格納される。提示 commit SHA は final handoff に記録する。本 dossier も deterministic readiness も Human approval ではない。

## Human decision

`APPROVED` — Human が 2026-12-26 に `2026-W49` Publication Preview r1 を承認した（review reference: `chat: Human APPROVED 2026-W49 Publication Preview r1 (OKです、承認します。)`、reviewed_by: `Human`、reviewed_at: `2026-12-26T08:51:31Z`）。exact reviewed commit は `f7e0deb17cc038304e65fcd8fc6dd9c0ad85c1a5`、reviewed State SHA-256 は `63571a08d40dd427d99fe8bd15d98ff7b03971766ee8bec633c5fd7ba190f48e`、reviewed Candidate file SHA-256 は `74598d93465b353fce221e36a9737129c4a4e1266bb7690d96d16386d9ed8098`、reviewed PDF SHA-256 は `d73a249b52f4df0583e18ad5c55db9b5931e014225865b52e29716424ea57c3f`（17 pages、387,641 bytes）。canonical Human Gate 記録は `sources/2026-W49/gates/reviews/publication-r1.json`（SHA-256 `ab526163c0953bf9380df00eee472cd99dd67cbedd618462143bcc8ee91c7ef0`）、approval snapshot は `sources/2026-W49/gates/publication-preview-approval.json`（SHA-256 `ac601d0f9c2909d1cf034a06241f47e6938fabad315feb3b1803112feada0d9b`、approval_id `publication-preview:2026-W49:490a92a7409435c77344`）。

## Requested changes

なし。Human requested changes は記録されていない。

## Regeneration boundary

該当しない（APPROVED のため）。承認は提示した exact source / PDF bytes に SHA-bind され、後続の Freeze・merge・Release は同一 bytes の deterministic sequence に限られる。

## Shared-Core implication

この phase で shared-Core のファイル、schema、config、validator、template は新規変更していない。W44 の repair は既存の ancestry に含まれており、W49 の編纂作業で Core を改変していない。renew-JGAS の canonical `scripts/survey_publication_v2.build_candidate` / `validate_candidate`、`scripts/survey_stage_validation_v2.py`、`scripts/survey_agent_control_v2.py`、既存 validators のみを使用した。Edition-local の layout/frontmatter 修正（frontmatter scope notes の調整）は authored input と edition-local source に限定し、Core/template を変更していない。新規の Shared-Core defect は観測されていない。DailyX は引き続き `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY` であり、変更は edition-local のみである。

## Publication content and 5-package structure

- 5 packages（Architecture order P1-P5; 24 selected candidates = 9 PRIMARY + 15 SUPPORTING; 19 approved Architecture must-cover requirements はすべて `FULFILLED`; bibliography 24 entries; 33 identifier tokens を `main.tex` で verbatim 確認）:
  1. `P1-frontier-open-weight-models` — フロンティア・オープンウェイトモデルとフレームワーク統合: Amazon Ergo、Alibaba Qwen4-35B-A3B を主軸に、Transformers v5.25.0/v5.25.1/v5.26.0 の統合と、窓前 2026-11-26 公開・窓内 DailyX 2026-11-30 議論の GigaChat 4 708B-A41B を明示的年代境界付きの補助文脈として整理。
  2. `P2-inference-serving-infrastructure` — 推論・サービング基盤と計算インフラ: Fujitsu Kozuchi PHOTON 35B A3B と SGLang v1.0.0 を主軸に、FlashInfer v0.7.7rc1/v0.7.6.post1、Amazon Bedrock Gateway preview、arXiv KVSeal、PickPack を補助文脈として整理。
  3. `P3-multimodal-audio-vision` — マルチモーダルモデルと音声・画像生成: Google Gemini 4 Live / Gemini 4 Live Translate と Mistral Clipstral を主軸に、Microsoft MAI-Transcribe-2.5 と NVIDIA Nemotron-Labs-Image-30B-A3B を補助文脈として整理。
  4. `P4-ai-for-science-health` — AI for science と医療・創薬モデル: Google MedGemma 2 と Google DeepMind CellGemma を整理。
  5. `P5-safety-security-governance` — AI 安全性・暗号・セキュリティとガバナンス: Anthropic 格子暗号論文を主軸に、PQC 共同声明、Anthropic 内部敵対的レビュー抜粋、Dario Amodei Part 2、OpenAI people control / alignment measurement、arXiv 非同期エージェント汚染、ARC-AGI エージェント研究を補助文脈として整理。
- 末尾 `今週の総括`（`\section{今週の総括}` を `\printbibliography` より前、本文末尾に配置）: 3 paragraphs。
  - Paragraph 1 は approved profile synthesis の `current_interpretation` 4,897 characters を internal paragraph breaks 6 paragraphs ごと保持し、TeX escaping（`\%`、`\$`、`\&`、`\_` 等）のみを施した状態で完全一致させている（Unescape 後に profile synthesis result と 4,897 chars 完全一致を確認）。
  - Paragraphs 2-3 は 5 packages 全体の横断的総括と実務上の検証姿勢・境界を記述し、`FINAL_SYNTHESIS` と `WEEKLY_COMMUNITY_MOVEMENT` は `FULFILLED`。
- Page/layout: 17 pages（pypdf; 387,641 bytes; `%PDF-1.7`）、cover p1、frontmatter p2、two-column body p3-12、one-column closing summary p13-15、references p16-17（p17 に references 21-24）。Page 12 は Section 5 の boundary continuation を載せる partial final two-column body page。Soft target 18 pages に対して 1 page 少ない 17 pages だが max 24 pages 以内であり、padding・blank page・empty filler page はなく、selected material はすべて含む。Closing summary が 3 pages にまたがるのは paragraph 1 が exact 4,897-char approved synthesis を保持するためで、overflow/clipping はない。
- Edition-local frontmatter tightening（正直な記録）: materialize 前の local layout preflight では frontmatter scope notes が page 3 に継続していたため、edition-local の authored lede/scope notes を materialize 前に調整し、frontmatter が page 2 に収まるようにした。事実、boundary、approved Architecture/Evidence、exact 4,897-char `current_interpretation` は変更していない。Core/template は変更していない。

## Validation summary

- Real TinyTeX QA: `/home/eariver/.TinyTeX/bin/x86_64-linux` の `lualatex -> biber -> lualatex -> lualatex` がすべて exit 0（`TERM=dumb`、`SOURCE_DATE_EPOCH=1798265926`（commit `23712d085478751adaca2abc0793af720bd3db80`）、`FORCE_SOURCE_DATE=1`）。Logs は `sources/2026-W49/publication/v2/tex-build-logs/r1/`。Final log は undefined reference/citation、biblatex rerun、overfull/underfull box、missing character warning が zero。`main.pdf` は `%PDF-1.7`、pypdf 17 pages、387,641 bytes。
- Deterministic QA: `quality-regression-bundle-v2.json` は PASS（`IDENTIFIER_PRESERVATION`、`PDF_PREFLIGHT`、`SUBJECT_ENTITY_PROPERTY_BINDING` の3 checks）。PDF preflight は exact PDF/source hashes と 17 pages/387,641 bytes を拘束。Identifier preservation は 33 tokens を `main.tex` で確認。Subject-entity-property binding は 24 cited bindings を確認。
- Semantic/editorial review: 11 checks すべて PASS（`ARCHITECTURE_CONTENT_FIDELITY`、`FINAL_SYNTHESIS_QUALITY`、`POST_TRANSFORM_SEMANTIC_REVALIDATION`、`PUBLICATION_BOUNDARY`、`SOURCE_SPECIFIC_FAIL_CLOSED_NOTES`、`BIBLIOGRAPHY_METADATA`、`WEEKLY_COMMUNITY_MOVEMENT`、`WEEKLY_WHY_THIS_ISSUE`、`WEEKLY_LATE_BREAKING_SINGLE_HOME`、`WEEKLY_WATCHLIST_READER_SEMANTICS`、`WEEKLY_CARRY_OVER_DISPOSITION`）。
- Visual review: 2 checks すべて PASS（`EXACT_PDF_VISUAL_REVIEW`、`WEEKLY_RENDERED_PAGE_REVIEW`）。17 pages 全体の描画・text 抽出・page layout を確認。
- Reader-surface semantic review: 4 checks PASS（`READER_PIPELINE_INDEPENDENCE` を含む）、findings なし。Reader-surface gate: PASSED、blocking/warning findings 0。
- Reader manuscript: 19 must-cover requirements すべて `FULFILLED`、`FINAL_SYNTHESIS` と `WEEKLY_COMMUNITY_MOVEMENT` `FULFILLED`。
- Provenance / stage validation: `survey_publication_v2.validate_candidate` PASS、`status=READY_FOR_PUBLICATION_PREVIEW`; `survey_stage_validation_v2.py` PASS（report SHA-256 `82d4a3cb…`）; `survey_agent_control_v2.py advance-stage` により `RELEASE_CANDIDATE` へ遷移（checkpoint SHA-256 `555eace5…`; `recorded_at=2026-12-26T06:40:24Z`）。Raw provenance は `raw_provenance.py --issue-id 2026-W49 check` で 88/88 PASS。Production State / execution record validators も PASS。

## Known limitations and anomalies

- Evidence status: 29 Evidence Cards（22 `VERIFIED`、7 `PARTIAL`）。7 `PARTIAL` は abstract/README-only 等の検証境界を持つ（MiniMax M4、Anthropic 格子暗号論文、Asynchronous Agentic Poisoning、PickPack、Cogentic README papers、KVSeal、ARC-AGI agents）。Selected された `PARTIAL` 5 件（Anthropic 格子暗号、KVSeal、PickPack、Asynchronous Agentic Poisoning、ARC-AGI agents）を含め、完全論文・実装・独立再現・Lean build は未取得。HOLD/INSPECT の `PARTIAL` は本文主要結論から除外している。
- Authority boundaries: 性能・ベンチマーク・スループット・価格・提供・安全性・臨床・wet-lab・ライセンス・暗号影響の主張は、vendor / project / author / employee / company / academic partner の自己報告が中心であり、取得バイトに独立再現・外部監査・完全な論文/コードはない。各節・closing summary・frontmatter に report subject と検証境界を明記している。
- Post-window catches/updates: primary captures は 2026-12-26（窓後）。Qwen4 model-card の 2026-12-07 付 MTP 更新注記、arXiv 2612.07885v2 の 2026-12-09 更新、MiniMax M4 の Artificial Analysis page の動的値（43 vs DailyX 47）、Cogentic README の 2026-12-02 付 entries（2026-12-26 取得）は W49 時点の確定事実と分離している。
- DailyX boundary: DailyX observation window は 07:00 JST までで、W49 cutoff の 2026-12-05 08:00 JST より 1 時間前に終了する。07:00-08:00 JST の gap は DailyX でカバーされず、2026-12-06 の窓後 corpus も使用していない。DailyX は `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY` であり技術 Evidence authority ではない。
- Pre-window boundary: GigaChat 4 708B-A41B は 2026-11-26 公開で W49 window 開始 `2026-11-27T18:00:00-05:00` より前である。窓内 DailyX 2026-11-30 議論を根拠に explicit chronology boundary 付きの補助文脈としてのみ扱い、W49 の新規リリースと一般化していない。
- Completeness LIMITATION: `profile-completeness-v2.json` は `overall_status=LIMITED`。`weekly:current-relevance=SATISFIED`、`weekly:technical-significance=LIMITATION`、`weekly:carry-over=LIMITATION`、residual limitations 13、closure は `null`。technical-significance と carry-over を `SATISFIED` と捏造していない。
- HTTP failure / fallback: Fujitsu の `global.fujitsu` 公式 URL（英語・日本語）は HTTP 429 / Vercel challenge で、同一公式リリース PDF を Nikkei Press Room 経由で取得した。最初の GlobeNewswire NVIDIA Israel capture は HTTP 403 で、公式 NVIDIA newsroom page を fallback 取得した。Axios direct recheck は HTTP 403 で新規 text なし。いずれも失敗・fallback を run-ledger と Evidence に記録し、bytes を捏造していない。
- HOLD（本文主要結論から除外）: NVIDIA Israel AI factories（200,000+ Blackwell/Rubin GPUs を 2030 年までに Israel へ展開する forward-looking vendor/partner plan、delivered W49 artifact ではない）、NVIDIA Nemotron 4（in-window roadmap で最初の model は early 2027 目標、W49 時点で利用可能な artifact ではない）、Telegram Dictator（macOS Telegram agent の product page が undated、security isolation/permission claims は project-reported で独立 audit なし）。
- INSPECT（本文主要結論から除外）: MiniMax M4（weights closed at launch、Artificial Analysis page は窓後取得で dynamic な score/pricing 値 43 vs DailyX 47）、Cogentic papers recheck（README-only の 2026-12-02 entries、proofs / Lean status / automated-generation attribution は未検証）。
- DROP（negative space として保持）: OpenAI Foundation Frontier for All、Google Labs Pillowfort、December model-release rumors、Weight2Shell unverified claim、Bloomberg OpenAI revenue-metric report、OpenAI/Apple trade-secret countersuit report、および W48 rechecks（Axios unreleased-model safety、NVIDIA Alpamayo、PocketRL、SANA-Video 2.5、Voxtral AA speech leaderboard）。いずれも本論の主要結論に含めていない。
- Anthropic lattice / Lean caveat: 取得確認は abstract、title/contents pages、repository README に限られ、full 283-page proofs と Lean build/comparator は監査・実行していない。捕捉 text 自体が galactic/asymptotic であり deployed ML-KEM/ML-DSA には実用的でないと明記している。README は lattices directory が Palomar 未提出、`formalization.yaml` なし、主要定理は quantum word RAM 向けと記載しており、数学的新規性・証明の正しさは author-reported である。
- Ergo / Qwen4 license and weight audit caveats: Amazon Ergo は独自の Amazon Ergo Open-Weights License（acceptable-use policy 付き、OSI 非承認）で、ベンチマーク・throughput・pricing・availability は Amazon-reported で独立再現・独立 license/weight audit はない。Qwen4-35B-A3B は Apache 2.0 とされるが、parameter counts は補助 n-gram/PLE/MTP を含み約 56B total、benchmark/day-0 主張は vendor/project-reported で独立再現・weight audit はなく、model card には 2026-12-07（cutoff 後）の MTP 更新注記がある。Transformers integration は model quality/benchmark を保証しない。
- MedGemma / CellGemma clinical and wet-lab caveats: Google / academic partner の自己報告で独立臨床検証・wet-lab 再現はない。MedGemma 2 は developer foundation model であり規制された臨床デバイスではなく、exact license details は取得バイトで完全には確認できない。CellGemma の生物学的・臨床的適用性は取得バイトから未検証で、blog は例示であり完全な model card / benchmark audit ではない。
- Multimodal preview / tiered license caveats: Gemini 4 Live の proactive video と custom voice replication は preview/tiered 提供、intelligent eyewear は将来予定。MAI-Transcribe-2.5 は public preview で価格・提供が変更され得り region/plan 詳細は未記載。NVIDIA Nemotron-Labs-Image-30B-A3B は非商用研究/評価 license のみ、VisualCreation harness と VisionCode は未公開で推論例は 4x H100 80GB。Mistral Clipstral は 1.2B と比較表 1.24B が近似値として並立し、性能・efficiency 主張は Mistral-reported。いずれも独立再現・外部監査はない。
- Layout observation: 17 pages は soft target 18 を 1 page 下回るが max 24 以内であり、padding や blank/empty filler を追加していない。Page 12 は Section 5 boundary continuation を含む partial two-column body page、page 17 は references 21-24 を含む。Edition-local frontmatter tightening は前述の通り edition-local に限定し、approved content は変更していない。

## Recommendation

編集・機械検証（TinyTeX QA、deterministic QA、semantic/editorial review、exact-PDF visual review、reader-surface gate、stage validation、raw provenance）はすべて PASS しており、Human が明示的に判断する場合は Publication Preview r1 の承認を推奨できる。ただしこれは editorial recommendation であり、Human decision は `PENDING` のままである。本 dossier 自体も Human approval ではなく、沈黙を承認とみなさない。承認・変更要求・却下、Freeze、Release はいずれも本 phase で記録していない。

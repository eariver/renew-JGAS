# 2026-W46 — Publication Preview r1 dossier

## Reviewed authority

- Issue: `2026-W46`（Weekly; window `[2026-11-06T18:00:00-05:00, 2026-11-13T18:00:00-05:00)`、DailyX 07:00–08:00 JST のカットオフ前 1 時間ギャップおよび 2026-11-15 corpus 不使用を明記）
- Work branch: `weekly/2026-W46-v2-work`
- 起点 `main`: `6d8f64d4d0e48a31107d4de1d6c23501f8498f77`
- Candidate/stage validation 実行時 HEAD: `e06f4a3840e2dc9a853ae11c8521d93d4f71bc7a`
- Production Profile: `sources/2026-W46/production-profile.json` — SHA-256 `5d993ee6815113904ee5a9e1a0d9e7d82a2cde5aa1e68ec5fd01447150528bf8`
- Production State: `sources/2026-W46/production-state.json` — SHA-256 `2f2d4b4a55b137ba2c7eb3f8f46ebf2476a90abc883ea44bc8af1140e69ee3f4`
- Lifecycle: `RELEASE_CANDIDATE`; `architecture_review=approved`; `publication_preview=pending`; `next_action=PUBLICATION_PREVIEW`; `terminal_reason=HUMAN_GATE_REACHED`; `machine_checkpoints.publication_preview=pending`、`freeze=pending`、`release=pending`。`target_gate` は canonical Core の値を保持し手編集していない。
- Architecture approval: `sources/2026-W46/gates/architecture-approval.json` — SHA-256 `7bdfa95404a0248dee1a03288fb8561f18e421b82faf848bfa400c1af1e9f723`（Human 承認 `reviewed_at=2026-12-20T15:05:19Z`、reviewed commit `6d6f8ecaefd2d01fa8b30bd230ae124a69d9921f`）
- Publication Candidate: `sources/2026-W46/publication/v2/publication-candidate-v2.json` — file SHA-256 `4c108fa207625a66b6a303946c28f70453e7710ddcce3a5d15448d7bf9d3f1a7`、`status=READY_FOR_PUBLICATION_PREVIEW`、`candidate_sha256=f79f34bfbb7e9bb2fba33fae79408181dc6c410e33fe00149ff3c23638df7612`、byte_count `1,506`
- Publication source: `surveys/weekly/2026-W46/main.tex` — SHA-256 `8d0fbdaff2c8f4ffc5996f829e84ece7373d0044f5988265d41399302d40296d`、byte_count `61,837`
- Supporting source files: `surveys/weekly/2026-W46/references.bib` — SHA-256 `28ceddf47c186815e5241ccdf2502876118257d63dae740752a3db94b6f68233`; `surveys/weekly/2026-W46/jgaisurvey.sty` — SHA-256 `035645caa06eb77e5416ae7a54bc1fb7b987e0b575a02bd4b512bccb5d683aec`
- Publication PDF: `surveys/weekly/2026-W46/main.pdf` — SHA-256 `bd00dfcd89b037bca2bf4e992107598384d422f26d4029724807260d1ae51c5e`、page_count `15`（pypdf 確認）、byte_count `372,280`
- Reader Manuscript Manifest: `sources/2026-W46/publication/v2/reader-manuscript-v2.json` — SHA-256 `6b550099f70e38b5e9c8f1d8d850c2f4c258842e8c79e60adfc7b3614b47fc6e`、byte_count `13,641`、`manifest_sha256=a671452d07ab8299ceb9ad9ac2b8e84e3013534031199620b83055b4675a18c3`
- Deterministic Quality Regression Bundle: `sources/2026-W46/publication/v2/quality-regression-bundle-v2.json` — SHA-256 `374f10e97d899db41e03f03290a0bc5fba86620a05b0787514cfd5917bae7807`（`bundle_sha256=e10c46a73d58df985a1650078956729ce9cd9aa4e214b901f3e750bcfc316370`、3 checks PASS）。内訳:
  - `sources/2026-W46/publication/v2/quality/subject-entity-property-binding.json` — SHA-256 `07555e5167f2338e592a4443bb88c1e475a66aeede986088e4a0779eddf7e6a1`（24 cited Discovery bindings）
  - `sources/2026-W46/publication/v2/quality/identifier-preservation.json` — SHA-256 `2ffe6b5a3b341ddd2299238c9dc3302cd2a4a803857880b35e5fd30f44c6801a`（25 identifiers verified）
  - `sources/2026-W46/publication/v2/quality/pdf-preflight.json` — SHA-256 `06e2735ad3c63643ae7ef454ab5630f9e890f3050c9f94cf75631121cf0cd6c2`
- Semantic/Editorial Review: `sources/2026-W46/publication/v2/semantic-editorial-review-v2.json` — SHA-256 `2d359fd2fc768b70e280f6a1f2af0b1d574df8fecf057f62c6de41a2b4cf06ac`、`status=PASSED`、11 checks PASS、`review_sha256=cf7af0d1efa0ac03cb2fae5709e234126238637ef747cc281953f2f90fbbd4e5`
- Visual Review: `sources/2026-W46/publication/v2/visual-review-v2.json` — SHA-256 `dd909fc196591da29e7daef25200b87cde6de3938b219c3545fc00fa16cc2062`、`status=PASSED`、2 checks PASS、`review_sha256=e3e5fb76fdaea4c9c988f5e1882bb69f739d0f85d451210b87e136fa0a062411`
- Reader-Surface Gate: `sources/2026-W46/publication/v2/reader-surface-gate-v2.json` — SHA-256 `eba7482bb93d8dea517cc8b5ae35e3f74a02046ebd5405d23f7d73d2eae3ed3b`、`status=PASSED`、findings 0、`gate_sha256=20e89a0bf5c76f9a301a1614b77665df0b06c16a04b82ca88417c48505311109`。Bound reader-surface input `sources/2026-W46/publication/v2/reader-surface-input-v2.json` — SHA-256 `bc40a38060952185a77eec203fb76583d459f35a8dcc6fad123bc602793c0275`; semantic review `sources/2026-W46/publication/v2/reader-surface-semantic-review-v2.json` — SHA-256 `6b1b24dc976f5fd9aa2a9e34d49c181746d07a22ec8e8802376556e06c79e782`（`review_sha256=e473294375bd5673e31027b4bfc38a397800aecdceb60e7c8d5d0655be1622b7`）; derivation receipt `sources/2026-W46/publication/v2/validated-source-manifest.json` — SHA-256 `9dfb50b74d3bdd859f5c42b43468e8e6ba8209e0de4325d0e3b74030487108c7`（`receipt_sha256=56d0cc065b5f2c374687acc1da322463f36b5bc7eda8aafe8cd8606a7db76b8d`）
- Stage validation report: `sources/2026-W46/orchestration/v2/stage-validation/VALIDATED_DRAFT-report.json` — SHA-256 `563dec82537b0e194dffc68bc8654961a1b7d06b38ea955cc6a6b966d8a8ff65`（`from_state=VALIDATED_DRAFT`, `to_state=RELEASE_CANDIDATE`, `status=PASS`, `recorded_at=2026-12-20T15:57:53Z`）
- Stage review record: `sources/2026-W46/orchestration/v2/stage-reviews/VALIDATED_DRAFT-reviews.json` — SHA-256 `7ddaaaf7f52097321df411e7cca6e533e972e4252b999b9b15b5d4ce0f0df861`（`CORE_STAGE_CONTRACT`, `kind=DETERMINISTIC`, `result_path=sources/2026-W46/orchestration/v2/stage-validation/VALIDATED_DRAFT-report.json`）
- Stage Checkpoint: `sources/2026-W46/orchestration/v2/checkpoints/VALIDATED_DRAFT.json` — SHA-256 `2029d19ce911f652c5ee9cdb844a294e6a318beb6126faade585acf85c912d94`（`recorded_at=2026-12-20T15:58:10Z`、`implementation.repository_commit_sha=e06f4a3840e2dc9a853ae11c8521d93d4f71bc7a`）
- Durable review surface: この dossier、Production State、Publication Candidate、PDF、source、reader manuscript、quality bundle、semantic/visual review、reader-surface gate、stage validation/review/checkpoint の exact bytes は、すべて `weekly/2026-W46-v2-work` に push される提示 commit に含まれる。提示 commit SHA は最終 handoff に記録する。要約や再生成物ではなく、この exact commit の bytes を Human が直接レビューする。なお Production State の `next_action=PUBLICATION_PREVIEW` / `terminal_reason=HUMAN_GATE_REACHED` は、Publication Preview の Human 決定待ちを示す。

### Publication dossier

- 6 packages 構成（Architecture 承認順、全 24 selected candidates: 14 `PRIMARY` + 10 `SUPPORTING`）:
  1. `P1-frontier-model-updates` — 「フロンティアモデル更新: Claude・Gemini・Muse」（4 PRIMARY）
  2. `P2-agent-apis-workspaces` — 「エージェントAPIとワークスペース機能」（2 PRIMARY + 2 SUPPORTING）
  3. `P3-open-weight-robotics` — 「オープンウェイトとロボティクス」（2 PRIMARY + 1 SUPPORTING）
  4. `P4-inference-serving-stack` — 「推論・サービング基盤と研究」（1 PRIMARY + 3 SUPPORTING）
  5. `P5-safety-verification` — 「安全性・検証・監査」（3 PRIMARY + 3 SUPPORTING）
  6. `P6-specialized-multimodal` — 「専門領域モデルとマルチモーダル生成」（2 PRIMARY + 1 SUPPORTING）
  - 27 Matrix candidates の処分は `SELECTED=24`、`HOLD=2`、`INSPECT=1`、`REJECT=0`。Screening は `KEEP=20`、`MAYBE=6`、`INSPECT=1`、`DROP=10`; Evidence は 27 records（`VERIFIED=19`、`PARTIAL=8`）; Discovery は 37 records、Raw provenance は 65/65 indexed・missing/unindexed/modified なし。
- End-of-issue closing summary: 本文 6 節の後・参考文献前に `見出し「今週の総括」` を配置し、3 段落で全 6 package を横断する総括、承認済み Profile Synthesis の `current_interpretation`（1,092 文字、TeX 上は `R\&D` の escaping のみ）を第 2 段落に完全保持、実務上の確認項目と窓直前・窓後・abstract-only・DailyX ギャップの留保を第 3 段落に置いた。見出しの位置（`\section{今週の総括}` が `\printbibliography` より前）と 3 段落を exact source/PDF で確認した。
- Page count: 実 PDF は `15 pages`（A4、表紙 1 ページ、前付 2 ページ、2 段本文 3–12 ページ、1 段「今週の総括」13 ページ、参考文献 14–15 ページ）。Architecture の soft target `18` ページ・max `24` ページに対して短いが、全 selected material を収め、空白の水増しページや未使用ページは追加していない。PDF は 2 段本文・見出し・claim-boundary box・参考文献 24 件を含み、pypdf で 15 ページ、`main.log` に undefined reference/citation、biblatex rerun、overfull/underfull box、missing character warning なし。
- 承認レンダリングにあたり、初回レンダリングで見つかった 5 節の見出し 3 行折返しと blue section kicker の重なり、および「今週の総括」4 段落によるほぼ空の 14 ページを、edition-local の layout correction で修正した（draft-result/heading block の見出し短縮と closing summary の 3 段落化、承認済み `current_interpretation` は完全保持）。Core・template・schema・script・config は変更していない。TinyTeX の実 LuaLaTeX/Biber（lualatex → biber → lualatex → lualatex、`SOURCE_DATE_EPOCH` / `FORCE_SOURCE_DATE=1`）でビルドし、build logs は `sources/2026-W46/publication/v2/tex-build-logs/r1/`、`main.log` は `sources/2026-W46/publication/v2/tex-build-logs/r1/main.log` と `surveys/weekly/2026-W46/main.log` に SHA-256 `29e1052f356a540aa07647b0b0b346cb4f23b5a6c26ef65b65c7328a30c30b6f` で保存。
- QA/authority summary: deterministic QA 3 checks PASS、semantic/editorial 11 checks PASS、visual 2 checks PASS、reader-surface gate 0 findings PASS、Raw provenance 65/65 PASS、`survey_stage_validation_v2` PASS（VALIDATED_DRAFT → RELEASE_CANDIDATE）、canonical State validation PASS、`survey_execution_record_v2 validate` PASS。

### Known limitations and anomalies (reader-relevant and provenance)

- Vendor/project/author claims: frontier benchmark・speed・price・safety・quality・research-application の主張はほとんどがベンダー/プロジェクト/著者報告で、キャプチャ済み bytes に独立再現はない。Meta Muse Ember の評価・コスト比較、Anthropic Fable/Mythos のケーススタディ、Google Gemini のベンチマーク・価格・安全性、Runway/Thinking Machines/FlashInfer/Transformers の性能・機能主張を含め、未独立検証の境界を本文と claim-boundary に明記した。
- Abstract-only arXiv 5 件: Ostinato、Evolving Infra、NVFP4-MLA、Prompt Injection Swarms、RL Misalignment Boundaries は arXiv abstract-level の `PARTIAL` 確認で、完全論文・コード・ベースライン・独立再現は未取得。
- Pre-window 境界: DeepMind 1024-bit RSA working papers は PDF 2026-11-05・発表 2026-11-06、METR Anthropic AI R&D acceleration assessment は 2026-11-05 公開、OpenAI/Ligo BioBasicsBench は 2026-11-06T00:00Z 公開（窓開始約 23 時間前）、Inkling 2 Small の初回発表は 2026-11-05（W45）で、W46 の事象は 2026-11-12 の Apache 2.0 重み公開に限定。いずれも DailyX の窓内観測（それぞれ 2026-11-08/09 等）を文脈として使い、窓内の新規一次発表として扱っていない。
- Post-window captured updates / capture timing: 一次キャプチャは 2026-12-20（窓後）に取得。Gemini 4 Hydrogen ページは 2026-11-16 最終更新、Gemini 4 Carbon ページには 2026-11-30 価格変更の後日記載、METR PDF メタデータ作成日は 2026-11-23（ページ公開日は 2026-11-05）、ReA-Bench Atom は 2026-12-14 更新、Ostinato Atom は 2026-11-25 更新。窓後の更新内容を W46 時点の確定事実として扱わない。
- DailyX window gap: DailyX の観測は 2026-11-07 07:00 JST から 2026-11-14 07:00 JST で、W46 cutoff は 2026-11-14 08:00 JST。07:00–08:00 JST の 1 時間は DailyX でカバーされず、2026-11-15 の post-cutoff corpus は使用していない。DailyX は `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY` で技術 Evidence authority に昇格していない。
- HOLD / INSPECT / DROP: `HOLD=2` は Mistral Studio（取得記事が 2026-11-05 で W45 内、W46 文脈は 2026-11-09 の DailyX 再投稿のみ）と ReA-Bench（abstract-only PARTIAL、Atom が窓後 2026-12-14 更新、scoring/data 未確認）。`INSPECT=1` は Fish Audio Live 3（一次 product page に明示的な公開日がなく、窓内発表日は DailyX social observation を超えて UNRESOLVED）。いずれも本論の主要主張へ昇格していない。`DROP=10` は IPO roadshow、vault particle W45 再確認、Claude astronomy dwarf-planet claim、ComfyUI v0.45.0、frontier-AI freeze lawsuit、Mythos AMD-GPU port claim、NVIDIA Huang resignation 報道、OpenAI Q3 revenue 報道、release-rumor roundup、TensorRT-LLM v1.4.0rc3 W45 HOLD 再確認で、negative space として保持し、GPT-6.2 Astra/Sol の 2026-11-17 や qwen4-max の 2026-11-16 など cutoff 後の噂は採用していない。
- Open-weight license/audit boundary: Inkling 2 Small の Apache 2.0 重み公開と Runway Praxis-1 の open weights はプロジェクト報告に基づくもので、Hugging Face model card、重み、コード、ライセンス条件の実物は未ダウンロード・未監査。Transformers v5.23.0 の Jinja sandbox hardening は CVE・severity・影響版・悪用手順の詳細が未開示で、W45 HOLD v5.22.2 は窓前公開のため W46 の新規事象としていない。
- OpenAI Control Room self-report: 実装詳細、35 秒停止上限、安全性ケース/job_id 統合、研究インフラ展開は OpenAI 報告で、独立監査や障害モード試験はキャプチャ済み bytes にない。対象は OpenAI 研究インフラで外部 model-serving stack ではない。
- METR redaction and uncertainty: Anthropic が主要根拠の大半を redact しており、METR 自身が不確実性を高く評価（1.3x–3x も驚かない）、対象は明確なベンチマーク課題と Anthropic 内部データで全 R&D や他ラボを対象としない。PDF メタデータ作成日 2026-11-23 とページの 2026-11-05 公開日の差は留保として記録。
- DeepMind RSA theoretical caveat: 3.5x は 1 ベンチマークの実測再実行、30x/1,600x は暗号規模未実行の理論推定/漸近評価であり、著者自身が 2048-bit 以上の実運用暗号を脅かさないと明記。査読前 working paper で独立暗号解析レビューなし。
- AlphaGenome 2 clinical caveat: 性能・汎化主張は DeepMind の preprint/発表に基づくベンダー報告で、完全 preprint・査読状況・model card は未確認。研究専用で臨床・診断未承認・未検証であり、確信ある予測は一部変異に限られる。
- Seedream 5.5 scope: 品質・100 ラウンド編集安定性・ネイティブ RGBA・テキスト描画・比較主張は ByteDance 報告とデモで未独立再現。グローバル API 価格・地域提供・model card は取得した発表に明確に記載されていない。
- Other caveats: Anthropic 安全性評価論は方法論エッセイ/提言集で独立採用・有効性の実証なし。Claude Meetings/Sheets/Whiteboards/Data・対話型コネクタはプラン・地域・ベータ・コンプライアンス除外が変動。BioBasicsBench は xhigh 設定のみ要約され、タスク設計・採点・ベースラインは OpenAI/Ligo 報告で独立再現なし。FlashInfer v0.7.5rc1 は prerelease として安定版扱いせず v0.7.4 を安定リリースとして扱った。

## Human decision

`APPROVED` — Human が 2026-12-20 に `2026-W46` Publication Preview r1 を承認した（review reference: `chat: Human APPROVED 2026-W46 Publication Preview r1 (OKです、承認します。)`、reviewed_by: `Human`、reviewed_at: `2026-12-20T16:18:55Z`）。exact reviewed commit は `a23b38fd3a1b2846dc3ebe6f0ed3f1903ef29b80`、reviewed PDF SHA-256 は `bd00dfcd89b037bca2bf4e992107598384d422f26d4029724807260d1ae51c5e`（15 pages、372,280 bytes）。canonical Human Gate 記録は `sources/2026-W46/gates/reviews/publication-r1.json`、approval snapshot は `sources/2026-W46/gates/publication-preview-approval.json`（approval_id `publication-preview:2026-W46:55e2fc8e02957fe2ab0b`）。

## Requested changes

なし。Human requested changes は記録されていない。

## Regeneration boundary

該当しない（APPROVED のため）。承認は提示した exact source / PDF bytes に SHA-bind され、後続の Freeze・merge・Release は同一 bytes の deterministic sequence に限られる。

## Shared-Core implication

W46 では共有 Core（`scripts/`、`schemas/`、`config/`、共有 template）の新規編集を行っていない。W44 の shared-Core 修復は本 branch の ancestry に含まれるが、W46 の編纂・Publication Candidate 構築・検証で追加の Core 変更はない。初回レンダリング時のレイアウト修正（見出し短縮と closing summary の 3 段落化）は edition-local の draft/publication artifact のみを変更し、Core/template は変更していない。Shared-Core defect は新規記録なし。

## Recommendation

Publication Candidate は exact-byte review の完了後に承認可能な状態と判断する（編集上の推奨は `APPROVE`）。ただしこれは作業者としての推奨であり、Human の明示的な `Publication Preview` 決定は `PENDING` のままである。Human の明示的承認なしに承認・Freeze・Release を記録しない。

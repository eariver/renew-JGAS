# 2026-W48 — Architecture Review r1 dossier

## Reviewed authority

- Issue: `2026-W48`（Weekly; window `[2026-11-20T18:00:00-05:00, 2026-11-27T18:00:00-05:00)`, America/New_York）
- Work branch: `weekly/2026-W48-v2-work`
- Start-of-run reviewed `main`: `16e1feee8be6ba926021af1ee08984078f8765c6`
- Selection/Architecture 実行時の HEAD: `3a0c45887dcb4c4d3fda036a26ebf614b9bcd99f`
- Production Profile: `sources/2026-W48/production-profile.json` — SHA-256 `1e92c7810b9f03a9de610a88a192a6953ca378e7fbab29bed7db12e9d63838ff`
- Production State: `sources/2026-W48/production-state.json` — SHA-256 `d0d1117cc6ff3b422c10963eacdaf8d577e845433b94201e7c7d901e63576389`
- Lifecycle: `ARCHITECTURE_ESTABLISHED`; `architecture_review=pending`; `publication_preview=pending`; `target_gate=ARCHITECTURE_REVIEW`; `next_action=ARCHITECTURE_REVIEW`; `terminal_reason=HUMAN_GATE_REACHED`; `human_gate_provenance.architecture_review=null`; `human_gate_provenance.publication_preview=null`
- Architecture status: `PROPOSED`（`human_review.reviewed_by/reviewed_at/review_reference` はすべて `null`）
- Gate inputs:
  - `sources/2026-W48/architecture-v2.json` — SHA-256 `35c50ae7f397bd702264fc5dd75dc0b5a0f0948853e992cfd18935ddb862ed17`
  - `sources/2026-W48/architecture-review-summary-v2.json` — SHA-256 `721d488fc8d6d528d2cf072a4f250f450a941e949ab6b33d163bccd078883b8e`
  - `sources/2026-W48/architecture-review-attention-v2.json` — SHA-256 `0688c71afa7f59c2fb3ff0ac69d7b9b8ddb819f3d0e41ab9f6ade173ce8295ce`
- Supporting Selection inputs:
  - `sources/2026-W48/candidate-matrix-v2.json` — SHA-256 `b70b67c1bc92266af57fe54ecf63949e72370cf338106b3419a183952b8d3870`
  - `sources/2026-W48/candidate-selection-v2.json` — SHA-256 `47562f288e3b665e6d5699853a49ee214420fb9efc2b6e7631784e9fd78a98b0`
  - `sources/2026-W48/orchestration/v2/interactive/selection-architecture-input.json` — SHA-256 `f8301eefc0d81ed990446569e02ddcefbab46432ce304757e85aea4f733e7a9e`
  - `sources/2026-W48/orchestration/v2/interactive/selection-architecture-audit.json` — SHA-256 `02f51e070814fb3b2198d16e43db2b18e782076c82744c71d4a23c12f024834e`
- Stage validation reports / checkpoints / reviews:
  - `sources/2026-W48/orchestration/v2/stage-validation/EVIDENCE_REVIEWED-report.json` — SHA-256 `981094e022364cb9d77292e22560ddef436eea0884f0a6f02da4f8c207564b55`（PASS, `from_state=EVIDENCE_REVIEWED`, `to_state=SELECTION_COMPLETE`, recorded_at `2026-12-21T16:43:20Z`, production_state SHA-256 `fb3a3b082a1f84dd5dcbc6a2e6143f647fcc040bf1269b849b76fcb29eeefcdc`）; checkpoint `orchestration/v2/checkpoints/EVIDENCE_REVIEWED.json` — SHA-256 `488d3147dd3bb7fb4918899c7c66f33ba82dbb70490b9c0c03fe54368feab126`; review `orchestration/v2/stage-reviews/EVIDENCE_REVIEWED-reviews.json` — SHA-256 `912c6c6944dca9ade353ae320cdcd02ded80358ca7c03358576599f3a7cd5609`
  - `sources/2026-W48/orchestration/v2/stage-validation/SELECTION_COMPLETE-report.json` — SHA-256 `744006a21bff123c86a2e8834ebb9ab12b693727f205967b3fcb299556501b0b`（PASS, `from_state=SELECTION_COMPLETE`, `to_state=ARCHITECTURE_ESTABLISHED`, recorded_at `2026-12-21T16:43:43Z`, production_state SHA-256 `128b302943bbfe25ab3858dacdc886fc41553ee10c6f7738b3eb9813ada19aaa`）; checkpoint `orchestration/v2/checkpoints/SELECTION_COMPLETE.json` — SHA-256 `344344f28a5c2eeff007f172dde1ba81015adf42a82bf8f2a61a61edae173d1c`; review `orchestration/v2/stage-reviews/SELECTION_COMPLETE-reviews.json` — SHA-256 `c99533e1b323974b085a3797a570ad0b094b5fe06d58144df1bb2af157bb3e3b`
- Durable review surface: 本 dossier、Production State、上記 Gate inputs の exact bytes は、`weekly/2026-W48-v2-work` 上のこれらを含む exact pushed commit に格納される。提示 commit SHA は final handoff に記録する。本 dossier も deterministic readiness も Human approval ではない。

## Human decision

`APPROVED` — Human は 2026-W48 Architecture Review r1 を chat で genuine に承認した（「承認します」）。canonical `scripts/survey_human_gate_v2.py record-architecture-approval` で reviewed commit `fa03ab0f6fd6ee27417611b247ed15ca36ad86f6`（reviewed State SHA-256 `d0d1117cc6ff3b422c10963eacdaf8d577e845433b94201e7c7d901e63576389`、3 Gate inputs は上記 exact hashes）に対し `reviewed_at=2026-12-21T23:04:43Z`、`reviewed_by=Human`、`review_reference=chat: Human APPROVED 2026-W48 Architecture Review r1 (承認します)` として記録した。`gates/architecture-approval.json`（SHA-256 `3a6578ebe048c325617310546ce7bc8b84cf02773b83707c25a71ffdf024d4c8`）、review record `gates/reviews/architecture-r1.json`（SHA-256 `069cc90a25a7d934cc703776d845a274ae7a7f7da5cf8d44b1a4f9a4f0941576`）、approval snapshot `gates/reviews/approvals/architecture-r1.json`（SHA-256 `3a6578ebe048c325617310546ce7bc8b84cf02773b83707c25a71ffdf024d4c8`）、`gates/review-index.json`（SHA-256 `1c9fd54d15e34d1507e42576531b4f6ffe13a5dc1292be9a8ce77a522aa6ad39`）を確認した。State は `lifecycle_state=ARCHITECTURE_ESTABLISHED`、`human_gates.architecture_review=approved`、`human_gates.publication_preview=pending`、`human_gate_provenance.architecture_review` が上記 approval を指し、`human_gate_provenance.publication_preview=null`、`next_action=stage:drafting-synthesis`、`terminal_reason=null` を示す。Publication Preview の承認は記録・推測していない。

## Requested changes

承認時点の `requested_changes` は `null`（変更要求なし）。承認済み Gate inputs の bytes は変更されていない。W44-W47 の Human editorial rules は承認を流用せず、forward-looking な編集制約としてのみ適用する。

## Regeneration boundary

`APPROVED` decision のため regeneration boundary は該当なし（`regeneration_boundary=null`）。選択済みの再生成境界はなく、本 dossier も boundary を選択しない。下流の Drafting/Synthesis は承認済み Architecture の exact bytes に対して進行し、Publication Preview は別個の Human Gate として pending のままである。

## Shared-Core implication

この段階で shared-Core のファイル、schema、config、validator は変更していない。Selection/Architecture は未変更の canonical `scripts/run_selection_architecture_v2_interactive.py`、`scripts/survey_stage_validation_v2.py`、`scripts/survey_agent_control_v2.py` で生成・検証した。新規の Shared-Core defect は観測されていない。DailyX は引き続き `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY` であり、変更は edition-local のみである。

## Research coverage and Discovery completeness

- Discovery registry: `sources/2026-W48/discovery/discovery-v2.jsonl`（SHA-256 `855f47a2a509ff12602172503421bc1bdfaf1a0c8f8baba6f8c5c7ad6c91077e`）の 40 `BASE` records を `sources/2026-W48/discovery/discovery-accepted-v2.json`（SHA-256 `f21390cb521ec5921eb2beb64229ad9dd61f207b313ca2b74479abb20611f825`、record count 40、graph SHA-256 `928fe8b241c92c43507d7aae21fade61333a2681708f3f79859a178c61369e88`）で受理済み。全 40 records が research pass 0 の BASE で、research expansion pass・parent edge は不要だった（obligation link 80、unique obligation 2）。
- Source surfaces exercised:
  - Human-placed DailyX W48 corpus: 7 daily files（`2026-11-22_0700.md` 〜 `2026-11-28_0700.md`）を exact bytes でインポート済み。file-metadata observation periods は `2026-11-21 07:00 JST` 〜 `2026-11-28 07:00 JST`。DailyX provenance は `sources/2026-W48/external/x/dailyx/dailyx-source-provenance-v0.1.json`（SHA-256 `eb0c0526fef2cbad22b46f864a6181fb7781721beb07455758197dcf24d901db`）で `COMPLETE_IMPORT` / `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY`。X intake manifest は `sources/2026-W48/external/x/x-source-intake-v2.json`（SHA-256 `ec787ceba26052e6cb96645e25451a0e9e03f6b938972b37d2e1acc989965682`）で `decision=NOT_REQUIRED`、`runs=[]`、`status=COMPLETE`。別個の Weekly Grok Drive task は要求も捏造もしていない。
  - Non-X collectors（`collectors/source-intake-report.json` で 3 collectors `overall_status=success`）: arXiv API（run `arxiv-api-2026-W48-20261221T162157Z`、6 queries、3,844 unique entries、0 errors）、GitHub Releases（run `github-releases-2026-W48-20261221T162351Z`、7 watched repositories、665 returned releases、4 window matches、0 errors）、official pages（run `official-pages-2026-W48-20261221T162402Z`、22 pages、0 errors）。
  - Primary/official capture run `20261221T162858Z` は 28 URLs を取得し、26 が HTTP 200、2 が HTTP 403（Axios unreleased-model safety article: 5,513 bytes、Business Wire Robbyant press release: 619 bytes）として `run-ledger.json` に exact locator/final URL/status/content-type/bytes/SHA-256 を記録。403 の 2 件は事実 Evidence として使用せず、Axios item は NEEDS_MORE/HOLD とした。Robbyant Evidence は成功した official project page/GitHub README を使用した。
  - Raw provenance: `sources/2026-W48/raw-index.json`（SHA-256 `f9d1f348f8c43bdeeef8bef8a7de4e4c2396f5081c1614eb69ffd7a8fcd21df5`）で 70/70 indexed、`raw_provenance.py --issue-id 2026-W48 check` PASS（missing/unindexed/modified なし）。
- Coverage lanes represented: ループ型Transformerとフロンティア/オープンウェイトモデル（GLM-5.4、Inkling 2 Mini、Transformers v5.24.0）; 推論・サービング基盤とエージェント工学（FlashInfer v0.7.6、Tencent DFly2、Anthropic Messages API Rust移行、Claude Ship）; エージェント安全性・検証・ガバナンス（Siren、Shirudo、zero-trust formal methods、weight-space backdoors、METR、House report）; AI for scienceと形式数学（DeepMind量子アルゴリズム+Lean、GPT-6 intrinsic protein design、Lean Riemann Hypothesis）; Embodied AIとロボティクス（LingBot-Navi、SenseNova-RoboRSI-27B、LingBot-Map 2.0）; arXiv研究文脈; 政策・評価文脈; ネガティブスペース。
- Screening disposition: 40 decisions — `KEEP=22`、`MAYBE=2`、`INSPECT=4`、`DROP=12`（accepted result set `sources/2026-W48/screening/v2/accepted/8a0acc4cc2ae4e72a6a7bc1e472f1de9f3322b5d0b9edcfb899dca0f525ff9ca/screening-accepted.json` SHA-256 `4bc47393f06d94be8dbd389008bbbdeb4a42a63147a910dba183b343129285bc`）。28 の non-DROP units が Evidence task となった。
- Evidence / Views / Materiality / Completeness basis: accepted Evidence は 28 records（`VERIFIED=16`、`PARTIAL=11`、`NEEDS_MORE=1`; `sources/2026-W48/evidence/v2/accepted/2d5083eee29d04cbd1076ebdd12710d6feacea8a21eaded9765112bd698d8a5a/evidence-accepted.json` SHA-256 `487a99c47c6b371e781eff1ed3143de851d87183d3f5250c24b6db3da9875e9c`）。Edition Views は Matrix の 28 candidates で `MATERIAL=12`、`CONTEXT=15`、`HOLD=1`（`.../edition-views-accepted.json` SHA-256 `072e67f0dc27c498276f86586db53514d3c74865dcb381c54e579c783986e3e3`）。Materiality Ledger は 40 rows（`MATERIAL=12`、`CONTEXT=15`、`HOLD=1`、`EXCLUDED=12`; SHA-256 `9330381e37d869ce57a9b23e838bacf138a1d4c604799e0d56426c0508033c5f`）。
- Completeness: `overall_status=LIMITED`（SHA-256 `906d1a3cfda02211af41c2aaa4105f3107e5c806d039c3a479afe95fa77d3360`）、3 obligations: `weekly:current-relevance=SATISFIED`、`weekly:technical-significance=LIMITATION`、`weekly:carry-over=LIMITATION`、12 residual limitations、Weekly closure は `null`。技術的重要性（technical significance）と carry-over を `SATISFIED` と捏造せず、LIMITATION の理由と residual limitations を本 dossier・Architecture Review Summary・package boundaries に保持している。
- Prior-week / carry-over handling:
  - W47 HOLD の Artificial Analysis Coding Agent Index と ComfyUI、W47 INSPECT の Nebius MLPerf Training v6.1 を W48 の DailyX 7 files・collector capture・primary capture で再確認し、新規 W48 signal がなかったため DROP recheck とし、W47 dispositions のまま保持して W48 の結論へ昇格させていない。
  - W47 selected follow-ups は明示的に扱った: FlashInfer v0.7.6（2026-11-25T06:18:25Z）は W47 v0.7.5 の fresh in-window 更新として P2 で採用した。GPT-6.2 Astra/Sol billing-error fix は social-only で official primary announcement がなく、Gemini 4 Neon W48 follow-up は social demo posts のみで新規 primary technical artifact がないため DROP とした。
  - Released W44-W47 artifacts と旧ライン W35-W43 の State/approval は再利用していない。W44-W47 の Human editorial rules は承認を流用せず、forward-looking な編集制約としてのみ適用した。
- Chronology / pre-window boundary: Human editorial rule（窓直前リリースでも窓内の主要議論がある場合は明示的年代境界付きで選択可）を W48 に適用した。W48 で選択した窓前起点項目は次の 4 件で、いずれも package boundaries・assignment rationale/profile_extensions に明示的境界を保持する:
  - Inkling 2 Mini: 初回公開 `2026-11-20`（W48 window 開始 `2026-11-20T18:00:00-05:00` より前）、窓内の DailyX 議論と Transformers v5.24.0（`2026-11-21`）によるネイティブ対応を根拠に P1 PRIMARY として選択。窓前リリースを W48 窓内の新規リリースとして一般化しない境界を付した。
  - Lean Riemann Hypothesis: Lean ライブラリ公開 `2026-11-20`（窓前）、Lean FRO/Mathlib 共同声明 `2026-11-21`（窓内）。窓前公開と窓内声明の境界を明示し、`2026-11-21` 声明を W48 の一次材料として P4 PRIMARY に選択。
  - METR Q4 2026 capability update: `2026-11-20` 公開（窓前）、窓内 DailyX 議論あり。P3 SUPPORTING として chronological boundary 付きで選択。
  - House joint investigative report on PRC open-weight models: `2026-11-20` 公開（窓前）、窓内 DailyX 議論あり。P3 SUPPORTING として chronological boundary 付きで選択。
  - Evidence views の `profile_annotations.window_relation` は上記 4 件を `PRE_WINDOW_RELEVANCE` と記録し、それ以外の selected は `MAIN_EVENT` である。Matrix の日付表示は date-only event の扱いを含むため、Evidence/View の chronology 境界と package boundaries の明示記述を優先して drafting で保持する必要がある。
  - 窓後更新・窓後取得の境界: primary captures は `2026-12-21`（窓後）。GLM-5.4 docs は `dateModified 2026-12-02`、Cogentic README は `2026-12-02` papers も列挙、arXiv 2611.35712 は v2 が `2026-11-30` 更新。これらを W48 時点の確定事実として扱わない境界を各 Evidence/package に保持する。
- DROP negative space（12; Matrix 非 candidate、Attention/Materiality/Screening に保持）:
  - `w48-artificialanalysis-coding-agent-index-recheck` — W47 HOLD recheck。v2.1 methodology/interactive-leaderboard の限界は不変で新規 W48 index update signal なし、W47 HOLD のまま。
  - `w48-bank-of-england-ai-stability` — 一次 report 本文のない secondary/social daily-brief summary、金融政策 negative space。
  - `w48-comfyui-w47-hold-recheck` — W47 HOLD recheck。GitHub collector の W48 窓内 release 0、DailyX 言及なし、W47 HOLD のまま。
  - `w48-december-model-rumor-list` — official confirmation のない rumor/speculation。
  - `w48-gemini-4-neon-w47-followup` — W47 selected Gemini 4 Neon の W48 follow-up は social demo posts のみで新規 primary technical artifact なし、W47 Evidence が authority。
  - `w48-hungerg-unknown-model` — official announcement/primary source のない未確認 social leak/speculation。
  - `w48-nebius-mlperf-w47-inspect-recheck` — W47 INSPECT recheck。refreshed capture は `2026-11-16` のまま、W48 DailyX/collector signal なし、W47 INSPECT のまま。
  - `w48-nvidia-sea-shipment-pause` — NVIDIA/government primary statement のない未確認 secondary/social report。
  - `w48-openai-gpt-6-2-billing-error-fix` — social-only DailyX 議論で captured OpenAI RSS に official announcement なし、product/billing 事項で core technical artifact でない。
  - `w48-openai-openworks` — small-business AI support/stipend program で technical artifact/capability delta なし。
  - `w48-openai-perplexity-intelligence-essay` — progress measures/alignment auditing に関する author essay/forecast で released technical artifact でない。
  - `w48-theo-agent-telemetry` — captured raw telemetry/methodology のない未確認 social report。

## Evidence status and authority-consumption limits

- Evidence は 28 records（`VERIFIED=16`、`PARTIAL=11`、`NEEDS_MORE=1`）、Views/Materiality は Matrix 上 `MATERIAL=12`、`CONTEXT=15`、`HOLD=1`、Ledger は 40 rows（`MATERIAL=12`、`CONTEXT=15`、`HOLD=1`、`EXCLUDED=12`）。Completeness は `LIMITED`（`weekly:current-relevance=SATISFIED`、`weekly:technical-significance=LIMITATION`、`weekly:carry-over=LIMITATION`、12 residual limitations、closure null）。
- 技術的重要性の LIMITATION: 主張は primary facts と vendor/project/author/community/social claims に分離したが、技術的主張の多くはベンダー・プロジェクト・著者・共同体による自己報告で、独立再現・外部監査・完全論文/コードはキャプチャ済みバイトにない。ベンダー/プロジェクト/著者の benchmark・性能・価格・安全性・提供範囲主張は self-reported のままである。
- Carry-over の LIMITATION: W47 HOLD/INSPECT/selected follow-ups を W48 の 7 DailyX files と collector/primary captures で再確認したが、W47 dispositions の一部は W48 で新規 signal がなく DROP として処理した。carry-over の全項目を W48 の新規技術成果として扱っておらず、W47/W48 の evidence authority 境界を保持している。
- 権威消費の分離: 一次資料のキャプチャ済みバイトで確認できた事実は `PRIMARY_FACT` に限定し、ベンダー/プロジェクト/著者/共同体/内部評価/価格/性能/安全/提供範囲主張は `VENDOR_CLAIM` / `PROJECT_CLAIM` / `AUTHOR_CLAIM` として分離した。DailyX の social observation は技術 Evidence authority に昇格せず、`SOCIAL_OBSERVATION` または調査文脈に留めた。キャプチャ済みバイトに独立再現は存在しない。
- Residual limitations（Completeness に記録済み 12 件、要旨）:
  1. DailyX は `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY` であり、social-only claims を技術 Evidence authority として扱っていない。
  2. DailyX の 07:00 JST observation window は W48 cutoff の `2026-11-28 08:00 JST` より 1 時間前に終了し、`07:00-08:00 JST` のギャップは DailyX でカバーされない。`2026-11-29` の post-cutoff corpus は使用していない。
  3. Primary captures は `2026-12-21` に窓後取得。chronology は page/RSS/API/Atom metadata と DailyX observation に基づき、一部に窓後編集/entry を含む（GLM-5.4 docs `dateModified 2026-12-02`、Cogentic README の `2026-12-02` papers、arXiv `2611.35712v2` 更新 `2026-11-30`）。
  4. 2 つの primary URL capture が HTTP 403（Axios unreleased-safety article、Business Wire Robbyant press release）で、`run-ledger.json` に truthfully 記録し、事実 Evidence として使用していない。Axios item は NEEDS_MORE/HOLD。
  5. Vendor/project/author の benchmark・pricing・performance・safety・availability claims は self-reported で、キャプチャ済みバイトに独立再現はない。
  6. arXiv items（2611.28704、2611.28543、2611.35712、2611.38273、2611.37439、2611.37711、2611.37942）は abstract-level のみの verification で、full papers、code、独立再現は未取得。
  7. Lean Riemann Hypothesis の certification は Lean FRO/Mathlib community statement で peer-reviewed mathematical exposition ではなく、17-million-line library と comparator/checker runs を独立実行しておらず、DailyX の Claude-assistance claims は声明に記載がない。
  8. Cogentic の paper proofs・Lean formalization・automated-generation claims は captured README のみで未検証。NVIDIA Alpamayo official page は undated で W48 timing は DailyX social observation にのみ依拠する。
  9. Artificial Analysis speech-to-text capture は dynamic で、DailyX が報じた Mistral Voxtral の multilingual top-40 ranking claim を確立せず、exact rankings は未検証。
  10. Pre-window releases（Inkling 2 Mini `2026-11-20`、House report `2026-11-20`、METR update `2026-11-20`）は explicit chronology boundaries と in-window discussion 付きでのみ扱った。
  11. W47 HOLD/INSPECT rechecks（Artificial Analysis Coding Agent Index、ComfyUI、Nebius MLPerf）は新規 W48 signal がなく W47 dispositions のまま。W47 selected GPT-6.2 billing fix と Gemini 4 Neon demo follow-ups は social-only のため DROP とした。
  12. Negative-space items は昇格させず DROP した（OpenWorks、Perplexity-intelligence essay、GPT-6.2 billing-fix social report、HungerG leak、NVIDIA Southeast Asia shipment report、Bank of England AI stability summary、December model rumors、Theo agent telemetry、Gemini 4 Neon social demos、W47 rechecks）。
- Selected `VERIFIED` 項目でも vendor/project/author/community claims は self-reported のままである。Selected `PARTIAL` 項目（Lean Riemann、arXiv 2611.28704、2611.28543、2611.35712、2611.37439、2611.38273）は abstract-level または community-statement の限界を保持し、各 package の `boundaries` に Matrix row の `remaining_boundaries` を自動 union している。Non-selected `HOLD`/`INSPECT`（6 件）と Screening `DROP`（12 件）は本論の main claims から除外し、各 package の結論へ混入させない。

## Full candidate/disposition map

Matrix candidates 28（Evidence 由来; すべて `candidate-selection-v2.json` でちょうど 1 回ずつ処分）: `SELECTED=22`（`PRIMARY=12`、`SUPPORTING=10`）、`HOLD=3`、`INSPECT=3`、`REJECT=0`。

### Selected candidates by Architecture package

- `P1-frontier-looped-open-weight-models` — 「ループ型Transformerとフロンティア・オープンウェイトモデル」
  - `PRIMARY`: `w48-zai-glm-5-4`（GLM-5.4; MATERIAL/VERIFIED）、`w48-thinkingmachines-inkling-2-mini`（Inkling 2 Mini; MATERIAL/VERIFIED、pre-window 2026-11-20 + in-window Transformers support/DailyX discussion）
  - `SUPPORTING`: `w48-transformers-v5-24-0`（Hugging Face Transformers v5.24.0; CONTEXT/VERIFIED）、`w48-arxiv-2611-35712-looped-transformers-survey`（Looped Transformers: Architecture, Training, and Inference; CONTEXT/PARTIAL、v2 2026-11-30）、`w48-arxiv-2611-38273-looped-transformers-weight-rewriting`（Language Models Can Manufacture and Scale Looped Transformers via Weight Rewriting; CONTEXT/PARTIAL）
- `P2-inference-serving-agentic-engineering` — 「推論・サービング基盤とエージェント工学」
  - `PRIMARY`: `w48-flashinfer-v0-7-6`（FlashInfer v0.7.6; MATERIAL/VERIFIED）、`w48-tencent-dfly2-angelspec`（Tencent Hunyuan AngelSpec / DFly2; MATERIAL/VERIFIED）、`w48-anthropic-messages-rust`（Anthropic Messages API Rust migration; MATERIAL/VERIFIED）
  - `SUPPORTING`: `w48-anthropic-claude-ship`（Claude Ship; CONTEXT/VERIFIED）、`w48-arxiv-2611-37439-parallel-parallel-speculative`（Parallel-Parallel Speculative Decoding; CONTEXT/PARTIAL）
- `P3-agent-safety-verification-governance` — 「エージェント安全性・検証・ガバナンス」
  - `PRIMARY`: `w48-anthropic-siren`（Siren sandbox-escape evaluation; MATERIAL/VERIFIED）、`w48-openai-cisco-shirudo`（Shirudo; MATERIAL/VERIFIED）
  - `SUPPORTING`: `w48-arxiv-2611-28704-zero-trust-formal-methods`（Zero-Trust Formal Methods: AI Agents Build Verified Checkers for Untrusted Solvers; CONTEXT/PARTIAL）、`w48-arxiv-2611-28543-weight-space-backdoors`（Weight-Space Backdoors in Open-Weight LLMs: Cross-Architecture Attacks and Blind Model Forensics; CONTEXT/PARTIAL）、`w48-metr-q4-capability-update`（METR Q4 2026 AI capability update; CONTEXT/VERIFIED、pre-window 2026-11-20）、`w48-us-house-prc-open-weight-report`（House joint investigative report on PRC open-weight models; CONTEXT/VERIFIED、pre-window 2026-11-20）
- `P4-ai-science-formal-math` — 「AI for scienceと形式数学」
  - `PRIMARY`: `w48-deepmind-quantum-algorithms-agents`（Gemini 4 agent teams for quantum algorithm improvement; MATERIAL/VERIFIED）、`w48-openai-gpt-6-protein-design`（GPT-6 intrinsic protein design; MATERIAL/VERIFIED）、`w48-lean-riemann-hypothesis`（Lean verification of the Riemann Hypothesis; MATERIAL/PARTIAL、library release pre-window 2026-11-20 + statement in-window 2026-11-21）
  - `SUPPORTING`: なし
- `P5-embodied-ai-robotics` — 「Embodied AIとロボティクス」
  - `PRIMARY`: `w48-robbyant-lingbot-navi`（LingBot-Navi; MATERIAL/VERIFIED）、`w48-sensetime-roborsi-27b`（SenseNova-RoboRSI-27B; MATERIAL/VERIFIED）
  - `SUPPORTING`: `w48-robbyant-lingbot-map-v2`（LingBot-Map 2.0; CONTEXT/VERIFIED）

### Non-selected Matrix candidates（main claims から除外、`architecture_usage=NONE`）

- `HOLD`: `w48-axios-unreleased-model-safety`（Axios report on OpenAI/Anthropic unreleased-model safety concerns; HOLD/NEEDS_MORE）— primary Axios article は HTTP 403（5,513-byte error body）で、employee count、quotes、claims は未確認、OpenAI/Anthropic primary statement も未取得。NEEDS_MORE/HOLD として unresolved watchlist に置き、W48 main claims から除外する。
- `HOLD`: `w48-arxiv-2611-37711-sana-video-2-5`（SANA-Video 2.5: Scaling Hybrid Linear Attention for Efficient Audio-Video Generation; CONTEXT/PARTIAL）— abstract-level のみの音声動画生成研究で、完全論文・code・video samples は未取得。W48 に他に generative-media Evidence がなく coherent package を作れないため、padding を避けて watchlist HOLD とし本文から除外する。
- `HOLD`: `w48-arxiv-2611-37942-pocketrl`（PocketRL: Training a 7B Language Model with Reinforcement Learning on One RTX 5090; CONTEXT/PARTIAL）— abstract-level の単一論文で memory/cost/quality 主張は著者報告、独立再現なし。低コスト local RLVR 文脈として watchlist HOLD に置き本文から除外する。
- `INSPECT`: `w48-google-research-cogentic-papers`（Cogentic research papers (November 25, 2026 batch); CONTEXT/PARTIAL）— captured README は 6 papers の title list のみで、proofs・Lean formalization・automated-generation claims は未検証。README は W48 外の `2026-12-02` papers も列挙する。inspection 前に選択せず本文から除外する。
- `INSPECT`: `w48-mistral-voxtral-aa-speech`（Voxtral speech-to-text models (Artificial Analysis leaderboard claim); CONTEXT/PARTIAL）— Artificial Analysis page は dynamic で static bytes から per-language top-40 ranking を確認できず、Mistral official X post も未取得。multilingual claim は未検証で、inspection 前に選択せず本文から除外する。
- `INSPECT`: `w48-nvidia-alpamayo-platform`（NVIDIA Alpamayo open VLA platform; CONTEXT/PARTIAL）— captured NVIDIA page は undated で W48 timing は DailyX-observed NVIDIA X post のみに依拠し、benchmark/latency/post-training/repository details も未取得。timing と linked materials の inspection 前に選択せず本文から除外する。

### Screening DROP candidates（12; Matrix 非 candidate、Attention/Materiality に保持）

- `w48-artificialanalysis-coding-agent-index-recheck` — W47 HOLD recheck。v2.1 methodology/interactive-leaderboard の限界は不変、新規 W48 signal なし。
- `w48-bank-of-england-ai-stability` — primary report text のない secondary/social daily-brief summary、金融政策 negative space。
- `w48-comfyui-w47-hold-recheck` — W47 HOLD recheck。GitHub collector の W48 窓内 release 0、DailyX 言及なし。
- `w48-december-model-rumor-list` — official confirmation のない rumor/speculation。
- `w48-gemini-4-neon-w47-followup` — W47 selected Gemini 4 Neon の W48 follow-up は social demo posts のみ、新規 primary technical artifact なし。
- `w48-hungerg-unknown-model` — official announcement/primary source のない未確認 social leak/speculation。
- `w48-nebius-mlperf-w47-inspect-recheck` — W47 INSPECT recheck。refreshed capture は 2026-11-16 のまま、W48 signal なし。
- `w48-nvidia-sea-shipment-pause` — NVIDIA/government primary statement のない未確認 secondary/social report。
- `w48-openai-gpt-6-2-billing-error-fix` — social-only DailyX 議論、official OpenAI RSS announcement なし、product/billing 事項。
- `w48-openai-openworks` — small-business AI support/stipend program で technical artifact/capability delta なし。
- `w48-openai-perplexity-intelligence-essay` — author essay/forecast で released technical artifact でない。
- `w48-theo-agent-telemetry` — raw telemetry/methodology のない未確認 social report。

Architecture Review Attention summary: 37 items（`MATERIALITY:EXCLUDED=12`、`MATERIALITY:HOLD=1`、`SCREENING:DROP=12`、`SCREENING:INSPECT=4`、`SCREENING:MAYBE=2`、`SELECTION:HOLD=3`、`SELECTION:INSPECT=3`）、limit 50、shown_count 37、truncated なし。

## Editorial thesis and package order

Editorial thesis: 2026-W48は、Z.ai GLM-5.4（約750BのLoop Transformer、1M文脈）とThinking Machines Inkling 2 Mini（26.4B total/3.4B activeのループ型MoE、窓前2026-11-20公開・窓内のDailyX議論とTransformers v5.24.0対応）がループ型アーキテクチャの実装・オープンウェイト展開を前景化させた週である。推論・サービング基盤とエージェント工学ではFlashInfer v0.7.6（Rubin向けNVFP4/MXFP8 MoE・batch-invariant拡張）、Tencent Hunyuan AngelSpec/DFly2（疎MoE向けオープンソース投機的デコーディングdrafter）、Anthropic Messages API Rust移行（live-traffic oracleとClaudeエージェントによるparity検証）が、専用ハードウェア対応・投機的デコーディング・エージェント支援大規模移行の三方向を示した。安全性・検証・ガバナンスではAnthropic Sirenのsandbox-escape評価とOpenAI/Cisco Shirudoのguardian-agent eBPF runtimeが運用防御と評価の論点を提示し、zero-trust formal methods・weight-space backdoorsのabstract-level研究、窓前起点のMETR Q4 capability updateと米下院PRCオープンウェイトモデル報告が検証・評価・政策の文脈を補った。AI for scienceと形式数学ではGoogle DeepMindのGemini 4エージェントチームによる量子アルゴリズム改善とLean形式検証、OpenAI GPT-6 intrinsic protein designのwet-lab結果、Lean FRO/Mathlib共同体によるRiemann Hypothesisの17百万行Leanライブラリ検証声明（ライブラリ公開2026-11-20・声明2026-11-21）が、形式検証と科学的発見の境界を問うた。Embodied AIとロボティクスではRobbyant LingBot-Navi、SenseTime SenseNova-RoboRSI-27B、LingBot-Map 2.0がオープンウェイトモデル・重み・データセット公開を進めた。これらはベンダー・プロジェクト・著者・共同体による報告が中心で、独立再現・外部監査・完全論文/コードは限定的である。HOLD/INSPECT項目（Axios未確認安全報道、Cogentic READMEのみの数学論文群、Voxtral順位主張、NVIDIA Alpamayoの日付不明ページ、SANA-Video 2.5とPocketRLのabstract-only論文）やScreening DROPのnegative spaceを本論の主要結論へ入れず、記事末尾には全5パッケージを横断して今週の技術変化と実務・検証への含意をまとめる「今週の総括」を必ず置き、承認済みProfile Synthesisのcurrent_interpretationを用いる。

Package order（`drafting_order` 1–5、unique）:

1. `P1-frontier-looped-open-weight-models` — ループ型Transformerとフロンティア・オープンウェイトモデル
2. `P2-inference-serving-agentic-engineering` — 推論・サービング基盤とエージェント工学
3. `P3-agent-safety-verification-governance` — エージェント安全性・検証・ガバナンス
4. `P4-ai-science-formal-math` — AI for scienceと形式数学
5. `P5-embodied-ai-robotics` — Embodied AIとロボティクス

Closing summary requirement（Architecture の canonical fields）:

- `profile_extensions.weekly_closing_summary`: `{"required": true, "source": "profile_synthesis.current_interpretation"}`
- `publication_extensions.closing_summary`: `{"required": true, "heading": "今週の総括", "placement": "after_body_before_references"}`
- 記事は本文末尾・参考文献前に、全 5 パッケージを通覧し承認済み Profile Synthesis の `current_interpretation` を用いる「今週の総括」を必ず置く。この要件は `editorial_thesis`、`architecture_goals`、`page_plan.notes` に反映済みである。

## Page and section allocation

- Page plan: `target_pages=18`、`max_pages=24`。
- Proposed allocation emphasis: P1 約4ページ、P2 約4ページ、P3 約4ページ、P4 約3ページ、P5 約3ページを目安とし、cover/contents/chronology/references と必須の「今週の総括」を 18ページ target（soft）・24ページ maximum の枠内で配分する。
- Section labels（`publication_extensions.section_label`）: P1「ループ型モデル・フロンティア」; P2「推論・サービング・エージェント工学」; P3「安全性・検証・ガバナンス」; P4「科学・形式数学」; P5「Embodied AI・ロボティクス」。
- 22 selected candidates はすべて 1 パッケージに PRIMARY または SUPPORTING としてちょうど 1 回配置。17 の `must_cover_requirements`（P1 4、P2 4、P3 3、P4 3、P5 3）が5パッケージをカバーし、各 package の `boundaries` は選択 candidate の Matrix `remaining_boundaries` をすべて自動 union 済み（P1:17、P2:13、P3:17、P4:12、P5:12 boundary strings）。

## Materially plausible alternative architectures considered

1. 4パッケージへ統合する案（P1フロンティア+ループとP2推論・エージェント工学を統合し、P3安全・検証、P4科学・形式数学+Embodied AIの形）: モデル/ループ型アーキテクチャの窓前・窓後境界と推論・エージェント工学の検証境界、および科学・形式数学とロボティクスの主張主体/未取得資料境界が圧縮されるため却下。5パッケージにより各領域の Evidence 境界を明確に保つ。
2. 6パッケージ案として P2 を「サービング・投機的デコーディング」と「エージェント工学（Claude Ship・Rust移行）」に分割する案: 後者は PRIMARY 1（Rust移行）+ SUPPORTING 1（Claude Ship）で独立 anchor が薄く、FlashInfer/DFly2/Rust移行はいずれも agentic engineering と serving の交差文脈にあるため却下。P2 内で 3 PRIMARY + 2 SUPPORTING を保つ。
3. 6パッケージ案として P3 を「安全評価・運用防御」と「形式検証・政策」に分割する案: 後者は supporting 4 件のみで primary を持たず、独立 package にするには Evidence が不足し padding になるため却下。Siren/Shirudo を anchor に research/policy を supporting に置く現行構成を選択。
4. 6パッケージ案として SANA-Video 2.5 や PocketRL の単独 package を追加する案: いずれも abstract-only の PARTIAL Evidence 1 件ずつで、独立 package にするには弱く padding になるため却下。両者は HOLD として本文から除外した。
5. Cogentic papers・Mistral Voxtral・NVIDIA Alpamayo・Axios を main claims に含める案、または abstract-only 研究（arXiv 2611.28704、2611.28543、2611.35712、2611.37439、2611.38273）をすべて落とす案: 前者は README-only・dynamic leaderboard・undated timing・HTTP 403 という未検証境界に反し、後者は W48 のループ型アーキテクチャ・形式検証・投機的デコーディング・オープンウェイト security の補助文脈を失うため却下。HOLD/INSPECT は watchlist として保持し、abstract-only は限界付き supporting に留める。
6. Lean Riemann Hypothesis を P3 の安全性・検証 package に置く案、または zero-trust formal methods を P4 の形式数学 package に移す案: Lean Riemann は DeepMind の Lean 検証量子アルゴリズム・GPT-6 protein design と同じ AI-for-science/形式数学の文脈に置く方が主張主体と未取得資料の境界が揃い、zero-trust formal methods は untrusted solver に対する security/verification 文脈のため P3 が適切と判断。現行配置を選択。
7. 単一リード構成（GLM-5.4 または Anthropic Siren を主軸に据える案）: 推論・エージェント工学、形式数学、Embodied AI の Evidence が sidebars に圧縮され、週全体の技術変化のバランスを失うため却下。

## Known limitations and risks

- Completeness は `LIMITED` で、`weekly:technical-significance` と `weekly:carry-over` は `LIMITATION` のままである。技術的主張の大半は vendor/project/author/community 報告で独立再現・外部監査・完全論文/コードがなく、carry-over も W47 dispositions の一部を W48 新規成果へ昇格させず DROP として処理している。この限定を `SATISFIED` と扱わず、drafting でも保持する必要がある。
- ループ型モデル・フロンティア/オープンウェイト固有の境界: GLM-5.4 は正確な公開日時が captured bytes になく、DailyX は 2026-11-23 頃の公開と 2026-11-27 の窓内議論を報じ、docs は 2026-12-02（cutoff 後）に更新。Z.ai の性能・知能水準・スループット・一般コーディング主張は独立ベンチマークなし。Inkling 2 Mini は 2026-11-20 の窓前公開で、窓内 DailyX 議論と Transformers v5.24.0（2026-11-21）対応が窓内接点。Thinking Machines の benchmark/monitorability 主張は未独立再現、full model card/weights 未取得。Transformers 対応は品質保証ではない。arXiv 2611.35712 は v2 が 2026-11-30 更新で窓内は v1、abstract-only。arXiv 2611.38273 も abstract-only。
- 推論・エージェント工学固有の境界: FlashInfer v0.7.6 と DFly2 の機能・性能主張は project-reported で独立 kernel/serving benchmark なし。DFly2 の DailyX にある最大 81% throughput・約 4.2x speedup は captured README になく未検証。Anthropic Rust 移行の CPU 約 70% 削減・median TTFT 約 20% 削減・約 1,800x traffic 成長・検証工数は Anthropic 自己報告で、社内プロセス記述であり外部再現・他サービス適用は未検証。Claude Ship の機能・policy 挙動・security・credit は Anthropic 報告で独立テストなし、policy file 形式・approval safety 評価詳細は未取得。PaPaSpec は abstract-only で H100 single-request 条件・DFlash 比・vLLM concurrent claims は著者報告。
- 安全性・検証・ガバナンス固有の境界: Siren の全 reach-out/misaligned-use 率・緩和効果は Anthropic 報告で released-model safeguards なし、実世界 misuse 推定ではない。Shirudo の Java4Shell 制御テスト・security 保証は OpenAI/Cisco 報告で独立再現なし、技術 walkthrough・repository code・kernel/TPM 要件未取得。METR は task 設計/baselining 依存の METR 報告で完全方法論/task artifacts 未監査、exact time-horizon/doubling-rate figures は full report にあり未抽出。House 報告は press release のみで report PDF 未取得、DailyX の Cursor phased-stop 報道は未確認 social signal、政策勧告は提案で未成立。arXiv 2611.28704・2611.28543 は abstract-only で peer-review 状況不明。
- AI for science・形式数学固有の境界: DeepMind の 11.8x cost・4,338-qubit memory・8x simulation savings は Google 報告で独立再現なし、linked paper・GitHub Lean library/specifications 未取得、形式検証範囲未確認。GPT-6 protein design の wet-lab 結果は OpenAI/Onava 報告で preprint PDF・独立 review 未取得、binding evidence は post-binding function を確立せず、specialized models も配列提供・候補選択を補助、hit rate の独立再現・specialized 手法比較なし。Lean Riemann は community certification statement で peer-reviewed mathematical exposition ではなく、17-million-line library・comparator/checker runs の独立実行なし、DailyX の Claude 支援主張は声明にない、数学的意義は専門家レビュー待ち。
- Embodied AI・ロボティクス固有の境界: LingBot-Navi の architecture/benchmark 結果は Robbyant 報告で独立再現なし、README 結果は 36-episode subset・200 initial exploration steps に限定、Business Wire 403 で未使用、code license 未抽出。SenseNova-RoboRSI-27B の RoboDojo 34.7・実ロボット成功率は SenseTime 報告で独立再現・full technical report なし、license/weight artifact 未確認（DailyX の Apache 2.0 は captured page/README で未確認）、10 trials/task の小標本。LingBot-Map 2.0 は Robbyant 報告で technical report/code 未取得、公開日は DailyX と GitHub/project 材料に依拠し Business Wire 403、license/weights 詳細未抽出。
- 年代・取得境界: DailyX は 07:00 JST observation window が W48 cutoff 08:00 JST より 1 時間早く終了し、07:00-08:00 JST のギャップをカバーしない。`2026-11-29` post-cutoff corpus は未使用。Primary captures は 2026-12-21 に窓後取得で、GLM-5.4 docs（2026-12-02）、Cogentic README（2026-12-02 papers）、arXiv 2611.35712v2（2026-11-30）など窓後更新を含む。Axios・Business Wire は HTTP 403 で、事実 Evidence として未使用。
- HOLD/INSPECT/DROP の扱い: Axios は NEEDS_MORE/HOLD、SANA-Video 2.5 と PocketRL は HOLD、Cogentic・Mistral Voxtral・NVIDIA Alpamayo は INSPECT、Screening DROP 12 件は negative space。これらを main claims に混入させない境界を drafting 時に維持する必要がある。各 package の自動 union 済み Evidence boundaries を落とさないリスクがある。
- まだ Publication PDF / Publication Preview Candidate は構築していない。PDF toolchain・exact-byte preview・reader-facing QA は後段の義務であり、本段階の Architecture は `PROPOSED`、Human `ARCHITECTURE_REVIEW` は `PENDING`、Publication Preview は `pending` のままである。5パッケージ・18ページ target（max 24）は soft plan であり、drafting 時にページ配分と主張密度を調整する必要がある。

## Editorial recommendation

Deterministic readiness は `READY_FOR_ARCHITECTURE_REVIEW`。`EVIDENCE_REVIEWED` と `SELECTION_COMPLETE` の stage validation reports は PASS、Production State は `ARCHITECTURE_ESTABLISHED`（`human_gates.architecture_review=pending`、`human_gates.publication_preview=pending`、`next_action=ARCHITECTURE_REVIEW`、`terminal_reason=HUMAN_GATE_REACHED`）、Architecture は `PROPOSED`（`human_review` 未記入）、closing summary の canonical fields（`profile_extensions.weekly_closing_summary` と `publication_extensions.closing_summary`）を保持している。exact durable reviewed commit は、`weekly/2026-W48-v2-work` 上でこれらの bytes を含む pushed commit であり、提示 SHA は final handoff に記録する。Human はこの exact commit、3つの Gate inputs、本 dossier を確認し、canonical Human Gate tooling で明示的に `ARCHITECTURE_REVIEW` を判断する必要がある。Human decision は `PENDING` であり、承認・変更要求・却下のいずれも推定・捏造していない。Drafting/Synthesis と Publication Preview は開始していない。

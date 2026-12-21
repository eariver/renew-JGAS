# 2026-W47 — Architecture Review r1 dossier

## Reviewed authority

- Issue: `2026-W47`（Weekly; window `[2026-11-13T18:00:00-05:00, 2026-11-20T18:00:00-05:00)`, America/New_York）
- Work branch: `weekly/2026-W47-v2-work`
- Start-of-run reviewed `main`: `bd1b5237b849365c248062595534e2b5d292d7b6`
- Selection/Architecture 実行時の HEAD: `674b1b122882c4a489843a6a5d925e864365324c`
- Production Profile: `sources/2026-W47/production-profile.json` — SHA-256 `5754271d9c456a649a3edcecab664498e086b257e4b157ab58e261db2d606529`
- Production State: `sources/2026-W47/production-state.json` — SHA-256 `febd0284c15a338d4407b5ee82dedbc8a12eb80b9ee2599f77f80ba713fa1b22`
- Lifecycle: `ARCHITECTURE_ESTABLISHED`; `architecture_review=pending`; `publication_preview=pending`; `target_gate=ARCHITECTURE_REVIEW`; `next_action=ARCHITECTURE_REVIEW`; `terminal_reason=HUMAN_GATE_REACHED`
- Gate inputs:
  - `sources/2026-W47/architecture-v2.json` — SHA-256 `156b4f4d8b9e2ad3d65f04e781fc1308fd34bea9f73d55363b924686a2f3a9fd`
  - `sources/2026-W47/architecture-review-summary-v2.json` — SHA-256 `75cf7fe51922c9da589b83470d8b08838ebba5c9b0971c4860abe7db4e6b66d3`
  - `sources/2026-W47/architecture-review-attention-v2.json` — SHA-256 `9f30efcd6c5d0ad0d75259710d87c53bf5c99b2af3c156d181a85d19ca4207b3`
- Supporting Selection inputs:
  - `sources/2026-W47/candidate-matrix-v2.json` — SHA-256 `6e5b8ca2330e58e691347423e88dd3a7a508a831e6bc0da763de6e7ec5d6ebed`
  - `sources/2026-W47/candidate-selection-v2.json` — SHA-256 `3f49c80245b08a5ad2e071483334e5164b8420997010fa3691629641a1a3f57b`
  - `sources/2026-W47/orchestration/v2/interactive/selection-architecture-input.json` — SHA-256 `17904089c5646e8a70b2a3828223f4d6339e673ef7d7d9cf2215c8851f36ac20`
  - `sources/2026-W47/orchestration/v2/interactive/selection-architecture-audit.json` — SHA-256 `84667e53f21abb241765df3034a873796fd1e794537b2ac1940dcb4a9a3fcc4a`
- Stage validation reports / checkpoints / reviews:
  - `sources/2026-W47/orchestration/v2/stage-validation/EVIDENCE_REVIEWED-report.json` — SHA-256 `7f4619eee3b0157ceb533e5893a464df7a60c767cd3297a571dece3b0aaaa5ff`（PASS, `from_state=EVIDENCE_REVIEWED`, `to_state=SELECTION_COMPLETE`）; checkpoint `orchestration/v2/checkpoints/EVIDENCE_REVIEWED.json` — SHA-256 `0a7f7c71de074cdf41f111ab18b20cadb7c4a6d15706dd963872704b4bee7d14`; review `orchestration/v2/stage-reviews/EVIDENCE_REVIEWED-reviews.json` — SHA-256 `e9cb498f079caead00d33f2fc279ca43a8def34c676d5d32cf22fb2116d8f9ef`
  - `sources/2026-W47/orchestration/v2/stage-validation/SELECTION_COMPLETE-report.json` — SHA-256 `8f6be4db7571fea1a7440d829d4033d52196b5abb9209cc167f2f4ad16f98d39`（PASS, `from_state=SELECTION_COMPLETE`, `to_state=ARCHITECTURE_ESTABLISHED`）; checkpoint `orchestration/v2/checkpoints/SELECTION_COMPLETE.json` — SHA-256 `f904580c5051b0fcb58fee09824c453b779a74605769adb7ea88657d3a2c0966`; review `orchestration/v2/stage-reviews/SELECTION_COMPLETE-reviews.json` — SHA-256 `3cb5de832f05df68fc8ede3cca91de313659442253924aafd2f31e160cede1c6`
- Durable review surface: 本 dossier、Production State、上記 Gate inputs の exact bytes は、`weekly/2026-W47-v2-work` 上のこれらを含む exact pushed commit に格納される。提示 commit SHA は final handoff に記録する。本 dossier も deterministic readiness も Human approval ではない。

## Human decision

`APPROVED` — Human は 2026-W47 Architecture Review r1 を chat で genuine に承認した（「承認します、続行してください。」）。canonical `scripts/survey_human_gate_v2.py record-architecture-approval` で reviewed commit `fe09be0047f136320f3bf917663923fcdab08f0e`（reviewed State SHA-256 `febd0284c15a338d4407b5ee82dedbc8a12eb80b9ee2599f77f80ba713fa1b22`、3 Gate inputs は上記 exact hashes）に対し `reviewed_at=2026-12-21T14:04:09Z`、`reviewed_by=Human`、`review_reference=chat: Human APPROVED 2026-W47 Architecture Review r1 (承認します、続行してください。)` として記録した。`gates/architecture-approval.json`（SHA-256 `34fba936487e40b7d4db78e6fa83bcb0507c45892de43b541ca868b408653716`）、review record `gates/reviews/architecture-r1.json`（SHA-256 `3a8b8edfe39d62e759da7f63728fced34316fb8f050f3f4a3fc23997377396e3`）、approval snapshot `gates/reviews/approvals/architecture-r1.json`（SHA-256 `34fba936487e40b7d4db78e6fa83bcb0507c45892de43b541ca868b408653716`）、`gates/review-index.json`（SHA-256 `ccf49ec1ff710fa487a2442a09c4835dde045b924296b7f465cc8f1e9cbce68e`）を確認した。State は `lifecycle_state=ARCHITECTURE_ESTABLISHED`、`human_gates.architecture_review=approved`、`human_gates.publication_preview=pending`、`human_gate_provenance.architecture_review` が上記 approval を指し、`human_gate_provenance.publication_preview=null`、`next_action=stage:drafting-synthesis`、`terminal_reason=null` を示す。Publication Preview の承認は記録・推測していない。

## Requested changes

承認時点の `requested_changes` は `null`（変更要求なし）。承認済み Gate inputs の bytes は変更されていない。W44-W46 の Human editorial rules は承認を流用せず、forward-looking な編集制約としてのみ適用する。

## Regeneration boundary

`APPROVED` decision のため regeneration boundary は該当なし（`regeneration_boundary=null`）。選択済みの再生成境界はなく、本 dossier も boundary を選択しない。下流の Drafting/Synthesis は承認済み Architecture の exact bytes に対して進行し、Publication Preview は別個の Human Gate として pending のままである。

## Shared-Core implication

この段階で shared-Core のファイル、schema、config、validator は変更していない。Selection/Architecture は未変更の canonical `scripts/run_selection_architecture_v2_interactive.py`、`scripts/survey_stage_validation_v2.py`、`scripts/survey_agent_control_v2.py` で生成・検証した。新規の Shared-Core defect は観測されていない。DailyX は引き続き `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY` であり、変更は edition-local のみである。

## Research coverage and Discovery completeness

- Discovery registry: `sources/2026-W47/discovery/discovery-v2.jsonl` の 40 `BASE` records を `sources/2026-W47/discovery/discovery-accepted-v2.json`（SHA-256 `a4afca8a273fc5e1d70019ba92b7ad6a352db6425a54aa7cfbc49ba0674f2132`、record count 40、graph SHA-256 `7d31f32b93bd7a9b6c24bbedb76680b50f7b8692127f35b4e0ec217c96dbccdd`）で受理済み。全 40 records が research pass 0 の BASE で、research expansion pass・parent edge は不要だった（obligation link 80、unique obligation 2）。
- Source surfaces exercised:
  - Human-placed DailyX W47 corpus: 7 daily files（`2026-11-15_0700.md` 〜 `2026-11-21_0700.md`）を exact bytes でインポート済み。file-metadata observation windows は `2026-11-14 07:00 JST` 〜 `2026-11-21 07:00 JST`。DailyX provenance は `sources/2026-W47/external/x/dailyx/dailyx-source-provenance-v0.1.json` で `COMPLETE_IMPORT` / `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY`。X intake manifest は `external/x/x-source-intake-v2.json` で `decision=NOT_REQUIRED`、`runs=[]`、`status=COMPLETE`。別個の Weekly Grok Drive task は要求も捏造もしていない。
  - Non-X collectors（すべて `success`）: arXiv API（6 queries、3,422 unique entries、0 errors）、GitHub Releases（7 watched repositories、665 returned releases、9 window matches、0 errors）、official pages（22 pages、0 errors）。一次/公式キャプチャ run `20261221T000728Z` は 29 real primary/official pages を 0 errors で取得し `run-ledger.json` に exact URL/status/content-type/bytes/SHA-256 を記録。Raw provenance は `sources/2026-W47/raw-index.json` で 71/71 indexed、check PASS（missing/unindexed/modified なし）。post-cutoff の DeepMind Mass Spec page（2026-11-25）は raw capture に保持したが Discovery/Evidence に未使用。
- Coverage lanes represented: フロンティアモデル更新（OpenAI、Google、Alibaba、Microsoft）; 推論・サービング基盤とオープンウェイトアクセス; エージェント安全性・検証・ガバナンス; 産業応用とエンタープライズAI（チップ設計、科学ベンチマーク、企業プラットフォーム、開発運用、学術アクセス）; ワールドモデルと生成メディア; arXiv 研究文脈; ネガティブスペース。
- Screening disposition: 40 decisions — `KEEP=18`、`MAYBE=10`、`INSPECT=1`、`DROP=11`。29 の non-DROP units が Evidence task となった。
- Evidence / Views / Materiality / Completeness basis: accepted Evidence は 29 records（`VERIFIED=22`、`PARTIAL=7`）。Edition Views は Matrix の 29 candidates で `MATERIAL=13`、`CONTEXT=16`。Materiality Ledger は 40 rows（`MATERIAL=13`、`CONTEXT=16`、`EXCLUDED=11`）。Completeness は `overall_status=LIMITED`、3 obligations（`weekly:current-relevance`、`weekly:technical-significance`、`weekly:carry-over`）がすべて `SATISFIED`、9 residual limitations、Weekly closure は null。
- Prior-week / carry-over handling:
  - W46 HOLD の Mistral Studio は fresh W47 capture でも primary date が 2026-11-05 のままで、W47 DailyX/collector に新規 signal なし（DROP recheck）。W46 HOLD の ReA-Bench は W47 DailyX および W47 arXiv Atom に新規 signal なし（DROP recheck）。W46 INSPECT の Fish Audio Live 3 は 7つの W47 DailyX files にも W47 collector capture にも新規 signal なし（DROP recheck）。これらは W46 の disposition のまま保持し、W47 の結論へ昇格させない。
  - W46 selected follow-ups は明示的に扱った: Gemini 4 Neon（2026-11-18）と FlashInfer v0.7.5（2026-11-18T23:03:58Z）は W47 の fresh in-window 更新として採用候補に置いた。Runway Praxis-1 は fresh W47 capture でも 2026-11-11 のままで W47 の新規 official announcement がなく（DROP recheck）、Claude Fable 5.2 は W47 では social benchmark/price 議論のみで新しい一次発表がなく（DROP recheck）。
  - Released W44-W46 artifacts と旧ライン W35-W43 の State/approval は再利用していない。
- Chronology / pre-window boundary: W47 の selected 項目はいずれも `window_relation=MAIN_EVENT` かつ W47 window 内の一次資料/Atom/RSS release metadata を持つ。Human editorial rule（窓直前リリースでも窓内の主要議論がある場合は明示的年代境界付きで選択可）は forward-looking に確認したが、W47 では窓直前リリースを selected 扱いにする必要はなく、該当項目を窓内確定事実として一般化していない。窓前・窓後境界は各 package の boundaries に保持する（例: Gemini 4 Neon page updated 2026-11-23、FastFrames Atom updated 2026-11-26、Model Studio later dates、Liquid AI d1 page date 2026-10-07 は DROP）。
- DROP negative space（11; Matrix 非 candidate、Attention/Materiality/Screening に保持）: `w47-anthropic-ipo`（IPO pricing/closing の business/financing、技術 delta なし）、`w47-claude-fable-5-2-w46-followup`（W46 selected の社会的 benchmark/price 議論のみ、新規一次発表なし）、`w47-glm-5-5-rumor`（Zhipu/Z.AI 一次発表のない未確認 rumor）、`w47-liquid-ai-d1`（primary blog が 2026-10-07 で W47 新規リリースなし）、`w47-nvidia-huang-speculation`（NVIDIA 一次 statement のない social speculation）、`w47-nvidia-q3-earnings-china`（一次 NVIDIA IR/regulatory source のない secondary business/export 報道）、`w47-openai-gpt-rosalind-drug-lead`（一次 report のない social-only drug-lead 主張）、`w47-runway-praxis-1-w46-followup`（primary page が 2026-11-11 のまま、新規 W47 official announcement なし）、`w47-w46-hold-mistral-studio-recheck`（W46 HOLD 再確認、新規 signal なし）、`w47-w46-hold-rea-bench-recheck`（W46 HOLD 再確認、新規 signal なし）、`w47-w46-inspect-fish-audio-live-3-recheck`（W46 INSPECT 再確認、新規 signal なし）。

## Evidence status and authority-consumption limits

- Evidence は 29 records（`VERIFIED=22`、`PARTIAL=7`）、Views/Materiality は Matrix 上 `MATERIAL=13`、`CONTEXT=16`、Completeness は `LIMITED`（3 obligations SATISFIED、9 residual limitations、closure null）。
- Claim authority separation: 一次資料のキャプチャ済みバイトで確認できた事実は `PRIMARY_FACT` に限定し、ベンダー/プロジェクト/著者/内部評価/価格/性能/安全/提供範囲主張は `VENDOR_CLAIM` / `PROJECT_CLAIM` / `AUTHOR_CLAIM` として分離した。DailyX の social observation は技術 Evidence authority に昇格せず、`SOCIAL_OBSERVATION` または調査文脈としての利用に留めた。キャプチャ済みバイトに独立再現は存在しない。
- Residual limitations（Completeness に記録済み 9 件）:
  1. DailyX は `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY` であり、social-only claims を技術 Evidence authority として扱っていない。
  2. DailyX の 07:00 JST observation window は W47 cutoff の 08:00 JST より 1 時間前に終了し、07:00-08:00 JST のギャップは DailyX でカバーされない。2026-11-22 の post-cutoff corpus は使用していない。
  3. Vendor/project/author のベンチマーク、価格、安全性、性能、提供範囲主張は self-reported で、キャプチャ済みバイトに独立再現はない。
  4. 一次キャプチャは窓後（2026-12-21）に取得しており、公開日はページ metadata、PDF/RSS/API timestamp、arXiv Atom、DailyX observation に基づく。一部ページは後続更新を含む（Gemini 4 Neon last updated 2026-11-23、FastFrames Atom updated 2026-11-26、Alibaba Model Studio lifecycle の後の日付、Cohere/Microsoft pages の後日編集可能性）。
  5. arXiv items（Latent Lattice、FastFrames、Tether、NariQ、PIPETTE）は abstract-level のみの verification で、完全論文、code、独立再現はキャプチャされていない。FastFrames v2 と DailyX の Apple 帰属はキャプチャ済み著者 metadata で確認されていない。
  6. W46 HOLD の Mistral Studio/ReA-Bench と W46 INSPECT の Fish Audio Live 3 は W47 の新規 signal がなく W46 disposition のまま。W46 selected の Runway Praxis-1 と Claude Fable 5.2 も W47 の新規 primary release はなかった。
  7. Artificial Analysis Coding Agent Index v2.1 capture は methodology/composition を確認できるが interactive leaderboard であり、DailyX が主張した exact model rankings は static bytes から独立抽出していない。
  8. Vendor-submitted/vendor-reported evidence（Nebius MLPerf は MLCommons records 未取得、Hitachi PoHD は prototype のみ、Cohere Video Intelligence は design-partner stage、OpenAI 内部評価/process claims）は独立監査されていない。
  9. Negative-space items（Anthropic IPO financing、social-only NVIDIA Jensen Huang speculation と Q3 earnings/China reports、social-only GPT-Rosalind drug-lead claim、GLM-5.5 rumor、pre-window Liquid AI d1、W46 follow-up social-only Claude Fable benchmark discussion と Runway Praxis-1 mention）は DROP された。
- Selected `VERIFIED` 項目でも vendor/project/author claim は self-reported のままである。Selected `PARTIAL` 項目（Latent Lattice、FastFrames、Tether、NariQ、PIPETTE）は abstract-level の限界を保持し、各 package の `boundaries` に Matrix row の `remaining_boundaries` を自動 union している。Non-selected `HOLD`/`INSPECT` と Screening `DROP` は本論の main claims から除外し、各 package の結論へ混入させない。

## Full candidate/disposition map

Matrix candidates 29（Evidence 由来; すべて `candidate-selection-v2.json` でちょうど1回ずつ処分）: `SELECTED=26`（`PRIMARY=13`、`SUPPORTING=13`）、`HOLD=2`、`INSPECT=1`、`REJECT=0`。

### Selected candidates by Architecture package

- `P1-frontier-model-updates` — 「フロンティアモデル更新: GPT-6.2・Gemini・Qwen4・MAI」
  - `PRIMARY`: `w47-openai-gpt-6-2-astra-sol`（GPT-6.2 Astra and GPT-6.2 Sol; MATERIAL/VERIFIED）、`w47-google-gemini-4-neon`（Gemini 4 Neon; MATERIAL/VERIFIED）、`w47-alibaba-qwen4-max`（Qwen4-Max; MATERIAL/VERIFIED）、`w47-microsoft-mai-ignite-models`（Microsoft MAI Code 2 / MAI Code 2 Flash and Ignite MAI model family; MATERIAL/VERIFIED）
  - `SUPPORTING`: `w47-arxiv-2611-21608-latent-lattice`（Latent Lattice Language Models; CONTEXT/PARTIAL）
- `P2-inference-serving-infrastructure` — 「推論・サービング基盤とオープンウェイトアクセス」
  - `PRIMARY`: `w47-vllm-v0-34-0`（vLLM v0.34.0; MATERIAL/VERIFIED）、`w47-tensorrt-llm-v1-3-0`（NVIDIA TensorRT-LLM v1.3.0 and v1.4.0rc4; MATERIAL/VERIFIED）、`w47-flashinfer-v0-7-5`（FlashInfer v0.7.5; MATERIAL/VERIFIED）、`w47-huggingface-openrouter`（Hugging Face Inference Providers powered by OpenRouter; MATERIAL/VERIFIED）
  - `SUPPORTING`: `w47-arxiv-2611-26157-nariq`（NariQ: Sub-3-Bit Quantization for Long-Horizon Agentic Tasks; CONTEXT/PARTIAL）
- `P3-agent-safety-verification` — 「エージェント安全性・検証・ガバナンス」
  - `PRIMARY`: `w47-openai-adversarial-distillation`（OpenAI adversarial-distillation defenses; MATERIAL/VERIFIED）、`w47-openai-embedded-assessments`（OpenAI first phase of embedded assessments; MATERIAL/VERIFIED）、`w47-openai-research-acceleration-jagged-frontier`（OpenAI Research acceleration: The jagged frontier; MATERIAL/VERIFIED）
  - `SUPPORTING`: `w47-openai-managing-frontier-ai-risk`（OpenAI Managing frontier AI risk; CONTEXT/VERIFIED）、`w47-openai-codex-sandbox`（Codex sandbox; CONTEXT/VERIFIED）、`w47-hitachi-pohd`（Hitachi Proof of Human Delegation (PoHD); CONTEXT/VERIFIED）、`w47-arxiv-2611-25599-tether`（Tether: Verified Stateful Policy Engine for System-Level Monitoring of Agents; CONTEXT/PARTIAL）、`w47-arxiv-2611-24362-pipette`（PIPETTE: Prompt Injection Purple-Teaming for Robust LLM Agents; CONTEXT/PARTIAL）
- `P4-science-engineering-enterprise` — 「産業応用とエンタープライズAI: チップ設計・科学・開発運用」
  - `PRIMARY`: `w47-openai-chip-design`（OpenAI model-assisted chip design; MATERIAL/VERIFIED）
  - `SUPPORTING`: `w47-openai-medchembench`（MedChemBench; CONTEXT/VERIFIED）、`w47-microsoft-ignite-azure-iq`（Microsoft Ignite 2026 Azure platform and Microsoft IQ; CONTEXT/VERIFIED）、`w47-openai-performance-factory`（OpenAI Performance Factory; CONTEXT/VERIFIED）、`w47-openai-academic-researchers`（ChatGPT for Academic Researchers expansion; CONTEXT/VERIFIED）
- `P5-world-models-generative-media` — 「ワールドモデルと生成メディア」
  - `PRIMARY`: `w47-google-genie-4`（Genie 4; MATERIAL/VERIFIED）
  - `SUPPORTING`: `w47-arxiv-2611-23226-fastframes`（FastFrames: Video Generation at Interactive Latency; CONTEXT/PARTIAL）、`w47-cohere-video-intelligence`（Cohere Video Intelligence in Compass; CONTEXT/VERIFIED）

### Non-selected Matrix candidates（main claims から除外、`architecture_usage=NONE`）

- `HOLD`: `w47-artificialanalysis-coding-agent-index`（Artificial Analysis Coding Agent Index v2.1; CONTEXT/PARTIAL）— キャプチャページは v2.1 の構成（FrontierCode-AA 2.0、Terminal-Bench 4.1、SWE-Atlas-QnA-AA）を確認できるが interactive leaderboard であり、DailyX が主張した exact rankings/58-point tie は static bytes から独立抽出していない。dynamic scores のため watchlist context として保持し、W47 selected claim にしない。
- `HOLD`: `w47-comfyui-v0-46-0`（ComfyUI v0.46.0; CONTEXT/VERIFIED）— partner node・workflow template・fix が中心の routine application release で、core architecture change や benchmark を含まない。tooling watchlist context として保持し、padding を避けて W47 selected claim にしない。
- `INSPECT`: `w47-nebius-mlperf-training-v6-1`（Nebius MLPerf Training v6.1 results on NVIDIA Vera Rubin; CONTEXT/PARTIAL）— Nebius が Vera Rubin/GB300 上の vendor-submitted MLPerf Training v6.1 数値を報告しているが、underlying MLCommons submission/audit records は未取得で比較は baseline/scale 依存。選択前に MLCommons records を inspection する必要があり、W47 main claims から除外する。

### Screening DROP candidates（11; Matrix 非 candidate、Attention/Materiality に保持）

- `w47-anthropic-ipo` — IPO pricing/closing の business/financing event で技術 artifact/delta なし。
- `w47-claude-fable-5-2-w46-followup` — W46 selected の社会的 benchmark/price 議論のみで、captured Anthropic news index に新規 W47 primary announcement なし。
- `w47-glm-5-5-rumor` — Zhipu/Z.AI 一次発表のない未確認 social release rumor。
- `w47-liquid-ai-d1` — primary blog が 2026-10-07（窓前）で W47 の新規 primary release なし。
- `w47-nvidia-huang-speculation` — primary NVIDIA statement のない未確認 social speculation。
- `w47-nvidia-q3-earnings-china` — primary NVIDIA IR/regulatory source のない secondary business/export-policy report。
- `w47-openai-gpt-rosalind-drug-lead` — OpenAI post の social-only claim で一次 report/quoted source なし。
- `w47-runway-praxis-1-w46-followup` — W46 selected Runway Praxis-1。fresh W47 capture は 2026-11-11 のままで新規 official announcement なし。
- `w47-w46-hold-mistral-studio-recheck` — W46 HOLD の再確認。fresh W47 page は 2026-11-05 のままで新規 signal なし。
- `w47-w46-hold-rea-bench-recheck` — W46 HOLD の再確認。W47 DailyX/arXiv Atom に新規 signal なし。
- `w47-w46-inspect-fish-audio-live-3-recheck` — W46 INSPECT の再確認。7つの DailyX files にも W47 collector capture にも新規 primary update なし。

Architecture Review Attention summary: 36 items（`MATERIALITY:EXCLUDED=11`、`SCREENING:DROP=11`、`SCREENING:MAYBE=10`、`SCREENING:INSPECT=1`、`SELECTION:HOLD=2`、`SELECTION:INSPECT=1`）、limit 50、truncated なし。

## Editorial thesis and package order

Editorial thesis: 2026-W47は、OpenAI GPT-6.2 Astra/Sol、Google Gemini 4 Neon、Alibaba Qwen4-Max、Microsoft MAI Code 2/Flash・Ignite MAIモデル群が同じ週にフロンティア・効率・企業コーディングのモデル更新を重ねた週である。推論・サービング基盤ではvLLM v0.34.0、TensorRT-LLM v1.3.0（Rubinプレビュー）とv1.4.0rc4、FlashInfer v0.7.5が更新され、Hugging Face Inference ProvidersのOpenRouterルーティング切替がオープンウェイトモデルのアクセス経路を変えた。安全性・検証ではOpenAIのadversarial distillation対策、Apollo Research・METR・Transluce・Goodfireとのembedded assessments開始、research accelerationに関する内部指標が、エージェントの能力拡張と監査・評価・外部検証の不確実性を同時に前景化した。産業応用ではOpenAIのチップ設計支援（AMD協力・EDA検証を含むベンダー報告）、MedChemBench、Microsoft IgniteのAzure/Microsoft IQ、Performance Factory、学術研究者向けアクセス拡大が、科学・エンジニアリング・企業実務での適用文脈を補った。ワールドモデルと生成メディアではGoogle Genie 4のProject Genie展開とGemini API GA、FastFramesの対話レイテンシ動画拡散モデル研究、Cohere Video Intelligenceの設計パートナー募集が、リアルタイム生成と動画検索の論点を提示した。これらはいずれもベンダー・プロジェクト・著者による報告やプレプリント要旨が中心で、独立再現・外部監査・リンク先のカード類は限定的である。HOLD/INSPECT項目や未検証のsocial claimを本論の主要結論へ昇格させず、記事末尾には全5パッケージを横断して今週の技術変化と実務への含意をまとめる「今週の総括」を必ず置く。

Package order（`drafting_order` 1–5、unique）:

1. `P1-frontier-model-updates` — フロンティアモデル更新: GPT-6.2・Gemini・Qwen4・MAI
2. `P2-inference-serving-infrastructure` — 推論・サービング基盤とオープンウェイトアクセス
3. `P3-agent-safety-verification` — エージェント安全性・検証・ガバナンス
4. `P4-science-engineering-enterprise` — 産業応用とエンタープライズAI: チップ設計・科学・開発運用
5. `P5-world-models-generative-media` — ワールドモデルと生成メディア

Closing summary requirement（Architecture の canonical fields）:

- `profile_extensions.weekly_closing_summary`: `{"required": true, "source": "profile_synthesis.current_interpretation"}`
- `publication_extensions.closing_summary`: `{"required": true, "heading": "今週の総括", "placement": "after_body_before_references"}`
- 記事は本文末尾・参考文献前に、全5パッケージを通覧し承認済み Profile Synthesis の `current_interpretation` を用いる「今週の総括」を必ず置く。この要件は `editorial_thesis`、`architecture_goals`、`page_plan.notes` に反映済みである。

## Page and section allocation

- Page plan: `target_pages=18`、`max_pages=24`。
- Proposed allocation emphasis: P1 約4ページ、P2 約4ページ、P3 約4ページ、P4 約3ページ、P5 約2ページを目安とし、cover/contents/chronology/references と必須の「今週の総括」を 18ページ target（soft）・24ページ maximum の枠内で配分する。
- Section labels（`publication_extensions.section_label`）: P1「フロンティアモデル更新」; P2「推論・サービング基盤」; P3「安全性・検証・ガバナンス」; P4「産業応用・エンタープライズ」; P5「ワールドモデル・生成メディア」。
- 26 selected candidates はすべて1パッケージに PRIMARY または SUPPORTING としてちょうど1回配置。15 の `must_cover_requirements`（各 package 3ずつ）が5パッケージをカバーし、各 package の `boundaries` は選択 candidate の Matrix `remaining_boundaries` をすべて自動 union 済み（P1:19、P2:19、P3:28、P4:18、P5:13 boundary strings）。

## Materially plausible alternative architectures considered

1. 4パッケージへ統合する案（フロンティアモデル＋推論・アクセス、安全性、産業応用＋ワールドモデル・メディアの形）: モデル更新と推論サービング/ルーティングの Evidence 境界、および産業応用とインタラクティブ生成の年代・検証境界が圧縮されるため却下。5パッケージによりフロンティア、推論・アクセス、安全性、産業応用、ワールドモデル・メディアの境界を明確に保つ。
2. 6パッケージ案として P3 の安全開示・評価ガバナンスとエージェント攻撃・sandbox 防御を分割する案: 片方は3 primary、もう片方は5 supporting となり、後者は単独 anchor を持たない薄い構成になるため却下。OpenAI の safety/evaluation/governance 開示を一つの文脈に保ち、学術 research とプロトタイプを supporting に置く。
3. 7パッケージ案として ComfyUI v0.46.0 の image/video tooling package、または Nebius MLPerf の training-hardware package を追加する案: ComfyUI は routine app release、Nebius は MLCommons records 未取得の vendor-submitted 数値で、独立した package にするには evidence が不足し padding になるため却下。両者は HOLD/INSPECT として本文から除外した。
4. HOLD/INSPECT 項目（Artificial Analysis Coding Agent Index、ComfyUI、Nebius MLPerf）を main claims に昇格する案、または abstract-level 研究（Latent Lattice、FastFrames、Tether、NariQ、PIPETTE）をすべて落とす案: 前者は exact rankings 未抽出・routine release・MLCommons records 未取得という限界に反し、後者はモデルアーキテクチャ、量子化、エージェント防御、動画生成の補助文脈を失うため却下。HOLD/INSPECT は watchlist として保持し、abstract-level は限界付き supporting に留める。
5. Genie 4 を P1 フロンティアモデル更新に統合する案、または Latent Lattice を P2 推論基盤へ移す案: Genie 4 はリアルタイム世界生成・API提供・動画/音声メディアの文脈で P1 のモデル比較とは検証境界が異なり、Latent Lattice は serving 研究ではなくモデルアーキテクチャ研究のため、現行配置を選択。
6. 単一リード構成（OpenAI GPT-6.2 Astra/Sol または OpenAI safety 開示群を主軸に据える案）: 推論・オープンウェイトアクセス、安全性、産業応用、ワールドモデル・メディアの Evidence が sidebars に圧縮され、週全体の技術変化のバランスを失うため却下。

## Known limitations and risks

- フロンティアモデル、フレームワーク、研究の capability/performance/pricing/safety/availability 主張はほぼすべて vendor/project/author 報告で独立再現されていない: GPT-6.2 Astra/Sol、Gemini 4 Neon、Qwen4-Max、Microsoft MAI Code 2/Flash・Ignite family、vLLM v0.34.0、TensorRT-LLM v1.3.0/v1.4.0rc4、FlashInfer v0.7.5、Hugging Face/OpenRouter、OpenAI adversarial-distillation defenses、embedded assessments、research acceleration、Managing frontier AI risk、Codex sandbox、OpenAI chip design、MedChemBench、Performance Factory、ChatGPT for Academic Researchers、Genie 4、Cohere Video Intelligence の各主張。リンク先の system/model card、安全文書、完全論文、コードは未取得のものがある。
- 一次キャプチャ・後続更新の境界: 一次キャプチャは 2026-12-21 に窓後取得。Gemini 4 Neon page は 2026-11-23 更新、FastFrames Atom は 2026-11-26 更新、Alibaba Model Studio lifecycle は窓後の日付を含み、Cohere/Microsoft pages も後日編集の可能性がある。W47 cutoff 後の更新を W47 時点の確定事実として扱わない。
- 年代境界: W47 selected はすべて in-window（`MAIN_EVENT`）で、窓直前リリースを selected 扱いにする editorial rule の適用は不要だった。DailyX は 07:00 JST observation window が W47 08:00 JST cutoff より1時間早く終了し、07:00-08:00 JST のギャップをカバーしない。2026-11-22 corpus は未使用。W46 HOLD/INSPECT と W46 follow-up DROP は W47 の新規結論にしない。
- フロンティアモデル固有の境界: GPT-6.2 Astra/Sol はベンチマーク・価格・効率主張が OpenAI 報告で system/model card・safety evaluation 文書未取得。Gemini 4 Neon はベンチマーク/cyber/品質/価格/提供面が Google 報告で page updated 2026-11-23。Qwen4-Max は benchmark/cost が Alibaba 報告、closed/API-only で smaller open-weight は forthcoming のみ。Microsoft MAI family は price/performance/preference が Microsoft 報告で task/configuration 変動・promotional pricing 注記あり、GitHub Copilot 提供は plan/surface 依存・enterprise policy あり。
- 推論・アクセス固有の境界: vLLM v0.34.0 は project-reported speedups と破壊的変更あり。TensorRT-LLM v1.4.0rc4 は既知問題付き prerelease、Rubin support は preview。FlashInfer v0.7.5 は project-reported で hardware paths 未テスト、prerelease/post-release tags を stable feature release と同一視しない。Hugging Face/OpenRouter は routing 品質未独立テスト、OpenRouter usage/pricing stats はベンダー引用で未監査、custom provider keys は破壊的変更。NariQ は abstract-level PARTIAL、単一著者・単一モデル Qwen3.8-27B、full paper/checkpoint/benchmark 未取得。
- 安全性・検証固有の境界: OpenAI の内部 adaptive evaluation（54.0%→0.2%）、task-success/usage/workweek 数値、process claims はすべて OpenAI 報告で独立監査なし。Embedded assessments は Apollo Research・METR・Transluce・Goodfire との agreement 発表で完了した評価結果は未掲載。Research acceleration は明示的に partial picture で method/denominator/task sampling 未外部再現、RSI framing/policy は OpenAI の立場。Codex sandbox は engineering self-report で独立 audit/escape analysis なし。Hitachi PoHD は prototype で independent cryptographic audit/API spec/formal threat model/production availability なし。Tether/PIPETTE は abstract-level PARTIAL で full paper/Lean proofs/code/benchmark/attack scope 未取得、著者報告結果は未独立再現。
- 産業応用・エンタープライズ固有の境界: OpenAI chip design は OpenAI/AMD 報告の推定値で baseline/tool/verification methodology 未独立監査、AMD manufacturing integration/CPU gains は partner-reported、specific designs 未取得。MedChemBench は OpenAI 報告で linked paper 未取得、99問題範囲の限定。Microsoft Ignite Azure/Microsoft IQ は vendor-reported で pricing/regional availability/governance 未取得。Performance Factory metrics は内部自己報告で fix quality/regressions/reliability の独立測定なし。Academic Researchers program terms/survey は OpenAI 報告で新 grant は ChatGPT Plus（pilot Pro と異なる）。Latent Lattice は abstract-level PARTIAL で full paper/code/peer review 未確認、perplexity は著者報告。
- ワールドモデル・生成メディア固有の境界: Genie 4 は fidelity/interactivity/audio/pricing が Google 報告で独立評価なし、Project Genie は Google AI Ultra 加入者限定で wider access 未確認。FastFrames は abstract-level PARTIAL で latency/quality が著者報告、Atom updated 2026-11-26、DailyX の Apple 帰属は未確認、affiliation metadata なし。Cohere Video Intelligence は早期 design-partner stage で retrieval品質/benchmark/pricing/production deployment/model details 未取得。
- HOLD/INSPECT/DROP の扱い: Artificial Analysis は exact rankings/58-point tie 未検証、ComfyUI は routine release、Nebius は MLCommons records 未取得。DROP 11 件は negative space として保持し本文の主要結論へ混入させない。これらの境界を drafting 時に維持し、各 package の automatically union された Evidence boundaries を落とさないリスクがある。
- まだ Publication PDF / Publication Preview Candidate は構築していない。PDF toolchain・exact-byte preview・reader-facing QA は後段の義務であり、本段階の Architecture は `PROPOSED`、Human `ARCHITECTURE_REVIEW` は `PENDING`、Publication Preview は `pending` のままである。5パッケージ・18ページ target（max 24）は soft plan であり、drafting 時にページ配分と主張密度を調整する必要がある。

## Editorial recommendation

Deterministic readiness は `READY_FOR_ARCHITECTURE_REVIEW`。`EVIDENCE_REVIEWED` と `SELECTION_COMPLETE` の stage validation reports は PASS、Production State は `ARCHITECTURE_ESTABLISHED`（`human_gates.architecture_review=pending`、`publication_preview=pending`、`next_action=ARCHITECTURE_REVIEW`、`terminal_reason=HUMAN_GATE_REACHED`）、Architecture は `PROPOSED`、closing summary の canonical fields を保持している。exact durable reviewed commit は、`weekly/2026-W47-v2-work` 上でこれらの bytes を含む pushed commit であり、提示 SHA は final handoff に記録する。Human はこの exact commit、3つの Gate inputs、本 dossier を確認し、canonical Human Gate tooling で明示的に `ARCHITECTURE_REVIEW` を判断する必要がある。Human decision は `PENDING` であり、承認・変更要求のいずれも推定・捏造していない。Drafting/Synthesis と Publication Preview は開始していない。

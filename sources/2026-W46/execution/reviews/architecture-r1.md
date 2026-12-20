# 2026-W46 — Architecture Review r1 dossier

## Reviewed authority

- Issue: `2026-W46`（Weekly; window `[2026-11-06T18:00:00-05:00, 2026-11-13T18:00:00-05:00)`）
- Work branch: `weekly/2026-W46-v2-work`
- Start-of-run reviewed `main`: `6d8f64d4d0e48a31107d4de1d6c23501f8498f77`
- Selection/Architecture 実行時の HEAD: `f459bafddd9836b5117d8efca523e3086f7266ac`
- Production Profile: `sources/2026-W46/production-profile.json` — SHA-256 `5d993ee6815113904ee5a9e1a0d9e7d82a2cde5aa1e68ec5fd01447150528bf8`
- Production State: `sources/2026-W46/production-state.json` — SHA-256 `2cc82a7a18b9c68b4e08f27741a23bf39d30dcd31a7443bf5aaff5d258c266f4`
- Lifecycle: `ARCHITECTURE_ESTABLISHED`; `architecture_review=pending`; `publication_preview=pending`; `target_gate=ARCHITECTURE_REVIEW`; `next_action=ARCHITECTURE_REVIEW`; `terminal_reason=HUMAN_GATE_REACHED`
- Gate inputs:
  - `sources/2026-W46/architecture-v2.json` — SHA-256 `eaf350473f5222fd2ce7678eb1aa602b01c3f39d2bb2a537f5c726e291f2c3eb`
  - `sources/2026-W46/architecture-review-summary-v2.json` — SHA-256 `6371c22b9bb0c1e39d900781fd286e93b73e12ee8d4cfa68b5ac95f6e8666a00`
  - `sources/2026-W46/architecture-review-attention-v2.json` — SHA-256 `16271e17e0d05aff86a666b9f134802ee9db43886846d6382bc2c3d178c789bf`
- Supporting Selection inputs:
  - `sources/2026-W46/candidate-matrix-v2.json` — SHA-256 `db7559bc3d616505e5b2fa4974d1e466f9ce954f0a92315d0f53166d36b55f68`
  - `sources/2026-W46/candidate-selection-v2.json` — SHA-256 `68dbd59876dec6ab395819f21d37e96c5bbf0c320fab4b9fe271752fd9da165d`
  - `sources/2026-W46/orchestration/v2/interactive/selection-architecture-input.json` — SHA-256 `b02c4bad1dc8dbd3f999148836bf61e3ceb298b818eba681a5d276e93da673fe`
  - `sources/2026-W46/orchestration/v2/interactive/selection-architecture-audit.json` — SHA-256 `067ed9c37755433cd201fb6ec05d19da99f291fe1d45a3d378b1f086a2c0a952`
- Stage validation reports:
  - `sources/2026-W46/orchestration/v2/stage-validation/EVIDENCE_REVIEWED-report.json` — SHA-256 `f739e88de42188962544198a4be65f202710ebf8d670254b0245054fb10bd036`（PASS, `from_state=EVIDENCE_REVIEWED`, `to_state=SELECTION_COMPLETE`）
  - `sources/2026-W46/orchestration/v2/stage-validation/SELECTION_COMPLETE-report.json` — SHA-256 `f728c47368afbf0914a29f82c036ff7df5c7329136a1e5104ff399d9ff64445f`（PASS, `from_state=SELECTION_COMPLETE`, `to_state=ARCHITECTURE_ESTABLISHED`）
- Durable review surface: these dossier, State, and Gate-input exact bytes are contained in the exact pushed commit on `weekly/2026-W46-v2-work` presented in the final handoff; the presented commit SHA is recorded there. Neither this dossier nor deterministic readiness is a Human approval.

## Human decision

`APPROVED` — Human は 2026-W46 Architecture Review r1 を chat で genuine に承認した（「OKです、続行してください。」）。canonical `survey_human_gate_v2.py record-architecture-approval` で reviewed commit `6d6f8ecaefd2d01fa8b30bd230ae124a69d9921f`（reviewed State SHA-256 `2cc82a7a18b9c68b4e08f27741a23bf39d30dcd31a7443bf5aaff5d258c266f4`、3 Gate inputs は上記 exact hashes）に対し `reviewed_at=2026-12-20T15:05:19Z`、`reviewed_by=Human`、`review_reference=chat: Human APPROVED 2026-W46 Architecture Review r1 (OKです、続行してください。)` として記録した。`gates/architecture-approval.json`（SHA-256 `7bdfa95404a0248dee1a03288fb8561f18e421b82faf848bfa400c1af1e9f723`）、review record `gates/reviews/architecture-r1.json`（SHA-256 `32f842a157c120122bfe45c29b92253f818e342cb12c5597e496ee82b76283b7`）、approval snapshot `gates/reviews/approvals/architecture-r1.json`、`gates/review-index.json` を確認した。State は `lifecycle_state=ARCHITECTURE_ESTABLISHED`、`human_gates.architecture_review=approved`、`human_gates.publication_preview=pending`、`human_gate_provenance.architecture_review` が上記 approval を指す。Publication Preview の承認は記録・推測していない。

## Requested changes

承認時点の `requested_changes` は `null`（変更要求なし）。W44/W45 の Human editorial rules は承認を流用せず、forward-looking な編集制約としてのみ適用した: 窓直前のリリースでも窓内の主要議論がある場合は明示的な年代境界付きで選択してよいこと、および Architecture が号全体を俯瞰する end-of-issue weekly closing summary を必須とすること。

## Regeneration boundary

`APPROVED` decision のため regeneration boundary は該当なし（`regeneration_boundary=null`）。選択済みの再生成境界はなく、本 dossier も boundary を選択しない。

## Shared-Core implication

この段階で shared-Core のファイル、schema、config、validator は変更していない。Selection/Architecture は未変更の canonical `scripts/run_selection_architecture_v2_interactive.py`、`scripts/survey_stage_validation_v2.py`、`scripts/survey_agent_control_v2.py` で生成・検証した。新規の Shared-Core defect は観測されていない。DailyX は引き続き `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY` であり、変更は edition-local のみ。

## Research coverage and Discovery completeness

- Discovery registry: `sources/2026-W46/discovery/discovery-v2.jsonl` の 37 `BASE` records を `sources/2026-W46/discovery/discovery-accepted-v2.json` で受理済み（record count 37、graph SHA-256 `92edba0a6ba29783e7b0c759675e317eeb3e49ddacc8a5b77cad76dd3a240eb0`）。research expansion pass は不要だった。
- Source surfaces exercised:
  - Human-placed DailyX W46 corpus: 7 daily files（`2026-11-08_0700.md` 〜 `2026-11-14_0700.md`）を exact bytes でインポート済み。file-metadata observation windows は `2026-11-07 07:00 JST` 〜 `2026-11-14 07:00 JST`。DailyX provenance は `sources/2026-W46/external/x/dailyx/dailyx-source-provenance-v0.1.json` で `COMPLETE_IMPORT` / `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY`。X intake manifest は `external/x/x-source-intake-v2.json` で `decision=NOT_REQUIRED`、`runs=[]`、`status=COMPLETE`。別個の Weekly Grok Drive task は要求も捏造もしていない。
  - Non-X collectors（すべて `success`）: arXiv API（6 queries、2,876 unique entries）、GitHub Releases（7 watched repositories、665 returned releases、5 window matches）、official pages（22 pages）。一次/公式キャプチャ run `20261220T124139Z` は 23 sources を 0 errors で取得し `run-ledger.json` に exact URL/status/content-type/bytes/SHA-256 を記録。Raw provenance は `sources/2026-W46/raw-index.json` で 65/65 indexed、check PASS（missing/unindexed/modified なし）。
- Coverage lanes represented: フロンティアモデル更新（Anthropic、Google、Meta）; エージェントAPIとワークスペース; オープンウェイトとロボティクス; 推論・サービング基盤と研究; 安全性・検証・監査; 専門領域モデルとマルチモーダル生成; 窓直前 pre-window 境界文脈; ネガティブスペース。
- Screening disposition: 37 decisions — `KEEP=20`、`MAYBE=6`、`INSPECT=1`、`DROP=10`。27 の non-DROP units が Evidence task となった。
- Evidence / Views / Materiality / Completeness basis: accepted Evidence は 27 records（`VERIFIED=19`、`PARTIAL=8`）。Edition Views は Matrix の 27 candidates で `MATERIAL=14`、`CONTEXT=13`。Materiality Ledger は 37 rows（`MATERIAL=14`、`CONTEXT=13`、`EXCLUDED=10`）。Completeness は `overall_status=LIMITED`、3 obligations（`weekly:current-relevance`、`weekly:technical-significance`、`weekly:carry-over`）がすべて `SATISFIED`、8 residual limitations、Weekly closure は null。
- W45 follow-up / carry-over の明示的再確認:
  - W45 `HOLD` の Transformers v5.22.2 は、新規窓内リリース Transformers v5.23.0（2026-11-13T14:10:57Z）で再確認し、`carry_over=true` として採用候補に置いた。Inkling2/JEV/GEV/LFM3 追加と Jinja sandbox hardening 継続を確認したが、CVE/severity/影響版/悪用手順の詳細は引き続き未開示。
  - W45 `HOLD` の TensorRT-LLM v1.4.0rc3 は 2026-11-06T21:38:32Z 公開で W46 window start 前、W46 中の新規リリースなし（次の rc4 は 2026-11-18 で cutoff 後）。DROP recheck として W45 status のまま保持し、W46 の結論へ昇格させない。
  - W45 `INSPECT` の Vault particle 論文は、W46 の全 7 DailyX files と Anthropic news キャプチャを再確認したが新規シグナルなし。DROP recheck として W45 の INSPECT のまま保持し、W46 Evidence へ取り込まない。
  - W44/W45 の released artifacts と旧ライン W35-W43 の State/approval は再利用していない。
- 窓直前 pre-window boundary items（明示的な年代境界付きで扱う）:
  - DeepMind 1024-bit RSA working papers: PDF metadata 2026-11-05、発表 2026-11-06（窓開始前）、DailyX の窓内議論 2026-11-08 JST。
  - METR Anthropic AI R&D acceleration assessment: 公開 2026-11-05（窓開始前）、DailyX の窓内議論 2026-11-09 JST。PDF metadata の作成日は 2026-11-23（窓後）。
  - OpenAI/Ligo BioBasicsBench: OpenAI RSS 2026-11-06T00:00Z 公開（窓開始約 23 時間前）、DailyX の窓内議論 2026-11-08 JST。
  - Inkling 2 Small: 初回モデル発表は 2026-11-05（W45）で、W46 の出来事は 2026-11-12 の Apache 2.0 重み公開に限定。
- DROP negative space（10; Matrix 非 candidate、Attention/Materiality/Screening に保持）: `w46-anthropic-ipo-roadshow`（IPO roadshow の business/financing、技術 delta なし）、`w46-anthropic-vault-particle-w45-recheck`（新規シグナルなし）、`w46-claudestronomy-dwarf-planet-claim`（social-only の天文学主張）、`w46-comfyui-v0450`（routine app release）、`w46-frontier-ai-freeze-lawsuit`（social-only の訴訟主張）、`w46-mythos-amd-gpu-port-claim`（AMD GPU port の social-only 主張）、`w46-nvidia-huang-resignation-report`（未確認の CEO 辞任報道）、`w46-openai-q3-revenue-report`（secondary media の売上報道）、`w46-release-rumor-roundup`（未確認のリリース噂。GPT-6.2 Astra/Sol は 2026-11-17、qwen4-max は 2026-11-16 で cutoff 後と確認）、`w46-tensorrt-llm-w45-hold-recheck`（W45 HOLD の再確認で新規なし）。

## Evidence status and authority-consumption limits

- Evidence は 27 records（`VERIFIED=19`、`PARTIAL=8`）、Views/Materiality は Matrix 上 `MATERIAL=14`、`CONTEXT=13`、Completeness は `LIMITED`（3 obligations SATISFIED、8 residual limitations、closure null）。
- Claim authority separation: 一次資料のキャプチャ済みバイトで確認できた事実は `PRIMARY_FACT` に限定し、ベンダー/プロジェクト/著者/ベンチマーク/価格/性能/安全主張は `VENDOR_CLAIM` / `PROJECT_CLAIM` / `AUTHOR_CLAIM` として分離した。DailyX の social observation は技術 Evidence authority に昇格せず、`SOCIAL_OBSERVATION` または調査文脈としての利用に留めた。キャプチャ済みバイトに独立再現は存在しない。
- Residual limitations（Completeness に記録済み）:
  1. DailyX は `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY` であり、social-only claims を技術 Evidence authority として扱っていない。
  2. DailyX の 07:00 JST observation window は W46 cutoff の 08:00 JST より 1 時間前に終了し、07:00-08:00 JST のギャップは DailyX でカバーされない。Nov 15 の post-cutoff corpus は使用していない。
  3. Vendor/project/author のベンチマーク、価格、安全性、性能主張は self-reported で、キャプチャ済みバイトに独立再現はない。
  4. 一次キャプチャは窓後（2026-12-20）に取得しており、公開日はページ metadata、PDF metadata、RSS/API timestamp、DailyX observation に基づく。一部ページは後続更新を含む（例: Gemini 4 Hydrogen page updated 2026-11-16、METR PDF metadata 2026-11-23、ReA-Bench Atom updated 2026-12-14、Ostinato Atom updated 2026-11-25）。
  5. Fish Audio Live 3 の product page には明示的な公開日がなく、窓内発表日は DailyX の social observation を超えて UNRESOLVED。
  6. arXiv items は abstract-level のみの verification で、完全論文、code、独立再現はキャプチャされていない。
  7. W45 HOLD の TensorRT-LLM v1.4.0rc3 と W45 INSPECT の Vault particle は W46 の新規 in-window signal がなく W45 status のまま。W45 Transformers v5.22.2 は窓前公開で、Jinja sandbox hardening の詳細は未開示。
  8. Negative-space items（NVIDIA CEO resignation、OpenAI Q3 revenue、frontier-AI freeze lawsuit、release rumors、Mythos AMD-GPU port、Claude/Codex astronomy discovery）は social/media-only で DROP。captured official feeds は rumored named releases（GPT-6.2 Astra/Sol、qwen4-max）を W46 cutoff 後と示す。
- Selected `VERIFIED` 項目でも vendor/project/author claim は self-reported のまま。Selected `PARTIAL` 項目（Ostinato、Evolving Infra、NVFP4-MLA、Prompt Injection Swarms、RL Misalignment Boundaries）は abstract-level の限界を保持し、各 package の `boundaries` に Matrix row の `remaining_boundaries` を自動 union している。Non-selected `HOLD`/`INSPECT` と Screening `DROP` は本論の main claims から除外し、言及する場合も caveat を付す。

## Full candidate/disposition map

Matrix candidates 27（Evidence 由来; すべて `candidate-selection-v2.json` でちょうど1回ずつ処分）: `SELECTED=24`（`PRIMARY=14`、`SUPPORTING=10`）、`HOLD=2`、`INSPECT=1`、`REJECT=0`。

### Selected candidates by Architecture package

- `P1-frontier-model-updates` — 「フロンティアモデル更新: Claude・Gemini・Muse」
  - `PRIMARY`: `w46-anthropic-fable-mythos-5-2`（Claude Fable 5.2 and Claude Mythos 5.2; MATERIAL/VERIFIED）、`w46-google-gemini-4-carbon`（Gemini 4 Carbon; MATERIAL/VERIFIED）、`w46-google-gemini-4-hydrogen`（Gemini 4 Hydrogen; MATERIAL/VERIFIED）、`w46-meta-muse-ember`（Meta Muse Ember; MATERIAL/VERIFIED）
  - `SUPPORTING`: なし
- `P2-agent-apis-workspaces` — 「エージェントAPIとワークスペース機能」
  - `PRIMARY`: `w46-deepseek-application-apis`（DeepSeek application APIs; MATERIAL/VERIFIED）、`w46-google-gemini-decisions-api`（Gemini Decision 1 and the Gemini Decisions API; MATERIAL/VERIFIED）
  - `SUPPORTING`: `w46-anthropic-claude-whiteboards-sheets-data`（Claude Sheets, Whiteboards, Data, and interactive connectors; CONTEXT/VERIFIED）、`w46-anthropic-claude-meetings`（Claude Meetings; CONTEXT/VERIFIED）
- `P3-open-weight-robotics` — 「オープンウェイトとロボティクス」
  - `PRIMARY`: `w46-thinkingmachines-inkling-2-small`（Inkling 2 Small; MATERIAL/VERIFIED; 初回発表 2026-11-05 の pre-window 境界と 2026-11-12 重み公開を分離）、`w46-runway-praxis-1`（Runway Praxis-1; MATERIAL/VERIFIED）
  - `SUPPORTING`: `w46-transformers-v5230`（Hugging Face Transformers v5.23.0; CONTEXT/VERIFIED; `carry_over=true`）
- `P4-inference-serving-stack` — 「推論・サービング基盤と研究」
  - `PRIMARY`: `w46-flashinfer-v074`（FlashInfer v0.7.4; MATERIAL/VERIFIED）
  - `SUPPORTING`: `w46-arxiv-2611-11533-ostinato`（Ostinato: Low-Latency CPU-GPU MoE Inference for Local Agents; CONTEXT/PARTIAL）、`w46-arxiv-2611-12304-evolving-infra`（Evolving Infra: Agent-Adaptive LLM Serving at Scale; CONTEXT/PARTIAL）、`w46-arxiv-2611-18972-nvfp4-mla`（NVFP4-MLA: Unified FP4 KV-Cache Storage and Attention Computation for Multi-Head Latent Attention; CONTEXT/PARTIAL）
- `P5-safety-verification` — 「安全性・検証・監査」
  - `PRIMARY`: `w46-openai-control-room`（OpenAI Control Room; MATERIAL/VERIFIED）、`w46-deepmind-rsa-1024`（DeepMind 1024-bit RSA cryptanalysis working papers; MATERIAL/VERIFIED; pre-window 境界）、`w46-metr-anthropic-rd-acceleration`（Independent Assessment of AI R&D Acceleration at Anthropic in October 2026; MATERIAL/VERIFIED; pre-window 境界）
  - `SUPPORTING`: `w46-anthropic-safety-evaluations`（Building strong safety evaluations; CONTEXT/VERIFIED）、`w46-arxiv-2611-11861-prompt-injection-swarms`（Scaling Adaptive Prompt Injection Attacks with Agent Swarms; CONTEXT/PARTIAL）、`w46-arxiv-2611-12865-rl-misalignment-boundaries`（Shortcuts and Boundaries: Verifiable RL Misalignment and Contextual Safety Learning; CONTEXT/PARTIAL）
- `P6-specialized-multimodal` — 「専門領域モデルとマルチモーダル生成」
  - `PRIMARY`: `w46-google-alphagenome-2`（AlphaGenome 2; MATERIAL/VERIFIED）、`w46-bytedance-seedream-5-5`（Seedream 5.5; MATERIAL/VERIFIED）
  - `SUPPORTING`: `w46-openai-biobasicsbench`（BioBasicsBench; CONTEXT/VERIFIED; pre-window 境界）

### Non-selected Matrix candidates（main claims から除外、`architecture_usage=NONE`）

- `HOLD`: `w46-mistral-studio-agents-apps`（Mistral Studio; CONTEXT/PARTIAL）— captured article は 2026-11-05（W45 window 内）で、W46 の関連は DailyX が記録した 2026-11-09 の official repost のみ。窓内の一次技術 delta がないため watchlist context として保持し、W46 selected claim にしない。
- `HOLD`: `w46-arxiv-2611-16493-rea-bench`（ReA-Bench: Benchmarking Responsible Agent Auditing; CONTEXT/PARTIAL）— abstract-only の PARTIAL evidence、Atom entry が窓後 2026-12-14 に改訂、benchmark scoring/data 未検証のため watchlist context として保持し、W46 selected claim にしない。
- `INSPECT`: `w46-fish-audio-live-3`（Fish Audio Live 3; CONTEXT/PARTIAL）— primary product page に明示的な公開日がなく、独立した latency/quality evidence もない。窓内 chronology は DailyX の social observation のみで、発表日は UNRESOLVED。main claims から除外し、selection 前に追加 inspection を要する。

### Screening DROP candidates（10; Matrix 非 candidate、Attention/Materiality に保持）

- `w46-anthropic-ipo-roadshow` — 技術 artifact/delta のない business/financing event。
- `w46-anthropic-vault-particle-w45-recheck` — W45 INSPECT の再確認で新規 W46 signal なし。
- `w46-claudestronomy-dwarf-planet-claim` — social-only の dwarf-planet/grant 主張で一次科学記録なし。
- `w46-comfyui-v0450` — routine ComfyUI app release で material technical/editorial delta なし。
- `w46-frontier-ai-freeze-lawsuit` — court filing/一次報道なしの social-only 訴訟主張。
- `w46-mythos-amd-gpu-port-claim` — Anthropic/AMD の一次確認や再現 artifact なしの social-only port 主張。
- `w46-nvidia-huang-resignation-report` — 一次 NVIDIA statement/SEC filing のない未確認 CEO 辞任報道。
- `w46-openai-q3-revenue-report` — 公式確認のない secondary media の revenue 報道。
- `w46-release-rumor-roundup` — 未確認 release lists/predictions。named releases は cutoff 後と公式 feed で確認。
- `w46-tensorrt-llm-w45-hold-recheck` — W45 HOLD の再確認で、v1.4.0rc3 は窓前公開・W46 新規リリースなし。

Architecture Review Attention summary: 30 items（`MATERIALITY:EXCLUDED=10`、`SCREENING:DROP=10`、`SCREENING:MAYBE=6`、`SCREENING:INSPECT=1`、`SELECTION:HOLD=2`、`SELECTION:INSPECT=1`）、limit 50、truncated なし。

## Editorial thesis and package order

Editorial thesis: 2026-W46は、Claude Fable 5.2/Mythos 5.2、Gemini 4 Carbon/Hydrogen、Meta Muse Emberが同時週にフロンティアモデルの能力・価格・エージェント実行を更新し、DeepSeek application APIsとGemini Decisions APIがエージェント開発者向けAPI面を拡張した週である。オープンウェイトではInkling 2 SmallのApache 2.0重み公開（初回発表は窓前2026-11-05）とRunway Praxis-1のロボティクス向けオープンウェイト公開が進み、FlashInfer v0.7.4のカーネル更新とOstinato・Evolving Infra・NVFP4-MLAの研究が推論・サービング基盤を支えた。安全性・検証ではOpenAI Control Room、窓直前のDeepMind 1024-bit RSA論文とMETR Anthropic AI R&D加速評価が、AIエージェントの能力拡張と監査・停止・評価の不確実性を同時に前景化した。専門領域・マルチモーダルではAlphaGenome 2とSeedream 5.5がゲノム予測と画像編集を更新し、窓直前のBioBasicsBenchが科学エージェント評価の文脈を補った。窓直前項目（DeepMind RSA、METR、BioBasicsBench、Inkling 2 Smallの初回発表）は年代境界を明示し、HOLD/INSPECT項目（Mistral Studio、ReA-Bench、Fish Audio Live 3）や未検証のベンダー/著者/プロジェクト主張を本論の結論へ昇格させない。記事末尾には、全6パッケージを横断して今週の技術変化と実務への含意をまとめる「今週の総括」を必ず置く。

Package order（`drafting_order` 1–6、unique）:

1. `P1-frontier-model-updates` — フロンティアモデル更新: Claude・Gemini・Muse
2. `P2-agent-apis-workspaces` — エージェントAPIとワークスペース機能
3. `P3-open-weight-robotics` — オープンウェイトとロボティクス
4. `P4-inference-serving-stack` — 推論・サービング基盤と研究
5. `P5-safety-verification` — 安全性・検証・監査
6. `P6-specialized-multimodal` — 専門領域モデルとマルチモーダル生成

Closing summary requirement（Architecture の canonical fields）:

- `profile_extensions.weekly_closing_summary`: `{"required": true, "source": "profile_synthesis.current_interpretation"}`
- `publication_extensions.closing_summary`: `{"required": true, "heading": "今週の総括", "placement": "after_body_before_references"}`
- 記事は本文末尾・参考文献前に、全6パッケージを通覧し承認済み Profile Synthesis の `current_interpretation` を用いる「今週の総括」を必ず置く。この要件は `architecture_goals` と `page_plan.notes` に反映済み。

## Page and section allocation

- Page plan: `target_pages=18`、`max_pages=24`。
- Proposed allocation emphasis: P1 約4ページ、P2 約3ページ、P3 約3ページ、P4 約3ページ、P5 約3ページ、P6 約2ページを目安とし、cover/contents/chronology/references と必須の「今週の総括」を 18ページ target（soft）・24ページ maximum の枠内で配分する。
- Section labels（`publication_extensions.section_label`）: P1「フロンティアモデル更新」; P2「エージェントAPIとワークスペース」; P3「オープンウェイトとロボティクス」; P4「推論・サービング基盤」; P5「安全性・検証・監査」; P6「専門領域・マルチモーダル」。
- 24 selected candidates はすべて1パッケージに PRIMARY または SUPPORTING としてちょうど1回配置。12 の `must_cover_requirements` が6パッケージをカバーし、各 package の `boundaries` は選択 candidate の Matrix `remaining_boundaries` をすべて自動 union 済み（P1:17、P2:15、P3:14、P4:13、P5:21、P6:11 boundary strings）。

## Materially plausible alternative architectures considered

1. 4パッケージへ統合する案（フロンティアモデル＋エージェントAPI、オープンウェイト＋推論基盤、安全性、専門領域）: API/ワークスペースとサービング研究の異なる Evidence と年代境界が圧縮されるため却下。6パッケージによりモデル更新、開発者向けAPI、オープンウェイト、推論基盤、安全性、専門領域の境界を明確に保つ。
2. 5パッケージ案として安全性・検証と専門領域・マルチモーダルを統合する案: 安全性側には Control Room・RSA・METR の3つの MATERIAL primary と redaction/理論推定/監査境界があり、ゲノム・画像生成とは検証リスクが異なるため却下。
3. 7パッケージ案として Fish Audio Live 3 の音声モデル package を追加する案: primary product page に公開日がなく独立性能評価もないため、INSPECT として本文から除外し padding を避けた。
4. HOLD/INSPECT 項目（Mistral Studio、ReA-Bench、Fish Audio Live 3）を main claims に昇格する案、または abstract-level 研究をすべて落とす案: 前者は年代境界/未検証性に反し、後者はサービング・安全性の補助文脈を失うため却下。HOLD/INSPECT は watchlist として保持し、abstract-level は限界付き supporting に留める。
5. 窓直前の DeepMind RSA・METR・BioBasicsBench を窓外として DROP する案: 窓内の主要議論を伴う窓直前リリースを明示的境界付きで文脈採用する editorial rule に照らし、年代境界と理論推定/redaction 限界を付した採用を選択。
6. 単一リード構成（Anthropic モデルまたは Gemini 単独を主軸に据える案）: オープンウェイト、推論基盤、安全性、専門領域の Evidence が sidebars に圧縮され、週全体の技術変化のバランスを失うため却下。

## Known limitations and risks

- モデル、フレームワーク、研究の capability/performance 主張はほぼすべて vendor/project/author 報告で独立再現されていない: Claude Fable/Mythos 5.2、Gemini 4 Carbon/Hydrogen、Meta Muse Ember、DeepSeek application APIs、Gemini Decision 1/Decisions API、Inkling 2 Small、Runway Praxis-1、FlashInfer v0.7.4、Ostinato/Evolving Infra/NVFP4-MLA、OpenAI Control Room、DeepMind RSA、METR、AlphaGenome 2、Seedream 5.5、BioBasicsBench の各主張。
- 一次キャプチャ・後続更新の境界: Gemini 4 Hydrogen page は 2026-11-16 更新、Gemini 4 Carbon page は 2026-11-30 価格変更記載を含み、METR PDF metadata は 2026-11-23、ReA-Bench Atom は 2026-12-14、Ostinato Atom は 2026-11-25 更新。W46 cutoff 後の更新を W46 時点の確定事実として扱わない。
- 年代境界: DeepMind RSA は PDF 2026-11-05・発表 2026-11-06（公式 X 発表自体は未取得、窓内 DailyX 議論 2026-11-08）、METR は 2026-11-05 公開（窓内 DailyX 議論 2026-11-09）、BioBasicsBench は 2026-11-06T00:00Z（窓開始約23時間前、窓内議論 2026-11-08）、Inkling 2 Small は初回発表 2026-11-05・重み公開 2026-11-12、Transformers v5.22.2 は 2026-11-06T15:43:27Z で窓前公開。これらを新規 W46 リリースや窓内確定事実として一般化しない。
- DeepMind RSA は査読前 working paper で独立暗号解析レビューなし。測定 3.5x は1ベンチマークの実測再実行、30x/1,600x は暗号規模未実行の理論推定であり、2048-bit 以上の実運用暗号を脅かさないと著者自身が明記。
- METR 評価は Anthropic が主要根拠の大半を redact し、推定は高不確実（1.3x-3x も驚かない）。対象は Anthropic の明確なベンチマーク課題・内部データに限定され、全 R&D や他ラボを対象としない。
- OpenAI Control Room は 35秒停止上限・安全性ケース/job_id 統合・研究インフラ展開を含め OpenAI 報告で、独立監査・障害モード試験なし。対象は OpenAI 研究インフラであり外部サービングスタックではない。
- Anthropic「Building strong safety evaluations」は方法論エッセイで独立採用・有効性の実証なし。arXiv 項目（Ostinato、Evolving Infra、NVFP4-MLA、Prompt Injection Swarms、RL Misalignment Boundaries）は abstract-level のみで完全論文・code・baseline 未検査。
- AlphaGenome 2 は研究専用・臨床/診断未承認・未検証で、完全プレプリント・モデルカード未確認。Seedream 5.5 はグローバル API 価格・地域提供・モデルカード未取得。BioBasicsBench は OpenAI/Ligo 報告で xhigh 設定要約のみ。
- オープンウェイトのライセンス/重みは完全監査していない: Inkling 2 Small と Runway Praxis-1 は Apache 2.0 とページに記載があるが、Hugging Face 重み・モデルカード・GitHub code は未ダウンロード・未監査。Transformers v5.23.0 の Jinja sandbox hardening は CVE/severity/影響版の詳細なし。
- Fish Audio Live 3 は公開日 UNRESOLVED、Mistral Studio は 2026-11-05 の W45 記事で W46 は DailyX 観測の repost のみ、ReA-Bench は abstract の窓後改訂あり。これらは INSPECT/HOLD として main claims から除外済み。
- DailyX は `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY` で 07:00-08:00 JST の cutoff ギャップあり。Nov 15 corpus は未使用。negative-space の未確認主張は DROP 済み。
- まだ Publication PDF / Publication Preview Candidate は構築していない。PDF toolchain・exact-byte preview・reader-facing QA は後段の義務であり、本段階の Architecture は `PROPOSED`、Human `ARCHITECTURE_REVIEW` は `APPROVED`（2026-12-20T15:05:19Z）。Publication Preview は `pending` のままである。
- 6パッケージ・18ページ target（max 24）は soft plan であり、drafting 時にページ配分と主張密度を調整する必要がある。HOLD/INSPECT/DROP 項目を本文の主要結論へ混入させず、各 package の automatically union された Evidence boundaries を維持するリスクがある。

## Editorial recommendation

Deterministic readiness は `READY_FOR_ARCHITECTURE_REVIEW`。`EVIDENCE_REVIEWED` と `SELECTION_COMPLETE` の stage validation reports は PASS、Production State は `ARCHITECTURE_ESTABLISHED`（`human_gates.architecture_review=approved`、`publication_preview=pending`、`next_action=stage:drafting-synthesis`）、Architecture は `PROPOSED` である。exact pushed commit、3つの Gate inputs、本 dossier を Human に提示した結果、Human は 2026-12-20T15:05:19Z に r1 を APPROVED し、canonical Human Gate tooling で exact bytes に対し記録した。承認済み Architecture に基づき Drafting/Synthesis へ進む。Publication Preview は未承認であり、推測・捏造しない。

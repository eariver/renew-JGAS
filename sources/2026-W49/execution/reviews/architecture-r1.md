# 2026-W49 — Architecture Review r1 dossier

## Reviewed authority

- Issue: `2026-W49`（Weekly; window `[2026-11-27T18:00:00-05:00, 2026-12-04T18:00:00-05:00)`, America/New_York）
- Work branch: `weekly/2026-W49-v2-work`
- Start-of-run reviewed `main`: `e5fe8f04bfed0ad3a32db0eccdffe1580129df73`
- Selection/Architecture 実行時の HEAD: `81e3320d87302e553081af11bb161473d8bc6f52`
- Production Profile: `sources/2026-W49/production-profile.json` — SHA-256 `5d7f6a694e912ebb860201d081453d486a1289966fb40593cf51dc69d526eca2`
- Production State: `sources/2026-W49/production-state.json` — SHA-256 `7259424e5bd043cbf676b0db6908c9838c06cd5042e40b1524e94c6ec3f6d780`
- Lifecycle: `ARCHITECTURE_ESTABLISHED`; `architecture_review=pending`; `publication_preview=pending`; `target_gate=ARCHITECTURE_REVIEW`; `next_action=ARCHITECTURE_REVIEW`; `terminal_reason=HUMAN_GATE_REACHED`; `human_gate_provenance.architecture_review=null`; `human_gate_provenance.publication_preview=null`
- Architecture status: `PROPOSED`（`human_review.reviewed_by/reviewed_at/review_reference` はすべて `null`、`selected_exceptions=[]`）
- Gate inputs:
  - `sources/2026-W49/architecture-v2.json` — SHA-256 `26582fbb0a3a2819b7f973728c16a74d24c7c15d787ed7131687be38a64e379a`
  - `sources/2026-W49/architecture-review-summary-v2.json` — SHA-256 `64eade878729674703aa540eb0c39e7dde6211a3130571271a02a5012676a3d9`
  - `sources/2026-W49/architecture-review-attention-v2.json` — SHA-256 `92d82ed00e2c09282cb38da00fda9e27b7c6114d7e66bd819789e5eb1a393cbe`
- Supporting Selection inputs:
  - `sources/2026-W49/candidate-matrix-v2.json` — SHA-256 `6e505fd05af2e14e309d46bd19288f52e2756e479b907e9815508438123e78db`
  - `sources/2026-W49/candidate-selection-v2.json` — SHA-256 `ba3c893e948f4387d1587569825e08e1b5faefea224cab392b3c36f9f4e28612`
  - `sources/2026-W49/execution/authoring/selection-architecture-input.json` — SHA-256 `64876e140788797e3c3c9739c659302e3c007f30fbea77162c2b58700edb1ef9`（archived copy は `sources/2026-W49/orchestration/v2/interactive/selection-architecture-input.json` で同一 SHA-256）
  - `sources/2026-W49/orchestration/v2/interactive/selection-architecture-audit.json` — SHA-256 `02ca8e143a4c22792d5dac133da6cd9be7140d50543dfc599f80968851c8b832`
- Stage validation reports / checkpoints / reviews:
  - `sources/2026-W49/orchestration/v2/stage-validation/EVIDENCE_REVIEWED-report.json` — SHA-256 `8bd485f3373e936391e0fdb63f7ee5310a4d92bdd0969e8141b2b193edb0a107`（PASS, `from_state=EVIDENCE_REVIEWED`, `to_state=SELECTION_COMPLETE`, recorded_at `2026-12-26T05:57:50Z`, production_state SHA-256 `1b096c12d7c9bf7c47d3dbb0f23804b9edea66064a0bc0800a355ea9e16ea443`, implementation_commit_sha `81e3320d87302e553081af11bb161473d8bc6f52`）; checkpoint `sources/2026-W49/orchestration/v2/checkpoints/EVIDENCE_REVIEWED.json` — SHA-256 `9fc92a0a9e58ff4e52cca498c32afe51565dc105bdeeb57697abf64603cbb259`; review `sources/2026-W49/orchestration/v2/stage-reviews/EVIDENCE_REVIEWED-reviews.json` — SHA-256 `d89066b46c963b2f782660b829f585783e58acade718f82c20d34bd1be940335`
  - `sources/2026-W49/orchestration/v2/stage-validation/SELECTION_COMPLETE-report.json` — SHA-256 `ff06a988be3d63b24bac61665c3396ed9a6484700cbf15ca9014a067b4ab870d`（PASS, `from_state=SELECTION_COMPLETE`, `to_state=ARCHITECTURE_ESTABLISHED`, recorded_at `2026-12-26T05:58:23Z`, production_state SHA-256 `050ac63e8f2bba0701c75d713c7728d06509b99b4550cd63cb3e1bb10df4a3d1`, implementation_commit_sha `81e3320d87302e553081af11bb161473d8bc6f52`）; checkpoint `sources/2026-W49/orchestration/v2/checkpoints/SELECTION_COMPLETE.json` — SHA-256 `40203daf37c6db9117ae257625cbfb0ff5b77eeff7bb87bef523a9955e79afb5`; review `sources/2026-W49/orchestration/v2/stage-reviews/SELECTION_COMPLETE-reviews.json` — SHA-256 `a9c898288b1ef76299a155d343e1b4649cdb5e93ad6e88d94c9e2022793d0698`
- Durable review surface: 本 dossier、Production State、上記 Gate inputs の exact bytes は、`weekly/2026-W49-v2-work` 上のこれらを含む exact pushed commit に格納される。提示 commit SHA は final handoff に記録する。本 dossier も deterministic readiness も Human approval ではない。

## Human decision

`APPROVED` — Human が chat で 2026-W49 Architecture Review r1 を明示的に承認した（`OKです、承認します。`）。canonical `scripts/survey_human_gate_v2.py record-architecture-approval` で exact reviewed commit `c1ae377e9c1498374865447937f9932c23a46557`、reviewed state SHA-256 `7259424e5bd043cbf676b0db6908c9838c06cd5042e40b1524e94c6ec3f6d780`、3つの Gate inputs（`architecture-v2.json` SHA-256 `26582fbb0a3a2819b7f973728c16a74d24c7c15d787ed7131687be38a64e379a`、`architecture-review-summary-v2.json` SHA-256 `64eade878729674703aa540eb0c39e7dde6211a3130571271a02a5012676a3d9`、`architecture-review-attention-v2.json` SHA-256 `92d82ed00e2c09282cb38da00fda9e27b7c6114d7e66bd819789e5eb1a393cbe`）に対して記録した。

- `reviewed_by`: `Human`
- `reviewed_at`: `2026-12-26T06:09:33Z`
- `review_reference`: `chat: Human APPROVED 2026-W49 Architecture Review r1 (OKです、承認します。)`
- Approval record: `sources/2026-W49/gates/architecture-approval.json` — SHA-256 `04ccc0dfc8fc1989e24d3dc686f68ea8fd8d75dd51dfd6fa5b56b44aab2cfbd1`
- Human review record: `sources/2026-W49/gates/reviews/architecture-r1.json` — SHA-256 `440bff4c1ad0a79cf19d68e06c765ead2eebfe8ca19211060d25564d86b0d0e4`（approval snapshot は同一 SHA-256 `04ccc0dfc8fc1989e24d3dc686f68ea8fd8d75dd51dfd6fa5b56b44aab2cfbd1`）
- Review index: `sources/2026-W49/gates/review-index.json` — SHA-256 `336a3f5648453610c00ebaad4f9b369ee84d778f5fc5d6b7a68ea3cc0c115d53`（`ARCHITECTURE_REVIEW` revision 1 = `APPROVED`）
- 承認後の Production State: `sources/2026-W49/production-state.json` — SHA-256 `5ee1c0f4a4be10efde6d977c50ac55bfd01c588e2c7d5135e1a5a662e1b9974f`（`human_gates.architecture_review=approved`、`human_gate_provenance.architecture_review` は上記 approval record を指す。`human_gates.publication_preview=pending`、`human_gate_provenance.publication_preview=null` のまま）
- Architecture の `status` は `PROPOSED` のまま immutable 保持し、Human 判断は `gates/` の承認記録で別管理する。Publication Preview の承認・`PUBLICATION_PREVIEW` ゲート判断は一切推定・記録していない。

## Requested changes

なし（`requested_changes=null`）。Human は Architecture Review r1 を変更要求なしで承認した。

## Regeneration boundary

Human は `REQUEST_CHANGES` を選ばなかったため、regeneration boundary は該当しない（`regeneration_boundary=null`）。下流の Drafting/Synthesis は承認済み Architecture に対して `ARCHITECTURE_ESTABLISHED` から開始する。Publication Preview は `pending` のままであり、Candidate/PDF はまだ提示・承認されていない。

## Shared-Core implication

この段階で shared-Core のファイル、schema、config、validator、template は変更していない。Selection/Architecture は未変更の canonical `scripts/run_selection_architecture_v2_interactive.py`、`scripts/survey_stage_validation_v2.py`、`scripts/survey_agent_control_v2.py` で生成・検証した。新規の Shared-Core defect は観測されていない。DailyX は引き続き `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY` であり、変更は edition-local のみである。

## Research coverage and Discovery completeness

- Discovery registry: `sources/2026-W49/discovery/discovery-v2.jsonl`（SHA-256 `b5910112900ce455cd2d013b1a074fc06e33d40c01c2fdce49783d2207f54506`）の 40 `BASE` records を `sources/2026-W49/discovery/discovery-accepted-v2.json`（SHA-256 `f0cc95a8b92b25787f1938d675fa96e3680db0eb8685fab1a059d3eff57c51e1`、record count 40、graph SHA-256 `64dda0cb0c5a845f7f1917ff94bf9bde4b3511db875c20c7587d40e68d484ed2`）で受理済み。全 40 records が research pass 0 の BASE で、research expansion pass・parent edge は不要だった（obligation link 80、unique obligation 2）。
- Source surfaces exercised:
  - Human-placed DailyX W49 corpus: 7 daily files（`2026-11-29_0700.md` 〜 `2026-12-05_0700.md`）を exact bytes でインポート済み。observation periods は `2026-11-28 07:00 JST` 〜 `2026-12-05 07:00 JST`。DailyX provenance は `sources/2026-W49/external/x/dailyx/dailyx-source-provenance-v0.1.json`（SHA-256 `85581f8bf223c4c180972bf45320347c4588e2ce9cadd614aec45530b9ca6676`）で `COMPLETE_IMPORT` / `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY`。X intake manifest は `sources/2026-W49/external/x/x-source-intake-v2.json`（SHA-256 `ce134ec41b581dad4ea018bbdf8920ea60af4d49584def717a096a1e2d01d3a3`）で `decision=NOT_REQUIRED`、`runs=[]`、`status=COMPLETE`。別個の Weekly Grok Drive task は要求も捏造もしていない。
  - Non-X collectors（`collectors/source-intake-report.json` SHA-256 `bd674e92b56b23aadea9d24d53e7069a2c8caaa3db9b2ef6929e2105fcbbf0cf`、3 collectors `overall_status=success`）: arXiv API、GitHub Releases、official pages。実行 provenance は `sources/2026-W49/collectors/{arxiv,github-releases,official-pages}/runs/` に保存され、arXiv は 6 queries・4,428 unique entries・0 errors、GitHub Releases は 7 repositories・666 returned releases・8 window matches・0 errors、official pages は 22 pages・0 errors。
  - Primary/official capture runs `20261226T053614Z`（41 captures）と `20261226T054200Z`（5 captures）で合計 46 の fresh W49 primary/official raw bytes を取得し、全 URL/status/content-type/bytes/SHA-256 を `run-ledger.json` に記録。HTTP 失敗は truthfully 記録: Fujitsu official URL（英語・日本語）は HTTP 429/Vercel challenge で同一公式リリース PDF を Nikkei Press Room 経由で取得、最初の GlobeNewswire NVIDIA Israel は HTTP 403 で公式 NVIDIA newsroom に fallback、W48 Axios direct URL は HTTP 403。
  - Raw provenance: `sources/2026-W49/raw-index.json`（SHA-256 `f1fbaef9cee54cfaafd90842ce7a62bb0e50e852af01e9992bb1d4ae43b16a79`）で 88/88 indexed、`raw_provenance.py --issue-id 2026-W49 check` PASS（missing/unindexed/modified なし）。
- Coverage lanes represented: フロンティア/オープンウェイトモデルとフレームワーク統合（Amazon Ergo、Qwen4-35B-A3B、GigaChat 4、Transformers v5.25/5.26）; 推論・サービング基盤と長コンテキスト効率（Fujitsu PHOTON 35B A3B、SGLang v1.0.0、FlashInfer、Bedrock Gateway、KVSeal、PickPack）; マルチモーダル・音声・画像（Gemini 4 Live/Live Translate、Clipstral、MAI-Transcribe-2.5、NVIDIA Image-30B-A3B）; AI for science・医療（MedGemma 2、CellGemma）; 安全性・暗号・セキュリティ・ガバナンス（Anthropic格子暗号、PQC共同声明、Anthropic/OpenAI/Dario文書、非同期エージェント汚染、ARC-AGIエージェント研究）; arXiv研究文脈; 政策・評価文脈; ネガティブスペース。
- Screening disposition: 40 decisions — `KEEP=27`、`INSPECT=2`、`DROP=11`（accepted result set `sources/2026-W49/screening/v2/accepted/f878036c9fe6a5006cff84c36d3a419ed0efb44a9395fc9f0f61cab4b7b1896e/screening-accepted.json` SHA-256 `b5533035ae87550033d12f9c919ccbbfda6a9a6dec006b3e46f3de0fd9ca5c0c`）。29 の non-DROP units が Evidence task となった。
- Evidence / Views / Materiality / Completeness basis: accepted Evidence は 29 records（`VERIFIED=22`、`PARTIAL=7`; `sources/2026-W49/evidence/v2/accepted/28c285eb94187d220370af74f3fa67ef7d954933bc5e9153d2ebe3ffa1f5ea09/evidence-accepted.json` SHA-256 `8e8c2320d99a338a54d5a332e60a8d072f3a37c3c63c37fef9ec563c404d9baf`）。Edition Views は Matrix の 29 candidates で `MATERIAL=9`、`CONTEXT=20`（`.../edition-views-accepted.json` SHA-256 `6b5169a6e2eb3def2b7e62c7b6e1a0abe367052489e5dd44b0a479fd3ca1929f`）。Materiality Ledger は 40 rows（`MATERIAL=9`、`CONTEXT=20`、`EXCLUDED=11`; SHA-256 `2e5d0f85c39a0259f3cdd8cfcf5b96c9167605102ca2258c86373d333da4eba7`）。
- Completeness: `overall_status=LIMITED`（SHA-256 `b28209c46dd5693ccf02e3cd3d4402da0681cc9567d6a035c805cb0ec5fe56bf`）、3 obligations: `weekly:current-relevance=SATISFIED`、`weekly:technical-significance=LIMITATION`、`weekly:carry-over=LIMITATION`、13 residual limitations、Weekly closure は `null`。技術的重要性（technical significance）と carry-over を `SATISFIED` と捏造せず、LIMITATION の理由と residual limitations を本 dossier・Architecture Review Summary・package boundaries に保持している。
- Prior-week / carry-over handling:
  - W48 HOLD/INSPECT rechecks: W48 HOLD/NEEDS_MORE Axios unreleased-model safety は W49 DailyX に言及がなく direct capture も HTTP 403、SANA-Video 2.5 と PocketRL は arXiv v1 のままで W49 revision/DailyX signal なし、Voxtral AA speech leaderboard は dynamic/static-byte 検証不能、NVIDIA Alpamayo は undated のまま新規 W49 signal なしで、いずれも DROP recheck とし W48 authority のまま保持した。W48 INSPECT Cogentic README は 2026-12-02 の新規 class-group papers 2件が追加されていたため W49 で INSPECT/PARTIAL/CONTEXT として再評価し、proofs/Lean/自動生成帰属は未検証のまま本文から除外した。
  - W48 selected follow-ups: FlashInfer v0.7.6.post1/v0.7.7rc1 と Transformers v5.25.0/v5.25.1/v5.26.0 を fresh in-window 更新として扱い、SGLang v1.0.0 も新規 selected とした。他の W48 selected items は W49 captures に fresh signal がなく再利用していない。W44-W48 artifacts と旧ライン W35-W43 の State/approval は再利用していない。
- Chronology / pre-window boundary: Human editorial rule（窓直前リリースでも窓内の主要議論がある場合は明示的年代境界付きで選択可）を W49 に適用した。W49 で選択した窓前起点項目は `w49-gigachat4-708b` の 1 件のみで、2026-11-26 公開（W49 window 開始 `2026-11-27T18:00:00-05:00` より前）、窓内 DailyX 2026-11-30 議論を根拠に P1 SUPPORTING として選択し、assignment rationale・profile_extensions・package boundaries に明示的境界を保持する。それ以外の selected の Evidence temporal event date は W49 window 内（`2026-11-29`〜`2026-12-04T22:25:32Z`）である。
  - 窓後更新・窓後取得の境界: primary captures は `2026-12-26`（窓後）。Qwen4 model-card の MTP speed に関する 2026-12-07 更新注記、arXiv 2612.07885v2 の 2026-12-09 更新、MiniMax AA page の dynamic 43 vs DailyX 47、Cogentic README captured 2026-12-26 の 2026-12-02 entries を W49 時点の確定事実として扱わない境界を各 Evidence/package に保持する。SGLang v1.0.0 は 2026-12-04T22:25:32Z（W49 cutoff `2026-12-04T18:00:00-05:00` = 23:00Z の直前）で window 内。
- DROP negative space（11; Matrix 非 candidate、Attention/Materiality/Screening に保持）:
  - `w49-december-model-rumors` — official confirmation のない unverified social rumor/speculation。
  - `w49-google-labs-pillowfort` — Google Labs の consumer 2D/3D game-creation 実験で core technical evidence なし。
  - `w49-openai-apple-trade-secret-countersuit` — court filing/company statement のない secondary legal/business reporting。
  - `w49-openai-foundation-frontier-for-all` — $100M nonprofit funding/fellows program で technical artifact/capability delta なし。
  - `w49-openai-revenue-metric-shift` — Bloomberg secondary business journalism で primary memo/OpenAI statement なし。
  - `w49-w48-axios-unreleased-safety-recheck` — W48 HOLD recheck、W49 DailyX 言及なし・direct capture HTTP 403。
  - `w49-w48-nvidia-alpamayo-recheck` — W48 INSPECT recheck、undated のまま新規 W49 signal なし。
  - `w49-w48-pocketrl-recheck` — W48 recheck、arXiv v1 のまま W49 revision/DailyX signal なし。
  - `w49-w48-sana-video-2-5-recheck` — W48 recheck、arXiv v1 のまま W49 revision/DailyX signal なし。
  - `w49-w48-voxtral-aa-speech-recheck` — W48 INSPECT recheck、dynamic page で static-byte 支持なし・W49 signal なし。
  - `w49-weight2shell-claim` — primary paper/reproduction code のない未確認 social claim。

## Evidence status and authority-consumption limits

- Evidence は 29 records（`VERIFIED=22`、`PARTIAL=7`）、Views/Materiality は Matrix 上 `MATERIAL=9`、`CONTEXT=20`、Ledger は 40 rows（`MATERIAL=9`、`CONTEXT=20`、`EXCLUDED=11`）。Completeness は `LIMITED`（`weekly:current-relevance=SATISFIED`、`weekly:technical-significance=LIMITATION`、`weekly:carry-over=LIMITATION`、13 residual limitations、closure null）。
- 技術的重要性の LIMITATION: 主張は primary facts と vendor/project/author/evaluator/employee/company claims に分離したが、技術的主張の多くはベンダー・プロジェクト・著者・評価者・企業による自己報告で、独立再現・外部監査・完全論文/コードはキャプチャ済みバイトにない。ベンダー/プロジェクト/著者の benchmark・性能・価格・安全性・提供範囲主張は self-reported のままである。
- Carry-over の LIMITATION: W48 HOLD/INSPECT/selected follow-ups を W49 の 7 DailyX files と collector/primary captures で再確認したが、W48 dispositions の一部は W49 で新規 signal がなく DROP として処理した。carry-over の全項目を W49 の新規技術成果として扱っておらず、W48/W49 の evidence authority 境界を保持している。
- 権威消費の分離: 一次資料のキャプチャ済みバイトで確認できた事実は `PRIMARY_FACT` に限定し、ベンダー/プロジェクト/著者/評価者/従業員/企業の性能・価格・安全・提供・政策主張は `VENDOR_CLAIM` / `PROJECT_CLAIM` / `AUTHOR_CLAIM` 等として分離した。DailyX の social observation は技術 Evidence authority に昇格せず、`SOCIAL_OBSERVATION` または調査文脈に留めた。キャプチャ済みバイトに独立再現は存在しない。
- Residual limitations（Completeness に記録済み 13 件、要旨）:
  1. DailyX は `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY` であり、social-only claims を技術 Evidence authority として扱っていない。
  2. DailyX の 07:00 JST observation window は W49 cutoff の `2026-12-05 08:00 JST` より 1 時間前に終了し、`07:00-08:00 JST` のギャップは DailyX でカバーされない。`2026-12-06` の post-cutoff corpus は使用していない。
  3. Primary captures は `2026-12-26` に窓後取得。chronology は page/RSS/API/Atom metadata と DailyX observation に基づき、一部に窓後更新/entry を含む（Qwen4 model-card 2026-12-07 MTP注記、arXiv 2612.07885v2 2026-12-09更新、MiniMax AA dynamic 43 vs DailyX 47、Cogentic README 2026-12-02 entries captured 2026-12-26）。
  4. Primary/official URL 失敗: Fujitsu global.fujitsu 公式ページは英語・日本語とも HTTP 429/Vercel challenge（同一公式リリース PDF を Nikkei Press Room 経由で取得）、最初の GlobeNewswire NVIDIA Israel capture は HTTP 403（公式 NVIDIA newsroom fallback）、W48 Axios direct URL は W49 でも HTTP 403。
  5. Vendor/project/evaluator/author の benchmark・throughput・pricing・availability・safety・performance claims は self-reported で、キャプチャ済みバイトに独立再現はない。
  6. arXiv items（2612.07885、2612.01902、2612.06851、2611.40469）は abstract/Atom level のみの verification で、full papers、code、独立再現は未取得。
  7. Anthropic lattice cryptography は paper first pages/abstract・implementation notes・README のみで検証し、full 283-page proofs と Lean build/comparator は監査・実行しておらず、暗号への影響は captured text が明示する通り asymptotic/impractical for deployed ML-KEM/ML-DSA。
  8. Anthropic alignment-review excerpts は Anthropic employees による self-reported で non-representative/redacted、外部 audit ではない。Dario Amodei と OpenAI essays は policy/self-report statements で technical validation なし。
  9. MiniMax M4 は weights closed at launch、Artificial Analysis page は窓後取得で dynamic な score/pricing values（43 vs DailyX 47）のため `INSPECT/PARTIAL/CONTEXT` のまま。
  10. Telegram Dictator は product page が undated で security isolation/permission claims は project-reported、独立 audit なし（W49 では未採用 HOLD）。
  11. GigaChat 4 708B-A41B は 2026-11-26 に W49 window 前に公開、explicit pre-window chronology boundary と in-window DailyX discussion 付きでのみ扱った。
  12. W48 HOLD/INSPECT rechecks（Axios、SANA-Video 2.5、PocketRL、Voxtral AA、NVIDIA Alpamayo）は新規 W49 signal なしで W48 authority のまま。Cogentic README の 2026-12-02 entries は README-only/INSPECT のまま。
  13. Negative-space items は昇格させず DROP した（OpenAI Foundation Frontier for All、Google Labs Pillowfort、December model-release rumors、Weight2Shell、Bloomberg OpenAI revenue-metric report、reported OpenAI/Apple trade-secret countersuit）。
- Selected `PARTIAL` 項目（Anthropic lattice cryptography、KVSeal、PickPack、非同期エージェント汚染、ARC-AGIエージェント）は abstract/README/partial-source の限界を保持し、各 package の `boundaries` に Matrix row の `remaining_boundaries` を自動 union している。Non-selected `HOLD`（3 件）と `INSPECT`（2 件）、Screening `DROP`（11 件）は本論の main claims から除外し、各 package の結論へ混入させない。

## Full candidate/disposition map

Matrix candidates 29（Evidence 由来; すべて `candidate-selection-v2.json` でちょうど 1 回ずつ処分）: `SELECTED=24`（`PRIMARY=9`、`SUPPORTING=15`）、`HOLD=3`、`INSPECT=2`、`REJECT=0`。

### Selected candidates by Architecture package

- `P1-frontier-open-weight-models` — 「フロンティア・オープンウェイトモデルとフレームワーク統合」
  - `PRIMARY`: `w49-amazon-ergo`（Amazon Ergo; MATERIAL/VERIFIED）、`w49-qwen4-35b-a3b`（Qwen4-35B-A3B; MATERIAL/VERIFIED）
  - `SUPPORTING`: `w49-transformers-v5-25-26`（Hugging Face Transformers v5.25.0/v5.25.1/v5.26.0; CONTEXT/VERIFIED）、`w49-gigachat4-708b`（GigaChat 4 708B-A41B; CONTEXT/VERIFIED、pre-window 2026-11-26 + in-window DailyX 2026-11-30）
- `P2-inference-serving-infrastructure` — 「推論・サービング基盤と計算インフラ」
  - `PRIMARY`: `w49-fujitsu-photon-35b`（Fujitsu Kozuchi PHOTON 35B A3B; MATERIAL/VERIFIED）、`w49-sglang-v1-0-0`（SGLang v1.0.0; MATERIAL/VERIFIED）
  - `SUPPORTING`: `w49-flashinfer-v0-7-6-post1-v0-7-7rc1`（FlashInfer v0.7.7rc1/v0.7.6.post1; CONTEXT/VERIFIED）、`w49-amazon-bedrock-gateway`（Amazon Bedrock Gateway; CONTEXT/VERIFIED）、`w49-arxiv-2611-40469-kvseal`（KVSeal; CONTEXT/PARTIAL、abstract-only）、`w49-arxiv-2612-01902-pickpack`（PickPack; CONTEXT/PARTIAL、abstract-only）
- `P3-multimodal-audio-vision` — 「マルチモーダルモデルと音声・画像生成」
  - `PRIMARY`: `w49-gemini-4-live-translate`（Gemini 4 Live / Gemini 4 Live Translate; MATERIAL/VERIFIED）、`w49-mistral-clipstral`（Mistral Multimodal Embed / Clipstral; MATERIAL/VERIFIED）
  - `SUPPORTING`: `w49-microsoft-mai-transcribe-2-5`（Microsoft MAI-Transcribe-2.5; CONTEXT/VERIFIED）、`w49-nvidia-visualcreation`（NVIDIA Nemotron-Labs-VisualCreation / Image-30B-A3B; CONTEXT/VERIFIED）
- `P4-ai-for-science-health` — 「AI for scienceと医療・創薬モデル」
  - `PRIMARY`: `w49-google-medgemma-2`（MedGemma 2; MATERIAL/VERIFIED）、`w49-google-cellgemma`（CellGemma; MATERIAL/VERIFIED）
  - `SUPPORTING`: なし
- `P5-safety-security-governance` — 「AI安全性・暗号・セキュリティとガバナンス」
  - `PRIMARY`: `w49-anthropic-lattice-cryptography`（Galactic quasi-polynomial quantum algorithms for integral and module lattices; MATERIAL/PARTIAL、abstract/README限定）
  - `SUPPORTING`: `w49-pqc-joint-statement`（Joint statement on transition to post-quantum cryptography; CONTEXT/VERIFIED）、`w49-anthropic-alignment-review-excerpt`（Anthropic internal adversarial review excerpts of the August 2026 Risk Report; CONTEXT/VERIFIED）、`w49-dario-pace-frontier-part-2`（Dario Amodei: We Must Pace the Frontier, Part 2; CONTEXT/VERIFIED）、`w49-openai-people-must-remain-in-control`（OpenAI: People must remain in control of the future; CONTEXT/VERIFIED）、`w49-openai-how-we-measure-alignment`（OpenAI: How we measure alignment; CONTEXT/VERIFIED）、`w49-arxiv-2612-06851-async-agentic-poisoning`（Asynchronous Agentic Poisoning; CONTEXT/PARTIAL、abstract-only）、`w49-arxiv-2612-07885-arc-agi-agents`（No Silver Bullets for Top-Ranked ARC-AGI-2 & 3 Agents; CONTEXT/PARTIAL、abstract-only、v2 2026-12-09）

### Non-selected Matrix candidates（main claims から除外、`architecture_usage=NONE`）

- `HOLD`: `w49-nvidia-israel-ai-factories`（NVIDIA and partners Israel AI-factory buildout; CONTEXT/VERIFIED）— 200,000+ Blackwell/Rubin GPU を 2030 年までに段階導入する forward-looking NVIDIA/partner plan で、W49 の delivered technical artifact ではない。最初の GlobeNewswire capture は HTTP 403（公式 NVIDIA newsroom fallback）。watchlist infrastructure context として HOLD し本文から除外する。
- `HOLD`: `w49-nvidia-nemotron-4`（NVIDIA Nemotron 4 open model family; CONTEXT/VERIFIED）— Nemotron 4 Super は early 2027 目標で W49 時点で未提供。性能・時期・architecture claims は NVIDIA 報告で独立検証なし。roadmap watchlist context として HOLD し本文から除外する。
- `HOLD`: `w49-telegram-dictator`（Telegram Dictator; CONTEXT/VERIFIED）— macOS の isolated Linux VM agent で Allow/Ask/Never permissions と MIT repository を説明するが、product page は undated で exact release timing は DailyX/Verge 依拠、security isolation/permission claims は project-reported で独立 audit なし。local-agent watchlist context として HOLD し本文から除外する。
- `INSPECT`: `w49-minimax-m4`（MiniMax M4; CONTEXT/PARTIAL）— Artificial Analysis page は窓後取得で dynamic、W49 窓内 DailyX citation と値が異なり（47 vs 43）、weights は launch 時 closed。exact W49-time scores/pricing 未確立のため inspection 前に選択せず本文から除外する。
- `INSPECT`: `w49-w48-cogentic-papers-recheck`（Google Research Cogentic papers (2026-12-02 addition); CONTEXT/PARTIAL）— captured README は 2026-12-02 の class-group papers 2件と link paths を列挙するが、PDFs・proofs・Lean status・automated-generation attribution は未検証。W48 INSPECT recheck として本文から除外する。

### Screening DROP candidates（11; Matrix 非 candidate、Attention/Materiality に保持）

- `w49-december-model-rumors` — official confirmation のない unverified social rumor/speculation。
- `w49-google-labs-pillowfort` — consumer Google Labs 2D/3D game-creation 実験で core technical evidence なし。
- `w49-openai-apple-trade-secret-countersuit` — court filing/company statement のない secondary legal/business reporting。
- `w49-openai-foundation-frontier-for-all` — $100M nonprofit funding/fellows program で technical artifact/capability delta なし。
- `w49-openai-revenue-metric-shift` — Bloomberg secondary business journalism、primary memo/OpenAI statement なし。
- `w49-w48-axios-unreleased-safety-recheck` — W48 HOLD recheck、W49 DailyX 言及なし・direct capture HTTP 403。
- `w49-w48-nvidia-alpamayo-recheck` — W48 INSPECT recheck、page undated のまま新規 W49 signal なし。
- `w49-w48-pocketrl-recheck` — W48 recheck、arXiv v1 のまま W49 revision/DailyX signal なし。
- `w49-w48-sana-video-2-5-recheck` — W48 recheck、arXiv v1 のまま W49 revision/DailyX signal なし。
- `w49-w48-voxtral-aa-speech-recheck` — W48 INSPECT recheck、dynamic page で static-byte 支持なし。
- `w49-weight2shell-claim` — primary paper/reproduction code のない未確認 social claim。

Architecture Review Attention summary: 29 items（`MATERIALITY:EXCLUDED=11`、`SCREENING:DROP=11`、`SCREENING:INSPECT=2`、`SELECTION:HOLD=3`、`SELECTION:INSPECT=2`）、limit 50、shown_count 29、truncated なし。

## Editorial thesis and package order

Editorial thesis: 2026-W49は、Amazon Ergo（1.1T total/55B active・1M文脈のオープンウェイトMoE）とAlibaba Qwen4-35B-A3B（Apache 2.0・ハイブリッドGDN+Qwen Sparse Attention・1M文脈のマルチモーダルMoE）がフロンティア/オープンウェイトモデルの存在感を示し、Transformers v5.25/5.26の統合と、窓直前2026-11-26公開のGigaChat 4 708B-A41B（窓内DailyX議論あり・明示的年代境界付き）がその周辺を補った週である。推論・サービング基盤ではFujitsu Kozuchi PHOTON 35B A3B（階層変換アーキテクチャと独自35Bモデル）とSGLang v1.0.0（Rust router/frontendとプロトコル整理）が主軸となり、FlashInfer v0.7.7rc1/v0.7.6.post1、Amazon Bedrock Gateway preview、長コンテキストKV-cache/疎注意研究（KVSeal、PickPack）が補助文脈を提供した。マルチモーダルではGoogle Gemini 4 Live / Gemini 4 Live Translate（低遅延音声・70+言語翻訳）とMistral Clipstral（画像・動画・多言語テキスト統合のApache 2.0埋め込みモデル）が主軸で、Microsoft MAI-Transcribe-2.5とNVIDIA Nemotron-Labs-Image-30B-A3Bが音声・画像の補助文脈となった。AI for scienceと医療ではGoogle MedGemma 2（26B MoE/E4B医療モデル）とGoogle DeepMind CellGemma（564M+細胞状態で学習した生物学的基盤モデル）が、オープンウェイトと実利用可能性を軸に並んだ。安全性・暗号・ガバナンスではAnthropicの格子暗号研究（galactic/asymptoticでML-KEM/ML-DSAには実用的でないと明記、PARTIAL Evidence）を主軸に、PQC共同声明、Anthropicの内部敵対的レビュー抜粋、Dario AmodeiとOpenAIの政策・評価方法論、非同期エージェント汚染とARC-AGIエージェント研究が、いずれも報告主体・未独立検証・abstract-levelの境界付きで並ぶ。これらはベンダー・プロジェクト・著者・共同体・評価者による報告が中心で、独立再現・外部監査・完全論文/コードは限定的であり、Completenessのtechnical-significance/carry-over LIMITATIONを保持する。HOLD（NVIDIA Israel AI factories、NVIDIA Nemotron 4、Telegram Dictator）、INSPECT（MiniMax M4、Cogentic papers recheck）、Screening DROPのnegative spaceを本論の主要結論へ入れず、記事末尾・参考文献前に全5パッケージを横断して今週の技術変化と実務・検証への含意をまとめる「今週の総括」を必ず置き、承認済みProfile Synthesisのcurrent_interpretationを用いる。

Package order（`drafting_order` 1–5、unique）:

1. `P1-frontier-open-weight-models` — フロンティア・オープンウェイトモデルとフレームワーク統合
2. `P2-inference-serving-infrastructure` — 推論・サービング基盤と計算インフラ
3. `P3-multimodal-audio-vision` — マルチモーダルモデルと音声・画像生成
4. `P4-ai-for-science-health` — AI for scienceと医療・創薬モデル
5. `P5-safety-security-governance` — AI安全性・暗号・セキュリティとガバナンス

Closing summary requirement（Architecture の canonical fields）:

- `profile_extensions.weekly_closing_summary`: `{"required": true, "source": "profile_synthesis.current_interpretation"}`
- `publication_extensions.closing_summary`: `{"required": true, "heading": "今週の総括", "placement": "after_body_before_references"}`
- 記事は本文末尾・参考文献前に、全 5 パッケージを通覧し承認済み Profile Synthesis の `current_interpretation` を用いる「今週の総括」を必ず置く。この要件は `editorial_thesis`、`architecture_goals`、`page_plan.notes` に反映済みである。

## Page and section allocation

- Page plan: `target_pages=18`、`max_pages=24`。
- Proposed allocation emphasis: P1 約4ページ、P2 約4ページ、P3 約3ページ、P4 約3ページ、P5 約4ページを目安とし、cover/contents/chronology/references と必須の「今週の総括」を 18ページ target（soft）・24ページ maximum の枠内で配分する。
- Section labels（`publication_extensions.section_label`）: P1「フロンティア・オープンウェイトモデル」; P2「推論・サービング・インフラ」; P3「マルチモーダル・音声・画像」; P4「AI for science・医療」; P5「安全性・暗号・ガバナンス」。
- 24 selected candidates はすべて 1 パッケージに PRIMARY または SUPPORTING としてちょうど 1 回配置。19 の `must_cover_requirements`（P1 4、P2 4、P3 4、P4 3、P5 4）が5パッケージをカバーし、各 package の `boundaries` は選択 candidate の Matrix `remaining_boundaries` をすべて自動 union 済み（P1:16、P2:18、P3:15、P4:7、P5:25 boundary strings）。

## Materially plausible alternative architectures considered

1. 4パッケージへ統合する案（P1フロンティア+推論・サービング、P2マルチモーダル+医療、P3安全性・暗号、P4 AI for science+エージェント）: 推論・サービング基盤の環境依存境界、医療/生物の学術パートナー報告、暗号・政策・エージェント研究の主張主体が混在し、各領域の Evidence 境界が圧縮されるため却下。5パッケージで各領域の主張主体と未取得資料境界を明確に保つ。
2. 6パッケージ案として P5 を「暗号・PQC政策」と「AI安全性・評価・エージェント研究」に分割する案: 後者が MATERIAL primary を持たず supporting のみになり、独立 package にするには anchor が薄いため却下。Anthropic格子暗号を research anchor に据え、政策・評価・エージェント研究を supporting に置く現行構成を選択。
3. 6パッケージ案として P3 を「音声/翻訳」と「画像/埋め込み」に分割する案: 各 package の anchor が 1 つずつに細分され、MAI-Transcribe と NVIDIA Image の補助文脈も分散するため却下。P3 内で Gemini/Clipstral を PRIMARY、MAI/NVIDIA Image を SUPPORTING に保つ。
4. `w49-nvidia-nemotron-4`、`w49-nvidia-israel-ai-factories`、`w49-telegram-dictator` を SELECTED SUPPORTING として本文に含める案: いずれも未提供 roadmap・2030年までの将来計画・undated product page という chronology/availability の弱さがあり、本文に入れると delivered artifact と混同しやすいため却下。3件を HOLD として watchlist に置き main claims から除外した。
5. `w49-minimax-m4` と `w49-w48-cogentic-papers-recheck` を INSPECT ではなく SELECTED SUPPORTING にする案: 前者は dynamic post-window AA 値（47 vs 43）と closed weights、後者は README-only で proofs/Lean 未検証のため、W49 の確立した Evidence として本文に置くには弱い。両者を INSPECT のまま本文から除外した。
6. Anthropic格子暗号を P4（AI for science・医療）に置き、P5 を政策・エージェントの supporting-only package にする案: P5 の暗号/セキュリティ/政策の連関（PQC共同声明、Alignment review、政策文書）が薄まり、P5 に primary anchor がなくなるため却下。暗号研究を P5 の主軸に置き、PQC・安全性文書・エージェント研究を同じ security/governance 文脈にまとめた。
7. `w49-nvidia-visualcreation` を P1（オープンウェイトモデル）に置く案: 画像生成モデルとして P3 のマルチモーダル文脈（Gemini/Clipstral/MAI）と並べる方が capability/ライセンス境界が揃うため P3 SUPPORTING を選択した。
8. 単一リード構成（Amazon Ergo や Anthropic格子暗号を主軸に据える案）: 推論・サービング、マルチモーダル、医療・生命科学、暗号・ガバナンスの Evidence が側面に圧縮され、週全体の技術変化と実務含意のバランスを失うため却下。

## Known limitations and risks

- Completeness は `LIMITED` で、`weekly:technical-significance` と `weekly:carry-over` は `LIMITATION` のままである。技術的主張の大半は vendor/project/author/evaluator/employee/company 報告で独立再現・外部監査・完全論文/コードがなく、carry-over も W48 dispositions の一部を W49 新規成果へ昇格させず DROP として処理している。この限定を `SATISFIED` と扱わず、drafting でも保持する必要がある。
- フロンティア/オープンウェイト固有の境界: Ergo は独自 Amazon Ergo Open-Weights License（OSI非承認・acceptable-use policy付き）、benchmark/throughput/pricing/availability は Amazon 報告で独立再現なし。Qwen4-35B-A3B は補助 n-gram/PLE/MTP を含むパラメータ数、ベンチマーク/day-0対応はベンダー/プロジェクト報告、model card に 2026-12-07（cutoff後）の MTP 速度注記（main weights 不変）。GigaChat 4 は 2026-11-26 の窓前公開で Sber 報告のみ。Transformers 対応は品質/ベンチマークを保証しない。
- 推論・サービング固有の境界: Fujitsu は official URL HTTP 429/Vercel challenge のため Nikkei Press Room 経由の同一公式 PDF を使用し、数値は特定 PRIMERGY/NVIDIA B300 環境（4x B300、15:1入出力、90% KV-hit）のベンダー測定で独立再現なし、weight公開/ライセンス/パラメータ活性は未完全確認。SGLang v1.0.0 は cutoff 直前（22:25:32Z）の major version で起動コマンド変更リスク、数値は project-reported。FlashInfer は prerelease/changelog-only、Bedrock Gateway は preview/早期結果。KVSeal と PickPack は abstract-only PARTIAL で完全論文/コード/独立再現なし。
- マルチモーダル固有の境界: Gemini の latency/benchmark/voice 数値は Google 報告で独立測定なし、proactive video/custom voice は preview/tiered、eyewear は将来予定、post-window capture。Clipstral は 1.2B/1.24B の近似差、benchmark は Mistral 報告。MAI-Transcribe は Microsoft 報告の preview で独立 leaderboard/完全 model card なし。NVIDIA Image-30B-A3B は非商用研究評価ライセンス、VisualCreation harness/VisionCode 未公開、benchmark は project-reported、4x H100 例。
- AI for science・医療固有の境界: MedGemma 2 は Google 報告の臨床/普及/benchmark 主張で独立臨床検証・正確なライセンス詳細未完全取得、developer foundation model で規制臨床デバイスではない。CellGemma は Google DeepMind/学術パートナー報告の性能・wet-lab 検証で独立再現なし、blog は例示で完全 model card/benchmark 監査ではなく生物的/臨床的適用性は未検証。
- 安全性・暗号・ガバナンス固有の境界: Anthropic 格子暗号は PARTIAL Evidence で abstract/title/contents/README のみ、full 283-page proofs・Lean build/comparator 未監査・未実行、数学的新規性/証明正しさは著者報告、暗号影響は galactic/asymptotic で ML-KEM/ML-DSA には非実用的、DailyX は独立検証でない。PQC 共同声明は position のみで実装/audit なし、2026-12-05 の後続文書は cutoff 後で除外。Anthropic alignment review は従業員作成の非代表・redacted 自己評価。Dario/OpenAI 文書は政策提案・自己報告で独立検証/定量データ/audit なし。非同期エージェント汚染・ARC-AGI 研究は abstract-only PARTIAL で独立再現なし、ARC-AGI v2 は 2026-12-09 更新。
- 年代・取得境界: DailyX は 07:00 JST observation window が W49 cutoff 08:00 JST より 1 時間早く終了し、07:00-08:00 JST のギャップをカバーしない。`2026-12-06` post-cutoff corpus は未使用。Primary captures は 2026-12-26 に窓後取得で、Qwen4 docs（2026-12-07）、arXiv 2612.07885v2（2026-12-09）、MiniMax AA（dynamic 43 vs 47）、Cogentic README（2026-12-02 entries captured 2026-12-26）など窓後更新を含む。Fujitsu official URL 429、GlobeNewswire NVIDIA Israel 403、Axios 403 は truthfully 記録済み。
- HOLD/INSPECT/DROP の扱い: HOLD 3件（NVIDIA Israel AI factories、NVIDIA Nemotron 4、Telegram Dictator）、INSPECT 2件（MiniMax M4、Cogentic papers recheck）、Screening DROP 11件（negative space）を main claims に混入させない境界を drafting 時に維持する必要がある。各 package の自動 union 済み Evidence boundaries を落とさないリスクがある。
- まだ Publication PDF / Publication Preview Candidate は構築していない。PDF toolchain・exact-byte preview・reader-facing QA は後段の義務であり、本段階の Architecture は `PROPOSED`、Human `ARCHITECTURE_REVIEW` は `PENDING`、Publication Preview は `pending` のままである。5パッケージ・18ページ target（max 24）は soft plan であり、drafting 時にページ配分と主張密度を調整する必要がある。

## Editorial recommendation

Deterministic readiness は `READY_FOR_ARCHITECTURE_REVIEW` だった。`EVIDENCE_REVIEWED` と `SELECTION_COMPLETE` の stage validation reports は PASS。exact reviewed commit `c1ae377e9c1498374865447937f9932c23a46557` に対して Human が `ARCHITECTURE_REVIEW` を `APPROVED` し、canonical Human Gate tooling で記録済みである。承認後の Production State は `ARCHITECTURE_ESTABLISHED`（`human_gates.architecture_review=approved`、`human_gates.publication_preview=pending`、`human_gate_provenance.publication_preview=null`、`next_action=stage:drafting-synthesis`）、Architecture は `PROPOSED`（`human_review` 未記入、`selected_exceptions=[]`）のまま、closing summary の canonical fields（`profile_extensions.weekly_closing_summary` と `publication_extensions.closing_summary`）を保持している。Drafting/Synthesis はこれから開始し、Publication Preview は開始・承認していない。

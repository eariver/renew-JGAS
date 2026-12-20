# Architecture Human-review dossier 補足 — W34／SP-efficient-llm-2026（R2への現況supplement、承認要求なし）

2026-12-03。Human向け実質補足。R2 dossierへのsupplementであり、R2・旧canonical理由の書換え・再検証ではない。配置（W34 45/5、SP 130/9）は不変。本書の新規判断はRootに属し、独立review pending、Human決定なし。現時点で`APPROVED`を求めない。tool開示：`apply_patch`不在のため`write`で新規作成、既存改変なし。

旧生成canonical理由は歴史的生成文のまま保存し、黙って修復・再承認しない。本書はNEW supervisory説明であり、後にheld claimをDraft等で使う場合は本補足の引用では足りず、正規の上流改訂（Evidence→Selection→Architecture）が必要。

## 1. Exact review identity（共通＋版別）

- 共通source（機械権威に委譲、全文転記しない）：`deaa`（親e59、tree 7aa、d591 corrigendum拘束）。full値は`../rephase-1-stage-validation-scaling-repair-20261123/source-packaging/final-20261127T141000Z/source-identity.txt`、`final-implementation-review-machine.json`、`terminal-comparison-20261202T120000Z/mechanical-generated-hashes.json`を引く。本書はshort prefixのみ。
- 実instance：`.rephase-1-editorial-runtime/stage-validation-scaling-real-20261125T120751Z/candidate-work`。両State `ARCHITECTURE_ESTABLISHED`、`ARCHITECTURE_REVIEW / HUMAN_GATE_REACHED`、history 6（init480×3＋e84＋deaa×2）。Profiles repinなし、PREARCH own-epoch維持、製品7+7不変（d591生成物をdeaaがcarry、12/2 advanceはState/CPのみ変更）。
- 版別終端（fullは機械権威のみ）：W34 State `d85895…`／CP `8e2142a7…`、SP State `f8ca30…`／CP `02469e63…`、Selection CP各1＋Architecture report各1＋review入力r2/Architecture受理（r1 OBJECT失敗保存）。Human Gates pending、provenance nullは正しいreview前状態でありdefectではない。
- **正式reviewed commitは未成立**。reconstruct Commit、source-only deaa、終端未commit成果物、正準reviewed commit、将来request/approval commitは別物。将来のexact-bound提示には別途durable snapshot＋到達性が必要（本packet durable plan管轄）。本書は提示権限を与えない。

## 2. Research coverage

- W34：Discovery 439、Screening 439、Evidence 409、Views 409、Ledger 439。Window `[2026-08-14T22:00Z, 08-21T22:00Z)`。770 inventory（shown50／overflow720、risk55）はreviewer DATAで正準attention生成ではない。約293 hash-onlyは未読のままPASS主張なし、720 overflowは列挙のみで全文意味読了としない。R2限定を維持する限りbounded。
- SP：Matrix 160（130＝14＋116、30 HOLD）＋5 EXCLUDED、Ledger 165、Attention 65/50/15。116 SUPPORTINGはbackgroundとしての限定利用であり、その数や配置からcoverageの十分性を推論しない。重要な未読内容を必要とする主張は追加の検討なしに掲載しない。
- 残余unread個別に別coreなしとは主張しない。一括再読は要求しない。

## 3. Evidence quality（AUTHOR_CLAIM parity、優劣rankingなし）

7紙はいずれもAUTHOR_CLAIM・maker-reported・独立再現なし・有意性/holdout監査なし・W34 deployment昇格なし。`PRIMARY_OFFICIAL`結合を消費証明としない。`method-without-deployment`単独ではHOLD/SELECTを区別しない。

- 19534 AEGIS：federated gradient-inversion防御、triple-channel＋Theorems 1-3言明（Appendix証明・Lean言及はpaper-stated、独立検証なし）。11 LLMs×6 benchmarks、ROUGE-1 ≥0.87→≤0.005・≥99% reduction主張、PPL維持主張、Table II 2ch/full比較。VII-B＋Remark 5でsingle-client single-step FedSGD限定、multi-step/collusion/repeated-round/active-server未評価、no (ε,δ)-DP、最適化系GIA・robust-PCA・cross-round集約の非coverage、coarse pilot calibration、robust-PCA lower bound future work、dense flood cost・single seed 42を明示。コードはcaptured bytesにretrievableなown-code linkなし、将来MIT release promiseは未検証（`no code exists`と断定しない）。
- 21095 TrustworthyRAG：NLI＋5-signal＋Trust Index `T=0.4F+0.35C+0.25(1-P)`。TruthfulQA 91%/precision 100%/injection recall 100%、in-place edit hard、ROC-AUC 0.73-0.81、secure-coding F1 92%、40% mixed-strategy ceiling、17s async、rule-based scope・domain-shift要calibration・detection-before-generation限定をDiscussionに明示（dedicated Limitations見出しなしのheading観察に留めず本文boundsを引用）。コードlinkの記載あり（retrievability未検証）、ICSEA 2026 camera-readyはauthor-stated（proceedings独立確認なし）。
- 18591 BudgetDoc/DRB：360 base（120×3）×25 configs＝9000 pairs、5 frontier models。DRB ~1B（SigLIP-2＋Qwen3-0.6B）7-class F1 0.753。9/15 configsでmax-budget同等以上＋5.2-99%削減主張（GPT極端）、Gemini transfer可・GPT large F1 loss・cross-family限界。Limitations 3点（新provider要calibration sample、document-only、scanning latency overhead）。`released`記載ありもretrievable linkなし（未検証）。License CC BY-NC-SA。
- 選定15127：AgentSysBench 10 apps＋instrumentation、non-LLM dominance・28GB・32x・29-40%等のmaker測定。`will be released as open source` promiseもretrievable own-code linkなし（9 github hitsは引用）。dedicated Limitations見出しなし。
- 選定16096：MuSiQue/HippoRAG-2 license監査＋cost model、§6 Limitationsあり、own harness＋github＋Zenodo DOIの記載あり。リンク存在は取得・再現の証明ではなく、他紙との透明性rankingや選定ruleにしない。
- 選定18389：2 scaffolds×4 models、max 6.7pp drop・6/16 significant・jagged frontier、own code記載あり、dedicated Limitations見出しなし。
- 選定21100：test-time safety（evidence-generation＋rewrite-routing）、`does not provide formal robustness guarantee`を明示、local-MLLM/evidence-card依存・routing loss・single-turn scopeを明示、CC BY 4.0、own-code linkはcaptured bytesに見当たらず（HF model linksのみ）。19534のformal channel主張（非coverage付き）と21100のno-formal-guaranteeはどちらも独立証明なしに対比 rankingしない。

## 4. Major candidate map（不変）

- W34：SELECTED 45（PRIMARY 24全VERIFIED／SUPPORTING 21＝PARTIAL15＋VERIFIED6）、単一配置・重複/HOLD混入なし。P1 7+5、P2 8+5、P3 2+6、P4 4+4、P5 3+1。15127・18389はP2、16096はP1 sidebar、21100はP4 note。
- SP：SELECTED 130（PRIMARY 14正確に1配置 p4×5/p5×5/p6×1/p7×1/p9×2＋SUPPORTING 116 1以上、HOLD 30無配置、`selected_exceptions []`）。9 packages最小covering。

## 5. Negative-space／omission（代替検討の核心）

旧canonical HOLD文言（汎用`no deployment/maker-reported/overlaps without displacing`）は選別基準にならないため、本書のRoot判断が優先する。新規SELECT/DROPはしない。

| 候補 | 検討したplausible代替 | Root判断と具体理由（§4） |
|---|---|---|
| 19534 AEGIS | P4 second privacy note（21100 ReFrameと並列） | HOLD。federated-training single-client/single-step gradient privacyは、P4のoperational exposures・test-time assistant safety中心とは別training threat model。channel保証・no-DP/非coverage・calibration caveatsの説明には独自の実質記述が要り、tiny companionではReFrameの明示nonguaranteed test-time defenseとの誤比較を招く。既存test-time roleは21100に残す。formal主張・コード有無はstrength ranking・却下ruleにしない。 |
| 21095 TrustworthyRAG | P1 retrieval-reliability sidebarまたはP4 poisoning note | HOLD。P1 16096はbuyer licensing/cost制約、P4 21100は選定test-time safety illustration。TrustworthyRAGは第三の評価問い（poisoned retrieved context検出、entity-swap限界、rule-based scope、mixed-strategy ceiling、async latency）を導入。detector scoreはattack-prevention主張ではない。bridgeはplausibleだが両者の説明jobを置換せず、専用RAG evaluation比較に留め5番目のcondensed noteにしない。venue/codeは選定を決めない。 |
| 18591 BudgetDoc/DRB | cost-estimation sidebar（15127/16096の置換・追加） | HOLD。issueはcross-application agent bottlenecks（15127）とpurchasing/licence economics（16096）を優先。document-layout-driven budget estimationはprovider calibration・cross-family/F1 trade-offs・scanning overheadを伴い、同じ説明を供給しない。validなnarrower routing-policy代替であり、deployment失敗・劣位ではない。meaningful noteには別document-inference scopeが要り、present general-cost narrativeでの無条件99% savingにしない。 |

- KEV：feed 1695件、`catalogVersion 2026.09.04`、`dateReleased 2026-09-04`（W34後snapshot）。`dateAdded`はdate-only（時刻なし）で、08-21 Zimbraの22:00Z終端との前後関係はindeterminable。正しくは**8 determinably in-window（08-17〜08-20）＋1 date-ambiguous（08-21 Zimbra、時刻不明）**。`dateAdded`はcatalog-addition日でありvulnerability発生・exploitation日ではない（curationとoccurrenceを混同しない）。
- 消費：**1 consumed（Ray CVE-2025-62593、VERIFIED catalog delta）／8 outside matrix**。8件をHOLD rowsと呼ばない。内訳：08-18 IKE／VMware／SharePoint／macOS、08-19 MLflow SSRF、08-20 TrueConf×2、08-21 Zimbra。MLflow SSRF（CWE-918、triage No、ransomware Unknown、notes PR/issue）はAI-infra adjacentなcatalog-only例としてRay（CWE-94/352、triage Yes）とvuln class・triageが異なり、VERIFIED核を置換せずP4 peripheral note候補に留まる。本issueはRayをoperational-risk説明に使い、MLflowを本issueからomitし機会として記録、completeness/no-importance主張なし。IKE/VMware/SharePoint/macOS/TrueConf/Zimbraはcaptured feed fields上generative-AI link不成立のperipheral omissionsとして開示し、個別fetchで不存在証明しない。`forensicTriage`/`ransomware`はfeed fieldでありseverity/dismissal ruleにしない。
- MSRC 2717BはJS shellのみでCVE bytesなし。Varonis 265189B researcher bodyでchain・Aug 18 patches・no exploitation・Personal/M365 scopeをVERIFIED researcher、全体PARTIAL、vendor severity/scopeはresearcher-attributedのまま。nonblocker。
- 残り~293 hash-only／720 overflowは未reviewのまま。risk-directedな代替検討は上記を尽くし、universal negativeを証明しない。

## 6. Editorial thesis（SP §6は本書がcontrolling）

- W34：配布と統治の週。VERIFIED 30核＋vendor PARTIAL/VERIFIED box＋紙box。表題化・配備主張なし。
- SP（旧dossier §6の`measured effects established as-of／NOT FOUND／all values bound`は撤回し本書が優先、§4＋review §3が支配）：**editorial co-design arrangement（dense→compute/memory/generation/waste削減）、PRIMARY editorial roles＋SUPPORTING backgroundであり、universal measured-effect proofではない**。数値はPR-reported／vendor-reported／section-scoped AUTHOR_CLAIMのままquarantine＋outstanding ablations。D165はexistenceのみ（PR27742 merged 65 commits/28 files、2026-08-27）＋PR-scoped数値、correctness/rebuild証明ではない。D032はlaunch announcement narrow（DSA debut・50%+ cut・artifact identities）のみ、mechanism証明ではない。SUPPORTING 116はbackground/conditionsのみでunconsumed equations/per-figure引用不可。RLCD/benchmark/calibration/独立再現はO10 LIMITATIONのまま、D142 body NOT_ACQUIRED/UNKNOWN（summary-scopeのみ）、vLLM pinned-09-20 NOT verified、AIPerf distinct open、per-figure/version pins outstanding（将来Draft check要、boundariesでprovedとしない）。stated scopeを超えるcross-model/version/benchmark/date/harness比較を暗示しない。

## 7. Architecture packages

- W34：P1→P5順序、P3 trio締め編集判断、箱は5内提示、must_cover/boundaries継承。held 3の追加はexplanatory focusの選択として見送り、劣位・失敗の烙印ではない。
- SP：9 packages最小covering（O01-15過不足なし、`selected_exceptions []`）。boundariesはdescriptiveで将来Draft enforceのproved constraintとしない。

## 8. Page配分

- W34：14＋1＝15 target正、max16 slack合計1（package 0.5許容は合計0.5ではない）。15pp未描画・未製本はArchitecture判断の条件ではなく、将来build/Previewの問題。
- SP：60/75（14×~1pp＋116×~0.3pp＋overhead）。formal trigger不適用、voluntary dense評価のみ、116 over-citation riskは将来Draft check必須。

## 9. Counterfactual alternatives

- VERIFIED核の置換はreviewed scopeでplausibleでない（held紙はBedrock・Sol promo・Alipay・Payments・Slack等のvendor deltasを置換しない）。
- note-levelのplausible代替（19534 P4 second note／21095 P1-P4 bridge／18591 P1 sidebar追加）はSol選択事項として記録し、reviewer ordering・auto select/drop・優劣rankingをしない。generic `overlaps without displacing VERIFIED`は選定紙にも当てはまり選定基準にしない。
- universal「captured bodyは決して別coreを支持しない」は主張しない。新規generic review cycleを新設しない。

## 10. Known limitations and risks

- W34：時刻精度（22:00Z、Aug18/Aug14差）、Sep8/Aug26 primary-date化不可、MSRC/NVD・KEV HTML未消費、vendor数値methodology非開示、~293 hash-only・720 overflow未精読、lifecycle net UNKNOWN。KEV granularity（date-only・Sep-04 snapshot・addition≠occurrence）、8 outside matrixのperipheral性、MLflowのcatalog-only限界（vendor-fix/exploitation-scopeはfeed超えなし）。
- SP：D142 UNKNOWN summary-scope、RLCD/benchmark/repro outstanding、unserved u3/pre-09-20未取得、vLLM pinned-09-20 NOT verified最高drift、AIPerf open、MiniMax/gpt-oss unconfirmed、abstract over-citation（Draft check要）、locator wrong-identity（supplement引用 deferred）。HOLD→SELECTED昇格には新規authorityが必要で現capturesでは不可。
- いずれもHOLD ceiling／quarantine／Draft条件として保存。将来checkを現在の不足の言い訳にしない。

## 11. Sol review finding（Root所有）

- W34：既存45/5・15/16maxをretain、3紙をHOLDにretain。上記具体scope理由によるpositive editorial choiceであり、immaterial・inferiorの証明ではない。全7紙AUTHOR_CLAIM維持、再現・配備昇格なし。コードはcaptured link/promise evidenceとして述べ、`github 0＝no code exists`と断定しない。本補足でomission-rationale gapを閉じる。
- SP：130/9・60/75をretain、thesisは§6 controlling文言に置換。上記quarantine維持でbounded。
- machine PASS（CORE_STAGE_CONTRACT PASS×4、CP×4）はstage遷移であり編集承認・whole-corpus PASS・R4・adoption・savingsの証明ではない。

## 12. Human decision options（現要求なし）

- 現時点で`APPROVED`／`REQUEST_CHANGES`を求めない。Human pending/nullは正しいreview前状態。
- 将来exact-bound提示後に参考となる二択：`ARCHITECTURE_REVIEW`で`APPROVED`／`REQUEST_CHANGES`。提示前にexact reviewed snapshot commit・exact bytes・到達性と本12項目を揃える。approval record／immutable approval snapshotは実際のAPPROVED後に正常APIが生成するもので、提示前の必要成果物ではない。変更要求は正しい上流境界へ返す。`PUBLICATION_PREVIEW`はexact-byte Candidate-bound PDFのみ。
- 次は独立final reviewが本補足のB1-B3解消を判定し、その後Rootがdurable提示可否を判断する。no auto approve/commit/Production/Draft/PDF/R4。

## 必読・権威（全文転記せず機械権威を引く）

- 本packet：`README.md`、`astra-working-resolution.md` FULL §§1-5（本書の判断は§4 Root所有）、`independent-readiness-review.md` FULL（B1-B4・§§2-4 scoped facts、本書はranking拒否を反映）
- 終端・技術権威：`../rephase-1-stage-validation-scaling-repair-20261123/astra-closeout-resolution.md`、`architecture-terminal-status-ja.md`、`final-implementation-review.md` §§8-9 FINAL-BINDING、`independent-terminal-stage-review.md` CORRECTED v2（権威は`terminal-comparison-20261202T120000Z/mechanical-generated-hashes.json`のみ）
- R2（history保存・本書優先ではないが再利用明示）：`../rephase-1-selection-architecture-resume-20261117/w34-substantive-review-r2.md`＋`w34-architecture-dossier-ja-r2.md`、`sp-substantive-review-r2.md`＋`sp-architecture-dossier-ja-r2.md`＋machines、`../rephase-1-selection-architecture-20261105/w34-read-scope-and-pins.json`・`w34-r2-body-read-ledger.md`
- 保存body/feed/shells＋evidence tasksは§3・§5表のdeaa runtime paths（read-only）

Whole NOT_READY／DM021+022 OPEN／audit未着手／quality-adoption-savings OPEN。通常Commit/PushはHuman所有。独立final→Root判断まで停止。

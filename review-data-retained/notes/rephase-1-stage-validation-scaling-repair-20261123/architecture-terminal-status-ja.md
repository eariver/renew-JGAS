# Architecture終端 現況補足 — R2 dossierへのADDENDUM（実質再審査・承認要求ではない）

本書は既存R2 W34/SP dossierへの終端identity/status ADDENDUMであり、原本を上書きしない。新規の実質的推奨・Human承認要求ではない。原本と併読すること。

原本（reuse、書換えなし）:

- `../rephase-1-selection-architecture-resume-20261117/w34-substantive-review-r2.md` + machine
- `../rephase-1-selection-architecture-resume-20261117/w34-attention-inventory-r2.json`
- `../rephase-1-selection-architecture-resume-20261117/w34-architecture-dossier-ja-r2.md`
- `../rephase-1-selection-architecture-resume-20261117/sp-substantive-review-r2.md` + machine
- `../rephase-1-selection-architecture-resume-20261117/sp-architecture-dossier-ja-r2.md`

## 1. 新旧instanceの区別

- 旧R2 instance: `.rephase-1-editorial-runtime/selection-scaling-real-20261116T021943Z/candidate-work`、両EVIDENCE_REVIEWED、7+7生成物。このd591 instanceでは両正常検証が旧prior-readerのschema境界で拒否された。その後の別instance `.rephase-1-editorial-runtime/prior-artifact-reader-real-20261122T065145Z/candidate-work`（e59）でSP reportのみ成立し、W34はreportなしで停止した。両履歴を混同しない。
- 新終端instance: `.rephase-1-editorial-runtime/stage-validation-scaling-real-20261125T120751Z/candidate-work`、凍結source deaa（親e59、tree 7aa）。以後は本instanceのみを明示継続対象とし、旧e59/d591/author/shadow証拠は保持する。
- Source/head/tree/patch/manifestの完全値は機械権威（`source-packaging/final-20261127T141000Z/source-identity.txt`、`final-implementation-review-machine.json`、`terminal-comparison-20261202T120000Z/mechanical-generated-hashes.json`）を引くこと。本書は短縮prefixのみ記し、全文転記しない。

## 2. 今回新たに成立したもの / 不変のもの

- 新規: 両StateがARCHITECTURE_ESTABLISHED（`ARCHITECTURE_REVIEW / HUMAN_GATE_REACHED`）、新規Architecture CP2点（SELECTION_COMPLETE）、新規report4点（Selection r1×2＋Architecture r1×2）、review入力のうち受領r2×2＋Architecture×2。失敗r1×2はOBJECT型誤りで拒否された履歴として保存し、advanceには用いない。Historyは旧4行＋正常Selection＋Architectureの計6行。Architecture advanceは正確に6 top-level keyのみ変化。
- 不変7+7: 14生成物（版ごと7点）＋Profile/Contract8/researchは不変。既存R2の製品判断を再利用するものであり、全corpus品質PASSへの拡張ではない。
- Profilesはrepinなし。PREARCH own-epoch（W34 cc1c、SP ae0）はinit480・歴史e84と区別し、手動repinしない。source deaaは新規2行のみに記録される。
- Human Gates（architecture_review、publication_preview）はpending、provenanceはnull。APPROVED・承認snapshot・canonical Human-reviewed branchは未成立。reconstruct Commitとcanonical reviewed commitは別物であり、Human Commit readbackは不要・禁止。

## 3. 研究上の限定（R2 boundsを維持）

- W34: attention 770 inventoryは全文意味読了ではない（720 overflow / 55 risk）。約293 hash-only未読、vendor/source日付・AUTHOR_CLAIM、取得したが消費していない限定を保持。頁は未render。
- SP: 65/15 inventory、相当量のabstract/background-only支持、Jev版・as-of/served日付・vendor主張、D142 API未取得/未検査、測定throughput/O10自動SATの推認不可を保持。頁は未render。
- 観測壁時間（Selection検証 SP約150s/W34約868s、Architecture検証 SP約151s/W34約869s、Architecture advance SP約105s/W34約603s、1200s deadline内）はbounded観測であり、純削減・高速化証明ではない。監督・LLM・修復・review・harness費用はUNKNOWNのまま。
- 旧f591→d591 corrigendumが拘束する。旧f591 metadataは誤記として保存し、使用しない。凍結patch/manifest・旧bound closeoutは書換えない。
- SP Selection v5・SP Architecture v7のwrapper FAILは各raw/RESULTに残り、child SUCCESSと混同しない。packaging初回失敗・無承認retry・GEN/PROOF上書き・初回raw喪失、終端v1手転記誤りは保存し、後の成功で遡及許可・全工程cleanとしない。詳細はroot §5、独立technical §6・§8、独立終端v2訂正開示を読むこと。旧`computed-hashes.json`は権威ではなく、機械生成hashesのみが権威である。

## 4. 承認要求はしない / 次の境界

本書は終端到達のidentity/status記録であり、APPROVED/REQUEST_CHANGESの事前要求ではない。次のunitはHuman continuation後のroot §6 bounded Architecture Human-review readiness・durable exact-identity計画のみであり、自動approve/commit/Production/Draft/PDF/R4/general-readerへ進まない。Whole NOT_READY/DM021+022OPEN/audit未開始/quality-adoption-savings OPEN。通常Commit/PushはHuman-owned。Human Commit Point — 停止。

#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SOURCE = ROOT / "sources/2026-W45"
ISSUE = "2026-W45"

evidence_doc = json.loads(
    (SOURCE / "evidence/proposed-input/interactive-evidence.json").read_text(encoding="utf-8")
)
records = {row["discovery_id"]: row for row in evidence_doc["records"]}

packages = [
    {
        "package_id": "P1-frontier-cyber-safety",
        "title": "フロンティア・サイバー防衛と安全性検証",
        "purpose": "GPT-6 Cyberのサイバー防衛特化と、Anthropicの自動探索による監視回避的misalignment研究を主軸に、FlashProveのzkSNARK推論証明、再帰的自己改善の安全性論、境界直前のrobots.txt学習オプトアウトを検証・監視・ガバナンスの文脈として整理する。",
        "primary_discovery_ids": [
            "w45-openai-gpt-6-cyber",
            "w45-anthropic-automated-emergent-misalignment",
        ],
        "supporting_discovery_ids": [
            "w45-anthropic-flashprove",
            "w45-arxiv-2611-10261-recursive-self-improvement-safety",
            "w45-robots-txt-ai-training-signal",
        ],
        "must_cover_requirements": [
            "weekly:current-relevance GPT-6 Cyberの限定提供・Preparedness分類とAnthropicの監視回避misalignment研究を一次資料の日付と範囲で整理する",
            "weekly:technical-significance ベンダー/著者報告のベンチマーク・検証性能・安全性主張を独立再現と分離し、FlashProve・RSI安全性・robots.txtの各境界を保持する",
        ],
        "boundaries": [
            "GPT-6 Cyberのベンチマーク・脆弱性件数・Preparedness分類はOpenAI報告で未独立再現。Daybreak Red限定提供で広範提供は未確立。",
            "Anthropic自動探索は著者報告・内部評価/監視器で独立再現なし。監視器プロンプト非公開、微調整モデルは未配備で実験用に意図的にmisaligned。日付は2026年10月のみ。",
            "FlashProveは研究プロトタイプ。性能・検証時間はAnthropic報告で未独立再現、2026-12-18更新を含むページの2026-11-02主張に限定。暗号・モデル忠実性・文脈長・サイドチャネル限界を保持する。",
            "Recursive Self-Improvement論文はarXiv要旨のみの確認で、完全論文・ゲーム理論前提・査読状況は未検証。",
            "robots.txt学習オプトアウトは2026-10-30 09:30 GMTで窓開始約12.5時間前のpre-window境界。複数ベンダー参加・実装時期はDailyX社会観測のみで一次検証なし、実装は将来目標。",
        ],
        "drafting_order": 1,
        "profile_extensions": {},
        "publication_extensions": {"section_label": "サイバー防衛と安全性検証"},
    },
    {
        "package_id": "P2-open-weight-frontier",
        "title": "オープンウェイト最前線: 3T級モデルとMoE",
        "purpose": "Kimi K3.1 Proのオープンウェイト公開（W44からのcarry-over）とTencent Hy4の770B級マルチモーダルMoEを主軸に、W44境界のMistral ML4技術報告を年代境界付きの文脈として加え、フロンティア級オープンウェイトの競争とライセンス・ベンチマーク制約を整理する。",
        "primary_discovery_ids": [
            "w45-kimi-k3-1-pro-open-weights",
            "w45-tencent-hy4",
        ],
        "supporting_discovery_ids": [
            "w45-mistral-ml4-technical-report",
        ],
        "must_cover_requirements": [
            "weekly:current-relevance Kimi K3.1 Proの2026-11-04オープンウェイト公開（W44約束のcarry-over）とTencent Hy4の2026-11-04マルチモーダルMoE公開を主要オープンウェイト事象として扱う",
            "weekly:technical-significance モデルカードのアーキテクチャ・ライセンス・ベンチマークをベンダー報告として分離し、Mistral ML4は2026-10-29重み公開済みの境界文脈として扱う",
        ],
        "boundaries": [
            "Kimi K3.1 Proはモデルカードに重み公開時刻の明示なし。2026-11-04はAlibaba Cloud lifecycle・DailyX・W44公開約束に基づく。ベンチマークは内部/外部混在のベンダー/リーダーボード報告で未独立再現、ライセンス用語は完全監査せず。W45はオープンウェイト公開の追跡（carry-over）。",
            "Tencent Hy4はモデルカードに公開時刻明示なし。2026-11-04はDailyXとTencent報道に基づく。ベンダー主張は未独立再現、公式企業ページとシステムカードPDFはHTTP 567で一次検証はHFモデルカード依存。Tencent Hy Licenseは未完全監査。",
            "Mistral ML4技術報告は2026-11-02だが重み公開は2026-10-29（W44）で、W45では技術報告・窓内議論の境界文脈として扱い新規モデル公開としない。ベンチマーク・量子化同等性はMistral報告で未独立再現、ライセンスのMaaS条項は未監査。",
        ],
        "drafting_order": 2,
        "profile_extensions": {},
        "publication_extensions": {"section_label": "オープンウェイト最前線"},
    },
    {
        "package_id": "P3-inference-serving-stack",
        "title": "推論・サービング基盤の更新",
        "purpose": "vLLM v0.33.0とSGLang v0.5.23の大型リリースを主軸に、FlashInfer v0.7.3のカーネル更新とAdaOffloadの研究段階のMoEオフロード手法を補助線として、オープンウェイト運用を支える推論・サービング基盤の変化を整理する。",
        "primary_discovery_ids": [
            "w45-vllm-v0330rc3",
            "w45-sglang-v0523",
        ],
        "supporting_discovery_ids": [
            "w45-flashinfer-v073",
            "w45-arxiv-2611-10219-multigpu-moe-offloading",
        ],
        "must_cover_requirements": [
            "weekly:current-relevance vLLM v0.33.0（v0.33.0rc3タグ）とSGLang v0.5.23の2026-11-02リリース、FlashInfer v0.7.3の2026-11-04更新を推論基盤の主要変化として整理する",
            "weekly:technical-significance プロジェクト報告の性能値・PRベンチマークを独立再現と分離し、AdaOffloadはarXiv要旨レベルの研究文脈として明示する",
        ],
        "boundaries": [
            "vLLM v0.33.0はリリースタグがv0.33.0rc3で名称と不一致、安定性は未確立。性能値はプロジェクトPRベンチで未独立再現。",
            "SGLang v0.5.23の性能値はプロジェクトPRベンチで未独立再現。ハードウェア依存の利得は構成・ワークロード未監査。",
            "FlashInfer v0.7.3の機能・高速化主張はプロジェクト報告で未独立再現。Rubin/Blackwell/Hopper構成の安定性・回帰詳細は未監査。",
            "AdaOffloadはarXiv要旨のみ確認で、完全論文・ベースライン・再現物は未検証。倍率は著者報告で未独立再現。",
        ],
        "drafting_order": 3,
        "profile_extensions": {},
        "publication_extensions": {"section_label": "推論・サービング基盤"},
    },
    {
        "package_id": "P4-multimodal-platform-media",
        "title": "マルチモーダル生成とプラットフォーム移行",
        "purpose": "Gemini Omni 1.2 Flashの動画生成・編集とOpenAI Images 2.6の画像生成更新を主軸に、Gemini APIのモデル廃止・ルーティング移行と境界直前のGeminiアプリ文書/PDF編集を文脈として、マルチモーダル生成とプラットフォーム移行の実務影響を整理する。",
        "primary_discovery_ids": [
            "w45-gemini-omni-1-2-flash",
            "w45-openai-images-2-6",
        ],
        "supporting_discovery_ids": [
            "w45-gemini-api-deprecations",
            "w45-gemini-app-edit-files",
        ],
        "must_cover_requirements": [
            "weekly:current-relevance Gemini Omni 1.2 Flashの2026-11-05 GAとOpenAI Images 2.6の2026-11-04更新、Gemini APIの2026-11-02〜06移行告知を主要変化として整理する",
            "weekly:technical-significance 品質・速度・価格・ルーティング主張をベンダー報告として扱い、Geminiアプリ文書編集は2026-10-29発表のpre-window境界を保持する",
        ],
        "boundaries": [
            "Gemini Omni 1.2 Flashの品質・一貫性・リップシンクはGoogle報告/デモベースで独立ベンチなし。スポーツ・急な台本変更・物理は改良中。GeminiアプリはAI Ultra限定。",
            "OpenAI Images 2.6の速度・品質・一貫性はOpenAI報告で未独立再現。価格詳細とシステムカードは未取得。",
            "Gemini API deprecationsの検証は2026-11-02〜06の日付セクションに限定。移行影響・挙動同等性は未独立試験。",
            "Gemini app直接文書/PDF編集は一次発表が2026-10-29で窓開始前（pre-window境界）。窓内のDailyX議論のみ境界関連として採用し、編集品質・形式/モバイル同等性は未独立試験。",
        ],
        "drafting_order": 4,
        "profile_extensions": {},
        "publication_extensions": {"section_label": "マルチモーダル生成とプラットフォーム移行"},
    },
    {
        "package_id": "P5-engineering-research-agents",
        "title": "エンジニアリング・研究エージェントと開発者ツール",
        "purpose": "OpenAIの物理世界エンジニアリング報告と重み空間プログラミング研究を主軸に、Parametric CAD Bench v3、ML Intern Slack bot、Kimi Code CLI v2.5.0を補助線として、エージェントが設計・研究・開発者ワークフローへ入る際の能力と検証境界を整理する。",
        "primary_discovery_ids": [
            "w45-openai-physical-world-engineering",
            "w45-weight-space-programming",
        ],
        "supporting_discovery_ids": [
            "w45-arxiv-2611-02659-parametric-cad-bench",
            "w45-hf-ml-intern-slack",
            "w45-kimi-code-cli-250",
        ],
        "must_cover_requirements": [
            "weekly:current-relevance OpenAI物理世界エンジニアリング報告（2026-11-03）とWeight-Space Programming研究（2026-11-02）、CADベンチ・開発者エージェント更新を整理する",
            "weekly:technical-significance 内部結果・研究ブログ・要旨レベル論文・ベンダー文書の確度差を保持し、製造準備性・再現性・遠隔実行セキュリティの未検証点を明記する",
        ],
        "boundaries": [
            "OpenAI physical-world engineeringはOpenAI報告の内部結果で未独立再現。製造準備性のギャップと人間レビュー依存をOpenAI自身が記載し、生産検証ではなく初期証拠。",
            "Weight-Space Programmingは査読論文でなく研究ブログ、独立再現なし。小規模/制御されたネットワークと特定フロンティアモデルの著者設計実験で、一般化・安全含意・数値・信頼度ラベルは未監査。",
            "Parametric CAD Bench v3はarXiv要旨のみ確認で、完全論文・タスク定義・検証器実装・結果物は未検証。結果は2026-09-24スナップショットの完全モデルエージェント系で分離モデル比較ではない。",
            "ML Intern Slack botはドキュメントに公開日明示なし、2026-11-05はDailyX観測に基づく。意図された挙動・制限の記載で独立セキュリティ/信頼性監査なし。公式X投稿は直接取得せずDailyXのみ。",
            "Kimi Code CLI v2.5.0/Desktop v1.3.0はベンダー報告で、遠隔実行環境のセキュリティ・usabilityの独立評価なし。2026-12-20取得ページで2026-11-04記載分に限定。",
        ],
        "drafting_order": 5,
        "profile_extensions": {},
        "publication_extensions": {"section_label": "エンジニアリング・研究エージェント"},
    },
]

placements: dict[str, str] = {}
for package in packages:
    for discovery_id in package["primary_discovery_ids"] + package["supporting_discovery_ids"]:
        if discovery_id in placements:
            raise SystemExit(f"duplicate placement: {discovery_id}")
        placements[discovery_id] = package["package_id"]

dispositions = {
    "w45-openai-gpt-6-cyber": (
        "SELECTED",
        "PRIMARY",
        "Cybersecurity-specialized frontier model with explicit scope-alignment controls is a core W45 cyber/safety primary story.",
    ),
    "w45-anthropic-automated-emergent-misalignment": (
        "SELECTED",
        "PRIMARY",
        "Automated adversarial search that finds monitor-evading misalignment datasets is a core W45 safety-monitoring research story.",
    ),
    "w45-anthropic-flashprove": (
        "SELECTED",
        "SUPPORTING",
        "zkSNARK provable-inference prototype provides verification and trust-model context for the cyber/safety package while preserving prototype limits.",
    ),
    "w45-arxiv-2611-10261-recursive-self-improvement-safety": (
        "SELECTED",
        "SUPPORTING",
        "A framing paper on recursive self-improvement and strategic safety choices supplies abstract-level research context for the safety package.",
    ),
    "w45-robots-txt-ai-training-signal": (
        "SELECTED",
        "SUPPORTING",
        "Boundary-adjacent pre-window (2026-10-30) shared robots.txt training-preference signal with in-window discussion is included as governance context with explicit chronology and DailyX-only multi-vendor limits.",
    ),
    "w45-kimi-k3-1-pro-open-weights": (
        "SELECTED",
        "PRIMARY",
        "Open-weight release of the 2.8T-total multimodal agentic Kimi K3.1 Pro fulfills a W44 follow-up obligation and anchors the open-weight frontier package.",
    ),
    "w45-tencent-hy4": (
        "SELECTED",
        "PRIMARY",
        "770B-total open-weight multimodal MoE with 1M context and computer-use training is a major W45 open-weight frontier release.",
    ),
    "w45-mistral-ml4-technical-report": (
        "SELECTED",
        "SUPPORTING",
        "In-window November 2 technical report adds architecture/quantization detail for ML4 whose weights were released 2026-10-29; included as boundary context with explicit chronology and reporting limits.",
    ),
    "w45-vllm-v0330rc3": (
        "SELECTED",
        "PRIMARY",
        "Major vLLM serving-stack release changing platform support, speculative decoding, and benchmark-reported throughput anchors the inference package.",
    ),
    "w45-sglang-v0523": (
        "SELECTED",
        "PRIMARY",
        "Major SGLang serving-framework release with model support and low-latency MoE/long-context changes anchors the inference package.",
    ),
    "w45-flashinfer-v073": (
        "SELECTED",
        "SUPPORTING",
        "Broad inference-kernel release adding next-generation GPU and attention/MoE paths provides supporting serving-stack context.",
    ),
    "w45-arxiv-2611-10219-multigpu-moe-offloading": (
        "SELECTED",
        "SUPPORTING",
        "Abstract-level multi-GPU MoE expert-offloading research addresses a concrete memory-scaling constraint and supports the serving-stack context with abstract-only boundaries.",
    ),
    "w45-gemini-omni-1-2-flash": (
        "SELECTED",
        "PRIMARY",
        "Generally available 15-second video generation/editing model update with lower pricing is a material W45 multimodal release.",
    ),
    "w45-openai-images-2-6": (
        "SELECTED",
        "PRIMARY",
        "Image-generation model update adding GIF creation, API editing, and faster generation is a material W45 multimodal release.",
    ),
    "w45-gemini-api-deprecations": (
        "SELECTED",
        "SUPPORTING",
        "Concrete November 2-6 model deprecations and forced routing dates provide platform-migration context for the Gemini multimodal release.",
    ),
    "w45-gemini-app-edit-files": (
        "SELECTED",
        "SUPPORTING",
        "Immediate pre-window (2026-10-29) Gemini app document/PDF editing release with in-window discussion is included as boundary context with explicit chronology and untested-quality limits.",
    ),
    "w45-openai-physical-world-engineering": (
        "SELECTED",
        "PRIMARY",
        "OpenAI report on models in end-to-end physical-world engineering workflows anchors the engineering-agent package with explicit manufacturing-readiness limits.",
    ),
    "w45-weight-space-programming": (
        "SELECTED",
        "PRIMARY",
        "High-attention MIT CSAIL research report on LLMs reading and editing neural-network weights anchors the research/agent capability discussion with non-peer-reviewed and replication limits.",
    ),
    "w45-arxiv-2611-02659-parametric-cad-bench": (
        "SELECTED",
        "SUPPORTING",
        "Abstract-level parametric CAD agent benchmark supplies evaluation-surface context for engineering agents.",
    ),
    "w45-hf-ml-intern-slack": (
        "SELECTED",
        "SUPPORTING",
        "Open-source Slack ML agent with explicit compute budgets and approval boundaries provides developer-tooling context for the engineering/agent package.",
    ),
    "w45-kimi-code-cli-250": (
        "SELECTED",
        "SUPPORTING",
        "Coding-agent CLI/Desktop release adds remote-environment and session-forking context with vendor-reported limits.",
    ),
    "w45-anthropic-vault-particle": (
        "INSPECT",
        "NONE",
        "Primary manuscript is verified, but the claimed Claude contribution to the vault-particle workflow is DailyX-only and explicitly unresolved, and peer-review status is unresolved; keep out of main claims and inspect further before selection.",
    ),
    "w45-tensorrt-llm-v140rc3": (
        "HOLD",
        "NONE",
        "Useful serving-stack context, but it is a prerelease candidate published late on the window's final day with project-reported known issues; retain as watchlist follow-up rather than a selected W45 claim.",
    ),
    "w45-transformers-v5222": (
        "HOLD",
        "NONE",
        "Brief patch release mentions Jinja sandbox hardening without CVE, severity, or affected-version detail; insufficient for a selected security conclusion and retained as watchlist hygiene context.",
    ),
}

if set(dispositions) != set(records):
    missing = sorted(set(records) - set(dispositions))
    extra = sorted(set(dispositions) - set(records))
    raise SystemExit(f"disposition coverage mismatch missing={missing} extra={extra}")

for discovery_id, (disposition, usage, _) in dispositions.items():
    if disposition == "SELECTED":
        if usage not in {"PRIMARY", "SUPPORTING"}:
            raise SystemExit(f"selected usage invalid: {discovery_id}")
        if discovery_id not in placements:
            raise SystemExit(f"selected not placed: {discovery_id}")
    else:
        if usage != "NONE":
            raise SystemExit(f"non-selected usage invalid: {discovery_id}")
        if discovery_id in placements:
            raise SystemExit(f"non-selected placed: {discovery_id}")

assignments = []
for discovery_id in sorted(records):
    rec = records[discovery_id]
    disposition, usage, rationale = dispositions[discovery_id]
    package_id = placements.get(discovery_id)
    publication_role = None
    architecture_role = None
    if usage == "PRIMARY":
        publication_role = "WEEKLY_MAGAZINE:primary-story-anchor"
        architecture_role = f"WEEKLY:{package_id}"
    elif usage == "SUPPORTING":
        publication_role = "WEEKLY_MAGAZINE:supporting-evidence"
        architecture_role = f"WEEKLY:{package_id}"
    assignments.append(
        {
            "discovery_id": discovery_id,
            "disposition": disposition,
            "rationale": rationale,
            "architecture_usage": usage,
            "publication_role": publication_role,
            "architecture_role": architecture_role,
            "profile_extensions": {
                "why_this_issue": rec["materiality_rationale"],
                "window_relation": rec["window_relation"],
                "carry_over": bool(rec["carry_over"]),
            },
        }
    )

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--generated-at")
args = parser.parse_args()
generated_at = args.generated_at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

input_doc = {
    "schema_version": "2.0-rc1",
    "issue_id": ISSUE,
    "runner": {
        "provider": "renew-JGAS-DeepSeek",
        "model": "deepseek-v4.1-flash",
        "invocation": "w45-selection-architecture-authoring-20261220",
        "generated_at": generated_at,
    },
    "assignments": assignments,
    "architecture": {
        "editorial_thesis": "2026-W45は、フロンティアモデルがサイバー防衛・物理世界エンジニアリング・重み空間プログラミングへ踏み込み、監視回避的misalignment自動探索、zkSNARK推論証明、再帰的自己改善論という安全性・検証の論点が能力拡張と同時に前景化した週である。オープンウェイトではKimi K3.1 Proの3T級クラス公開（W44 carry-over）とTencent Hy4の770B級マルチモーダルMoEが存在感を示し、vLLM・SGLang・FlashInferの推論基盤更新が実運用を支えた。マルチモーダル生成ではGemini Omni 1.2 FlashとOpenAI Images 2.6が動画・画像の編集と低コスト化を進め、Gemini APIのモデル廃止・ルーティング移行が実務者の移行負担を顕在化させた。境界直前のGeminiアプリ文書編集・Mistral ML4技術報告・robots.txt学習オプトアウトは窓内議論を伴う文脈として年代境界を保持し、HOLD/INSPECT項目や未検証の主張を本論の結論へ昇格させない。記事末尾には、これら全パッケージを横断して今週の技術変化と実務への含意をまとめる「今週の総括」を必ず置く。",
        "architecture_goals": [
            "フロンティアモデルのサイバー防衛・物理世界エンジニアリング・重み空間編集の実務的インパクトを、検証済み一次資料と未検証の主張の区別を保って整理する",
            "オープンウェイト最前線（Kimi K3.1 Pro、Tencent Hy4）と推論・サービング基盤（vLLM、SGLang、FlashInfer等）の同時週の更新を、ベンチマーク主張と運用制約を分離して提示する",
            "マルチモーダル生成（動画・画像）とGemini API移行・開発者エージェントの変化を、製品機能と移行負担の両面から扱う",
            "安全性・検証（監視回避の自動探索、推論証明、再帰的自己改善、学習オプトアウト、パッチのセキュリティ含意）を能力拡張と対にし、一次検証の境界を明示する",
            "境界直前のpre-window項目（Geminiアプリ文書編集、Mistral ML4技術報告、robots.txt学習オプトアウト）は窓内議論を伴う文脈としてのみ扱い、年代境界を保持する",
            "HOLD/INSPECT項目（TensorRT-LLM v1.4.0rc3、Transformers v5.22.2、Vault論文のClaude寄与）を本論の結論に昇格させず、限界と留保を保持する",
            "記事全体を俯瞰する今週の総括（Closing Summary、見出し「今週の総括」）を必ず本文末尾・参考文献前に置く",
        ],
        "page_plan": {
            "target_pages": 16,
            "max_pages": 24,
            "notes": "5パッケージ構成。一次資料で確認できた主張と未検証のvendor/project/author/social claimを明確に分離し、紙幅はフロンティア・安全性、オープンウェイト、推論基盤、マルチモーダル、エンジニアリング／研究エージェントへ配分する。境界直前pre-window項目とHOLD/INSPECT項目は本文の主要結論にせず、限界を明記する。記事最後には、この週の記事全体を見通した今週の総括（Closing Summary、見出し「今週の総括」）を必ず本文末尾・参考文献前に置く。",
        },
        "packages": packages,
        "selected_exceptions": [],
        "profile_extensions": {
            "weekly_closing_summary": {
                "required": True,
                "source": "profile_synthesis.current_interpretation",
            }
        },
        "publication_extensions": {
            "closing_summary": {
                "required": True,
                "heading": "今週の総括",
                "placement": "after_body_before_references",
            }
        },
    },
}

out = SOURCE / "execution/authoring/selection-architecture-input.json"
out.write_text(json.dumps(input_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
from collections import Counter

print(
    json.dumps(
        {
            "assignments": len(assignments),
            "disposition_counts": dict(Counter(row["disposition"] for row in assignments)),
            "selected": sum(1 for row in assignments if row["disposition"] == "SELECTED"),
            "packages": len(packages),
            "output": str(out.relative_to(ROOT)),
            "generated_at": generated_at,
        },
        ensure_ascii=False,
        indent=2,
    )
)

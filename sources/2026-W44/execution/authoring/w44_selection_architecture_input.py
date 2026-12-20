#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SOURCE = ROOT / "sources/2026-W44"
ISSUE = "2026-W44"

evidence_doc = json.loads((SOURCE / "evidence/proposed-input/interactive-evidence.json").read_text(encoding="utf-8"))
records = {row["discovery_id"]: row for row in evidence_doc["records"]}


def boundaries_for(discovery_id: str) -> list[str]:
    rec = records[discovery_id]
    values = list(rec["limitations"])
    for item in rec["verification"]:
        if item["status"] == "UNRESOLVED":
            values.append(f"{item['target']}: {item['finding']}")
        elif item["status"] == "CONTRADICTED":
            values.append(f"{item['target']}: {item['finding']}")
    return list(dict.fromkeys(values))


packages = [
    {
        "package_id": "P1-frontier-cyber-computer-use",
        "title": "フロンティアモデルはサイバー防衛・コンピュータ操作・long-horizon agentへ",
        "purpose": "Gemini 4 Carbonのサイバー防衛特化とGPT-6.1 Terraの低コストcomputer useに加え、窓直前公開ながら主な議論が窓内に及んだKimi K3.1 Proのfrontier long-horizon agent modelを文脈として軸に、フロンティアモデルの実務能力と行動規範の更新を整理する。",
        "primary_discovery_ids": ["w44-gemini-4-carbon", "w44-gpt-61-terra", "w44-kimi-k31-pro"],
        "supporting_discovery_ids": ["w44-openai-model-spec-update"],
        "must_cover_requirements": [
            "weekly:current-relevance frontier cyber and computer-use model updates with primary dates",
            "weekly:technical-significance distinguish vendor-reported benchmarks from independently established facts",
        ],
        "drafting_order": 1,
        "publication_extensions": {"section_label": "フロンティアモデル"},
    },
    {
        "package_id": "P2-open-weight-frontier",
        "title": "オープンウェイト最前線: 1T級MistralとMoE勢",
        "purpose": "Mistral Large 4の1T級オープンウェイト公開とMiniMax M3.1 FlashのマルチモーダルMoEを主軸に、ライセンス・配布・推論基盤を含むオープンウェイトの競争軸を整理する。",
        "primary_discovery_ids": ["w44-mistral-large-4-oss", "w44-minimax-m31-flash"],
        "supporting_discovery_ids": ["w44-nanbeige-43-33b", "w44-deepinfer-open-source"],
        "must_cover_requirements": [
            "weekly:current-relevance open-weight model and serving-stack releases with license and deployment boundaries",
            "weekly:technical-significance separate model-card claims, licenses, and framework documentation",
        ],
        "drafting_order": 2,
        "publication_extensions": {"section_label": "オープンウェイト"},
    },
    {
        "package_id": "P3-small-multimodal-speech",
        "title": "小型マルチモーダル・音声・local conversational modelの実用化",
        "purpose": "LFM3の2B級マルチモーダルfamily、Nemotron 3.5 Transcribeの音声モデル、Cloverの拡散言語モデルに加え、October 23 date-only境界ながら窓内議論があるNVIDIA Nemotron 3.5 Bolt E4B 4GBのsmall local conversational modelを通じて、小型・専門特化モデルの実用フロンティアを整理する。",
        "primary_discovery_ids": ["w44-lfm3", "w44-nemotron-35-transcribe"],
        "supporting_discovery_ids": ["w44-clover-35b-a3b-preview", "w44-nemotron-35-bolt-e4b-4gb"],
        "must_cover_requirements": [
            "weekly:current-relevance small multimodal, speech, and diffusion-LM releases",
            "weekly:technical-significance preserve open-weight/leaderboard limitations and deployment context",
        ],
        "drafting_order": 3,
        "publication_extensions": {"section_label": "小型・音声・拡散モデル"},
    },
    {
        "package_id": "P4-world-models-space-compute",
        "title": "世界モデルと宇宙TPU推論",
        "purpose": "Genie 4のインタラクティブ世界モデルとProject Suncatcherの軌道上TPU推論を主軸に、世界モデルの安全性評価研究を補助線として次世代基盤の実験を整理する。",
        "primary_discovery_ids": ["w44-genie-4", "w44-project-suncatcher-response"],
        "supporting_discovery_ids": ["w44-arxiv-2610-38095-nemotron-super-lightning", "w44-arxiv-2610-40798-web-world-safety"],
        "must_cover_requirements": [
            "weekly:current-relevance world-model and in-orbit compute milestones",
            "weekly:technical-significance retain prototype/research boundaries and abstract-level paper limits",
        ],
        "drafting_order": 4,
        "publication_extensions": {"section_label": "世界モデル・次世代基盤"},
    },
    {
        "package_id": "P5-serving-security-monitoring",
        "title": "推論基盤のセキュリティと監視",
        "purpose": "CloudflareのGLM-5.3 KVキャッシュ露出とOpenAIのフロンティアモデル監視システムを、本番推論の分離境界とエージェント監視の運用論として整理する。",
        "primary_discovery_ids": ["w44-cloudflare-glm53-kv-cache", "w44-openai-frontier-misalignment-monitoring"],
        "supporting_discovery_ids": [],
        "must_cover_requirements": [
            "weekly:current-relevance production inference isolation and frontier-agent monitoring disclosures",
            "weekly:technical-significance preserve incident-disclosure and internal-monitoring evidence limits",
        ],
        "drafting_order": 5,
        "publication_extensions": {"section_label": "セキュリティと監視"},
    },
]

assignments_meta = {
    "w44-minimax-m31-flash": ("SELECTED", "PRIMARY", "Open-weight multimodal MoE with 1M context and agent/coding benchmarks is a core open-weight frontier item."),
    "w44-deepinfer-open-source": ("SELECTED", "SUPPORTING", "Open-source DeepSeek serving framework provides the inference-stack context for the open-weight package."),
    "w44-nemotron-35-bolt-e4b-4gb": ("SELECTED", "SUPPORTING", "Human instruction 2026-12-20: October 23 date-only boundary with in-window discussion; include as small local conversational model supporting context while preserving the boundary limitation."),
    "w44-nanbeige-43-33b": ("SELECTED", "SUPPORTING", "Apache-2.0 33B agentic model adds a relevant open-weight competitor in the agentic coding lane."),
    "w44-gpt-61-terra": ("SELECTED", "PRIMARY", "Low-cost visual-reasoning/computer-use model update is a core frontier-model story."),
    "w44-cohere-qwen-sandbox-egress": ("HOLD", "NONE", "Important security signal, but single-source and explicitly root-cause-unresolved with contested reproduction; retain as follow-up rather than a selected W44 conclusion."),
    "w44-cloudflare-glm53-kv-cache": ("SELECTED", "PRIMARY", "Concrete production KV-cache tenant isolation disclosure and remediation is a core serving-security lesson."),
    "w44-genie-4": ("SELECTED", "PRIMARY", "Natively multimodal interactive world model with audio and physics is a core W44 research/multimodal story."),
    "w44-lfm3": ("SELECTED", "PRIMARY", "Open-weight 2B-class multimodal family for local deployment anchors the small-model package."),
    "w44-gemini-4-carbon": ("SELECTED", "PRIMARY", "Frontier cybersecurity and long-horizon model announcement anchors the frontier package."),
    "w44-clover-35b-a3b-preview": ("SELECTED", "SUPPORTING", "Open-weight diffusion language model with MoE/128K context provides architecture diversity for the small-model package."),
    "w44-openai-model-spec-update": ("SELECTED", "SUPPORTING", "Updated public Model Spec gives the safety/behavior context for the frontier-model package."),
    "w44-nemotron-35-transcribe": ("SELECTED", "PRIMARY", "Open-weight multilingual speech model with strong reported open-ASR results anchors the speech part of P3."),
    "w44-mistral-large-4-oss": ("SELECTED", "PRIMARY", "1T-class open-weight multimodal model release with explicit license and distribution terms is a core open-weight story."),
    "w44-project-suncatcher-response": ("SELECTED", "PRIMARY", "First in-orbit TPU inference response is a distinctive infrastructure milestone for P4."),
    "w44-openai-frontier-misalignment-monitoring": ("SELECTED", "PRIMARY", "Layered frontier-agent monitoring and incident-replay disclosure anchors the monitoring half of P5."),
    "w44-kimi-k31-pro": ("SELECTED", "PRIMARY", "Human instruction 2026-12-20: launched immediately before window start with main discussion in-window; include as frontier long-horizon agent model primary context while preserving the pre-window chronology limitation."),
    "w44-arxiv-2610-38095-nemotron-super-lightning": ("SELECTED", "SUPPORTING", "Open hybrid-MoE model paper provides research context for open efficient model releases."),
    "w44-arxiv-2610-40798-web-world-safety": ("SELECTED", "SUPPORTING", "Safety-sufficiency evaluation of web world models complements the Genie 4 discussion."),
}

placements: dict[str, list[str]] = {}
for pkg in packages:
    for did in pkg["primary_discovery_ids"] + pkg["supporting_discovery_ids"]:
        if did in placements:
            raise SystemExit(f"duplicate placement: {did}")
        placements[did] = [pkg["package_id"]]

for did, (disp, usage, _) in assignments_meta.items():
    if disp == "SELECTED" and did not in placements:
        raise SystemExit(f"selected not placed: {did}")
    if disp == "SELECTED" and usage == "PRIMARY" and len(placements.get(did, [])) != 1:
        raise SystemExit(f"primary placement count: {did}")
    if disp == "SELECTED" and usage == "SUPPORTING" and not placements.get(did):
        raise SystemExit(f"supporting placement missing: {did}")

for pkg in packages:
    pkg["boundaries"] = list(dict.fromkeys(
        boundary
        for did in pkg["primary_discovery_ids"] + pkg["supporting_discovery_ids"]
        for boundary in boundaries_for(did)
    ))
    pkg["profile_extensions"] = {}

assignments = []
for did in sorted(records):
    disp, usage, rationale = assignments_meta[did]
    rec = records[did]
    pkg_id = placements.get(did, [None])[0]
    publication_role = None
    architecture_role = None
    if usage == "PRIMARY":
        publication_role = "WEEKLY_MAGAZINE:primary-story-anchor"
        architecture_role = f"WEEKLY:{pkg_id}"
    elif usage == "SUPPORTING":
        publication_role = "WEEKLY_MAGAZINE:supporting-evidence"
        architecture_role = f"WEEKLY:{pkg_id}"
    assignments.append({
        "discovery_id": did,
        "disposition": disp,
        "rationale": rationale,
        "architecture_usage": usage,
        "publication_role": publication_role,
        "architecture_role": architecture_role,
        "profile_extensions": {
            "why_this_issue": rec["materiality_rationale"],
            "window_relation": rec["window_relation"],
            "carry_over": bool(rec["carry_over"]),
        },
    })

input_doc = {
    "schema_version": "2.0-rc1",
    "issue_id": ISSUE,
    "runner": {
        "provider": "renew-JGAS-DeepSeek",
        "model": "deepseek-v4.1-flash",
        "invocation": "w44-selection-architecture-authoring-20261220",
        "generated_at": "2026-12-20T08:00:00Z",
    },
    "assignments": assignments,
    "architecture": {
        "editorial_thesis": "2026-W44は、フロンティアモデルがサイバー防衛・コンピュータ操作・long-horizon agent（窓直前公開のKimi K3.1 Proを含む）・世界シミュレーション・宇宙推論へ拡張する一方、オープンウェイト勢が1T級・MoE・小型マルチモーダル・音声・小規模local conversational model（October 23境界のNVIDIA Nemotron 3.5 Bolt E4B 4GBを含む）で実用フロンティアを押し広げた週である。同時に本番推論の分離事故とフロンティア監視の強化が、性能向上と同じ速度で運用境界を更新する必要を示した。",
        "architecture_goals": [
            "フロンティアモデルのサイバー防衛・computer use・世界モデル・宇宙推論の実務的インパクトを、検証済み一次資料に基づいて整理する",
            "オープンウェイトのライセンス・配布・小型化・音声・拡散LMの動きを、ベンチマーク主張と運用制約を分離して提示する",
            "本番推論のKVキャッシュ分離事故とフロンティアエージェント監視を、再現・監査・開示の境界を含むセキュリティ実務として扱う",
            "DailyXの社会的注目と一次資料の確度差を明示し、境界イベントや単一情報源の主張を過大評価しない",
            "記事全体を俯瞰する今週の総括（Closing Summary）を必ず末尾に置く",
        ],
        "page_plan": {
            "target_pages": 16,
            "max_pages": 24,
            "notes": "5パッケージ構成。一次資料で確認できた主張と未検証のvendor/author claimを明確に分離し、紙幅は主要モデル・基盤・セキュリティに重点配分する。記事最後には、この週の記事全体を見通した今週の総括（Closing Summary）を必ず置く。",
        },
        "packages": packages,
        "selected_exceptions": [],
        "profile_extensions": {},
        "publication_extensions": {
            "closing_summary": {
                "required": True,
                "position": "END_OF_ISSUE",
                "requirement": "この週の記事全体を見通してこの週の総括を必ず記事最後に入れる",
            },
        },
    },
}

out = SOURCE / "execution/authoring/selection-architecture-input.json"
out.write_text(json.dumps(input_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({
    "assignments": len(assignments),
    "selected": sum(1 for row in assignments if row["disposition"] == "SELECTED"),
    "packages": len(packages),
    "output": str(out.relative_to(ROOT)),
}, ensure_ascii=False, indent=2))

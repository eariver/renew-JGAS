# RUNBOOK — renew-JGAS Weekly 編纂

All Python commands assume repository root and `PYTHONPATH=.`. Use `PYTHONDONTWRITEBYTECODE=1` to avoid `__pycache__` noise.

```bash
cd /home/eariver/git/renew-JGAS
export PYTHONPATH=.
export PYTHONDONTWRITEBYTECODE=1
```

## 1. 環境確認

- Python 3.14, `jsonschema==4.23.0`, `pypdf==6.16.2` (see `config/survey-production-v2-requirements.txt`).
- PDF build toolchain (LuaLaTeX + jlreq + HaranoAJA + Biber) is not guaranteed locally. Check `lualatex`, `biber`, `latexmk`; if absent use CI or install locally. Do not fake a PDF.

```bash
python3 -c 'import jsonschema, pypdf; print("ok")'
which lualatex biber latexmk || true
```

## 2. 初期状態とスナップショット確認

```bash
git log --oneline -3
git status
python3 - <<'PY'
import hashlib, json, os
m = json.load(open("closing/expected777-manifest.json"))
bad = []
for rel, exp in m["files"].items():
    if rel == "AGENTS.md":
        rel = "docs/legacy/AGENTS-reconstruct-4daf304.md"
    if not os.path.isfile(rel) or hashlib.sha256(open(rel, "rb").read()).hexdigest() != exp["sha256"]:
        bad.append(rel)
print("manifest checked", len(m["files"]), "bad", bad)
PY
```

## 3. Weekly 初期化

`init-weekly` derives the cutoff/window (`Friday 18:00 America/New_York`) and contract hashes from the configured profile. Pass `--issue-id` for the target edition and current HEAD as implementation SHA.

```bash
python3 scripts/survey_production_v2.py init-weekly \
  --issue-id 2026-W44 \
  --implementation-sha "$(git rev-parse HEAD)"

python3 scripts/survey_production_v2.py validate-profile \
  --profile sources/2026-W44/production-profile.json
python3 scripts/survey_production_v2.py validate-state \
  --state sources/2026-W44/production-state.json
```

Inspect the generated `production-profile.json` to confirm `research_scope.temporal_policy` matches W44 (do not copy old W43 dates).

## 4. Source Intake / Discovery

- Read `config/source-intake.json`, `docs/survey-production-core-v2-x-source-intake.md`, and the Weekly profile.
- Human supplies DailyX results in the repository. Import only the needed material with exact bytes/provenance; DailyX is `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY`.
- Source intake helpers:

```bash
python3 scripts/weekly_pipeline.py plan --output /tmp/weekly-plan.json
python3 scripts/source_intake.py --plan /tmp/weekly-plan.json --collector all --output-root /tmp/survey-intake
```

Use repository-local paths for durable artifacts (avoid relying on `/tmp` long term). For Weekly, the accepted X intake manifest is under `sources/<issue>/external/x/x-source-intake-v2.json`; follow the schema/prompt files referenced by `config/survey-production-v2.json`.

Discovery materialization uses `scripts/survey_discovery_v2.py` APIs and the `schemas/survey-discovery-record.schema.json` / `schemas/discovery-acceptance-v2.schema.json` contracts. Validate acceptance and advance only through canonical Core:

```bash
python3 scripts/survey_agent_control_v2.py advance-stage \
  --state sources/2026-W44/production-state.json \
  --artifact <discovery-acceptance-artifact> \
  --reviews <review-record> \
  --summary <summary-file>
```

If a dedicated stage validation report is needed:

```bash
python3 scripts/survey_stage_validation_v2.py \
  --state sources/2026-W44/production-state.json \
  --output sources/2026-W44/orchestration/v2/stage-validation/ISSUE_INITIALIZED-report.json
```

## 5. Screening / Evidence / Selection / Architecture

Run the canonical interactive runner for each stage (inputs are explicit decision/evidence records; do not advance state from the runner itself):

```bash
python3 scripts/run_screening_v2_interactive.py \
  --state sources/2026-W44/production-state.json \
  --decisions <screening-decisions.json>

python3 scripts/run_evidence_v2_agent_first.py \
  --state sources/2026-W44/production-state.json \
  --input <interactive-evidence.json> \
  [--supplement <evidence-authority-supplement-v2.json>]

python3 scripts/run_selection_architecture_v2_interactive.py \
  --state sources/2026-W44/production-state.json \
  --input <selection-architecture-input.json>
```

After each stage, validate the exact artifact and advance with `survey_agent_control_v2.py advance-stage` (or the bridge equivalent). Keep Sol/independent research review before Architecture; do not collapse unreviewed execution into approval.

Checklist before stopping at `ARCHITECTURE_REVIEW`:

- `production-state.json` is `ARCHITECTURE_ESTABLISHED` (or stage coming from `SELECTION_COMPLETE` as required), `human_gates.architecture_review = pending`.
- Gate inputs exist: `sources/2026-W44/architecture-v2.json`, `architecture-review-summary-v2.json`, `architecture-review-attention-v2.json`.
- Commit exact State and gate inputs, push to canonical branch, and present the exact commit + dossier to the Human.
- Do not record approval until Human explicitly decides.

## 6. After Architecture approval (Draft → Preview)

- Human decision recording:

```bash
python3 scripts/survey_agent_control_v2.py approve-architecture \
  --state sources/2026-W44/production-state.json \
  --reviewed-by <human> \
  --reviewed-at <ISO-8601> \
  --review-reference <commit-or-reference>
```

Only after explicit Human APPROVED. For `REQUEST_CHANGES`, use the canonical Human Gate tooling with the Human-selected regeneration boundary.

- Drafting/synthesis uses `scripts/run_drafting_synthesis_v2_interactive.py` (see its `--help`) and stage validators.
- Reader-facing source, deterministic QA, semantic QA, exact PDF visual QA are mandatory before Candidate assembly.
- Build PDF via CI or local LuaLaTeX toolchain; verify actual PDF bytes and visual pages.
- Publication Preview requires exact committed Candidate/PDF and Human decision; never synthesize approval.

## 7. Tests

Run targeted tests for the touched stage; avoid repeating the whole suite every step.

```bash
python3 -m unittest tests.test_survey_production_v2 -v
python3 -m unittest tests.test_survey_screening_v2 -v
python3 -m unittest tests.test_survey_evidence_v2 -v
python3 -m unittest tests.test_survey_architecture_v2 -v
```

CI workflows remain in `.github/workflows/`; do not add a new GitHub Gate or change the workflow count without core-maintenance authority.

## 8. Old repositories

Read-only; never commit or push:

```text
/home/eariver/git/japanese-generative-ai-survey
/home/eariver/git/reconstruct-japanese-generative-ai-survey
```

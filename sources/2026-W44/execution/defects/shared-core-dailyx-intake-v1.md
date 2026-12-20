# Shared-Core defect — Weekly DailyX-only X Source Intake contract

## Observation

The imported Core snapshot's `survey_x_intake_v2.py` and `schemas/x-source-intake-v2.schema.json` assume every Weekly X Source Intake is fulfilled by a complete Grok Drive task/run manifest. The renewal operating policy instead has the Human place the DailyX observation corpus directly in the repository each Weekly and does not request a new Grok run each week.

## Reproduction boundary

Validating a W44 X Source Intake manifest with `policy=REQUIRED_BY_PROFILE`, `decision=NOT_REQUIRED`, `runs=[]`, `status=COMPLETE` and a valid edition-local `external/x/dailyx/dailyx-source-provenance-v0.1.json` failed with `Profile-required X intake was marked NOT_REQUIRED` before the separate supervision-commit repair.

## Impact

A DailyX-only Weekly could not materialize a canonical `x-source-intake-v2.json` or pass Discovery acceptance without either fabricating a Grok run identity or changing shared Core behavior.

## Safe edition-local workaround

W44 keeps the exact Human-placed DailyX Raw bytes under `sources/2026-W44/external/x/dailyx/raw/`, records their hashes/byte counts and Discovery bindings in `dailyx-source-provenance-v0.1.json`, and preserves DailyX as `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY`.

## Core-maintenance pointer

Separate core-maintenance commit `b70ff1e` on `main` adds strict DailyX-provenance validation for Weekly `policy=REQUIRED_BY_PROFILE`/`decision=NOT_REQUIRED` manifests while leaving the existing Grok-run path and contract/schema files unchanged. The change also binds each DailyX-provenance `discovery_ids` entry to accepted Discovery Raw references and rejects unlisted DailyX Raw references.

## Production disposition

W44 continues under the separate core-maintenance repair; no shared config/schema/docs contract file used in the W44 contract hash was changed.

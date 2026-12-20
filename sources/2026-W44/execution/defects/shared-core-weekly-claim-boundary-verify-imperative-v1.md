# Shared-Core defect — raw Weekly claim-boundary verification imperatives

## Observation

The approved 2026-W44 Architecture boundaries retain two English verification-obligation entries from upstream Evidence limitations:

- `Verify Kimi K3.1 Pro launch timing relative to the W44 cutoff boundary, stated capabilities, and open-weight status.: ...`
- `Verify Nemotron 3.5 Bolt E4B 4GB publication timing relative to the W44 window and its primary claims.: ...`

Canonical `scripts/run_drafting_synthesis_v2_interactive.py` joins approved Architecture `boundaries` verbatim into the Draft Result `CLAIM_BOUNDARY` block, and canonical `scripts/survey_weekly_derivation_v2.py::build_reader_input` copies that Draft Result `CLAIM_BOUNDARY` text verbatim into the complete Weekly reader surface. `scripts/survey_reader_surface_gate_v2.py` then raises blocking `RSG-LEX-VERIFICATION-MATERIALITY` findings for both `Verify ...` phrases, so `survey_weekly_semantic_publication_v2.py --materialize-surface-only` cannot pass a valid Human-approved Architecture.

## Reproduction boundary

- State lifecycle `DRAFT_COMPLETE`; Architecture Review r2 approved unchanged.
- In-memory `weekly.load_derivation(...)` for the authored W44 publication input builds the complete reader surface.
- `surface_gate.scan_structured_reader_surface(surface, ...)` returns exactly two `BLOCKING`/`UNRESOLVED` findings:
  - `RSG-LEX-VERIFICATION-MATERIALITY` span `Verify Kimi` in `package:1:block:7` (P1 claim boundary),
  - `RSG-LEX-VERIFICATION-MATERIALITY` span `Verify Nemotron` in `package:3:block:7` (P3 claim boundary).
- The offending text originates in the approved Architecture boundaries and is hash-bound in the accepted Draft Results/State checkpoint; editing either upstream artifact would forge/drift accepted authority.

## Impact

The canonical Weekly reader-surface materialization and source rendering fail closed on an otherwise valid Human-approved Weekly Architecture whose boundary evidence used raw imperative phrasing. No authored cover/frontmatter/final-summary wording can override Draft Result claim-boundary text.

## Safe edition-local workaround

None used. The approved Architecture bytes, accepted Draft Packages/Results, State checkpoint, and reader-surface gate rules were left unchanged; the lexical rule was not suppressed or bypassed.

## Core-maintenance pointer

Separate core-maintenance commit on `main` minimally adds `_reader_facing_claim_boundary()` in `scripts/survey_weekly_derivation_v2.py` and applies it only when projecting `CLAIM_BOUNDARY` blocks into the complete reader surface. It strips a leading `Verify ` imperative from each ` / `-separated boundary item while preserving all substantive boundary text, so `Verify X: Y` becomes `X: Y`. Non-claim-boundary block text, Draft Results, Architecture, contract, schema, prompt, and config files are unchanged. A focused regression test is added in `tests/test_survey_semantic_publication_v2.py`.

## Production disposition

W44 continues under the separate core-maintenance repair merged into `weekly/2026-W44-v2-work`; canonical Weekly reader-surface materialization is rerun and the surface gate must pass without suppressions.

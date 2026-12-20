# Shared-Core defect — Weekly closing-summary declaration keys

## Observation

The Human-approved W44 Architecture r2 declares the mandatory end-of-issue closing summary as:

```json
"publication_extensions": {
  "closing_summary": {
    "required": true,
    "position": "END_OF_ISSUE",
    "requirement": "この週の記事全体を見通してこの週の総括を必ず記事最後に入れる"
  }
}
```

with `profile_extensions = {}`.

Canonical `scripts/survey_weekly_derivation_v2.py::_closing_summary()` instead requires:

- `publication_extensions.closing_summary.heading` (non-empty string),
- `publication_extensions.closing_summary.placement == "after_body_before_references"`, and
- `profile_extensions.weekly_closing_summary.required is True` with `source == "profile_synthesis.current_interpretation"`.

The approved r2 Architecture has none of those extra canonical keys, so canonical Weekly reader projection/rendering rejects a valid Human-approved Architecture before materializing the reader surface.

## Reproduction boundary

- State lifecycle `DRAFT_COMPLETE`, Architecture Review r2 approved.
- `sources/2026-W44/architecture-v2.json` has `publication_extensions.closing_summary = {"required": true, "position": "END_OF_ISSUE", "requirement": "この週の記事全体を見通してこの週の総括を必ず記事最後に入れる"}` and `profile_extensions = {}`.
- Calling `scripts.survey_weekly_derivation_v2._closing_summary(architecture)` raises `Weekly closing summary must be required and sourced from profile_synthesis.current_interpretation`.
- The same failure blocks `survey_weekly_semantic_publication_v2.py --materialize-surface-only` and full Weekly source rendering for W44.

## Impact

A Human-approved Weekly Architecture using the r2 end-of-issue closing-summary declaration cannot materialize a reader surface or render the validated Weekly source/PDF without editing the approved Architecture bytes or forging approval. The defect is in shared Core compatibility with an approved declaration form, not in the W44 Architecture or authored prose.

## Safe edition-local workaround

None used. The approved Architecture bytes and approval record were left unchanged. Reader-facing authoring, materialization, and PDF rendering were not worked around by hand-editing canonical outputs.

## Core-maintenance pointer

Separate core-maintenance commit on `main` minimally updates `scripts/survey_weekly_derivation_v2.py::_closing_summary` to accept both:

1. the existing canonical form unchanged (explicit `heading`, `placement == "after_body_before_references"`, and `profile_extensions.weekly_closing_summary` with `required is True` and `source == "profile_synthesis.current_interpretation"`; wrong source still fails), and
2. the approved r2 equivalent end-of-issue form with `required is True`, `position == "END_OF_ISSUE"`, non-empty `requirement`, no `heading`/`placement`, and absent `weekly_closing_summary`, normalized to heading `"今週の総括"` and placement `"after_body_before_references"` (the Weekly profile source remains fixed by contract).

Malformed or mixed declarations continue to fail. A focused regression test is added in `tests/test_survey_semantic_publication_v2.py`. No contract, schema, prompt, or config file is changed.

## Production disposition

W44 continues under the separate core-maintenance repair merged into `weekly/2026-W44-v2-work`. Canonical Weekly reader-surface materialization, source rendering, and PDF build proceed against the unchanged approved Architecture r2 and unchanged W44 contract hashes.

# Shared-Core defect — LEGACY accepted-state Drafting authority

## Observation

The canonical Drafting/Synthesis interactive runner failed before writing any output on the W44 `ARCHITECTURE_ESTABLISHED` State:

```text
DM022_WRONG_FAMILY for evidence: expected PREARCH research record
```

`survey_drafting_v2_base.derive_draft_package_from_accepted_state` unconditionally called `resolve_active_research_four_refs`, which only accepts PREARCH research checkpoints. Healthy fresh editions use LEGACY same-triplet research checkpoints, so the LEGACY path of `run_drafting_synthesis_v2_interactive.py` could not derive Draft Packages even though the State and Architecture approval were valid.

## Reproduction boundary

- State lifecycle `ARCHITECTURE_ESTABLISHED`, `human_gates.architecture_review = approved`.
- `checkpoint_provenance` for `evidence`, `materiality`, and `completeness` points to the same LEGACY `CANDIDATES_NORMALIZED` checkpoint record.
- `run_drafting_synthesis_v2_interactive.py --state sources/2026-W44/production-state.json --input sources/2026-W44/execution/authoring/drafting-synthesis-input.json` raised in the LEGACY branch before creating `sources/2026-W44/draft/v2/`.

## Impact

A healthy LEGACY Weekly edition could not run canonical Drafting/Synthesis after Architecture approval without either changing the research checkpoint family or modifying shared Core behavior. No Draft Package, Draft Result, or Synthesis artifact was produced by the failed run.

## Safe edition-local workaround

None used. The W44 authored input remains unchanged and was not hand-converted into Draft artifacts.

## Core-maintenance pointer

Separate core-maintenance commit `ca3d40c8bb32df339c664b88194d5b154851b01b` on `main` makes accepted-state Drafting family-aware:

- PREARCH continues to require the exact four versioned refs from `resolve_active_research_four_refs`.
- LEGACY resolves the State-bound canonical Evidence/View/Ledger/Completeness artifacts via `resolve_checkpoint_artifact` and verifies the supplied paths and SHAs before the existing content validators run.

No contract, schema, prompt, or config file was changed.

## Production disposition

W44 continues under the separate core-maintenance repair. Verification: targeted Drafting and DM022 ordinary-consumer tests pass, and the canonical W44 Drafting/Synthesis runner is run after merging the repair into `weekly/2026-W44-v2-work`.

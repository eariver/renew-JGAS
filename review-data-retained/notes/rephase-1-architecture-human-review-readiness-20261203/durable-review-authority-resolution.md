# Durable review authority resolution — controlling corrected plan

2026-12-03. Bounded plan only. No Git/runtime/import/test/network/ref/config/commit/State/source mutation/subagents/old bound-doc edits. Read fixed deaa source/docs/Profile + saved raw + packet docs only. This file + machine are NEW and controlling for durable-authority scope; initial `durable-review-authority-plan.md`+machine are preserved unchanged, not adopted where corrected below. Tool disclosure: `apply_patch` unavailable; used `write` for 2 new files only. Root §§4–5 + independent B4/§5 control. No execution, no approval, no Draft/PDF/R4/Production/main/connector now.

Controls: packet `README.md`, `astra-working-resolution.md` FULL §§3–5 (NEW §§4–5 select rehearsal route), independent `independent-readiness-review.md` B4/§5 + machine, prior `../rephase-1-stage-validation-scaling-repair-20261123/astra-closeout-resolution.md` §6. Initial plan preserved as history.

## 0. What is preserved vs corrected

Preserved: deaa epoch note (not terminal snapshot; 14 products d591-Nov16 unchanged, Dec02 States/checkpoints only), inert origin/no canonical snapshot/UNKNOWN refs, no URL auth/no forge/no origin removal, `agent.approve_architecture` non-substitute, legacy-vs-current own-epoch distinction with no repair, docs-only ≠ Gate, minimum-4 necessity.

Corrected as controlling (independent B4 accepted by root §4):

- Initial plan §1 lumped `_current_pending_gate`, `_validate_pending_gate_surface`, `_require_expected_branch_head` as direct `record_architecture_approval` predicates. They are not. See §1.
- Initial plan §4 listed minimum-4 + profiles/checkpoints/products/source-proof but did not explicitly require raw/tasks/COPY/PREARCH/own-epoch byte retention. See §2.
- Initial plan §§7–8 framed immediate Human `R vs P vs pause`. Root selects PROPOSED rehearsal-repo prep only; no immediate R/P/pause menu, no `APPROVED/REQUEST_CHANGES` now. See §§3–5.

## 1. Direct API vs invalidation — do not conflate

Fixed deaa `scripts/survey_human_gate_v2.py` (1726 lines), read-only:

Direct `record_architecture_approval:702-767` path:

- `_state_context:83-96` (`agent.verify_agent_state_basis`, canonical State path).
- `_validate_gate_pending:454-458` only (pending `ARCHITECTURE_ESTABLISHED` Gate). NOT `_current_pending_gate`.
- `_reviewed_artifacts:293-361` (1 State + exactly 3 `gate_inputs.ARCHITECTURE_REVIEW` = minimum-4).
- `_review_commit:651-676` = `_require_review_commit:528-539` (`cat-file -e <sha>^{commit}`) + `_require_review_commit_reachable:542-551` (via `_work_branch_ref:554-576` → `refs/remotes/origin/<work_branch>` if origin configured else `refs/heads/<work_branch>`) + `_committed_file_bytes:608-648` exact blob equality for State + 3. That is the durable predicate: existence + reachability + committed bytes.
- Then delegated live checks + `agent.approve_architecture`, `_snapshot_approval:679-699`, review record `:364-408`, DM022 prepublish, `_write_review_record:411-451`.

Separate operator/invalidation path — NOT direct-approval preconditions:

- `_current_pending_gate:461-506`, `_validate_pending_gate_surface:1048-1094`, `_require_expected_branch_head:579-606` belong to `invalidate_pending_gate:1225-` (`:1259,1284-1285,1287-1293`) and request/operator flows. Keep stale-surface/identity checks in proposed operator preparation; do not falsely attribute them to direct `record_architecture_approval`.
- `_work_branch_ref` selects ref by origin-config presence; it does not authenticate URL as Production. No forge/remove origin.

Timing: review snapshot commit must preexist the first decision; approval record/snapshot (`gates/architecture-approval.json`, `gates/reviews/approvals/*-rN.json`) is written AFTER genuine `APPROVED` by the direct API. Do NOT require an approval snapshot BEFORE the first decision. Pending/null now is correct; true gap is no pushed/reachable reviewed snapshot.

## 2. Full retained closure — minimum-4 is not a bundle

Source-proof patch/manifest binds ancestry/delivery only; it does not guarantee a review snapshot.

Future rehearsal surface must retain byte-identical (existing authoritative refs only, no new hash inventory, no fetch/repin/reseal; missing/changed bytes = STOP):

- source776 + real available ancestry/own-epoch objects (init480, PREARCH own-epochs, e84, deaa; no full 26309/bulk31466/runtime-TeX claim).
- Profiles/Contract8/config: both `production-profile.json`, `config/survey-production-v2.json` incl. `gate_inputs`/`gate_at_state`/`state_authority`, contract files.
- State + forward checkpoints: both `production-state.json` (6-row history `480/480/480/e84/deaa/deaa`), `orchestration/v2/checkpoints/ISSUE_INITIALIZED.json`, `DISCOVERY_COLLECTED.json`, same-record evidence/materiality/completeness triplet `research/v2/acceptance-revisions/*/checkpoint/record.json`, `EVIDENCE_REVIEWED.json` (Selection FROM-state), `SELECTION_COMPLETE.json` (Architecture FROM-state/checkpoint); `draft/validation/publication_preview/freeze/release` null preserved. Do not infer names from TO-state.
- Active PREARCH records/proofs/decisions/completion + retained State COPY + `LOW.check_supersession_record_from_paths` 4-path proof chain.
- True root/effective Discovery/Screening/X/supplement Raw.
- Evidence tasks/results/cards, edition Views, Materiality Ledger, Completeness (`profile-completeness-v2.json`), 7+7 products (14, carried unchanged), human-readable R2 + current Japanese supplement (root §4 dossier prep, separate file).
- Validator predicates that must keep passing on retained bytes: `_state_context`, `_reviewed_artifacts`, `_validate_gate_pending`, `_require_review_commit`/`_work_branch_ref`/`_require_review_commit_reachable`/`_committed_file_bytes`/`_review_commit`, `agent.validate_agent_state` → `_validate_checkpoint_record`/`_validate_core_stage_report`/`resolve_active_research_four_refs`, `drafting.validate_architecture_approval`, `review_attention.validate_attention`, DM022 `require_research_operation_ready` at entry/prepublish.
- Artifact-only successor compatibility needs actual supported predicate validation THEN (in the future copy, after permission), not an unexecuted source-only guarantee now; no new test unit now.

Root clarification for future preparation: the list above spans lifecycle responsibilities, not an instruction to execute every predicate before approval. `drafting.validate_architecture_approval` belongs to later actual-approval/readback consumption and cannot be required to pass while Human is pending/null. Preparation verifies the pending State/dependencies and read-only reviewed-commit/byte/reachability predicates only; it must not call the mutating approval API as a validation probe. Resolve active Evidence/Views/Ledger/completeness through the typed PREARCH four refs, not inactive historical canonical filenames. Source patch/manifest alone does not restore missing own-epoch objects or Raw/COPY bytes.

## 3. Selected route — PROPOSED rehearsal repo only (not immediate R/P/pause)

Root §5 selects a dedicated explicitly Human-designated isolated rehearsal review repo as the minimal proposed future route. Genuine Human decision about this rehearsal can govern under the normal durable API without asserting Production adoption. No immediate R/P/pause choice is needed; B1–B3 dossier prep proceeds separately.

Proposed exact pattern (PROPOSED, not created; another explicit consistent name is allowed if Human names it, but do not create now):

- Workspace copy: `.rephase-1-editorial-runtime/architecture-human-review-<UTC>/candidate-work`
- Local bare for durability: `.rephase-1-editorial-runtime/architecture-human-review-<UTC>/review-origin.git` (local bare `origin` of the NEW copy only).

Profiles unchanged: `weekly/2026-W34-v2-work`, `special/efficient-llm-2026-work`. No branch rename.

Rules after permission only:

- Meaningful artifact-only snapshot commits with normal hooks/process identity; no `--allow-empty`, no amend, no object sharing/hardlinks/alternates, no blind cache copy; preserve olds.
- Normal actual `push` to the new local bare to retain the remote ref (never forge a remote-tracking ref). Current reconstruct `origin` stays untouched; new-copy `git config`/refs/remotes apply inside the explicitly permitted new copy only.
- Committed tree captures exact terminal State + configured 3 per edition plus §2 full retained inventory and current dossier (R2 + supplement), inventoried against existing authoritative refs.
- Then prove required deps/reachability/byte equality in that copy and STOP BEFORE any genuine Human decision. No `APPROVED/REQUEST_CHANGES`, no Draft/PDF.
- Source-only deaa, reviewed snapshot commit, request/operation commit, approval-result commit stay distinct.

Durability limit: local bare is persistent on-disk reachability, NOT off-host backup. Ignored runtime (`.rephase-1-editorial-runtime/`) is not bundled by the reconstruct commit. State this in any future Human request; offer minimal optional off-host retention choice (e.g., Human-named second remote/bundle path) only if Human asks — no new generic backup framework.

Not selected: Production/main writes, R4, connector transport (request-only parent/main ancestry/protected-source/actor extras not needed when direct route suffices), no actual Gate approval/Draft.

## 4. STOP points

STOP and return for instruction on: no reachable reviewed commit; origin removed/forged to satisfy predicate; `expected_branch_head` invoked as direct precondition; stale surface presented; `HUMAN_GATE_REACHED` absent; DM022 guard held; missing/changed §2 bytes (no fetch); docs-only cited as Gate; any auto-advance to Draft/PDF/R4/Production/main/connector; any relabelling of rehearsal/synthetic evidence as Production `APPROVED`; approval snapshot demanded before first decision.

## 5. Missing Human authorization (concise) + exact plan

Nothing above is authorized to execute now. Prior reconstruct commit/push permission was specific to that action and is NOT standing permission for this.

Required explicit Human permission before any write in a NEW copy only:

1. Designated rehearsal repo + retention destination: confirm workspace pattern above (or Human-named consistent alternative) and whether any off-host retention is desired (default: none; local bare only, with limit stated).
2. Two unchanged work branches confirmed for reuse in the new copy (`weekly/2026-W34-v2-work`, `special/efficient-llm-2026-work`).
3. Artifact-only snapshot commit/push/ref/config writes in the new copy only (meaningful commits, normal identity, actual push to new local bare; current origin untouched; no amend/empty/sharing/forge).
4. Preparation-only scope: retain + inventory + predicate proof, then stop before Human decision; later genuine Human review of exact bytes chooses the normal decision.

Exact plan when permission arrives (future, not now): create new workspace + local bare per §3 → copy §2 closure without object sharing → commit exact State+3 + inventory/dossier → push/retain as canonical branch head(s) → run §1 direct predicates + §2 dependency proofs → record evidence and stop. Compatibility is proved THEN by actual checks; no claim now.

Whole NOT_READY / DM021+022OPEN / audit unstarted / quality-adoption-savings OPEN. Ordinary Commit/Push Human-owned. Root review next, then independent final validates this resolution + dossier supplement (final-binding later separate).

Links: packet `README.md`, `astra-working-resolution.md` §§1–5, `independent-readiness-review.md` B4/§5 + machine, `durable-review-authority-plan.md`+machine (preserved), `substantive-readiness-correction.md`+machine, prior closeout §6 + `architecture-terminal-status-ja.md`, fixed deaa `survey_human_gate_v2.py:83-96,293-361,454-676,679-767,1048-1094,1225-`, `survey_agent_control_v2.py:919-1070,2377-2463`, `survey_production_v2.py:718-890`, `config/survey-production-v2.json:223-280,403-415`.

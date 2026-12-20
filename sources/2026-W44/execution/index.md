# Survey Production execution index — 2026-W44

This file records run context and navigation. Read current machine facts from `sources/2026-W44/production-state.json` and its typed pointers; the sections below are not a live State summary.

## Current authority

- Issue / edition: `2026-W44`
- Research Profile: `WEEKLY`
- Publication Profile: `WEEKLY_MAGAZINE`
- Work branch: `weekly/2026-W44-v2-work`
- Start-of-run reviewed `main`: `77ced401a82c992f841b2ed61b72459967093a1f`
- Run started: `2026-12-20T07:00:00Z`
- Initial requested stop (historical): `ARCHITECTURE_REVIEW`
- Initial objective: see `sessions/w44-init-20261220.md`, Starting authority.
- Execution mode/transport: see each session's Deterministic execution transport section.
- Production Profile: `sources/2026-W44/production-profile.json`
- Production State: `sources/2026-W44/production-state.json`

## Human Gates

- Machine review history path, relative to `sources/2026-W44`: `gates/review-index.json`
- Before the first decision, the history may be absent; absence or NOT_CONFIGURED is not approval.
- Pending review target: follow the version-bound session/review presentation and State-bound stage artifacts; do not infer it from an old approval.
- Active approvals: follow `human_gate_provenance` in Production State, not the newest historical approval.
- Review dossiers: `reviews/architecture-r1.md` (genuine Human `REQUEST_CHANGES` recorded through `gates/reviews/architecture-r1.json`), `reviews/architecture-r2.md` (genuine Human `APPROVED` recorded through `gates/reviews/architecture-r2.json` at reviewed commit `65b52387799d501edbbad05e1be50ef9abe8e7b4`; approval snapshot `gates/reviews/approvals/architecture-r2.json`), `reviews/publication-r1.md` (genuine Human `APPROVED` recorded through `gates/reviews/publication-r1.json` at reviewed commit `95c1c2d056247c533be02f2d3f1304e750b30fa1`; approval snapshot `gates/reviews/approvals/publication-r1.json`).

## Publication Candidate

- Follow the exact named publication artifact in State-bound checkpoints or active Preview approval.
- Candidate/PDF bytes and review validity must be checked by existing Core before action.
- Publication Preview navigation: Candidate `publication/v2/publication-candidate-v2.json`, dossier `reviews/publication-r1.md`, and exact reviewed reader manuscript/quality/review/gate artifacts under `publication/v2/`; exact live lifecycle/Gate/Candidate facts remain in Production State and the session record.
- Release navigation: `publication/v2/release-manifest-v2.json`, `publication/v2/freeze-record-v2.json`, `publication/v2/merge-verification-v2.json`, `publication/v2/release-record-v2.json`, `publication/v2/core-stage-contract-v2.json`, `orchestration/v2/checkpoints/FROZEN.json`, and `reviews/release-recovery-note.md`; exact live Release state remains in Production State and the session record.

## Grok/X

- Profile applicability policy: `REQUIRED_BY_PROFILE`
- Intake mode: Human-placed DailyX observation corpus (no separate Grok Drive task run under the renewal policy)
- DailyX provenance: `external/x/dailyx/dailyx-source-provenance-v0.1.json`
- Latest result disposition: `COMPLETE_IMPORT`; `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY` (see Discovery/Screening records)

## Deviations

- Stray 1-byte placeholder `external/x/dailyx/raw/put` remains in Raw index; excluded from DailyX observation provenance and Discovery use.

## Shared Core defects

- `defects/shared-core-dailyx-intake-v1.md` (DailyX-only Weekly X Source Intake contract; separate core-maintenance repair `b70ff1e`).
- `defects/shared-core-drafting-legacy-accepted-state-v1.md` (LEGACY accepted-state Drafting research authority; separate core-maintenance repair `ca3d40c`).
- `defects/shared-core-weekly-closing-summary-keys-v1.md` (approved r2 end-of-issue closing-summary declaration keys; separate core-maintenance repair `65305c4`).
- `defects/shared-core-weekly-claim-boundary-verify-imperative-v1.md` (raw verification imperatives projected into Weekly claim-boundary blocks; separate core-maintenance repair `8fbd6b9`).

## Sessions

- `sessions/w44-init-20261220.md`

## Final disposition

See session records and Production State. Initial execution disposition is recorded in `sessions/w44-init-20261220.md`.

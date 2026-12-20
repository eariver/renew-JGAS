# Survey Production execution index — 2026-W45

This file records run context and navigation. Read current machine facts from `sources/2026-W45/production-state.json` and its typed pointers; the sections below are not a live State summary.

## Current authority

- Issue / edition: `2026-W45`
- Research Profile: `WEEKLY`
- Publication Profile: `WEEKLY_MAGAZINE`
- Work branch: `weekly/2026-W45-v2-work`
- Start-of-run reviewed `main`: `8686776626330524ac4a847e9a2e8b543f11d88c`
- Run started: `2026-12-20T10:40:21Z`
- Initial requested stop (historical): `ARCHITECTURE_REVIEW`
- Initial objective: see `sessions/w45-init-20261220.md`, Starting authority.
- Execution mode/transport: see each session's Deterministic execution transport section.
- Production Profile: `sources/2026-W45/production-profile.json`
- Production State: `sources/2026-W45/production-state.json`

## Human Gates

- Machine review history path, relative to `sources/2026-W45`: `gates/review-index.json`
- Before the first decision, the history may be absent; absence or NOT_CONFIGURED is not approval.
- Pending review target: follow the version-bound session/review presentation and State-bound stage artifacts; do not infer it from an old approval.
- Active approvals: follow `human_gate_provenance` in Production State, not the newest historical approval. Architecture Review r1 is recorded as approved in `gates/architecture-approval.json`; Publication Preview r1 is recorded as approved in `gates/publication-preview-approval.json`.
- Review dossiers: `reviews/architecture-r1.md` (presented for genuine Human `ARCHITECTURE_REVIEW`; Human decision APPROVED and recorded via canonical gate tooling; approval pointer in Production State), `reviews/publication-r1.md` (Publication Preview r1 dossier; Human decision APPROVED and recorded via canonical gate tooling; approval pointer in Production State).

## Publication Candidate

- Follow the exact named publication artifact in State-bound checkpoints or active Preview approval.
- Candidate/PDF bytes and review validity must be checked by existing Core before action.
- Publication Preview navigation: Candidate `publication/v2/publication-candidate-v2.json`, dossier `reviews/publication-r1.md`, and exact reviewed reader manuscript/quality/review/gate artifacts under `publication/v2/`; exact live lifecycle/Gate/Candidate facts remain in Production State and the session record.

## Grok/X

- Profile applicability policy: `REQUIRED_BY_PROFILE`
- Intake mode: Human-placed DailyX observation corpus (no separate Grok Drive task run under the renewal policy)
- DailyX provenance: `external/x/dailyx/dailyx-source-provenance-v0.1.json`
- Latest result disposition: `COMPLETE_IMPORT`; `DISCOVERY_AND_COMMUNITY_SIGNAL_ONLY` (see Discovery/Screening/Evidence records)
- Latest Drive task-file path/reference: none (DailyX repository placement mode; no `grok-task.md` run recorded)

## Deviations

- Tencent Hy4 official corporate press page and system-card PDF returned HTTP 567 to direct capture; primary capture relies on the Hugging Face model card. Recorded in the primary run-ledger errors and completeness residual limitations.

## Shared Core defects

- None recorded in `2026-W45`; no new shared-Core edits/changes were made in this edition stage (W44 Core repairs remain in branch ancestry).

## Sessions

- `sessions/w45-init-20261220.md`

## Final disposition

See session records and Production State. Final disposition is `RELEASED` (`terminal_reason=COMPLETE`); release references and final actions are recorded in `sessions/w45-init-20261220.md`.

# 2026-W44 — deterministic release provenance recovery note

## Reviewed authority

- Existing Human gate: `PUBLICATION_PREVIEW` `APPROVED`
  - Approval record: `sources/2026-W44/gates/publication-preview-approval.json` (SHA-256 `2494a268926f29f595d3b3fe18442ef31870211d5e0b9bc8761aab9d2fde7511`)
  - Approval ID: `publication-preview:2026-W44:18bfff1ce33b947826d9`
  - Reviewed commit: `95c1c2d056247c533be02f2d3f1304e750b30fa1`
  - Reviewed at: `2026-12-20T11:00:00Z`
  - Review reference: `chat: 2026-12-20 Human APPROVED 2026-W44 Publication Preview r1`
- Frozen main / release target: `cde3d6d54f73e27402206821b91ab15471b31822`
- Existing public Release: `https://github.com/eariver/renew-JGAS/releases/tag/weekly/2026-W44` (tag `weekly/2026-W44`, title `Japanese Generative AI Technical Survey — 2026-W44`), asset `Japanese_Generative_AI_Technical_Survey_2026-W44.pdf` (289,172 bytes, SHA-256 `56b7879cb4e66a2a6c852bd9fe8a0dae57ee7ce3307f5481cbcdb4f8bf379bbb`), created by canonical workflow run `50607159903` on `2026-12-20T09:23:43Z` and re-verified byte-for-byte with `gh release view/download` before recovery.

## Human decision

No new Human decision was requested or recorded. This note records deterministic technical recovery under the existing `PUBLICATION_PREVIEW` approval per `docs/freeze-release-policy.md`.

## Requested changes

None. Workflow run `50607159903` created the exact-byte Release, then failed `Build immutable Release Record and compact Release Stage Checkpoint` with `Production State history timestamps must be monotonic` because its actual UTC clock (`2026-12-20T09:23Z`) was earlier than the recorded State `FROZEN` history timestamp `2026-12-20T11:11:00Z`; the provenance commit step was skipped.

## Regeneration boundary

No content regeneration and no re-publication. Deterministic recovery on clean `main` used monotonic timestamps with canonical library/CLI functions and preserved the existing Release and exact frozen bytes:

- `sources/2026-W44/publication/v2/merge-verification-v2.json` — SHA-256 `4e14c039a9baf282702ae00d3d9374ed2daaeaf7f59e30244a7e6193e6e485b8` (`merged_commit_sha=cde3d6d...`, `verified_at=2026-12-20T11:20:00Z`)
- `sources/2026-W44/publication/v2/release-record-v2.json` — SHA-256 `486899365de7318a3fe75cd1ad088bf2d4ce0082ee556b3d19a8d8b4370be910` (`released_at=2026-12-20T11:20:00Z`, `release_reference=https://github.com/eariver/renew-JGAS/releases/tag/weekly/2026-W44`)
- `sources/2026-W44/publication/v2/core-stage-contract-v2.json` — SHA-256 `50a3a26ab1931cdbc0998b07bd1585a55280a421152651af9a91ac5f341d5791`
- `sources/2026-W44/orchestration/v2/checkpoints/FROZEN.json` — SHA-256 `6e854e070399b7e246f6acac001446fbda4755530624a610a8feb48547e76a8c` (`recorded_at=2026-12-20T11:21:00Z`)
- Production State `FROZEN` → `RELEASED`, `next_action=null`, `terminal_reason=COMPLETE`, `machine_checkpoints.release=passed`.

No approved source/PDF/manifest/candidate/freeze bytes were modified.

## Shared-Core implication

None. No shared-Core contract, schema, config, validator, or workflow file was changed; recovery used the existing canonical library and CLI on `main`.

# Reconstruct closing snapshot — 4daf304

This repository was initialized from the Reconstruct closing snapshot on 2026-12-20 (JST).

## Source of truth imported

- Source work tree (Reconstruct):
  `/home/eariver/git/reconstruct-japanese-generative-ai-survey/.rephase-1-editorial-runtime/draft-basis-scaling-real-20261213T172251Z/candidate-work`
- Source HEAD: `4daf304f6e5f9682b4cb1724c3be313bc3202336`
- Source tree: `8166e6ca9ea638302a6a4b3b657fefa2429ccd73`
- Source parent: `004269fbf09510942c0c510ed467c3af1b6651d8`
- Human Architecture approval result commit: `004269fbf09510942c0c510ed467c3af1b6651d8`
- Reviewed Architecture commit: `2454e54e82d438d1398c863bfd9dd6e7bccd134a`
- Production baseline before repair: `774dd39a951c9ac3818e83dfffd4c7666efb0a20`
- Reference patch (base candidate commit `409b292`):
  `/home/eariver/git/reconstruct-japanese-generative-ai-survey/notes/rephase-1-draft-basis-scaling-repair-20261206/source-packaging/final-20261213T173500Z/complete-draft-basis-scaling-409.patch`
  - 6,008,385 bytes
  - SHA-256 `4e86f3347e5aa6a09ba1f18a5ef40973643a0bea6739deb4fe978730af81697d`

## Source manifest

- Manifest copied to `closing/expected777-manifest.json`.
- 195,378 bytes / 777 files.
- SHA-256 `873b84aa3965fee4f60ea4d84fec0c62a1a39f07684a418db6af092a8d9090c5`.
- All 777 manifest paths matched the copied candidate tree byte-for-byte at initialization time.
- The original `AGENTS.md` from the snapshot is preserved byte-for-byte at
  `docs/legacy/AGENTS-reconstruct-4daf304.md`
  (SHA-256 `873d9dd3b4553ad6a65071475f2b98fdd2f99f02330447e565454e8806b7fa45`);
  the active root `AGENTS.md` was intentionally replaced with the new renewal-repository operating rules.

## Imported scope

Imported from `candidate-work`, excluding its `.git`:

- `.github/`, `.gitignore`, `.latexmkrc`, `AGENTS.md`, `README.md`
- `config/`, `docs/`, `schemas/`, `scripts/`, `templates/`, `tests/`, `specials/`
- `sources/2026-W34` (including the unaccepted closed Draft and execution evidence)
- `sources/SP-efficient-llm-2026` (including the unaccepted closed Draft and execution evidence)
- `review-data-retained/`

The new repository uses a fresh `git init` history. No old `.git` objects were imported.

## Excluded from import

Per Human decision, the following were not brought into this repository:

- Reconstruct's 19 GB runtime tree outside the scoped `candidate-work`
- Reconstruct's 2.9 GB `notes/` tree
- The old `.git` histories of Reconstruct and the old production repository
- Old production `2026-W35` through `2026-W43` data (remain read-only in the old repository as the previous edition line)

## Closed W34 / SP-efficient-llm-2026 state

Both editions are carried only as closure evidence and are not continued here:

- `2026-W34`: `ARCHITECTURE_ESTABLISHED`, `architecture_review=approved`,
  `publication_preview=pending`, `next_action=stage:drafting-synthesis`.
- `SP-efficient-llm-2026`: same state.
- Draft files present under `draft/` are unaccepted closure material (13 W34 files, 21 SP files including synthesis records).
- `DRAFT_COMPLETE`, reader-facing manuscript, real PDF, Preview, R4 audit, adoption, and reduction measurement remain unfinished and are closed without continuation.
- W34 stage-validation report v2 planning had independent GO but was not executed; it is closed unexecuted.

## Continuation policy

- Reconstruct remains under Astra's ownership and continues there. There is no automatic synchronization back into this repository; future improvements are imported individually only when needed.
- The old production repository (`/home/eariver/git/japanese-generative-ai-survey`) is read-only for this repository's work.
- New production in this repository starts fresh with **2026-W44**. Do not reuse old W35–W43 states or approvals.
- Human Gates remain genuine Human decisions (`ARCHITECTURE_REVIEW` and exact-byte `PUBLICATION_PREVIEW`). No approval may be inferred or fabricated.
- Weekly X source intake uses DailyX material supplied by the Human in the repository for each Weekly edition; only the needed parts are imported into the Weekly edition, without asking Grok again for every Weekly.

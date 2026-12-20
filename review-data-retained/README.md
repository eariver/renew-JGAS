# review-data-retained — exact retained evidence (no approval)

This directory holds byteexact copies of 28 approved review DATA files from the workspace packet, mapped as `review-data-retained/<original-repo-relative-path>`.

- Original bases are workspace-root-relative, e.g. `notes/rephase-1-selection-architecture-resume-20261117/...`.
- Files are exact retained evidence, not reauthored independent findings or approval.
- Original headers saying `pending` historically are preserved; the final later binding controls.
- No guessed future reviewed SHA is in content; a later packet presentation can bind the actual snapshot SHA without a circular commit reference.
- Inventory `_inventory.json` counts 28 only and explicitly excludes itself, `_mapping.json` and this `README.md` (self-excluding).

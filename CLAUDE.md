# Tessaree

Tessaree is an open, machine-readable map of child development, starting with birth to age 5
and working towards age 18. The long-term aim is to grow it across ages.
Data is CC BY 4.0. Code is MIT. Owner: Sara (non-technical founder; explain changes in plain English).

## Layers
- `sources/registry.csv`: one row per framework, status ingest | check_first | cite_only.
- `source_items/<source_id>.csv`: framework items word for word (only for status ingest).
- `spine/nodes.csv`: Tessaree's own steps (draft | approved).
- `crosswalk/links.csv`: item -> node links (same_as | part_of | builds_toward; proposed | approved).

## Rules
- Framework wording lives only in `source_items/`, and only for sources with status `ingest`.
  For `check_first` and `cite_only` sources, store citations only (code, page), never text.
- Never copy framework text into `spine/`. Node statements are original wording
  (the validator rejects 6+ words in a row shared with any source item).
- Every node needs at least one entry in `sources` written as `source_id:use`
  (use is ingested | cited-only); the licence comes from the registry.
- Only ELOF, Development Matters, EYLF V2.0 and Learning Commons may have status `ingest`.
- Ages are stored as whole months only; years are derived for display (`scripts/ages.py`).
- Nothing about any individual child, ever.
- Only Sara approves nodes and links. Claude marks everything draft / proposed.
- Never change or reuse an existing node `id`.
- Ages are "typical" bands, never deadlines. Use growth-focused language.
- Run `python scripts/validate.py` and `python -m unittest discover -s tests` after every data change and fix all errors.
- Work on a branch and open a pull request; never push straight to main.
- After each task, summarise what changed and why in 3-5 plain sentences.

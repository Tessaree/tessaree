# Tessaree

Tessaree is an open, machine-readable map of child development from birth to age 8.
Data is CC BY 4.0. Code is MIT. Owner: Sara (non-technical founder; explain changes in plain English).

## Rules
- Never copy text from any source framework into data/. Indicators are original wording.
- Every node needs at least one entry in `sources` with `licence` and `use` (ingested | cited-only).
- Only ELOF, Development Matters, EYLF V2.0 and Learning Commons may be marked `ingested`.
- Never change or reuse an existing node `id`.
- Ages are "typical" bands, never deadlines. Use growth-focused language.
- Run `python scripts/validate.py` after every data change and fix all errors.
- Work on a branch and open a pull request; never push straight to main.
- After each task, summarise what changed and why in 3-5 plain sentences.

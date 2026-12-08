# Source licences

This file records every framework Tessaree draws on, its licence terms, where
those terms were checked, and when. It keeps the dataset legally clean, so
Tessaree's own data can be released under CC BY 4.0.

## How sources are used

The machine-readable list is `sources/registry.csv`; this file explains it and
records where licence terms were checked. Each source has a status:

- **ingest** (nodes record `use: ingested`): we may store the framework's
  items word for word in `source_items/<source_id>.csv`, with its IDs and
  structure, and link Tessaree nodes to them. Tessaree's own nodes in `spine/`
  are still written in our own words.
- **check_first** (nodes record `use: cited-only`): the licence is unclear.
  Treated as cite-only until the terms are confirmed.
- **cite_only** (nodes record `use: cited-only`): we may name the framework
  and point to a page or ID as a reference. Nothing from it is copied,
  adapted or ingested.

Only the four frameworks marked "ingest" below may appear as `use: ingested` in
a node. Every other source is `cited-only` until its terms are confirmed and
this file is updated.

## Sources

Fill in **Terms link** and **Date checked** when each licence page is read
and saved. A row with an empty date has not been verified yet.

| Source | Licence (as understood) | Use | Terms link | Date checked | Notes |
| --- | --- | --- | --- | --- | --- |
| Head Start ELOF | US federal publication, likely public domain (confirmation from the Office of Head Start pending) | ingest | https://headstart.gov/sites/default/files/pdf/elof-ohs-framework.pdf | | Ingested 2026-12-08. The PDF (2015, re-issued with a 2026 letter) has no copyright notice or credit line; it names HHS / ACF / Office of Head Start as publisher. Date checked stays empty until OHS confirms. |
| Development Matters (England) | Open Government Licence v3.0 | ingest | | | Include the OGL attribution line |
| EYLF V2.0 (Australia) | CC BY 4.0, except photos and trademarks | ingest | | | Ingest with citation |
| Learning Commons Knowledge Graph | CC BY 4.0 | ingest | | | Reuse its IDs for K-3 standards |
| ACARA Numeracy Progression v3 | CC BY 4.0 per the PDF; other ACARA pages say non-commercial | check_first | | | Cite only until ACARA confirms |
| ACARA Literacy Progression | CC BY-NC 4.0 | cite_only | | | |
| Te Whāriki (NZ) | CC BY-NC 4.0 | cite_only | | | |
| WHO GSED | CC BY-NC-SA 3.0 IGO | cite_only | | | |
| Learning Trajectories (Clements & Sarama) | All rights reserved | cite_only | | | Ask permission |
| Birth to 5 Matters | All rights reserved; software needs a licence | cite_only | | | |
| DRDP, Teaching Strategies GOLD | Copyrighted / commercial | cite_only | | | |
| NCMPS Montessori materials | Copyrighted; DERS is paid | cite_only | | | Possible partner |
| Florida, California and other state standards | Not yet checked | check_first | | | Check each before ingesting |

This table is a working record, not legal advice. Have an IP attorney review
it before v1.0.

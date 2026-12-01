# Data

The Tessaree map lives here, as one YAML file per strand, grouped by domain:

```
data/
└── language-literacy/
    ├── phonological-awareness.yaml
    └── early-writing.yaml
```

Each file holds a list of nodes. The required fields are set out in
`schema/node.schema.json`, and `scripts/validate.py` checks every file.

Rules for this folder:

- Indicators and examples are always original wording. Never paste or reword
  text from a source framework.
- Every node lists at least one source, with its `licence` and `use`
  (`ingested` or `cited-only`).
- Never change or reuse a node `id` once it exists.
- Ages are typical bands, never deadlines.

Everything in this folder is licensed under CC BY 4.0 (see `LICENSE`).

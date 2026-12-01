# Tessaree

An open, machine-readable map of child development from birth to age 8.

Tessaree describes development as a series of small, observable steps ("nodes"),
grouped into domains and strands. Each step says what a child typically does,
what a teacher might see, different ways a child can show it, and which
frameworks it draws on. Ages are typical bands, never deadlines: every child
grows at their own pace.

> **Status:** early setup (working towards v0.1). The first pilot covers
> Language & Literacy: phonological awareness and early writing.

## What's in this repository

```
tessaree/
├── CLAUDE.md            # instructions Claude Code reads every session
├── README.md            # this file
├── LICENSE              # CC BY 4.0, applies to the data
├── LICENSE-CODE         # MIT, applies to the code
├── LICENCES.md          # every source framework, its terms, date checked
├── CITATION.cff         # how to cite Tessaree
├── schema/              # the rules every node must follow
├── data/                # the map itself, one YAML file per strand
├── sources/             # notes and IDs about source frameworks, never copied text
├── scripts/             # validate.py and build.py (coming next)
├── dist/                # generated JSON / JSONL downloads
└── .github/workflows/   # automatic checks on every change (coming next)
```

## What a node contains

Each node is one small, observable step in a child's development. The full
rules are in [`schema/node.schema.json`](schema/node.schema.json); this is
the plain-language version. Fields marked * are required.

| Field | What it means |
| --- | --- |
| `id` * | A permanent code, e.g. `tsr.lit.pa.03`. Other tools link to it, so it is never changed or reused. |
| `domain` * | The broad area: `approaches-to-learning`, `social-emotional`, `language-literacy`, `cognition` or `perceptual-motor-physical`. |
| `strand` * | A thread within that area, e.g. `phonological-awareness`. |
| `level` * | Where this step sits in the strand. 1 is the earliest. |
| `typical_age` * | When this step is often seen, e.g. `"4-5 years"`. A typical range, never a deadline. |
| `indicator` * | One sentence, in our own words, describing what the child does. |
| `evidence_examples` * | What a teacher might see, hear or collect. At least one. |
| `ways_to_show` | Different ways a child can show this step: speaking, pointing, signing and so on. |
| `builds_towards` | The `id`s of steps this one leads on to. |
| `relates_to` | The `id`s of connected steps in other strands. |
| `next_steps` | Activity ideas that help a child move towards the next step. |
| `sources` * | The frameworks this step draws on. Each lists its `framework`, `ref` (where in it), `licence`, and `use`: `ingested` or `cited-only`. At least one. |
| `crosswalks` | Matching codes in other frameworks, e.g. `learning_commons` or `elof`. |
| `status` * | `draft`, or `reviewed` once a reviewer has checked it. |
| `reviewed_by` | Who reviewed it. Required when `status` is `reviewed`. |

See [`data/language-literacy/phonological-awareness.yaml`](data/language-literacy/phonological-awareness.yaml)
for an example.

## Licences

Tessaree uses two licences:

| What | Where | Licence |
| --- | --- | --- |
| Data: nodes, indicators, examples, next steps | `data/`, `schema/`, `dist/`, `sources/` and documentation | [CC BY 4.0](LICENSE) |
| Code: scripts and automation | `scripts/`, `.github/` | [MIT](LICENSE-CODE) |

You may reuse, adapt and build on the data for any purpose, including
commercial use, as long as you credit Tessaree. See [CITATION.cff](CITATION.cff)
for how to cite it.

Every indicator in Tessaree is original wording. Where a node draws on a
published framework, the framework is listed in that node's `sources`, with its
licence and whether it was ingested or only cited. [LICENCES.md](LICENCES.md)
records each framework's terms. Naming a framework as a source does not mean
that framework endorses Tessaree.

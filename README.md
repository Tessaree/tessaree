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
├── schema/              # the rules every node must follow (coming next)
├── data/                # the map itself, one YAML file per strand
├── sources/             # notes and IDs about source frameworks, never copied text
├── scripts/             # validate.py and build.py (coming next)
├── dist/                # generated JSON / JSONL downloads
└── .github/workflows/   # automatic checks on every change (coming next)
```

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

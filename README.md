# Tessaree

An open, machine-readable map of child development, starting with birth to
age 5 and working towards age 18.

Tessaree describes development as a series of small, observable steps ("nodes"),
grouped into domains and strands. Each step says what a child typically does and
which frameworks it draws on. Ages are typical bands, never deadlines: every
child grows at their own pace.

> **Status:** early setup (working towards v0.1). The first framework, the
> Head Start ELOF (birth to 5), has been loaded, and a first draft of
> Tessaree's own steps has been made from it. Everything is still a draft
> until a person reviews and approves it.

## What we're working towards

This part is aspirational and not in the map yet. We want each step to also
show:

- what a teacher might see;
- different ways a child can show it.

## How Tessaree is organised: three layers

Tessaree keeps three things apart, so it is always clear what came from a
published framework and what Tessaree wrote itself.

**1. The frameworks, exactly as written** (`sources/` and `source_items/`)

- `sources/registry.csv` has one row per framework: its title, publisher,
  country, web link, version, licence, how to credit it, and a status:
  - `ingest`: its licence lets us store its wording, word for word;
  - `check_first`: the licence is unclear, so we store citations only
    (codes and page numbers) until someone checks;
  - `cite_only`: we may only point to it (code and page number), never copy it.
- `source_items/<framework>.csv` has one row per indicator, kept word for
  word, with the framework's own code, domain, sub-domain and goal, the age
  range in months and the page number. Only `ingest` frameworks may have
  wording here.

**2. Tessaree's own steps, "the spine"** (`spine/nodes.csv`)

Short, observable steps in plain language, written by Tessaree and never
copied from a framework. Each step has an ID that never changes or gets
reused, a domain and strand, a typical age range in months, its place in
developmental order within the domain, and a status: `draft` or `approved`.
Ages are typical ranges, never deadlines: every child grows at their own pace.

**3. The links between them** (`crosswalk/links.csv`)

Each link joins one framework item to one Tessaree step and says how they
relate:

- `same_as`: they describe the same step;
- `part_of`: the framework item covers several steps, and this is one of them;
- `builds_toward`: the framework item is an earlier stage that leads to this step.

Each link also records who proposed it, a short reason, and its status:
`proposed` or `approved`. Only a person approves links and steps.

### Ages

Ages are always stored as whole months (for example 18, not 1.5 years).
Years are only worked out when showing an age to people, by `scripts/ages.py`.

### What Tessaree never holds

Nothing about any individual child: no names, birth dates, observations or
records. Tessaree describes development in general, not particular children.

### Checking the rules

`python scripts/validate.py` checks every file against these rules: no copied
wording from `check_first` or `cite_only` frameworks; every item has a
registered source, a licence, ages in months and a page; every link points to
an item and a step that exist; spine steps do not share six or more words in a
row with any framework; ages are whole months; and no personal data.
`python -m unittest discover -s tests` runs the automatic tests for those checks.

## What's in this repository

```
tessaree/
├── CLAUDE.md                  # instructions Claude Code reads every session
├── README.md                  # this file
├── LICENSE, LICENSE-CODE      # CC BY 4.0 (data) and MIT (code)
├── LICENCES.md                # every source framework, its terms, date checked
├── CITATION.cff               # how to cite Tessaree
├── sources/registry.csv       # layer 1: one row per framework
├── source_items/elof.csv      # layer 1: Head Start ELOF items, word for word
├── spine/nodes.csv            # layer 2: Tessaree's own steps (drafts)
├── crosswalk/links.csv        # layer 3: links from framework items to steps
├── review/elof_sample.csv     # 25 random ELOF items for a person to check
├── scripts/
│   ├── validate.py            # checks every rule above
│   ├── ages.py                # turns months into years, for display only
│   ├── extract_elof.py        # re-creates source_items/elof.csv from the PDF
│   └── make_review_sample.py  # makes a review sheet for any framework
├── tests/                     # automatic tests for validate.py and ages.py
├── data/                      # earlier plan (YAML per strand), now replaced by spine/
└── dist/                      # generated downloads (to be rebuilt from spine/)
```

### Head Start ELOF notes

The ELOF PDF is not stored here. `scripts/extract_elof.py` re-creates
`source_items/elof.csv` from the official PDF (link and checksum in the
registry). It needs `pip install -r requirements.txt`.

For each goal, ELOF gives a *developmental progression* (Birth to 9, 8 to 18
and 16 to 36 months for infants and toddlers; 36 to 48 and 48 to 60 months for
preschoolers) and then *indicators* "By 36 Months" or "By 60 Months". Both
are stored, marked `progression` or `indicator` in the `item_type` column.
Indicators are stored with the age range of the last progression band
(16-36 or 48-60 months), and the original heading is kept in `age_label`.

## Licences

Tessaree uses two licences:

| What | Where | Licence |
| --- | --- | --- |
| Data: nodes, indicators, examples, next steps | `data/`, `schema/`, `dist/`, `sources/` and documentation | [CC BY 4.0](LICENSE) |
| Code: scripts and automation | `scripts/`, `.github/` | [MIT](LICENSE-CODE) |

You may reuse, adapt and build on the data for any purpose, including
commercial use, as long as you credit Tessaree. See [CITATION.cff](CITATION.cff)
for how to cite it.

Tessaree's own steps (`spine/nodes.csv`) are original wording. The framework
items in `source_items/` are copied word for word from their publishers and
keep their own terms, recorded in [LICENCES.md](LICENCES.md). Where a node draws on a
published framework, the framework is listed in that node's `sources`, with its
licence and whether it was ingested or only cited. [LICENCES.md](LICENCES.md)
records each framework's terms. Naming a framework as a source does not mean
that framework endorses Tessaree.

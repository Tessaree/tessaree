# Skill groupings: summary (proposal only)

This is a **proposal** for Sara to review. Nothing in `spine/nodes.csv` has
been deleted, merged or renamed, and no node id has changed. Every row in
`review/skill_groupings.csv` has status `proposed`.

## The idea in one paragraph

Today each node is one step, so one skill (for example "keeps trying when
something is hard") is spread over several nodes at different ages. The
proposal makes each **skill** one record, with its **levels** as ordered
markers on it. Each level has its own typical age band in months. By default
the levels are *emerging*, *with support* and *independent*. Where what
changes is not adult help but something else (how complex, how long, how far,
who understands the child), the skill gets its own ordered level
descriptions instead. Ages stay typical bands, never deadlines.

## Nodes now vs skills proposed

"Grouped" skills join two or more nodes. "Single" skills are nodes left on
their own because nothing else in the domain is a step of the same skill.

| Domain | Nodes now | Skills proposed | Grouped | Single | Grouped, default levels | Grouped, own levels |
| --- | --- | --- | --- | --- | --- | --- |
| approaches-to-learning | 113 | 39 | 23 | 16 | 11 | 12 |
| social-emotional | 119 | 36 | 23 | 13 | 6 | 17 |
| language-communication | 77 | 22 | 12 | 10 | 1 | 11 |
| literacy | 59 | 19 | 9 | 10 | 0 | 9 |
| cognition | 77 | 23 | 17 | 6 | 7 | 10 |
| mathematics | 64 | 20 | 15 | 5 | 4 | 11 |
| physical-development | 77 | 21 | 14 | 7 | 4 | 10 |
| **Total** | **586** | **180** | **113** | **67** | **33** | **80** |

Most grouped skills (80 of 113) need their own level descriptions.
ELOF's progressions often describe growing complexity or duration rather than
less adult help, especially in language, literacy, maths and movement. The
default levels fit best in self-regulation, cooperation, science practices,
health and safety.

How age bands were set: each level's band runs from the youngest to the
oldest age of the nodes placed at that level. When several nodes share a
level, the band can be wide.

## The 10 groupings I am least sure about

1. **psk-atl-001 "Calms and copes with strong feelings"** and
   **psk-sed-030 "Calms down when upset"**: these are the same skill split
   across two domains, because ELOF repeats it under Approaches to Learning
   and Social-Emotional. They probably should be one skill. Also, the
   *with support* band (8-60 months) overlaps *independent* (16-60): toddlers
   cope alone with small upsets, while preschoolers still need help with big
   ones.
2. **psk-atl-013 "Tries another way when the first way does not work"**: the
   *independent* level starts at 16 months but *with support* is 36-48
   months. ELOF's toddler step is simpler than its preschool step, so
   default levels may be the wrong fit. Own levels by problem difficulty
   might work better.
3. **psk-atl-030 "Plays pretend"** and **psk-cog-012 "Plays pretend"**: the
   same skill in two domains (ELOF has pretend play under both Creativity and
   Cognition). Which domain should own it?
4. **psk-sed-001 "Builds close, trusting relationships with familiar
   adults"**: level 4 ("separates with little distress") may be a separate
   skill rather than the top level of attachment.
5. **psk-sed-012 "Expresses a range of feelings"**: level 2 runs to 60 months
   but level 3 ("shows complex feelings such as pride") stops at 36,
   because ELOF places complex feelings at 16-36 and "a broad range" at
   36-60. The level order may need swapping, or the levels rethinking.
6. **psk-lan-020 "Learns new words from others"**: the order of "repeats new
   words" (36-60) and "asks what new words mean" (16-60) is uncertain.
7. **psk-lan-007 "Lets others know what they need and want"**: level 5
   ("gives enough detail to get help") comes from a different ELOF goal
   (P-LC 3) and strand. It may be a separate skill.
8. **psk-mat-010 "Adds and takes away small amounts"**: counting on and
   counting back stay *with support* at 48-60 months, the same band as
   *independent*. Own levels by strategy (join and separate, then count
   on and back) may be clearer.
9. **psk-phy-015 "Takes care of own hygiene and self-care"**: a toddler node
   ("does more of own care routines") is marked *independent* at 16-36, but a
   preschool node is *with support* at 36-48. The toddler and preschool
   routines differ in difficulty.
10. **psk-phy-021 "Keeps self and others safe"**: this mixes knowing safety
    rules with acting safely, and *with support* runs to 60 months because
    road safety still needs an adult. It may be two skills.

## Other things to know

- **Cross-domain overlaps** are noted in the `reason` column, not grouped,
  because the brief was to group strand by strand. Most of them are single
  nodes that "may join" a skill in another domain.
- Where a skill pulls in a node from **another strand in the same domain**,
  the reason says so ("Pulls in ...").
- Single nodes were given the default level that best fits their wording
  (usually *independent*). Sara may prefer to leave them without a level
  until other frameworks add more steps.
- **Open PR #2 (`schema/node-schema`)** uses an older model: YAML files,
  ids like `tsr.lit.pa.03`, ages written as "4-5 years", and a `level`
  field meaning position in a strand. It conflicts with this proposal and
  with the spine in PR #3, and needs a decision before either is merged.

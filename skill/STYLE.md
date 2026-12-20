# STYLE — how the prose must read

This file exists because the report's wording is graded, and because the wording is
fixed **here** rather than by editing the report afterwards. If a generated report
reads badly, the correct repair is to add a rule to this file and regenerate.

---

## The voice

Write like a careful analyst reporting what they found to a colleague who knows the
field. Plain declarative sentences. Past tense for what was done, present tense for
what the data shows.

| | |
|---|---|
| Person | "We" for actions taken. Never "I". Never "the author". |
| Tense | "We queried ten databases." / "The gene layer shows 160 pairs." |
| Hedging | Only where the evidence is genuinely uncertain, and then say *why*. |
| Length | Most sentences under 25 words. Vary them; do not write a metronome. |

---

## The ten rules

**1. Lead with the finding, not the preamble.**

> ✗ In order to better understand the relationships between controlled substances,
> we conducted an analysis in which we examined the overlap between various
> biological entities.
>
> ✓ Only 3.6% of opioid × sedative pairs share a gene. At the outcome level, 13.2% do.

**2. Never write a sentence whose only content is a number already in a table.**
If the table says CYP3A4 appears in 128 pairs, the prose says what that *means* —
that the gene layer is almost entirely metabolic — not that the number is 128.

**3. Name the thing.** Write "CYP3A4", "fentanyl", "MeSH tree F03". Do not write
"a certain metabolic enzyme" or "the aforementioned compound".

**4. One idea per paragraph, and the first sentence carries it.** A reader
skimming only first sentences should get the argument.

**5. State negative results in the same voice as positive ones.** No "unfortunately",
no "only", no "merely". 3,808 pairs with no shared node is a finding about how
public databases record drug combinations, not a disappointment.

**6. Attribute every claim to its source in the sentence that makes it.**
"CTD records…", "ClinPGx assigns…", "The FDA's 2016 safety communication states…".
A reader must never have to guess whether a statement came from the data or from
background knowledge.

**7. Distinguish what the data says from what it means — explicitly.**

> ✓ CTD records both compounds as CYP3A4 substrates. Two substrates competing for
> one enzyme is a mechanism by which co-exposure could raise both concentrations.
> The database does not record the combination itself.

**8. When the project made a mistake, say so in one sentence and move on.**
No apology, no dwelling, no "importantly it should be noted that". Section 9 is a
record, not a confession.

> ✓ An early version classified psychiatric outcomes by keywords in the disease
> name. That conflated "substance-induced psychosis" with "psychomotor agitation",
> so we replaced it with MeSH tree numbers from CTD's own vocabulary.

**9. Use tables for anything with three or more parallel values.** Prose comparing
four numbers is harder to read than a four-row table and costs more space.

**10. End sections, do not summarise them.** The last sentence of a section should
be its sharpest point, not "In summary, this section has shown…".

---

## Banned constructions

Delete these on sight. They inflate length and say nothing.

| Banned | Why |
|---|---|
| "It is important to note that" / "It is worth mentioning" | If it were not worth mentioning you would not write it. |
| "delve into", "dive deep", "unpack", "explore the landscape of" | Filler. |
| "robust", "comprehensive", "holistic", "cutting-edge", "novel" | Claims about the work instead of the work. |
| "In today's world…" / "In the field of X, …" | Throat-clearing openings. |
| "This section will discuss…" | Just discuss it. |
| "Furthermore, Moreover, Additionally" three times in a row | Pick one, or none. |
| "leverage" (verb), "utilize" | Use "use". |
| "significant" where no statistical test was run | Say "large" or give the number. |
| "may potentially possibly" stacks | One hedge, maximum. |
| Em-dash sentence after em-dash sentence | Vary the punctuation. |
| A bulleted list of one item | Make it a sentence. |
| Rhetorical questions as section openers | Answer, do not ask. |

---

## Terms — use these exact words

| Use | Not |
|---|---|
| shared node | common node, overlapping entity, intersection point |
| gene level / outcome level | molecular level / clinical level |
| pharmacokinetic (shared enzyme or transporter) | metabolic interaction |
| pharmacodynamic (shared receptor or channel) | functional interaction |
| pre-registered | predetermined, a priori |
| evidence network | knowledge graph, interactome |
| axis compound | target compound, selected compound |
| record / recorded | data point, observation, finding |

**Never** write "predicted", "model", "machine learning", "inferred risk" or
"risk score". This project counts recorded facts; it predicts nothing.

---

## Figures and tables

- Every figure and table is **numbered and referenced in the text** before it
  appears: "Figure 4 shows…".
- Captions come from `skill/FIGURES.md`. Do not rewrite them.
- A caption is one or two sentences and states what the reader should see,
  not what the axes are.
- No figure appears without a sentence in the body that uses it.

---

## Length enforcement

After drafting, do this pass before returning the report:

1. Count the words in each section. Compare to the budget in `SKILL.md` §6.
2. For every section over budget, cut — do not reflow into another section.
3. The first cuts are: sentences restating table values, transitional sentences
   between adjacent paragraphs, and any sentence containing a banned construction.
4. If the report still exceeds 20 pages, cut §7 and §8 to half a page each before
   touching §3 or §6, which carry the highest-weighted criteria.

A report at 12 pages that keeps every conclusion scores better than one at 19.

# UniSol Pipeline — Architecture Summary

*One-page plain-language overview for someone who hasn't read all 10 prompts.*

---

## The Problem

An appliance distributor co-op (Appliance Dealers Cooperative) has a catalogue
of ~1000 product rows. Each row has a manufacturer part number, a terse
part description like `"PDT715SYVFS Ge Dishwasher SS"`, and nothing else useful.
A downstream platform (Unilog) needs 252 structured columns per product —
brand, taxonomy, 5 formatted descriptions, up to 50 attribute slots, and more.

UniSol fills that gap for 84 Appliances rows using only the raw catalogue
and 2 verified example rows as reference.

---

## What Each Stage Does

**Stage 1 — Data Profiling**: Reads 1000 rows, identifies 84 that belong to
Appliances (by Part_Manuf), classifies them into 17 sub-categories
(Dishwasher, Washer, Gas Range, Coffee Maker, etc.) using Part_Desc keywords.

**Stage 2 — Brand Resolution**: Extracts the brand name from Part_Desc
(e.g. "Ge" → "GE", "Speed Queen" → "Speed Queen"). For rows with no brand
in their description, checks whether adjacent rows in the same MPN prefix
family share a brand — if so, inherits it. 65/84 resolved; 19 cannot be
resolved and are marked UNRESOLVED.

**Stage 3 — Taxonomy Assignment**: Maps each sub-category to its two
independent hierarchies: Dept/Class/Fine (e.g. "Appliances / Large
Appliances / Dishwashers") and Classpath (e.g. "Appliances & Consumer
Electronics > Kitchen Appliances > Built-In Dishwashers"). Also defines
the ordered attribute schema — which slots (Series, Voltage, Sound Level,
etc.) apply to each sub-category, and in what order.

**Stage 4 — Manufacturer Enrichment**: For each resolved MPN, searches the
official manufacturer website (GE Appliances, KitchenAid, LG, Speed Queen,
Frigidaire, Beko, etc.) for a product page. Extracts voltage, amperage,
capacity, sound level, material, color, dimensions. Every value written
is paired with its source URL — no values come from general knowledge or
marketplaces. UNRESOLVED rows are skipped entirely.

**Stage 5 — Description Generation**: Builds 5 description fields
(INVOICE_DESC, MOBILE_DESC, SHORT_DESC, LONG_DESC1, RETAIL_DESC) using
templates reverse-engineered from the 2 ground-truth examples. Omits
template elements where data is unavailable rather than leaving placeholder
artifacts. Self-consistency test run against the 2 GT rows; scores reported
honestly (low, because those 2 rows are UNRESOLVED — no data to generate from).

**Stage 6 — UOM Normalization + Fractions**: Standardises unit abbreviations
(e.g. "inches" → "in", "dba" → "dBA") using only abbreviations directly
observed in ground truth. Converts decimal inch measurements to
hyphenated mixed-fraction notation (24.25 → 24-1/4) using a GCD/64ths
algorithm — 10 ground-truth conversions unit-tested before use.

**Stage 7 — Confidence Scoring**: Aggregates 8 signals into a row-level
confidence score (High / Medium / Low) with a specific, actionable reason
list per row. Signal sources: brand resolution outcome, enrichment status,
schema verification level, description completeness, data quality flags.
Low-confidence rows form the human reviewer's worklist.

**Stage 8 — Final Assembly**: Maps all internal field names to the exact
252-column schema in the required order. Validates the header list
programmatically (`list(output.columns) == list(expected.columns)`). Appends
CONFIDENCE_LEVEL and REVIEW_REASONS as 2 extension columns. Writes the
final CSV.

---

## The 4 Things That Differentiate This Submission

**1. Traceable sourcing with logged URLs.**
Every attribute value traces to a specific manufacturer page URL stored in
the `_source` column alongside the value. Source traceability: 100%
(432/432 enriched fields). Marketplaces and distributor sites are
explicitly excluded — if we can't find the manufacturer's own page, the
field is blank with a reason logged.

**2. Genuine confidence scoring — not decorative.**
The High/Medium/Low score is mechanically computed from 8 distinct signals.
It would be easy to give everything "Medium" and call it done. Instead: 5
rows score High (fully enriched, verified schema, explicit brand), 20 rows
score Low (flagged as "do not publish without human review"), and 59 score
Medium with specific reasons. Every non-blank `REVIEW_REASONS` cell names
the exact signal that prevented a higher score.

**3. Explicit dual-taxonomy handling.**
Dept/Class/Fine and Classpath are two independent hierarchies in the output
schema. A common mistake is deriving one from the other (e.g. generating
Classpath from Dept+Class+Fine). We populate them separately from
independent sources — because they demonstrably differ: "Large Appliances"
vs "Kitchen Appliances" for the same dishwasher.

**4. Self-consistency validation with honest reporting.**
Description templates were run against the 2 known ground-truth MPNs and
Jaccard similarity scores were computed and reported (14–29% — low, because
those rows are UNRESOLVED). We did not tune the templates to make those 2
rows score well. Overfitting to n=2 would be easy and meaningless; we
report the honest number and explain exactly why it is what it is.

---

## What the Output Contains

`outputs/UniSol_final_output_84rows.csv`:
- 84 rows × 254 columns (252 required + 2 extension)
- Header order identical to `Unihack_ Expected Output - Delivery Format.csv`
- Blank cells are legitimately blank (consistent with GT rows)
- No fabricated values

*See [`spec/evaluation_report.md`](evaluation_report.md) for full metrics.*
*See [`LIMITATIONS.md`](../LIMITATIONS.md) for what this pipeline cannot do.*

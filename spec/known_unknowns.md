# Known Unknowns
## What We Do NOT Have and Are Working Around

> This document is a plain, honest accounting of the missing master data and specifications
> that a production enrichment pipeline would normally depend on. Every item below is a
> **real gap** — not a placeholder. Workarounds are stated explicitly.

---

## Missing Master Files

### 1. Unilog Content Guidelines Document
- **What it would tell us**: official field-construction rules (description length limits, mandatory
  vs. optional fields, permitted vocabulary, sentence structures, trademark formatting rules,
  capitalisation conventions, when to use INVOICE_DESC vs. MOBILE_DESC etc.).
- **Workaround**: We inferred rules from n=2 ground-truth example rows (both dishwashers).
  These rules are hypotheses, not verified spec. They must be flagged as lower-confidence in
  any generated output.
- **Risk**: High. A single additional ground-truth row could falsify our current pattern hypotheses.

### 2. UOM Abbreviation Master List
- **What it would tell us**: the canonical mapping from unit strings (e.g. "inches", "volts",
  "decibels") to the abbreviations used in INVOICE_DESC and ATTRIBUTE_UOM fields
  (e.g. `IN`, `V`, `A`, `dBA`, `SST`).
- **Workaround**: Abbreviations observed in 2 rows: `V`, `A`, `dBA`, `in`, `SST`, `LEG`, `BLTLN`.
  We will use these directly and flag any UOM not in our observed set.
- **Risk**: Medium. We may produce non-canonical UOM strings for product types we haven't seen.

### 3. Manufacturer / Brand Master List
- **What it would tell us**: the mapping from distributor/co-op `Part_Manuf` values to actual
  `MANUFACTURER_NAME` and `BRAND_NAME` values (e.g. "Appliance Dealers Cooperative" →
  depends on the specific product line). Critical because `Part_Manuf` in the input is the
  distributor, NOT the OEM.
- **Workaround**: Extract brand signals from `Part_Desc` text via keyword detection (e.g.
  "FRIGIDAIRE", "Whirlpool", "LG", "GE", "Speed Queen"). This is brittle and will fail for
  unfamiliar brands or misspellings.
- **Risk**: High. See also: the Rheem Manufacturing / FRIGIDAIRE® anomaly documented in
  `dishwasher_ground_truth_analysis.md` §5. We cannot derive `MANUFACTURER_NAME` from
  input data alone.

### 4. List of Values (LOV) File
- **What it would tell us**: the complete set of permitted values for constrained fields
  (e.g. `Mounting Type`, `Material`, `Color`, `Series` naming conventions, `Classpath` options).
  Without this, we cannot validate that our extracted values are in-vocabulary.
- **Workaround**: Use values observed in the 2 ground-truth rows as the seed vocabulary.
  For unrecognised values, pass through the raw extracted text and flag for review.
- **Risk**: Medium-High. Fields like `Classpath` and `Mounting Type` are almost certainly
  controlled vocabularies; invalid values will fail in Unilog's ingestion pipeline.

### 5. Decimal/Fraction Conversion Table
- **What it would tell us**: the official convention for expressing mixed numbers and decimal
  dimensions in output fields (e.g. is `24.25 in` written as `24-1/4 in` or `24.25 in` or
  `24 1/4 in`?). Both ground-truth rows use fractional notation: `24-1/4 in`, `22-5/8 in`,
  `50-1/4 in`, etc.
- **Workaround**: Default to hyphenated mixed-fraction notation matching observed examples.
  This requires a decimal-to-fraction conversion function. Edge cases (thirds, sixths, etc.)
  are unvalidated.
- **Risk**: Low-Medium. The pattern is consistent in n=2 rows; risk is mainly for unusual dimensions.

### 6. The Remaining 198 Ground-Truth Rows
- **What it would tell us**: how field-construction patterns vary across sub-categories (dryers,
  washers, microwaves, ranges, refrigerators) and across different Attribute schema sets.
- **Workaround**: We are scoping Phase 1 to dishwashers only. Other sub-categories will be
  attempted with the same pattern logic but flagged as "dishwasher-pattern applied, unverified."
- **Risk**: High. Sub-category attribute schemas almost certainly differ. Applying dishwasher
  attribute slots to a dryer will produce incorrect or non-standard output.

---

## Operational Constraints

| Constraint | Impact |
|:-----------|:-------|
| n=2 ground-truth examples | All field-construction rules are statistical hypotheses from 2 data points |
| Both examples are dishwashers | Attribute schema (15 slots) is dishwasher-specific; other sub-categories unknown |
| Both examples have `Unilog_Brand = "-- No Unilog Brand --"` | Cannot validate Unilog brand resolution logic |
| `DIB_Brand` is blank in both examples | Cannot validate DIB brand field |
| No `Alternate Part Number` in either example | Cannot validate alternate MPN logic |
| Image filenames are present but actual files are not | File existence cannot be verified |

---

## What Our Output Should NOT Claim

1. **Do not present generated descriptions as "verified"** — mark all AI-generated fields
   with a confidence flag (e.g. `generated_confidence: low|medium|high`).
2. **Do not map `Part_Manuf` directly to `MANUFACTURER_NAME`** — the two fields are different
   entities in the Appliances category.
3. **Do not assume attribute slots 16–50 are always blank** — we only know they're blank for
   dishwashers in these 2 rows.
4. **Do not assume the 15-attribute dishwasher schema applies to other sub-categories**.
5. **Do not hard-code character limits** — we do not have an official spec; inferred limits
   from 2 rows are unreliable.

---

## 7. Manufacturer Own-Domain Sourcing Failure for "Display Only" SKUs

- **What happened**: Both known ground-truth MPNs (`PDSH4816AF`, `WDTS7024RZ`) were
  researched on official manufacturer domains (frigidaire.com, whirlpool.com) during
  the real Prompt 4 enrichment run. Neither domain returned a live product page for
  these specific MPNs. Both are labelled "Display Only" in `Part_Desc`.
- **Root cause hypothesis**: "Display Only" rows are likely discontinued floor-model or
  legacy SKUs that manufacturers have removed from their online product catalogues.
  The enrichment pipeline correctly returned `NOT_FOUND` for these, then downgraded
  to `SKIPPED_UNRESOLVED_BRAND` once brand resolution also failed.
- **Real-world implication**: Retailer listings (townappliance.com, fergusonhome.com,
  us-appliance.com) *do* have this data and were used in Prompt 12 to retrofit the
  two GT rows. This creates a genuine tension with the sourcing-hierarchy rule
  ("manufacturer's own site or documentation; marketplaces and distributor sites are
  explicitly excluded"). For discontinued/display-model SKUs, the manufacturer's own
  site may simply not have the data.
- **Scope of impact**: 16/84 rows (19%) in the appliance set have "Display Only"
  in Part_Desc. Of those 16: 10 are SKIPPED_UNRESOLVED_BRAND, 4 were FOUND (brand
  could be resolved from description), and 2 are MANUALLY_RETROFIT_FOR_VALIDATION.
  The 10 SKIPPED_UNRESOLVED_BRAND "Display Only" rows represent the most acute case
  of this gap.
- **Workaround used in Prompt 12**: Retailer data was accepted with explicit source-type
  flagging (`source_type: retailer`) and a distinct enrichment status
  (`MANUALLY_RETROFIT_FOR_VALIDATION`) to preserve the distinction.
- **Risk**: Medium. Retailer data may lag manufacturer updates, omit warranty details,
  or contain errors (two discrepancies were found and flagged: cycle count and depth).
  It is better than nothing but should be secondary to manufacturer-direct sourcing.

---

*Created: 2026-08-15. Update this file whenever a new master file or official spec is obtained.*

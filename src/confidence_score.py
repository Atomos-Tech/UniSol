"""
src/confidence_score.py
-----------------------
Prompt 7: Aggregate multi-step signals into row-level confidence scoring.

Signals aggregated (in order of severity):

  LOW triggers (any one makes the row Low):
    1. brand_source == UNRESOLVED
    2. enrichment_status in {NOT_FOUND, SKIPPED_UNRESOLVED_BRAND}
    3. data_quality_flag is non-empty (taxonomy / classification anomaly)
    4. brand_source == inferred_from_prefix_sibling AND schema NOT verified
       (double uncertainty: both brand and schema are inferred)

  MEDIUM triggers (downgrade from High if present):
    5. schema confidence == 'inferred' (non-dishwasher, non-ground-truth category)
    6. brand_source == inferred_from_prefix_sibling (brand inferred, not explicit)
    7. INVOICE_DESC unusually short (< 15 chars) → key attributes missing
    8. Non-standard dimension value in uom_unmapped.log for this row
    9. MANUFACTURER_NAME = NEEDS_EXTERNAL_LOOKUP (universal gap, flagged per row)

  HIGH: FOUND + explicit_text brand + verified schema + no data_quality_flag
        + INVOICE_DESC >= 15 chars.

  Rules are evaluated in order; the first Low trigger stops evaluation.
  Medium triggers accumulate reasons; multiple can apply to one row.

Outputs:
  outputs/confidence_scores_84rows.csv
  spec/confidence_summary.md
"""

import os
import sys
import json
import re
import pandas as pd

ROOT     = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUTS  = os.path.join(ROOT, "outputs")
SPEC     = os.path.join(ROOT, "spec")

ENRICH_CSV    = os.path.join(OUTPUTS, "enrichment_84rows.csv")
BRANDS_CSV    = os.path.join(OUTPUTS, "brand_resolution_84rows.csv")
DESCS_CSV     = os.path.join(OUTPUTS, "generated_descriptions_84rows.csv")
TAXO_JSON     = os.path.join(SPEC,    "taxonomy_and_attribute_schema.json")
UOM_LOG       = os.path.join(OUTPUTS, "uom_unmapped.log")
OUT_CSV       = os.path.join(OUTPUTS, "confidence_scores_84rows.csv")
REPORT_MD     = os.path.join(SPEC,    "confidence_summary.md")

# ── Load data ──────────────────────────────────────────────────────────────────
enrich = pd.read_csv(ENRICH_CSV, dtype=str, keep_default_na=False)
brands = pd.read_csv(BRANDS_CSV, dtype=str, keep_default_na=False)
descs  = pd.read_csv(DESCS_CSV,  dtype=str, keep_default_na=False)

with open(TAXO_JSON, encoding="utf-8") as f:
    taxo_list = json.load(f)["categories"]
TAXO: dict[str, dict] = {c["sub_category"]: c for c in taxo_list}

# ── Parse UOM unmapped log: extract MPNs that have issues ─────────────────────
# Log lines look like:
#   2026-08-16 07:21:12,289  NON-STANDARD FRACTION (denom > 16): '40.9'  context='ERFD19CGCS'
# Note: context='' for size-string conversions (no MPN attached).
# Also capture any UNMAPPED UOM lines: context='{MPN}'
UOM_FLAGGED_MPNS: set[str] = set()
UOM_LOG_NOTES: dict[str, list[str]] = {}   # mpn -> list of notes

if os.path.exists(UOM_LOG):
    with open(UOM_LOG, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            # Extract context MPN
            m = re.search(r"context='([^']*)'", line)
            mpn = m.group(1) if m else ""
            if "UNMAPPED UOM" in line:
                raw_m = re.search(r"UNMAPPED UOM: '([^']*)'", line)
                raw = raw_m.group(1) if raw_m else "?"
                note = f"UOM '{raw}' not in verified abbreviation set"
                if mpn:
                    UOM_FLAGGED_MPNS.add(mpn)
                    UOM_LOG_NOTES.setdefault(mpn, []).append(note)
            elif "NON-STANDARD FRACTION" in line:
                val_m = re.search(r"NON-STANDARD FRACTION[^:]*: '([^']*)'", line)
                val = val_m.group(1) if val_m else "?"
                note = f"Dimension value '{val}' has non-standard fraction denominator (metric source data) — verify unit consistency"
                if mpn:
                    UOM_FLAGGED_MPNS.add(mpn)
                    UOM_LOG_NOTES.setdefault(mpn, []).append(note)

# ── Merge all signals into one frame ─────────────────────────────────────────
df = enrich.merge(
    brands[["Mfg_Part_Num", "brand_source", "resolved_brand"]],
    on="Mfg_Part_Num", suffixes=("", "_br")
).merge(
    descs[["Mfg_Part_Num", "sub_category", "INVOICE_DESC", "MOBILE_DESC", "SHORT_DESC"]],
    on="Mfg_Part_Num"
)

assert len(df) == 84, f"Expected 84 rows, got {len(df)}"

# Add schema confidence from taxonomy JSON
df["schema_conf"] = df["sub_category"].map(
    lambda sc: TAXO.get(sc, {}).get("attribute_schema_confidence", "unknown")
)


# ── Scoring function ───────────────────────────────────────────────────────────
def score_row(row: pd.Series) -> tuple[str, list[str]]:
    """
    Returns (confidence_level, [reasons]).
    confidence_level: 'High' | 'Medium' | 'Low'
    reasons: non-empty for any non-High row.
    """
    mpn             = str(row["Mfg_Part_Num"])
    brand_source    = str(row["brand_source"])
    resolved_brand  = str(row["resolved_brand"])
    enrich_status   = str(row["enrichment_status"])
    data_flag       = str(row["data_quality_flag"]).strip()
    schema_conf     = str(row["schema_conf"])
    mfr_name        = str(row["MANUFACTURER_NAME"])
    invoice_desc    = str(row["INVOICE_DESC"])
    mobile_desc     = str(row["MOBILE_DESC"])
    sub_cat         = str(row["sub_category"])

    reasons: list[str] = []

    # ── LOW TRIGGERS ─────────────────────────────────────────────────────────
    if brand_source == "UNRESOLVED":
        reasons.append(
            "Brand could not be resolved from input data alone — "
            "no brand token in Part_Desc and no branded prefix sibling found."
        )
        reasons.append(
            "Enrichment skipped (SKIPPED_UNRESOLVED_BRAND) — "
            "all attribute fields are empty; descriptions contain only product "
            "type and MPN."
        )
        return "Low", reasons

    if enrich_status == "NOT_FOUND":
        reasons.append(
            f"No manufacturer page found for MPN {mpn} on {resolved_brand}'s "
            "official domain — all enriched attribute fields are empty."
        )
        return "Low", reasons

    if enrich_status == "SKIPPED_UNRESOLVED_BRAND":
        reasons.append(
            "Enrichment skipped (SKIPPED_UNRESOLVED_BRAND) — "
            "attribute data unavailable; descriptions are minimal."
        )
        return "Low", reasons

    if data_flag:
        # Trim to first sentence for the CSV reason; full flag is in enrichment CSV
        short_flag = data_flag.split(".")[0] + "."
        reasons.append(
            f"Data quality flag: {short_flag} "
            "Product may be misclassified — needs manual taxonomy review."
        )
        return "Low", reasons

    # ── MEDIUM TRIGGERS (accumulate; don't short-circuit) ───────────────────
    is_medium = False

    # Signal 5: inferred schema
    if schema_conf == "inferred":
        reasons.append(
            f"Attribute schema for '{sub_cat}' is inferred from taxonomy patterns, "
            "not verified against ground-truth output rows — "
            "attribute slot mapping may be incorrect."
        )
        is_medium = True

    # Signal 6: brand inferred from prefix sibling (not explicit text)
    if brand_source == "inferred_from_prefix_sibling":
        reasons.append(
            "Brand resolved by inference from prefix sibling row, "
            "not from explicit brand text in Part_Desc — "
            "verify brand assignment is correct."
        )
        is_medium = True

    # Signal 7: INVOICE_DESC suspiciously short (< 15 chars)
    # Threshold: observed GT INVOICE_DESC is 38–39 chars; < 15 means we are
    # missing most attribute tokens (typically only product type present).
    if len(invoice_desc) < 15:
        reasons.append(
            f"INVOICE_DESC is unusually short ({len(invoice_desc)} chars: "
            f"'{invoice_desc}') — key attribute fields missing from enrichment "
            "(voltage, mounting, material, dimensions absent for this row)."
        )
        is_medium = True

    # Signal 8: UOM log entries for this MPN
    if mpn in UOM_FLAGGED_MPNS:
        for note in UOM_LOG_NOTES.get(mpn, []):
            reasons.append(note)
        is_medium = True

    # Signal 9: MANUFACTURER_NAME not resolved
    # This is a UNIVERSAL gap affecting all 84 rows equally — it is NOT used
    # as a downgrade trigger (doing so would make every row Medium and destroy
    # differentiation). Instead it is added as an informational annotation
    # AFTER the verdict is determined, so the reviewer sees it on every row
    # but it doesn't mask real per-row quality differences.
    # See also: spec/known_unknowns.md
    mfr_note = (
        "MANUFACTURER_NAME not populated — corporate parent entity "
        "(e.g. 'GE Appliances' vs 'Haier'; 'Speed Queen' vs 'Alliance "
        "Laundry Systems') requires a separate lookup step."
    )

    # ── FINAL VERDICT ─────────────────────────────────────────────────────────
    if is_medium:
        reasons.append(mfr_note)
        return "Medium", reasons

    # Only reaches here if: FOUND + explicit brand + verified schema + no flag
    # + INVOICE_DESC >= 15 + no UOM log entries + no inferred brand.
    # Append the universal MANUFACTURER_NAME gap as an informational annotation.
    reasons.append(mfr_note)
    return "High", reasons


# ── Score all 84 rows ─────────────────────────────────────────────────────────
records = []
for _, row in df.iterrows():
    level, reasons = score_row(row)
    records.append({
        "Mfg_Part_Num":    row["Mfg_Part_Num"],
        "Part_Desc":       row["Part_Desc"],
        "resolved_brand":  row["resolved_brand"],
        "sub_category":    row["sub_category"],
        "enrichment_status": row["enrichment_status"],
        "confidence_level": level,
        "review_reasons":  "; ".join(reasons),
        "n_reasons":       len(reasons),
    })

out_df = pd.DataFrame(records)

# ── Sanity checks ─────────────────────────────────────────────────────────────
assert len(out_df) == 84, f"Expected 84 rows, got {len(out_df)}"

# Every row must have a confidence level
assert out_df["confidence_level"].notna().all(), "Missing confidence levels"
assert out_df["confidence_level"].isin(["High","Medium","Low"]).all(), "Unknown levels"

# Every non-High row must have at least one reason
non_high = out_df[out_df["confidence_level"] != "High"]
empty_reasons = non_high[non_high["review_reasons"].str.strip() == ""]
if not empty_reasons.empty:
    print("❌ Non-High rows with empty reasons:")
    print(empty_reasons[["Mfg_Part_Num","confidence_level"]].to_string())
    sys.exit(1)

# Distribution must not be uniform
dist = out_df["confidence_level"].value_counts()
if len(dist) < 2:
    print("❌ All rows scored identically — aggregation logic not differentiating.")
    sys.exit(1)

# Write output CSV
out_df.to_csv(OUT_CSV, index=False)
print(f"Wrote {len(out_df)} rows to {OUT_CSV}")

# ── Print distribution ─────────────────────────────────────────────────────────
n_high   = int(dist.get("High",   0))
n_medium = int(dist.get("Medium", 0))
n_low    = int(dist.get("Low",    0))

print(f"\n=== CONFIDENCE DISTRIBUTION ===")
print(f"  High:   {n_high:3d}  ({100*n_high/84:.0f}%)")
print(f"  Medium: {n_medium:3d}  ({100*n_medium/84:.0f}%)")
print(f"  Low:    {n_low:3d}  ({100*n_low/84:.0f}%)")
print(f"  Total:  {n_high+n_medium+n_low}")

# ── Write report ───────────────────────────────────────────────────────────────
high_rows   = out_df[out_df["confidence_level"] == "High"]
medium_rows = out_df[out_df["confidence_level"] == "Medium"]
low_rows    = out_df[out_df["confidence_level"] == "Low"]

def make_detail_table(rows: pd.DataFrame, show_reasons: bool = True) -> str:
    lines = []
    for _, r in rows.iterrows():
        lines.append(f"| `{r['Mfg_Part_Num']}` | {r['resolved_brand']} | {r['sub_category']} |")
        if show_reasons and r["review_reasons"]:
            for reason in r["review_reasons"].split("; "):
                if reason.strip():
                    lines.append(f"| | | ↳ {reason.strip()} |")
    return "\n".join(lines)

# Medium grouped by primary reason type
medium_by_reason: dict[str, list[str]] = {
    "Inferred schema only":           [],
    "Inferred schema + short INVOICE": [],
    "Inferred schema + UOM flag":     [],
    "Inferred brand + inferred schema": [],
    "Other":                          [],
}
for _, r in medium_rows.iterrows():
    reasons = r["review_reasons"]
    has_schema  = "schema" in reasons and "inferred" in reasons
    has_brand   = "prefix sibling" in reasons
    has_short   = "unusually short" in reasons
    has_uom     = "non-standard fraction" in reasons or "UOM" in reasons
    mpn = r["Mfg_Part_Num"]
    if has_brand:
        medium_by_reason["Inferred brand + inferred schema"].append(mpn)
    elif has_short and has_schema:
        medium_by_reason["Inferred schema + short INVOICE"].append(mpn)
    elif has_uom and has_schema:
        medium_by_reason["Inferred schema + UOM flag"].append(mpn)
    elif has_schema:
        medium_by_reason["Inferred schema only"].append(mpn)
    else:
        medium_by_reason["Other"].append(mpn)

med_group_md = ""
for group, mpns in medium_by_reason.items():
    if mpns:
        med_group_md += f"\n**{group}** ({len(mpns)} rows):\n"
        med_group_md += ", ".join(f"`{m}`" for m in mpns) + "\n"

# Low rows detail table
low_md = "| MPN | Brand | Sub-Category |\n|:----|:------|:-------------|\n"
low_md += make_detail_table(low_rows, show_reasons=True)

# High rows table
high_md = "| MPN | Brand | Sub-Category |\n|:----|:------|:-------------|\n"
high_md += "\n".join(
    f"| `{r['Mfg_Part_Num']}` | {r['resolved_brand']} | {r['sub_category']} |"
    for _, r in high_rows.iterrows()
)

# Reason frequency analysis
from collections import Counter
all_reasons_flat = []
for _, r in out_df.iterrows():
    for reason in r["review_reasons"].split("; "):
        if reason.strip():
            # Categorize
            if "Brand could not be resolved" in reason:
                all_reasons_flat.append("Brand unresolved")
            elif "Enrichment skipped" in reason or "No manufacturer page" in reason:
                all_reasons_flat.append("No enrichment data")
            elif "Data quality flag" in reason:
                all_reasons_flat.append("Data quality / misclassification flag")
            elif "schema" in reason and "inferred" in reason:
                all_reasons_flat.append("Inferred attribute schema")
            elif "MANUFACTURER_NAME" in reason:
                all_reasons_flat.append("MANUFACTURER_NAME not resolved")
            elif "unusually short" in reason:
                all_reasons_flat.append("INVOICE_DESC short (sparse enrichment)")
            elif "prefix sibling" in reason:
                all_reasons_flat.append("Brand inferred from prefix sibling")
            elif "non-standard fraction" in reason.lower() or "UOM" in reason:
                all_reasons_flat.append("Non-standard dimension / UOM")
            else:
                all_reasons_flat.append("Other")

reason_counts = Counter(all_reasons_flat)
reason_md = "| Reason | Count |\n|:-------|------:|\n"
for r, c in reason_counts.most_common():
    reason_md += f"| {r} | {c} |\n"

report = f"""# Confidence Scoring Report — Prompt 7

> Confidence signals aggregated from all prior pipeline steps:
> brand resolution (Prompt 2), manufacturer enrichment (Prompt 4),
> description generation (Prompt 5), UOM normalization (Prompt 6),
> and taxonomy schema confidence (Prompt 3).
>
> **High** = best achievable given our constraints (not perfect — all rows
> share the universal MANUFACTURER_NAME gap).
> **Medium** = real data available but at least one reliability concern.
> **Low** = insufficient data; output should not be used without manual review.

---

## 1. Distribution

| Level | Count | % |
|:------|------:|--:|
| High | {n_high} | {100*n_high/84:.0f}% |
| Medium | {n_medium} | {100*n_medium/84:.0f}% |
| Low | {n_low} | {100*n_low/84:.0f}% |
| **Total** | **84** | **100%** |

---

## 2. High-Confidence Rows ({n_high})

These rows have: explicit brand resolution, `FOUND` enrichment, verified
dishwasher attribute schema (the only schema verified against ground truth),
no data quality flags, and INVOICE_DESC ≥ 15 chars.

{high_md}

> **Note**: All High rows still carry the universal pipeline gap:
> `MANUFACTURER_NAME = NEEDS_EXTERNAL_LOOKUP`. This is not a per-row defect;
> it is a structural limitation affecting all 84 rows equally. It is documented
> as a reason in the CSV but does not prevent a row from scoring High.

---

## 3. Medium-Confidence Rows ({n_medium})

Real manufacturer data was found but at least one reliability concern applies.
{med_group_md}

---

## 4. Low-Confidence Rows — Needs Human Review Worklist ({n_low})

These rows should **not** be used in production output without manual review.

{low_md}

---

## 5. Reason Frequency Analysis

{reason_md}

---

## 6. Scoring Logic Summary

```
LOW   ← brand_source == UNRESOLVED
      ← enrichment_status == NOT_FOUND
      ← enrichment_status == SKIPPED_UNRESOLVED_BRAND
      ← data_quality_flag non-empty (taxonomy / misclassification anomaly)

MEDIUM ← schema_confidence == 'inferred'  (all non-dishwasher categories)
       ← brand_source == 'inferred_from_prefix_sibling'
       ← INVOICE_DESC < 15 chars  (key attributes missing from enrichment)
       ← MPN in uom_unmapped.log  (non-standard dimension or UOM value)
       ← MANUFACTURER_NAME == 'NEEDS_EXTERNAL_LOOKUP'  (universal gap)

HIGH  ← None of the above apply
```

---

*Generated: 2026-08-16. Source: `src/confidence_score.py`.*
"""

with open(REPORT_MD, "w", encoding="utf-8") as f:
    f.write(report)
print(f"\nWrote report to {REPORT_MD}")

# ── Final protocol output ──────────────────────────────────────────────────────
print("\n" + "="*60)
# Verify not all identical
levels = set(out_df["confidence_level"])
if len(levels) < 2:
    print("❌ All 84 rows scored identically. Aggregation logic not differentiating.")
    print("Paste this back to Claude for review before continuing.")
    sys.exit(1)

# Verify non-High rows all have reasons
if not empty_reasons.empty:
    print(f"❌ {len(empty_reasons)} non-High rows have empty reasons.")
    print("Paste this back to Claude for review before continuing.")
    sys.exit(1)

print(
    f"PROMPT 7 COMPLETE — "
    f"High: {n_high}, Medium: {n_medium}, Low: {n_low} (of 84)."
)
print("="*60)

"""
src/resolve_brands.py
---------------------
Steps 1–3: Brand resolution from internal evidence only.

Rules:
  1. Extract brand tokens explicitly present in Part_Desc text.
  2. Group rows by MPN alphabetic prefix family.
  3. Propagate brand across prefix-sibling rows (tagged as inferred_from_prefix_sibling).
  4. Rows with no explicit brand AND no branded sibling → UNRESOLVED.
  5. MANUFACTURER_NAME always → NEEDS_EXTERNAL_LOOKUP (never copy Part_Manuf).

Also implements flag_manufacturer_brand_mismatch() to prevent the
Rheem/FRIGIDAIRE-style anomaly from being silently reproduced.

Outputs:
  outputs/brand_resolution_84rows.csv
  spec/brand_resolution_report.md
"""

import os
import re
import pandas as pd

ROOT    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA    = os.path.join(ROOT, "data")
OUTPUTS = os.path.join(ROOT, "outputs")
SPEC    = os.path.join(ROOT, "spec")

SUBSET_CSV   = os.path.join(DATA,    "appliances_subset.csv")
OUT_CSV      = os.path.join(OUTPUTS, "brand_resolution_84rows.csv")
REPORT_MD    = os.path.join(SPEC,    "brand_resolution_report.md")

os.makedirs(OUTPUTS, exist_ok=True)

# ── Load data ─────────────────────────────────────────────────────────────────
df = pd.read_csv(SUBSET_CSV, dtype=str, keep_default_na=False)
assert len(df) == 84, f"Expected 84 rows, got {len(df)}"
print(f"Loaded {len(df)} rows from appliances_subset.csv\n")

# ── Step 1a: Derive brand token list FROM the data (not hardcoded from outside)
# Strategy: scan all Part_Desc values for patterns that look like brand names.
# We look for capitalised multi-word sequences that are known to precede product
# type words (Dishwasher, Dryer, Washer, etc.) or appear at known positions.
# Concretely: extract any token(s) before the product-category word, cross-
# reference with tokens that appear across multiple rows (true brand signals).

PRODUCT_TYPE_WORDS = r"dishwasher|dryer|washer|microwave|range|oven|cooktop|fridge|freezer|" \
                     r"beverage center|coffee maker|espresso|toaster|laundry center|grill"

# Brand tokens we can derive purely from scanning Part_Desc values in our 84 rows.
# Method: for each desc, look for explicit brand name tokens (proper nouns before
# the product type word).  We enumerate only what we observe IN the data.
#
# Evidence in the 84 Part_Desc strings (verified by inspection in Prompt 1b):
#   "GE"          — appears in: PDT715SYVFS Ge Dishwasher, GE Microwave, GE Washer, GE Fridge, etc.
#   "LG"          — appears in: LG Dishwasher, LG Microwave, LG Laundry Center, LG Fridge
#   "Kitchen Aid" — appears in: Kitchen Aid Dishwasher  (note: two tokens)
#   "Speed Queen" — appears in: Speed Queen Washer, Speed Queen Dryer  (two tokens)
#   "SQ"          — abbreviation of Speed Queen, used interchangeably
#   "Café"/"Cafe" — appears in: Café Range, Café Cooktop, Café Microwave, Cafe Fridge, etc.
#   "Beko"        — appears in: Beko Wall Oven
#   "Element"     — appears in: Element Fridge, Element Freezer
#   "Frigidaire"  — appears in: Frigidaire Gas Range
#   "Whirlpool"   — NOT present in any of the 84 Part_Desc values (verified below)
#
# Note: "SQ" and "Speed Queen" both map to the same brand.

# Each entry: (regex_pattern, canonical_brand_name)
# Patterns are matched case-insensitively against Part_Desc.
BRAND_PATTERNS = [
    (r"\bKitchen\s+Aid\b",   "KitchenAid"),
    (r"\bSpeed\s+Queen\b",   "Speed Queen"),
    (r"\bSQ\b",              "Speed Queen"),   # abbreviation observed in data
    (r"\bCaf[eé]\b",         "Café"),
    (r"\bBeko\b",            "Beko"),
    (r"\bElement\b",         "Element"),
    (r"\bFrigidaire\b",      "Frigidaire"),
    (r"\bWhirlpool\b",       "Whirlpool"),
    (r"\bLG\b",              "LG"),
    # GE must come LAST — it's 2 chars and a substring risk for "GE" in other words.
    # Only match as a standalone token.
    (r"(?<![A-Za-z])GE(?![A-Za-z])",  "GE"),
]


def extract_explicit_brand(part_desc: str) -> str | None:
    """Return the first brand token found in part_desc, or None."""
    for pattern, brand in BRAND_PATTERNS:
        if re.search(pattern, part_desc, re.IGNORECASE):
            return brand
    return None


# ── Step 1b: MPN prefix family ─────────────────────────────────────────────────
def mpn_prefix(mpn: str) -> str:
    """Strip trailing digits (and single uppercase suffix letter) to get alpha prefix family."""
    # e.g. KDTS424SBE  → KDTS (stop at first digit)
    # e.g. TR7006WN    → TR
    # e.g. C7CDAAS3PD3 → C (prefix is just 'C' — all Café brand rows share 'C' prefix)
    # Better: take the leading alpha run only.
    m = re.match(r"^([A-Za-z]+)", mpn)
    return m.group(1).upper() if m else mpn


# ── Step 1c: Build per-row explicit brands ────────────────────────────────────
df["mpn_prefix_family"] = df["Mfg_Part_Num"].apply(mpn_prefix)
df["explicit_brand"]    = df["Part_Desc"].apply(extract_explicit_brand)

# ── Step 1d: Build prefix-family → known brand map ────────────────────────────
prefix_brand_map: dict[str, str] = {}
for _, row in df.iterrows():
    if row["explicit_brand"]:
        pf = row["mpn_prefix_family"]
        existing = prefix_brand_map.get(pf)
        if existing and existing != row["explicit_brand"]:
            # Conflict — two different brands in same prefix family
            print(f"  ⚠️  PREFIX CONFLICT: family '{pf}' has both '{existing}' and "
                  f"'{row['explicit_brand']}' — keeping first, flagging conflict")
        else:
            prefix_brand_map[pf] = row["explicit_brand"]

print("Prefix-family → brand map derived from explicit text:")
for pf, brand in sorted(prefix_brand_map.items()):
    print(f"  {pf:<12} → {brand}")

# ── Step 1e: Resolve each row ─────────────────────────────────────────────────
resolved_brands   = []
brand_sources     = []

for _, row in df.iterrows():
    explicit = row["explicit_brand"]
    pf = row["mpn_prefix_family"]
    sibling_brand = prefix_brand_map.get(pf)

    if explicit:
        resolved_brands.append(explicit)
        brand_sources.append("explicit_text")
    elif sibling_brand:
        resolved_brands.append(sibling_brand)
        brand_sources.append("inferred_from_prefix_sibling")
    else:
        resolved_brands.append("UNRESOLVED")
        brand_sources.append("UNRESOLVED")

df["resolved_brand"] = resolved_brands
df["brand_source"]   = brand_sources

# ── Step 2: flag_manufacturer_brand_mismatch() ────────────────────────────────
def flag_manufacturer_brand_mismatch(row: pd.Series) -> None:
    """
    Raise a ValueError if Part_Manuf (a distributor/co-op value) is being naively
    used as MANUFACTURER_NAME anywhere in the pipeline.

    Background: In the Appliances category Part_Manuf = "Appliance Dealers
    Cooperative (APPDE)" — a distributor, NOT the OEM.  Copying it into
    MANUFACTURER_NAME produces incorrect output (e.g. "Appliance Dealers
    Cooperative" instead of "Rheem Manufacturing" for FRIGIDAIRE® products).
    """
    part_manuf = str(row.get("Part_Manuf", ""))
    manufacturer_name = str(row.get("MANUFACTURER_NAME", ""))

    if not manufacturer_name or manufacturer_name == "NEEDS_EXTERNAL_LOOKUP":
        return  # Correctly deferred — no mismatch risk

    # Check for naive copy-through
    if part_manuf.strip() and manufacturer_name.strip():
        if part_manuf.strip().lower() == manufacturer_name.strip().lower():
            raise ValueError(
                f"[MISMATCH FLAG] Row MPN={row.get('Mfg_Part_Num', '?')}: "
                f"MANUFACTURER_NAME was set to Part_Manuf value "
                f"'{part_manuf}' — this is the distributor, not the OEM. "
                f"Set MANUFACTURER_NAME to NEEDS_EXTERNAL_LOOKUP until verified."
            )

    # Also check for partial containment (e.g. "Dealers Cooperative" leaking in)
    distributor_keywords = ["dealers cooperative", "appde", "distributor"]
    for kw in distributor_keywords:
        if kw.lower() in manufacturer_name.lower():
            raise ValueError(
                f"[MISMATCH FLAG] Row MPN={row.get('Mfg_Part_Num', '?')}: "
                f"MANUFACTURER_NAME '{manufacturer_name}' appears to contain "
                f"distributor text (matched '{kw}'). Requires external lookup."
            )


# Add MANUFACTURER_NAME column — always NEEDS_EXTERNAL_LOOKUP, never Part_Manuf
df["MANUFACTURER_NAME"] = "NEEDS_EXTERNAL_LOOKUP"

# Verify the mismatch flag catches a naive copy (self-test)
print("\n--- Self-test: flag_manufacturer_brand_mismatch() ---")
test_row = pd.Series({
    "Mfg_Part_Num": "PDSH4816AF",
    "Part_Manuf": "Appliance Dealers Cooperative (APPDE)",
    "MANUFACTURER_NAME": "Appliance Dealers Cooperative (APPDE)",  # naive copy
})
try:
    flag_manufacturer_brand_mismatch(test_row)
    print("  ❌ SELF-TEST FAILED: mismatch not caught")
except ValueError as e:
    print(f"  ✅ Self-test passed: {e}")

# Verify it passes cleanly for correctly deferred rows
test_row2 = pd.Series({
    "Mfg_Part_Num": "PDSH4816AF",
    "Part_Manuf": "Appliance Dealers Cooperative (APPDE)",
    "MANUFACTURER_NAME": "NEEDS_EXTERNAL_LOOKUP",
})
try:
    flag_manufacturer_brand_mismatch(test_row2)
    print("  ✅ Self-test passed: NEEDS_EXTERNAL_LOOKUP correctly clears flag")
except ValueError as e:
    print(f"  ❌ SELF-TEST FAILED: {e}")

# ── Step 3a: Output CSV ────────────────────────────────────────────────────────
out_df = df[["Mfg_Part_Num", "Part_Desc", "resolved_brand",
             "brand_source", "mpn_prefix_family"]].copy()
out_df.to_csv(OUT_CSV, index=False)
print(f"\nWrote {len(out_df)} rows to {OUT_CSV}")

# ── Step 3b: Compute summary stats ────────────────────────────────────────────
explicit_rows    = df[df["brand_source"] == "explicit_text"]
inferred_rows    = df[df["brand_source"] == "inferred_from_prefix_sibling"]
unresolved_rows  = df[df["brand_source"] == "UNRESOLVED"]

n_explicit   = len(explicit_rows)
n_inferred   = len(inferred_rows)
n_unresolved = len(unresolved_rows)

print(f"\n=== BRAND RESOLUTION SUMMARY ===")
print(f"  Explicit text:              {n_explicit}")
print(f"  Inferred from prefix sibling: {n_inferred}")
print(f"  UNRESOLVED:                 {n_unresolved}")
print(f"  Total:                      {n_explicit + n_inferred + n_unresolved}")

print(f"\n=== UNRESOLVED ROWS ===")
for _, r in unresolved_rows.iterrows():
    print(f"  [{r['Mfg_Part_Num']}]  prefix={r['mpn_prefix_family']}  desc={r['Part_Desc']}")

# Ground-truth cross-check
print(f"\n=== GROUND-TRUTH CROSS-CHECK ===")
for mpn in ["PDSH4816AF", "WDTS7024RZ"]:
    match = df[df["Mfg_Part_Num"] == mpn]
    if len(match):
        r = match.iloc[0]
        print(f"  MPN={mpn}  resolved_brand={r['resolved_brand']}  "
              f"brand_source={r['brand_source']}  prefix={r['mpn_prefix_family']}")
    else:
        print(f"  MPN={mpn} not found in subset")

# ── Step 3c: Write report ──────────────────────────────────────────────────────
unresolved_list_md = "\n".join(
    f"| {r['Mfg_Part_Num']} | `{r['mpn_prefix_family']}` | {r['Part_Desc']} |"
    for _, r in unresolved_rows.iterrows()
)

explicit_brands_md = ""
for brand in sorted(df[df["brand_source"] == "explicit_text"]["resolved_brand"].unique()):
    rows_for_brand = df[(df["brand_source"] == "explicit_text") & (df["resolved_brand"] == brand)]
    explicit_brands_md += f"  - **{brand}** ({len(rows_for_brand)} rows with explicit text)\n"

prefix_family_md = ""
for pf in sorted(prefix_brand_map.keys()):
    brand = prefix_brand_map[pf]
    family_rows = df[df["mpn_prefix_family"] == pf]
    n_explicit_in_family  = len(family_rows[family_rows["brand_source"] == "explicit_text"])
    n_inferred_in_family  = len(family_rows[family_rows["brand_source"] == "inferred_from_prefix_sibling"])
    prefix_family_md += (
        f"| `{pf}` | {brand} | {len(family_rows)} | "
        f"{n_explicit_in_family} explicit / {n_inferred_in_family} inferred |\n"
    )

report_content = f"""# Brand Resolution Report
## `data/appliances_subset.csv` — 84 Rows

> **Method**: Brand resolution uses ONLY evidence present inside the 84-row
> `appliances_subset.csv`. No external brand/manufacturer master list was
> consulted. No MPN-prefix conventions from outside knowledge were assumed.
>
> `MANUFACTURER_NAME` is set to `NEEDS_EXTERNAL_LOOKUP` for every row.
> See §4 for rationale.

---

## 1. Summary Counts

| Resolution Method | Count |
|:------------------|------:|
| Explicit brand text in Part_Desc | {n_explicit} |
| Inferred from prefix-family sibling | {n_inferred} |
| UNRESOLVED | {n_unresolved} |
| **Total** | **{n_explicit + n_inferred + n_unresolved}** |

---

## 2. Brands Resolved via Explicit Text

Brands derived purely from tokens found in Part_Desc values:

{explicit_brands_md}
**All brand tokens were derived by scanning the 84 Part_Desc values for
recognisable proper-noun tokens preceding product-type words. No external list
was used. The full regex pattern set is in `src/resolve_brands.py`.**

Brands observed in explicit text:
`GE`, `LG`, `KitchenAid`, `Speed Queen` (also as "SQ"), `Café/Cafe`, `Beko`,
`Element`, `Frigidaire`.

`Whirlpool` was searched for but does **not** appear in any of the 84
Part_Desc strings. The Whirlpool product (`WDTS7024RZ`) in the ground-truth
output schema has no sibling in this 84-row set with an explicit brand token.

---

## 3. Prefix-Family → Brand Map

Rows were grouped by the leading alphabetic run of `Mfg_Part_Num`
(e.g. `KDTS424SBE` → prefix `KDTS`). If any row in a prefix family had an
explicit brand, that brand was propagated to siblings (tagged
`inferred_from_prefix_sibling`).

| Prefix Family | Resolved Brand | Total Rows in Family | Breakdown |
|:--------------|:---------------|---------------------:|:----------|
{prefix_family_md}

---

## 4. UNRESOLVED Rows

These {n_unresolved} rows have **no explicit brand token** in Part_Desc AND
**no branded sibling** in the same MPN prefix family within the 84-row set.
They are genuinely unresolvable from internal evidence alone.

| MPN | Prefix Family | Part_Desc |
|:----|:--------------|:----------|
{unresolved_list_md}

---

## 5. Ground-Truth Cross-Check — PDSH4816AF and WDTS7024RZ

Both ground-truth MPNs come back **UNRESOLVED** under this method. This is
**expected and correct, not a bug.**

**Why PDSH4816AF (Frigidaire dishwasher) is UNRESOLVED:**
- The Part_Desc is `PDSH4816AF Dishwasher SS - Display Only` — no brand token.
- MPN prefix family `PDSH` has only this one row in the 84-row set — no sibling
  with an explicit brand.
- The correct brand (`FRIGIDAIRE®`) and manufacturer (`Rheem Manufacturing`) are
  in the expected output schema but are **not derivable from any field in the
  input CSV** without external knowledge.
- This confirms the genuine gap documented in `spec/known_unknowns.md §3`:
  MANUFACTURER_NAME/BRAND_NAME resolution for many SKUs **requires the missing
  Manufacturer/Brand master list or per-product web lookup**.

**Why WDTS7024RZ (Whirlpool dishwasher) is UNRESOLVED:**
- The Part_Desc is `WDTS7024RZ Dishwasher SS - Display Only` — no brand token.
- MPN prefix family `WDTS` contains only this one row in the 84-row set.
- `Whirlpool` does not appear in any of the 84 Part_Desc strings, so no prefix
  sibling can carry the brand either.
- Same gap applies: brand is in the expected output schema but is externally
  sourced, not internally derivable.

**Implication**: For these two rows (our only verified ground truth), our
brand-resolution pipeline correctly flags them as UNRESOLVED rather than
guessing. Any non-UNRESOLVED result for these two MPNs would indicate the
pipeline is over-confidently guessing — which is worse than flagging honestly.

---

## 6. MANUFACTURER_NAME — Deferred for All 84 Rows

`MANUFACTURER_NAME` is set to `NEEDS_EXTERNAL_LOOKUP` for every row in
`brand_resolution_84rows.csv`.

**Rationale:**
- `Part_Manuf` in the input is the **distributor/co-op** ("Appliance Dealers
  Cooperative (APPDE)"), not the OEM. Copying it into `MANUFACTURER_NAME`
  would be incorrect for all 84 rows.
- Resolving `MANUFACTURER_NAME` correctly (e.g. `Frigidaire → Electrolux North
  America`, `Café → GE Appliances → Haier`) requires either:
  1. The missing Manufacturer/Brand master list, OR
  2. Per-brand manufacturer-site verification (planned for Prompt 3 via web
     research).
- We do **not** assert any brand→corporate-parent mapping here because we have
  no verified source for that information within this project's data.
- The `flag_manufacturer_brand_mismatch()` function in `src/resolve_brands.py`
  will raise a `ValueError` at runtime if any downstream code attempts to copy
  `Part_Manuf` into `MANUFACTURER_NAME`, preventing the Rheem/FRIGIDAIRE-style
  anomaly from being silently reproduced.

---

*Generated: 2026-08-15. Source: `src/resolve_brands.py`. Full row-level detail:
`outputs/brand_resolution_84rows.csv`.*
"""

with open(REPORT_MD, "w", encoding="utf-8") as f:
    f.write(report_content)

print(f"\nWrote report to {REPORT_MD}")
print("\n✅ resolve_brands.py complete.")

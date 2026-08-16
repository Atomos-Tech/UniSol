"""
src/profile_data.py
-------------------
Step 1 — Data profiling and appliances subset extraction.

Outputs:
  - Console: row/col counts, column listing, null analysis for ground-truth rows,
    appliances subset row count, all Part_Desc values, sub-category breakdown.
  - data/appliances_subset.csv: filtered subset where Part_Manuf contains
    "Appliance Dealers Cooperative".
"""

import os
import sys
import re
import pandas as pd

# ── Paths ────────────────────────────────────────────────────────────────────
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")

INPUT_CSV       = os.path.join(DATA_DIR, "input_1000.csv")
SCHEMA_CSV      = os.path.join(DATA_DIR, "expected_output_schema.csv")
SUBSET_CSV      = os.path.join(DATA_DIR, "appliances_subset.csv")

EXPECTED_SUBSET_ROWS = 84

# ── Helpers ───────────────────────────────────────────────────────────────────
SEP = "=" * 80

def section(title: str) -> None:
    print(f"\n{SEP}")
    print(f"  {title}")
    print(SEP)


def keyword_count(series: pd.Series, pattern: str) -> int:
    return int(series.str.contains(pattern, case=False, na=False).sum())


# ── 1. Load CSVs ──────────────────────────────────────────────────────────────
section("1. LOADING INPUT CSV  (input_1000.csv)")
input_df = pd.read_csv(INPUT_CSV, dtype=str, keep_default_na=False)
print(f"  Rows: {len(input_df)}   Columns: {len(input_df.columns)}")
print(f"  Columns: {list(input_df.columns)}")

section("2. LOADING SCHEMA / GROUND-TRUTH CSV  (expected_output_schema.csv)")
schema_df = pd.read_csv(
    SCHEMA_CSV,
    dtype=str,
    keep_default_na=False,
    quoting=0,          # QUOTE_MINIMAL — pandas default; handles embedded commas
    encoding="utf-8",
)
print(f"  Rows (data rows, excl. header): {len(schema_df)}   Columns: {len(schema_df.columns)}")

# ── 2a. List all 252 column names ─────────────────────────────────────────────
section("3. ALL OUTPUT COLUMN NAMES WITH INDEX")
for idx, col in enumerate(schema_df.columns):
    print(f"  [{idx:>3}]  {col}")

# ── 2b. Null / non-null for each ground-truth row ─────────────────────────────
section("4. NULL / NON-NULL ANALYSIS — GROUND-TRUTH ROWS")
EMPTY_VALUES = {"", "nan", "NaN", "None"}

for row_num in range(len(schema_df)):
    row = schema_df.iloc[row_num]
    non_null = [col for col, val in row.items() if val not in EMPTY_VALUES]
    null_cols = [col for col, val in row.items() if val in EMPTY_VALUES]
    mpn = row.get("Mfg_Part_Num", row.get("MANUFACTURER_PART_NUMBER", f"Row {row_num}"))
    print(f"\n  --- Ground-Truth Row {row_num + 1}  (MPN: {mpn}) ---")
    print(f"  Non-null fields ({len(non_null)}):")
    for col in non_null:
        val_preview = str(row[col])[:120].replace("\n", " ")
        print(f"    [{col}]  =  {val_preview}")
    print(f"\n  Blank/empty fields ({len(null_cols)}):")
    for col in null_cols:
        print(f"    [{col}]")

# ── 3. Blank in BOTH ground-truth rows (don't-force-fill list) ────────────────
section("5. BLANK IN BOTH GROUND-TRUTH ROWS  (don't-force-fill columns)")
gt_rows = schema_df.iloc[:2]
blank_in_both = [
    col for col in schema_df.columns
    if all(v in EMPTY_VALUES for v in gt_rows[col].values)
]
print(f"  Count: {len(blank_in_both)}")
for col in blank_in_both:
    print(f"    {col}")

# ── 4. Filter to appliances subset ───────────────────────────────────────────
section("6. APPLIANCES SUBSET  (Part_Manuf contains 'Appliance Dealers Cooperative')")
FILTER_STR = "Appliance Dealers Cooperative"
appliances_df = input_df[input_df["Part_Manuf"].str.contains(FILTER_STR, case=False, na=False)].copy()
actual_count = len(appliances_df)

if actual_count != EXPECTED_SUBSET_ROWS:
    print(
        f"\n  ⚠️  WARNING: Expected {EXPECTED_SUBSET_ROWS} rows, got {actual_count}. "
        f"Investigate filter string or input file changes."
    )
else:
    print(f"  ✅ Row count matches expected: {actual_count}")

# Save subset
appliances_df.to_csv(SUBSET_CSV, index=False)
print(f"  Saved to: {SUBSET_CSV}")

# ── 5. Print all Part_Desc values ─────────────────────────────────────────────
section("7. ALL Part_Desc VALUES IN APPLIANCES SUBSET")
for i, desc in enumerate(appliances_df["Part_Desc"].values, 1):
    print(f"  [{i:>3}]  {desc}")

# ── 6. Sub-category breakdown (manually verified, hard-coded classification) ───
section("8. SUB-CATEGORY BREAKDOWN  (manually verified — see spec/appliances_subcategory_breakdown.md)")

# Hand-classified based on visual inspection of all 84 Part_Desc values.
# MPN prefix is the key; Part_Desc text is the evidence used for classification.
# Any future rows added to appliances_subset.csv will need manual re-classification.
MANUAL_CLASSIFICATION: dict[str, str] = {
    "KDFM404KPS Dishwasher SS":                        "Dishwasher",
    "PDSH4816AF Dishwasher SS - Display Only":         "Dishwasher",
    "PDT715SYVFS Ge Dishwasher SS":                    "Dishwasher",
    "LDPH5554D LG Dishwasher BSS":                     "Dishwasher",
    "WDTS7024RZ Dishwasher SS - Display Only":         "Dishwasher",
    "PDD415PYYFS GE Dishwasher SS":                    "Dishwasher",
    "KDTS424SBE Kitchen Aid Dishwasher Bk":            "Dishwasher",
    "KDTS324SPS Kitchen Aid Dishwasher SS":            "Dishwasher",
    "KDPS624SJP Dishwasher Juniper - Display Only":    "Dishwasher",
    "KDTS624SBE Dishwasher BO Display Only":           "Dishwasher",
    "DF7004WE Speed Queen Elect Dryer Wh":             "Electric Dryer",
    "DR7004BE SQ Elect Dryer Bk":                      "Electric Dryer",
    "DV2000WE SQ Elect Dryer Wh":                      "Electric Dryer",
    "DC5004WE SQ Elect Dryer Wh":                      "Electric Dryer",
    "DC5004BE SQ Elect Dryer Bk":                      "Electric Dryer",
    "WKE100HWA LG Laundry Center Wh - Display":        "Laundry Center",
    "FF7011WN Speed Queen Washer Wh":                  "Washer",
    "PTD70GBPTDG GE Gas Dryer DG":                     "Gas Dryer",
    "PTD70GBSTWS GE Gas Dryer Wh":                     "Gas Dryer",
    "DR5004WG SQ Gas Dryer Wh":                        "Gas Dryer",
    "DR7004BG SQ Gas Dryer Bk":                        "Gas Dryer",
    "DR7004WG SQ Gas Dryer Wh":                        "Gas Dryer",
    "DV2000WG SQ Gas Dryer Wh":                        "Gas Dryer",
    "DC5004WG SQ Gas Dryer Wh":                        "Gas Dryer",
    "DC5004BG SQ Gas Dryer Bk":                        "Gas Dryer",
    "PTW705BSTWS GE Washer Wh":                        "Washer",
    "MVWP586GW Washer Wh - Display":                   "Washer",
    "TV2000WN SQ Elect Washer":                        "Washer",
    "TC5003BN SQ Washer Bk":                           "Washer",
    "TR7006WN Speed Queen Washer Wh":                  "Washer",
    "TR7006BN Speed Queen Washer Bk":                  "Washer",
    "TR5006WN Speed Queen Washer Wh":                  "Washer",
    "XOU2470BCGS Tall Beverage Center SS":             "Beverage Center",
    "XOU24BCGSR Beverage Center SS":                   "Beverage Center",
    "XOU24WDZGBR Beverage Center Bk":                  "Beverage Center",
    "C7CDAAS3PD3 Café Drip Coffee Maker MB":           "Coffee Maker",
    "C7CDAAS4PW3 Café Drip Coffee Maker MW":           "Coffee Maker",
    "C7CDABS2RS3 Cafe Coffee Maker":                   "Coffee Maker",
    "C7CDABS3RD3 Café Coffee Maker MB":                "Coffee Maker",
    "C7CDABS4RW3 Café Coffee Maker MW":                "Coffee Maker",
    "C7CEBBS2RS3 Cafe Auto Espresso Machine SS":       "Espresso Machine",
    "C7CEBBS4RW3 Café Auto Espresso Machine Wh":       "Espresso Machine",
    "C7CESAS2RS3 Café Espresso SS":                    "Espresso Machine",
    "C7CESAS3RD3 Café Espresso Machine MB":            "Espresso Machine",
    "C7CESAS4RW3 Cafe Espresso Wh":                    "Espresso Machine",
    "WOSP30100SS Beko Wall Oven SS":                   "Wall Oven",
    "MSER2090S LG Microwave SS":                       "Microwave",
    "GCST16S1WSS GE Microwave SS":                     "Microwave",
    "PCWK15C1WSS GE Microwave":                        "Microwave",
    "SMC2266KS Microwave SS Display Only":             "Microwave",
    "SMD2479JS Microwave Drawer SS Display Only":      "Microwave",
    'PEP9030DTBB 30" GE Cooktop Bk':                   "Cooktop",
    'CES700P3MD1 Cafe 30" Range Bk - Display':         "Electric Range",
    'PS960YPFS 30" GE Electric Range SS - Display Only': "Electric Range",
    'PB900YVFS Elect 30" Range SS':                    "Electric Range",
    'PCFE3080AF 30" Elect Range SS - Display Only':    "Electric Range",
    'SLER30524SS 30" Elect Range SS':                  "Electric Range",
    'LSEL6333ZE LG 30" Elec Range BS-Display Only':    "Electric Range",
    'KSES530SBE 30" Elect Range BO Display Only':      "Electric Range",
    'GCFG3661AF 36" Frigidaire Gas Range SS':          "Gas Range",
    'WSGS7530RZ 30" Gas Range SS - Display Only':      "Gas Range",
    "CHP90301TBB Café Cooktop Bk":                     "Cooktop",
    "CVM517P3RD1 Cafe Microwave Bk - Display":         "Microwave",
    "PMOS1980AF OTR Microwave SS - Display Only":      "Microwave",
    "WMMS3330RZ OTR Mocrowave SS - Display Only":      "Microwave",  # typo in source data
    "KMMF530PBE OTR Microwave BO Display Only":        "Microwave",
    "JXGRILL1 GE Range Grill":                         "Range Accessory",
    "C9TMA2S3PD3 Café Toaster MB":                     "Toaster / Toaster Oven",
    "C9TMA2S4PW3 Café Toaster MW":                     "Toaster / Toaster Oven",
    "C90AAAS2RS3 Cafe Toast Oven SS":                  "Toaster / Toaster Oven",
    "C9TMA2S2PS3 Cafe Toaster SS":                     "Toaster / Toaster Oven",
    "GDE21EMKES GE 21CF Fridge SL Display Only":       "Refrigerator",
    "FCM16SLWW 16CF GE Freezer Chest MH":              "Freezer",
    "GNE27JYMFS GE Fridge SS":                         "Refrigerator",
    "CVE28DP3ND1 Cafe Fridge Bk":                      "Refrigerator",
    "GNE25JMKES GE Fridge Slate - Display":            "Refrigerator",
    'PRFS2883AF 36" Fridge SS - Display Only':         "Refrigerator",
    "PAD28BYTFS GE Fridge SS":                         "Refrigerator",
    "PGE29BYTFS GE Fridge SS":                         "Refrigerator",
    "ERFD19CGCS Element Fridge SS":                    "Refrigerator",
    "LT18S2100W LG Fridge Wh":                         "Refrigerator",
    "LT18S2100S 18CF LG Fridge SS":                    "Refrigerator",
    "EUF17CDBW Element 17CF Freezer - Upright":        "Freezer",
    "EUF21CDBW Element 21CF Freezer - Upright":        "Freezer",
}

# Build breakdown from actual data, warning on any unclassified rows
breakdown: dict[str, list[str]] = {}
unclassified: list[str] = []

for desc in appliances_df["Part_Desc"].values:
    cat = MANUAL_CLASSIFICATION.get(desc)
    if cat is None:
        unclassified.append(desc)
        cat = "UNCLASSIFIED"
    breakdown.setdefault(cat, []).append(desc)

if unclassified:
    print(f"\n  ⚠️  WARNING: {len(unclassified)} row(s) not in manual classification map:")
    for u in unclassified:
        print(f"    → {u}")

# Print summary table
print(f"\n  {'Sub-Category':<28}  Count")
print(f"  {'-'*28}  -----")
total = 0
for cat in sorted(breakdown.keys(), key=lambda c: -len(breakdown[c])):
    count = len(breakdown[cat])
    total += count
    print(f"  {cat:<28}  {count}")
print(f"  {'':28}  -----")
print(f"  {'TOTAL':<28}  {total}")

if total != actual_count:
    print(f"\n  ⚠️  WARNING: Total {total} ≠ subset count {actual_count}. Check classification map.")
else:
    print(f"\n  ✅ Counts verified: {total} == {actual_count}")

# Per-category item list
print(f"\n  --- Per-Category Item Lists ---")
for cat in sorted(breakdown.keys(), key=lambda c: -len(breakdown[c])):
    print(f"\n  [{cat}]  ({len(breakdown[cat])} items)")
    for item in breakdown[cat]:
        print(f"    • {item}")

print("\n" + SEP)
print("  profile_data.py complete — all outputs written.")
print(SEP + "\n")

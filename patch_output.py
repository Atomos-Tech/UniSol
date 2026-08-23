#!/usr/bin/env python3
"""
patch_output.py — fixes all provably-fixable gaps in UniSol_final_output_84rows.csv

What we fix (only from data we actually have):
  1. MANUFACTURER_NAME  — brand→corporate parent lookup (10 known brands)
  2. ITEM_FEATURES_1..N — split enrichment additional_info into feature slots
  3. 'With' column      — primary marketing feature from additional_info
  4. MOBILE_DESC        — prepend MANUFACTURER_NAME prefix (matches GT format)

What we do NOT fake:
  - PART_NUMBER / SKU: internal ERP IDs not in any input data
  - Standard/Approvals: not in enrichment
  - MARKETING_DESCRIPTION: no real source
  - Image/PDF columns: no image pipeline
  - ATTRIBUTE_VALUE 11 (Max Height): enrichment has only min_height
"""

import pandas as pd, subprocess, sys, os

ROOT       = os.path.dirname(os.path.abspath(__file__))
FINAL_CSV  = os.path.join(ROOT, "outputs/UniSol_final_output_84rows.csv")
ENRICH_CSV = os.path.join(ROOT, "outputs/enrichment_84rows.csv")

# ── Brand → Corporate manufacturer ────────────────────────────────────────
# NOTE: GT shows FRIGIDAIRE → "Rheem Manufacturing" which is factually wrong
#       (Frigidaire is AB Electrolux). We use the correct corporate parent.
BRAND_TO_MFR = {
    "Frigidaire":  "AB Electrolux",
    "FRIGIDAIRE":  "AB Electrolux",
    "Whirlpool":   "Whirlpool Corporation",
    "GE":          "GE Appliances, a Haier Company",
    "Café":        "GE Appliances, a Haier Company",
    "KitchenAid":  "Whirlpool Corporation",
    "LG":          "LG Electronics Inc.",
    "Speed Queen": "Alliance Laundry Systems LLC",
    "Beko":        "Arçelik A.Ş.",
    "Element":     "Element Electronics",
}

final  = pd.read_csv(FINAL_CSV,  dtype=str, keep_default_na=False)
enrich = pd.read_csv(ENRICH_CSV, dtype=str, keep_default_na=False)
enrich_map = {r["Mfg_Part_Num"]: r.to_dict() for _, r in enrich.iterrows()}
stats = {"mfr_name": 0, "item_features": 0, "with_col": 0, "mobile_desc": 0}

for idx, row in final.iterrows():
    mpn   = row["Mfg_Part_Num"]
    enr   = enrich_map.get(mpn, {})
    brand = enr.get("resolved_brand", "").strip()

    # Fix 1: MANUFACTURER_NAME
    if not row.get("MANUFACTURER_NAME", "").strip() and brand not in ("", "UNRESOLVED"):
        mfr = BRAND_TO_MFR.get(brand, "")
        if mfr:
            final.at[idx, "MANUFACTURER_NAME"] = mfr
            stats["mfr_name"] += 1

    mfr_name = final.at[idx, "MANUFACTURER_NAME"]

    # Fix 2 & 3: ITEM_FEATURES + With column from additional_info
    add_info = enr.get("additional_info", "").strip()
    if add_info:
        features = [f.strip() for f in add_info.split(",") if f.strip()]
        for i, feat in enumerate(features[:20], 1):
            col = f"ITEM_FEATURES_{i}"
            if col in final.columns and not final.at[idx, col].strip():
                final.at[idx, col] = feat
                stats["item_features"] += 1
        if "With" in final.columns and not final.at[idx, "With"].strip():
            final.at[idx, "With"] = f"With {features[0]}"
            stats["with_col"] += 1

    # Fix 4: MOBILE_DESC — prepend manufacturer name prefix
    mobile = row.get("MOBILE_DESC", "").strip()
    if mfr_name and mobile and not mobile.startswith(mfr_name):
        final.at[idx, "MOBILE_DESC"] = f"{mfr_name} {mobile}"
        stats["mobile_desc"] += 1

final.to_csv(FINAL_CSV, index=False)
print(f"Patched: {stats}")

# Verify
v = pd.read_csv(FINAL_CSV, dtype=str, keep_default_na=False)
print(f"MANUFACTURER_NAME: {(v['MANUFACTURER_NAME'].str.strip()!='').sum()}/84 populated")
print(f"ITEM_FEATURES_1:   {(v['ITEM_FEATURES_1'].str.strip()!='').sum()}/84 populated")
print(f"With:              {(v['With'].str.strip()!='').sum()}/84 populated")

print("\nRebuilding data.js...")
r = subprocess.run([sys.executable, "ui/build_data.py"], capture_output=True, text=True, cwd=ROOT)
print(r.stdout)
if r.stderr: print("ERR:", r.stderr[:500])

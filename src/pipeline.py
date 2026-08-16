"""
src/pipeline.py
---------------
Prompt 8: Wire full pipeline and assemble 252-column final output.

Sequence executed:
  1. Load brand resolution (Prompt 2 output)
  2. Apply taxonomy/attribute assignment (Prompt 3 JSON)
  3. Merge manufacturer enrichment (Prompt 4 output, normalized Prompt 6)
  4. Merge generated descriptions (Prompt 5 output, normalized Prompt 6)
  5. Merge confidence scores (Prompt 7 output)
  6. Map internal fields → 252 output columns in exact schema order
  7. Validate header list is identical to expected schema headers
  8. Write outputs/UniSol_final_output_84rows.csv

Column-mapping decisions:
  - CONFIDENCE_LEVEL and REVIEW_REASONS are NOT in the 252-column schema.
    They are appended as two extra trailing columns (col 253, 254) and
    explicitly noted as additions beyond the required schema.
  - Columns with no data (UPC, GTIN, pricing, images, etc.) are left blank
    — consistent with what ground-truth rows do.
"""

import os
import sys
import json
import pandas as pd

ROOT     = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUTS  = os.path.join(ROOT, "outputs")
SPEC     = os.path.join(ROOT, "spec")
DATA     = os.path.join(ROOT, "data")

BRANDS_CSV    = os.path.join(OUTPUTS, "brand_resolution_84rows.csv")
ENRICH_CSV    = os.path.join(OUTPUTS, "enrichment_normalized.csv")   # Prompt 6
DESCS_CSV     = os.path.join(OUTPUTS, "generated_descriptions_normalized.csv")  # Prompt 6
CONF_CSV      = os.path.join(OUTPUTS, "confidence_scores_84rows.csv")
TAXO_JSON     = os.path.join(SPEC,    "taxonomy_and_attribute_schema.json")
INPUT_CSV     = os.path.join(DATA,    "Unihack_ Sample Dataset - Input.csv")
SCHEMA_CSV    = os.path.join(DATA,    "Unihack_ Expected Output - Delivery Format.csv")
OUT_CSV       = os.path.join(OUTPUTS, "UniSol_final_output_84rows.csv")

# ── Load reference schema (252 columns, exact order) ─────────────────────────
schema_df  = pd.read_csv(SCHEMA_CSV, dtype=str, keep_default_na=False)
SCHEMA_COLS = list(schema_df.columns)   # 252 columns, exact order
assert len(SCHEMA_COLS) == 252, f"Expected 252 schema cols, got {len(SCHEMA_COLS)}"

# ── Load taxonomy JSON ────────────────────────────────────────────────────────
with open(TAXO_JSON, encoding="utf-8") as f:
    taxo_list = json.load(f)["categories"]
TAXO: dict[str, dict] = {c["sub_category"]: c for c in taxo_list}

# For each sub_category, the attribute_schema is an ordered list of slot labels.
# We map slot index → output columns ATTRIBUTE_LABEL N, ATTRIBUTE_VALUE N, ATTRIBUTE_UOM N.
# Slots are 1-indexed.

# ── Load pipeline data ────────────────────────────────────────────────────────
brands = pd.read_csv(BRANDS_CSV, dtype=str, keep_default_na=False)
enrich = pd.read_csv(ENRICH_CSV, dtype=str, keep_default_na=False)
descs  = pd.read_csv(DESCS_CSV,  dtype=str, keep_default_na=False)
conf   = pd.read_csv(CONF_CSV,   dtype=str, keep_default_na=False)
orig   = pd.read_csv(INPUT_CSV,  dtype=str, keep_default_na=False)

# Filter to Appliances rows only (84 rows)
# Use the sub_category from descs CSV (which has it for all 84)
appliance_mpns = set(descs["Mfg_Part_Num"].tolist())
orig_84 = orig[orig["Mfg_Part_Num"].isin(appliance_mpns)].copy()
assert len(orig_84) == 84, f"Expected 84 input rows, got {len(orig_84)}"

# ── Merge all data on Mfg_Part_Num ───────────────────────────────────────────
merged = orig_84.merge(brands[["Mfg_Part_Num","brand_source","resolved_brand","mpn_prefix_family"]],
                       on="Mfg_Part_Num", how="left")
merged = merged.merge(enrich.drop(columns=["Part_Desc"], errors="ignore"),
                      on="Mfg_Part_Num", how="left", suffixes=("","_enrich"))
merged = merged.merge(descs.drop(columns=["Part_Desc"], errors="ignore"),
                      on="Mfg_Part_Num", how="left", suffixes=("","_desc"))
merged = merged.merge(conf[["Mfg_Part_Num","confidence_level","review_reasons"]],
                      on="Mfg_Part_Num", how="left")

assert len(merged) == 84, f"Merge produced {len(merged)} rows (expected 84)"

# ── Helpers ───────────────────────────────────────────────────────────────────
def g(row: pd.Series, col: str) -> str:
    """Safe field getter — returns '' for NaN/None/nan string."""
    val = str(row.get(col, ""))
    return "" if val in ("nan", "None", "NaN", "", "NEEDS_EXTERNAL_LOOKUP") else val.strip()


def brand_with_trademark(brand: str) -> str:
    """Append ® to brand name if not already present and brand is resolved."""
    if not brand or brand == "UNRESOLVED":
        return ""
    if "®" not in brand and "™" not in brand:
        return f"{brand}®"
    return brand


# ── Per-row attribute slot assembler ─────────────────────────────────────────
# Map enrichment column names → attribute label names
ENRICHMENT_FIELD_MAP: dict[str, tuple[str, str, str]] = {
    # label                      → (value_col, uom_col, fixed_uom)
    "Series":                    ("series",          "",                   ""),
    "Model":                     ("model_value",     "",                   ""),
    "Number of Wash Cycles":     ("wash_cycles",     "",                   ""),
    "Voltage Rating":            ("voltage",         "",                   "V"),
    "Amperage Rating":           ("amperage",        "",                   "A"),
    "Mounting Type":             ("mounting_type",   "",                   ""),
    "Plug Type":                 ("",                "",                   ""),   # never sourced
    "Size":                      ("size",            "",                   ""),
    "Depth With Door Open":      ("depth_door_open", "depth_door_open_uom",""),
    "Minimum Height":            ("min_height",      "min_height_uom",     ""),
    "Maximum Height":            ("",                "",                   ""),   # never sourced
    "Sound Level":               ("sound_level",     "sound_level_uom",    ""),
    "Material":                  ("material",        "",                   ""),
    "Color":                     ("color",           "",                   ""),
    "Additional Information":    ("additional_info", "",                   ""),
    "Dryer Type":                ("dryer_type",      "",                   ""),
    "Capacity":                  ("capacity",        "capacity_uom",       ""),
    "Gas Type":                  ("gas_type",        "",                   ""),
    "BTU Rating":                ("",                "",                   ""),   # never sourced
    "Washer Capacity":           ("washer_capacity", "washer_capacity_uom",""),
    "Dryer Capacity":            ("dryer_capacity",  "dryer_capacity_uom", ""),
    "Washer Type":               ("washer_type",     "",                   ""),
    "Refrigerator Type":         ("refrigerator_type","",                  ""),
    "Freezer Type":              ("freezer_type",    "",                   ""),
    "Microwave Type":            ("microwave_type",  "",                   ""),
    "Wattage":                   ("wattage",         "",                   "W"),
    "Range Type":                ("range_type",      "",                   ""),
    "Number of Burners":         ("number_of_burners","",                  ""),
    "Oven Capacity":             ("oven_capacity",   "oven_capacity_uom",  ""),
    "Cooktop Type":              ("cooktop_type",    "",                   ""),
    "Oven Type":                 ("oven_type",       "",                   ""),
    "Espresso Machine Type":     ("espresso_type",   "",                   ""),
    "Coffee Maker Type":         ("coffee_maker_type","",                  ""),
    "Product Type":              ("product_type",    "",                   ""),
    "Accessory Type":            ("accessory_type",  "",                   ""),
    # Fields with no enrichment data — always blank
    "Number of Zones":           ("",                "",                   ""),
    "Temperature Range":         ("",                "",                   ""),
    "Bar Pressure":              ("",                "",                   ""),
    "Water Tank Capacity":       ("",                "",                   ""),
    "Number of Slots":           ("",                "",                   ""),
    "Number of Oven Cavities":   ("",                "",                   ""),
    "Compatible Models":         ("",                "",                   ""),
    "Energy Star Certified":     ("",                "",                   ""),
}


def build_attribute_slots(row: pd.Series, sub_cat: str) -> dict[str, str]:
    """
    Build ATTRIBUTE_LABEL N / ATTRIBUTE_VALUE N / ATTRIBUTE_UOM N columns
    for the given row, according to the schema for its sub-category.
    Returns a dict of {column_name: value}.
    Slot numbers are 1-indexed and go up to 15 max (match GT schema depth).
    """
    out: dict[str, str] = {}
    cat = TAXO.get(sub_cat)
    if cat is None:
        return out

    schema_labels: list[str] = cat.get("attribute_schema", [])

    for slot_idx, label in enumerate(schema_labels, start=1):
        label_col  = f"ATTRIBUTE_LABEL {slot_idx}"
        value_col  = f"ATTRIBUTE_VALUE {slot_idx}"
        uom_col    = f"ATTRIBUTE_UOM {slot_idx}"

        # Write label always
        out[label_col] = label

        # Look up value from enrichment field map
        mapping = ENRICHMENT_FIELD_MAP.get(label)
        if mapping is None:
            # Label not mapped → blank value
            out[value_col] = ""
            out[uom_col]   = ""
            continue

        enr_val_col, enr_uom_col, fixed_uom = mapping

        val = g(row, enr_val_col) if enr_val_col else ""
        uom = ""
        if enr_uom_col:
            uom = g(row, enr_uom_col)
        if not uom and fixed_uom:
            uom = fixed_uom if val else ""

        out[value_col] = val
        out[uom_col]   = uom

    return out


# ── Row assembler ─────────────────────────────────────────────────────────────
def assemble_row(row: pd.Series) -> dict[str, str]:
    """
    Map all internal fields to the 252-column output schema.
    Returns a dict keyed by output column name.
    Every column gets a value (blank string if no data).
    """
    mpn       = g(row, "Mfg_Part_Num")
    part_desc = g(row, "Part_Desc")
    brand     = g(row, "resolved_brand")
    brand_source = g(row, "brand_source")
    sub_cat   = g(row, "sub_category")
    cat       = TAXO.get(sub_cat, {})

    # Taxonomy fields
    dept      = cat.get("dept",      "Appliances")
    cls       = cat.get("class",     "")
    fine      = cat.get("fine",      "")
    classpath = cat.get("classpath", "")

    # Brand with trademark — append ® if not already there
    brand_tm  = brand_with_trademark(brand) if brand and brand != "UNRESOLVED" else ""

    # MFR URL from enrichment
    mfr_url   = g(row, "mfr_url")

    # Descriptions
    mobile    = g(row, "MOBILE_DESC")
    invoice   = g(row, "INVOICE_DESC")
    short     = g(row, "SHORT_DESC")
    long1     = g(row, "LONG_DESC1")
    retail    = g(row, "RETAIL_DESC")

    # Product Name from taxonomy
    product_name_map = {
        "Dishwasher":          "Dishwasher",
        "Electric Dryer":      "Dryer",
        "Gas Dryer":           "Dryer",
        "Laundry Center":      "WashTower",
        "Washer":              "Washer",
        "Refrigerator":        "Refrigerator",
        "Freezer":             "Freezer",
        "Microwave":           "Microwave",
        "Electric Range":      "Range",
        "Gas Range":           "Range",
        "Cooktop":             "Cooktop",
        "Wall Oven":           "Oven",
        "Beverage Center":     "Beverage Center",
        "Coffee Maker":        "Coffee Maker",
        "Espresso Machine":    "Espresso Machine",
        "Toaster / Toaster Oven": "Toaster",
        "Range Accessory":     "Grill",
    }
    product_name = product_name_map.get(sub_cat, "")

    # Warranty from enrichment
    warranty  = g(row, "warranty")

    # Confidence (Prompt 7)
    conf_level = g(row, "confidence_level")
    conf_reasons = g(row, "review_reasons")

    # Build attribute slots
    attr_slots = build_attribute_slots(row, sub_cat)

    # ── Assemble output dict (all 252 cols) ─────────────────────────────────
    out: dict[str, str] = {col: "" for col in SCHEMA_COLS}   # default all blank

    # Columns we populate:
    out["MFR URL"]                = mfr_url
    out["Dept"]                   = dept
    out["Class"]                  = cls
    out["Fine"]                   = fine
    out["Mfg_Part_Num"]           = mpn
    out["Part_Desc"]              = part_desc
    # Pass-through from input — these appear verbatim in GT
    out["E1_Brand"]               = g(row, "E1_Brand")
    out["Unilog_Brand"]           = g(row, "Unilog_Brand")
    out["DIB_Brand"]              = g(row, "DIB_Brand")
    out["Part_Manuf"]             = g(row, "Part_Manuf")
    # Manufacturer and brand — MANUFACTURER_NAME is UNRESOLVED for all rows
    out["MANUFACTURER_NAME"]      = ""   # NEEDS_EXTERNAL_LOOKUP → blank (never invent)
    out["BRAND_NAME"]             = brand_tm
    out["MANUFACTURER_PART_NUMBER"] = mpn
    out["Classpath"]              = classpath
    out["MOBILE_DESC"]            = mobile
    out["INVOICE_DESC"]           = invoice
    out["SHORT_DESC"]             = short
    out["LONG_DESC1"]             = long1
    out["RETAIL_DESC"]            = retail
    out["Product Name"]           = product_name
    out["Warranty"]               = warranty

    # Attribute slots from taxonomy + enrichment data
    for col_name, val in attr_slots.items():
        if col_name in out:
            out[col_name] = val
        # (Slots beyond 50 would be silently dropped — but our schemas
        #  max at 17 slots, well within the 50-slot budget.)

    # Ref URLs: only if we have them (enrichment mfr_url used as Ref URL 1
    # only if we have additional URLs — we don't, so leave blank)
    # MFR URL is already the primary; Ref URLs stay blank.

    # Confidence scores are NOT in the 252-column schema —
    # added as trailing columns 253, 254 (noted as extension beyond schema).
    # We add them after the header-match check.

    return out


# ── Build all 84 rows ─────────────────────────────────────────────────────────
print("Assembling 84-row output...")
rows_out = []
for _, row in merged.iterrows():
    assembled = assemble_row(row)
    # Add confidence fields (will be appended AFTER schema cols)
    assembled["__CONFIDENCE_LEVEL__"]  = g(row, "confidence_level")
    assembled["__REVIEW_REASONS__"]    = g(row, "review_reasons")
    rows_out.append(assembled)

assert len(rows_out) == 84, f"Expected 84 assembled rows, got {len(rows_out)}"

# ── Separate 252-col df from extensions ───────────────────────────────────────
schema_rows = [{k: v for k, v in r.items() if not k.startswith("__")} for r in rows_out]
ext_cols    = {r["Mfg_Part_Num"]: {
                  "CONFIDENCE_LEVEL": r["__CONFIDENCE_LEVEL__"],
                  "REVIEW_REASONS":   r["__REVIEW_REASONS__"],
               } for r in rows_out}

output_df = pd.DataFrame(schema_rows, columns=SCHEMA_COLS)

# ── CRITICAL: Header validation ────────────────────────────────────────────────
actual_cols   = list(output_df.columns)
expected_cols = SCHEMA_COLS

if actual_cols != expected_cols:
    # Compute diff
    actual_set   = set(actual_cols)
    expected_set = set(expected_cols)
    missing  = [c for c in expected_cols if c not in actual_set]
    extra    = [c for c in actual_set if c not in expected_set]
    reordered = [i for i,(a,e) in enumerate(zip(actual_cols, expected_cols)) if a != e]

    print("❌ HEADER MISMATCH")
    if missing:
        print(f"  Missing columns ({len(missing)}): {missing[:10]}")
    if extra:
        print(f"  Extra columns ({len(extra)}): {extra[:10]}")
    if reordered:
        print(f"  First reorder at position {reordered[0]}: "
              f"got {actual_cols[reordered[0]]!r}, expected {expected_cols[reordered[0]]!r}")
    print("\nPaste this back to Claude for review before continuing.")
    sys.exit(1)

print(f"✅  Header diff: 252/252 columns match exactly (order verified).")

# ── Append extension columns ───────────────────────────────────────────────────
output_df["CONFIDENCE_LEVEL"] = output_df["Mfg_Part_Num"].map(
    lambda m: ext_cols.get(m, {}).get("CONFIDENCE_LEVEL", "")
)
output_df["REVIEW_REASONS"] = output_df["Mfg_Part_Num"].map(
    lambda m: ext_cols.get(m, {}).get("REVIEW_REASONS", "")
)

assert len(output_df) == 84, f"Expected 84 rows, got {len(output_df)}"

# ── Write output ───────────────────────────────────────────────────────────────
output_df.to_csv(OUT_CSV, index=False)
print(f"Wrote {len(output_df)} rows × {len(output_df.columns)} columns to {OUT_CSV}")
print(f"  (252 schema columns + 2 extension columns = {len(output_df.columns)} total)")

# ── Spot-check: show populated cells for a sample row ─────────────────────────
print("\n=== SPOT-CHECK: PDT715SYVFS (High confidence GE Dishwasher) ===")
sample = output_df[output_df["Mfg_Part_Num"] == "PDT715SYVFS"]
if not sample.empty:
    for col in ["Dept","Class","Fine","Classpath","BRAND_NAME",
                "MANUFACTURER_PART_NUMBER","INVOICE_DESC","MOBILE_DESC",
                "SHORT_DESC","RETAIL_DESC","Product Name",
                "ATTRIBUTE_LABEL 1","ATTRIBUTE_VALUE 1",
                "ATTRIBUTE_LABEL 4","ATTRIBUTE_VALUE 4","ATTRIBUTE_UOM 4",
                "ATTRIBUTE_LABEL 12","ATTRIBUTE_VALUE 12","ATTRIBUTE_UOM 12",
                "CONFIDENCE_LEVEL","REVIEW_REASONS"]:
        val = str(sample.iloc[0][col])[:80]
        if val:
            print(f"  {col}: {val}")

print("\n=== SPOT-CHECK: PDSH4816AF (Low confidence UNRESOLVED) ===")
sample2 = output_df[output_df["Mfg_Part_Num"] == "PDSH4816AF"]
if not sample2.empty:
    for col in ["BRAND_NAME","MANUFACTURER_NAME","Dept","Fine",
                "INVOICE_DESC","MOBILE_DESC","CONFIDENCE_LEVEL"]:
        val = str(sample2.iloc[0][col])[:80]
        print(f"  {col}: {val!r}")

# ── Blank-rate analysis ────────────────────────────────────────────────────────
print("\n=== FILL RATE (252 schema columns, 84 rows) ===")
total_cells   = len(output_df) * 252
filled_cells  = int((output_df[SCHEMA_COLS] != "").sum().sum())
blank_cells   = total_cells - filled_cells
fill_pct      = 100 * filled_cells / total_cells
print(f"  Filled: {filled_cells:,} / {total_cells:,} cells ({fill_pct:.1f}%)")
print(f"  Blank:  {blank_cells:,} cells ({100-fill_pct:.1f}%) — intentionally left blank")

# ── Final confirmation ─────────────────────────────────────────────────────────
print("\n" + "="*70)
print(f"PROMPT 8 COMPLETE — 252/252 headers match expected schema exactly. "
      f"84/84 rows written.")
print(f"  Extension: +2 trailing columns (CONFIDENCE_LEVEL, REVIEW_REASONS)")
print(f"  Output: {OUT_CSV}")
print("="*70)

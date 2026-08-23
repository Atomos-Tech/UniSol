#!/usr/bin/env python3
"""
ui/build_data.py
----------------
Reads pipeline outputs from ../outputs/ and compiles a rich static JSON & JS bundle
for the UniSol Review UI workbench.
Strictly read-only on outputs/, writes only to ui/data.js and ui/data.json.
"""

import os
import json
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUTS_DIR = os.path.join(ROOT, "outputs")
DATA_DIR = os.path.join(ROOT, "data")
UI_DIR = os.path.join(ROOT, "ui")

FINAL_CSV = os.path.join(OUTPUTS_DIR, "UniSol_final_output_84rows.csv")
CONF_CSV = os.path.join(OUTPUTS_DIR, "confidence_scores_84rows.csv")
ENRICH_CSV = os.path.join(OUTPUTS_DIR, "enrichment_84rows.csv")
BRANDS_CSV = os.path.join(OUTPUTS_DIR, "brand_resolution_84rows.csv")

final_df = pd.read_csv(FINAL_CSV, dtype=str, keep_default_na=False)
conf_df = pd.read_csv(CONF_CSV, dtype=str, keep_default_na=False)
enrich_df = pd.read_csv(ENRICH_CSV, dtype=str, keep_default_na=False)
brands_df = pd.read_csv(BRANDS_CSV, dtype=str, keep_default_na=False)

# Build fast lookups by Mfg_Part_Num
conf_map = {row["Mfg_Part_Num"]: row.to_dict() for _, row in conf_df.iterrows()}
enrich_map = {row["Mfg_Part_Num"]: row.to_dict() for _, row in enrich_df.iterrows()}
brands_map = {row["Mfg_Part_Num"]: row.to_dict() for _, row in brands_df.iterrows()}

rows_data = []

# Ground truth observed char limits for descriptions
CHAR_LIMIT_REFS = {
    "INVOICE_DESC": {"min": 38, "max": 41, "desc": "38-41 chars in GT"},
    "MOBILE_DESC": {"min": 64, "max": 75, "desc": "64-75 chars in GT"},
    "SHORT_DESC": {"min": 96, "max": 115, "desc": "96-115 chars in GT"},
    "RETAIL_DESC": {"min": 64, "max": 75, "desc": "64-75 chars in GT"},
    "LONG_DESC1": {"min": 390, "max": 405, "desc": "390-405 chars in GT"},
}

for idx, final_row in final_df.iterrows():
    mpn = final_row["Mfg_Part_Num"]
    conf = conf_map.get(mpn, {})
    enr = enrich_map.get(mpn, {})
    br = brands_map.get(mpn, {})
    
    # Parse review reasons into clean list
    raw_reasons_str = conf.get("review_reasons") or final_row.get("REVIEW_REASONS", "")
    # Note: some reasons have quotes or internal semicolons, but top-level reasons are semicolon-delimited
    reasons_list = []
    if raw_reasons_str.strip():
        # Split on "; " while preserving meaning
        parts = [p.strip() for p in raw_reasons_str.split("; ") if p.strip()]
        reasons_list = parts
    
    # Collect all 50 attribute slots
    attributes = []
    for i in range(1, 51):
        lbl = final_row.get(f"ATTRIBUTE_LABEL {i}", "").strip()
        val = final_row.get(f"ATTRIBUTE_VALUE {i}", "").strip()
        uom = final_row.get(f"ATTRIBUTE_UOM {i}", "").strip()
        
        # Determine source URL/note if available from enrichment
        source_note = ""
        if lbl:
            # Map standard labels to enrichment source fields
            label_lower = lbl.lower()
            if "voltage" in label_lower:
                source_note = enr.get("voltage_source", "")
            elif "amperage" in label_lower:
                source_note = enr.get("amperage_source", "")
            elif "sound" in label_lower:
                source_note = enr.get("sound_level_source", "")
            elif "size" in label_lower or "dimension" in label_lower:
                source_note = enr.get("size_source", "")
            elif "series" in label_lower:
                source_note = enr.get("series_source", "")
            elif "mounting" in label_lower:
                source_note = enr.get("mounting_source", "")
            elif "material" in label_lower:
                source_note = enr.get("material_source", "")
            elif "color" in label_lower:
                source_note = enr.get("color_source", "")
            elif "capacity" in label_lower:
                source_note = enr.get("capacity_source", "") or enr.get("washer_capacity_source", "") or enr.get("oven_capacity_source", "")
            elif "door open" in label_lower:
                source_note = enr.get("depth_door_open_source", "")
            elif "min" in label_lower and "height" in label_lower:
                source_note = enr.get("min_height_source", "")
            elif "additional" in label_lower:
                source_note = enr.get("additional_info_source", "")
            
            if not source_note and enr.get("mfr_url"):
                source_note = enr.get("mfr_url")
                
            attributes.append({
                "slot": i,
                "label": lbl,
                "value": val,
                "uom": uom,
                "source": source_note,
                "has_value": bool(val)
            })
    
    # Calculate non-empty attributes count
    filled_attr_count = sum(1 for a in attributes if a["has_value"])
    
    # Description objects with char counts and compliance indicators
    descriptions = {}
    for df_key in ["INVOICE_DESC", "MOBILE_DESC", "SHORT_DESC", "LONG_DESC1", "RETAIL_DESC"]:
        text_val = final_row.get(df_key, "")
        char_len = len(text_val)
        ref = CHAR_LIMIT_REFS[df_key]
        descriptions[df_key] = {
            "text": text_val,
            "char_count": char_len,
            "ref_min": ref["min"],
            "ref_max": ref["max"],
            "ref_desc": ref["desc"],
            "is_empty": (char_len == 0)
        }
    
    # Extract token elements from Part_Desc for the Signature Element "Transformation Resolver"
    raw_desc = final_row.get("Part_Desc", "")
    resolved_brand = enr.get("resolved_brand") or conf.get("resolved_brand") or final_row.get("BRAND_NAME", "")
    resolved_brand = resolved_brand.replace("®", "").replace("™", "").strip()
    brand_source = enr.get("brand_source") or br.get("brand_source") or conf.get("brand_source", "UNRESOLVED")
    sub_cat = conf.get("sub_category", "")
    
    # All 252+2 columns dictionary
    raw_columns = final_row.to_dict()
    
    # Inject mfr_url from enrichment into MFR URL and Ref URL 1 if not already populated
    enrichment_mfr_url = enr.get("mfr_url", "").strip()
    if enrichment_mfr_url:
        if not raw_columns.get("MFR URL", "").strip():
            raw_columns["MFR URL"] = enrichment_mfr_url
        if not raw_columns.get("Ref URL 1", "").strip():
            raw_columns["Ref URL 1"] = enrichment_mfr_url
    
    filled_columns_count = sum(1 for v in raw_columns.values() if str(v).strip())
    
    row_obj = {
        "id": idx + 1,
        "mpn": mpn,
        "part_desc": raw_desc,
        "e1_brand": final_row.get("E1_Brand", ""),
        "unilog_brand": final_row.get("Unilog_Brand", ""),
        "dib_brand": final_row.get("DIB_Brand", ""),
        "part_manuf": final_row.get("Part_Manuf", ""),
        "resolved_brand": resolved_brand,
        "brand_name_output": final_row.get("BRAND_NAME", ""),
        "brand_source": brand_source,
        "mpn_prefix_family": br.get("mpn_prefix_family", ""),
        "manufacturer_name": final_row.get("MANUFACTURER_NAME", ""),
        
        # Taxonomy
        "dept": final_row.get("Dept", "Appliances"),
        "class": final_row.get("Class", ""),
        "fine": final_row.get("Fine", ""),
        "classpath": final_row.get("Classpath", ""),
        "product_name": final_row.get("Product Name", ""),
        "sub_category": sub_cat,
        
        # Enrichment metadata
        "enrichment_status": enr.get("enrichment_status", conf.get("enrichment_status", "")),
        "mfr_url": enr.get("mfr_url") or final_row.get("MFR URL", ""),
        "data_quality_flag": enr.get("data_quality_flag", ""),
        
        # Confidence & Review
        "confidence_level": conf.get("confidence_level") or final_row.get("CONFIDENCE_LEVEL", "Low"),
        "review_reasons": reasons_list,
        "raw_review_reasons": raw_reasons_str,
        "n_reasons": len(reasons_list),
        
        # Detailed structured data
        "descriptions": descriptions,
        "attributes": attributes,
        "filled_attr_count": filled_attr_count,
        "filled_columns_count": filled_columns_count,
        "total_columns_count": len(raw_columns),
        "all_columns": raw_columns,
    }
    rows_data.append(row_obj)

# Calculate dataset-wide summary statistics
high_count = sum(1 for r in rows_data if r["confidence_level"] == "High")
med_count = sum(1 for r in rows_data if r["confidence_level"] == "Medium")
low_count = sum(1 for r in rows_data if r["confidence_level"] == "Low")

categories = sorted(list(set(r["sub_category"] for r in rows_data if r["sub_category"])))
brands_list = sorted(list(set(r["resolved_brand"] for r in rows_data if r["resolved_brand"] and r["resolved_brand"] != "UNRESOLVED")))

summary = {
    "total_rows": len(rows_data),
    "confidence_counts": {
        "High": high_count,
        "Medium": med_count,
        "Low": low_count
    },
    "enrichment_status_counts": {
        "FOUND": sum(1 for r in rows_data if r["enrichment_status"] == "FOUND"),
        "SKIPPED_UNRESOLVED_BRAND": sum(1 for r in rows_data if r["enrichment_status"] == "SKIPPED_UNRESOLVED_BRAND"),
        "MANUALLY_RETROFIT_FOR_VALIDATION": sum(1 for r in rows_data if r["enrichment_status"] == "MANUALLY_RETROFIT_FOR_VALIDATION")
    },
    "sub_categories": categories,
    "resolved_brands": brands_list,
    "schema_columns": list(final_df.columns)
}

dataset_bundle = {
    "summary": summary,
    "rows": rows_data
}

# Write ui/data.json
json_path = os.path.join(UI_DIR, "data.json")
with open(json_path, "w", encoding="utf-8") as f:
    json.dump(dataset_bundle, f, indent=2)

# Write ui/data.js (loads cleanly in browser without CORS requirements)
js_path = os.path.join(UI_DIR, "data.js")
with open(js_path, "w", encoding="utf-8") as f:
    f.write("// UniSol Dataset Bundle (compiled from outputs/)\n")
    f.write("window.UNISOL_DATA = ")
    json.dump(dataset_bundle, f, indent=2)
    f.write(";\n")

print(f"Successfully compiled {len(rows_data)} rows into {json_path} and {js_path}")
print(f"Summary: High={high_count}, Medium={med_count}, Low={low_count}")

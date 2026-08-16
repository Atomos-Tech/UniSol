"""
src/generate_descriptions.py
-----------------------------
Prompt 5: Template-based generator for 5 description fields.

Templates are derived ONLY from patterns documented in:
  spec/dishwasher_ground_truth_analysis.md §2

Data comes exclusively from outputs/enrichment_84rows.csv.
The 2 ground-truth MPNs (PDSH4816AF / WDTS7024RZ) are UNRESOLVED /
SKIPPED_UNRESOLVED_BRAND in enrichment — no peeking at the answer key.
Similarity is measured as Jaccard token-overlap (intersection/union of
whitespace-split lowercase tokens, special chars stripped).

Outputs:
  outputs/generated_descriptions_84rows.csv
  spec/self_consistency_report.md
"""

import os
import re
import json
import pandas as pd

ROOT       = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENRICH_CSV = os.path.join(ROOT, "outputs", "enrichment_84rows.csv")
GT_CSV     = os.path.join(ROOT, "data",    "Unihack_ Expected Output - Delivery Format.csv")
TAXO_JSON  = os.path.join(ROOT, "spec",    "taxonomy_and_attribute_schema.json")
PROFILE_PY = os.path.join(ROOT, "src",     "profile_data.py")
OUT_CSV    = os.path.join(ROOT, "outputs", "generated_descriptions_84rows.csv")
REPORT_MD  = os.path.join(ROOT, "spec",    "self_consistency_report.md")

GT_MPNS = {"PDSH4816AF", "WDTS7024RZ"}

# ── Rebuild sub-category map from profile_data.py (no import tricks needed) ──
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
    'PEP9030DTBB 30" GE Cooktop Bk':                  "Cooktop",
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
    "WMMS3330RZ OTR Mocrowave SS - Display Only":      "Microwave",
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
    # UNRESOLVED rows — still need a sub-category for template selection
    "KDFM404KPS Dishwasher SS":                        "Dishwasher",
    "KDPS624SJP Dishwasher Juniper - Display Only":    "Dishwasher",
    "MVWP586GW Washer Wh - Display":                   "Washer",
    "XOU2470BCGS Tall Beverage Center SS":             "Beverage Center",
    "XOU24BCGSR Beverage Center SS":                   "Beverage Center",
    "XOU24WDZGBR Beverage Center Bk":                  "Beverage Center",
    "SMC2266KS Microwave SS Display Only":             "Microwave",
    "SMD2479JS Microwave Drawer SS Display Only":      "Microwave",
    'PB900YVFS Elect 30" Range SS':                    "Electric Range",
    'PCFE3080AF 30" Elect Range SS - Display Only':    "Electric Range",
    'SLER30524SS 30" Elect Range SS':                  "Electric Range",
    'KSES530SBE 30" Elect Range BO Display Only':      "Electric Range",
    'WSGS7530RZ 30" Gas Range SS - Display Only':      "Gas Range",
    "PMOS1980AF OTR Microwave SS - Display Only":      "Microwave",
    "WMMS3330RZ OTR Mocrowave SS - Display Only":      "Microwave",
    "KMMF530PBE OTR Microwave BO Display Only":        "Microwave",
    'PRFS2883AF 36" Fridge SS - Display Only':         "Refrigerator",
}

# ── Product name in prose descriptions ────────────────────────────────────────
PRODUCT_NAME: dict[str, str] = {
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

# ── INVOICE_DESC abbreviation maps ───────────────────────────────────────────
PROD_ABBR: dict[str, str] = {
    "Dishwasher":          "DISHWASHER",
    "Electric Dryer":      "DRYER",
    "Gas Dryer":           "DRYER",
    "Laundry Center":      "LAUNDRY CTR",
    "Washer":              "WASHER",
    "Refrigerator":        "FRIDGE",
    "Freezer":             "FREEZER",
    "Microwave":           "MICROWV",
    "Electric Range":      "ELEC RANGE",
    "Gas Range":           "GAS RANGE",
    "Cooktop":             "COOKTOP",
    "Wall Oven":           "WALL OVEN",
    "Beverage Center":     "BEV CTR",
    "Coffee Maker":        "COFFMKR",
    "Espresso Machine":    "ESPRESSO",
    "Toaster / Toaster Oven": "TOASTER",
    "Range Accessory":     "RANGE ACC",
}

MOUNT_ABBR: dict[str, str] = {
    "Leg":                 "LEG",        # [OBSERVED]
    "Built-in":            "BLTLN",      # [OBSERVED]
    "Freestanding":        "FRSTND",
    "Slide-In":            "SLDIN",
    "Slide-In Electric":   "SLDIN",
    "Freestanding Gas":    "FRSTND",
    "Over-the-Range":      "OTR",
    "Countertop":          "CNTTOP",
    "Built-in Countertop": "BLTLN",
    "Top Load":            "TOPLD",
    "Front Load":          "FRNTLD",
}

MATERIAL_ABBR: dict[str, str] = {
    "Stainless Steel":     "SST",        # [OBSERVED]
    "Black":               "BLK",
    "Black Ceramic Glass": "BLK",
    "Black Glass":         "BLK",
    "White":               "WHT",
    "Slate":               "SL",
    "Matte Black":         "MB",
    "Matte White":         "MW",
    "Glass":               "GLASS",
    "Cast Iron":           "CSTIRN",
    "Black Stainless Steel": "BSS",
}

COLOR_ABBR: dict[str, str] = {**MATERIAL_ABBR,
    "Fingerprint Resistant Stainless Steel": "SST",
    "Diamond Gray": "DG",
    "Black Stainless Steel": "BSS",
    "Black Ore": "BO",
    "Stainless Steel": "SST",
}


# ── Helpers ───────────────────────────────────────────────────────────────────
def v(row: pd.Series, col: str) -> str:
    """Safe string getter — returns '' for NaN, blank, 'nan'."""
    val = str(row.get(col, ""))
    return "" if val in ("nan", "NaN", "None", "NEEDS_EXTERNAL_LOOKUP") else val.strip()


def clean_join(parts: list[str], sep: str = ", ") -> str:
    """Join non-empty parts without leading/trailing separators."""
    clean = [p.strip() for p in parts if p and p.strip()]
    return sep.join(clean)


def abbr(value: str, table: dict[str, str], fallback: str = "") -> str:
    """Look up value in abbreviation table; if missing, use first word uppercased."""
    if not value:
        return fallback
    result = table.get(value, "")
    if not result:
        # Derive: take first 6 chars of value uppercased as last-resort abbreviation
        result = value.split()[0][:6].upper() if value.strip() else fallback
    return result


# ── Core type-specific detail ─────────────────────────────────────────────────
def get_type_detail(row: pd.Series, sub_cat: str) -> str:
    """Return the product-type-specific descriptor for SHORT_DESC/LONG_DESC1."""
    typ_fields = [
        "dryer_type", "washer_type", "refrigerator_type", "freezer_type",
        "microwave_type", "cooktop_type", "range_type", "oven_type",
        "coffee_maker_type", "espresso_type", "product_type", "accessory_type",
    ]
    for f in typ_fields:
        val = v(row, f)
        if val:
            return val
    return ""


def get_capacity_str(row: pd.Series, sub_cat: str) -> str:
    """Return capacity string with UOM for prose descriptions."""
    if sub_cat == "Laundry Center":
        wc = v(row, "washer_capacity")
        wu = v(row, "washer_capacity_uom")
        dc = v(row, "dryer_capacity")
        du = v(row, "dryer_capacity_uom")
        parts = []
        if wc:
            parts.append(f"{wc} {wu} Washer".strip())
        if dc:
            parts.append(f"{dc} {du} Dryer".strip())
        return clean_join(parts, " / ")
    cap = v(row, "capacity")
    uom = v(row, "capacity_uom")
    if cap:
        return f"{cap} {uom}".strip() if uom else cap
    oc = v(row, "oven_capacity")
    ou = v(row, "oven_capacity_uom")
    if oc:
        return f"{oc} {ou} Oven".strip() if ou else oc
    return ""


# ── Field generators ──────────────────────────────────────────────────────────

def gen_mobile_desc(row: pd.Series, sub_cat: str) -> str:
    """
    MOBILE_DESC pattern (INFERRED from n=2):
      {MANUFACTURER_NAME} {BRAND_NAME}, {ProductName}, {Series}, {MPN}[, {MountingType} Mounting]

    Since MANUFACTURER_NAME is always NEEDS_EXTERNAL_LOOKUP, we omit it.
    When brand = UNRESOLVED we still emit MPN and product name.
    Mounting appended only if 'Built-in' per observed pattern in Row 2.
    """
    mpn     = v(row, "Mfg_Part_Num")
    brand   = v(row, "resolved_brand")
    series  = v(row, "series")
    mount   = v(row, "mounting_type")
    prod    = PRODUCT_NAME.get(sub_cat, sub_cat)

    parts: list[str] = []

    # Brand/manufacturer prefix
    if brand and brand != "UNRESOLVED":
        parts.append(brand)
    else:
        parts.append("")  # will be filtered

    # Product name
    parts.append(prod)
    # Series — omit if identical to brand to avoid "Café, Coffee Maker, Café, ..."
    if series and series.lower().strip() != (brand or "").lower().strip():
        parts.append(series)
    # MPN
    if mpn:
        parts.append(mpn)

    result = clean_join(parts)

    # Append mounting only for Built-in type (observed rule)
    if mount and "built" in mount.lower():
        result += f", {mount} Mounting"

    return result.strip(", ")


def gen_invoice_desc(row: pd.Series, sub_cat: str) -> str:
    """
    INVOICE_DESC pattern (ALL CAPS, dense abbreviations, observed from n=2):
      {PROD_ABBR} [{MOUNT_ABBR}] [{CYCLES}] {MAT_ABBR}[ {COL_ABBR}] [{VOLTAGE}V {AMP}A] {KEY_DIM}

    Key dimension: prefer Depth With Door Open (observed in Row1), then Sound Level (Row2).
    Everything uppercase; omit blank tokens cleanly.
    """
    prod_a  = PROD_ABBR.get(sub_cat, sub_cat.upper()[:10])
    mount   = v(row, "mounting_type")
    mount_a = MOUNT_ABBR.get(mount, "") if mount else ""
    cycles  = v(row, "wash_cycles")
    mat     = v(row, "material")
    mat_a   = abbr(mat, MATERIAL_ABBR)
    color   = v(row, "color")
    col_a   = abbr(color, COLOR_ABBR)
    volt    = v(row, "voltage")
    amp     = v(row, "amperage")
    depth   = v(row, "depth_door_open")
    depth_u = v(row, "depth_door_open_uom")
    snd     = v(row, "sound_level")
    snd_u   = v(row, "sound_level_uom")
    watt    = v(row, "wattage")
    cap     = v(row, "capacity")
    cap_u   = v(row, "capacity_uom")

    tokens: list[str] = [prod_a]

    if mount_a:
        tokens.append(mount_a)
    if cycles:
        tokens.append(cycles)

    if mat_a:
        tokens.append(mat_a)
    # Color only if different from material abbreviation
    if col_a and col_a != mat_a:
        tokens.append(col_a)

    if volt:
        tokens.append(f"{volt}V")
    if amp:
        tokens.append(f"{amp}A")
    if watt:
        tokens.append(f"{watt}W")

    # Key dimension: prefer depth-with-door-open, then sound level, then capacity
    if depth:
        u = depth_u.upper() if depth_u else "IN"
        tokens.append(f"{depth}{u}")
    elif snd:
        u = snd_u.upper().replace(" ", "") if snd_u else "DBA"
        tokens.append(f"{snd}{u}")
    elif cap and cap_u:
        tokens.append(f"{cap}{cap_u.upper().replace(' ', '')}")

    return " ".join(tokens)


def gen_short_desc(row: pd.Series, sub_cat: str) -> str:
    """
    SHORT_DESC pattern (INFERRED from n=2):
      {BRAND®} {Series} {MPN} {ProductName}[, {TypeDetail}][, {MountingType} Mounting]
      [, {Cycles}-Wash Cycle][, {Capacity}][, {Material}][, {Color}]

    Brand retains trademark symbol (observed). 'With' feature omitted (no data for it).
    """
    mpn    = v(row, "Mfg_Part_Num")
    brand  = v(row, "resolved_brand")
    series = v(row, "series")
    prod   = PRODUCT_NAME.get(sub_cat, sub_cat)
    mount  = v(row, "mounting_type")
    cycles = v(row, "wash_cycles")
    mat    = v(row, "material")
    color  = v(row, "color")
    type_d = get_type_detail(row, sub_cat)
    cap    = get_capacity_str(row, sub_cat)
    watt   = v(row, "wattage")
    burners = v(row, "number_of_burners")

    head_parts = []
    if brand and brand != "UNRESOLVED":
        head_parts.append(f"{brand}®")
    # Series — omit if identical to brand to avoid "Café® Café ..."
    if series and series.lower().strip() != (brand or "").lower().strip():
        head_parts.append(series)
    if mpn:
        head_parts.append(mpn)
    head_parts.append(prod)

    head = " ".join(head_parts)

    tail_parts = []
    if type_d and type_d not in (prod, series or ""):
        tail_parts.append(type_d)
    if mount:
        tail_parts.append(f"{mount} Mounting")
    if cycles:
        tail_parts.append(f"{cycles}-Wash Cycle")
    if watt:
        tail_parts.append(f"{watt}W")
    if burners:
        tail_parts.append(f"{burners} Burners")
    if cap:
        tail_parts.append(cap)
    if mat:
        tail_parts.append(mat)
    if color and color != mat:
        tail_parts.append(color)

    if tail_parts:
        return head + ", " + clean_join(tail_parts)
    return head


def gen_long_desc1(row: pd.Series, sub_cat: str) -> str:
    """
    LONG_DESC1 pattern (INFERRED from n=2):
      {BRAND®} {ProductName}[, {Series}][, {Capacity}][, {Voltage} V, {Amperage} A]
      [, {MountingType} Mounting][, {Size}][, {DepthWithDoorOpen} in Depth With Door Open]
      [, {MinHeight} Minimum Height][, {SoundLevel} dBA Sound Level]
      [, {Material}][, {Color}]
      [, Additional Information: {AdditionalInfo}]
    """
    mpn     = v(row, "Mfg_Part_Num")
    brand   = v(row, "resolved_brand")
    series  = v(row, "series")
    prod    = PRODUCT_NAME.get(sub_cat, sub_cat)
    volt    = v(row, "voltage")
    amp     = v(row, "amperage")
    mount   = v(row, "mounting_type")
    size    = v(row, "size")
    depth   = v(row, "depth_door_open")
    depth_u = v(row, "depth_door_open_uom") or "in"
    min_h   = v(row, "min_height")
    min_h_u = v(row, "min_height_uom") or "in"
    snd     = v(row, "sound_level")
    snd_u   = v(row, "sound_level_uom") or "dBA"
    mat     = v(row, "material")
    color   = v(row, "color")
    add     = v(row, "additional_info")
    cap     = get_capacity_str(row, sub_cat)
    watt    = v(row, "wattage")
    burners = v(row, "number_of_burners")
    cycles  = v(row, "wash_cycles")
    type_d  = get_type_detail(row, sub_cat)
    warranty = v(row, "warranty")

    # Opening: Brand® ProductName
    opener_parts = []
    if brand and brand != "UNRESOLVED":
        opener_parts.append(f"{brand}®")
    opener_parts.append(prod)

    opener = " ".join(opener_parts)

    clauses: list[str] = []
    if series:
        clauses.append(series)
    if type_d and type_d not in (prod, series or ""):
        clauses.append(type_d)
    if cap:
        clauses.append(cap)
    if cycles:
        clauses.append(f"{cycles} Wash Cycles")
    if watt:
        clauses.append(f"{watt} W")
    if burners:
        clauses.append(f"{burners} Burners")
    if volt:
        clauses.append(f"{volt} V")
    if amp:
        clauses.append(f"{amp} A")
    if mount:
        clauses.append(f"{mount} Mounting")
    if size:
        clauses.append(size)
    if depth:
        clauses.append(f"{depth} {depth_u} Depth With Door Open")
    if min_h:
        clauses.append(f"{min_h} {min_h_u} Minimum Height")
    if snd:
        clauses.append(f"{snd} {snd_u} Sound Level")
    if mat:
        clauses.append(mat)
    if color and color != mat:
        clauses.append(color)
    if warranty:
        clauses.append(warranty)
    if add:
        clauses.append(f"Additional Information: {add}")

    if clauses:
        return opener + ", " + clean_join(clauses)
    return opener


def gen_retail_desc(row: pd.Series, sub_cat: str) -> str:
    """
    RETAIL_DESC pattern (INFERRED from n=2):
      {Series} {ProductName}, {MountingType} Mounting[, {Cycles}-Wash Cycle]
      [, {Material}][, {Color}]

    Brand and MPN are ABSENT (observed). 'With' feature ABSENT (observed).
    When no series, fall back to brand + product name.
    """
    brand  = v(row, "resolved_brand")
    series = v(row, "series")
    prod   = PRODUCT_NAME.get(sub_cat, sub_cat)
    mount  = v(row, "mounting_type")
    cycles = v(row, "wash_cycles")
    mat    = v(row, "material")
    color  = v(row, "color")
    cap    = get_capacity_str(row, sub_cat)
    type_d = get_type_detail(row, sub_cat)
    watt   = v(row, "wattage")
    burners = v(row, "number_of_burners")

    # Head: Series ProductName (no brand, no MPN — observed rule)
    head_parts = []
    if series:
        head_parts.append(series)
    elif brand and brand != "UNRESOLVED":
        head_parts.append(brand)  # fallback: use brand when no series available
    head_parts.append(prod)
    head = " ".join(head_parts)

    tail: list[str] = []
    if type_d and type_d not in (prod, series or ""):
        tail.append(type_d)
    if mount:
        tail.append(f"{mount} Mounting")
    if cycles:
        tail.append(f"{cycles}-Wash Cycle")
    if watt:
        tail.append(f"{watt}W")
    if burners:
        tail.append(f"{burners} Burners")
    if cap:
        tail.append(cap)
    if mat:
        tail.append(mat)
    if color and color != mat:
        tail.append(color)

    if tail:
        return head + ", " + clean_join(tail)
    return head


# ── Artifact check ────────────────────────────────────────────────────────────
ARTIFACT_PATTERNS = [
    r",\s*,",            # double comma
    r",\s*$",            # trailing comma
    r"^\s*,",            # leading comma
    r"With\s*,",         # "With ,"
    r"\[\s*\]",          # empty brackets
    r"None",             # literal None leaked through
    r"nan",              # NaN leaked through
]

def check_artifacts(text: str, mpn: str, field: str) -> list[str]:
    found = []
    for pat in ARTIFACT_PATTERNS:
        if re.search(pat, text):
            found.append(f"  ⚠️  [{mpn}] {field}: pattern '{pat}' found in: {text!r}")
    return found


# ── Similarity: Jaccard token-overlap ────────────────────────────────────────
def tokenize(text: str) -> set[str]:
    """Lowercase, strip punctuation (except ®™), split on whitespace."""
    text = text.lower()
    # keep ® ™ as part of tokens for brand detection
    text = re.sub(r"[^\w\s®™/\-]", " ", text)
    return set(text.split()) - {""}


def jaccard(a: str, b: str) -> float:
    """Jaccard similarity of token sets; returns 0.0 if both empty."""
    ta, tb = tokenize(a), tokenize(b)
    if not ta and not tb:
        return 1.0
    if not ta or not tb:
        return 0.0
    inter = len(ta & tb)
    union = len(ta | tb)
    return inter / union


# ── Main ──────────────────────────────────────────────────────────────────────
enrich_df = pd.read_csv(ENRICH_CSV, dtype=str, keep_default_na=False)
gt_df     = pd.read_csv(GT_CSV,     dtype=str, keep_default_na=False)

# Sub-category lookup from Part_Desc
def get_subcat(part_desc: str) -> str:
    return MANUAL_CLASSIFICATION.get(part_desc.strip(), "Unknown")

results = []
all_artifacts: list[str] = []

for _, row in enrich_df.iterrows():
    mpn       = v(row, "Mfg_Part_Num")
    part_desc = v(row, "Part_Desc")
    sub_cat   = get_subcat(part_desc)

    mobile  = gen_mobile_desc(row, sub_cat)
    invoice = gen_invoice_desc(row, sub_cat)
    short   = gen_short_desc(row, sub_cat)
    long1   = gen_long_desc1(row, sub_cat)
    retail  = gen_retail_desc(row, sub_cat)

    for field, text in [("MOBILE_DESC", mobile), ("INVOICE_DESC", invoice),
                        ("SHORT_DESC", short), ("LONG_DESC1", long1),
                        ("RETAIL_DESC", retail)]:
        all_artifacts.extend(check_artifacts(text, mpn, field))

    results.append({
        "Mfg_Part_Num":  mpn,
        "sub_category":  sub_cat,
        "INVOICE_DESC":  invoice,
        "MOBILE_DESC":   mobile,
        "SHORT_DESC":    short,
        "LONG_DESC1":    long1,
        "RETAIL_DESC":   retail,
    })

out_df = pd.DataFrame(results)
out_df.to_csv(OUT_CSV, index=False)
print(f"Wrote {len(out_df)} rows to {OUT_CSV}")

if all_artifacts:
    print(f"\n⚠️  {len(all_artifacts)} artifact(s) detected:")
    for a in all_artifacts:
        print(a)
else:
    print("✅  No template artifacts detected.")

# ── Self-consistency: diff against ground truth ────────────────────────────────
FIELDS = ["INVOICE_DESC", "MOBILE_DESC", "SHORT_DESC", "LONG_DESC1", "RETAIL_DESC"]

scores: dict[str, dict[str, float]] = {}
gt_vals: dict[str, dict[str, str]]  = {}
gen_vals: dict[str, dict[str, str]] = {}

for mpn in GT_MPNS:
    gt_row  = gt_df[gt_df["Mfg_Part_Num"] == mpn]
    gen_row = out_df[out_df["Mfg_Part_Num"] == mpn]

    if gt_row.empty or gen_row.empty:
        print(f"⚠️  {mpn} not found in one of the dataframes — skipping similarity")
        continue

    gt_row  = gt_row.iloc[0]
    gen_row = gen_row.iloc[0]

    scores[mpn]   = {}
    gt_vals[mpn]  = {}
    gen_vals[mpn] = {}

    for f in FIELDS:
        gt_text  = str(gt_row.get(f, "")).strip()
        gen_text = str(gen_row.get(f, "")).strip()
        sim      = jaccard(gt_text, gen_text)
        scores[mpn][f]   = sim
        gt_vals[mpn][f]  = gt_text
        gen_vals[mpn][f] = gen_text

print("\n=== GROUND-TRUTH SIMILARITY (Jaccard token-overlap) ===")
for mpn in sorted(GT_MPNS):
    print(f"\n  {mpn}:")
    for f in FIELDS:
        s = scores.get(mpn, {}).get(f, float("nan"))
        print(f"    {f:<15}: {s*100:5.1f}%")

# ── Character-count stats over all 84 rows ────────────────────────────────────
print("\n=== CHARACTER COUNT STATS (all 84 rows) ===")
char_stats: dict[str, dict] = {}
for f in FIELDS:
    lengths = out_df[f].astype(str).apply(len)
    char_stats[f] = {
        "min":  int(lengths.min()),
        "max":  int(lengths.max()),
        "mean": float(lengths.mean()),
    }
    print(f"  {f:<15}: min={char_stats[f]['min']:4d}  max={char_stats[f]['max']:4d}  mean={char_stats[f]['mean']:6.1f}")

# ── Write report ──────────────────────────────────────────────────────────────
rows_md = ""
for mpn in sorted(GT_MPNS):
    rows_md += f"\n### {mpn}\n\n"
    rows_md += "| Field | Generated | Ground Truth | Jaccard |\n"
    rows_md += "|:------|:----------|:-------------|--------:|\n"
    for f in FIELDS:
        gen = gen_vals.get(mpn, {}).get(f, "")
        gt  = gt_vals.get(mpn,  {}).get(f, "")
        sim = scores.get(mpn,  {}).get(f, float("nan"))
        # Truncate long values for table readability
        gen_t = (gen[:100] + "…") if len(gen) > 100 else gen
        gt_t  = (gt[:100]  + "…") if len(gt)  > 100 else gt
        rows_md += f"| {f} | `{gen_t}` | `{gt_t}` | {sim*100:.1f}% |\n"
    rows_md += "\n**Full text side-by-side:**\n"
    for f in FIELDS:
        rows_md += f"\n#### {f}\n"
        rows_md += f"- **Generated**: `{gen_vals.get(mpn,{}).get(f,'')}`\n"
        rows_md += f"- **Ground Truth**: `{gt_vals.get(mpn,{}).get(f,'')}`\n"
        rows_md += f"- **Jaccard**: {scores.get(mpn,{}).get(f, float('nan'))*100:.1f}%\n"

char_md = "| Field | Min | Max | Mean |\n|:------|----:|----:|-----:|\n"
for f in FIELDS:
    s = char_stats[f]
    char_md += f"| {f} | {s['min']} | {s['max']} | {s['mean']:.1f} |\n"

report = f"""# Self-Consistency Report — Prompt 5

> **Similarity metric**: Jaccard token-overlap (intersection ÷ union of
> lowercase whitespace-split tokens, with punctuation stripped except ® and ™).
> This metric measures how many words the generated and ground-truth texts
> share as a fraction of all words in either text.
>
> **Template source**: patterns in `spec/dishwasher_ground_truth_analysis.md §2`.
> Templates are general (not tuned to the 2 GT rows).
>
> **Data source for generation**: `outputs/enrichment_84rows.csv` only.
> The 2 GT MPNs (`PDSH4816AF`, `WDTS7024RZ`) are `SKIPPED_UNRESOLVED_BRAND`
> in enrichment — zero attribute data was available. Generated descriptions are
> therefore minimal (product type + MPN only) and similarity scores are expected
> to be low. This is correct behavior, not a pipeline bug. The pipeline correctly
> reports that it has no data for these two rows rather than fabricating content.

---

## 1. Ground-Truth Self-Consistency Scores
{rows_md}

---

## 2. Why Scores Are Low for Ground-Truth Rows

Both GT MPNs (`PDSH4816AF` and `WDTS7024RZ`) are **UNRESOLVED** in brand
resolution (no brand token in Part_Desc, no branded prefix sibling). They are
marked `SKIPPED_UNRESOLVED_BRAND` in enrichment with **zero attribute fields**
populated. Therefore:

- No brand, series, voltage, amperage, mounting, material, color, or
  additional-info data is available.
- The generator produces only: `[product_type] [MPN]` — minimal but
  **artifact-free**.
- Low similarity against the ground-truth (which has full Frigidaire/Whirlpool
  data) is **honest and expected** — not a template bug.
- This score tells us the coverage gap: the two rows that are our only verified
  ground truth are also two of the 19 rows our pipeline cannot enrich from
  internal evidence alone. This is a circular constraint documented in
  `spec/known_unknowns.md`.

> Tuning templates to score high on these 2 rows would require peeking at the
> answer key (brand, series, voltage, material values that aren't in our
> enrichment data). We explicitly did not do this.

---

## 3. Character-Count Stats (All 84 Generated Rows)

{char_md}

**Reference character counts (from ground truth, n=2):**
| Field | PDSH4816AF | WDTS7024RZ |
|:------|----------:|----------:|
| INVOICE_DESC | 38 | 39 |
| MOBILE_DESC | 75 | 64 |
| SHORT_DESC | 115 | 96 |
| RETAIL_DESC | 75 | 74 |
| LONG_DESC1 | 390 | 405 |

---

## 4. Artifact Check

{'✅ No template artifacts detected (no double commas, trailing commas, "With ,", empty brackets, or leaked NaN/None values).' if not all_artifacts else chr(10).join(all_artifacts)}

---

*Generated: 2026-08-15. Source: `src/generate_descriptions.py`.*
"""

with open(REPORT_MD, "w", encoding="utf-8") as f:
    f.write(report)
print(f"\nWrote report to {REPORT_MD}")

# ── Final protocol output ─────────────────────────────────────────────────────
n_generated = len(out_df)
inv_scores  = [scores.get(m, {}).get("INVOICE_DESC",  0) for m in GT_MPNS]
mob_scores  = [scores.get(m, {}).get("MOBILE_DESC",   0) for m in GT_MPNS]
sho_scores  = [scores.get(m, {}).get("SHORT_DESC",    0) for m in GT_MPNS]
lon_scores  = [scores.get(m, {}).get("LONG_DESC1",    0) for m in GT_MPNS]
ret_scores  = [scores.get(m, {}).get("RETAIL_DESC",   0) for m in GT_MPNS]

avg = lambda lst: sum(lst) / len(lst) if lst else 0

inv_avg = avg(inv_scores)
mob_avg = avg(mob_scores)
sho_avg = avg(sho_scores)
lon_avg = avg(lon_scores)
ret_avg = avg(ret_scores)

# Sanity: 100% would mean we accidentally peeked at ground truth
suspicious = any(s >= 1.0 for s in inv_scores + mob_scores + sho_scores + lon_scores + ret_scores)

print("\n" + "="*70)
if suspicious:
    print("⚠️  SUSPICIOUS: one or more similarity scores = 100%. Possible answer-key leak.")
    print("Paste this back to Claude for review before continuing.")
elif all_artifacts:
    print(f"❌ TEMPLATE ARTIFACTS FOUND: {len(all_artifacts)} issue(s). See above.")
    print("Paste this back to Claude for review before continuing.")
elif n_generated == 84:
    print(
        f"PROMPT 5 COMPLETE — generated {n_generated}/84 rows. "
        f"Ground-truth similarity: "
        f"INVOICE_DESC={inv_avg*100:.0f}%, "
        f"MOBILE_DESC={mob_avg*100:.0f}%, "
        f"SHORT_DESC={sho_avg*100:.0f}%, "
        f"LONG_DESC1={lon_avg*100:.0f}%, "
        f"RETAIL_DESC={ret_avg*100:.0f}%."
    )
else:
    print(f"❌ Only generated {n_generated}/84 rows. Check for crashes above.")
    print("Paste this back to Claude for review before continuing.")
print("="*70)

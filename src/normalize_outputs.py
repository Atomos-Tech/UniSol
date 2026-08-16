"""
src/normalize_outputs.py
------------------------
Prompt 6 normalization pass:
  1. Normalize all _uom columns in outputs/enrichment_84rows.csv.
  2. Apply decimal_to_fraction where dimension values look like decimals.
  3. Normalize any numeric/unit text in outputs/generated_descriptions_84rows.csv.

Outputs:
  outputs/enrichment_normalized.csv
  outputs/generated_descriptions_normalized.csv
  outputs/uom_unmapped.log  (populated by uom_normalize.py)

Summary printed at end: how many cells were normalized, how many UOMs unmapped.
"""

import os
import sys
import re
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uom_normalize import normalize_uom, clear_unmapped_log, get_unmapped_log_path
from decimal_to_fraction import decimal_to_fraction

ROOT    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUTS = os.path.join(ROOT, "outputs")

ENRICH_CSV  = os.path.join(OUTPUTS, "enrichment_84rows.csv")
GEN_CSV     = os.path.join(OUTPUTS, "generated_descriptions_84rows.csv")
OUT_ENRICH  = os.path.join(OUTPUTS, "enrichment_normalized.csv")
OUT_GEN     = os.path.join(OUTPUTS, "generated_descriptions_normalized.csv")
LOG_PATH    = get_unmapped_log_path()

# ── UOM columns in enrichment CSV ────────────────────────────────────────────
UOM_COLUMNS = [
    "sound_level_uom",
    "capacity_uom",
    "washer_capacity_uom",
    "dryer_capacity_uom",
    "depth_door_open_uom",
    "oven_capacity_uom",
    "min_height_uom",
]

# ── Dimension value columns that might contain decimals ────────────────────────
# These store numeric dimension values that should be expressed as fractions.
DIM_VALUE_COLUMNS = [
    "depth_door_open",
    "min_height",
]

# ── Regex to detect a decimal inch value (e.g. "50.25", "23.875") ─────────────
DECIMAL_PATTERN = re.compile(r"^\d+\.\d+$")

# ── Regex to convert decimal numbers embedded in size strings ─────────────────
# e.g. "29.5 in W x 66.6 in H x 30.9 in D" → convert each decimal
DECIMAL_IN_STRING = re.compile(r"(\d+\.\d+)")


# Standard denominators observed in appliance ground truth (max = 16)
_MAX_STANDARD_DENOM = 16


def _is_standard_fraction(decimal_val: float) -> bool:
    """
    Return True if the fractional part of decimal_val resolves to a
    denominator of 16 or less (the range observed in ground truth).
    Denominators > 16 (e.g. 32, 51/64) suggest metric/decimal source data
    that should NOT be converted to US fractional notation.
    """
    from math import gcd as _gcd
    frac = decimal_val - int(decimal_val)
    num64 = round(frac * 64)
    if num64 == 0 or num64 == 64:
        return True  # whole number
    g = _gcd(num64, 64)
    denom = 64 // g
    return denom <= _MAX_STANDARD_DENOM


def maybe_fraction(value: str, context: str = "") -> tuple[str, bool]:
    """
    If value looks like a standalone decimal AND resolves to a standard
    fraction (denominator ≤ 16), convert to fraction string.
    Non-standard fractions (e.g. 51/64 from metric source data) are
    returned unchanged to avoid generating non-standard US notation.

    Returns:
        (result_str, was_converted)
    """
    val = value.strip()
    if DECIMAL_PATTERN.match(val):
        try:
            f = float(val)
            if not _is_standard_fraction(f):
                # Non-standard — log and pass through
                from uom_normalize import _logger
                _logger.warning(
                    "NON-STANDARD FRACTION (denom > 16): %r  context=%r",
                    val, context
                )
                return val, False
            converted = decimal_to_fraction(f)
            return converted, (converted != val.rstrip("0").rstrip("."))
        except (ValueError, OverflowError):
            return val, False
    return val, False


def normalize_enrichment(df: pd.DataFrame) -> tuple[pd.DataFrame, int, int]:
    """
    Returns (normalized_df, n_uom_normalizations, n_fraction_conversions).
    """
    df = df.copy()
    n_uom = 0
    n_frac = 0

    for col in UOM_COLUMNS:
        if col not in df.columns:
            continue
        for idx, raw in df[col].items():
            if not isinstance(raw, str) or not raw.strip():
                continue
            mpn = str(df.at[idx, "Mfg_Part_Num"]) if "Mfg_Part_Num" in df.columns else ""
            normalized = normalize_uom(raw, context=mpn)
            if normalized != raw.strip():
                df.at[idx, col] = normalized
                n_uom += 1

    for col in DIM_VALUE_COLUMNS:
        if col not in df.columns:
            continue
        for idx, raw in df[col].items():
            if not isinstance(raw, str) or not raw.strip():
                continue
            converted, was_converted = maybe_fraction(raw)
            if was_converted:
                df.at[idx, col] = converted
                n_frac += 1

    return df, n_uom, n_frac


def normalize_size_strings(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """
    For generated descriptions: convert any decimal numbers inside
    size-like strings (e.g. "29.5 in W") to fractional notation.
    Only applied to the size column of enrichment (not free-text descriptions —
    template-generated descriptions already use the enriched size strings).
    """
    if "size" not in df.columns:
        return df, 0

    df = df.copy()
    n = 0

    def replace_decimals(text: str) -> str:
        nonlocal n

        def conv(m: re.Match) -> str:
            nonlocal n
            val_str = m.group(1)
            try:
                f = float(val_str)
                if not _is_standard_fraction(f):
                    return val_str  # Non-standard denom — leave decimal as-is
                frac = decimal_to_fraction(f)
                if frac != val_str:
                    n += 1
                return frac
            except (ValueError, OverflowError):
                return val_str

        return DECIMAL_IN_STRING.sub(conv, text)

    df["size"] = df["size"].astype(str).apply(
        lambda x: replace_decimals(x) if x not in ("nan", "", "None") else x
    )
    return df, n


# ── Main ──────────────────────────────────────────────────────────────────────
print("=== NORMALIZATION PASS ===\n")

# Clear the unmapped log before the run
clear_unmapped_log()

# 1. Normalize enrichment CSV
enrich_df = pd.read_csv(ENRICH_CSV, dtype=str, keep_default_na=False)
enrich_norm, n_uom, n_frac = normalize_enrichment(enrich_df)
enrich_norm, n_size = normalize_size_strings(enrich_norm)
enrich_norm.to_csv(OUT_ENRICH, index=False)

print(f"Enrichment CSV ({len(enrich_norm)} rows):")
print(f"  UOM normalizations applied:   {n_uom}")
print(f"  Decimal→fraction conversions: {n_frac}")
print(f"  Size-string decimal conversions: {n_size}")
print(f"  Written to: {OUT_ENRICH}")

# 2. Generated descriptions — just validate no NaN artifacts, write normalized
gen_df = pd.read_csv(GEN_CSV, dtype=str, keep_default_na=False)

# For descriptions, we mainly do a sanity check — description text is
# template-generated prose and shouldn't have raw UOM codes that need
# normalization (the templates already use correct canonical forms).
# We do verify no 'nan' leaked through.
n_nan_fixed = 0
for col in gen_df.columns:
    mask = gen_df[col] == "nan"
    if mask.any():
        gen_df.loc[mask, col] = ""
        n_nan_fixed += int(mask.sum())

gen_df.to_csv(OUT_GEN, index=False)
print(f"\nGenerated descriptions CSV ({len(gen_df)} rows):")
print(f"  Leaked 'nan' values cleaned: {n_nan_fixed}")
print(f"  Written to: {OUT_GEN}")

# 3. Count unmapped UOMs
n_unmapped = 0
if os.path.exists(LOG_PATH):
    with open(LOG_PATH, encoding="utf-8") as f:
        lines = [l for l in f if l.strip() and "UNMAPPED" in l]
    n_unmapped = len(lines)

print(f"\nUOM unmapped log: {n_unmapped} entries")
if n_unmapped:
    print("  Unmapped values:")
    for line in lines:
        print(f"    {line.rstrip()}")
else:
    print("  ✅  All observed UOM values mapped successfully.")

# 4. Show UOM normalization changes (before/after sample)
print("\n=== UOM NORMALIZATIONS (before → after) ===")
for col in UOM_COLUMNS:
    if col not in enrich_df.columns:
        continue
    orig_vals = set(enrich_df[col].dropna()) - {"", "nan"}
    norm_vals = set(enrich_norm[col].dropna()) - {"", "nan"}
    changed = {v: normalize_uom(v) for v in orig_vals if normalize_uom(v) != v.strip()}
    if changed:
        for raw, canon in changed.items():
            print(f"  {col}: {raw!r} → {canon!r}")
    else:
        if orig_vals:
            print(f"  {col}: {sorted(orig_vals)} → unchanged (already canonical)")

total_normalized = n_uom + n_frac + n_size
print(f"\n=== SUMMARY ===")
print(f"  Total cells normalized: {total_normalized}")
print(f"  Unmapped UOMs logged:   {n_unmapped}")

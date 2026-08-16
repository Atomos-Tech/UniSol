"""
src/validate_taxonomy.py
------------------------
Validation script for spec/taxonomy_and_attribute_schema.json.

Checks:
  (a) JSON is valid and loadable.
  (b) All 17 expected sub-categories are present.
  (c) The Dishwasher entry's attribute_schema exactly matches the 15-slot
      verified schema from spec/dishwasher_ground_truth_analysis.md.

Prints a clear PASS/FAIL result per the protocol in Prompt 3.
"""

import json
import sys
import os

ROOT        = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAXONOMY_F  = os.path.join(ROOT, "spec", "taxonomy_and_attribute_schema.json")

# ── Ground-truth 15-slot dishwasher schema ────────────────────────────────────
# Source: spec/dishwasher_ground_truth_analysis.md §1 (verified from 2 ground-truth rows)
# This list must not be edited here without also updating the spec doc.
VERIFIED_DISHWASHER_SCHEMA = [
    "Series",
    "Model",
    "Number of Wash Cycles",
    "Voltage Rating",
    "Amperage Rating",
    "Mounting Type",
    "Plug Type",
    "Size",
    "Depth With Door Open",
    "Minimum Height",
    "Maximum Height",
    "Sound Level",
    "Material",
    "Color",
    "Additional Information",
]

# ── Expected 17 sub-categories ────────────────────────────────────────────────
# Source: spec/appliances_subcategory_breakdown.md
EXPECTED_SUBCATEGORIES = {
    "Dishwasher",
    "Electric Dryer",
    "Gas Dryer",
    "Laundry Center",
    "Washer",
    "Refrigerator",
    "Freezer",
    "Microwave",
    "Electric Range",
    "Gas Range",
    "Cooktop",
    "Wall Oven",
    "Beverage Center",
    "Coffee Maker",
    "Espresso Machine",
    "Toaster / Toaster Oven",
    "Range Accessory",
}

# ─────────────────────────────────────────────────────────────────────────────
failures = []
warnings = []

# ── Check (a): JSON valid and loadable ───────────────────────────────────────
print("=== TAXONOMY VALIDATION ===\n")

try:
    with open(TAXONOMY_F, "r", encoding="utf-8") as f:
        data = json.load(f)
    print(f"  [a] ✅  JSON valid and loaded: {TAXONOMY_F}")
except json.JSONDecodeError as e:
    print(f"  [a] ❌  JSON PARSE ERROR: {e}")
    failures.append(f"JSON parse error: {e}")
except FileNotFoundError:
    print(f"  [a] ❌  FILE NOT FOUND: {TAXONOMY_F}")
    failures.append("File not found")

if failures:
    print("\n❌ FATAL: Cannot continue validation — JSON is unreadable.")
    print("\nPaste this back to Claude for review before continuing.")
    sys.exit(1)

categories = data.get("categories", [])

# ── Check (b): All 17 sub-categories present ──────────────────────────────────
found_subcats = {cat["sub_category"] for cat in categories}
missing = EXPECTED_SUBCATEGORIES - found_subcats
extra   = found_subcats - EXPECTED_SUBCATEGORIES

if not missing and not extra:
    print(f"  [b] ✅  All {len(EXPECTED_SUBCATEGORIES)} expected sub-categories present "
          f"({len(categories)} entries in JSON).")
else:
    if missing:
        msg = f"Missing sub-categories: {sorted(missing)}"
        print(f"  [b] ❌  {msg}")
        failures.append(msg)
    if extra:
        msg = f"Unexpected extra sub-categories: {sorted(extra)}"
        print(f"  [b] ⚠️   {msg}")
        warnings.append(msg)

# ── Check (c): Dishwasher schema regression ───────────────────────────────────
dishwasher_entry = next(
    (cat for cat in categories if cat["sub_category"] == "Dishwasher"), None
)

if dishwasher_entry is None:
    msg = "Dishwasher entry not found in JSON"
    print(f"  [c] ❌  {msg}")
    failures.append(msg)
else:
    actual_schema = dishwasher_entry.get("attribute_schema", [])
    expected      = VERIFIED_DISHWASHER_SCHEMA

    if actual_schema == expected:
        print(f"  [c] ✅  Dishwasher attribute_schema matches verified 15-slot ground-truth exactly.")
    else:
        # Detailed diff
        diff_lines = []
        max_len = max(len(actual_schema), len(expected))
        for i in range(max_len):
            a = actual_schema[i] if i < len(actual_schema) else "<MISSING>"
            e = expected[i]      if i < len(expected)      else "<EXTRA>"
            match = "✅" if a == e else "❌"
            diff_lines.append(f"    Slot {i+1:>2}: expected='{e}'  got='{a}'  {match}")

        msg = (
            f"Dishwasher schema MISMATCH "
            f"(expected {len(expected)} slots, got {len(actual_schema)} slots):\n"
            + "\n".join(diff_lines)
        )
        print(f"  [c] ❌  {msg}")
        failures.append(f"Dishwasher schema mismatch — see diff above")

    # Also verify confidence tag
    schema_conf = dishwasher_entry.get("attribute_schema_confidence", "")
    if schema_conf == "verified":
        print(f"  [c] ✅  Dishwasher attribute_schema_confidence = 'verified' (correct).")
    else:
        msg = f"Dishwasher attribute_schema_confidence should be 'verified', got '{schema_conf}'"
        print(f"  [c] ❌  {msg}")
        failures.append(msg)

# ── Extra: sanity-check all entries have required fields ─────────────────────
REQUIRED_FIELDS = {
    "sub_category", "dept", "class", "fine", "classpath",
    "attribute_schema", "overall_confidence", "attribute_schema_confidence",
}
schema_issues = []
for cat in categories:
    missing_fields = REQUIRED_FIELDS - set(cat.keys())
    if missing_fields:
        schema_issues.append(
            f"  Sub-category '{cat.get('sub_category','?')}' missing fields: {sorted(missing_fields)}"
        )
if schema_issues:
    print(f"\n  ⚠️   Schema structure issues:")
    for issue in schema_issues:
        print(issue)
    warnings.extend(schema_issues)
else:
    print(f"  [+] ✅  All {len(categories)} entries have required fields.")

# ── Final verdict ──────────────────────────────────────────────────────────────
print()
if not failures:
    n_verified = sum(1 for c in categories if c.get("overall_confidence") == "verified")
    n_inferred = sum(1 for c in categories if c.get("overall_confidence") == "inferred")
    print(
        f"PROMPT 3 COMPLETE — ALL CHECKS PASS\n"
        f"{len(categories)}/{len(EXPECTED_SUBCATEGORIES)} categories schema'd, "
        f"Dishwasher regression check OK "
        f"({n_verified} verified, {n_inferred} inferred)."
    )
    if warnings:
        print(f"\n⚠️  Warnings (non-blocking): {len(warnings)}")
        for w in warnings:
            print(f"  - {w}")
else:
    print("❌ VALIDATION FAILED — do not proceed to Prompt 4.")
    print(f"\n{len(failures)} failure(s):")
    for f in failures:
        print(f"  - {f}")
    if warnings:
        print(f"\n{len(warnings)} warning(s):")
        for w in warnings:
            print(f"  - {w}")
    print("\nPaste this back to Claude for review before continuing.")
    sys.exit(1)

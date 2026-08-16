"""
src/verify_char_counts.py
-------------------------
Programmatically verify character counts for INVOICE_DESC, MOBILE_DESC,
SHORT_DESC, RETAIL_DESC, LONG_DESC1 on both ground-truth rows.
Prints exact values and a comparison against the expected numbers from Step 0.
"""

import os
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA_CSV = os.path.join(ROOT, "data", "expected_output_schema.csv")

FIELDS = ["INVOICE_DESC", "MOBILE_DESC", "SHORT_DESC", "RETAIL_DESC", "LONG_DESC1"]

# Expected values from the prompt (to cross-check against)
EXPECTED = {
    "INVOICE_DESC": (38, 39),
    "MOBILE_DESC":  (75, 64),
    "SHORT_DESC":   (115, 96),
    "RETAIL_DESC":  (75, 74),
    "LONG_DESC1":   (390, 405),
}

df = pd.read_csv(SCHEMA_CSV, dtype=str, keep_default_na=False)
assert len(df) == 2, f"Expected 2 ground-truth rows, got {len(df)}"

row1 = df.iloc[0]
row2 = df.iloc[1]

print("\n=== CHARACTER COUNT VERIFICATION ===\n")
print(f"{'Field':<15}  {'Row1 MPN':<18}  {'Row2 MPN':<18}")
mpn1 = row1.get("Mfg_Part_Num", row1.get("MANUFACTURER_PART_NUMBER", "Row1"))
mpn2 = row2.get("Mfg_Part_Num", row2.get("MANUFACTURER_PART_NUMBER", "Row2"))
print(f"{'Field':<15}  {mpn1:<18}  {mpn2:<18}  Expected(R1)  Expected(R2)  Status")
print("-" * 95)

all_ok = True
results = {}
for field in FIELDS:
    v1 = str(row1[field])
    v2 = str(row2[field])
    l1, l2 = len(v1), len(v2)
    exp1, exp2 = EXPECTED[field]
    ok1 = "✅" if l1 == exp1 else "❌"
    ok2 = "✅" if l2 == exp2 else "❌"
    status = "✅ MATCH" if (l1 == exp1 and l2 == exp2) else "❌ MISMATCH"
    if l1 != exp1 or l2 != exp2:
        all_ok = False
    results[field] = (l1, l2)
    print(f"{field:<15}  {l1:<18}  {l2:<18}  {exp1:<12}  {exp2:<12}  {status}")

print()
if all_ok:
    print("✅ All character counts match expected values.\n")
else:
    print("❌ DISCREPANCY DETECTED — do not proceed with old spec numbers.\n")

print("\n=== RAW FIELD VALUES (for spot-check) ===\n")
for field in FIELDS:
    v1 = str(row1[field])
    v2 = str(row2[field])
    print(f"[{field}] Row1 (len={len(v1)}):\n  {v1!r}\n")
    print(f"[{field}] Row2 (len={len(v2)}):\n  {v2!r}\n")

print("\n=== VERIFIED COUNTS (for spec doc) ===")
print(f"\n| Field        | {mpn1} | {mpn2} |")
print("|:-------------|" + "-"*len(mpn1) + ":|" + "-"*len(mpn2) + ":|")
for field, (l1, l2) in results.items():
    print(f"| {field:<12} | {l1:<{len(mpn1)}} | {l2:<{len(mpn2)}} |")

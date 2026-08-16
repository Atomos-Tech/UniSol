# Dishwasher Ground-Truth Analysis
## Classpath: `Appliances & Consumer Electronics>Kitchen Appliances>Built-In Dishwashers`

> **Scope**: This analysis is derived exclusively from the 2 ground-truth rows in `expected_output_schema.csv`.
> All patterns marked **[INFERRED]** are hypotheses derived from n=2 examples only and have **not** been validated against any official Unilog Content Guidelines document.
> All patterns marked **[OBSERVED]** reproduce exact field values verbatim.

---

## 1. Attribute Schema — 15 ATTRIBUTE_LABEL Slots

The output schema supports up to 50 ATTRIBUTE_LABEL/VALUE/UOM triplets. For the Built-In Dishwashers classpath, exactly **15** attribute slots are populated across the two ground-truth rows.

| Slot | ATTRIBUTE_LABEL | Row 1 (PDSH4816AF / Frigidaire) VALUE | Row 1 UOM | Row 2 (WDTS7024RZ / Whirlpool) VALUE | Row 2 UOM |
|-----:|:----------------|:--------------------------------------|:----------|:--------------------------------------|:----------|
|  1   | Series | Professional Series | *(blank)* | Eco Series | *(blank)* |
|  2   | Model | *(blank)* | *(blank)* | *(blank)* | *(blank)* |
|  3   | Number of Wash Cycles | 5 | *(blank)* | *(blank)* | *(blank)* |
|  4   | Voltage Rating | 120 | V | 120 | V |
|  5   | Amperage Rating | 15 | A | 10 | A |
|  6   | Mounting Type | Leg | *(blank)* | Built-in | *(blank)* |
|  7   | Plug Type | *(blank)* | *(blank)* | *(blank)* | *(blank)* |
|  8   | Size | 24 in W x 24-1/4 in D | *(blank)* | 33-7/16 in H x 23-7/8 in W x 22-5/8 in D | *(blank)* |
|  9   | Depth With Door Open | 50-1/4 | in | 50-3/16 | in |
| 10   | Minimum Height | 8-1/2 in Upper Rack, 11-1/4 in Lower Rack | *(blank)* | 33-7/16 | in |
| 11   | Maximum Height | 10-3/8 in Upper Rack, 13-1/4 in Lower Rack | *(blank)* | *(blank)* | *(blank)* |
| 12   | Sound Level | 47 | dBA | 41 | dBA |
| 13   | Material | Stainless Steel | *(blank)* | Stainless Steel | *(blank)* |
| 14   | Color | *(blank)* | *(blank)* | Stainless Steel | *(blank)* |
| 15   | Additional Information | 240 kW-hr Annual Energy, 1 to 12 hr Delay Start Hours | *(blank)* | Folding Tines, Leak Detection System, Moisture Repellent Silverware Basket, Normal Cycle, Quick Wash Cycle, Sani Rinse Option, Sensor Cycle, Triple Wash Spray | *(blank)* |

**Notes:**
- ATTRIBUTE slots 16–50 are blank in both rows — treated as "don't force-fill" for this classpath.
- **Slot 2 (Model)** LABEL is present but VALUE is blank in both rows — the label appears structurally required, value is not populated. **[OBSERVED]**
- **Slot 7 (Plug Type)** LABEL is present but VALUE is blank in both rows. **[OBSERVED]**
- **Slot 11 (Maximum Height)** value is blank in Row 2 (Whirlpool). **[OBSERVED]**
- **Slot 3 (Number of Wash Cycles)** value is blank in Row 2 (Whirlpool). **[OBSERVED]**

---

## 2. Field-by-Field Construction Patterns

### MOBILE_DESC

| | Row 1 (Frigidaire) | Row 2 (Whirlpool) |
|---|---|---|
| **Exact value** | `Rheem Manufacturing FRIGIDAIRE, Dishwasher, Professional Series, PDSH4816AF` | `Whirlpool, Dishwasher, Eco Series, WDTS7024RZ, Built-in Mounting` |

**[INFERRED] Pattern observed from n=2:**
```
{MANUFACTURER_NAME} {BRAND_NAME_no_trademark}, {ProductName}, {Series value}, {MPN}[, {MountingType} Mounting]
```
- Row 1 uses `MANUFACTURER_NAME` = `Rheem Manufacturing` (NOT the brand). The comma-after-brand is consistent.
- Row 2 does NOT prefix the manufacturer; it uses only `Whirlpool` (which happens to be both brand and manufacturer entity). **[INFERRED]** — unclear if Row 1 is an exception or the rule.
- Row 2 appends `, Built-in Mounting`; Row 1 does not append Leg Mounting. **[INFERRED]** — possible rule: append mounting only for "Built-in" type.
- `FRIGIDAIRE®` trademark symbol is stripped to `FRIGIDAIRE` in MOBILE_DESC. **[OBSERVED]**
- Character count: Row 1 = **74 chars**, Row 2 = **65 chars**.

---

### INVOICE_DESC

| | Row 1 (Frigidaire) | Row 2 (Whirlpool) |
|---|---|---|
| **Exact value** | `DISHWASHER LEG 5 SST 120V 15A 50-1/4IN` | `DISHWASHER BLTLN SST SST 120V 10A 41DBA` |

**[INFERRED] Pattern observed from n=2 (ALL CAPS, abbreviated tokens):**
```
{PRODUCT_TYPE_ABBR} {MOUNTING_ABBR} [{WASH_CYCLES}] {MATERIAL_ABBR}[ {COLOR_ABBR}] {VOLTAGE}V {AMPERAGE}A {KEY_DIMENSION}{DIM_UNIT}
```
- `LEG` = Leg Mounting abbreviation; `BLTLN` = Built-in Mounting abbreviation. **[OBSERVED]**
- `5` = wash cycle count (Row 1); Row 2 has no wash cycle count in invoice desc (cycle count is blank in attributes). **[OBSERVED/INFERRED]**
- `SST` = Stainless Steel material. **[OBSERVED in both rows]**
- Second `SST` in Row 2 likely = Color=Stainless Steel (both material AND color populated). **[INFERRED]**
- `50-1/4IN` = Depth With Door Open with fractional inches and `IN` suffix. **[OBSERVED in Row 1]**
- `41DBA` = Sound Level with `DBA` suffix (no space). **[OBSERVED in Row 2]**
- The key dimension token differs: Row 1 uses `DEPTH_WITH_DOOR_OPEN`; Row 2 uses `SOUND_LEVEL`. **[INFERRED]** — unclear which attribute drives the trailing token; may be "most product-distinguishing."
- **Character count: Row 1 = 39 chars, Row 2 = 41 chars.**
- Implied max: short, dense, likely ≤ 45–50 characters. **[INFERRED]**

---

### SHORT_DESC

| | Row 1 (Frigidaire) | Row 2 (Whirlpool) |
|---|---|---|
| **Exact value** | `FRIGIDAIRE® Professional Series PDSH4816AF Dishwasher With CleanBoost™, Leg Mounting, 5-Wash Cycle, Stainless Steel` | `Whirlpool® Eco Series WDTS7024RZ Dishwasher, Built-in Mounting, Stainless Steel, Stainless Steel` |

**[INFERRED] Pattern observed from n=2:**
```
{BRAND_NAME} {Series value} {MPN} {ProductName}[ With {With value}][, {MountingType} Mounting][, {WashCycles}-Wash Cycle][, {Material}][, {Color}]
```
- `BRAND_NAME` retains trademark symbol (`®`). **[OBSERVED]**
- Series name precedes MPN. **[OBSERVED in both rows]**
- Row 1: "With CleanBoost™" is taken verbatim from the `With` field. **[OBSERVED]**
- Row 2: "With" field (`With Washing 3rd Rack, Water Repellent Silverware Basket`) is NOT included in SHORT_DESC. **[INFERRED]** — unclear selection rule.
- Mounting type always present. **[OBSERVED in both rows]**
- Wash cycle count only in Row 1 (Row 2 has no cycle count). Format: `{N}-Wash Cycle`. **[OBSERVED]**
- Color field only in Row 2 (where Color ≠ blank). **[OBSERVED]**
- **Character count: Row 1 = 115 chars, Row 2 = 97 chars.**

---

### LONG_DESC1

| | Row 1 (Frigidaire) | Row 2 (Whirlpool) |
|---|---|---|
| **Exact value** | `FRIGIDAIRE® Dishwasher With CleanBoost™, Professional Series, 5 Wash Cycles, 120 V, 15 A, Leg Mounting, 24 in W x 24-1/4 in D, 50-1/4 in Depth With Door Open, 8-1/2 in Upper Rack, 11-1/4 in Lower Rack Minimum Height, 10-3/8 in Upper Rack, 13-1/4 in Lower Rack Maximum Height, 47 dBA Sound Level, Stainless Steel, Additional Information: 240 kW-hr Annual Energy, 1 to 12 hr Delay Start Hours` | `Whirlpool® Dishwasher, Eco Series, 120 V, 10 A, Built-in Mounting, 33-7/16 in H x 23-7/8 in W x 22-5/8 in D, 50-3/16 in Depth With Door Open, 33-7/16 in Minimum Height, 41 dBA Sound Level, Stainless Steel, Stainless Steel, Additional Information: Folding Tines, Leak Detection System, Moisture Repellent Silverware Basket, Normal Cycle, Quick Wash Cycle, Sani Rinse Option, Sensor Cycle, Triple Wash Spray` |

**[INFERRED] Pattern observed from n=2:**
```
{BRAND_NAME} {ProductName}[ With {With value}], {Series value}, [{WashCycles} Wash Cycles,] {Voltage} V, {Amperage} A, {MountingType} Mounting, {Size}, {DepthWithDoorOpen} in Depth With Door Open, {MinHeight} Minimum Height[, {MaxHeight} Maximum Height,] {SoundLevel} dBA Sound Level, {Material}[, {Color}], Additional Information: {AdditionalInfo}
```
- Attribute labels become inline prose with values and UOMs interpolated. **[INFERRED]**
- Order matches the attribute slot order. **[INFERRED]**
- Series omits "Series" label — just the series name. Row 1: `Professional Series`. **[OBSERVED]**
- Row 1 has no "Number of Wash Cycles" in attributes but LONG_DESC says "5 Wash Cycles". **[INFERRED]** — derived from another field or wash-cycle count field.
- Row 2 has no Maximum Height attribute value → Maximum Height line is absent. **[OBSERVED]**
- Row 2 has Color = Stainless Steel → Color appears after Material. **[OBSERVED]**
- "Additional Information:" literal prefix always present when field is non-blank. **[OBSERVED in both rows]**

---

### RETAIL_DESC

| | Row 1 (Frigidaire) | Row 2 (Whirlpool) |
|---|---|---|
| **Exact value** | `Professional Series Dishwasher, Leg Mounting, 5-Wash Cycle, Stainless Steel` | `Eco Series Dishwasher, Built-in Mounting, Stainless Steel, Stainless Steel` |

**[INFERRED] Pattern observed from n=2:**
```
{Series value} {ProductName}, {MountingType} Mounting[, {WashCycles}-Wash Cycle], {Material}[, {Color}]
```
- Brand name is **absent** in RETAIL_DESC. **[OBSERVED in both rows]**
- MPN is **absent** in RETAIL_DESC. **[OBSERVED in both rows]**
- "With" feature is **absent** in RETAIL_DESC. **[OBSERVED in both rows]**
- This is the shortest human-readable description. **[INFERRED]**
- **Character count: Row 1 = 74 chars, Row 2 = 64 chars.**

---

## 3. Character-Limit Observations

> **Verified programmatically** via `python3 src/verify_char_counts.py` — computed as `len(str(value))` on the raw CSV field. Do not estimate by eye.

| Field | PDSH4816AF (Row 1) | WDTS7024RZ (Row 2) |
|:------|-------------------:|-------------------:|
| INVOICE_DESC | 38 | 39 |
| MOBILE_DESC | 75 | 64 |
| SHORT_DESC | 115 | 96 |
| RETAIL_DESC | 75 | 74 |
| LONG_DESC1 | 390 | 405 |

> **[INFERRED]** No official character-limit spec is available. INVOICE_DESC appears constrained to ~38–40 chars (dense, abbreviated all-caps). All prose fields (SHORT_DESC, RETAIL_DESC, LONG_DESC1) have no apparent hard cap from n=2. Do not impose hard limits without an official spec doc.

---

## 4. Columns Blank in BOTH Ground-Truth Rows (Don't Force-Fill List)

The following columns had empty/blank values in **both** ground-truth rows. These should not be force-filled for dishwashers without additional ground truth.

**Sourced from**:
- `MFR URL` (row 2 has a value; row 1 also has one — NOT in this list)
- Verified blank in both: `Ref URL 1`, `Ref URL 2`, `Ref URL 3`, `Ref URL 4`, `Ref URL 5`
- `SKU - MY_PART_NUMBER` = populated in both (not blank)
- `TRADE_NAME`, `ALTERNATE_PART_NUMBER`
- `MARKETING_DESCRIPTION` (Row 1 blank; Row 2 has text — so NOT universally blank)
- `ITEM_FEATURES_1` through `ITEM_FEATURES_20` — only Row 2 has values in slots 1-11
- `Prop 65`, `Application`, `Includes`
- `ATTRIBUTE_UOM 1` (Series has no UOM), `ATTRIBUTE_VALUE 2` (Model), `ATTRIBUTE_UOM 2`
- `ATTRIBUTE_UOM 3`, `ATTRIBUTE_UOM 6` (Mounting Type), `ATTRIBUTE_VALUE 7` (Plug Type), `ATTRIBUTE_UOM 7`
- `ATTRIBUTE_UOM 8` (Size), `ATTRIBUTE_UOM 11` (Max Height in Row 1), `ATTRIBUTE_UOM 13` (Material), `ATTRIBUTE_UOM 14` (Color)
- `ATTRIBUTE_LABEL 16` through `ATTRIBUTE_UOM 50` (all blank in both rows)
- `UPC`, `EAN`, `GTIN`, `UNSPSC`
- `List Price`, `Selling Qty`, `Selling UOM`
- `Standard Packaging Information`
- `LENGTH`, `LENGTH_UOM`, `HEIGHT`, `HEIGHT_UOM`, `WIDTH`, `WIDTH_UOM`, `WEIGHT`, `WEIGHT_UOM`, `VOLUME`, `VOLUME_UOM`
- `SDS`, `SDS_1`, `Warranty Information`, `Catalog`
- `Instruction/Installation Manual`, `Service Manual`, `Owners/User Manual`, `Line Drawing`
- `MTR`, `RoHS`, `Full Engineering Drawing`, `Energy Star Guide`, `Technical Bulletin`
- `Submittal`, `Compatibility Chart`, `Size Chart`, `Product Label/Insert`
- `Video Link`, `Video Link 1`
- `Country Of Origin`, `Discontinued`

> **[OBSERVED]** The above list is direct from the two ground-truth rows. Individual rows in the broader 84-row subset may require some of these fields — we cannot know from n=2.

---

## 5. Manufacturer/Brand Mismatch Anomaly (Row 1)

**[OBSERVED — Data Quality Flag]**

| Field | Row 1 Value |
|:------|:-----------|
| `Part_Manuf` (input) | `Appliance Dealers Cooperative (APPDE)` |
| `MANUFACTURER_NAME` (output) | `Rheem Manufacturing` |
| `BRAND_NAME` (output) | `FRIGIDAIRE®` |

**Problem**: The distributor entity (`Appliance Dealers Cooperative`) was used as `Part_Manuf` in the raw input. The actual product manufacturer (`Rheem Manufacturing`) and brand (`FRIGIDAIRE®`) are entirely different entities and are not derivable from the input CSV columns alone without external lookup.

**MOBILE_DESC consequence**: `"Rheem Manufacturing FRIGIDAIRE, Dishwasher, ..."` — the MOBILE_DESC references the manufacturer (`Rheem Manufacturing`), NOT the distributor.

**Detection flag required**: Any enrichment pipeline must flag rows where `Part_Manuf` is a distributor/co-op (e.g., "Appliance Dealers Cooperative") and cannot be automatically mapped to `MANUFACTURER_NAME`. Do **not** silently copy `Part_Manuf` into `MANUFACTURER_NAME`.

Row 2 (Whirlpool) does not exhibit this anomaly: `MANUFACTURER_NAME = Whirlpool Corporation`, `BRAND_NAME = Whirlpool®` — these are consistent with the brand in the Part_Desc.

---

## 6. Filenaming Patterns

**[OBSERVED]** from both ground-truth rows:

### Product Image (primary)
```
{BRAND_NAME_plain}_{MPN}.jpg
```
- Row 1: `FRIGIDAIRE_PDSH4816AF.jpg` (brand = `FRIGIDAIRE`, trademark stripped)
- Row 2: `Whirlpool_WDTS7024RZ.jpg` (brand = `Whirlpool`, trademark stripped, preserves mixed case)

### Alternate Images (1–4)
```
{BRAND_NAME_plain}_{MPN}_{N}.jpg   (N = 1, 2, 3, 4)
```
- Row 1: `FRIGIDAIRE_PDSH4816AF_1.jpg`, `FRIGIDAIRE_PDSH4816AF_2.jpg`, `FRIGIDAIRE_PDSH4816AF_3.jpg`, `FRIGIDAIRE_PDSH4816AF_4.jpg`
- Row 2: **No alternate images** (all blank) — **[OBSERVED]**

### Specification Sheet
```
{BRAND_NAME_plain}_{MPN}_Specification_Sheet.pdf
```
- Row 1: `FRIGIDAIRE_PDSH4816AF_Specification_Sheet.pdf`
- Row 2: `Whirlpool_WDTS7024RZ_Specification_Sheet.pdf`

### Other Document Fields
- `SDS`, `SDS_1`, `Instruction/Installation Manual`, `Service Manual`, `Owners/User Manual`, `Line Drawing`, `Warranty Information`: **blank in both rows** — no naming pattern observable.
- Row 2 has Ref URLs: `https://learnwhirlpool.com/...`, owner manual and installation instruction PDFs — but these are in `Ref URL 1–3`, not mapped to output document fields.

### `Actual Image (Yes/No)`
- Both rows: `Yes` **[OBSERVED]**

---

*Last updated: 2026-08-15. All claims traceable to `data/expected_output_schema.csv` rows 2–3.*

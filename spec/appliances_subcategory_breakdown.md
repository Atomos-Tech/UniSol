# Appliances Sub-Category Breakdown
## Manually Verified Classification of All 84 Rows in `data/appliances_subset.csv`

> **Method**: Every one of the 84 `Part_Desc` values was inspected by eye. Classification is based
> on the product type named in the description text. No regex inference — each row was placed in a
> bucket based on what it literally says. Ambiguous items are flagged below.
>
> **Verified total: 84 rows across 15 sub-categories. No "silent catch-all" Other bucket.**

---

## Summary Table

| Sub-Category | Count |
|:-------------|------:|
| Dishwasher | 10 |
| Gas Dryer | 8 |
| Washer | 8 |
| Electric Dryer | 5 |
| Coffee Maker | 5 |
| Espresso Machine | 5 |
| Microwave | 9 |
| Electric Range | 7 |
| Refrigerator | 10 |
| Toaster / Toaster Oven | 4 |
| Freezer | 3 |
| Beverage Center | 3 |
| Gas Range | 2 |
| Cooktop | 2 |
| Laundry Center | 1 |
| Wall Oven | 1 |
| Range Accessory | 1 |
| **TOTAL** | **84** |

---

## Per-Category Item Lists

### Dishwasher (10)

| # | Part_Desc |
|---|:----------|
| 1 | KDFM404KPS Dishwasher SS |
| 2 | PDSH4816AF Dishwasher SS - Display Only |
| 3 | PDT715SYVFS Ge Dishwasher SS |
| 4 | LDPH5554D LG Dishwasher BSS |
| 5 | WDTS7024RZ Dishwasher SS - Display Only |
| 6 | PDD415PYYFS GE Dishwasher SS |
| 7 | KDTS424SBE Kitchen Aid Dishwasher Bk |
| 8 | KDTS324SPS Kitchen Aid Dishwasher SS |
| 9 | KDPS624SJP Dishwasher Juniper - Display Only |
| 10 | KDTS624SBE Dishwasher BO Display Only |

> "Juniper" and "BO" in items 9–10 appear to be color/finish codes, not model-type qualifiers. Both are explicitly named "Dishwasher."

---

### Electric Dryer (5)

| # | Part_Desc |
|---|:----------|
| 1 | DF7004WE Speed Queen Elect Dryer Wh |
| 2 | DR7004BE SQ Elect Dryer Bk |
| 3 | DV2000WE SQ Elect Dryer Wh |
| 4 | DC5004WE SQ Elect Dryer Wh |
| 5 | DC5004BE SQ Elect Dryer Bk |

> Separated from Gas Dryer because fuel type drives different attribute schemas (no gas supply specs for electric).

---

### Gas Dryer (8)

| # | Part_Desc |
|---|:----------|
| 1 | PTD70GBPTDG GE Gas Dryer DG |
| 2 | PTD70GBSTWS GE Gas Dryer Wh |
| 3 | DR5004WG SQ Gas Dryer Wh |
| 4 | DR7004BG SQ Gas Dryer Bk |
| 5 | DR7004WG SQ Gas Dryer Wh |
| 6 | DV2000WG SQ Gas Dryer Wh |
| 7 | DC5004WG SQ Gas Dryer Wh |
| 8 | DC5004BG SQ Gas Dryer Bk |

---

### Laundry Center (1)

| # | Part_Desc |
|---|:----------|
| 1 | WKE100HWA LG Laundry Center Wh - Display |

> A combo washer-dryer unit. Kept separate from Washer and Dryer — different product type, likely different classpath.

---

### Washer (8)

| # | Part_Desc |
|---|:----------|
| 1 | FF7011WN Speed Queen Washer Wh |
| 2 | PTW705BSTWS GE Washer Wh |
| 3 | MVWP586GW Washer Wh - Display |
| 4 | TV2000WN SQ Elect Washer |
| 5 | TC5003BN SQ Washer Bk |
| 6 | TR7006WN Speed Queen Washer Wh |
| 7 | TR7006BN Speed Queen Washer Bk |
| 8 | TR5006WN Speed Queen Washer Wh |

> Item 4 says "Elect Washer" — this is an electric washer (standard), not a dryer. Kept in Washer.

---

### Beverage Center (3)

| # | Part_Desc |
|---|:----------|
| 1 | XOU2470BCGS Tall Beverage Center SS |
| 2 | XOU24BCGSR Beverage Center SS |
| 3 | XOU24WDZGBR Beverage Center Bk |

---

### Coffee Maker (5)

| # | Part_Desc |
|---|:----------|
| 1 | C7CDAAS3PD3 Café Drip Coffee Maker MB |
| 2 | C7CDAAS4PW3 Café Drip Coffee Maker MW |
| 3 | C7CDABS2RS3 Cafe Coffee Maker |
| 4 | C7CDABS3RD3 Café Coffee Maker MB |
| 5 | C7CDABS4RW3 Café Coffee Maker MW |

> All Café brand (GE Appliances sub-brand). Items 1–2 are explicitly "Drip" type; items 3–5 may include different brew mechanisms — not further split because Part_Desc doesn't specify.

---

### Espresso Machine (5)

| # | Part_Desc |
|---|:----------|
| 1 | C7CEBBS2RS3 Cafe Auto Espresso Machine SS |
| 2 | C7CEBBS4RW3 Café Auto Espresso Machine Wh |
| 3 | C7CESAS2RS3 Café Espresso SS |
| 4 | C7CESAS3RD3 Café Espresso Machine MB |
| 5 | C7CESAS4RW3 Cafe Espresso Wh |

> Items 3 and 5 say only "Espresso" (no "Machine" in desc) but MPN prefix `C7CESAS` and context confirm these are espresso machines. Items 1–2 are "Auto" (automatic) type.

---

### Wall Oven (1)

| # | Part_Desc |
|---|:----------|
| 1 | WOSP30100SS Beko Wall Oven SS |

---

### Microwave (9)

| # | Part_Desc |
|---|:----------|
| 1 | MSER2090S LG Microwave SS |
| 2 | GCST16S1WSS GE Microwave SS |
| 3 | PCWK15C1WSS GE Microwave |
| 4 | SMC2266KS Microwave SS Display Only |
| 5 | SMD2479JS Microwave Drawer SS Display Only |
| 6 | CVM517P3RD1 Cafe Microwave Bk - Display |
| 7 | PMOS1980AF OTR Microwave SS - Display Only |
| 8 | WMMS3330RZ OTR Mocrowave SS - Display Only |
| 9 | KMMF530PBE OTR Microwave BO Display Only |

> **Data quality note on item 8**: "Mocrowave" is a typo in the source `Part_Desc` — clearly a microwave. Flagged but not corrected (preserve raw data integrity; note in output).
> Items 7–9 are OTR (Over-The-Range) microwaves; item 5 is a drawer microwave. These may require separate classpath from countertop microwaves — sub-type distinction exists but cannot be confirmed without a LOV file.

---

### Cooktop (2)

| # | Part_Desc |
|---|:----------|
| 1 | PEP9030DTBB 30" GE Cooktop Bk |
| 2 | CHP90301TBB Café Cooktop Bk |

> Neither specifies fuel type in Part_Desc. `PEP9030DTBB` MPN prefix `PEP` suggests electric (GE Electric Profile); `CHP90301TBB` Café induction cooktop based on brand convention. Fuel type is ambiguous from desc alone.

---

### Electric Range (7)

| # | Part_Desc |
|---|:----------|
| 1 | CES700P3MD1 Cafe 30" Range Bk - Display |
| 2 | PS960YPFS 30" GE Electric Range SS - Display Only |
| 3 | PB900YVFS Elect 30" Range SS |
| 4 | PCFE3080AF 30" Elect Range SS - Display Only |
| 5 | SLER30524SS 30" Elect Range SS |
| 6 | LSEL6333ZE LG 30" Elec Range BS-Display Only |
| 7 | KSES530SBE 30" Elect Range BO Display Only |

> **Item 1 ambiguity**: `CES700P3MD1 Cafe 30" Range Bk` does not say "Electric" or "Gas" in Part_Desc. Classified as Electric Range because: (a) the Café brand `CES` prefix convention is electric slide-in, and (b) it is the only range without a "Gas" qualifier. If this is wrong, it would move to Gas Range.

---

### Gas Range (2)

| # | Part_Desc |
|---|:----------|
| 1 | GCFG3661AF 36" Frigidaire Gas Range SS |
| 2 | WSGS7530RZ 30" Gas Range SS - Display Only |

---

### Toaster / Toaster Oven (4)

| # | Part_Desc |
|---|:----------|
| 1 | C9TMA2S3PD3 Café Toaster MB |
| 2 | C9TMA2S4PW3 Café Toaster MW |
| 3 | C90AAAS2RS3 Cafe Toast Oven SS |
| 4 | C9TMA2S2PS3 Cafe Toaster SS |

> Items 1, 2, 4 are toasters; item 3 is a toaster oven ("Toast Oven"). Grouped together as a single sub-category since the distinction may not matter for classpath assignment — confirm with LOV when available.

---

### Refrigerator (10)

| # | Part_Desc |
|---|:----------|
| 1 | GDE21EMKES GE 21CF Fridge SL Display Only |
| 2 | GNE27JYMFS GE Fridge SS |
| 3 | CVE28DP3ND1 Cafe Fridge Bk |
| 4 | GNE25JMKES GE Fridge Slate - Display |
| 5 | PRFS2883AF 36" Fridge SS - Display Only |
| 6 | PAD28BYTFS GE Fridge SS |
| 7 | PGE29BYTFS GE Fridge SS |
| 8 | ERFD19CGCS Element Fridge SS |
| 9 | LT18S2100W LG Fridge Wh |
| 10 | LT18S2100S 18CF LG Fridge SS |

> **Root cause of previous mis-classification**: the keyword scan used `refrig` (matching "refrigerator") — but ALL 10 descriptions use "Fridge," not "Refrigerator." Zero rows contained "refrig," so all 10 fell into "Other/Unknown."

---

### Freezer (3)

| # | Part_Desc |
|---|:----------|
| 1 | FCM16SLWW 16CF GE Freezer Chest MH |
| 2 | EUF17CDBW Element 17CF Freezer - Upright |
| 3 | EUF21CDBW Element 21CF Freezer - Upright |

> Two sub-types: Chest (item 1) and Upright (items 2–3). May have different classpaths.

---

### Range Accessory (1)

| # | Part_Desc |
|---|:----------|
| 1 | JXGRILL1 GE Range Grill |

> This is an **accessory** (a grill attachment for a GE range), not a standalone appliance. It should not receive the same classpath as a Range. It is the only item in this dataset that is clearly an add-on accessory rather than a standalone product. No comparable ground-truth row exists.

---

## Ambiguous Items — Classification Notes

| Part_Desc | Classification Chosen | Ambiguity / Rationale |
|:----------|:----------------------|:----------------------|
| `CES700P3MD1 Cafe 30" Range Bk - Display` | Electric Range | No fuel type in desc; Café `CES` prefix = electric slide-in by convention. **Could be wrong.** |
| `C7CESAS2RS3 Café Espresso SS` | Espresso Machine | Desc omits "Machine" — classified by MPN prefix family `C7CESAS` matching other espresso MPNs. |
| `C7CESAS4RW3 Cafe Espresso Wh` | Espresso Machine | Same as above. |
| `PEP9030DTBB 30" GE Cooktop Bk` | Cooktop | Fuel type unknown from desc; classified generically as Cooktop. |
| `CHP90301TBB Café Cooktop Bk` | Cooktop | Same — likely induction but not stated. |
| `WMMS3330RZ OTR Mocrowave SS - Display Only` | Microwave | Typo "Mocrowave" in source data — confirmed microwave by context. |
| `JXGRILL1 GE Range Grill` | Range Accessory | Not a standalone appliance — only accessory in dataset. |
| `SMD2479JS Microwave Drawer SS Display Only` | Microwave | Drawer-type microwave, not countertop/OTR — may have a distinct classpath. |

---

*Created: 2026-08-15 — auditable against `data/appliances_subset.csv`. Update if new rows are added.*

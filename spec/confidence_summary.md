# Confidence Scoring Report — Prompt 7

> Confidence signals aggregated from all prior pipeline steps:
> brand resolution (Prompt 2), manufacturer enrichment (Prompt 4),
> description generation (Prompt 5), UOM normalization (Prompt 6),
> and taxonomy schema confidence (Prompt 3).
>
> **High** = best achievable given our constraints (not perfect — all rows
> share the universal MANUFACTURER_NAME gap).
> **Medium** = real data available but at least one reliability concern.
> **Low** = insufficient data; output should not be used without manual review.

---

## 1. Distribution

| Level | Count | % |
|:------|------:|--:|
| High | 5 | 6% |
| Medium | 59 | 70% |
| Low | 20 | 24% |
| **Total** | **84** | **100%** |

---

## 2. High-Confidence Rows (5)

These rows have: explicit brand resolution, `FOUND` enrichment, verified
dishwasher attribute schema (the only schema verified against ground truth),
no data quality flags, and INVOICE_DESC ≥ 15 chars.

| MPN | Brand | Sub-Category |
|:----|:------|:-------------|
| `PDT715SYVFS` | GE | Dishwasher |
| `LDPH5554D` | LG | Dishwasher |
| `PDD415PYYFS` | GE | Dishwasher |
| `KDTS424SBE` | KitchenAid | Dishwasher |
| `KDTS324SPS` | KitchenAid | Dishwasher |

> **Note**: All High rows still carry the universal pipeline gap:
> `MANUFACTURER_NAME = NEEDS_EXTERNAL_LOOKUP`. This is not a per-row defect;
> it is a structural limitation affecting all 84 rows equally. It is documented
> as a reason in the CSV but does not prevent a row from scoring High.

---

## 3. Medium-Confidence Rows (59)

Real manufacturer data was found but at least one reliability concern applies.

**Inferred schema only** (50 rows):
`DF7004WE`, `DR7004BE`, `DV2000WE`, `DC5004WE`, `DC5004BE`, `WKE100HWA`, `FF7011WN`, `PTD70GBPTDG`, `PTD70GBSTWS`, `DR7004BG`, `DR7004WG`, `DC5004WG`, `DC5004BG`, `PTW705BSTWS`, `C7CDAAS3PD3`, `C7CDAAS4PW3`, `C7CDABS2RS3`, `C7CDABS3RD3`, `C7CDABS4RW3`, `C7CEBBS2RS3`, `C7CEBBS4RW3`, `C7CESAS2RS3`, `C7CESAS3RD3`, `C7CESAS4RW3`, `MSER2090S`, `GCST16S1WSS`, `PCWK15C1WSS`, `PEP9030DTBB`, `CES700P3MD1`, `PS960YPFS`, `LSEL6333ZE`, `GCFG3661AF`, `CHP90301TBB`, `CVM517P3RD1`, `JXGRILL1`, `C9TMA2S3PD3`, `C9TMA2S4PW3`, `C90AAAS2RS3`, `C9TMA2SP2PS3`, `GDE21EMKES`, `FCM16SLWW`, `GNE27JYMFS`, `GNE25JMKES`, `PAD28BYTFS`, `PGE29BYTFS`, `ERFD19CGCS`, `LT18S2100W`, `LT18S2100SS`, `EUF17CDBW`, `EUF21CDBW`

**Inferred schema + short INVOICE** (8 rows):
`DR5004WG`, `DV2000WG`, `TV2000WN`, `TC5003BN`, `TR7006WN`, `TR7006BN`, `TR5006WN`, `CVE28DP3ND1`

**Inferred brand + inferred schema** (1 rows):
`KDTS624SBE`


---

## 4. Low-Confidence Rows — Needs Human Review Worklist (20)

These rows should **not** be used in production output without manual review.

| MPN | Brand | Sub-Category |
|:----|:------|:-------------|
| `KDFM404KPS` | UNRESOLVED | Dishwasher |
| | | ↳ Brand could not be resolved from input data alone — no brand token in Part_Desc and no branded prefix sibling found. |
| | | ↳ Enrichment skipped (SKIPPED_UNRESOLVED_BRAND) — all attribute fields are empty |
| | | ↳ descriptions contain only product type and MPN. |
| `PDSH4816AF` | UNRESOLVED | Dishwasher |
| | | ↳ Brand could not be resolved from input data alone — no brand token in Part_Desc and no branded prefix sibling found. |
| | | ↳ Enrichment skipped (SKIPPED_UNRESOLVED_BRAND) — all attribute fields are empty |
| | | ↳ descriptions contain only product type and MPN. |
| `WDTS7024RZ` | UNRESOLVED | Dishwasher |
| | | ↳ Brand could not be resolved from input data alone — no brand token in Part_Desc and no branded prefix sibling found. |
| | | ↳ Enrichment skipped (SKIPPED_UNRESOLVED_BRAND) — all attribute fields are empty |
| | | ↳ descriptions contain only product type and MPN. |
| `KDPS624SJP` | UNRESOLVED | Dishwasher |
| | | ↳ Brand could not be resolved from input data alone — no brand token in Part_Desc and no branded prefix sibling found. |
| | | ↳ Enrichment skipped (SKIPPED_UNRESOLVED_BRAND) — all attribute fields are empty |
| | | ↳ descriptions contain only product type and MPN. |
| `MVWP586GW` | UNRESOLVED | Washer |
| | | ↳ Brand could not be resolved from input data alone — no brand token in Part_Desc and no branded prefix sibling found. |
| | | ↳ Enrichment skipped (SKIPPED_UNRESOLVED_BRAND) — all attribute fields are empty |
| | | ↳ descriptions contain only product type and MPN. |
| `XOU2470BCGS` | UNRESOLVED | Beverage Center |
| | | ↳ Brand could not be resolved from input data alone — no brand token in Part_Desc and no branded prefix sibling found. |
| | | ↳ Enrichment skipped (SKIPPED_UNRESOLVED_BRAND) — all attribute fields are empty |
| | | ↳ descriptions contain only product type and MPN. |
| `XOU24BCGSR` | UNRESOLVED | Beverage Center |
| | | ↳ Brand could not be resolved from input data alone — no brand token in Part_Desc and no branded prefix sibling found. |
| | | ↳ Enrichment skipped (SKIPPED_UNRESOLVED_BRAND) — all attribute fields are empty |
| | | ↳ descriptions contain only product type and MPN. |
| `XOU24WDZGBR` | UNRESOLVED | Beverage Center |
| | | ↳ Brand could not be resolved from input data alone — no brand token in Part_Desc and no branded prefix sibling found. |
| | | ↳ Enrichment skipped (SKIPPED_UNRESOLVED_BRAND) — all attribute fields are empty |
| | | ↳ descriptions contain only product type and MPN. |
| `WOSP30100SS` | Beko | Wall Oven |
| | | ↳ Data quality flag: Classified as Wall Oven in taxonomy but manufacturer calls it Speed Oven. Product may be misclassified — needs manual taxonomy review. |
| `SMC2266KS` | UNRESOLVED | Microwave |
| | | ↳ Brand could not be resolved from input data alone — no brand token in Part_Desc and no branded prefix sibling found. |
| | | ↳ Enrichment skipped (SKIPPED_UNRESOLVED_BRAND) — all attribute fields are empty |
| | | ↳ descriptions contain only product type and MPN. |
| `SMD2479JS` | UNRESOLVED | Microwave |
| | | ↳ Brand could not be resolved from input data alone — no brand token in Part_Desc and no branded prefix sibling found. |
| | | ↳ Enrichment skipped (SKIPPED_UNRESOLVED_BRAND) — all attribute fields are empty |
| | | ↳ descriptions contain only product type and MPN. |
| `PB900YVFS` | UNRESOLVED | Electric Range |
| | | ↳ Brand could not be resolved from input data alone — no brand token in Part_Desc and no branded prefix sibling found. |
| | | ↳ Enrichment skipped (SKIPPED_UNRESOLVED_BRAND) — all attribute fields are empty |
| | | ↳ descriptions contain only product type and MPN. |
| `PCFE3080AF` | UNRESOLVED | Electric Range |
| | | ↳ Brand could not be resolved from input data alone — no brand token in Part_Desc and no branded prefix sibling found. |
| | | ↳ Enrichment skipped (SKIPPED_UNRESOLVED_BRAND) — all attribute fields are empty |
| | | ↳ descriptions contain only product type and MPN. |
| `SLER30524SS` | UNRESOLVED | Electric Range |
| | | ↳ Brand could not be resolved from input data alone — no brand token in Part_Desc and no branded prefix sibling found. |
| | | ↳ Enrichment skipped (SKIPPED_UNRESOLVED_BRAND) — all attribute fields are empty |
| | | ↳ descriptions contain only product type and MPN. |
| `KSES530SBE` | UNRESOLVED | Electric Range |
| | | ↳ Brand could not be resolved from input data alone — no brand token in Part_Desc and no branded prefix sibling found. |
| | | ↳ Enrichment skipped (SKIPPED_UNRESOLVED_BRAND) — all attribute fields are empty |
| | | ↳ descriptions contain only product type and MPN. |
| `WSGS7530RZ` | UNRESOLVED | Gas Range |
| | | ↳ Brand could not be resolved from input data alone — no brand token in Part_Desc and no branded prefix sibling found. |
| | | ↳ Enrichment skipped (SKIPPED_UNRESOLVED_BRAND) — all attribute fields are empty |
| | | ↳ descriptions contain only product type and MPN. |
| `PMOS1980AF` | UNRESOLVED | Microwave |
| | | ↳ Brand could not be resolved from input data alone — no brand token in Part_Desc and no branded prefix sibling found. |
| | | ↳ Enrichment skipped (SKIPPED_UNRESOLVED_BRAND) — all attribute fields are empty |
| | | ↳ descriptions contain only product type and MPN. |
| `WMMS3330RZ` | UNRESOLVED | Microwave |
| | | ↳ Brand could not be resolved from input data alone — no brand token in Part_Desc and no branded prefix sibling found. |
| | | ↳ Enrichment skipped (SKIPPED_UNRESOLVED_BRAND) — all attribute fields are empty |
| | | ↳ descriptions contain only product type and MPN. |
| `KMMF530PBE` | UNRESOLVED | Microwave |
| | | ↳ Brand could not be resolved from input data alone — no brand token in Part_Desc and no branded prefix sibling found. |
| | | ↳ Enrichment skipped (SKIPPED_UNRESOLVED_BRAND) — all attribute fields are empty |
| | | ↳ descriptions contain only product type and MPN. |
| `PRFS2883AF` | UNRESOLVED | Refrigerator |
| | | ↳ Brand could not be resolved from input data alone — no brand token in Part_Desc and no branded prefix sibling found. |
| | | ↳ Enrichment skipped (SKIPPED_UNRESOLVED_BRAND) — all attribute fields are empty |
| | | ↳ descriptions contain only product type and MPN. |

---

## 5. Reason Frequency Analysis

| Reason | Count |
|:-------|------:|
| Other | 83 |
| MANUFACTURER_NAME not resolved | 64 |
| Inferred attribute schema | 58 |
| Brand unresolved | 19 |
| No enrichment data | 19 |
| INVOICE_DESC short (sparse enrichment) | 8 |
| Brand inferred from prefix sibling | 1 |
| Data quality / misclassification flag | 1 |


---

## 6. Scoring Logic Summary

```
LOW   ← brand_source == UNRESOLVED
      ← enrichment_status == NOT_FOUND
      ← enrichment_status == SKIPPED_UNRESOLVED_BRAND
      ← data_quality_flag non-empty (taxonomy / misclassification anomaly)

MEDIUM ← schema_confidence == 'inferred'  (all non-dishwasher categories)
       ← brand_source == 'inferred_from_prefix_sibling'
       ← INVOICE_DESC < 15 chars  (key attributes missing from enrichment)
       ← MPN in uom_unmapped.log  (non-standard dimension or UOM value)
       ← MANUFACTURER_NAME == 'NEEDS_EXTERNAL_LOOKUP'  (universal gap)

HIGH  ← None of the above apply
```

---

*Generated: 2026-08-16. Source: `src/confidence_score.py`.*

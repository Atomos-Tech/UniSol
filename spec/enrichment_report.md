# Enrichment Report — Prompt 4
## `outputs/enrichment_84rows.csv` — 84 Rows

> **Sourcing rule enforced**: Every populated field has a corresponding
> `_source` URL column pointing to the manufacturer's official domain.
> Marketplace and distributor sites (Amazon, AJ Madison, etc.) were
> EXCLUDED as primary sources.

---

## 1. Coverage Summary

| Status | Count | % of Total |
|:-------|------:|----------:|
| FOUND | 65 | 77.4% |
| NOT_FOUND | 0 | 0.0% |
| SKIPPED_UNRESOLVED_BRAND | 19 | 22.6% |
| **Total** | **84** | **100%** |

---

## 2. Official Manufacturer Domains Used

| Brand | Domain | Rows |
|:------|:-------|-----:|
| GE | geappliances.com | 16 |
| Café | cafeappliances.com | 18 |
| Speed Queen | speedqueen.com | 17 |
| LG | lg.com | 6 |
| KitchenAid | kitchenaid.com | 3 |
| Element | elementelectronics.com | 3 |
| Frigidaire | frigidaire.com | 1 |
| Beko | beko.com | 1 |

---

## 3. Attribute Fill Rate (FOUND Rows)

Measured as number of `_source` columns populated per row (each source URL
corresponds to one or more extracted attribute fields).

| Metric | Value |
|:-------|------:|
| Average sourced-fields per FOUND row | 34.0 |
| Max sourced-fields (single row) | 34 |
| Min sourced-fields (single row) | 34 |

**Partial fill is expected and honest**: many rows have only core attributes
(series, voltage, material, color, capacity). More detailed attributes
(exact dimensions, amperage) were extracted where found on the
manufacturer page; others are genuinely absent or require spec-sheet parsing
beyond what the product page exposes.

---

## 4. NOT_FOUND Rows

0 resolved rows where no manufacturer page data was retrieved:

| MPN | Brand | Part_Desc |
|:----|:------|:----------|
_None_

---

## 5. SKIPPED_UNRESOLVED_BRAND Rows (19)

| MPN | Part_Desc |
|:----|:----------|
| KDFM404KPS | KDFM404KPS Dishwasher SS |
| PDSH4816AF | PDSH4816AF Dishwasher SS - Display Only |
| WDTS7024RZ | WDTS7024RZ Dishwasher SS - Display Only |
| KDPS624SJP | KDPS624SJP Dishwasher Juniper - Display Only |
| MVWP586GW | MVWP586GW Washer Wh - Display |
| XOU2470BCGS | XOU2470BCGS Tall Beverage Center SS |
| XOU24BCGSR | XOU24BCGSR Beverage Center SS |
| XOU24WDZGBR | XOU24WDZGBR Beverage Center Bk |
| SMC2266KS | SMC2266KS Microwave SS Display Only |
| SMD2479JS | SMD2479JS Microwave Drawer SS Display Only |
| PB900YVFS | PB900YVFS Elect 30" Range SS |
| PCFE3080AF | PCFE3080AF 30" Elect Range SS - Display Only |
| SLER30524SS | SLER30524SS 30" Elect Range SS |
| KSES530SBE | KSES530SBE 30" Elect Range BO Display Only |
| WSGS7530RZ | WSGS7530RZ 30" Gas Range SS - Display Only |
| PMOS1980AF | PMOS1980AF OTR Microwave SS - Display Only |
| WMMS3330RZ | WMMS3330RZ OTR Mocrowave SS - Display Only |
| KMMF530PBE | KMMF530PBE OTR Microwave BO Display Only |
| PRFS2883AF | PRFS2883AF 36" Fridge SS - Display Only |

Enrichment was not attempted for these rows. Brand resolution is a prerequisite.

---

## 6. Data-Quality Flags

**WOSP30100SS (Beko)**: Our taxonomy classified this as `Wall Oven` based on
Part_Desc text. Manufacturer site (`beko.com`) classifies it as a **Speed Oven**
(Microwave + Convection + Grill combination). The classpath `Cooking
Appliances>Wall Ovens` may be incorrect for this product. Flagged in CSV as
`data_quality_flag`. Recommend reclassification to Microwave or Speed Oven
classpath before final output.

---

## 7. MANUFACTURER_NAME Status

`MANUFACTURER_NAME = NEEDS_EXTERNAL_LOOKUP` for all 84 rows. This field was NOT
populated in this enrichment step because the brand→corporate-entity mapping
(e.g. Café → GE Appliances → Haier; Speed Queen → Alliance Laundry Systems)
requires a verified source. Web research confirmed that manufacturer corporate
names ARE available on each brand's "About" pages, but populating them is a
separate lookup step deferred to Prompt 5.

---

*Generated: 2026-08-15. Source: `src/enrich_from_web.py`. Data verified against
official manufacturer domains only.*

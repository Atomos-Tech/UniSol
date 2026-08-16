# Brand Resolution Report
## `data/appliances_subset.csv` — 84 Rows

> **Method**: Brand resolution uses ONLY evidence present inside the 84-row
> `appliances_subset.csv`. No external brand/manufacturer master list was
> consulted. No MPN-prefix conventions from outside knowledge were assumed.
>
> `MANUFACTURER_NAME` is set to `NEEDS_EXTERNAL_LOOKUP` for every row.
> See §4 for rationale.

---

## 1. Summary Counts

| Resolution Method | Count |
|:------------------|------:|
| Explicit brand text in Part_Desc | 64 |
| Inferred from prefix-family sibling | 1 |
| UNRESOLVED | 19 |
| **Total** | **84** |

---

## 2. Brands Resolved via Explicit Text

Brands derived purely from tokens found in Part_Desc values:

  - **Beko** (1 rows with explicit text)
  - **Café** (18 rows with explicit text)
  - **Element** (3 rows with explicit text)
  - **Frigidaire** (1 rows with explicit text)
  - **GE** (16 rows with explicit text)
  - **KitchenAid** (2 rows with explicit text)
  - **LG** (6 rows with explicit text)
  - **Speed Queen** (17 rows with explicit text)

**All brand tokens were derived by scanning the 84 Part_Desc values for
recognisable proper-noun tokens preceding product-type words. No external list
was used. The full regex pattern set is in `src/resolve_brands.py`.**

Brands observed in explicit text:
`GE`, `LG`, `KitchenAid`, `Speed Queen` (also as "SQ"), `Café/Cafe`, `Beko`,
`Element`, `Frigidaire`.

`Whirlpool` was searched for but does **not** appear in any of the 84
Part_Desc strings. The Whirlpool product (`WDTS7024RZ`) in the ground-truth
output schema has no sibling in this 84-row set with an explicit brand token.

---

## 3. Prefix-Family → Brand Map

Rows were grouped by the leading alphabetic run of `Mfg_Part_Num`
(e.g. `KDTS424SBE` → prefix `KDTS`). If any row in a prefix family had an
explicit brand, that brand was propagated to siblings (tagged
`inferred_from_prefix_sibling`).

| Prefix Family | Resolved Brand | Total Rows in Family | Breakdown |
|:--------------|:---------------|---------------------:|:----------|
| `C` | Café | 14 | 14 explicit / 0 inferred |
| `CES` | Café | 1 | 1 explicit / 0 inferred |
| `CHP` | Café | 1 | 1 explicit / 0 inferred |
| `CVE` | Café | 1 | 1 explicit / 0 inferred |
| `CVM` | Café | 1 | 1 explicit / 0 inferred |
| `DC` | Speed Queen | 4 | 4 explicit / 0 inferred |
| `DF` | Speed Queen | 1 | 1 explicit / 0 inferred |
| `DR` | Speed Queen | 4 | 4 explicit / 0 inferred |
| `DV` | Speed Queen | 2 | 2 explicit / 0 inferred |
| `ERFD` | Element | 1 | 1 explicit / 0 inferred |
| `EUF` | Element | 2 | 2 explicit / 0 inferred |
| `FCM` | GE | 1 | 1 explicit / 0 inferred |
| `FF` | Speed Queen | 1 | 1 explicit / 0 inferred |
| `GCFG` | Frigidaire | 1 | 1 explicit / 0 inferred |
| `GCST` | GE | 1 | 1 explicit / 0 inferred |
| `GDE` | GE | 1 | 1 explicit / 0 inferred |
| `GNE` | GE | 2 | 2 explicit / 0 inferred |
| `JXGRILL` | GE | 1 | 1 explicit / 0 inferred |
| `KDTS` | KitchenAid | 3 | 2 explicit / 1 inferred |
| `LDPH` | LG | 1 | 1 explicit / 0 inferred |
| `LSEL` | LG | 1 | 1 explicit / 0 inferred |
| `LT` | LG | 2 | 2 explicit / 0 inferred |
| `MSER` | LG | 1 | 1 explicit / 0 inferred |
| `PAD` | GE | 1 | 1 explicit / 0 inferred |
| `PCWK` | GE | 1 | 1 explicit / 0 inferred |
| `PDD` | GE | 1 | 1 explicit / 0 inferred |
| `PDT` | GE | 1 | 1 explicit / 0 inferred |
| `PEP` | GE | 1 | 1 explicit / 0 inferred |
| `PGE` | GE | 1 | 1 explicit / 0 inferred |
| `PS` | GE | 1 | 1 explicit / 0 inferred |
| `PTD` | GE | 2 | 2 explicit / 0 inferred |
| `PTW` | GE | 1 | 1 explicit / 0 inferred |
| `TC` | Speed Queen | 1 | 1 explicit / 0 inferred |
| `TR` | Speed Queen | 3 | 3 explicit / 0 inferred |
| `TV` | Speed Queen | 1 | 1 explicit / 0 inferred |
| `WKE` | LG | 1 | 1 explicit / 0 inferred |
| `WOSP` | Beko | 1 | 1 explicit / 0 inferred |


---

## 4. UNRESOLVED Rows

These 19 rows have **no explicit brand token** in Part_Desc AND
**no branded sibling** in the same MPN prefix family within the 84-row set.
They are genuinely unresolvable from internal evidence alone.

| MPN | Prefix Family | Part_Desc |
|:----|:--------------|:----------|
| KDFM404KPS | `KDFM` | KDFM404KPS Dishwasher SS |
| PDSH4816AF | `PDSH` | PDSH4816AF Dishwasher SS - Display Only |
| WDTS7024RZ | `WDTS` | WDTS7024RZ Dishwasher SS - Display Only |
| KDPS624SJP | `KDPS` | KDPS624SJP Dishwasher Juniper - Display Only |
| MVWP586GW | `MVWP` | MVWP586GW Washer Wh - Display |
| XOU2470BCGS | `XOU` | XOU2470BCGS Tall Beverage Center SS |
| XOU24BCGSR | `XOU` | XOU24BCGSR Beverage Center SS |
| XOU24WDZGBR | `XOU` | XOU24WDZGBR Beverage Center Bk |
| SMC2266KS | `SMC` | SMC2266KS Microwave SS Display Only |
| SMD2479JS | `SMD` | SMD2479JS Microwave Drawer SS Display Only |
| PB900YVFS | `PB` | PB900YVFS Elect 30" Range SS |
| PCFE3080AF | `PCFE` | PCFE3080AF 30" Elect Range SS - Display Only |
| SLER30524SS | `SLER` | SLER30524SS 30" Elect Range SS |
| KSES530SBE | `KSES` | KSES530SBE 30" Elect Range BO Display Only |
| WSGS7530RZ | `WSGS` | WSGS7530RZ 30" Gas Range SS - Display Only |
| PMOS1980AF | `PMOS` | PMOS1980AF OTR Microwave SS - Display Only |
| WMMS3330RZ | `WMMS` | WMMS3330RZ OTR Mocrowave SS - Display Only |
| KMMF530PBE | `KMMF` | KMMF530PBE OTR Microwave BO Display Only |
| PRFS2883AF | `PRFS` | PRFS2883AF 36" Fridge SS - Display Only |

---

## 5. Ground-Truth Cross-Check — PDSH4816AF and WDTS7024RZ

Both ground-truth MPNs come back **UNRESOLVED** under this method. This is
**expected and correct, not a bug.**

**Why PDSH4816AF (Frigidaire dishwasher) is UNRESOLVED:**
- The Part_Desc is `PDSH4816AF Dishwasher SS - Display Only` — no brand token.
- MPN prefix family `PDSH` has only this one row in the 84-row set — no sibling
  with an explicit brand.
- The correct brand (`FRIGIDAIRE®`) and manufacturer (`Rheem Manufacturing`) are
  in the expected output schema but are **not derivable from any field in the
  input CSV** without external knowledge.
- This confirms the genuine gap documented in `spec/known_unknowns.md §3`:
  MANUFACTURER_NAME/BRAND_NAME resolution for many SKUs **requires the missing
  Manufacturer/Brand master list or per-product web lookup**.

**Why WDTS7024RZ (Whirlpool dishwasher) is UNRESOLVED:**
- The Part_Desc is `WDTS7024RZ Dishwasher SS - Display Only` — no brand token.
- MPN prefix family `WDTS` contains only this one row in the 84-row set.
- `Whirlpool` does not appear in any of the 84 Part_Desc strings, so no prefix
  sibling can carry the brand either.
- Same gap applies: brand is in the expected output schema but is externally
  sourced, not internally derivable.

**Implication**: For these two rows (our only verified ground truth), our
brand-resolution pipeline correctly flags them as UNRESOLVED rather than
guessing. Any non-UNRESOLVED result for these two MPNs would indicate the
pipeline is over-confidently guessing — which is worse than flagging honestly.

---

## 6. MANUFACTURER_NAME — Deferred for All 84 Rows

`MANUFACTURER_NAME` is set to `NEEDS_EXTERNAL_LOOKUP` for every row in
`brand_resolution_84rows.csv`.

**Rationale:**
- `Part_Manuf` in the input is the **distributor/co-op** ("Appliance Dealers
  Cooperative (APPDE)"), not the OEM. Copying it into `MANUFACTURER_NAME`
  would be incorrect for all 84 rows.
- Resolving `MANUFACTURER_NAME` correctly (e.g. `Frigidaire → Electrolux North
  America`, `Café → GE Appliances → Haier`) requires either:
  1. The missing Manufacturer/Brand master list, OR
  2. Per-brand manufacturer-site verification (planned for Prompt 3 via web
     research).
- We do **not** assert any brand→corporate-parent mapping here because we have
  no verified source for that information within this project's data.
- The `flag_manufacturer_brand_mismatch()` function in `src/resolve_brands.py`
  will raise a `ValueError` at runtime if any downstream code attempts to copy
  `Part_Manuf` into `MANUFACTURER_NAME`, preventing the Rheem/FRIGIDAIRE-style
  anomaly from being silently reproduced.

---

*Generated: 2026-08-15. Source: `src/resolve_brands.py`. Full row-level detail:
`outputs/brand_resolution_84rows.csv`.*

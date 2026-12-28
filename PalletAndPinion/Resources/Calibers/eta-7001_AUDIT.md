# Horological Technical Audit — ETA / Peseux 7001 (`eta-7001`)

**Scope:** Independent public horological reference for **ETA / Peseux 7001** (ultra-thin 10½''' manual-wind caliber, 6 o'clock small seconds, non-hacking, no rotor, no calendar).  
**IP & Legal Notice:** Zero copyrighted manufacturer PDFs, diagrams, logos, or verbatim prose were copied or embedded. All instructions, cautions, bench tips, and troubleshooting notes are original wording written from public horological specifications.

---

## 1. File Counts & Metrics

| Metric | Value |
| :--- | :--- |
| JSON File | `PalletAndPinion/Resources/Calibers/eta-7001.json` |
| Part Entries (`parts.count`) | **75** |
| Total Physical Quantity (`sum(parts.quantity)`) | **94** |
| Screw Entries | **13** |
| Exact Screw Count (`screwCountApprox`) | **19** (18 if variant-dependent `#5462` is omitted) |
| Jewel Entries | **11** |
| Exact Ruby Jewel Count (`specs.jewels`) | **17** (verified exact) |
| Teardown Steps (`steps.count`) | **35** (sequential `order` 1..35; zero `stepNumber` fields) |
| Troubleshooting Entries | **6** |

---

## 2. Core Specifications Verified

| Spec | Value | Note |
| :--- | :--- | :--- |
| Casing Diameter | `23.30 mm (10½''')` | Some casing guides note up to ~23.70 mm depending on flange |
| Movement Height | `2.50 mm` | `3.74 mm` total height over cannon pinion |
| Jewels | `17` | Exact breakdown below |
| Beat Rate | `21,600 vph (3.0 Hz)` | — |
| Power Reserve | `42–45 h` | Public catalog range |
| Lift Angle | `50°` | Modern ETA technical sheet standard (some vintage/alt sheets list `52°`) |
| Stem Tap | `Tap 10 (0.90 mm)` | Winding stem `#401` |
| Hacking / Hand-Winding | `false` / `true` | Manual wind, non-hacking |
| Hand-Fitting (H / M / Small Sec) | `1.30 / 0.80 / 0.17 mm` | Some aftermarket charts list up to `0.20 mm` for small seconds |
| Mainspring (Catalog Range) | `1.00 × 0.12 × 300 mm` | Alt. `0.90 × 0.11 × 300 mm` (`GR2467` / `GR2309` manual fixed-tongue refs) |

---

## 3. Exact 17-Jewel Breakdown

| Group | Type | Qty |
| :--- | :--- | :---: |
| Balance (Cock-side Incabloc) | Cap jewel (1) + Hole jewel (1) | 2 |
| Balance (Dial-side Incabloc) | Cap jewel (1) + Hole jewel (1) | 2 |
| Balance Roller | Impulse jewel (D-shaped ruby pin) | 1 |
| Pallet Fork | Entry & exit pallet stones | 2 |
| Pallet Fork Pivots | Upper & lower hole jewels | 2 |
| Escape Wheel | Upper & lower hole jewels | 2 |
| Fourth Wheel (6h Small Sec) | Upper & lower hole jewels | 2 |
| Third Wheel | Upper & lower hole jewels | 2 |
| Center Wheel | Upper & lower hole jewels | 2 |
| Barrel Arbor | Brass bushings (unjeweled) | 0 |
| **Total** | | **17** |

---

## 4. Screw Layout & Thread Direction Audit

| Screw Location | Ref Code | Qty | Thread Direction / Caution |
| :--- | :--- | :---: | :--- |
| Barrel bridge screws | `5105` | 3 | Right-hand |
| Train wheel bridge screws (single bridge) | `5110` | 2 | Right-hand |
| Balance cock screw | `5121` | 1 | Right-hand |
| Pallet bridge screw | `5125` | 1 | Right-hand (see reconciliation note below) |
| Ratchet wheel screw | `5415` | 1 | Right-hand (CCW to loosen) |
| Crown wheel screw | `5420` | 1 | **LEFT-HAND (CW to loosen)** |
| Crown wheel core screw | `5423` | 1 | **Conflicting public notes — verify gently before torque!** |
| Click screw | `5425` | 1 | Right-hand |
| Setting lever screw (stem release) | `5443` | 1 | Right-hand — loosen **1–1.5 turns ONLY** to release stem |
| Setting lever jumper screws | `5445` | 2 | Right-hand (BOM auditor verified qty 2) |
| Minute work cock screw | `5462` | 1 | Variant-dependent (`#462` listed in some ETA catalogs) |
| Dial foot locking screws (edge-mounted) | unverified P/N | 2 | Loosen ~1–1.5 turns only |
| Casing clamp screws | case-specific | 2 | Snug gently |
| **Total** | | **19** | |

---

## 5. Sub-Agent Audits Run & Corrections Integrated

Two independent `horology_auditor` sub-agents audited this caliber before finalizing:

1. **BOM & Technical Spec Auditor (`282f4d20-b7fb-48b6-830e-1c88e0aabfea`)**
   - Verified 17-jewel exact sum and unjeweled barrel arbor.
   - Verified `#5443` screw-release stem architecture (NOT push-detent).
   - Verified `#5415` right-hand, `#5420` left-hand, and flagged conflicting secondary reports on `#5423`.
   - Corrected **`#5445` setting lever jumper screws to qty 2**.
   - Flagged **`#462` / `#5462` (minute work cock)** as variant-dependent across ETA vs. classic Peseux 7001 catalogs.
   - Confirmed `#425` (click), `#430` (click spring), `#5425` (click screw) are NOT swapped.
2. **Teardown & Rebuild Sequence Auditor (`e73464f8-324f-44e1-afbb-cfa5a2f54868`)**
   - Validated 35-step sequential teardown order from case opening to bare mainplate + both Incabloc shock blocks.
   - Confirmed best practice to reinsert stem and let down mainspring power to 0% **strictly before** removing the balance cock, pallet bridge, or train bridge.
   - Confirmed critical ultra-thin 7001 pitfalls: `#5443` 1–1.5 turn limit, zero prying on 2.50 mm plates/bridges, extended 4th wheel 6 o'clock small-seconds pivot fragility, shellac caveat on pallet fork, and Incabloc cap jewel removal before cleaning.
   - **Reconciliation applied:** Sequence auditor generically mentioned "two pallet bridge screws" in Step 10; ETA 7001 parts sheets & BOM auditor confirm **`#5125` qty 1** as standard (Step 10 instructs using `#5125` and checking if a given variant carries a second screw). Similarly, `#5423` core screw is kept at qty 1 with explicit caution regarding conflicting public thread/count notes.

---

## 6. Transparent List of Unverified / Factory-Only Dimensions (`null`)

To maintain 100% honesty, no factory-only dimensions were guessed or fabricated. The following remain `null` in `eta-7001.json`:
- Case middle, caseback, gasket, crystal, spacer ring, casing clamps/screws (brand/case-specific).
- Dial, dial feet, dial foot locking screw exact P/N & dimensions, dial washer P/N & thickness.
- Exact factory barrel arbor Ø, barrel inner wall thickness, and wheel/pinion tooth counts/diameters.
- Exact screw thread pitches, head diameters, lengths, and torque specifications.
- Exact pressed-in steady pin count and Ø (estimated qty 6, marked `dimensions: null`).
- Exact height-variant codes/dimensions for cannon pinion (`240`/`242`), hour wheel (`250`), minute wheel (`260`).
- Exact Incabloc lyre spring / chaton / jewel hole & cap diameters and endshake tolerances.
- Exact factory P/N for regulator index/stud carrier assembly (variant-dependent across Triovis/Etachron/classic index builds).

---

## 7. Validation Status

Validated via Python script:
- UTF-8 with **zero BOM**
- Valid single JSON object (not an array)
- All Swift `Codable` enum values match schema (`windingType`, `difficulty`, `subAssembly`, `imageName`, `cleaningRule`, `recommendedBasket`, `layer3D.finish`)
- Sequential `order` `1..35` with zero `stepNumber` fields
- Unique IDs across `parts`, `steps`, and `troubleshooting`
- Exact jewel sum `= 17` and `screwCountApprox = 19` matching BOM screw sum

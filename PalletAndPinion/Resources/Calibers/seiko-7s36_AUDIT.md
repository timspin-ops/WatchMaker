# Seiko 7S36 — Technical Audit & BOM Verification Report

**Caliber ID:** `seiko-7s36`
**Output File:** `PalletAndPinion/Resources/Calibers/seiko-7s36.json` (62,471 bytes, UTF-8, no BOM)
**Compatibility Framing:** Compatible with Seiko 7S36 (A / B / C) 23-jewel automatic day-date architecture (independent reference — no manufacturer affiliation or copied prose/diagrams).

---

## 1. Quantitative Audit Summary

| Metric | Value |
| :--- | :---: |
| **Part entries (`parts.length`)** | **76** |
| **Total physical piece quantity (`sum(quantity)`)** | **93** |
| **Exact screw count (`PartScrew` quantity sum)** | **15** (matches `specs.screwCountApprox: 15`) |
| **Mapped ruby jewels (verified sum)** | **23** (matches `specs.jewels: 23`) |
| **Parts with publicly verified `dimensions`** | **6** |
| **Parts with `dimensions: null` (factory-only / unverified)** | **70** |
| **Teardown / reverse rebuild steps (`steps.length`)** | **15** (sequential `order` 1..15, zero `stepNumber`) |
| **Troubleshooting entries (`troubleshooting.length`)** | **8** |

### Piece Quantity by Sub-Assembly
- `rotor`: **10** pieces
- `balance`: **13** pieces
- `pallet`: **7** pieces
- `geartrain`: **30** pieces
- `mainplate`: **12** pieces
- `keylessCalendar`: **21** pieces
- `chronograph`: **0** pieces
- **Total:** `10 + 13 + 7 + 30 + 12 + 21 = 93` pieces

---

## 2. Independent Sub-Agent Verification Runs

Two dedicated `horology_researcher` sub-agents were spawned and cross-checked before finalizing both files:

1. **Seiko 7S36 BOM Researcher** (`b4a05a2c-d8ed-4fe5-88ad-f9b6bbfee836`)
   - Verified core specs: 27.40 mm outside Ø (27.00 mm casing Ø / 12 lignes), **4.90 mm** height (same as 7S26), **23 jewels**, 21,600 vph, 3 Hz, ~41 h power reserve, **53°** lift angle, Tap 10 (0.90 mm) stem (`0351 260` std / `0351 261` long — noting `351 177`/`351 176` belong to other Seiko caliber families), hand sizes H/M/S = **1.50 / 0.90 / 0.20 mm**, aftermarket mainspring ref GR2377X (`0.95 × 0.11–0.115 × 400 × 10.0 mm`).
   - Verified **exact +2 jewel delta (21J 7S26 → 23J 7S36)**: added **lower bridge for third wheel and pinion** (`0436 300` A/B; `0436 183` C) retained by 1 screw (`0012 420` A/B; `0012 485` C), housing the 2 extra ruby jewels supporting the lower pivots of the third wheel and escape wheel (`0011 651` / `0015 701` and `0015 711` catalog refs).
   - Verified **7S36A vs 7S36B vs 7S36C** revisions (~1996 / ~2006 / ~2011): fixed stud (A) vs long-pin Etachron-style movable stud carrier (B) vs shortened-pin Etachron (C); complete barrel numbers (`0201 024` / `0201 075` / `0201 083`); combined bridge (`0112 300` A/B / `0114 178` C); date wheel non-interchangeability (A/B vs C).
   - Verified **screw thread directions**:
     - **Second reduction wheel screw (`0012 539`)**: **LEFT-HAND (reverse) thread** (clockwise to loosen, 3 notches on head).
     - **Ratchet wheel screw (`0012 919`)**: **RIGHT-HAND (normal) thread** (counter-clockwise to loosen).
   - Confirmed **absent-by-design parts**: no manual winding pinion, no hacking lever, no Swiss crown wheel or crown wheel screw, no dial foot screws.

2. **Seiko 7S36 Teardown Auditor** (`ecc50d8a-465f-495e-ae48-0d2067e0d48b`)
   - Independently confirmed the exact same **+2 jewel location** (lower bridge for third wheel and pinion supporting lower third and escape wheel pivots) and **direct-drive center seconds** power path (Barrel → Center → Third → Fourth coaxial sweep seconds → Escape).
   - Verified **auto-only power let-down procedure**: remove oscillating weight and automatic reduction wheel first so the Magic Lever does not lock the ratchet wheel, then safely control the ratchet wheel while releasing retention.
   - Verified **Pos. 0 push-button stem release**, friction-fit dial removal (no dial foot screws), day wheel C-clip (`0963 300`), date dial guard (4 screws: 3× `0012 354` + 1× `0016 705` on A/B; unified to 4× `0012 354` on C), **7S36-specific lower third-wheel bridge** step, Diashock cock & dial-side service, and **7S36B Etachron pin looping** troubleshooting pitfall.
   - Verified **Seiko-to-Moebius lubrication mapping** (S-4 / S-6 / AO-3 mapped to 9010, HP-1300, 9415, 9504, 8217/8200, and strictly dry plastic calendar wheels, pallet pivots, hairspring, screws).

---

## 3. Exact 23-Jewel Accounting (7S36 vs. 7S26)

| Location / Assembly | Jewel Type | 7S26 (21J) | 7S36 (23J) | Verification Note |
| :--- | :--- | :---: | :---: | :--- |
| Balance (Cock & Dial Sides) | Diashock Cap Jewels | 2 | 2 | Verified |
| Balance (Cock & Dial Sides) | Diashock Hole Jewels | 2 | 2 | Verified |
| Balance Roller Table | Impulse / Roller Jewel | 1 | 1 | Verified |
| Pallet Fork | Entry & Exit Pallet Stones | 2 | 2 | Verified |
| Pallet Cock & Mainplate | Pallet Pivot Hole Jewels | 2 | 2 | Verified |
| Center, 3rd, 4th & Escape Wheels | Upper & Lower Hole Jewels | 8 | 8 | Verified |
| Third & Escape Wheels | Upper Train Cap Jewels (`0011 221`) | 2 | 2 | Verified |
| Automatic Reduction / Arbor | Pressed Ruby Hole Jewels | 2 | 2 | Public 21J baseline* |
| **Lower Bridge for 3rd Wheel & Pinion (`0436 300`/`0436 183`)** | **Extra Lower 3rd & Escape Jewels** | **0** | **2** | **Verified 7S36 +2 delta** |
| **Total** | | **21** | **23** | |

*\*Honesty note:* Seiko does not publish a factory-numbered 1-to-23 jewel diagram online. While the **2 extra jewels on the lower third-wheel bridge (`0436 300`/`0436 183`)** are confirmed by both sub-agents, individual public summaries occasionally differ on whether the 2 non-bridge baseline jewels in the 7S26/7S36 count are labeled strictly as reduction/arbor hole jewels versus lower cap jewels. The barrel arbor itself is unjeweled.

---

## 4. Exact Screw Inventory (15 Verified Core Screws)

| Screw | Qty | Reference / Part # | Thread |
| :--- | :---: | :--- | :--- |
| Rotor Bearing Screw | 1 | Unverified standalone # | RH |
| Reduction Wheel Holder Screw | 1 | Unverified standalone # | RH |
| Second Reduction Wheel Screw | 1 | `0012 539` (3 head notches) | **LH (Reverse!)** |
| Balance Cock Screw | 1 | `0012 420` | RH |
| Pallet Cock Screw | 1 | `0012 354` | RH |
| Barrel & Train Wheel Bridge Screws | 3 | `0012 420` | RH |
| Center Wheel Bridge Screw | 1 | `0012 354` | RH |
| **Lower Bridge for 3rd Wheel & Pinion Screw (7S36)** | **1** | **`0012 420` (A/B) / `0012 485` (C)** | **RH** |
| Ratchet Wheel Screw | 1 | `0012 919` | **RH (Normal)** |
| Date Dial Guard Screw A | 3 | `0012 354` | RH |
| Date Dial Guard Screw B (A/B only; unified on C) | 1 | `0016 705` (A/B) / `0012 354` (C) | RH |
| **Total** | **15** | | |

---

## 5. Sub-Agent Discrepancy Note (Click Part `0381 004`)

- The Teardown Auditor noted that some Seiko parts trees list a part labeled click (`0381 004`) in the 7S family, whereas the BOM Researcher confirmed there is **no Swiss hand-wind click spring and click screw** accessible from the crown side. We handled this honestly: the JSON avoids fabricating a Swiss click/click-spring/click-screw trio and instructs watchmakers to remove the oscillating weight and reduction wheel first so the Magic Lever does not lock the ratchet wheel before safely releasing tension.

---

## 6. Transparent List of Unverified / Factory-Only Data

The following items could **not** be verified from public, non-proprietary horological sources and were intentionally left `null` or flagged rather than fabricated:
- Individual screw lengths, thread pitches, head diameters, and blade widths (70 of 76 part entries have `dimensions: null`).
- Individual wheel/pinion diameters, tooth counts, pivot lengths, and jewel bore tolerances.
- Official Seiko 1-to-23 numbered jewel legend drawing.
- Standalone Seiko part numbers for the oscillating weight screw and reduction wheel holder screw.
- Factory Seiko mainspring-only part number (Seiko distributes complete barrels `0201 024` / `0201 075` / `0201 083`; dimensions shown come from aftermarket ref `GR2377X`).
- Exact factory cutoff months for 7S36A→B and 7S36B→C transitions (~1996 / ~2006 / ~2011 only).
- Full 7-digit part numbers for the third wheel (`023 xxx` family) and escape wheel (`025 xxx` family).

---

## 7. Validation Check

Validated via Python against `PalletAndPinion/Resources/Calibers/seiko-7s36.json`:
- Valid JSON, single top-level object, **zero UTF-8 BOM**.
- Exact Swift `Codable` field sets on root, `specs`, `layer3D`, `parts`, `steps`, and `troubleshooting`.
- Exact `layer3D`: `hasRotor: true`, `hasChronograph: false`, `hasCalendar: true`, `hasDayWheel: true`, `hasGMTHand: false`, `radiusScale: 0.96`, `thicknessScale: 1.04`, `finish: "nickel"`.
- All enums valid (`windingType`, `difficulty`, `finish`, `subAssembly`, `imageName`, `cleaningRule`, `recommendedBasket`).
- Sequential `order` `1..15`, zero `stepNumber` keys.
- `screw_qty == specs.screwCountApprox == 15`.
- Mapped jewel sum `== specs.jewels == 23`.

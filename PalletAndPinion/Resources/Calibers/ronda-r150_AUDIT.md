# Ronda R150 (Mecano Series 100) — Technical & BOM Audit Report

**Caliber ID:** `ronda-r150`  
**JSON File:** [ronda-r150.json](file:///c:/Users/timsp/OneDrive/Desktop/WatchMaker/PalletAndPinion/Resources/Calibers/ronda-r150.json)  
**Audit Date:** 2026-12-28  
**Compatibility Framing:** Compatible with Ronda R150 (Mecano Series 100) architecture; shares 25.60 mm casing diameter with ETA 2824-2 / Sellita SW200-1 but is **NOT** a drop-in parts replacement (independent reference).

---

## 1. Exact Counts & Schema Validation
Validated with Python (UTF-8 without BOM, valid JSON, all Swift Codable enum values checked, zero `stepNumber`, non-null `referenceCode` on every part, sequential `order` `1..20`):

| Metric | Value |
| :--- | :--- |
| **Part entries (`parts.count`)** | **85** |
| **Total physical component quantity (`sum(quantity)`)** | **124** |
| **Screws accounted for (`screwCountApprox` / itemized sum)** | **23** *(includes dial-securing screws; exact factory per-bridge count unpublished)* |
| **Teardown / reverse-rebuild steps (`steps.count`)** | **20** (sequential `order` 1..20) |
| **Troubleshooting entries** | **6** |
| **3D Layer Config** | `hasRotor: true`, `hasChronograph: false`, `hasCalendar: true`, `hasDayWheel: false`, `hasGMTHand: false`, `radiusScale: 0.93`, `thicknessScale: 0.88`, `finish: "nickel"` |

### Verified Headline Specifications
- **Dimensions:** 11½‴ — 26.00 mm total Ø, **25.60 mm** casing Ø, **4.40 mm** height (0.20 mm thinner than ETA 2824-2), 1.20 mm movement rest height.
- **Jewels:** **25 jewels**
- **Frequency:** **28,800 vph (4 Hz)**
- **Power Reserve:** **~40 hours** (<30 CW crown turns from empty to full in Position I)
- **Lift Angle:** **51°** (normal horizontal amplitude ~200°–315°)
- **Stem:** Tap 10 (**0.90 mm** thread Ø), 1.20 mm max stem Ø, **1.80 mm** stem height, 0.80 mm travel, **release/reinsert ONLY in Position I** (holder `H R150.1T`).
- **Hands (Hand Fitting Code 1):** Hour **1.50 mm** / Minute **0.90 mm** / Sweep Second **0.25 mm**; permitted press force **< 40 N** (H/M) and **< 30 N** (S) using holder `H R150.1A`.
- **Shock Absorber:** **Incabloc** (NIHS 91-10 compliant), dial-side and cock-side.
- **Regulator:** Index fine-adjustment regulator with adjustable stud carrier (Glucydur balance, Nivaflex mainspring with slipping bridle).
- **Winding:** Bi-directional ball-bearing automatic (NO Magic Lever — uses pawl winding/reversing wheel `3004.257.CO3` + auxiliary reversing wheel `3004.270.CO` + reduction wheels `3400.031.CO` / `3400.032.CO` + ratchet winding wheel `3004.259.TA`).

---

## 2. Independent Sub-Agent Cross-Checks Executed
Two dedicated `horology-researcher` sub-agents ran independently:

1. **Ronda R150 BOM Auditor** (`44c6f40e-8346-40d4-8a61-3a215aa6272a`)
   - Cross-checked `ronda.ch` `TI_R150`, `boley.de`, Caliber Corner, Watch Movements Archive, and Watch Movements EU.
   - **Key catches integrated:**
     - Official Ronda factory part numbers verified and populated directly into `referenceCode` (including `2000.725`, `2010.028`, `2020.214`, `2040.025`, `2050.047.CO4`, `2110.025`, `2120.034.CO`, `2130.237`, `2130.239`, `3000.214.CO`, `3001.074.FI`, `3002.030.FI`, `3004.250.CO`, `3004.255.CO2`, `3004.257.CO3`, `3004.259.TA`, `3004.262.TA`, `3004.265.TA`, `3004.270.CO`, `3004.277.TA`, `3007.093.CO`, `3008.030.TA`, `3011.048.TA`, `3015.101`, `3015.105.CO`, `3016.035`, `3017.066`, `3100.054.CO.1140`, `3112.041.CO`, `3122.079.CO`, `3136.222.CO`, `3238.007.CO3`, `3240.034.CO`, `3301.336.TA`, `3305.393.CO`, `3315.003`, `3400.031.CO`, `3400.032.CO`, `3500.084.CO`, `3500.087`, `3504.245.AA.1.A`, `3507.075.CO`, `3905.086`, `3905.088`, `3905.092`, `3909.081`, and Jules Borel crown wheel screw `5420/150`).
     - Caught that the **train wheel bridge (`2020.214`) partially overlaps the barrel bridge (`2010.028`)** — reflected in step order and bench tips.
     - Confirmed bi-directional winding uses **pawl winding wheel `3004.257.CO3` + auxiliary reversing wheel `3004.270.CO`** (not a Magic Lever).
     - Confirmed **ETA 2824-2 dials and bridges are NOT drop-in compatible** (different dial-foot coordinates, 1.80 mm stem height, 4.40 vs 4.60 mm height).

2. **Ronda R150 Procedure Auditor** (`923e0cca-0c90-4468-b99b-8883869fc2d3`)
   - Cross-checked teardown, reverse-rebuild sequence, lubrication practice, and Ronda-specific cautions.
   - **Key catches integrated:**
     - **Stem release strictly in Position I** using push-piece detent and factory holder `H R150.1T`.
     - **Hand-setting press force limits** (`< 40 N` hour/minute, `< 30 N` second) using holder `H R150.1A`.
     - **Quickset date speed limit:** ≤ 5 days/second (Position II, CCW) and avoid 9:00 PM–3:00 AM danger zone.
     - **Separate hand-cleaning** for both dial-side and cock-side Incabloc shock jewels, balance assembly, hairspring, pallet fork, date ring, dial, and hands.

### Direct Cross-Check Resolution (`ronda.ch` / `boley.de`)
Initial snippet discrepancies between the two sub-agents were resolved directly against `ronda.ch` / `boley.de`:
- `3305.393.CO` = Cannon pinion (*Minutenrohr*)
- `3301.336.TA` = Hour wheel (*Stundenrad*)
- `3011.048.TA` = Ratchet wheel (*Sperrrad*)
- `3015.101` = Yoke, 3 positions (*Wippe*)
- `3905.086` = Click spring (*Sperrkegelfeder*)
- `3004.257.CO3` = Pawl winding / reversing wheel (*Klinkenrad vollständig* / *Umkehrrad*)
- `3004.270.CO` = Auxiliary reversing wheel (*Hilfs-Umkehrrad* / *Umkehrverbindungsrad*)

---

## 3. Transparent List of Unpublished / Unverified Factory Items
No numbers or factory-only part codes were invented. All unknown measurements are set to `dimensions: null` and unknown part refs use `"Unpublished factory ref"` (or explicit series notes):
1. **Exact per-bridge / per-plate screw counts & 4000-series mapping** (`4000.357`–`4000.365` listed generically in public snippets without full hole-by-hole map).
2. **Exact crown wheel & ratchet wheel screw thread directions (LH vs RH)** — open Ronda `TI_R150` text does not explicitly state reverse threads; JSON steps warn watchmakers to test gently with minimal torque before applying force.
3. **Official Ronda R150 lubrication / oiling map** — Ronda restricts B2B oiling charts; Moebius oil types in the JSON reflect standard Swiss 28,800 vph / 4 Hz watchmaking practice (HP-1300, 9010, 9415, 9504, 8200/8217).
4. **Exact 25-jewel per-location breakdown** — factory table is not publicly posted.
5. **Individual factory article numbers** for complete balance wheel, hairspring, balance staff, collet, stud carrier, regulator index, Incabloc chaton/jewel/spring sub-parts, and steady/locating pins.
6. **Mainspring dimensions, arbor diameter, and dial-foot coordinates / clamp style** (eccentric screws vs set screws vs sliding locks).
7. **Exact detent push-piece pin diameter (mm) and depression force (N)** — Ronda publishes `10 / 15 N` only for screwed-crown stem push force.
8. **Rotor fastener configuration ambiguity** — public teardowns report 3 small bearing-plate screws (modeled here as `quantity: 3`), while one secondary summary mentions a central screw; verify physically on the unit.

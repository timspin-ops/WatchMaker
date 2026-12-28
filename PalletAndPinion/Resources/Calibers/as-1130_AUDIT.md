# A. Schild AS 1130 ("Wehrmachtswerk") — Technical Audit Report

**Caliber ID:** `as-1130`  
**File:** `PalletAndPinion/Resources/Calibers/as-1130.json`  
**Architecture:** 13''' vintage Swiss manual-wind, small seconds at 6 o'clock (zero rotor, zero date, zero chronograph).  
**IP / Legal:** Original fresh watchmaker prose only. No copyrighted manufacturer PDFs, diagrams, logos, or text copied. Compatibility framed independently.

---

## 1. Exact Quantitative Summary

| Metric | Value |
|---|---|
| Part entries (`parts.count`) | **71** |
| Sum of `quantity` across all parts | **92** |
| Exact screw count (`PartScrew` total qty) | **16** (14 movement screws + 2 third-party case clamp screws; matches `specs.screwCountApprox: 16`) |
| Exact functional jewel count | **17** (matches `specs.jewels: 17`) |
| Teardown steps (`steps.count`) | **16** (sequential `order: 1..16`, zero `stepNumber` fields) |
| Troubleshooting entries | **6** |
| Entries with `referenceCode: "Unpublished factory ref"` | **30** |
| Entries with `dimensions: null` | **59** |
| UTF-8 BOM | **None** (validated via Python) |

---

## 2. Verified Core Specifications

| Spec | Value | Source Basis |
|---|---|---|
| Ligne / Diameter | `13'''` / **29.40 mm** (publicly quoted 29.00–29.40 mm depending on chamfer/casing edge) | Ranfft / EmmyWatch public archives |
| Height | **3.80 mm** | Public horological archives |
| Jewels | **17** (classic *Wehrmachtswerk* spec; 15j, 16j, and 21j runs also exist) | Public horological archives |
| Beat Rate | **18,000 vph** (`2.5 Hz`) | Public horological archives |
| Power Reserve | **41–45 h** (~41 h nominal) | Public horological archives |
| Lift Angle | **49°** | Ranfft / EmmyWatch public archives |
| Winding Stem | Part **`#401`**, **Tap 7 (1.20 mm thread)** | Public parts catalogs |
| Mainspring | **`GR 5170`**, **`1.75 × 0.135 × 340 mm`** (alt. vintage spec 1.70 × 0.130 × 340–360 mm); barrel OD ≈ **`11.5 mm`** | Public mainspring catalogs |
| Hand Hole Sizes | Hour **`1.50 mm`** / Minute **`0.80 mm`** / Small Seconds (6h) **`0.20 mm`** | Public horological archives |
| `layer3D` | `hasRotor: false`, `hasChronograph: false`, `hasCalendar: false`, `hasDayWheel: false`, `hasGMTHand: false`, `radiusScale: 1.0`, `thicknessScale: 0.78`, `finish: "nickel"` | Assignment spec |

---

## 3. Exact 17-Jewel Breakdown

| Sub-Assembly | Jewel Location | Count |
|---|---|---:|
| Balance | Upper hole jewel (balance cock `#121`) | 1 |
| Balance | Upper cap jewel / endstone (balance cock `#121`) | 1 |
| Balance | Lower hole jewel (mainplate `#100`) | 1 |
| Balance | Lower cap jewel / endstone (mainplate `#100`) | 1 |
| Balance | Impulse (roller) jewel | 1 |
| Pallet | Pallet stones (entrance + exit) | 2 |
| Pallet | Pallet arbor hole jewels (upper cock `#125` + lower plate `#100`) | 2 |
| Train | Escape wheel hole jewels (upper + lower) | 2 |
| Train | Fourth wheel hole jewels (small seconds 6h, upper + lower) | 2 |
| Train | Third wheel hole jewels (upper + lower) | 2 |
| Train | Center wheel hole jewels (upper + lower — 15j → 17j upgrade) | 2 |
| **Total** | | **17** |

---

## 4. Exact 16-Screw Breakdown & Thread Audit

| Screw Location | Ref # | Qty | Thread | Critical Bench Note |
|---|---|---:|---|---|
| Barrel bridge screws | `5105` | 2 | RH | Tighten evenly once bridge sits flat on steady pins |
| Train wheel bridge screws | `5110` | 2 | RH | 2 typical on solid bridge `#110` (some split-bridge runs use 3) |
| Balance cock screw | `5121` | 1 | RH | Verify balance oscillates cleanly before final torque |
| Pallet cock screw | `5125` | 1 | RH | Confirm free fork snap before tightening |
| Ratchet wheel screw | `5415` | 1 | **RH** | **CCW to loosen**; unwind mainspring first! |
| Crown wheel screw | `5420` | 1 | **LH (Reverse)** | **CW to loosen, CCW to tighten!** Turning CCW shears screw head! |
| Click screw | `5425` | 1 | RH | Shoulder screw lets click pivot freely |
| Setting lever screw | `5443` | 1 | **RH** | **1–1.5 turns CCW ONLY at Pos. 0** to release stem `#401` |
| Keyless / jumper / minute-bridge screws | `5445 / 5462` | 2 | RH | Variant-dependent across client revisions |
| Dial foot clamping screws (radial side-entry) | `5750` (Bestfit `5750/282`) | 2 | RH | Loosen 1/2–1 turn only to avoid loss |
| Casing clamp screws | `Unpublished factory ref` | 2 | RH | Third-party case hardware |
| **Total** | | **16** | | **14 movement + 2 case clamps** |

---

## 5. Sub-Agent Independent Cross-Checks

Two independent `horological-auditor` sub-agents were spawned and their findings integrated:

1. **AS 1130 BOM Auditor (`4876b872-d725-45d4-8f91-7584d5190672`)**
   - Verified Ebauches SA dictionary part numbers (`100`, `105`, `110`, `121`, `125`, `180/182`, `195`, `200`, `210`, `220`, `240`, `250/255`, `260`, `401`, `407`, `410`, `415`, `420`, `425`, `430`, `435`, `440`, `443`, `445`, `450`, `462`, `705`, `710`, `721`, `723`, `5105–5750`).
   - Verified exact **17-jewel** distribution (including center wheel 15j → 17j upgrade).
   - Verified **`#5420` crown wheel screw is LEFT-HAND (reverse) thread** and **`#5415` ratchet wheel screw is RIGHT-HAND**.
   - Verified **`#5443` setting lever screw** release rule (**1–1.5 turns CCW only at Pos. 0**).
   - Verified **GR 5170** mainspring (`1.75 × 0.135 × 340 mm`, ≈11.5 mm barrel OD), **Tap 7 / 1.20 mm** stem (`#401`), and hand hole sizes (`1.50 × 0.80 / 0.20 mm`).
   - Verified **Incabloc vs. early unshocked** balance protection variants and **solid one-piece vs. split-bridge / separate escape-cock** train bridge layouts.
   - Reconciled balance cock ref `#121` and pallet cock ref `#125` (correcting generic search snippet confusion that inverted `#125`).

2. **AS 1130 Procedure Auditor (`f30ce96b-0fbb-4da4-a636-9d0f388be738`)**
   - Verified full end-to-end watchmaker teardown order from mainspring power let-down → stem release (`#5443` at Pos. 0) → uncasing → hands (6h small seconds first!) → dial (`#5750` radial screws) → dial washer → motion works → keyless works → ratchet/click → crown wheel (`#5420` LH!) → balance cock + shock settings (both sides) → pallet cock + fork → train bridge(s) → going train wheels → barrel bridge → barrel/mainspring → bare mainplate inspection.
   - Verified lubrication cues (Moebius `8200`, `HP 1300`, `9504`, `9415`, `9010`), cleaning basket assignments, and AS 1130-specific rookie traps (4th wheel long small-seconds pivot, spring launchers, shellac-set pallet stones, solid vs. split-bridge alignment).

---

## 6. Honest Gaps (Unpublished Factory-Only Data)

The following items do **not** have publicly verified factory dimensional drawings and are intentionally kept as `dimensions: null` and/or `referenceCode: "Unpublished factory ref"` (never fabricated):

- Mainplate/bridge internal recess geometries, pivot hole coordinates, and exact steady pin count/diameters (listed conservatively as `quantity: 6` representing typical alignment pins; verify visually per revision).
- Wheel tooth counts, pinion leaf counts, and pivot diameters for center (`#200`), 3rd (`#210`), 4th (`#220`), escape (`#705`), minute (`#260`), hour (`#250/255`), and setting (`#450`) wheels.
- Barrel drum/lid individual wall thicknesses and arbor hook dimensions (only ≈11.5 mm BD and `GR 5170` mainspring dims are verified).
- Individual factory refs and dimensions for pallet stones, hairspring/collet/stud, balance rim, regulator lever/pins, and Incabloc chaton/block sub-series.
- Individual screw thread pitches, head diameters, and shank lengths across `5105–5750`.
- All third-party exterior case hardware (case middle, caseback, gasket, crystal, spacer ring, casing clamps/screws, dial, hands) except publicly verified hand hole sizes (`1.50 × 0.80 / 0.20 mm`) and crown tap (`Tap 7 / 1.20 mm`).

---

## 7. Validation Result

Python schema validation passed with zero errors:
- Single JSON object, zero UTF-8 BOM
- Exact `layer3D` match
- Valid Swift Codable enum values across all 71 parts, 16 steps, and 6 troubleshooting items
- Non-null `referenceCode` on all 71 parts
- Zero `stepNumber` fields; sequential `order: 1..16`
- Exact screw count (`16 == specs.screwCountApprox`)
- Exact jewel count (`17 == specs.jewels`: 8 train + 2 pallet stones + 2 pallet hole + 1 impulse + 2 balance hole + 2 balance cap)

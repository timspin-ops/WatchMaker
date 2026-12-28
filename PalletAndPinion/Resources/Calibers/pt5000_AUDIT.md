# HKPT PT5000 (`pt5000`) — Technical & BOM Audit Report

**Compatibility Note:** Compatible with HKPT PT5000 / ETA 2824-2 drop-in architecture (independent reference).  
**Output JSON:** `PalletAndPinion/Resources/Calibers/pt5000.json` (69,440 bytes, UTF-8, zero BOM)  
**Audit Status:** ✅ Passed schema validation & independent 2-agent cross-check.

---

## 1. Exact Quantitative Summary

| Metric | Value | Notes |
| :--- | :--- | :--- |
| **Total Part Entries** | **91** | Individual physical components grouped only where identical |
| **Sum of `quantity`** | **124** | Includes all grouped screws, jewels, pins, stones, hands & case hardware |
| **Exact Screw Count** | **26** | Matches `specs.screwCountApprox = 26` exactly |
| **Exact Jewel Count** | **25** | Verified sum: 17 base + 8 automatic module = 25 |
| **Service Steps** | **22** | Strictly sequential `order` `1..22` (zero `stepNumber` field) |
| **Troubleshooting Entries** | **7** | Covers PT5000-specific reversing wheel, hand-wind & slot-finish issues |

### Exact 25-Jewel Breakdown
| Location | Jewels | Notes |
| :--- | :--- | :--- |
| Balance impulse roller jewel | 1 | Part of `#721` complete balance |
| Cock-side Novodiac-style shock setting | 2 | 1 hole jewel + 1 cap jewel/endstone |
| Dial-side Novodiac-style shock setting | 2 | 1 hole jewel + 1 cap jewel/endstone |
| Pallet stones (entry & exit) | 2 | Shellac-set ruby stones (`#710`) |
| Pallet staff pivot hole jewels | 2 | Upper & lower |
| Going train hole jewels | 8 | Center (2), third (2), fourth (2), escape (2) |
| Automatic winding module hole jewels | 8 | Bi-directional auto transmission / reversing wheels |
| Mainspring barrel | 0 | Brass/nickel-plated bushing (SW200 adds a 26th jewel here) |
| Rotor ball bearing | 0 | Steel balls, not ruby |
| **TOTAL** | **25** | Exact match |

### Exact 26-Screw Breakdown
| Screw Entry | Ref Code | Qty | Thread |
| :--- | :--- | :--- | :--- |
| Rotor Bearing Retaining Screw | ETA Ref `#1144` | 1 | Standard RH |
| Automatic Module Mounting Screws | ETA Ref `#51134` | 2 | Standard RH |
| Automatic Framework Assembly Screws | Unverified SKU | 3 | Standard RH |
| Balance Cock Retaining Screw | Unverified SKU | 1 | Standard RH |
| Pallet Cock Screws | Unverified SKU | 2 | Standard RH |
| Barrel Bridge Retaining Screw | ETA Ref `#5105` | 1 | Standard RH |
| Ratchet Wheel Screw | ETA Ref `#5415` | 1 | **RIGHT-HAND** (CCW loosen) |
| Crown Wheel Screw | ETA Ref `#5420` | 1 | **LEFT-HAND** (CW loosen!) |
| Click Retaining Screw | Unverified SKU | 1 | Standard RH |
| Train Wheel Bridge Screws | ETA Ref `#5110` | 3 | Standard RH |
| Setting Lever Jumper Screws | Unverified SKU | 2 | Standard RH |
| Date Jumper Maintaining Plate Screw | ETA Ref `#52595` | 1 | Standard RH |
| Date Ring Retaining Plate Micro-Screws | Variant-dependent | 3 | Standard RH |
| Side-Facing Dial Foot Clamp Screws | Eccentric clamp | 2 | Standard RH |
| Movement Casing Clamp Screws | Case-specific | 2 | Standard RH |
| **TOTAL** | | **26** | |

---

## 2. Independent Sub-Agent Verification Runs

Two independent `horological-researcher` sub-agents were spawned and their findings were integrated into `pt5000.json`:

1. **BOM & Specs Auditor (`234cce10-62c1-4dea-9090-e16b38a60eb9`):**
   - Verified public core specs: 25.60 mm Ø (11½‴), 4.60 mm height, 25 jewels, 28,800 vph (4 Hz), ~38 h reserve, 50° lift angle, Tap 10 / 0.90 mm stem, 1.50 / 0.90 / 0.25 mm hands, hacking & hand-winding.
   - Confirmed exact ETA 2824-2 reference mapping for PT5000 architecture: `#5420` LH crown wheel screw vs `#5415` RH ratchet wheel screw, `#9433` balance stop/hacking lever, `#1488` & `#1530` dual reversing wheels (**NO Magic Lever**), `#1481` reduction wheel, `#1482` ratchet driving wheel, `#2595` date jumper maintaining plate (correctly flagged `#2535` as wrong family).
   - Confirmed PT5000 standardizes on **Novodiac-style** shock settings (triangular/trapezoidal clip spring), whereas Incabloc lyre springs appear on ETA Top/COSC grades.
   - Confirmed **side-facing eccentric/gib dial foot clamp screws** recessed into the mainplate perimeter (not top-down NH35 pins).

2. **Teardown Order Auditor (`39404c23-afc6-4658-8f7f-4d497e01ba57`):**
   - Confirmed stem release position: **Pos. 2 (time-setting / hacking in 0/1/2 numbering)** using a **1.0 mm flat-blade screwdriver pressed very lightly** (never tweezers, never Pos. 0) to prevent dropping the setting lever off the yoke.
   - Confirmed real-world teardown sequence: caseback/gasket → Pos. 2 stem release → casing clamps/spacer → hands/dial → hour wheel/dial washer/cannon pinion/minute wheel → date jumper maintaining plate & spring → date ring/driving/corrector/jumper → keyless works & hacking lever tail → rotor → modular auto bridge (2 screws `#51134`) → **let down mainspring power FIRST** → ratchet (RH) & crown (LH) + click → balance cock & balance → BOTH shock absorbers → pallet cock & fork + hacking lever `#9433` → train bridge (3 screws `#5110`) & wheels → barrel bridge (1 screw `#5105`) & barrel/arbor/mainspring/lid → bare mainplate.
   - Confirmed **Epilame + Lubeta V105** rule for dual reversing wheels (no heavy oil or grease!) to prevent pawl seizure and helicopter rotor spinning.
   - Flagged maintaining plate screw nuance: standard `#2595/1` jumper plate uses **1 screw (`#52595`)**, while perimeter date-ring retaining variants use micro-screws (reflected honestly as two separate entries in the BOM).

---

## 3. Practical PT5000 Bench Differences vs. Genuine ETA 2824-2

1. **Reversing Wheels / "Helicopter Rotor":** Dry, gummed, or over-applied factory oil inside `#1488` / `#1530` reversing wheels commonly causes hand-winding torque to bleed backwards and spin the rotor wildly. Clean + Epilame + Lubeta V105 (or replace both reversers).
2. **Hand-Winding Stress & Feel:** High reduction ratio + tighter/rougher clone tolerances make frequent manual winding from dead stop the leading cause of gritty feel and stripped ratchet/reduction wheel teeth. Advise minimal manual jump-starting and wrist-powered automatic winding.
3. **Screw Slot Finish & Keyless Tolerances:** Early PT5000 batches exhibit slightly rougher screw head slots and looser keyless/reversing tolerances; always use tightly dressed flat-blade screwdrivers.
4. **Shock Protection:** Standardized on Novodiac-style clip springs across both cock and dial sides.
5. **Drop-In Interchangeability:** Exterior fitment (25.60 × 4.60 mm, Tap 10 stem, 1.50/0.90/0.25 mm hands, dial feet, rotor mount) is directly compatible with ETA 2824-2; verify micro-tolerances when swapping internal gears across batches.

---

## 4. Transparent List of Unverified / Factory-Only Data (`dimensions: null`)

H.K. Precision Technology (HKPT) does not publish a public standalone factory parts catalog or dimensional drawing sheet for the PT5000. In accordance with strict zero-fabrication rules:
- Internal HKPT factory part-number SKUs are **not published** (ETA 2824-2 architectural reference numbers are provided instead where publicly verified).
- **PT5000 OEM mainspring dimensions** are left as `dimensions: null` (ETA 2824-2 public reference ~1.23–1.25 × 0.125–0.135 × 400–420 mm is noted only as a contextual benchTip).
- Individual screw thread pitches/lengths and exact ETA reference codes for the auto framework screws, balance cock screw, pallet cock screws, click screw, setting lever jumper screws, date ring retaining plate micro-screws, and side-facing dial foot clamp screws are marked **unverified** rather than guessed.
- Exact sub-component part codes for HKPT's Novodiac-style chatons, hole jewels, cap jewels, and spring clips are **unverified**.
- Quantitative factory endshake tolerances and screw torque values are **not publicly published**.
- Case-specific items (front crystal, caseback, gasket, spacer ring, crown, dial, hands) vary by watch brand/case; only verified movement-side hand diameters (`1.50 mm Ø`, `0.90 mm Ø`, `0.25 mm Ø`), stem tap (`Tap 10 (0.90 mm)`), and movement diameter (`25.60 mm Ø`) are populated.

---

## 5. Schema Validation Checklist

- [x] Single JSON object root (not an array)
- [x] Zero UTF-8 BOM, valid JSON syntax
- [x] Valid `windingType` (`"Automatic"`), `difficulty` (`"Intermediate"`), `layer3D.finish` (`"nickel"`)
- [x] Exact required `layer3D`: `hasRotor: true`, `hasChronograph: false`, `hasCalendar: true`, `hasDayWheel: false`, `hasGMTHand: false`, `radiusScale: 0.93`, `thicknessScale: 0.92`, `finish: "nickel"`
- [x] All `subAssembly`, `imageName`, `cleaningRule`, and `recommendedBasket` values match Swift Codable enums
- [x] Unique part IDs (91) and step IDs (22)
- [x] Strictly sequential `order` (`1..22`), zero `stepNumber` fields
- [x] Only assigned files written (`pt5000.json` and `pt5000_AUDIT.md`)

# Omega Cal. 565 — Horological Audit Report

**Caliber ID:** `omega-565`  
**Output Files:**  
- `PalletAndPinion/Resources/Calibers/omega-565.json`  
- `PalletAndPinion/Resources/Calibers/omega-565_AUDIT.md`  
**Compatibility Framing:** Compatible with Omega Cal. 565 (550/560 family) architecture (independent reference). All prose, hints, cautions, and tips are newly authored original text.

---

## 1. Exact Quantitative Summary

| Metric | Value | Verification Status |
|---|---|---|
| **Part entries (`parts.count`)** | **93** | Validated via Python |
| **Total physical component count (`sum(quantity)`)** | **124** | Validated via Python |
| **Modeled screw count (`PartScrew` sum)** | **24** | Matches `specs.screwCountApprox: 24` (note: factory-total screw count across all 1966–1969 sub-variants is unpublished as a single consumer figure) |
| **Total jewels / stones sum** | **24** | Exact 24J mapping (17J base + 7J automatic module) |
| **Teardown/rebuild steps (`steps.count`)** | **20** | Sequential `order: 1..20`, zero `stepNumber` fields |
| **Troubleshooting entries** | **8** | Covers top real-world Cal. 565 failure modes |
| **JSON encoding / BOM** | UTF-8, **no BOM** | Validated via Python |

### Exact 24-Jewel Mapping
| Location | Count |
|---|---|
| Going train ruby hole jewels (upper & lower: center, 3rd, 4th, escape) | 8 |
| Pallet arbor ruby pivot jewels (upper & lower) | 2 |
| Ruby pallet stones (entry & exit) | 2 |
| Cock-side Incabloc hole jewel + cap jewel | 2 |
| Dial-side Incabloc hole jewel + cap jewel (`#1344`) | 2 |
| Roller table ruby impulse jewel (pin) | 1 |
| **Base 17-jewel movement subtotal (cf. Cal. 563 U.S. tariff variant)** | **17** |
| Automatic winding module ruby jewels (pressed-in) | 7 |
| **Total Cal. 565 Jewel Count** | **24** |

> **Honest Gap:** While it is verified that all **7 extra jewels** over the 17-jewel Cal. 563 reside inside the automatic winding and bi-directional reverser module, the exact per-pivot breakdown of those 7 automatic jewels is **not fully published** in free public summaries. Consult the factory *Omega Technical Guide (Cal. 560–565)* for the authoritative individual pivot map.

---

## 2. Independent Sub-Agent Verification Runs

Two dedicated, independent `caliber-researcher` sub-agents were spawned and cross-checked before finalizing the JSON:

1. **`Omega 565 BOM & Specs Auditor`** (`1b1b58c4-d84a-4167-9f78-1763349e8724`)
   - Cross-checked verified public specs: **27.90 mm Ø** (mounting; 28.40 mm overall), **5.05 mm height** (5.00–5.05 mm range cited), **24 jewels**, **19,800 vph / 2.75 Hz**, **~50 h nominal power reserve** (38–50 h documented), **49° lift angle**, **Tap 10 (0.90 mm) stem thread**, non-hacking (`false`), hand-winding (`true`), Incabloc shock protection both sides.
   - Verified publicly known Omega part references: Mainplate `#1000`, Winding Stem `#563-1106` (legacy `#401`), Automatic Mainspring `#550-1208` (`1.05 × 0.11 × 360 mm`, `10.0 mm` barrel), Center Seconds Friction Spring `#1255`, Balance Staff `#550-1321` (Boley `25703`), Lower Balance Cap Jewel `#1344`, Rotor Axle `#1400`, Ratchet Driving Bearing `#1438` + RH Screw `#2138`, Rotor Gib `#1451`, Date Jumper `#1503`, Date Jumper Spring `#1529`, Date Corrector `#1530`, Date Indicator Guard `#1554`, Date Corrector Yoke `#1568`, and variant-dependent Rotor Gib Screw `#2631 / #2360`.
   - Flagged exact architectural corrections incorporated into `omega-565.json` (see Section 3 below).

2. **`Omega 565 Service Sequence Auditor`** (`627299e3-225e-47c8-9e2b-3ca48b992f7c`)
   - Independently verified real-world watchmaker teardown order from caseback/crystal opening → stem release → hands/dial → calendar/pump quick-set → keyless works → modular automatic bridge & rotor → mainspring let-down → balance & both Incabloc settings → pallet fork → friction spring & indirect center seconds pinion → train bridge & wheels → crown wheel (LH) & ratchet wheel (RH) → click/barrel bridge/barrel/mainspring → bare mainplate.
   - Verified reverse rebuild lubrication rules: **Moebius Lubeta V105 immersion** for dual reversing wheels (do NOT hand-oil!), **Moebius 8217** for automatic barrel wall, **Moebius HP-1300** for high-torque pivots/arbor/keyless posts, **Moebius 9010** for fourth/escape pivots and Incabloc cap jewels, **Moebius 9415** on pallet stones only (**pallet arbor pivots DRY**), and **Moebius 9501 / 8300** for keyless/calendar sliding surfaces.
   - Confirmed critical logical invariants: power 100% let down before pallet fork removal; dial removed via tangential outer-rim screws (~1/2 turn); cannon pinion and center seconds pinion removed before center wheel; shellac-set pallet fork and hairspring excluded from ultrasonic baths; underside staking anvil mandatory when pressing the sweep seconds hand.

---

## 3. Critical Architectural Findings Integrated (Catching Common Myths!)

| Item | Common Misconception | Verified Omega Cal. 565 Reality (Both Sub-Agents Agreed) |
|---|---|---|
| **Stem Release** | Setting lever screw (`#443` / `#5443`) backed out X turns | **Integrated push-button / detent pin — NO threaded setting lever screw!** Pressing too deep dislodges the yoke and jams keyless works. |
| **Crown Wheel Screw** | Standard right-hand thread | **LEFT-HAND (reverse) thread!** Turn **CLOCKWISE** to loosen, CCW to tighten. Forcing CCW shears the head. |
| **Ratchet Wheel Screw** | Left-hand thread | **RIGHT-HAND (standard) thread!** Bearing `#1438` secured by RH screw `#2138` (CCW to loosen). |
| **Center Seconds** | Direct-drive fourth wheel at center | **INDIRECT center seconds** driven off the third wheel with a delicate flat leaf **friction spring (`#1255`)**. |
| **Micro-Regulator** | Adjustable stud carrier via boot screw | Two-piece **swan-neck micrometer regulator** with **FIXED stud**; boot screw adjusts regulator pin clearance, not stud centering. |
| **Rotor Retention** | Central bearing screw (like ETA 2824) | **Rotor gib (`#1451`) + gib screw (`#2631`/`#2360`)** locking onto steel **rotor axle (`#1400`)** inside a bronze/brass bushing. |
| **Reversing Wheels Lube** | Hand-oil or run raw dry | Clean gently and **immerse in Moebius Lubeta V105**, blow off excess, and air-dry completely. |

---

## 4. Transparent List of Unpublished / Factory-Only Gaps

No measurements or part numbers were fabricated. The following remain intentionally marked `"Unpublished factory ref"` and/or `dimensions: null`:
1. Individual Omega factory reference numbers for standard bridges, train wheels, screws (other than `#2138` and variant-dependent `#2631`/`#2360`), keyless levers, and pressed-in ruby jewels.
2. Exact factory tolerances, pivot diameters, gear tooth counts, and end-shake figures (in 0.01 mm).
3. Exact per-pivot sub-allocation of the **7 automatic-module jewels**.
4. Authoritative single factory screw count across all 1966–1969 production sub-variants (`24` reflects our exact modeled BOM screw sum).
5. Case-reference-specific components (dial, hands, acrylic crystal, caseback, gasket, crown, spacer ring/case clamps).
6. Final confirmation between `#2631` vs `#2360` for the rotor gib screw depends on the exact movement serial/sub-variant sheet.

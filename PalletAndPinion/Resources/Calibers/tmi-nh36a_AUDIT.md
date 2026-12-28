# TMI NH36A — Horological Technical Audit Report

**Caliber ID:** `tmi-nh36a`  
**Architecture Reference:** Compatible with TMI NH36A / Seiko 4R36A automatic day-date architecture (independent reference; no manufacturer affiliation or copyrighted prose/PDF content included).  
**Primary Output:** [`tmi-nh36a.json`](file:///c:/Users/timsp/OneDrive/Desktop/WatchMaker/PalletAndPinion/Resources/Calibers/tmi-nh36a.json)

---

## 1. Quantitative Summary (Verified by Python Validator)

| Metric | Count |
| :--- | :---: |
| **Part entries (`parts[]`)** | **84** |
| **Total physical piece quantity (`sum(quantity)`)** | **121** |
| **Screw entries (`imageName == "PartScrew"`)** | **11** |
| **Total core movement screws** | **23** |
| **Teardown / reverse-rebuild steps (`order: 1..20`)** | **20** |
| **NH36A-specific troubleshooting entries** | **8** |
| **Total ruby jewels accounted** | **24** |

### Sub-Assembly Breakdown
| Sub-Assembly | Entries | Total Qty |
| :--- | :---: | :---: |
| `rotor` (Oscillating Weight & Magic Lever) | 8 | 9 |
| `balance` (Balance, Hairspring, Hacking & Both Diashock Sets) | 13 | 17 |
| `pallet` (Pallet Fork, Stones & Bridge) | 4 | 6 |
| `geartrain` (Barrel, Going Train, Indirect Seconds & Sliding Crown) | 20 | 22 |
| `mainplate` (Chassis, Pins, 17 Fixed Jewels, Spacer & External Case Parts) | 13 | 32 |
| `keylessCalendar` (Push-Detent Keyless & Full Day-Date Stack) | 26 | 35 |
| **TOTAL** | **84** | **121** |

---

## 2. Core Verified Specifications

| Spec | Value | Status |
| :--- | :--- | :--- |
| Movement Diameter | **27.40 mm** (12‴) | Publicly Verified |
| Casing Diameter (w/ plastic spacer ring) | **29.36 mm** | Publicly Verified |
| Total Height | **5.32 mm** | Publicly Verified |
| Jewels | **24** (synthetic ruby) | Publicly Verified |
| Beat Rate | **21,600 vph** (3 Hz) | Publicly Verified |
| Lift Angle | **53°** | Publicly Verified |
| Power Reserve | **41+ hours** | Publicly Verified |
| Winding Stem | **`351-200`** (`0351200`) — **Tap 10 (0.90 mm)** | Publicly Verified |
| Hand Fitting Sizes | Hour **Ø1.50 mm** · Minute **Ø0.90 mm** · Sweep Seconds **Ø0.20–0.21 mm** | Publicly Verified |
| Winding Type | Automatic (bi-directional Magic Lever) + Hand-Winding + Hacking | Publicly Verified |
| Stem Release | Push-button detent on setting lever (**NO** setting lever screw) | Publicly Verified |
| Dial Retention | Plastic spacer ring w/ side friction/pin slots (**NO** dial foot screws) | Publicly Verified |
| `layer3D.finish` | `"nickel"` (updated from legacy `"rhodium"` to conform to allowed schema enum `"nickel"\|"brass"\|"slate"`) | Schema Verified |

---

## 3. Exact 24-Jewel Distribution Audit

| Location | Jewel Count | JSON Part ID |
| :--- | :---: | :--- |
| Roller / Impulse Jewel | 1 | `tmi-nh36a-roller-impulse` |
| Diashock Hole Jewels (Upper Cock & Lower Dial-Side) | 2 | `tmi-nh36a-diashock-hole-jewel` |
| Diashock Cap Jewels / Endstones (Upper & Lower) | 2 | `tmi-nh36a-diashock-cap-jewel` |
| Pallet Stones (Entry & Exit, shellac-mounted) | 2 | `tmi-nh36a-pallet-stones` |
| Pressed-In Fixed & Diafix Jewels *(pallet pivots 2, escape 3, fourth 1, third 3, center 2, barrel arbor 1, auto winding/reduction 4, manual crown winding 1)* | 17 | `tmi-nh36a-ruby-hole-jewels` |
| **TOTAL** | **24** | **1 + 2 + 2 + 2 + 17 = 24** |

> **Audit Transparency Note:** The **24-jewel total** is officially verified; however, secondary public sources occasionally disagree on minor placements among third, escape, and automatic reduction/Diafix settings relative to the 21-jewel 7S26 baseline. Cross-check against TMI's *Cal. NH3 Series Technical Guide* exploded jewel map for factory-exact positions.

---

## 4. Exact Screw Inventory & Thread Direction Audit

| Part ID | Location | Ref Code | Qty | Thread Direction |
| :--- | :--- | :--- | :---: | :--- |
| `tmi-nh36a-rotor-screw` | Oscillating Weight Center | Integral to Rotor Assy | 1 | **Right-hand** |
| `tmi-nh36a-auto-bridge-screw` | Automatic Winding Bridge (`0191 183`) | `0012 354` | 2 | Right-hand |
| `tmi-nh36a-balance-cock-screw` | Balance Cock | `0012 420` | 1 | Right-hand |
| `tmi-nh36a-pallet-bridge-screw` | Pallet Bridge | `0012 354` *(alt: `0012 485`\*)* | 2 | Right-hand |
| `tmi-nh36a-barrel-train-bridge-screw` | Barrel & Train Wheel Bridge (`0114 183`) | `0012 420` | 3 | Right-hand |
| `tmi-nh36a-ratchet-screw` | Ratchet Wheel (`0285 051`) | `0012 919` | 1 | **Right-hand** |
| `tmi-nh36a-center-wheel-bridge-screw` | Center Wheel Bridge (`0122 302`) | `0012 354` | 1 | Right-hand |
| `tmi-nh36a-yoke-jumper-screw` | Integrated Yoke Spring / Jumper (`0388 177`) | `0012 168` | 2 | Right-hand |
| `tmi-nh36a-hour-wheel-guard-screw` | Hour Wheel Guard (`0376 184`) | `0012 354` | 4 | Right-hand |
| `tmi-nh36a-corrector-guard-screw` | Day-Date Corrector Transmission Guard | `0012 485` | 2 | Right-hand |
| `tmi-nh36a-date-guard-screw` | Date Dial Guard Plate (`0808 183`) | `0012 354` | 4 | Right-hand |
| **NONE** | Setting Lever Screw | N/A (push-button detent) | **0** | — |
| **NONE** | Dial Foot Screws | N/A (plastic spacer ring) | **0** | — |
| **NONE** | Fixed LH Crown Wheel Screw | N/A (sliding crown wheel + `0363 183` spring) | **0** | — |
| **TOTAL** | **11 Screw Entries** | — | **23** | All verified RH |

*\*Cross-reference discrepancy flag:* One independent auditor cited `0012 485` (×2) for the pallet bridge, while the other cited `0012 354` (×2) for the pallet bridge and `0012 485` (×2) for the day-date corrector transmission guard. Visually inspect removed screws during bench teardown before ordering replacements.

---

## 5. Independent Sub-Agent Audits Run & Key Fixes Integrated

Two dedicated independent `nh36a-auditor` sub-agents were spawned and awaited prior to finalizing this caliber:

1. **BOM & Jewel Auditor (`c870203a-0a3a-4004-adf1-76777c23ac73`):**
   - Verified TMI/Seiko 7-digit catalog codes across automatic, barrel/train, escapement, keyless, and day-date calendar assemblies.
   - Caught that the **NH36A/4R36A has NO traditional fixed left-hand crown wheel screw** — it uses a **sliding crown wheel + spring (`0363 183`)** and a **right-hand ratchet wheel screw (`0012 919`)**.
   - Caught that the **yoke spring & setting lever jumper are integrated** into one stamped plate (`0388 177`) held by 2× `0012 168` screws.
   - Caught that standard NH36A uses **hour wheel guard (`0376 184`)** held by **4× `0012 354`** screws and **date dial guard (`0808 183`)** held by **4× `0012 354`** screws (not 2!).
   - Caught legacy `screwCountApprox: 20` in `calibers.json` was low; updated to exact **23**.
   - Refused to fabricate metric `M × L` screw thread dimensions where Seiko/TMI does not publish them publicly.

2. **Teardown & Rebuild Auditor (`e837efe4-b9f7-4534-9de2-25754c729422`):**
   - Confirmed **Position 0 (crown pushed IN)** is required to expose the push-button stem release dimple (NO setting lever screw).
   - Caught critical real-world bench rule: **the mainspring CANNOT be safely unwound until AFTER removing the rotor, automatic winding bridge (`0191 183`), and second reduction wheel (`0514 183`)** because the Magic Lever blocks reverse rotation.
   - Confirmed the **hacking / balance stop lever (`0601 183`) resides on the dial side** inside the keyless works and projects up through the mainplate to brake the balance rim in Position 2.
   - Confirmed **both** Diashock shock settings (upper cock-side + lower dial-side) and detailed stud-support prep prior to lifting the balance cock.
   - Confirmed **Moebius lubrication mapping** (DRY on plastic/POM calendar gears & printed discs, Moebius 9415 on pallet impulse faces, Moebius 9010 on Diashock cap jewels & escape/fast pivots, HP-1300 on arbor/center/3rd/auto pivots, 9504 on keyless/cannon friction, 8200/8217 on slipping mainspring wall).
   - Added 8 authentic NH36A-specific troubleshooting scenarios.

---

## 6. Honestly Unverified / Factory-Only Dimensions & Codes (Set to `null` or Flagged)

In accordance with zero-fabrication rules, none of the following were guessed:
- **Individual screw metric thread sizes & lengths (`M × length`, head Ø, slot width):** Not published in public TMI/Seiko technical summaries. Every screw's `dimensions` field is intentionally set to `null`.
- **Rotor cartridge bearing ball count:** Integral factory-pressed assembly; ball count is not published.
- **Standalone rotor center screw part code:** Seiko supplies it as part of the complete rotor assembly (`0509 xxx` series).
- **Internal barrel drum/lid/arbor/mainspring standalone sub-codes:** Supplied as factory unit `0201 083`.
- **Pallet bridge, day jumper (`0873 xxx` family), intermediate keyless setting wheels, indirect sweep seconds pinion, and sweep seconds friction spring exact standalone 7-digit codes:** Flagged honestly in `referenceCode`.
- **Date jumper revision:** Both `0810 183` and `0810 333` appear across batches.
- **Date ring (`0878 ***`) and bilingual day disc (`0160 ***`) suffixes:** Depend on crown position (3.0 / 3.8 / 4.0) and language/colorway.
- **Proprietary Seiko factory oil formulas (S-4, S-6, AO-3):** Replaced in `oilType` / `rebuildOilCue` with standard watchmaker Moebius equivalents.
- **Case-specific external dimensions** (crystal Ø/thickness, caseback O-ring Ø, gasket dimensions): Set to `null` because they depend entirely on the watch case housing the NH36A.

---

## 7. JSON Validation Verification

Validated with Python (`validate_nh36a.py`):
- **UTF-8 without BOM:** PASS
- **Single top-level JSON object:** PASS
- **All required Codable fields present (zero extra/missing):** PASS
- **Valid Swift enums (`windingType`, `difficulty`, `layer3D.finish`, `subAssembly`, `imageName`, `cleaningRule`, `recommendedBasket`):** PASS
- **Sequential `order: 1..20` with zero `stepNumber` field:** PASS
- **All part, step, and troubleshooting IDs unique:** PASS
- **`specs.screwCountApprox` matches exact summed `PartScrew` quantity (23):** PASS

# Miyota 8215 — Horological Technical Audit Report

**Caliber ID:** `miyota-8215`  
**JSON File:** `PalletAndPinion/Resources/Calibers/miyota-8215.json`  
**Compatibility Framing:** Compatible with Miyota 8215 automatic architecture (independent reference — no manufacturer affiliation, no copyrighted PDFs/diagrams/prose copied).

---

## 1. Audited Inventory Summary

| Metric | Value | Notes |
|---|---:|---|
| **Part Entries (`parts.length`)** | **77** | Every physical movement, calendar, keyless, dial/hand, and casing component accounted for individually or by identical part number |
| **Total Piece Quantity (`sum(quantity)`)** | **87** | Includes grouped identical screws, clamps, and individual sub-components |
| **Core Movement Screws (`specs.screwCountApprox`)** | **22** | Confirmed from public Miyota 8215 parts breakdown |
| **Optional / Case-Dependent Screws** | **4** | `2 × 929-610` dial-fixing side screws + `2 × 924-460` casing clamp screws |
| **Total Screws in `parts` (`PartScrew`)** | **26** | `22` core + `4` optional |
| **Sequential Teardown Steps (`steps.length`)** | **19** | `order: 1..19` strictly sequential; zero `stepNumber` fields |
| **Troubleshooting Entries** | **6** | Covers indirect seconds stutter, unidirectional whir, stem/keyless reset, balance stall, date damage, missing dial washer |
| **JSON Validation** | **PASS** | Valid UTF-8 (no BOM), all Swift `Codable` required keys and enums verified with Python |

---

## 2. Core Specifications Preserved & Verified

| Spec | Audited Value | Status |
|---|---|---|
| Diameter | `26.00 mm` (11½‴) | Publicly verified |
| Height | `5.67 mm` | Publicly verified |
| Jewels | `21` | Publicly verified (see Section 5 caveat) |
| Beat Rate | `21,600 vph` (`3 Hz`) | Publicly verified |
| Power Reserve | `42 h` | Publicly verified |
| Lift Angle | `49°` | Publicly verified |
| Winding Stem | `065-212` — `Tap 10 (0.90 mm)` | Publicly verified |
| Automatic Winding | Unidirectional **CCW** (viewed from back); freewheels **CW** | Publicly verified |
| Hand Winding | **CW** (forward) | Publicly verified |
| Hacking | `false` (classic Miyota 8215 spec) | Preserved from `calibers.json` |
| Hand Sizes | Hour `1.52 mm` (often sold as `1.50 mm`) / Minute `1.00 mm` / Seconds `0.17 mm` | Publicly verified |
| `layer3D` Identity | `hasRotor: true`, `hasChronograph: false`, `hasCalendar: true`, `hasDayWheel: false`, `hasGMTHand: false`, `radiusScale: 0.93`, `thicknessScale: 1.08`, `finish: "brass"` | Preserved verbatim |

---

## 3. Independent Sub-Agent Verification Runs

Two independent `horology_researcher` sub-agents were spawned to audit the caliber before finalizing the JSON:

1. **Miyota 8215 BOM & Specs Auditor** (`410f1efa-b054-41c1-a2ce-dce4d560ad67`)
   - Cross-checked public Miyota parts references, core dimensions, hand hole diameters, screw part numbers/quantities, and 21-jewel mapping.
   - Confirmed the official part numbers for key components (`119-A76`, `925-490`, `141-190`, `088-120`, `710-159`, `039-102`, `920-010`, `708-095`, `035-560`, `701-263`, `711-074`, `001-870`, `059-560`, `058-360`, `060-390`, `903-700`, `012-116`, `017-760`, `023-940`, `032-106`, `025-670`, `903-690`, `065-212`, `064-450`, `071-A04`, `067-860`, `077-680`, `072-520`, `087-250`, `078-150`, `075-124`, `100-170`, `176-150`, `923-600`, `923-630`, `923-640`, `924-460`, `929-610`).
2. **Miyota 8215 Teardown & Rebuild Auditor** (`c72bad0e-fc19-4935-88e9-eb20a666a964`)
   - Cross-checked real-world watchmaker teardown/rebuild sequence, lubrication cues (Moebius 9010, HP-1300, 9415, 9504, 8200, 8217), and Miyota 8215-specific bench hazards.

### Key Errors Caught & Fixed Relative to Legacy `calibers.json` Entry
1. **Replaced fabricated screw dimensions with `null`:** The previous entry contained unverified synthetic dimensions (e.g., `M1.20 × 2.10 mm`, `M0.90 × 1.85 mm`). All unverified factory-only screw/part dimensions are now honestly set to `null`.
2. **Unidirectional winding mechanism corrected:** Replaced generic "reverser wheel" wording with the actual **pawl winding wheel (`141-190`)** + **reduction wheel (`088-120`)** architecture (no Seiko Magic Lever, no dual ETA-style reversers), and clarified **CCW winding / CW freewheeling** viewed from the back.
3. **Rotor screw count clarified:** Single central oscillating weight screw (`925-490`).
4. **Bridge architecture corrected:** Replaced generic separate train/barrel bridge assumptions with the actual **combined barrel & train wheel bridge (`701-263`, 3 × `924-460` screws)** plus separate **center wheel cock (`711-074`, 2 × `923-600` screws)**.
5. **Crown wheel screw handedness corrected:** Verified **standard RIGHT-HAND (RH) thread** (CCW to loosen) — not Swiss left-hand reverse thread.
6. **Stem release detent clarified:** Documented **push-button dimple detent** (NOT a setting lever screw) and mandatory **Position 0 (winding/neutral)** release rule.
7. **Parashock spring mechanics corrected:** Documented **non-hinged circular wire spring** (high flight risk vs. hinged Incabloc lyre spring) on **both** cock-side and dial-side mainplate.
8. **Indirect-drive center seconds & friction spring isolated:** Explicitly added sweep second pinion (`025-670`), friction/tension spring (`903-690`), and dedicated teardown step #13.
9. **Screw count updated:** Updated from legacy `20` approximation to **`22` core movement screws** (`26` total including optional dial-fixing & casing clamp screws).
10. **Schema cleanup:** Removed deprecated `stepNumber` field from every step; strictly sequential `order: 1..19`.

---

## 4. Complete Screw Breakdown (`PartScrew` Entries = 26)

| Part # | Location / Function | Qty | Scope |
|---|---|---:|---|
| `925-490` | Oscillating weight (rotor) | 1 | Core |
| `924-460` | Balance bridge / cock | 1 | Core |
| `920-010` | Hairspring stud clamp | 1 | Core |
| `923-600` | Pallet bridge / cock | 1 | Core |
| `924-460` | Combined barrel & train wheel bridge | 3 | Core |
| `923-600` | Center wheel cock | 2 | Core |
| *(unnumbered ref)* | Ratchet wheel screw | 1 | Core |
| *(unnumbered ref)* | Crown wheel screw (RH thread) | 1 | Core |
| `924-460` | Click pawl | 1 | Core |
| `923-600` | Click return spring | 1 | Core |
| `923-640` | Yoke | 1 | Core |
| `923-640` | Setting lever spring / jumper plate | 1 | Core |
| `923-630` | Minute train cover / maintaining plate | 2 | Core |
| `923-600` | Date dial driving wheel | 1 | Core |
| `923-630` | Date dial guard / maintaining plate | 4 | Core |
| **Core Subtotal** | | **22** | |
| `929-610` | Dial foot side-locking screws | 2 | Optional / variant |
| `924-460` | Casing clamp screws | 2 | Optional / case-dependent |
| **Total in JSON** | | **26** | |

---

## 5. Honest 21-Jewel Mapping & Caveat

Citizen/Miyota does **not** publish an official factory jewel-coordinate blueprint assigning every individual ruby. Public horological references agree on the **17 base jewels**:
- **5 Balance jewels:** 2 cock-side Parashock (hole + cap), 2 dial-side Parashock (hole + cap), 1 impulse jewel (roller table).
- **4 Escapement jewels:** 2 pallet stones (entrance + exit on `035-560`), 2 pallet staff pivot hole jewels (upper + lower).
- **8 Gear train jewels:** Center wheel (`012-116`) upper + lower, third wheel (`017-760`) upper + lower, fourth wheel (`023-940`) upper + lower, escape wheel (`032-106`) upper + lower.

**Unverified remaining 4 jewels:** Split across the indirect sweep-second pinion support and/or automatic winding/reduction wheel pivot bearings. The mainspring barrel bore runs directly in the plate (unjeweled), and the rotor ball-bearing hub contains steel balls (unjeweled).

---

## 6. Unverified / Factory-Only Dimensions & Codes (Intentionally Left `null`)

Per zero-shortcut honesty rules, the following values are **not publicly published** in open horological documentation and were **never fabricated**:
- Exact screw thread pitch, major diameter, shaft length, head diameter, and driver slot width for `920-010`, `923-600`, `923-630`, `923-640`, `924-460`, `925-490`, `929-610`, ratchet wheel screw, and crown wheel screw.
- Exact factory Miyota part numbers for the ratchet wheel screw, crown wheel screw, winding pinion, minute train cover, date dial driving wheel, dial washer, and individual locating steady pins.
- Exact gear tooth counts, modules, and center distances.
- Exact mainspring thickness, blade height, and uncoiled length.
- Exact balance wheel diameter, inertia, hairspring wire dimensions, and Parashock spring wire diameter.
- Exact pressed-in ruby jewel outer/bore dimensions.
- Exact case-dependent dial, crystal, caseback, gasket, and spacer ring dimensions.

# Miyota 8205 / 820A — Horological Technical Audit Report

**Caliber ID:** `miyota-8205`  
**JSON File:** `PalletAndPinion/Resources/Calibers/miyota-8205.json`  
**Compatibility Framing:** Compatible with Miyota 8205 / 820A automatic day-date architecture (independent reference — no manufacturer affiliation, no copyrighted PDFs, diagrams, or prose copied).

---

## 1. Audited Inventory Summary

| Metric | Value | Notes |
|---|---:|---|
| **Part Entries (`parts.length`)** | **86** | Every physical movement, day-date calendar, keyless, dial/hand, and casing component accounted for individually or by identical part number |
| **Total Piece Quantity (`sum(quantity)`)** | **112** | Includes grouped identical screws, pressed-in ruby jewels (`14`), steady pins (`4`), casing clamps (`2`), and individual sub-components |
| **Core Movement Screws (`specs.screwCountApprox`)** | **22** | Confirmed against Miyota 82xx core layout + 8205-specific `930-060` date dial guard screws (`×4`) |
| **Optional / Case-Dependent Screws** | **4** | `2 × 929-610` side-edge dial fixing screws + `2 × 924-460` casing clamp screws |
| **Total Screws in `parts` (`PartScrew`)** | **26** | `22` core + `4` optional |
| **Sequential Teardown Steps (`steps.length`)** | **23** | `order: 1..23` strictly sequential; zero `stepNumber` fields |
| **Troubleshooting Entries** | **6** | Indirect sweep seconds stutter, unidirectional CCW winding, Pos. 1 quickset/danger zone, Pos. 0 stem reset, day disc C-clip (`178-030`), low amplitude |
| **JSON Validation** | **PASS** | Valid UTF-8 (no BOM), all Swift `Codable` required keys and enums checked via Python |

---

## 2. Core Specifications Verified

| Spec | Audited Value | Status |
|---|---|---|
| Diameter | `26.00 mm` overall flange / `25.60 mm` casing fit (`11½‴`) | Publicly verified |
| Height | `5.67 mm` (identical to Miyota 8215; stem axis height `2.52 mm`) | Publicly verified |
| Jewels | `21` | Publicly verified (see §5 caveat) |
| Beat Rate | `21,600 vph` (`3 Hz`) | Publicly verified |
| Power Reserve | `42 h` (> 40 h spec) | Publicly verified |
| Lift Angle | `49°` | Publicly verified |
| Winding Stem | `065-212` — `Tap 10 (0.90 mm)` | Publicly verified |
| Automatic Winding | Unidirectional **CCW** (viewed from back); freewheels **CW** | Publicly verified |
| Hand Winding | **CW** (forward) in Position 0 | Publicly verified |
| Quickset (Position 1) | **CW = Day**, **CCW = Date** (avoid **9:00 PM – 4:30 AM**) | Publicly verified |
| Hacking | `false` (classic Miyota 8205 spec) | Note: post-2019/2020 factory batches include a stop-second (hacking) device |
| Hand Sizes | Hour `1.52 mm` (often sold as `1.50 mm`) / Minute `1.00 mm` / Seconds `0.17 mm` | Publicly verified |
| `layer3D` Identity | `hasRotor: true`, `hasChronograph: false`, `hasCalendar: true`, `hasDayWheel: true`, `hasGMTHand: false`, `radiusScale: 0.93`, `thicknessScale: 1.08`, `finish: "brass"` | Exact match to spec |

---

## 3. Independent Sub-Agent Verification Runs

Two independent `caliber-researcher` sub-agents were invoked and their findings integrated before finalizing both files:

1. **Miyota 8205 BOM Auditor** (`57ddfa80-3f3d-42ff-8144-0602fb3a01dd`)
   - Cross-checked 8205-specific day-date parts vs. 8215 date-only parts, height interchange, hand sizes, lift angle, and hacking production eras.
   - **Key corrections caught & integrated:**
     - Bilingual day disc is **`308-32XX`** (NOT `107-xxx`).
     - Day dial gib / retaining C-clip (snap ring) is **`178-030`**.
     - Day dial driving wheel / day star is **`203-120`**.
     - Date ring is **`108-9500`** (NOT `100-170`, which is the **intermediate date wheel**!).
     - Date dial guard is **`176-140`** on 8205 (vs. `176-150` on 8215).
     - Date dial guard screws (`×4`) are **`930-060`** on 8205 (vs. `923-630` on 8215).
     - Date dial driving wheel = **`103-650`**, date jumper = **`109-350`**, calendar corrector lever = **`116-290`**, corrector spring = **`903-710`** (alt batch `903-A31`).
     - **Zero height difference** vs. 8215: center wheel (`012-116`), hour wheel (`075-124`), sweep seconds pinion (`025-670`), and overall height (`5.67 mm`) are identical.
     - Pos. 1 quickset: **CW = Day**, **CCW = Date**; danger zone **9:00 PM – 4:30 AM**.
2. **Miyota 8205 Service Auditor** (`8e648e3c-d920-4687-966f-2fafab773ef1`)
   - Verified sequential watchmaker teardown & reverse rebuild procedure with zero trapped parts.
   - **Key architectural & bench corrections caught & integrated:**
     - Confirmed **NO separate modular ETA-style automatic winding bridge** — `141-190` (pawl winding wheel) and `088-120` (reduction wheel) integrate directly with the combined barrel & train wheel bridge (`701-263`).
     - Confirmed **exact removal timing** of indirect sweep seconds pinion (`025-670`) & friction/tension spring (`903-690`): **immediately after lifting bridge `701-263`** (step 20), before extracting the lower gear train.
     - Confirmed **standard RIGHT-HAND (RH) thread** on crown wheel screw (CCW loosens, CW tightens).
     - Confirmed **Pos. 0 push-button dimple** stem release rule and **day C-clip (`178-030`)** high launch risk.
     - Documented independent Moebius lubrication equivalents (`9010`, `HP-1300`, `9415`, `9504`, `8200`/`8217`) alongside note of Citizen factory oils (`AO-2`/`AO-3`).

---

## 4. Complete Screw Breakdown (`PartScrew` Entries = 26)

| Part # | Location / Function | Qty | Scope |
|---|---|---:|---|
| `925-490` | Oscillating weight (rotor) central screw (gilt: `925-540`) | 1 | Core |
| `924-460` | Balance cock | 1 | Core |
| `920-010` | Hairspring stud clamp | 1 | Core |
| `923-600` | Pallet cock | 1 | Core |
| `924-460` | Combined barrel & train wheel bridge (`701-263`) | 3 | Core |
| `923-600` | Center wheel cock (`711-074`) | 2 | Core |
| *(unpublished ref)* | Ratchet wheel screw | 1 | Core |
| *(unpublished ref)* | Crown wheel screw (RH thread) | 1 | Core |
| `924-460` | Click (`060-390`) | 1 | Core |
| `923-600` | Click return spring (`903-700`) | 1 | Core |
| `923-640` | Yoke (`071-A04`) | 1 | Core |
| `923-640` | Setting lever spring / jumper plate (`077-680`) | 1 | Core |
| `923-630` | Minute train cover / maintaining plate | 2 | Core |
| `923-600` | Date dial driving wheel (`103-650`) | 1 | Core |
| `930-060` | **Date dial guard (`176-140`) — 8205-specific** | 4 | Core |
| **Core Subtotal** | | **22** | |
| `929-610` | Side-edge dial fixing screws | 2 | Optional / variant |
| `924-460` | Casing clamp screws (`082-060` tabs) | 2 | Optional / case-dependent |
| **Total in JSON** | | **26** | |

---

## 5. Honest 21-Jewel Mapping & Caveat

Citizen/Miyota does **not** publish a granular coordinate blueprint assigning every individual ruby in Cal. 8205. Public horological consensus accounts for the **17 base jewels**:
- **5 Balance jewels:** 2 cock-side Parashock (hole + cap), 2 dial-side Parashock (hole + cap), 1 impulse jewel on roller table (`039-102`).
- **4 Escapement jewels:** 2 pallet stones (entrance + exit on `035-560`), 2 pallet fork pivot hole jewels (upper + lower, dry).
- **8 Gear train jewels:** Center wheel (`012-116`), third wheel (`017-760`), fourth wheel (`023-940`), and escape wheel (`032-106`) — upper + lower each.

**Unverified remaining 4 jewels:** Allocated within the indirect sweep-second pinion support and/or automatic winding/train framework. In `miyota-8205.json`, the pressed-in ruby jewel entry (`miyota-8205-train-hole-jewels`) honestly carries `quantity: 14` (`2` pallet pivot jewels + `8` train jewels + `4` remaining jewels), which combined with the `5` balance jewels and `2` pallet stones equals **exactly 21 jewels**.

---

## 6. Unverified / Factory-Only Dimensions & Codes (Intentionally Left `null` / `"Unpublished factory ref"`)

Per zero-shortcut honesty rules, the following values are **not publicly published** in open horological documentation and were **never fabricated**:
- Exact factory Miyota part numbers for: day jumper & spring, date jumper spring, ratchet wheel screw, crown wheel screw, winding pinion, minute train cover, dial washer, mainplate, individual Parashock settings/jewels/springs, and locating steady pins.
- Exact per-language / 6-o'clock `XX` suffix table for bilingual day disc `308-32XX`.
- Whether any day-date sub-variant separates the day star from driving wheel `203-120`, and whether a separate retaining C-clip exists beyond `178-030`.
- Exact screw thread pitch, major diameter, length, head diameter, and slot width for every screw reference.
- Exact factory screw torque values, oil drop volumes, gear tooth counts, center distances, mainspring blade dimensions, balance wheel inertia, Parashock spring wire diameter, and pressed-in jewel OD/bore dimensions.
- Exact case-dependent dial, crystal, caseback, gasket, and spacer ring dimensions.

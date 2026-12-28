# Miyota 8315 — Horological Technical Audit Report

**Caliber ID:** `miyota-8315`  
**JSON File:** `PalletAndPinion/Resources/Calibers/miyota-8315.json`  
**Compatibility Framing:** Compatible with Miyota 8315 automatic architecture (independent reference — no manufacturer affiliation, no copyrighted PDFs/diagrams/prose copied).

---

## 1. Audited Inventory Summary

| Metric | Value | Notes |
|---|---:|---|
| **Part Entries (`parts.length`)** | **82** | Full movement, hacking linkage, calendar, keyless, dial/hands, and casing components accounted for individually or by identical part number |
| **Total Piece Quantity (`sum(quantity)`)** | **92** | Includes grouped identical screws, clamps, and individual sub-components |
| **Core Movement Screws (`specs.screwCountApprox`)** | **22** | Derived from verified 8215/8315 base architecture; blued decorative screws noted on rotor, balance cock, and barrel/train bridge |
| **Optional / Case-Dependent Screws** | **4** | `2 × 929-610` side-edge dial-fixing screws + `2 × 924-460` casing clamp screws |
| **Total Screws in `parts` (`PartScrew`)** | **26** | `22` core + `4` optional |
| **Sequential Teardown Steps (`steps.length`)** | **20** | `order: 1..20` strictly sequential; zero `stepNumber` fields |
| **Troubleshooting Entries** | **6** | Covers hacking linkage, indirect seconds stutter, unidirectional whir, 60h power reserve shortfall, stem/keyless reset, and quickset date damage |
| **JSON Validation** | **PASS** | Valid UTF-8 (zero BOM), non-null `referenceCode` on every part, all Swift `Codable` required keys and enums verified with Python |

---

## 2. Core Specifications Verified

| Spec | Audited Value | Status |
|---|---|---|
| Diameter | `26.00 mm` overall (`Ø25.60 mm` casing fit, 11½‴) | Publicly verified |
| Height | `5.67 mm` | Publicly verified |
| Jewels | `21` | Publicly verified (see Section 5 caveat) |
| Beat Rate | `21,600 vph` (`3 Hz`) | Publicly verified |
| Power Reserve | `60 h` (`>60 h`, upgraded longer/thinner mainspring in barrel `001-997`) | Publicly verified |
| Manual Wind Turns | `~51 full turns` (CW in Pos. 0) | Publicly verified |
| Lift Angle | `49°` (note: a few third-party sites cite 51°; Miyota spec / Caliber Corner cite **49°**) | Publicly verified |
| Stem Height | `2.52 mm` | Publicly verified |
| Winding Stem | `065-212` — `Tap 10 (0.90 mm)` (longer 24.0 mm service option `065-A06`) | Publicly verified |
| Automatic Winding | Unidirectional **CCW** (viewed from caseback); freewheels **CW** | Publicly verified |
| Hacking (Stop-Seconds) | `true` (standard — brake lever `269-408` + connection lever `273-201`) | Publicly verified |
| Hand-Winding | `true` (CW in Pos. 0) | Publicly verified |
| Quickset Date Window | Avoid **9:00 PM – 1:00 AM** | Publicly verified |
| Hand Hole Sizes | Hour `1.52 mm` (often marketed as `1.50 mm`) / Minute `1.00 mm` / Seconds `0.17 mm` (some catalogs round to `0.20 mm`) | Publicly verified |
| `layer3D` Identity | `hasRotor: true`, `hasChronograph: false`, `hasCalendar: true`, `hasDayWheel: false`, `hasGMTHand: false`, `radiusScale: 0.93`, `thicknessScale: 1.08`, `finish: "nickel"` | Configured per spec |

---

## 3. Independent Sub-Agent Verification Runs

Two independent `horology-auditor` sub-agents were invoked prior to finalizing both files:

1. **Miyota 8315 BOM Auditor** (`88deea14-374a-4172-aa72-446d02b5e305`)
   - Cross-checked **8315-specific** spare part references against classic 8215:
     - **Rotor:** `119-A17` (blued central screw `925-490`)
     - **Barrel Complete (>60h reserve):** `001-997` *(vs. `001-870` on 8215)*
     - **Center Wheel & Pinion:** `012-A37` *(vs. `012-116` on 8215)*
     - **Third Wheel & Pinion:** `017-7600` *(vs. `017-760` abbreviated on 8215)*
     - **Ratchet Wheel:** `059-804` *(vs. `059-560` on some 8215 variants)*
     - **Fourth / Escape / Indirect Sweep Seconds:** `023-940` / `032-106` / `025-670` + friction spring `903-690`
     - **Pallet Fork / Balance Complete:** `035-560` / `039-102`
     - **Parashock Upper / Lower & Springs:** `094-010` / `094-040` + `098-090` (×2)
     - **Auto Winding:** `141-190` pawl winding wheel + `088-120` reduction wheel
     - **Keyless & Setting:** `065-212`, `064-450`, `067-860`, `071-A04`, `072-520`, `075-124`, `076-430`, `077-680`, `087-250`, `078-150`
     - **Date Calendar:** `108-9500` (3:00 date dial), `103-650` driving wheel, `100-170` intermediate date wheel, `109-350` date jumper
     - **Casing / Dial:** `082-060` casing clamps (×2), `929-610` side-edge dial fix screws (×2), `500-710` plastic spacer holder
     - **Hacking Linkage:** `269-408` (*brake lever for second hand*) + `273-201` (*second hand brake connection lever*, cross-verified directly via Boley/Miyota parts lookup)
   - Flagged unverified factory-only codes (`mainspring 003-...`, separate `winding pinion 063-...`, decorated 8315 bridge/cock part numbers, automatic winding bridge ref, 8315-specific date guard/corrector overrides) so none were fabricated.

2. **Miyota 8315 Procedure Auditor** (`75e127d1-fd2a-4266-9d7f-d2413e2cfb13`)
   - Cross-checked exact teardown and reverse rebuild sequence (`order: 1..20`), including mandatory **Position 0** push-button stem release, **standard RIGHT-HAND (RH) crown wheel screw** thread (CCW to loosen), **non-hinged circular Parashock wire springs** on both sides, **friction spring `903-690`** stutter prevention, **CCW pawl winding wheel `141-190`** dry-pawl oiling cue, **60-hour barrel `001-997`** let-down and servicing, and **hacking linkage `269-408` / `273-201`** alignment check.
   - Refined the quickset date danger window from `9 PM–3 AM` (generic 8215 rule-of-thumb) to the verified **Miyota 8315 spec of 9:00 PM – 1:00 AM**.

### Key Additions vs. Classic Miyota 8215
1. Upgraded 60-hour power reserve barrel/mainspring (`001-997`, ~51 manual turns).
2. Standard two-part hacking (stop-seconds) linkage (`269-408` + `273-201`).
3. Blued decorative screws (`925-490` rotor screw, `924-460` balance cock screw, `3 × 924-460` combined barrel & train bridge screws) and decorated rotor (`119-A17`).
4. Explicit separate entries for `076-430` setting wheel, `116-300` / `903-710` date corrector/spring, and `001-997` barrel teardown step (#16).
5. Updated `layer3D.finish` to `"nickel"` and `specs.hacking` to `true`.

---

## 4. Complete Screw Breakdown (`PartScrew` Entries = 26)

| Part # | Location / Function | Qty | Finish / Thread | Scope |
|---|---|---:|---|---|
| `925-490` | Oscillating weight (rotor) | 1 | Blued · RH | Core |
| `924-460` | Balance bridge / cock | 1 | Blued | Core |
| `920-010` | Hairspring stud clamp | 1 | Standard | Core |
| `923-600` | Pallet bridge / cock | 1 | Standard (82xx base ref) | Core |
| `924-460` | Combined barrel & train wheel bridge | 3 | Blued | Core |
| `923-600` | Center wheel cock | 2 | Standard (82xx base ref) | Core |
| *Unpublished factory ref* | Ratchet wheel screw | 1 | Standard RH | Core |
| *Unpublished factory ref* | Crown wheel screw | 1 | **Standard RH** (NOT LH) | Core |
| `924-460` | Click pawl | 1 | Standard | Core |
| `923-600` | Click return spring | 1 | Standard (82xx base ref) | Core |
| `923-640` | Yoke | 1 | Standard (82xx base ref) | Core |
| `923-640` | Setting lever spring / jumper plate | 1 | Standard (82xx base ref) | Core |
| `923-630` | Minute train cover / maintaining plate | 2 | Micro-screw (82xx base ref) | Core |
| `923-600` | Date dial driving wheel | 1 | Standard (82xx base ref) | Core |
| `923-630` | Date dial guard / maintaining plate | 4 | Micro-screw (82xx base ref) | Core |
| **Core Subtotal** | | **22** | | |
| `929-610` | Dial foot side-locking screws (horizontal perimeter) | 2 | Standard | Optional / variant |
| `924-460` | Casing clamp screws | 2 | Standard | Optional / case-dependent |
| **Total in JSON** | | **26** | | |

---

## 5. Honest 21-Jewel Mapping & Caveat

Citizen/Miyota does **not** publish a coordinate-by-coordinate factory blueprint assigning all 21 ruby jewels in the 8315.
- **Balance / Regulating Organ (5):** 2 cock-side Parashock (`094-010` cap + hole), 2 dial-side Parashock (`094-040` cap + hole), 1 impulse (roller) jewel.
- **Escapement / Pallet Fork (2–4):** 2 ruby pallet stones on `035-560` definitely present; open horological sources conflict on whether pallet staff pivots are jeweled (4 total) or brass-bushed (2 total).
- **Gear Train & Automatic Winding (remaining 12–14):** Distributed across center, third, fourth, escape, indirect sweep-second support, and/or automatic winding pivots. The mainspring barrel bore is unjeweled, and the rotor ball-bearing hub uses steel balls.

---

## 6. Unverified / Factory-Only Dimensions & Codes (Intentionally Left `null` / `"Unpublished factory ref"`)

Per zero-shortcut honesty rules, the following values are **not publicly published** in open horological documentation and were **never fabricated**:
- Standalone mainspring part number (`003-...`) — Miyota supplies complete barrel `001-997`.
- Standalone winding pinion part number (`063-...`).
- 8315-specific decorated bridge/cock part numbers (only 8215 base refs `701-263`, `710-159`, `708-095`, `711-074` are publicly indexed) and Automatic Winding Bridge ref.
- 8315-specific overrides for Date Corrector (`116-300`), Date Corrector Spring (`903-710`), and Date Dial Guard (`176-150`).
- Exact factory Miyota part numbers for the ratchet wheel screw, crown wheel screw, minute train cover, dial washer, mainplate, and individual steady/locating pins.
- Exact thread pitch, major diameter, shaft length, head diameter, and slot width for every screw.
- Exact gear tooth counts, modules, center distances, mainspring blade thickness/height/length, balance inertia, and Parashock wire diameter.
- Exact factory Miyota lubrication chart/volumes and minimum factory amplitude floor (in °) on timegrapher.
- Exact case-dependent dial, crystal, caseback, gasket, and spacer ring dimensions.
- Exact factory teardown order of hacking levers `269-408` / `273-201` relative to the train bridge on the bench (verify clearance visually before lifting).

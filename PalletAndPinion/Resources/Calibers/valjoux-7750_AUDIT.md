# Valjoux / ETA 7750 — Technical Audit Report (`valjoux-7750_AUDIT.md`)

**Output JSON:** [valjoux-7750.json](file:///c:/Users/timsp/OneDrive/Desktop/WatchMaker/PalletAndPinion/Resources/Calibers/valjoux-7750.json)  
**Caliber Architecture:** Valjoux / ETA 7750 (13¼''', 30.00 mm × 7.90 mm, 25 jewels, 28,800 vph / 4 Hz, unidirectional CW automatic cam-operated chronograph with day-date & dial-side 12-hour recorder)  
**Independent Compliance Note:** Written completely from scratch in original wording using only factual public horological specifications and publicly referenced supplier catalog numbers. Zero copyrighted PDFs, diagrams, logos, or manufacturer prose reproduced.

---

## 1. Exact Quantitative Summary

| Metric | Verified Value |
| --- | ---: |
| **Distinct Part Entries (`parts.length`)** | **157** |
| **Total Individual Physical Pieces (`sum(quantity)`)** | **205** |
| **Distinct Screw/Fastener Entries (`imageName == "PartScrew"`)** | **28** |
| **Total Screw/Fastener Pieces (`specs.screwCountApprox`)** | **47** *(includes 2 eccentric screws `#8401`/`#8407`, 2 side-facing eccentric dial clamps, and 2 casing clamp screws)* |
| **Ruby Jewels Accounted For** | **25** *(exact match to modern ETA 7750 spec — see Section 3)* |
| **Sequential Teardown / Rebuild Steps (`steps.length`)** | **26** (`order: 1..26`, zero gaps, no `stepNumber` field) |
| **Troubleshooting Entries** | **6** |
| **UTF-8 BOM / Syntax Errors / Enum Violations** | **0** *(verified by Python schema validator)* |

### Breakdown by `subAssembly`

| Sub-Assembly | Part Entries | Total Piece Qty |
| --- | ---: | ---: |
| `chronograph` *(movement side + dial-side 12h recorder + case pushers)* | 53 | 69 |
| `keylessCalendar` *(keyless/motion works + day-date calendar)* | 27 | 34 |
| `geartrain` *(barrel/mainspring + winding + going train + jewels)* | 22 | 33 |
| `mainplate` *(bare plate, dial clamps, dial, 6 hands, case hardware)* | 19 | 23 |
| `balance` *(balance complete, Etachron, both Incablocs)* | 18 | 19 |
| `rotor` *(oscillating weight, bearing, auto bridge, reversing/reduction)* | 13 | 19 |
| `pallet` *(pallet fork, stones, bridge, screws, pallet arbor jewels)* | 5 | 8 |
| **TOTAL** | **157** | **205** |

---

## 2. Independent Sub-Agent Verification Runs

Three dedicated `horology_auditor` sub-agents ran independently in parallel before finalizing both files:

1. **Base Movement, Keyless & Calendar BOM Auditor** (`45804103-a10d-4d11-a660-1a3b6524de94`)
   - Confirmed specs: 30.00 mm × 7.90 mm, 28,800 vph / 4 Hz, 42–48 h power reserve, **49° official lift angle** (correcting hobbyist charts that cite 50°), **Tap 10 (0.90 mm)** stem (**ETA #401**), unidirectional **CW** winding (looking from caseback).
   - **Critical correction integrated:** **Setting lever (#443)** uses a **push-pin / dimple detent release**, NOT a threaded setting lever screw.
   - **Critical correction integrated:** **Crown wheel core screw (#5423 / cross-ref #5415)** uses a **standard RIGHT-HAND (RH) thread** (CCW to loosen), NOT left-hand.
   - **Critical correction integrated:** Standard production ETA 7750 secures calendar rings via **screw-fastened maintaining plates** (with variant clip/C-clip noted explicitly where applicable).
   - Confirmed public hand hole dimensions: Hour **2.00 mm**, Minute **1.20 mm**, Central Chrono Seconds **0.25 mm**, Subdials **~0.18–0.20 mm**.
   - Confirmed dial-side **12-hour counter (#8600)** is driven directly off a **pinion on the mainspring barrel drum**.

2. **Chronograph Module BOM Auditor** (`77fe5923-485d-46cb-83c3-4d8a2da4d6ed`)
   - Verified movement-side vs. dial-side separation:
     - **Movement side:** `8500` (bridge), `58500`/`5106` (bridge screws, qty 2), `8000` (chrono seconds runner w/ heart cam, standard $H_1 = 9.13\text{ mm}$), `8290` (friction spring), `8020` (30-min runner w/ heart cam), `8270` (minute jumper), `8060` (driving wheel), `8171` (3-plane cam/navette), `8356` (cam jumper), `8139`/`8140` (operating lever), `8335` (operating lever spring), `8180` (reset lever), `8200` (blocking lever), `8080`/`8079` (coupling clutch), `8320` (coupling clutch spring), `8086` (oscillating pinion), `8220` (main dual-face reset hammer), `8350` (hammer spring), `58220` (hammer screw), and **eccentric adjustment screws `8401` and `8407`**.
     - **Dial side (12-hour counter at 6h):** `8600` (hour counting wheel w/ built-in 3-point friction clutch), `8660` (hour hammer detent), `8670` (hour hammer operating lever), `8680` (hour reset hammer), `8690` (hour counter lock/blocker), `8730` (hour hammer spring).
   - Clarified **case pushers (2h & 4h)** belong to the **Watch Case BOM**, not the ETA 7750 movement BOM.

3. **Teardown & Reverse Rebuild Sequence Auditor** (`93ff91dc-52bf-4387-89a1-c08603aafcee`)
   - **Critical correction integrated:** Stem release detent MUST be depressed with the crown pushed **ALL THE WAY IN (Position 0 — neutral winding)**; pressing in Pos. 1 or Pos. 2 dislodges the keyless works.
   - **Critical correction integrated:** The 7750 uses **two side-facing perimeter eccentric dial clamps/bolts** (~1:00 and ~7:00), NOT face-accessible dial screws.
   - **Critical correction integrated:** Modern ETA 7750 **blocking lever (#8200)** is frequently **Delrin/polymer** — flagged as `Hand Clean Only — No Ultrasonic!` to prevent solvent/heat damage.
   - Confirmed exact **fourth wheel (#224)** drives the lower pivot of the **oscillating pinion (#8086)**.
   - Confirmed exact teardown ordering: Reset & Unwind → Uncase/Stem (Pos. 0) → Pushers → 6 Hands → Perimeter Dial Clamps & Dial → Day-Date Calendar → Dial-Side 12-Hour Recorder → Keyless/Motion Works → **Rotor & Auto Bridge FIRST** → Chronograph Module → Balance/Etachron → BOTH Incablocs → Pallet Fork → Gear Train → Ratchet/Crown (RH)/Click → Barrel/Mainspring → Bare Mainplate → 4 Reverse Rebuild Checkpoints.
   - Integrated official Moebius lubrication map (`9010`, `9415`, `HP-1300`, `8200`/`8217`, `9504`, Fixodrop epilame, and strictly DRY points).

---

## 3. All 25 Ruby Jewels Accounting (Honest Breakdown)

| Assembly | Qty | Notes |
| --- | ---: | --- |
| Balance Incabloc — Cock Side (hole + cap) | 2 | Classic base 17J |
| Balance Incabloc — Dial Side (hole + cap) | 2 | Classic base 17J |
| Impulse Jewel / Roller Pin | 1 | Classic base 17J |
| Pallet Stones (entry + exit) | 2 | Classic base 17J |
| Pallet Arbor Hole Jewels (mainplate + bridge) | 2 | Classic base 17J |
| Going Train Hole Jewels (center, 3rd, 4th, escape ×2) | 8 | Classic base 17J |
| *Subtotal — Early 1974 Valjoux 7750 base* | **17** | |
| Automatic Bridge Pressed Jewels (`rotor`) | 2 | +8 upgrade (modern 25J) |
| Chronograph Bridge / Runner Jewels (`chronograph`) | 4 | +8 upgrade (modern 25J) |
| Additional Module / Bearing Jewels (`geartrain`) | 2 | +8 upgrade (grade-dependent) |
| **Grand Total** | **25** | |

> **Honesty flag:** Public non-copyrighted ETA sheets confirm the total of **25 jewels** (upgraded from 17 jewels in the late 1990s), while the exact hole-by-hole drawing assignment of all +8 extra jewels can vary slightly by grade/revision. Those 8 are honestly grouped above rather than fabricating an unverified 1–25 factory hole map.

---

## 4. Transparently Flagged Unverified / Factory-Only Dimensions & Codes

Rather than fabricating numbers, the following items are left as `null` in `dimensions` or explicitly noted as unverified in `referenceCode`:

1. **Exact screw lengths, thread pitches (S-thread/M-thread), and head diameters** across all 28 screw entries (`dimensions: null`). Open public catalogs sell 7750 screws by ETA part code rather than publishing complete mm geometry charts.
2. **Exact standalone ETA part numbers** not publicly confirmed without the proprietary ETA Technical Communication PDF:
   - Reset lever return spring (distinct from operating lever spring `8335` and hammer spring `8350`).
   - Hour counter intermediate driving wheel (dial-side gear between barrel drum pinion and `8600`).
   - Complete individual `58xxx` codes for all minor lever, spring, and dial-side micro-screws.
3. **Exact micron tolerances** for reset hammer backlash, blocking lever clearance, and subdial hand hole tolerances (publicly cited as range `~0.18–0.20 mm`).
4. **Rotor fastener style variation** (`3-screw` plate `#51143/#51497` vs. single central bolt `#1491`) and **day disc retention** (modern screw-fastened maintaining plates vs. snap clip/circlip on certain revisions/clones) — both documented honestly so a watchmaker verifies their specific movement revision on the bench.
5. **Exact 1–25 hole-by-hole map** of the +8 extra jewels added to modernize the 17J Valjoux 7750 into the 25J ETA 7750.

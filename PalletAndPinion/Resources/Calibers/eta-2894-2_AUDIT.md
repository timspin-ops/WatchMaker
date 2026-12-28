# ETA 2894-2 — Technical Audit Report (`eta-2894-2_AUDIT.md`)

**Output JSON:** [eta-2894-2.json](file:///c:/Users/timsp/OneDrive/Desktop/WatchMaker/PalletAndPinion/Resources/Calibers/eta-2894-2.json)  
**Caliber Architecture:** ETA 2894-2 (12½''', 28.00 mm base / 28.60 mm flange × 6.10 mm height, **37 jewels**, 28,800 vph / 4 Hz, ~42 h reserve, **51° lift angle**, modular automatic cam-operated chronograph = modified **ETA 2892-A2** base [21J] + dial-side **ETA in-house `#8510`** chronograph module [+16J])  
**Independent Compliance Note:** Written completely from scratch in original wording using only factual public horological specifications and publicly referenced supplier catalog numbers. Zero copyrighted PDFs, diagrams, logos, or manufacturer prose reproduced.

---

## 1. Exact Quantitative Summary

| Metric | Verified Value |
| --- | ---: |
| **Distinct Part Entries (`parts.length`)** | **119** |
| **Total Individual Physical Pieces (`sum(quantity)`)** | **183** |
| **Distinct Screw/Fastener Entries (`imageName == "PartScrew"`)** | **16** |
| **Total Screw/Fastener Pieces (`specs.screwCountApprox`)** | **36** *(includes 2 eccentric dial clamps, 2 casing clamp screws, 3 `#58510` module retaining screws, and 6 grouped internal `#8510` screws)* |
| **Ruby Jewels Accounted For** | **37** *(21J ETA 2892-A2 base + 16J ETA `#8510` module — see Section 3)* |
| **Sequential Teardown / Rebuild Steps (`steps.length`)** | **20** (`order: 1..20`, zero gaps, no `stepNumber` field) |
| **Troubleshooting Entries** | **6** |
| **UTF-8 BOM / Syntax Errors / Enum Violations** | **0** *(verified by Python schema validator)* |

### Breakdown by `subAssembly`

| Sub-Assembly | Part Entries | Total Piece Qty |
| --- | ---: | ---: |
| `chronograph` *(coupling wheels `#283`/`#284`, dial-side `#8510` module, +16J, 3 chrono hands, case pushers)* | 30 | 65 |
| `keylessCalendar` *(keyless/motion works, `#242/1`, date ring OVER module + `#2556/2`)* | 21 | 25 |
| `geartrain` *(barrel/mainspring, ratchet/crown/click, going train + 8J)* | 20 | 30 |
| `balance` *(balance complete `#721`, Etachron, hacking lever `#9433`, both Incablocs)* | 19 | 19 |
| `mainplate` *(bare 2892-A2 plate, dial, 3 base hands, case hardware)* | 13 | 17 |
| `rotor` *(rotor `#1143`, `#1491`, `#1497`/`#51497`, slim auto bridge `#1134`/`#1141`, 2× `#1488`, +4J)* | 11 | 19 |
| `pallet` *(pallet fork `#710`, stones, bridge, screws, pallet arbor jewels)* | 5 | 8 |
| **TOTAL** | **119** | **183** |

---

## 2. Independent Sub-Agent Verification Runs

Three dedicated `horology_researcher` sub-agents ran independently in parallel before finalizing both files:

1. **Base ETA 2892-A2 Auditor** (`6d7266f8-f5ae-4831-935e-205f1785780d`)
   - Verified specs: 25.60 mm bare base → **28.00 mm** (28.60 mm flange) assembled, **6.10 mm** total height, **28,800 vph / 4 Hz**, **~42 h** power reserve, **51°** official ETA lift angle (noting occasional third-party references to 51.5°/53°), **Tap 10 / 0.90 mm** stem (`#401`), hacking lever (`#9433`).
   - Confirmed bi-directional twin reversing wheel architecture (`#1488` ×2, **NO Magic Lever**), lower jewelled auto bridge (`#1141`), upper framework (`#1134`), reduction wheel (`#1481`/`#1490`), ratchet driving wheel (`#1482`), balance complete (`#721`), pallet fork (`#710`), escape wheel (`#705`), center/intermediate (`#203`), third (`#210`), fourth (`#227`), barrel (`#180`/`#182`), arbor (`#195`), train screws (`#5105`).
   - Confirmed specialized base-to-module wheels: cannon pinion with driving wheel (`#242`/`#242/1`), driving wheel on 3rd wheel (`#283`), driving wheel on 4th/seconds wheel (`#284`).

2. **Chronograph Module Auditor** (`39903300-363e-44b1-8723-86b0466273d0`)
   - **Critical correction confirmed:** The dial-side chronograph module (**ETA `#8510`**) is **engineered in-house by ETA** — **NOT** Dubois Depraz (a widespread online misconception).
   - Verified exact subdial layout: **small seconds at 3 o'clock**, **30-minute counter at 9 o'clock**, **12-hour counter at 6 o'clock**, **central chrono seconds**, and **date at 4:30 default** (with documented 6:00 and 3:00 variants).
   - Verified **`#58510`** (3 screws retaining module to 2892-A2 base), **`#2556/2`** (additional date indicator driving wheel with notch alignment mark), and **tool `#4080.45.122`** (fitting `#283`).
   - Verified public hand hole sizes (`150 / 90 / 25 / 20`): Hour **1.50 mm**, Minute **0.90 mm**, Central Chrono Seconds **0.25 mm** (0.20 mm variant noted), Subdials **0.20 mm**.
   - Confirmed **cam-operated** horizontal coupling / rocker-clutch architecture (NOT column wheel), and documented ETA's official complete-module exchange policy.

3. **Teardown & Reverse Rebuild Sequence Auditor** (`7a0f7a47-7bf0-48d8-91f8-433c6f250f6a`)
   - **Critical correction integrated:** Stem release detent (`#443`) MUST be pressed lightly **ONLY in Position 2 (outermost time-setting / hacking position)**. Pressing in Pos. 0 or Pos. 1 collapses the keyless works.
   - **Critical correction integrated:** The **date ring sits OVER (on top of) the `#8510` chronograph module**, directly beneath the dial (not underneath the module).
   - **Critical correction integrated:** If stripping the `#8510` module internally, keep the **chronograph engaged (ON)** during disassembly/reassembly; never blindly ultrasonic the module fully assembled.
   - Integrated complete cleaning matrix (shellac-safe pallet fork, Lubeta V105 dip for `#1488` reversing wheels, hand-clean-only dial/hands/gaskets/module) and Moebius lubrication map (`9010`, `9415`, `HP-1300`, `9504`, `8200`/`8217`/Klüber P125, Lubeta V105, Fixodrop epilame, strictly DRY points).

### Discrepancies Caught & Resolved via Additional Verification
- **Crown Wheel Screw (`#5420`) Thread Direction:** Base Auditor initially listed RH while Teardown Auditor listed LH. Independent cross-check confirmed **LEFT-HAND (reverse) thread** on ETA 2892-A2 / 2894-2 (`#5420`) — **turn CLOCKWISE to loosen, COUNTER-CLOCKWISE to tighten**!
- **Rotor Fasteners (`#1491` vs `#51497`):** Both exist on the ETA 2892-A2/2894-2 automatic assembly: **`#1491`** is the central oscillating weight bolt, while **`#51497`** (qty 3) retains ball bearing hub **`#1497`**. Both are included accurately in the BOM.
- **Module Origin (`ETA #8510` vs Dubois Depraz):** Clarified clearly throughout the JSON and audit report that `#8510` is **ETA in-house**, not Dubois Depraz.

---

## 3. All 37 Ruby Jewels Accounting (Honest Breakdown)

| Assembly | Qty | Notes |
| --- | ---: | --- |
| Balance Incabloc — Cock Side (hole + cap) | 2 | Base 2892-A2 (21J) |
| Balance Incabloc — Dial Side (hole + cap) | 2 | Base 2892-A2 (21J) |
| Impulse Jewel / Roller Pin | 1 | Base 2892-A2 (21J) |
| Pallet Stones (entry + exit) | 2 | Base 2892-A2 (21J) |
| Pallet Arbor Hole Jewels (mainplate + bridge) | 2 | Base 2892-A2 (21J) |
| Escape Wheel Hole Jewels | 2 | Base 2892-A2 (21J) |
| Going Train Hole Jewels (center, 3rd, 4th ×2) | 6 | Base 2892-A2 (21J) |
| Automatic Winding Bridge Bearing Jewels | 4 | Base 2892-A2 (+4 over 17J base) |
| *Subtotal — Base ETA 2892-A2* | **21** | |
| Dial-Side ETA `#8510` Chronograph Module Jewels | 16 | Grouped — unpublished factory-only hole map |
| **Grand Total** | **37** | |

> **Honesty flag:** ETA publishes the aggregate **37-jewel** count (21J base + 16J `#8510` module) but does **not** issue a public jewel-by-jewel location map for the 16 internal module jewels because `#8510` is supplied as a complete exchange assembly.

---

## 4. Transparently Flagged Unverified / Factory-Only Dimensions & Codes

Rather than fabricating numbers, the following items use `dimensions: null` and/or `"Unpublished factory ref"` in `referenceCode`:

1. **All screw lengths, thread pitches, and head diameters** (`dimensions: null` across all 16 screw entries).
2. **Internal ETA `#8510` chronograph module sub-components:** Individual factory part numbers, dimensions, spring specs, and exact internal bridge/screw counts for the module top bridge, operating cam/shuttle, horizontal coupling clutch, levers, hammers, jumpers, runners, friction springs, and internal 16 jewels.
3. **Grouped internal `#8510` screws (`quantity: 6`):** Representative grouping noted transparently because ETA classifies `#8510` as a complete exchange unit and does not publish a complete individual screw list.
4. **Incabloc OEM sub-part codes** (block, hole jewel, cap jewel, lyre spring for cock and dial sides).
5. **Case-specific BOM components** (caseback, gasket, crystal, crown, casing ring/clamps, dial, 6 hands, and 2h/4h pushers, tubes, springs, O-rings, C-clips).
6. **Exact H1/H2 hand-height axial stack clearances** and extended post lengths on `#242/1`, `#283`, and `#284`.

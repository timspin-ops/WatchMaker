# Sellita SW500 / SW510 — Technical Audit Report (`sellita-sw500_AUDIT.md`)

**Output JSON:** [sellita-sw500.json](file:///c:/Users/timsp/OneDrive/Desktop/WatchMaker/PalletAndPinion/Resources/Calibers/sellita-sw500.json)  
**Caliber Architecture:** Sellita SW500 / SW510 (13¼‴, 30.00 mm × 7.90 mm auto / 7.00 mm manual `M`, 25 jewels SW500 / 27 jewels SW510, 28,800 vph / 4 Hz, unidirectional CW automatic cam-operated chronograph with day-date & dial-side 12-hour recorder; Valjoux 7750 architecture sibling)  
**Independent Compliance Note:** Written completely from scratch in original wording using only factual public horological specifications and publicly documented ETA/Valjoux 7750 architectural sibling part references. Zero copyrighted manufacturer PDFs, diagrams, logos, or prose reproduced.

---

## 1. Exact Quantitative Summary

| Metric | Verified Value |
| --- | ---: |
| **Distinct Part Entries (`parts.length`)** | **146** |
| **Total Individual Physical Pieces (`sum(quantity)`)** | **196** |
| **Distinct Screw/Fastener Entries (`imageName == "PartScrew"`)** | **30** |
| **Total Screw/Fastener Pieces (`specs.screwCountApprox`)** | **54** *(includes 3 optional rotor segment screws, 2 eccentric screws `#8401`/`#8407`, 2 pusher C-clips, 2 perimeter dial-foot locking bolts, 2 casing clamps, and 2 casing clamp screws)* |
| **Ruby Jewels Accounted For (SW500 Auto)** | **25** *(SW510 Auto = 27J; manual `SW500 M` = 21J; manual `SW510 M` = 23J)* |
| **Sequential Teardown / Rebuild Steps (`steps.length`)** | **22** (`order: 1..22`, zero gaps, zero `stepNumber` field) |
| **Troubleshooting Entries** | **6** |
| **JSON File Size** | **101,717 bytes** |
| **UTF-8 BOM / Syntax Errors / Enum Violations** | **0** *(verified by Python validator)* |

### Breakdown by `subAssembly`

| Sub-Assembly | Part Entries | Total Piece Qty |
| --- | ---: | ---: |
| `chronograph` *(movement side + dial-side 12h recorder + case pushers)* | 48 | 64 |
| `keylessCalendar` *(keyless/motion works + day-date calendar)* | 25 | 34 |
| `geartrain` *(barrel/mainspring + winding + going train + jewels)* | 21 | 34 |
| `balance` *(balance, hairspring, Etachron, both Incablocs)* | 17 | 17 |
| `mainplate` *(bare plate, dial clamps, dial, 6 hands, case hardware)* | 17 | 20 |
| `rotor` *(oscillating weight, bearing, auto bridge, reversing/reduction)* | 13 | 19 |
| `pallet` *(pallet fork, stones, bridge, screws, pallet arbor jewels)* | 5 | 8 |
| **TOTAL** | **146** | **196** |

---

## 2. Independent Sub-Agent Verification Runs

Three dedicated `horology_researcher` sub-agents ran independently in parallel before finalizing both files:

1. **Chrono Base Researcher** (`ae4c61e4-cf12-4554-a24d-82ec66dd9df9`)
   - Confirmed headline specs: **30.00 mm × 7.90 mm** auto (**7.00 mm** manual `SW500 M` / `SW510 M`), **28,800 vph / 4 Hz**, **25 jewels** (SW500 auto) vs. **27 jewels** (SW510 auto; +2 jewels for relocated 3-6-9 / bi-compax counter pivots), **~56–62 h** modern power reserve (`SW500 b` / current production; legacy `SW500 a` ~48 h; manual `~63 h`).
   - **Critical correction integrated:** **Official Sellita SW500/SW510 lift angle is `50°`** (vs. `49°` on classic ETA/Valjoux 7750 technical sheets — a 1° difference shifts amplitude readings by ~5–6°). Both values are explicitly documented in `summary`, `benchTip`, `steps`, `troubleshooting`, and this audit.
   - **Critical correction integrated:** **Unidirectional clockwise (CW) winding** (viewing rotor/caseback, ~800 TPD) — NOT bidirectional.
   - **Critical correction integrated:** **Crown wheel core screw (`ETA #5423`) is standard RIGHT-HAND (RH) thread** (CCW to loosen, CW to tighten).
   - **Critical correction integrated:** Rotor bearing (`ETA #1497`, 5 steel balls) is retained by **one central bolt (`ETA #1491`)**; 3 screws, when present on a rotor, hold a separate heavy peripheral segment to the rotor arm rather than fastening the bearing to the bridge.
   - **Critical correction integrated:** Standard **Tap 10 (0.90 mm)** winding stem (`ETA #401/1500`), with optional **Tap 7 (1.20 mm)** (`ETA #401/740`) for heavier chronograph crowns.
   - Confirmed **dial foot fastening** uses two **perimeter sliding/eccentric dial-foot locking bolts**, NOT face-accessible dial screws and distinct from external casing clamps.
   - Confirmed public 7750 trade mainspring reference dimensions (`1.50 × 0.113 × 600 mm`) while flagging Sellita's modern 62 h factory mainspring spec as unpublished.

2. **Chrono Module Researcher** (`415f01ff-b642-4df3-93c3-391e49e80d4a`)
   - Cross-checked movement-side ETA/Valjoux 7750 architectural refs: `#8000` (central chrono seconds runner w/ heart cam & finger, **~0.02 mm** driving finger clearance guideline), `#8020` (30-min runner w/ heart cam), `#8060` (driving wheel), `#8080`/`#8079` (coupling yoke), `#8086` (oscillating pinion), `#8139`/`#8140` (operating lever), `#8171` (3-plane switching cam/navette), `#8180` (reset/zero-action lever), `#8200` (2-function blocking/brake lever), `#8220` (dual-face reset hammer), `#8270` (minute counter jumper), `#8290` (seconds friction spring), `#8320` (coupling spring), `#8350` (hammer return spring), `#8401` (oscillating pinion depthing eccentric), `#8407` (minute-counter jumper eccentric), and `#8500` (chronograph bridge).
   - Cross-checked dial-side 12-hour recorder refs: `#8600` (12-hr runner w/ heart cam & 3-point clutch driven off barrel drum pinion), `#8620` (hour recorder bridge), `#8630` (driving pinion), `#8660`/`#8670` (detent/operating lever), `#8680` (hour reset hammer), `#8690` (hour counter lock/brake lever), `#8730` (hour hammer return spring).
   - Confirmed **hand hole diameters**: Hour **2.00 mm**, Minute **1.20 mm**, Central Chrono Seconds **0.25 mm**, Subdials **0.18 mm**.
   - Distinguished **SW500** (6-9-12 day-date, 25J) vs. **SW510** (3-6-9 tri-compax or 3-9 `BH` bi-compax omitting 12h dial-side recorder, 27J) and flagged **case pushers / tubes / springs / C-clips / gaskets** explicitly as **Case BOM**.

3. **Teardown Sequence Auditor** (`86008791-a81a-4a12-b308-e5331372e711`)
   - Confirmed **stem release detent MUST be pressed strictly at Position 0 (neutral winding)**.
   - **Critical nuance integrated on Delrin/polymer parts:** Both **#8200** (movement-side blocking lever, polymer on classic generations / metal on later production) and **#8690** (dial-side hour counter lock/brake, classic Delrin/polymer part) are flagged as `Hand Clean Only — No Ultrasonic!` so watchmakers never damage polymer or pre-lubed levers in heated ultrasonic solutions.
   - Confirmed exact Moebius lubrication schedule (`9010`, `9415`, `HP-1300`, `8200`, `8217`, `9504`, Fixodrop/Epilame, and strictly DRY points: pallet arbor pivots, hairspring, reverser freewheel after Epilame).
   - Confirmed 4 reverse-rebuild verification checkpoints: base watch timing at **50°** before stacking chrono → chrono `#8401`/`#8407` & 3-cam reset check → auto/dial-side 12h/calendar check → dial/6 hands/casing/final timing check.

---

## 3. All 25 Ruby Jewels Accounting (SW500 Auto)

| Assembly | Qty | Notes |
| --- | ---: | --- |
| Balance Incabloc — Cock Side (hole + cap) | 2 | Classic base 17J |
| Balance Incabloc — Dial Side (hole + cap) | 2 | Classic base 17J |
| Impulse Jewel / Roller Pin | 1 | Classic base 17J |
| Pallet Stones (entry + exit) | 2 | Classic base 17J |
| Pallet Arbor Hole Jewels (mainplate + bridge) | 2 | Classic base 17J |
| Going Train Hole Jewels (center, 3rd, 4th, escape ×2) | 8 | Classic base 17J |
| *Subtotal — Early 1974 Valjoux 7750 base* | **17** | |
| Automatic Winding Bridge Pressed Jewels (`rotor`) | 2 | Part of modern 25J upgrade (4 total auto-block jewels omitted on 21J `SW500 M`) |
| Chronograph Module Hole Jewels (`chronograph`) | 4 | Part of modern 25J upgrade |
| Additional Module / Bearing Jewels (`geartrain`) | 2 | Part of modern 25J upgrade |
| **Grand Total — Sellita SW500 Auto** | **25** | *(SW510 Auto = **27** via +2 relocated counter jewels)* |

---

## 4. Transparently Flagged Unverified / Factory-Only Dimensions & Codes

No numbers were fabricated. The following remain honestly marked as `null` in `dimensions` or `"Unpublished factory ref"` in `referenceCode`:

1. **Sellita internal proprietary BOM part numbers:** Sellita does not publish an open line-item equivalence catalog; architectural sibling ETA/Valjoux 7750 reference codes are shown in parentheses for horological cross-reference only.
2. **Exact screw lengths, thread pitches (S/M-thread), head diameters, and shoulder heights** across all 30 fastener entries (`dimensions: null`).
3. **Sellita modern 62 h factory mainspring dimensions & alloy delta** (`SW500 b` vs. legacy 48 h `SW500 a` / public 7750 trade reference `1.50 × 0.113 × 600 mm`).
4. **Exact standalone part numbers** not publicly confirmed from open catalogs: operating lever return spring, cam jumper + spring + screw, reset lever return spring, bridge locating pins, and individual minor screw codes.
5. **Exact hole-by-hole drawing coordinates** for the +2 extra jewels in the **SW510 (27J)** and the +8 extra jewels differentiating modern **25J** from legacy **17J** 7750 layouts.
6. **Case-specific external BOM specs:** crystal, caseback, gasket, crown, tube, spacer ring, dial, hands (lengths/tube heights), and chronograph pushers/tubes/springs/C-clips/O-rings.

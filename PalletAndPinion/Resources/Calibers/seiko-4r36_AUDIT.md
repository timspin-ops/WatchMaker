# Seiko 4R36 (`seiko-4r36`) — Horological Technical Audit Report

> **Scope & IP Notice:** Independent factual horological reference for **Seiko Cal. 4R36** (4R36A / 4R36B). All instructions, cautions, hints, and tips are freshly written in original wording. No copyrighted manufacturer PDFs, diagrams, logos, or verbatim prose are included.

---

## 1. Final Output Metrics (`seiko-4r36.json`)

| Metric | Value |
| :--- | :--- |
| **Part Entries** | **84** |
| **Total Piece Quantity Sum** | **103 pcs** |
| **Verified Fastener / Screw Count** | **16 pcs** (`specs.screwCountApprox: 16` — exact match) |
| **Teardown / Reverse Rebuild Steps** | **26** (sequential `order` 1..26; zero `stepNumber` field) |
| **Troubleshooting Entries** | **6** |
| **Jewels** | **24** (17 core escapement/train jewels fully verified; 7 remaining flagged transparently below) |
| **Validation Status** | Passed Python JSON validation (UTF-8, zero BOM, valid enums, unique IDs, exact schema keys) |

### Sub-Assembly Breakdown
| Sub-Assembly | Part Entries | Total Pieces |
| :--- | :---: | :---: |
| `rotor` (Oscillating Weight & Magic Lever Auto Winding) | 9 | 10 |
| `balance` (Balance, Hairspring, Roller Jewel, Regulator & Dual Diashock) | 14 | 14 |
| `pallet` (Pallet Fork, Stones, Bridge & Pivot Jewels) | 5 | 8 |
| `geartrain` (Barrel, Mainspring, Ratchet Clutch, Bridges, Train & Jewels) | 24 | 36 |
| `keylessCalendar` (Keyless, Hacking Lever, Motion Works & Day-Date) | 21 | 24 |
| `mainplate` (Chassis, Locating Pins, Spacer, Dial, Hands, Case Parts) | 11 | 11 |
| **Total** | **84** | **103** |

---

## 2. Core Specifications & Legacy Cleanup

* **Diameter:** `27.40 mm` (casing dia. `27.00 mm`)
* **Height:** `5.32 mm`
* **Jewels:** `24`
* **Frequency:** `21,600 vph` (`3 Hz`)
* **Power Reserve:** `40–41 h`
* **Lift Angle:** `53°`
* **Stem Tap:** `Tap 10 (0.90 mm)` (`0351 200`, ~21.48 mm uncut, ~1.10 mm shaft)
* **Hand Fittings:** Hour `1.50 mm` / Minute `0.90 mm` (0.88–0.90 mm) / Seconds `0.21 mm` (0.20–0.21 mm)
* **Hacking / Hand-Winding:** `true` / `true`
* **`layer3D` Preserved:** `hasRotor: true`, `hasChronograph: false`, `hasCalendar: true`, `hasDayWheel: true`, `hasGMTHand: false`, `radiusScale: 0.96`, `thicknessScale: 1.04`, `finish: "nickel"` *(updated from `"rhodium"` to conform to the strict `"nickel"|"brass"|"slate"` Swift enum).*

### Corrections vs. Legacy `calibers.json` Entry
1. **Removed erroneous Swiss-style parts:** No separate barrel bridge + train bridge (replaced by **combined barrel & train wheel bridge** + center wheel bridge + lower train plate), no classic crown wheel + LH screw (replaced by **ratchet sliding wheel** + **ratchet sliding wheel spring**), no dial foot screws (dial feet press into **plastic movement spacer ring**), no Swiss casing clamp screws.
2. **Added authentic 4R36 components:** Magic Lever (`0831 183`), first reduction wheel (`0511 010`), first reduction wheel holder (`0836 002`), second reduction wheel & pinion (`0514 183`), balance stop/hacking lever (`0601 183`), ratchet sliding wheel spring (`0363 184`), date/day corrector setting wheel (`0737 183`), intermediate date setting wheel (`0962 185`), intermediate day corrector wheel (`0989 070`), both cock-side and dial-side Diashock assemblies (4 separate pieces each), separate mainspring/barrel drum/lid/arbor, locating pins, plastic spacer ring, dial, individual Hour/Minute/Seconds hands, crown, and caseback.
3. **Corrected thread & detent facts:** Ratchet wheel screw (`0012 919`) verified **right-hand thread** (CCW loosens). Stem release detent verified in **Crown Position 0** (fully pushed in).

---

## 3. Seiko 4R36 vs. TMI NH36A Comparison

* **Architecture:** Functionally identical and parts-interchangeable across gear train, escapement, balance, keyless works, automatic winding, and calendar mechanisms.
* **Differences:**
  1. **Rotor Branding:** 4R36 carries a Seiko-signed rotor (`0509 xxx`); NH36A carries unbranded/TMI engraving.
  2. **Spacer Ring:** NH36A commonly ships with a generic grey/black plastic movement spacer ring; OEM 4R36 watches use case-specific spacers catalogued in exterior parts lists.
  3. **Day Wheel Language & Crown Orientation:** Both depend on watch model (3.0 o'clock vs. 3.8/4.0 o'clock crown position), not 4R36 vs. NH36A branding.
  4. **A-Series vs. B-Series Revisions:** Early 4R36A vs. later 4R36B changed Pawl Lever (`0831 077` vs. `0831 183`), Second Reduction Wheel (`0514 010` vs. `0514 183`), and Ratchet Sliding Wheel Spring (`0363 156` vs. `0363 184`).

---

## 4. Sub-Agent Verification Summary

Two independent `horology_researcher` sub-agents were invoked and their findings fully reconciled:

1. **BOM & Specs Auditor (`13d5d1d0-96ff-4bb2-bafc-1445ed70f54d`)**
   * Verified core specs, Tap 10 stem dimensions (`0351 200`), hand tube diameters (1.50 / 0.90 / 0.21 mm), RH ratchet wheel screw (`0012 919`), `0012 354` screw sharing, A vs. B revision part numbers, and caught the **non-published 7 remaining jewels** so no fake motion-works jewels were claimed.
2. **Teardown Sequence Auditor (`26a08b02-7aac-429b-ac6e-06dd6b0b7d42`)**
   * Verified the **26-step** real-world teardown sequence across 6 phases (A: Uncasing/Hands/Dial → B: Calendar → C: Motion/Keyless → D: Auto Winding & Let-Down → E: Escapement/Balance/Diashock/Train → F: Bare Mainplate), confirmed **no standalone sweep-seconds friction leaf spring**, caught that the **ratchet sliding wheel spring** lives on the **train/barrel side** beneath the second reduction wheel, and flagged leaving the **hacking lever (`0601 183`)** seated until after balance cock removal.

---

## 5. Exact Screw Breakdown (16 pcs)

| Qty | Fastener | Reference Code | Notes |
| :---: | :--- | :--- | :--- |
| 1 | Oscillating Weight (Rotor) Screw | `0012 354` (verify head style) | Head style may vary by rotor finish |
| 2 | Automatic Train Bridge Screw | `0012 354` | Shared code |
| 1 | Balance Cock Screw | `0012 100` / `0012 420` | Revision dependent |
| 2 | Pallet Bridge Screw | `0012 354` | Shared code |
| 1 | Ratchet Wheel Screw | `0012 919` | **Right-hand thread** (CCW loosens) |
| 3 | Barrel & Train Wheel Bridge Screw | `0012 100` series | Revision dependent |
| 1 | Center Wheel Bridge Screw | `0012 354` | Shared code |
| 1 | Lower Plate Screw | `0012 354` | Shared code |
| 4 | Date Dial Guard Screw (`0808 183`) | `0012 354` | Shared code |
| **16** | **Total Verified Fasteners** | | `0012 354` accounts for 11 of 16 positions |

---

## 6. Honest 24-Jewel Mapping Audit

* **17 Core Jewels — 100% Verified:**
  * Balance Diashock, cock-side (1 hole + 1 cap) = **2**
  * Balance Diashock, dial-side (1 hole + 1 cap) = **2**
  * Balance roller (impulse) jewel = **1**
  * Pallet fork stones (entry + exit) = **2**
  * Pallet fork pivot hole jewels (upper + lower) = **2**
  * Escape wheel pivot hole jewels (upper + lower) = **2**
  * Fourth wheel pivot hole jewels (upper + lower) = **2**
  * Third wheel pivot hole jewels (upper + lower) = **2**
  * Center wheel pivot hole jewels (upper + lower) = **2**
* **Remaining 7 Jewels — Transparently Flagged:**
  * Seiko's public parts documentation states **24 jewels** total without publishing a jewel-by-jewel schematic table.
  * Public family comparisons (`7S26` 21J → `7S36` 23J → `4R36` 24J) indicate the lower barrel arbor jewel (carried over from `7S26C`), additional cap jewels on the lower plate/bridge (akin to `7S36`), and automatic/hand-winding bearing jewels account for the balance.
  * **No jewels are falsely assigned** to the cannon pinion or hour wheel.

---

## 7. Factory-Only Dimensions & Unverified Codes (Marked `null` or Flagged)

Per the zero-fabrication rule, the following measurements are **not publicly published** and are stored as `null` in `seiko-4r36.json`:
* Individual screw thread diameters, pitches, lengths, and head diameters (`0012 354`, `0012 919`, `0012 100` / `0012 420`).
* Individual wheel diameters, tooth counts, pinion diameters, pivot diameters, and bridge thicknesses.
* Mainspring thickness, height, and length (barrel `0201 083`).
* Diashock endstone, hole jewel, and spring diameters.
* Case-specific crystal, gasket, dial, crown, and plastic spacer ring dimensions.
* Exact sub-revision mapping for `0363 184` vs `0363 183` (ratchet sliding wheel spring) and `0144 184` vs `0241 010` (fourth wheel & pinion) across 4R36A/4R36B production runs.

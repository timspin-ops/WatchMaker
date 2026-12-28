# ETA 2836-2 / Sellita SW220-1 — Technical Audit Report

**Caliber ID:** `eta-2836-2`  
**JSON Output:** [`eta-2836-2.json`](file:///c:/Users/timsp/OneDrive/Desktop/WatchMaker/PalletAndPinion/Resources/Calibers/eta-2836-2.json)  
**Compatibility Framing:** Compatible with ETA 2836-2 and Sellita SW220-1 architecture (independent reference).  
**IP / Legal:** All instructions, hints, cautions, bench tips, and troubleshooting entries are original wording based solely on factual public horological specifications. No copyrighted manufacturer PDFs, diagrams, logos, or prose were copied.

---

## 1. Exact Inventory & Schema Validation Summary

| Metric | Value |
|---|---|
| File size (UTF-8, zero BOM) | 74,740 bytes |
| Unique `parts` entries | **101** |
| Total physical pieces (`sum(quantity)`) | **134** |
| Exact screw count (`PartScrew` sum & `specs.screwCountApprox`) | **23** |
| Teardown / rebuild `steps` | **19** (`order` sequential 1..19, zero `stepNumber`) |
| `troubleshooting` entries | **8** |
| `layer3D` | `hasRotor: true`, `hasChronograph: false`, `hasCalendar: true`, `hasDayWheel: true`, `hasGMTHand: false`, `radiusScale: 0.93`, `thicknessScale: 1.0`, `finish: "nickel"` |
| Swift Codable enum & JSON validation | **PASSED** (`build_eta_2836_2.py`) |

### Breakdown by Sub-Assembly
| Sub-Assembly | Part Entries | Total Pieces |
|---|---:|---:|
| `rotor` | 11 | 14 |
| `balance` | 15 | 15 |
| `pallet` | 6 | 8 |
| `geartrain` | 21 | 23 |
| `keylessCalendar` | 32 | 34 |
| `mainplate` (incl. pressed jewels, dial, hands, case/exterior) | 16 | 40 |
| **Total** | **101** | **134** |

### Exact Jewel Breakdown (25J ETA 2836-2 vs. 26J Sellita SW220-1)
- Incabloc balance cap + hole jewels — cock side: **2**
- Incabloc balance cap + hole jewels — dial side: **2**
- Pallet stones (entry + exit): **2**
- Balance roller impulse jewel: **1**
- Pressed-in ruby hole/bearing jewels (mainplate & bridges): **18**
- **ETA 2836-2 Total = 25 jewels**
- **Sellita SW220-1 Total = 26 jewels** — the **26th ruby jewel** sits at the **upper mainspring barrel arbor pivot inside the barrel bridge**, reducing lateral friction under continuous automatic winding load (documented in `eta2836-barrel-bridge` and `eta2836-pressed-jewels`).

### Screw Inventory (23 Total)
- Rotor bearing retaining screw (center): **1** *(note: distinct from ETA 7750 #51143)*
- Automatic module retaining screws (`ETA #51134`): **2**
- Lower automatic bridge screw (`ETA #51141`): **1**
- Balance cock screw (`ETA #5121`): **1**
- Pallet bridge screws (`ETA #5125`): **2**
- Barrel bridge screws (`ETA #5105`): **2**
- Train wheel bridge screws (`ETA #5110`): **2**
- Ratchet wheel screw (`ETA #5415`, **RIGHT-HAND thread**): **1**
- Crown wheel screw (`ETA #5420`, **LEFT-HAND reverse thread!**): **1**
- Click screw: **1**
- Setting bridge / jumper screws (`ETA #5445`): **2**
- Date indicator maintaining plate screw (`ETA #52535`): **1** *(revision flag — see Section 3)*
- Date jumper maintaining plate screw (`ETA #52595`): **1**
- Unlocking yoke plate screw (plate `#2644`): **1**
- Side-facing dial foot locking screws (outer perimeter edge): **2**
- Case clamp screws: **2**

---

## 2. Independent Sub-Agent Verification Runs

Two independent `horology-researcher` sub-agents were spawned and cross-checked:

1. **ETA 2836-2 BOM Researcher (`3ee5d73c-fa8b-4766-b69c-97289899dd05`)**
   - Verified core specs: 11½''' (25.60 mm casing / 26.00 mm outer Ø), **5.05 mm height** (+0.45 mm thicker than ETA 2824-2's 4.60 mm), 25J (ETA 2836-2) vs. 26J (Sellita SW220-1 upper barrel arbor jewel), 28,800 vph (4 Hz), 38–42 h reserve, 50° lift angle, Tap 10 (0.90 mm) stem (`ETA #401`).
   - Verified key day-date differences vs. ETA 2824-2: day disc, **day indicator spring-clip / gib `#2780`**, **double jumper `#2784`**, date ring `#2557`, driving wheel `#2556`, intermediate date wheel `#2543`, maintaining plates `#2535` & `#2595`, correctors `#2566` / `#2567` / `#2569`, and unlocking yoke `#2632` / spring `#2633` / plate `#2644`.
   - Verified **LH thread** on crown wheel screw **`#5420`** and **RH thread** on ratchet wheel screw **`#5415`**.
   - Flagged that ETA 7750 rotor screw `#51143` must NOT be confused with ETA 2836-2's central rotor screw — corrected and explicitly warned in `eta2836-rotor-screw`.
   - Flagged exact hand hole sizes: **1.50 mm (Hour) / 0.90 mm (Minute) / 0.25 mm (Seconds)**.

2. **ETA 2836-2 Sequence Researcher (`5f89d64a-f836-495d-9ea6-a3f093da42f3`)**
   - Verified **push-button stem detent** (NOT a retaining screw), best released in **Position 2 (Time-Setting)** with a **0.80–1.00 mm flathead blade** (never tweezers/needle).
   - Verified full real-world teardown order: caseback/gasket → stem release (Pos 2) → clamps/spacer/uncasing → re-insert stem & unwind mainspring via click → hands (S→M→H) → side-facing dial screws → day-date stack (`#2780` C-clip first) → motion works → keyless works & **hacking lever `#9433`** → modular auto unit (2 reversing wheels, NO Magic Lever) → balance & Etachron → both Incabloc shocks (cock + dial side) → pallet fork & bridge → train bridge & wheels → ratchet (RH), crown wheel (LH `#5420`), click & barrel bridge → barrel/mainspring → bare mainplate inspection.
   - Verified critical rebuild/lube traps: Lubeta V105 immersion for reversing wheels (avoiding "helicopter rotor"), **21:00–03:00 quickset danger zone**, Etachron stud-carrier beat-error adjustment before fine rate, Moebius 9010 / 9415 / HP-1300 / 9504 / 8200 / 8217 placement.

3. **Conflict Resolution Check (Dial Foot Clamps)**
   - The two sub-agents described the dial-foot lock slightly differently (side-facing locking screws vs. internal clamping levers/dogs `#144`). A targeted verification search confirmed both are true together: the ETA 2836-2 uses **internal dial foot clamps (`#144`)** operated by **two side-facing locking screws on the outer perimeter edge of the mainplate** (turn CCW ½–1 full turn to release; do NOT back all the way out). Both parts and instructions reflect this exact mechanism.

---

## 3. Honest Gaps & Factory-Only Dimensions Marked `null`

No factory-only numbers were fabricated. The following remain marked `null` in `eta-2836-2.json` because they are not publicly published outside restricted ETA/Sellita CT PDFs:
- Individual **screw thread pitches, major diameters, shaft lengths, and head dimensions** for all 23 screws.
- **Gear tooth counts, modules, pitch diameters, and pressure angles** for train, keyless, automatic, and calendar wheels.
- **CAD X/Y/Z coordinates** for jewel centers, steady pins, screw bosses, and dial-foot channels.
- Exact **axial thicknesses / step heights** of day disc, date ring `#2557`, double jumper `#2784`, and plates `#2535` / `#2595` / `#2644`.
- Exact **OEM barrel inner diameter, arbor diameter, and nominal mainspring length** (listed only as the publicly circulated approximate stock range `~1.23–1.25 × 0.13 × 400–420 mm`).
- **Revision-dependent screw counts** on barrel bridge (`#5105`), train bridge (`#5110`), lower automatic bridge (`#51141`), and date maintaining plate (`#52535` — listed as qty 1 under that specific catalog lookup; technicians must verify total fasteners on the exact movement revision during teardown).
- **Sellita SW220-1 proprietary internal part-number cross-references** (Sellita uses its own numbering system distinct from ETA 4-digit codes).

# Audit Report — ETA / Unitas 6498-1 (`eta-6498-1`)

**Output files:**
- `PalletAndPinion/Resources/Calibers/eta-6498-1.json`
- `PalletAndPinion/Resources/Calibers/eta-6498-1_AUDIT.md`

**Legal / IP compliance:** All instructions, hints, cautions, bench tips, and troubleshooting entries are freshly written in original wording. Only factual public horological specifications, standard ETA/Unitas caliber part numbers, and service procedures are referenced. No manufacturer PDFs, diagrams, logos, or copyrighted prose were copied.

---

## 1. Exact Counts & Validation Summary

- **Schema validation:** Passed (`python` validator: valid JSON object, UTF-8 with **zero BOM**, zero syntax errors, zero `stepNumber` fields, valid Swift Codable enum values).
- **Exact `layer3D` flags:** `hasRotor: false`, `hasChronograph: false`, `hasCalendar: false`, `hasDayWheel: false`, `hasGMTHand: false`, `radiusScale: 1.12`, `thicknessScale: 0.9`, `finish: "nickel"`.
- **Total part entries:** **75**
- **Total physical component quantity sum:** **94**
  - `mainplate`: **20**
  - `keylessCalendar`: **23**
  - `geartrain`: **26**
  - `pallet`: **9**
  - `balance`: **16**
  - `rotor`: **0** (manual-wind caliber)
  - `chronograph`: **0** (time-only + small seconds)
- **Exact screw count:** **17 screws** (matches `specs.screwCountApprox: 17`):
  - `#5105` Barrel bridge screws: **3** (RH)
  - `#5110` Train wheel bridge screws: **2** (RH)
  - `#5125` Pallet bridge screws: **2** (RH — dual-screw bridge in `-1` generation)
  - `#5121` Balance cock screw: **1** (RH)
  - `#5415` Ratchet wheel screw: **1** (RH)
  - `#5420` Crown wheel screw: **1** (**LEFT-HAND thread** — turn CW to loosen, CCW to tighten!)
  - `#5425` Click screw: **1** (RH; click spring `#430` is recess-seated, **0 separate screws**)
  - `#5443` Setting lever screw: **1** (RH; Pos. 2 time-setting, 1–1.5 turns CCW only, max 2 turns)
  - `#5445` Setting lever jumper screw: **1** (RH)
  - `#5750/638` Dial foot side set screws: **2** (RH)
  - `#5166` (alt `#5101`) Casing clamp screws: **2** (RH)
- **Exact jewel count:** **17 jewels** (matches `specs.jewels: 17`):
  - Balance assembly: 2 hole jewels + 2 cap jewels (upper & lower Incabloc) + 1 D-shaped impulse/roller jewel = **5**
  - Pallet fork assembly: 2 pressed-in hole jewels (bridge & mainplate) + 2 pallet stones (entry & exit) = **4**
  - Escape wheel: 2 pressed-in hole jewels = **2**
  - Fourth wheel (6:00 small seconds): 2 pressed-in hole jewels = **2**
  - Third wheel: 2 pressed-in hole jewels = **2**
  - Center wheel: 2 pressed-in hole jewels = **2**
- **Teardown / reverse rebuild steps:** **16** (strictly sequential `order` `1..16`, zero `stepNumber`).
- **Troubleshooting entries:** **7**
- **Entries with `dimensions: null` (honestly unverified):** **63**

---

## 2. Sub-Agent Audits Run & Integrated Findings

Two independent `horology_auditor` sub-agents were invoked and their reports were awaited and fully integrated:

1. **BOM & Specifications Auditor (`3f777e61-266b-4cb2-b36d-cf0e528b23bb`)**
   - Verified core specs: `16½‴`, `36.60 mm` casing Ø (`37.20 mm` outer Ø), `4.50 mm` height, `17` jewels, `18,000 vph` (`2.5 Hz`), `44°` lift angle, `~46–50 h` power reserve, non-hacking, manual wind only.
   - **Important winding stem tap nuance:** ETA factory documentation for stem `#401` specifies **Tap 6** with a **1.20 mm** thread diameter, while some universal/aftermarket tap charts label `1.20 mm` as **Tap 7**. Recorded transparently as `"Tap 7 / ETA Tap 6 (1.20 mm)"` in `specs.stemTap` and noted in bench tips.
   - Verified hand-fitting tube sizes: **2.00 mm (Hour) / 1.15 mm (Minute) / 0.27 mm (Small Seconds at 6:00)**.
   - Verified mainspring `#770` public dimensions: `1.50 mm` height × `0.175–0.18 mm` thickness × `440–450 mm` length (barrel internal fit ≈ `14.5–15.0 mm`).
   - Verified **single train wheel bridge `#110`** (no separate escape wheel bridge), **crown wheel ring/core `#422`** paired under crown wheel `#420`, and **recess-seated click spring `#430`** (no separate screw).
   - Flagged non-interchangeable 6498-1 vs 6497-1 parts: mainplate `#100`, barrel bridge `#105`, train wheel bridge `#110` layout, third wheel, fourth wheel (6:00 extended pivot), dial & dial feet polar coordinates, and caliber-specific keyless lever/jumper verification.

2. **Teardown & Reverse Rebuild Auditor (`cf5d3b53-5477-412c-85cb-8a264ad68765`)**
   - Confirmed mandatory **mainspring power let-down FIRST** (Pos. 1, control crown, gently release click `#425` with pegwood) before touching balance, pallet, or train.
   - Confirmed **stem removal in Pos. 2 (time-setting)** with setting lever screw `#5443` backed out **1–1.5 turns CCW only** (ETA max 2 turns) — explicitly threaded screw, NOT a push dimple.
   - Confirmed **hands removal order**: 6:00 small seconds FIRST → minute → hour (rebuild reverse: hour → minute → 6:00 small seconds).
   - Confirmed **cannon pinion `#242`** must be pulled straight up **while train wheel bridge `#110` is still installed** to support the center wheel arbor vertically.
   - Confirmed **dual-screw pallet bridge `#125` (2× `#5125`)** and **ETACHRON** regulator system characteristic of the `-1` generation.
   - Confirmed **NO braking grease** on manual-wind barrel walls (use thin film of Moebius 8200 / D-5 on mainspring coils only).
   - Confirmed exact lubrication chart across Moebius 9010 (cap jewels, escape, 4th wheel), 9415/941 (pallet stones), HP-1300/D-5 (center, 3rd, barrel arbor, cannon pinion post), and 9504/Molykote DX (keyless sliding contacts).

---

## 3. Structural Comparison: ETA 6498-1 vs. ETA 6497-1

| Feature | ETA 6498-1 (Hunter / Savonette) | ETA 6497-1 (Lépine / Open-Face) |
|---|---|---|
| **Crown vs. Small Seconds** | Crown 3:00, Small Seconds **6:00** (90° L-layout) | Crown 3:00, Small Seconds **9:00** (180° straight line) |
| **Non-Interchangeable** | Mainplate `#100`, Barrel bridge `#105`, Train bridge `#110` layout, 3rd & 4th wheels, dial & dial feet | Distinct layout |
| **Generally Shared** | Balance complete, balance cock `#121`, pallet bridge `#125`, pallet fork, escape wheel, center wheel, barrel/arbor/mainspring, ratchet/crown/click, standard screws | Same `-1` family |

---

## 4. Transparent List of Unverified Factory-Only Dimensions (`null`)

Exact factory engineering dimensions/tolerances are NOT reliably available in public horological sources and were intentionally recorded as `null` rather than estimated:
- Screw thread pitches, head diameters, and shank lengths (`#5105`, `#5110`, `#5121`, `#5125`, `#5415`, `#5420`, `#5425`, `#5443`, `#5445`, `#5750/638`, `#5166`)
- Steady pin diameters and lengths (count listed as 6 representative locating pins across barrel, train, pallet, and balance bridges; exact factory pin count/sizes may vary by plate revision)
- Pressed-in ruby jewel outer/bore diameters, endshake specs, and pivot diameters
- Internal barrel drum wall thickness, lid dimensions, and arbor hook profile
- Wheel/pinion tooth counts and gear modules
- Exact polar coordinates (angles and radii) of 6498-1 dial feet
- Case-dependent dimensions (case middle, caseback, gasket, crystal, crown tube Ø, spacer outer Ø, casing clamps)

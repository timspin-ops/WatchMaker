# TMI NH34A (`tmi-nh34a`) Horological Technical Audit

**Output Files:**
- [tmi-nh34a.json](file:///c:/Users/timsp/OneDrive/Desktop/WatchMaker/PalletAndPinion/Resources/Calibers/tmi-nh34a.json)
- [tmi-nh34a_AUDIT.md](file:///c:/Users/timsp/OneDrive/Desktop/WatchMaker/PalletAndPinion/Resources/Calibers/tmi-nh34a_AUDIT.md)

**Compatibility Framing:** Compatible with TMI NH34A / Seiko 4R34 automatic caller-GMT architecture (independent reference; no manufacturer affiliation). No copyrighted manufacturer PDFs, diagrams, logos, or prose were copied.

---

## 1. Exact Counts Summary

| Metric | Value | Notes |
| --- | ---: | --- |
| **Part entries (`parts.length`)** | **73** | Up from 57 in legacy `calibers.json` |
| **Total piece quantity sum (`sum(quantity)`)** | **101** | Every individual screw, wheel, jewel, washer, hand, seal & spring accounted for |
| **Exact screw count (`PartScrew` sum)** | **16** | Matches `specs.screwCountApprox: 16` |
| **Jewel count (`specs.jewels`)** | **24** | 7 core balance/pallet jewels itemized + 17 train/barrel/auto/pallet-pivot jewels |
| **Teardown / Rebuild steps (`steps.length`)** | **20** | Sequential `order` `1..20`; zero `stepNumber` fields |
| **Troubleshooting entries** | **6** | Up from 3 in legacy `calibers.json` |
| **Entries with `dimensions: null`** | **60** | Factory-only dimensions honestly left `null` rather than fabricated |

### Breakdown by `subAssembly`
| Sub-Assembly | Part Entries | Piece Quantity | Screws |
| --- | ---: | ---: | ---: |
| `rotor` (Magic Lever auto winding) | 7 | 8 | 3 |
| `balance` (Balance + Dual Diashock) | 11 | 14 | 1 |
| `pallet` (Pallet fork, stones & bridge) | 4 | 6 | 2 |
| `geartrain` (Combined bridge, direct-drive train & barrel) | 16 | 18 | 4 |
| `keylessCalendar` (Keyless, GMT 24h, date, dial & 4 hands) | 28 | 32 | 6 |
| `mainplate` (Chassis, spacer, pins, 17 jewels & case seals) | 7 | 23 | 0 |
| **Total** | **73** | **101** | **16** |

---

## 2. Preserved Core Identity & Public Specifications

- **`layer3D` preserved verbatim from `calibers.json`:** `hasRotor: true`, `hasChronograph: false`, `hasCalendar: true`, `hasDayWheel: false`, `hasGMTHand: true`, `radiusScale: 0.96`, `thicknessScale: 1.12`, `finish: "slate"`.
- **Dimensions:** Bare diameter `27.40 mm` (12 lignes); casing diameter with grey plastic spacer ring `4408 172`: `29.36 mm`; bare movement height `5.32 mm`; height to top of cannon pinion `7.55 mm`; total installed GMT hand-stack clearance `~7.99 mm`.
- **Performance:** 24 jewels, `21,600 vph` (`3 Hz`), power reserve `41+ h`, lift angle `53°`, hacking & hand-winding enabled.
- **Stem & Hands:** Winding stem `Tap 10 (0.90 mm)`; GMT hand bore `Ø2.20 mm`; Hour `Ø1.50 mm`; Minute `Ø0.88 mm` (nominal `~0.90 mm`); Seconds `Ø0.198 mm` (nominal; `~0.20–0.21 mm` aftermarket); recommended dial center hole `≥2.50 mm` (`2.8–2.9 mm` typical).
- **Crown Position 1 Quick-Set Direction:** **CW** advances the independent 24-hour GMT hand in 1-hour jumps; **CCW** quick-sets the date. Danger zone: **9:00 PM – 3:00 AM**.

---

## 3. Exact Screw Inventory (16 Screws Total)

| Location / Function | Public Ref Code | Qty | Thread |
| --- | --- | ---: | --- |
| Oscillating weight (rotor) screw | `0012 354` | 1 | Right-hand |
| Automatic train bridge screw (`0191 183`) | `0012 354` | 2 | Right-hand |
| Balance cock screw | `0012 919` *(alt. `0012 100` in some catalogs)* | 1 | Right-hand |
| Pallet bridge screw | `0012 354` | 2 | Right-hand |
| Combined barrel & train wheel bridge screw (`0114 183`) | `0012 100` | 3 | Right-hand |
| Ratchet wheel screw | `0012 919` | 1 | **Standard Right-Hand** (CCW loosen, CW tighten) |
| Yoke spring / keyless cover screw | `0012 168` | 2 | Right-hand |
| Date indicator maintaining plate screw (`0808 334`) | `0012 354` | 4 | Right-hand |
| **Total** | | **16** | |

- **Verified exclusions (zero screws):** NO dial foot screws (friction-fit into spacer `4408 172`), NO setting lever screw (push-button detent dot exposed in Crown Position 0), NO dedicated click screw (click pawl `0381 004` sits captured under combined barrel/train bridge `0114 183`).

---

## 4. Sub-Agent Audits Executed & Findings Integrated

1. **Sub-Agent 1 — `NH34A BOM & Specs Auditor` (`7f7b833f-bc33-4504-9b4f-ad06cc571514`):**
   - Verified `27.40 mm` bare Ø / `29.36 mm` casing Ø, `5.32 mm` base height, `7.55 mm` cannon pinion height, `~7.99 mm` total GMT hand-stack clearance, and exact hand bores (`2.20 / 1.50 / 0.88 / 0.198 mm`).
   - Verified standard **right-hand** ratchet wheel screw thread (`0012 919`).
   - Identified exact public TMI part codes for NH34A-unique GMT/calendar parts (`0278 333` 24-hour wheel, `0491 333` curved dial washer, `0808 334` date maintaining plate, `0810 333` date jumper, `0802 333` date driving wheel, `0737 333` date corrector wheel, `0962 183 / 023 / 185` corrector setting transmission wheels).
   - Identified Magic Lever auto winding parts (`1509 257 / 1509 258` rotor, `0831 183` Magic Lever, `0511 010` first reduction wheel, `0514 183` second reduction wheel & pinion) and captured click `0381 004` + ratchet sliding wheel spring `0363 183` + hacking lever `0601 183`.
   - Flagged discrepancy between public catalogs on the balance cock screw (`0012 919` vs `0012 100`) and warned against fabricating an unverified stone-by-stone map for the remaining 17 of 24 jewels.

2. **Sub-Agent 2 — `NH34A Teardown Order Auditor` (`5ad79114-a8a7-4b1d-81a3-1b29ef951642`):**
   - Corrected combined **Barrel & Train Wheel Bridge** (`0114 183`) vs. separate **Automatic Train Bridge** (`0191 183`) architecture (unlike modular ETA/Unitas separate barrel & train bridges).
   - Confirmed **direct-drive center seconds** coaxial fourth-wheel layout (NO indirect sweep-seconds friction spring).
   - Verified **Crown Position 0 (pushed IN)** stem release detent dot requirement and warning against Positions 1/2.
   - Confirmed **Dial Washer (`0491 333`)** sits **above** the 24-hour GMT wheel directly beneath the dial and must be checked immediately on dial lift.
   - Structured the **20-step sequential teardown & reverse rebuild flow** with exact Moebius lubrication cues (`9010`, `9415`, `HP-1300`, `9504`, `8217/P125`) and NH34A-specific traps.

---

## 5. Transparent List of Unverified / Factory-Only Items

1. **Stone-by-stone 24-jewel coordinate table:** TMI does not publish a public coordinate map for all 24 stones. **7 jewels** are definitively itemized (roller impulse jewel × 1, upper & lower Diashock cap jewels × 2, upper & lower Diashock hole jewels × 2, entry & exit pallet stones × 2). The remaining **17 jewels** are grouped transparently under `tmi-nh34a-train-jewels` (`quantity: 17`) covering going train, pallet arbor pivots, barrel arbor, and automatic winding bearings.
2. **Metric screw dimensions (M-size × pitch × length, head Ø):** Not publicly published by TMI for `0012 XXX` screws — all set to `null`.
3. **Balance cock screw ref ambiguity:** Two public catalogs disagree between `0012 919` and `0012 100` — noted explicitly in the part `referenceCode` and `benchTip`.
4. **Additional corrector transmission sub-variants (D/E):** Only `0962 183` (A), `0962 023` (B), and `0962 185` (C) were confirmed in public extracts; any additional lot-specific wheels should be photographed and matched during teardown.
5. **Time-difference setting lever catalog pairing:** One public excerpt associates the integrated lever with `0278 333` (24-hour wheel) and another with `0808 334` (maintaining plate); JSON notes their mated operation conservatively without guessing internal rivet geometry.
6. **Optional `0012 485` hour-wheel guard screws:** Present on NH36/4R36 day-date variants; not verified as fitted on standard NH34A and therefore omitted from the 16-screw count.
7. **Exact locating pin count, Diashock spring part numbers, C-clip/E-clip dimensions, factory screw torques, and oil drop volumes (µL):** All honestly omitted or marked `null`.

---

## 6. Python Schema Validation Result

- Valid JSON object, zero UTF-8 BOM
- Exact keys on top-level, `specs`, `layer3D`, `parts`, `steps`, and `troubleshooting`
- Zero `stepNumber` fields; `order` strictly sequential `1..20`
- All enums validated (`subAssembly`, `imageName`, `cleaningRule`, `recommendedBasket`)
- `sum(PartScrew.quantity) == specs.screwCountApprox == 16`
- **Result:** `VALIDATION PASSED!`

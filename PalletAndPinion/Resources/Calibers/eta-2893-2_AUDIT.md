# ETA 2893-2 / Sellita SW330-2 — Technical Audit Report

- **Caliber ID:** `eta-2893-2`
- **Reference File:** `PalletAndPinion/Resources/Calibers/eta-2893-2.json`
- **Compatibility Framing:** Compatible with ETA 2893-2 and Sellita SW330-2 architecture (independent reference). No proprietary manufacturer PDFs, diagrams, logos, or copyrighted prose were copied; all instructions, cautions, hints, and tips are freshly written in original wording.

---

## 1. Exact Quantitative Counts (Verified via Python Validation)

| Metric | Count | Notes |
|---|---|---|
| **Distinct Part Entries** | **98** | Complete physical breakdown across all 6 active sub-assemblies |
| **Total Physical Quantity (`sum(quantity)`)** | **131** | Includes case/external items, 4-hand GMT stack, pressed jewels, steady pins, Incabloc sets, GMT corrector train, springs, and screws |
| **Threaded Screw Count** | **23** | Across **16** screw part entries (`specs.screwCountApprox = 23`). *Excludes 2× eccentric dial-foot locking cams (`ETA #144`), which use the `PartScrew` UI icon but are cam fasteners, not threaded screws.* |
| **Jewel Count (ETA 2893-2)** | **21** | Arithmetic summary: **15** pressed hole jewels + **2** Incabloc hole jewels + **2** Incabloc cap jewels + **2** pallet stones = **21J** |
| **Jewel Count (Sellita SW330-2)** | **25** | Adds **4** extra jewels around barrel support and automatic winding train (exact per-stone factory coordinates unverified publicly) |
| **Teardown / Reverse Rebuild Steps** | **24** | Sequential `order` `1..24`, **zero** `stepNumber` fields |
| **Troubleshooting Entries** | **6** | Caller-GMT and ETA 2892/2893-family specific failure modes |

### Sub-Assembly Quantity Breakdown
- `mainplate`: **32** (caseback, gasket, crystal, spacer ring, casing clamps/screws, eccentric dial-foot cams, bare mainplate, approx. 6 steady pins, 15 pressed ruby jewels)
- `keylessCalendar`: **36** (crown, stem, dial, 4-hand stack [24h GMT/H/M/S], dial washer, 24h GMT wheel, GMT friction spring, 12h hour wheel, cannon pinion, minute wheel, 24h double corrector `#2569`, corrector transmission wheel `#9712`, operating lever `#2539`, date ring/driving/intermediate wheels, date jumper `#2576`, maintaining plates `#2535`/`#2595`/`#2536` + screws `#52535`/`#52595`/`#52536`, keyless works)
- `rotor`: **15** (rotor body, 3-screw ball-bearing hub `#1497` + 3× `#51497`, slim auto upper/lower bridges, framework screws, reversing wheel `#1488`, aux reverser `#1485/#1514`, reduction wheel `#1481`, ratchet driving wheel `#1482`)
- `balance`: **18** (hacking lever `#9433`, balance cock/screw, Etachron regulator & stud holder, balance wheel, staff, roller/impulse jewel, hairspring, stud, dual Incabloc sets)
- `pallet`: **5** (pallet bridge/screw, pallet fork & arbor, 2 pallet stones)
- `geartrain`: **25** (separate train & barrel bridges/screws, going train wheels incl. direct sweep seconds `#227`, barrel drum/lid/arbor/slipping mainspring, ratchet/crown/intermediate wheels, click/spring/plate/screw)

---

## 2. Independent Sub-Agent Verification Runs

Two dedicated `horology_auditor` sub-agents were invoked independently before finalizing the JSON, plus targeted parent web-search cross-checks:

1. **BOM & Specs Auditor (`7ca67434-6631-450b-bad2-fbb0480a642f`)**
   - Verified core specs: 25.60 mm Ø (26.20 mm flange), **4.10 mm height** (+0.50 mm vs 2892-A2), 28,800 vph (4 Hz), **51° lift angle**, **~42 h** power reserve (ETA 2893-2) vs **~56 h** (Sellita SW330-2), **Tap 10 / 0.90 mm** stem (`ETA #401` / `401-842`), and caller/office GMT action (Pos. 1 CW = 24h GMT quick-set in 1-hour steps; Pos. 1 CCW = date quick-set).
   - Verified 4-hand tube diameters: **1.80 mm (24h GMT) / 1.50 mm (Hour) / 0.90 mm (Minute) / 0.25 mm (Seconds)**.
   - Verified ETA 2893-2 dial-side GMT/calendar reference numbers: `#251` (24h wheel, double-toothed ref `#2558`), `#2569` (24h jump/double corrector), `#9712` (corrector setting/transmission wheel), `#2539` (corrector operating lever), `#498` (GMT friction spring), `#2535` + `#52535`, `#2595` + `#52595`, `#2536` + `#52536`, plus base `#1497` + 3× `#51497`, `#144`, `#9433`, `#1488`, `#1485/#1514`.
   - Flagged honestly that individual SW330-2 parts are not guaranteed universally screw-for-screw interchangeable with ETA 2893-2 due to minor proprietary tolerances.

2. **Service Sequence Auditor (`af909114-df75-4043-b7f0-dc31186054a6`)**
   - Verified stem release MUST occur in **Position 2 / ETA Pos. 3** (outermost time-setting / hacking position) with light pressure to avoid keyless collapse.
   - Verified exact **4-hand removal order (`S → M → H → 24h GMT`)** and reverse midnight synchronization procedure (`Pos. 2 → midnight date jump → Pos. 1 CW to 24/00 → press 24h GMT → Hour → Minute → Seconds`).
   - Verified **Lubeta V105 dip procedure** for reversing wheels (`≥30 s` soak, gently puff dry, air-dry ~15 min — NO liquid oil or grease).
   - **Parent cross-check catch:** The Service Sequence Auditor informally wrote `#251` as "12h hour wheel" and `#2553/#2554/#2558` as "24h GMT". A targeted parent web search and the BOM auditor report confirmed **`#251` is the 24-hour wheel** (with double-toothed variant `#2558`) while **`#255` is the standard 12-hour wheel**. Corrected accurately before writing the JSON!
   - **Parent cross-check catch:** Double-checked 24h GMT hand hole size (`1.80 mm`) across two independent supplier sources (`emmywatch.com`, `ewatchparts.com`) and confirmed `1.50 / 0.90 / 0.25 / 1.80 mm`.

---

## 3. Honest Gaps — Unverified Factory-Only Dimensions Left `null`

Per zero-fabrication policy, factory-only drawing dimensions not publicly verified were left `null` rather than guessed:
- Exact gear tooth counts, pitch diameters, gear modules, and individual pivot lengths/diameters across the going train, keyless works, auto module, and 24-hour GMT corrector train (`#2569`, `#9712`, `#2558`, `#2556`, `#2543`).
- Individual screw thread pitches, major diameters, shaft lengths, head diameters, and torque specs (`#52535`, `#52536`, `#52595`, `#51497`, etc.).
- Plate/bridge thicknesses, washer thickness/OD/ID, micro-pin diameters/lengths, and axial endshake tolerances.
- Hand tube height codes (`H1`–`H5` vary by dial thickness/casing clearance; only hole diameters are verified).
- Exact per-stone coordinate map for ETA 2893-2's **21 jewels** and the **4 extra jewels** in Sellita SW330-2 (**25J**), plus Sellita SW330-2's exact 56 h mainspring dimensions.
- Exact crown wheel/ratchet screw ETA catalog numbers where omitted from public ETA Technical Communication screw sheets (flagged as `ref #5420 — verify` / `ref #5415 — verify`).
- Approximate steady pin count (`6`) clearly labeled as `(approx. set)`.

---

## 4. Schema & Validation Checks Passed
- Single valid JSON object (UTF-8, **zero BOM**).
- Exact `layer3D`: `hasRotor: true`, `hasChronograph: false`, `hasCalendar: true`, `hasDayWheel: false`, `hasGMTHand: true`, `radiusScale: 0.93`, `thicknessScale: 0.82`, `finish: "nickel"`.
- All `subAssembly`, `imageName`, `cleaningRule`, `recommendedBasket`, `windingType`, `difficulty`, and `finish` values match Swift Codable enums.
- Unique `id` across all 98 parts, 24 steps, and 6 troubleshooting entries.
- Sequential `order` `1..24` with **zero** `stepNumber` keys.
- `specs.screwCountApprox` (`23`) matches exact threaded screw sum (`23`).

# ETA 2892-A2 / Sellita SW300-1 — Technical Audit Report

- **Caliber ID:** `eta-2892-a2`
- **Reference File:** `PalletAndPinion/Resources/Calibers/eta-2892-a2.json`
- **Compatibility Framing:** Compatible with ETA 2892-A2 and Sellita SW300-1 architecture (independent reference). No proprietary manufacturer PDFs, diagrams, logos, or copyrighted prose were copied.

---

## 1. Exact Quantitative Counts (Verified via Python Validation)

| Metric | Count | Notes |
|---|---|---|
| **Distinct Part Entries** | **91** | Complete physical breakdown across all 6 active sub-assemblies |
| **Total Physical Quantity (`sum(quantity)`)** | **124** | Includes case/external items, pressed jewels, steady pins, Incabloc sets, springs, and screws |
| **Threaded Screw Count** | **22** | Across **15** screw part entries (`specs.screwCountApprox = 22`). *Excludes 2× eccentric dial-foot locking cams (`ETA #144`), which use the `PartScrew` UI icon but are cam fasteners, not threaded screws.* |
| **Jewel Count (ETA 2892-A2)** | **21** | **15** pressed hole jewels + **2** Incabloc hole jewels + **2** Incabloc cap jewels + **2** pallet stones = **21J** |
| **Jewel Count (Sellita SW300-1)** | **25** | Adds **4** extra jewels around the mainspring barrel arbor and automatic winding train (documented honestly in `summary`, part `benchTip`, and this audit) |
| **Teardown / Reverse Rebuild Steps** | **22** | Sequential `order` `1..22`, **zero** `stepNumber` fields |
| **Troubleshooting Entries** | **6** | Caliber-specific failure modes |

### Sub-Assembly Quantity Breakdown
- `mainplate`: 32 (caseback, gasket, crystal, spacer, casing clamps/screws, eccentric dial-foot cams, bare mainplate, steady pins, 15 pressed ruby jewels)
- `keylessCalendar`: 29 (crown, stem, dial, H/M/S hands, motion works, dial washer, keyless works, 3 o'clock calendar ring/plates/jumper/corrector)
- `rotor`: 15 (rotor body, 3-screw ball-bearing hub, slim auto upper/lower bridges, framework screws, reversing wheel `#1488`, aux reverser `#1485/#1514`, reduction & driving wheels)
- `balance`: 18 (balance cock/screw, Etachron regulator & stud holder, balance wheel, staff, roller/impulse jewel, hairspring, stud, hacking lever `#9433`, dual Incabloc sets)
- `pallet`: 5 (pallet bridge/screw, pallet fork & arbor, 2 pallet stones)
- `geartrain`: 25 (separate train & barrel bridges/screws, going train wheels, barrel drum/lid/arbor/slipping mainspring, ratchet/crown/intermediate wheels, click/spring/plate/screw)

---

## 2. Independent Sub-Agent Verification Runs

Two dedicated `horology_auditor` sub-agents were invoked independently before finalizing the JSON, plus targeted parent web-search cross-checks:

1. **BOM & Spec Auditor (`66bd7895-7fa4-442d-b27b-eb9dd49bc5ee`)**
   - Verified core specs: 25.60 mm Ø (26.20 mm flange), 3.60 mm height, 28,800 vph (4 Hz), **51° lift angle**, 42 h power reserve (ETA 2892-A2) vs 42–56 h (Sellita SW300-1 optimized barrel), Tap 10 / 0.90 mm stem (`ETA #401` / `401-842`), hand fittings **1.50 / 0.90 / 0.25 mm**, and official ETA screw numbers (`#5105`, `#5110`, `#5121`, `#5125`, `#5166`, `#5445`, `#5462`, `#5511`, `#51134`, `#51141`, `#51497`, `#52536`, `#52595`).
   - Verified **3-screw ball-bearing rotor hub** (`#1497` + 3× `#51497`), NOT a single central rotor screw.
   - Verified **eccentric dial-foot locking cams (`#144`)**, NOT ETA 2824-2 side clamping screws.
   - Verified **dual-action reversing wheel architecture** (`#1488` + aux reverser `#1485/#1514`), NOT Seiko's "Magic Lever".
   - Flagged crown wheel screw (`#5420`) discrepancy: omitted from ETA's official screw list; watchmakers advised to **inspect head markings (3 radial slashes = LH thread) before torquing**. Integrated honestly into both `benchTip` and step 18 `caution`.
   - **Parent cross-check catch:** The BOM sub-agent described ETA 2892-A2 as *indirect* center seconds. A targeted web cross-check confirmed **ETA 2892-A2 uses *direct* center (sweep) seconds** — corrected before writing the JSON!

2. **Teardown & Rebuild Sequence Auditor (`50531f83-4730-4128-b5e9-646b3ff713ea`)**
   - Verified stem release MUST be performed in the **outermost time-setting / hacking position (Position 2)** with light pressure to avoid keyless collapse.
   - Verified **separate barrel bridge (`#105`) and train wheel bridge (`#110`)**.
   - Verified **stop-seconds / hacking lever (`#9433`)** sits directly beneath the slim automatic winding bridge and must be watched during removal and properly seated on rebuild.
   - Verified modern lubrication cues: **Moebius 9010** (Incabloc cap jewels, escape/4th/3rd pivots), **Moebius 9415** (pallet stones after Epilame), **Moebius HP-1300** (center wheel, barrel arbor, high-torque pivots), **Moebius 9504** (keyless/calendar sliding surfaces, cannon pinion friction), **Lubeta V105** (reversing wheel `#1488` dip), **Klüber P125** (barrel wall braking grease).

---

## 3. Honest Gaps — Unverified Factory-Only Dimensions Left `null`

Per zero-fabrication policy, factory-only drawing dimensions not publicly verified were deliberately left `null` rather than guessed:
- Exact gear tooth counts, pitch diameters, gear modules, and individual pivot lengths/diameters across the going train, keyless works, auto module, and date mechanism.
- Individual screw thread pitches, major diameters, shaft lengths, and head diameters.
- Plate/bridge thicknesses, jewel hole diameters/ODs, Incabloc setting diameters, and axial endshake tolerances.
- Balance wheel outer diameter, inertia, and hairspring wire cross-section dimensions.
- Dial washer OD/ID/thickness and date ring inner/outer diameters.
- Exact per-stone coordinate map for all **25 jewels** in the Sellita SW300-1 and exact **SW300-1 56 h** mainspring thickness/length.
- Exact crown wheel/ratchet screw ETA catalog numbers where omitted from official ETA Technical Communication screw sheets (noted as `ref #5420 — verify` / `ref #5415 — verify`).
- Approximate steady pin count (`6`) is clearly labeled as `(approx. set)`.

---

## 4. Schema & Validation Checks Passed
- Valid single JSON object (UTF-8, **zero BOM**).
- Exact `layer3D`: `hasRotor: true`, `hasChronograph: false`, `hasCalendar: true`, `hasDayWheel: false`, `hasGMTHand: false`, `radiusScale: 0.93`, `thicknessScale: 0.72`, `finish: "nickel"`.
- All `subAssembly`, `imageName`, `cleaningRule`, `recommendedBasket`, `windingType`, `difficulty`, and `finish` values match Swift Codable enums.
- Unique `id` across all 91 parts and 22 steps.
- Sequential `order` `1..22` with zero `stepNumber` keys.

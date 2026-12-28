# Seiko 6R15 / NE15 / 6R35 — Independent Horological Technical Audit

**Caliber ID:** `seiko-6r15`  
**Name:** Seiko 6R15 / NE15 / 6R35 (independent reference; NE15 is the unbranded SII/TMI commercial equivalent of 6R15; 6R35 upgrades to 24 jewels and ~70 h Spron 510 mainspring)  
**Target JSON:** `PalletAndPinion/Resources/Calibers/seiko-6r15.json`  
**Validation Status:** PASSED (`python` strict schema, Swift Codable enum check, UTF-8 no-BOM, unique IDs, zero `stepNumber`, sequential `order` 1..20)

---

## 1. Exact Quantitative Summary

| Metric | Value |
|---|---|
| Total part entries (`parts.length`) | **86** |
| Total physical piece quantity (`sum(quantity)`) | **104** |
| Exact screw count (`PartScrew` sum) | **17** (`specs.screwCountApprox = 17`) |
| Exact ruby jewel count (`jewel`/`stone` entries) | **23** (`specs.jewels = 23`; 22 mapped + 1 honest unmapped delta) |
| Total teardown steps (`steps.length`) | **20** (sequential `order` 1..20) |
| Total troubleshooting entries | **7** |
| Parts with verified public `dimensions` | **7** |
| Parts honestly marked `dimensions: null` (factory-only / unverified) | **79** |
| `layer3D` | `hasRotor: true`, `hasChronograph: false`, `hasCalendar: true`, `hasDayWheel: false`, `hasGMTHand: false`, `radiusScale: 0.96`, `thicknessScale: 1.02`, `finish: "nickel"` |

---

## 2. Sub-Agent Verification Runs

Two independent read-only `horology_researcher` sub-agents were spawned and consulted before writing both files:

1. **BOM & Specs Auditor** (`83ce75a0-99e6-45e2-a3de-796e3209f506`)
   - Verified public dimensions (Ø 27.40 mm overall / Ø 27.00 mm casing × 5.25 mm height), 21,600 vph (3.0 Hz), 53° lift angle, Tap 10 (0.90 mm) winding stem (`351 200`), hand hole fits (Ø 1.50 / 0.89–0.90 / 0.20–0.21 mm), Etachron regulator, dual Diashock shock absorbers, Magic Lever bi-directional winding (`0831 183` / `0831 010`), separate click (`0381 004`), ratchet sliding wheel spring (`0363 184`), RH ratchet wheel screw (`0012 919`), revision differences across 6R15A/B/C/D (e.g., 8 o'clock casing spring), and exact 6R15 vs NE15B/C vs 6R35 deltas (23J ~50 h vs 24J ~70 h Spron 510 + barrel arbor jewel).
2. **Teardown & Rebuild Auditor** (`e59d42ed-b3bc-421d-b508-20ef499d9dd9`)
   - Independently verified the real-world watchmaker teardown and reverse rebuild sequence (caseback/gasket → Position-0 push-button stem release → uncasing with spacer ring → hands → friction-fit dial → hour wheel & dial washer → date guard plate/ring/jumper → date driving/intermediate/corrector wheels → minute wheel & cannon pinion → keyless works & hacking lever → rotor → automatic train bridge, Magic Lever & reduction wheels → controlled Spron 510 mainspring let-down → balance complete → BOTH cock-side and dial-side Diashock shock absorbers → pallet bridge & fork → ratchet wheel, click & ratchet sliding wheel/spring → barrel/train bridge, center wheel bridge & going train with 4th wheel lifted FIRST → barrel/mainspring → bare mainplate inspection).
   - Supplied Seiko-to-Moebius lubrication mapping and 6R15/6R35-specific troubleshooting checks (notably low vertical amplitude, positional variance, dry Magic Lever pawl tips, and ratchet sliding spring hook seating).

---

## 3. Exact Screw Count Breakdown (17 Total in JSON)

| Reference Code | Location | Qty | Thread Direction | Dimensions |
|---|---|---:|---|---|
| `0012 354` (verify rev.) | Rotor central screw | 1 | RH (standard) | `null` |
| `0012 354` | Automatic train bridge | 2 | RH (standard) | `null` |
| `0012 100` | Balance cock | 1 | RH (standard) | `null` |
| `0012 354 / 0012 100` (rev.-dep.) | Pallet bridge | 1 | RH (standard) | `null` |
| `0012 919` | Ratchet wheel | 1 | **RH (standard)** | `null` |
| `0012 420` | Barrel & train wheel bridge | 3 | RH (standard) | `null` |
| `0012 354` | Lower plate / train bridge support | 1 | RH (standard) | `null` |
| `0012 354` | Center wheel bridge | 1 | RH (standard) | `null` |
| `0012 168` | Yoke spring / setting lever jumper | 1 | RH (standard) | `null` |
| `0012 354` | Date indicator guard plate | 4 | RH (standard) | `null` |
| `0012 485` | Date corrector / transmission wheel guard | 1 | RH (standard) | `null` |
| **Total** | | **17** | **All RH** | |

*Revision transparency note:* Official Seiko parts sheets vary across 6R15A/B vs C/D and NE15 revisions (e.g., legacy `0016 705` guard screws on some A/B variants, 1 vs 2 pallet bridge screws, and 3 vs 4 date guard plate screws). Always count and bag the exact screws physically removed during service.

---

## 4. 23-Jewel Mapping & 24J (NE15B/C / 6R35) Delta

| Sub-Assembly | Position | Qty | Status |
|---|---|---:|---|
| `balance` | Upper (cock-side) Diashock hole jewel + cap jewel | 2 | Mapped |
| `balance` | Lower (dial-side) Diashock hole jewel + cap jewel | 2 | Mapped |
| `balance` | Roller jewel (impulse pin) | 1 | Mapped |
| `pallet` | Entry & exit pallet stones | 2 | Mapped |
| `pallet` | Pallet fork upper & lower hole jewels | 2 | Mapped |
| `geartrain` | Center wheel upper & lower hole jewels | 2 | Mapped |
| `geartrain` | Third wheel upper & lower hole jewels | 2 | Mapped |
| `geartrain` | Fourth wheel upper & lower hole jewels | 2 | Mapped |
| `geartrain` | Escape wheel upper & lower hole jewels | 2 | Mapped |
| `geartrain` | Crown / winding wheel support jewel | 1 | Mapped |
| `rotor` | First reduction wheel upper & lower hole jewels | 2 | Mapped |
| `rotor` | Second reduction wheel upper & lower hole jewels | 2 | Mapped |
| `geartrain` | Unmapped 23rd jewel (factory coordinate delta) | 1 | Honestly flagged |
| **6R15 / NE15A Total** | | **23** | |

*24-jewel upgrade note:* Standard **6R15A/B/C/D** and **NE15A** are **23 jewels**. **NE15B/C** and **Seiko 6R35** add a **24th jewel** supporting the barrel arbor to reduce friction under the higher-capacity, thinner/longer ~70 h Spron 510 mainspring.

---

## 5. Honest Disclosure of Unverified / Factory-Only Data

1. **79 of 86 parts have `dimensions: null`** because Seiko/SII does not publicly publish individual internal screw thread pitches, lengths, wheel diameters, pivot gauges, or spring thicknesses. Only verified public dimensions are populated (`mainplate`, `movement-spacer`, `winding-stem`, `crown`, `hour-hand`, `minute-hand`, `seconds-hand`).
2. **Direct-drive center seconds architecture:** Confirmed direct-drive fourth-wheel center seconds passing through a hollow center-wheel tube (NO indirect sweep-seconds pinion and NO sweep-seconds friction spring). We intentionally did NOT fabricate those parts.
3. **Partial 7-digit reference codes:** Where Seiko uses revision-dependent suffixes across 6R15A/B/C/D (e.g., `0201 ***` barrel family, `0221 / 0224 ***` center wheel, `0251 ***` escape wheel, `0273 ***` hour wheel, `0878 ***` date ring), prefixes are documented honestly instead of guessing unverified suffixes.
4. **External case-dependent parts:** Crystal, caseback, gasket, dial, and crown dimensions vary by watch reference and are marked `null` (except Tap 10 / 0.90 mm crown thread).
5. **Coated Spron 510 barrel wall prep:** Whether specific late-revision barrel walls are lubricated with Moebius 8217 braking grease or run factory-dry should be confirmed on the exact revision technical sheet matching the movement stamp.

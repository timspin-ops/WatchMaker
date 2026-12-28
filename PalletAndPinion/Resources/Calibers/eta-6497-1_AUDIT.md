# ETA / Unitas 6497-1 — Horological Technical Audit

**Caliber ID:** `eta-6497-1`  
**Reference Architecture:** Unitas / ETA 6497-1 (16½ lignes, manual-wind, Lépine small seconds at 9 o'clock, zero rotor, zero calendar)  
**Target JSON:** `PalletAndPinion/Resources/Calibers/eta-6497-1.json`

---

## 1. Exact Quantitative Summary

| Metric | Value | Notes |
|---|---|---|
| **Part entries** (`parts.length`) | **78** | Individual BOM line items |
| **Total physical piece quantity** (`sum(quantity)`) | **99** | Accounts for every screw, jewel, spring, pin, washer, hand, gasket, case, dial, bridge, wheel, barrel, and escapement piece |
| **Exact screw count** (`PartScrew` sum) | **17** | 15 movement/dial screws + 2 casing clamp screws (matches `specs.screwCountApprox = 17`) |
| **Exact jewel count** (`Jewel —` sum) | **17** | Matches `specs.jewels = 17` exactly (verified below) |
| **Teardown steps** (`steps.length`) | **16** | Sequential `order` `1..16`, zero `stepNumber` field, includes reverse rebuild oil cues & checks |
| **Troubleshooting entries** | **6** | Real-world 6497-1 failure modes & fixes |
| **JSON validation** | **PASS** | Valid UTF-8 (no BOM), exact Swift Codable schema & enum compliance verified via Python |

---

## 2. Independent Sub-Agent Verification Runs

Two independent `horology-researcher` sub-agents were spawned and consulted prior to finalizing both files:

1. **`6497-1 BOM Auditor`** (`conversationId: 4629725d-894f-4d0f-84c5-aceee178f22d`)
   - Cross-checked the complete BOM, exact 17-jewel breakdown, exact 17-screw list and thread directions, standard ETA part reference numbers, hand hole diameters, mainspring dimensions, stem tap size, ETACHRON regulator architecture, and commonly forgotten components.
2. **`6497-1 Sequence Auditor`** (`conversationId: 667102ce-eaff-4ab5-9378-6a47a1480b6f`)
   - Cross-checked the canonical watchmaker teardown sequence from cased watch to bare mainplate, stem release detent position & screw turn limit, barrel bridge vs. train wheel bridge overlap, cannon pinion support rule, Incabloc servicing order (both sides), pallet fork shellac caution, left-hand crown wheel screw direction, and Moebius lubrication cues.

---

## 3. Exact 17-Jewel Verification (`5 + 2 + 2 + 2 + 2 + 2 + 2 = 17`)

| Location | Qty | Notes |
|---|---|---|
| Balance Incabloc cap jewels / endstones (cock + dial) | 2 | Moebius 9010 micro-dome droplet |
| Balance Incabloc hole jewels & chatons (cock + dial) | 2 | Draws cap jewel oil by capillary |
| Balance impulse (roller) jewel | 1 | Shellac-set ruby pin |
| Pallet fork entry & exit stones | 2 | Shellac-set — Hand Clean Only |
| Pallet fork upper & lower pivot hole jewels | 2 | Pallet bridge `#125` + Mainplate `#100` |
| Escape wheel upper & lower pivot hole jewels | 2 | Train bridge `#110` + Mainplate `#100` |
| Fourth wheel (9h small seconds) upper & lower pivot hole jewels | 2 | Train bridge `#110` + Mainplate `#100` |
| Third wheel upper & lower pivot hole jewels | 2 | Train bridge `#110` + Mainplate `#100` |
| Center wheel upper & lower pivot hole jewels | 2 | Train bridge `#110` + Mainplate `#100` (distinguishes 17-jewel 6497-1 from 15-jewel designs) |
| **TOTAL** | **17** | Exact match |

---

## 4. Exact 17-Screw Verification & Thread Directions

| ETA Ref | Function | Qty | Thread |
|---|---|---|---|
| `ETA 5105` | Barrel bridge screw | 3 | Right-hand |
| `ETA 5110` | Train wheel bridge screw | 2 | Right-hand |
| `ETA 5121` | Balance cock screw | 1 | Right-hand |
| `ETA 5125` (`5125/429`) | Pallet bridge screw | 2 | Right-hand |
| `ETA 5415` | Ratchet wheel screw | 1 | Right-hand |
| `ETA 5420` | **Crown wheel screw** | 1 | **LEFT-HAND (reverse) — turn clockwise to loosen** |
| `ETA 5425` | Click screw | 1 | Right-hand |
| `ETA 5443` | Setting lever screw | 1 | Right-hand (back out 1–1.5 turns max to release stem) |
| `ETA 5445` | Setting lever jumper / set bridge screw | 1 | Right-hand |
| `ETA 5750` (`5750/638`) | Dial foot locking screw | 2 | Right-hand |
| `ETA 5101` (`5101/354`) | Casing clamp screw | 2 | Right-hand |
| **TOTAL** | | **17** | **Click spring `#430` has NO separate screw (recess-seated).** |

---

## 5. Key Corrections Made vs. Legacy `calibers.json` Entry

1. **Screw count corrected:** `screwCountApprox` updated from `13` to **`17`**. Barrel bridge screws corrected from `2` to **`3`** (`ETA 5105`). Added missing setting lever jumper screw (`ETA 5445`).
2. **Crown wheel screw confirmed:** Upgraded from `"Check LH!"` to confirmed **LEFT-HAND (reverse) thread** (`ETA 5420`) — turn clockwise to loosen, counter-clockwise to tighten.
3. **Removed fabricated screw dimensions:** Legacy `calibers.json` contained guessed M-thread/length/head-Ø values (e.g., `M1.00 × 2.20 mm`). All unverified screw dimensions were honestly reset to `null`.
4. **Expanded BOM from ~44 entries to 78 entries (99 individual physical pieces):** Added case middle, caseback, crystal gasket, movement spacer ring, casing clamps (×2), crown, dial plate, dial feet (×2), individual hands with verified tube sizes (Hour `2.00 mm`, Minute `1.15 mm`, Small Seconds at 9h `0.27 mm`), minute wheel post, setting wheel (`ETA 450`), intermediate setting wheel (`ETA 453`), setting lever jumper (`ETA 445`) & screw (`ETA 5445`), barrel lid, mainspring (`ETA 770`), crown wheel core ring (`ETA 422`), ETACHRON regulator/stud holder assembly, balance staff, hairspring collet, double roller, impulse jewel, pallet stones, all 10 train/pallet pressed-in hole jewels, both Incabloc blocks, and bridge steady pins.
5. **Finish preserved per assignment:** `layer3D.finish` set to `"nickel"` (`radiusScale: 1.12`, `thicknessScale: 0.9`, `stemTap: "Tap 7 (1.20 mm)"`).
6. **Teardown sequence expanded & corrected (10 → 16 steps, `order` 1..16):** Added uncasing, Position 2 stem release (1–1.5 turns on `#5443`), casing clamps, hands, dial & dial washer, cannon pinion pull **with train wheel bridge `#110` still installed**, full dial-side keyless/motion works, crown wheel core `#422` & LH screw `#5420`, **train bridge `#110` (covering Center `#201`, Third, Fourth/9h, Escape) removed prior to barrel bridge `#105`**, barrel opening & mainspring winder cue, and bare mainplate inspection. Removed forbidden `stepNumber` field.

---

## 6. Transparent Disclosure: Unverified / Factory-Only Data (`dimensions: null`)

- **Individual screw thread pitches, overall lengths, head diameters, and blade widths:** Factory-only / proprietary ETA drawing data — set to `null` rather than guessing.
- **Exact bridge steady-pin counts & dimensions:** Typical architectural counts are included (`Barrel bridge ×2`, `Train bridge ×2`, `Pallet bridge ×2`, `Balance cock ×1`), with `dimensions: null`.
- **Wheel tooth counts, module, pivot diameters, and jewel hole/outer diameters:** Not verified from unrestricted public sheets — set to `null`.
- **Case, caseback, crystal, gasket, spacer ring, dial dimensions:** Case-dependent (varies across third-party pocket/pilot cases) — set to `null`.
- **Publicly noted stem tap convention note:** Per parent instruction and existing `calibers.json`, `stemTap` is preserved as `"Tap 7 (1.20 mm)"`. (Note: some supplier charts such as Jules Borel/Boley label `1.20 mm` stem thread as `Tap 6`, while others group `1.20 mm` under `Tap 7` — the physical thread diameter `1.20 mm` is universally verified.)
- **Factory torque values (N·cm) and proprietary mainspring alloy curves:** Factory-only and omitted.

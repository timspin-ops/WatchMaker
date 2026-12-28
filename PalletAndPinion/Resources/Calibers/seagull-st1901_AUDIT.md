# Seagull ST1901 (`seagull-st1901`) — Technical & BOM Audit Report

**Caliber:** Tianjin Sea-Gull ST1901 / TY2901 (Venus 175 lineage, manual-wind column-wheel lateral-clutch bi-compax chronograph)  
**Target JSON:** `PalletAndPinion/Resources/Calibers/seagull-st1901.json`  
**Audit Date:** 2026-12-28  
**Legal / IP Status:** Independent reference using factual public horological specifications only. Zero copyrighted PDFs, diagrams, logos, or manufacturer prose copied.

---

## 1. Exact Quantitative Summary
| Metric | Count |
|---|---:|
| Distinct part entries in `parts` | **106** |
| Sum of `quantity` across all `parts` | **142** |
| Total screw entries / screw `quantity` sum | **28 entries / 37 screws** (`specs.screwCountApprox: 37`) |
| `parts` with `dimensions: null` (honest unverified factory-only) | **98** |
| `parts` with `referenceCode: null` | **58** |
| Teardown/rebuild steps (`order` 1..18, zero `stepNumber`) | **18** |
| Troubleshooting entries | **7** |

### Quantity Breakdown by `subAssembly`
| `subAssembly` | Total `quantity` |
|---|---:|
| `chronograph` | 48 |
| `balance` | 9 |
| `pallet` | 6 |
| `geartrain` | 26 |
| `keylessCalendar` (keyless works, motion works, dial & 5 hands) | 25 |
| `mainplate` (plate, 17 ruby hole jewels, case/crystal/crown/clamps) | 28 |
| `rotor` | 0 *(manual-wind — no rotor)* |
| **Total** | **142** |

### Screw Breakdown (37 Total)
- **Chronograph (16):** `column-wheel-screw` (1), `column-wheel-jumper-screw` (1), `operating-lever-screw` (1), `coupling-clutch-spring-screw` (1), `eccentric-clutch-pivot` (1, Venus 8400), `eccentric-clutch-banking` (1, Venus 8401), `eccentric-finger-depth` (1, Venus 8406), `eccentric-minute-jumper` (1, Venus 8407), `blocking-lever-screw` (1), `reset-hammer-screw` (1), `flyback-lever-screw` (1), `chrono-friction-spring-screw` (1), `minute-jumper-screw` (1), `chrono-bridge-screws` (3).
- **Balance (3):** `balance-cock-screw` (1), `swan-neck-micro-screw` (1, swan-neck variant only), `stud-screw` (1).
- **Pallet (2):** `pallet-cock-screws` (2).
- **Geartrain (8):** `barrel-bridge-screws` (3), `ratchet-wheel-screw` (1, **LH reverse thread**), `crown-wheel-screw` (1, **RH standard thread**), `click-screw` (1), `train-bridge-screws` (2).
- **Keyless / Dial (6):** `setting-lever-screw` (1), `setting-lever-jumper-screw` (1), `setting-bridge-screws` (2), `dial-foot-screws` (2).
- **Case / Mainplate (2):** `case-clamp-screws` (2).

---

## 2. Independent Sub-Agent Verification Runs
Three independent `horology_verifier` sub-agents were executed in parallel and their findings cross-checked:

1. **ST1901 Specs & Base BOM Verifier** (`488ce0fd-0854-4f82-a3dc-7a7611967913`)
   - Verified core specs: 31.30 mm OD (13¾ lignes), 6.25 mm total height, 21,600 vph (3 Hz), ~45–50 h power reserve (chrono off), Tap 10 (0.90 mm) stem, non-hacking, manual-wind.
   - Verified jewel count variants: historical Venus 175 = 17J; early 1963 Project 304 ST1901 = 19J ("19 Zuan"); modern standard ST1901 = **21J**; multi-register siblings (ST1902/ST1903) = 22J. Swan-neck regulator adds **0 jewels**.
   - Verified hand hole sizes (with physical-verification warnings): Hour `1.50 mm`, Minute `0.90 mm`, Central Chrono Seconds `0.25 mm`, Small Seconds (9h) & 30-Min Counter (3h) `0.18–0.20 mm`.
   - Verified **ratchet wheel screw = LEFT-HAND thread**, **crown wheel screw = RIGHT-HAND thread**.
   - Verified Chinese Incabloc-style (lyre-spring) shock absorbers on both balance cock and dial-side mainplate.
   - Flagged **push-detent plunger button** for stem release (subsequently cross-verified via direct web search!).

2. **ST1901 Chrono Mechanism Verifier** (`955c2d91-ea81-4b34-8f04-e0e300f835b2`)
   - Independently confirmed **7-pillar, 14-tooth column wheel** (Venus `8070`), NOT 8 or 9 pillars.
   - Confirmed **single dual-arm (Y-profile) reset hammer** (`8220`), NOT two separate hammers.
   - Confirmed all **4 documented Venus 175 eccentric screws**: `8400` (clutch pivot), `8401` (clutch banking/depth), `8406` (minute-driving finger depth), `8407` (minute-recording jumper).
   - Provided verified Ebauches SA Venus 175 lineage reference codes for chronograph levers, springs, runners, driving wheel (`8060`), friction spring (`8290`), minute-recording wheel (`8100`), 30-min counter (`8020`), minute jumper (`8270`), fly-back release lever (`8180`), and upper chronograph bridge (`8500 / 8505`).

3. **ST1901 Teardown & Rebuild Verifier** (`780ccbef-faf0-4cb7-baa1-c068edfcac61`)
   - Verified exact top-down teardown & reverse rebuild sequence, starting with functional check and safe mainspring let-down, top-down 5-hand removal, tension-spring-first chrono teardown, shellac protection for pallet fork & balance assembly, dry heart cams/hammer faces, and manual-wind barrel lubrication (Moebius 8200 / dry pre-lubed — **NO** automatic braking grease `8217`).
   - Flagged vintage Venus 175 caution that certain operating/fly-back lever screws occasionally used left-hand threads — added as gentle-torque bench tips in JSON.
   - **Discrepancy resolved:** Sub-agent 3 initially described a threaded setting-lever screw release; a direct verification web search confirmed modern **ST1901 uses a push-detent / dimpled plunger button** (crown fully IN) for stem release, while retaining a dial-side pivot/retaining screw for the setting lever itself. JSON reflects the verified push-detent procedure.

---

## 3. Honest Gaps & Unverified Factory-Only Items
The following items are **not** publicly published on an official English Tianjin Sea-Gull technical sheet and are intentionally left `null` or explicitly flagged rather than fabricated:
- **Official factory lift angle:** Not factory-published. Timegrapher practice widely uses **48°–52°** (`52` entered in `specs.liftAngleDeg`); historical Venus 175 references cite 42°–45°.
- **Modern Sea-Gull internal ST1901 part SKU matrix:** Only historical **Venus 175 Ebauches SA** lineage codes are publicly verified (`401`, `410`, `225`, `8000`, `8020`, `8060`, `8070`, `58070`, `8080`, `8100`, `8140`, `8180`, `8200`, `8220`, `8270`, `8290`, `8320`, `8335`, `8340`, `8345`, `8350`, `8355`, `8400`, `8401`, `8406`, `8407`, `8500/8505`). Modern Tianjin internal tolerances are not guaranteed 1:1 interchangeable with vintage Venus parts.
- **Individual component dimensions (98 `null` entries):** Wheel/pinion diameters, lever thicknesses, screw thread pitches/lengths, steady-pin diameters, subdial center spacing, and pinion heights are not publicly cataloged.
- **Modern ST1901 mainspring factory SKU:** Venus 175 reference (`~1.60 × 0.130 × 420–430 mm`) is noted in `referenceCode`, but physical measurement of the specific ST1901 barrel/spring is recommended before ordering.
- **Proprietary shock absorber part code:** Chinese Incabloc-style (lyre-spring) assembly; exact factory code unverified.
- **Batch eccentric count:** All 4 Venus 175 eccentrics (`8400`, `8401`, `8406`, `8407`) are itemized; verify physically on your specific ST1901 production batch.
- **Total factory screw count:** No official published Sea-Gull total; `37` reflects our itemized BOM (including the optional swan-neck micrometer screw).
- **Case-dependent parts:** Pushers, tubes, springs, C-clips, O-rings, dial, crystal, caseback, crown, and spacer ring vary by watch manufacturer.

---

## 4. Schema & Validation Verification
- Valid JSON, **zero UTF-8 BOM**
- Single object matching Swift `Codable` caliber schema
- `layer3D`: `hasRotor: false`, `hasChronograph: true`, `hasCalendar: false`, `hasDayWheel: false`, `hasGMTHand: false`, `radiusScale: 1.04`, `thicknessScale: 1.24`, `finish: "nickel"`
- All enum values validated (`windingType`, `difficulty`, `finish`, `subAssembly`, `imageName`, `cleaningRule`, `recommendedBasket`)
- Sequential `order` fields `1..18` with zero `stepNumber` fields
- Zero duplicate part IDs or step IDs
- Python re-validation passed after syncing `specs.screwCountApprox` to `37`.

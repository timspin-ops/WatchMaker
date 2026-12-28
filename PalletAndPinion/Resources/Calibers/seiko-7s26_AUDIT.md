# Seiko 7S26 — Technical Audit & BOM Verification Report

**Caliber ID:** `seiko-7s26`
**Output File:** `PalletAndPinion/Resources/Calibers/seiko-7s26.json` (56,476 bytes, UTF-8, no BOM)
**Compatibility Framing:** Compatible with Seiko 7S26 (A / B / C) automatic day-date architecture (independent reference — no manufacturer affiliation or copied prose/diagrams).

---

## 1. Quantitative Audit Summary

| Metric | Value |
| :--- | :---: |
| **Part entries (`parts.length`)** | **70** |
| **Total physical piece quantity (`sum(quantity)`)** | **90** |
| **Exact screw count (`PartScrew` quantity sum)** | **14** (matches `specs.screwCountApprox: 14`) |
| **Mapped ruby jewels (verified sum)** | **21** (matches `specs.jewels: 21`) |
| **Parts with publicly verified `dimensions`** | **6** |
| **Parts with `dimensions: null` (factory-only / unverified)** | **64** |
| **Teardown / reverse rebuild steps (`steps.length`)** | **14** (sequential `order` 1..14, zero `stepNumber`) |
| **Troubleshooting entries (`troubleshooting.length`)** | **7** |

### Piece Quantity by Sub-Assembly
- `rotor`: **10** pieces
- `balance`: **14** pieces
- `pallet`: **7** pieces
- `geartrain`: **26** pieces
- `mainplate`: **8** pieces
- `keylessCalendar`: **25** pieces
- `chronograph`: **0** pieces
- **Total:** `10 + 14 + 7 + 26 + 8 + 25 = 90` pieces

---

## 2. Independent Sub-Agent Verification Runs

Two dedicated `horology_researcher` sub-agents were spawned and cross-checked before finalizing the JSON:

1. **BOM & Specs Researcher** (`32cb734a-35ce-4b02-9dab-c77e5bbc91c1`)
   - Verified core dimensions (27.40 mm outside Ø, 4.90 mm height, 21 jewels, 21,600 vph, 3 Hz, 53° lift angle, ~41 h power reserve, Tap 10 / 0.90 mm stem, hand tubes 1.50 / 0.90 / 0.20 mm, mainspring service log size 0.95 × 0.12 × 400 × 10.5 mm).
   - Verified **thread directions**:
     - **Second reduction wheel screw (`0012 539`)**: **LEFT-HAND (reverse) thread** (clockwise to loosen).
     - **Ratchet wheel screw (`0012 919`)**: **RIGHT-HAND (normal) thread** (counter-clockwise to loosen).
   - Confirmed **absent-by-design** parts (no manual winding pinion, no hacking lever, no crown wheel, no crown wheel screw, no dial foot screws).
   - Verified **21-jewel mapping** and **7S26A vs 7S26B vs 7S26C** revisions.
   - Verified **date dial guard screw layout** (4 screws total: 3× `0012 354` + 1× `0016 705` on A/B; 4× standardized on C) and **single pallet cock screw** (`0012 354`).

2. **Teardown Sequence Researcher** (`3f3bc7c2-1138-4f4e-bf98-393c4d9eceee`)
   - Verified real-world teardown sequence from auto-only power let-down (no manual winding!) → **Pos. 0 push-button stem release** → uncasing → hands → friction-fit dial removal (NO dial foot screws) → day wheel C-clip (`0963 300`) & day star → date dial guard (4 screws) & plastic calendar wheels → motion/keyless works → rotor, reduction holder, Magic Lever & reduction wheels (LH screw `0012 539`) → balance cock & balance wheel → cock & dial-side **Diashock** service → pallet cock (1 screw) & pallet fork → ratchet wheel (RH screw `0012 919`), combined barrel/train bridge & center wheel bridge → barrel/mainspring slipping bridle → bare mainplate inspection.
   - Verified Seiko-to-Moebius lubrication mapping (9010, HP-1300, 9415, 9504, 8200/8217, and strictly dry zones including plastic calendar wheels, pallet pivots, and hairspring).
   - Flagged key watchmaker pitfalls (stripped plastic day-date corrector wheel `0737` from quick-setting between 9 PM–3 AM, launching `0963 300` C-clip & `0388 070` spring, A/B vs C date wheel incompatibility, Etachron stud confusion on B/C).

---

## 3. Major Corrections Made vs. Legacy `calibers.json` Entry

| Legacy `calibers.json` Error | Audited Correction |
| :--- | :--- |
| Included bogus `crown-screw` ("Many Swiss calibers use a LEFT-HAND thread") | **Removed.** 7S26 has no crown wheel or crown wheel screw; instead clearly documented LH screw `0012 539` (2nd reduction wheel) vs RH screw `0012 919` (ratchet wheel). |
| Included `setting-lever-screw` ("screw-detent calibers") | **Replaced** with accurate **push-button release dimple** on setting lever `0383 070` (Pos. 0 only). |
| Included `dial-foot-screw` (`2× M0.60 × 1.10 mm`) | **Removed.** 7S26 dial feet friction-fit into the plastic movement spacer ring. |
| Listed `3×` date cover screws with fabricated dimensions | **Corrected to 4 screws:** `3× 0012 354` + `1× 0016 705` (distinct corner on 7S26A/B; standardized on 7S26C), `dimensions: null`. |
| Listed separate barrel bridge + train bridge (3 + 3 = 6 screws) | **Corrected** to **combined Barrel & Train Wheel Bridge** (3× `0012 420`) + **separate Center Wheel Bridge** (1× `0012 354` family). |
| Listed fabricated screw dimensions across nearly every screw | **Cleared to `null`** where not publicly verified — zero fabricated numbers. |
| Listed legacy `stepNumber` field and out-of-order `order` values | **Removed `stepNumber`** completely; rebuilt **14 sequential steps (`order` 1..14)**. |
| Listed generic Swiss click/click-spring/click-screw | **Removed** manual-wind click assembly; documented holding action via Magic Lever / pawl lever. |
| Missing 7S26A vs 7S26B/C regulator & Etachron differences | **Documented** in `regulator-stud`, `balance-cock` references, and Step 9. |
| Missing 21-jewel mapping & upper train cap jewels | **Mapped honestly to exact 21 jewels** across rotor (2), balance (5), pallet (4), train hole (8), and upper train cap jewels (2). |

---

## 4. Exact 21-Jewel Mapping

| Location | Jewel Type | Qty |
| :--- | :--- | :---: |
| Balance (Cock & Dial Sides) | Diashock Cap Jewels (endstones) | 2 |
| Balance (Cock & Dial Sides) | Diashock Hole Jewels (chatons) | 2 |
| Balance Roller Table | Impulse / Roller Jewel | 1 |
| Pallet Fork | Entry & Exit Pallet Stones | 2 |
| Pallet Cock & Mainplate | Pallet Pivot Hole Jewels | 2 |
| Center, 3rd, 4th & Escape Wheels | Upper & Lower Hole Jewels | 8 |
| Third & Escape Wheels | Upper Train Cap Jewels (`0011 221` family) | 2 |
| Automatic Reduction / Arbor | Pressed Ruby Hole Jewels | 2 |
| **Total Verified** | | **21** |

*(Note: Oscillating weight ball bearing uses steel balls, NOT ruby jewels.)*

---

## 5. Exact Screw Inventory (14 Verified Core Screws)

| Screw | Qty | Reference / Part # | Thread |
| :--- | :---: | :--- | :--- |
| Rotor Bearing Screw | 1 | Unverified exact # | RH |
| Reduction Wheel Holder / Auto Bridge Screw | 1 | Unverified exact # | RH |
| Second Reduction Wheel Screw | 1 | `0012 539` | **LH (Reverse!)** |
| Balance Cock Screw | 1 | `0012 420` / `0012 168` | RH |
| Pallet Cock Screw | 1 | `0012 354` | RH |
| Barrel & Train Wheel Bridge Screws | 3 | `0012 420` | RH |
| Center Wheel Bridge Screw | 1 | `0012 354` family | RH |
| Ratchet Wheel Screw | 1 | `0012 919` | **RH (Normal)** |
| Date Dial Guard Screw A | 3 | `0012 354` | RH |
| Date Dial Guard Screw B (A/B only; standardized on C) | 1 | `0016 705` | RH |
| **Total** | **14** | | |

---

## 6. Transparent List of Unverified / Factory-Only Data

The following details could **not** be verified from public, non-proprietary horological sources and were intentionally left `null` or flagged rather than fabricated:
- Individual screw thread pitches, lengths, head diameters, and blade widths (64 of 70 part entries have `dimensions: null`).
- Individual wheel/pinion diameters, tooth counts, pivot lengths, and jewel bore diameters/tolerances.
- Exact Seiko factory part numbers for the central rotor screw, reduction wheel holder screw, dial washer, plastic movement spacer ring, and day star disc language variants.
- Full 7-digit part numbers for the third wheel (`023 070` family) and escape wheel (`025 300` family).
- Whether any specific 7S26A/B/C sub-variant carries a second center wheel bridge screw (1 screw is reflected here per public service logs; confirm visually on physical movement).

---

## 7. Validation Check

Validated with Python (`validate_7s26.py`):
- JSON parses cleanly, single top-level object, **zero UTF-8 BOM**.
- Exact Swift `Codable` field sets on root, `specs`, `layer3D`, `parts`, `steps`, and `troubleshooting`.
- All enums valid (`windingType`, `difficulty`, `finish`, `subAssembly`, `imageName`, `cleaningRule`, `recommendedBasket`).
- Sequential `order` 1..14, zero `stepNumber` keys.
- `screw_qty == specs.screwCountApprox == 14`.
- Zero accidental manual-wind / hacking / Swiss crown-wheel / dial-foot-screw parts present.

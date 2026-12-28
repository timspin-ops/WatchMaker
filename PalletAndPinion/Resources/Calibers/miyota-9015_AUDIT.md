# Miyota 9015 — Horological Technical Audit Report

**Caliber ID:** `miyota-9015`  
**Output File:** `PalletAndPinion/Resources/Calibers/miyota-9015.json`  
**Compatibility Framing:** Compatible with Miyota 9015 slim hi-beat automatic architecture (independent reference). No copyrighted manufacturer PDFs, diagrams, logos, or prose copied.

---

## 1. Exact Quantitative Summary

| Metric | Value |
| --- | ---: |
| **Part Entries** | **85** |
| **Total Piece Quantity (`sum(quantity)`)** | **116** |
| **Screw Entries (`imageName: "PartScrew"`)** | **12** |
| **Total Screw Quantity** | **23** *(includes 2 case-specific casing clamp screws; 21 movement/dial screws — see §5 caveats)* |
| **Teardown / Reverse Rebuild Steps** | **18** (`order` 1..18 sequential; zero `stepNumber`) |
| **Troubleshooting Entries** | **7** |
| **Entries with `dimensions: null`** | **72** *(factory-only measurements not fabricated)* |
| **UTF-8 BOM / JSON Parse** | Clean UTF-8 (no BOM), validated via Python |

### Parts Breakdown by Sub-Assembly

| Sub-Assembly | Part Entries | Piece Quantity |
| --- | ---: | ---: |
| `rotor` | 10 | 14 |
| `balance` | 15 | 19 |
| `pallet` | 6 | 8 |
| `geartrain` | 20 | 35 |
| `keylessCalendar` | 25 | 28 |
| `mainplate` | 9 | 12 |
| **Total** | **85** | **116** |

### Cleaning Rule Distribution

| Cleaning Rule | Part Entries |
| --- | ---: |
| `Ultrasonic Safe` | 31 |
| `Hand Clean Only — No Ultrasonic!` | 28 |
| `Fine Mesh Basket` | 26 |

---

## 2. Independent Sub-Agent Verification Runs

Two independent `horology_researcher` sub-agents were spawned and cross-checked before finalizing the JSON:

1. **Miyota 9015 BOM Researcher** (`90963a28-a321-4d2b-86a7-3f0843d817b3`)
   - Verified public specifications: 11½′′′, Ø26.00 mm overall / Ø25.60 mm casing, **3.90 mm** bare movement height (~5.98–6.00 mm total w/ cannon pinion), **24 jewels**, **28,800 vph (4 Hz)**, **42+ h** power reserve, **51° lift angle**, winding stem `#065-A05` (std.) / `#065-A25` (24.0 mm long) Tap 10 (0.90 mm), unidirectional **clockwise** winding (viewed from caseback).
   - **Confirmed Direct-Drive Center Seconds** (unlike the older Miyota 8215's indirect side-branch off the third wheel with friction spring). The 9015 drives sweep seconds directly inside the primary gear train through the hollow center wheel pinion.
   - Verified hand hole diameters: **Hour Ø1.52 mm / Minute Ø1.00 mm / Seconds Ø0.17 mm**, catching the common legacy-8215 cross-reference ambiguity (0.90 mm minute).
   - Verified OEM public part codes: rotor `119-A26` (alt. `119-A70`), balance complete `039-991` (alt. `039-993`), pallet fork `035-701` (alt. `035-702`), sealed barrel complete `001-992`, hacking brake lever `269-402`, hacking operating lever `257-152`, setting wheel `076-751`, cannon pinion `028-A16`, date disc `108-L3XX`, date jumper `109-875`, date corrector wheels `087-A71/A72/A75`, corrector lever spring `903-A17`, date indicator maintaining plate / hour wheel spring `176-A04`.
   - Caught common misconceptions to eliminate: **no Seiko "Magic Lever"**, **no single central rotor screw** (uses **3 small screws**), **no setting lever screw** (uses a push-button detent dimple), **no day wheel** (date only), and **combined barrel & train wheel bridge** (single large bridge).

2. **Miyota 9015 Service Sequence Researcher** (`8bc6605e-1eda-4b24-a250-3b097152094f`)
   - Verified the **push-button stem release position**: crown must be **pushed FULLY IN (normal winding position)** before gently pressing the detent dimple — pressing in the 2nd-click time-setting position risks uncoupling/jamming the keyless works.
   - Verified power let-down ordering: the **rotor (3× `#923-999`) and slim top-mounted automatic winding bridge must be removed FIRST** to expose the ratchet wheel (`#059-805`) and click (`#060-551`) for safe mainspring power let-down before unscrewing the combined barrel & train bridge.
   - Verified **hacking lever clearance** before lifting or seating the balance cock (`#923-998`).
   - Verified **Citizen Parashock** uses a circular/wire retaining spring rather than a hinged Incabloc lyre clip.
   - Verified **side-edge dial fixing screws** (`#929-808`, ×2), pallet bridge screws (`#922-820`, ×2), click spring (`#090-A15`), plastic spacer ring (`#500-00228`), **no factory clear plastic film** over the metal calendar maintaining plate, and the official **8:30 PM – 2:00 AM** date no-change window.
   - Verified modern Moebius hi-beat lubrication guidance (`9010`, `9415`, `HP-1300`, `9504`, `8200`, `8217` sliding-bridle braking grease) and Hand-Clean Only exclusions.

---

## 3. Schema Normalization vs. Legacy `calibers.json`

- `layer3D.finish` normalized from `"rhodium"` (in legacy `calibers.json`) to `"nickel"` to satisfy the strict Swift Codable schema enum (`"nickel" | "brass" | "slate"`).
- `layer3D` flags preserved exactly: `hasRotor: true`, `hasChronograph: false`, `hasCalendar: true`, `hasDayWheel: false`, `hasGMTHand: false`, `radiusScale: 0.93`, `thicknessScale: 0.78`.
- `steps` expanded from 12 out-of-order legacy steps to **18 sequential steps (`order` 1..18)** with zero `stepNumber` fields.
- `parts` expanded from 55 legacy entries to **85 entries (116 pieces)**.
- `specs.screwCountApprox` updated from `20` to `23` to match the exact sum of all `PartScrew` entries in this JSON (21 movement/dial screws + 2 case-specific casing clamp screws).

---

## 4. Honest 24-Jewel Accounting

Miyota officially specifies **24 jewels** but does **not** publish an official factory line-item diagram guaranteeing every individual jewel's bridge/plate location across all production batches. Our BOM accounts for all 24 transparently:

| Location | Jewels | Status |
| --- | ---: | --- |
| Balance roller impulse pin (ruby pin) | 1 | Publicly documented |
| Parashock balance cap jewels / endstones (upper & lower) | 2 | Publicly documented |
| Parashock balance hole jewel chatons (upper & lower) | 2 | Publicly documented |
| Pallet fork stones (entry & exit) | 2 | Publicly documented |
| Pallet staff pivot hole jewels (upper & lower) | 2 | Publicly documented |
| Escape wheel & core train hole jewels (escape 2 + center/3rd/4th 6) | 8 | Publicly documented |
| Additional pressed ruby jewels (auto/barrel/train distribution) | 7 | **Factory-only map unpublished** |
| **Total** | **24** | **Official Miyota spec** |

---

## 5. Honestly Unverified / Factory-Only Data (Never Fabricated)

The following items are **not publicly published** in Miyota's official 9015 spec sheet and are therefore marked `"dimensions": null` or explicitly labeled as unverified/approximate:

1. **All internal screw dimensions** (thread pitch, shank length, head diameter, blade width) — none fabricated.
2. **Exact factory screw counts** on three bridges where public listings omit a complete bill of fasteners: slim automatic bridge (2 approx.), combined barrel/train bridge (3 approx.), keyless retaining plate (2 approx.), calendar maintaining plate (3 approx.).
3. **OEM part numbers** for several individual wheels/bridges/screws (e.g., auto bridge & reduction wheels, balance cock, pallet bridge, combined barrel/train bridge, center/third/fourth/escape wheels, ratchet/crown/click/bridge screws, yoke/yoke spring/sliding pinion/winding pinion, date driving wheel).
4. **Crown wheel / ratchet wheel screw thread direction drawing:** Modern Japanese Miyota 9-series production is understood by watchmakers to use standard right-hand threads (unlike many Swiss calibers), but an official factory screw thread drawing was not publicly verified. Both steps and bench tips instruct testing torque gently first.
5. **Exact bridge assignment of the remaining 7 of 24 ruby jewels** (see §4).
6. **Official Miyota proprietary factory oil-point diagram:** Moebius lubricants listed in `oilType` / `rebuildOilCue` follow standard independent watchmaking practice for 28,800 vph automatic calibers.
7. **Loose mainspring / barrel dimensions:** Miyota supplies the barrel, lid, arbor, and sliding-bridle mainspring as a single sealed assembly (`#001-992`); they are broken out logically for anatomical completeness with clear reference notes.
8. **Legacy 8215 vs. 9015 minute hand hole diameter:** Modern 9-series catalogs specify Ø1.00 mm (some legacy 8215 cross-refs show 0.90 mm); always verify hand-tube fit before pressing.

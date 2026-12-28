# Miyota 9039 — Horological Technical Audit Report

**Caliber ID:** `miyota-9039`  
**Output File:** `PalletAndPinion/Resources/Calibers/miyota-9039.json`  
**Compatibility Framing:** Compatible with Miyota 9039 slim no-date hi-beat automatic architecture (independent reference). No copyrighted manufacturer PDFs, diagrams, logos, or prose copied.

---

## 1. Exact Quantitative Summary

| Metric | Value |
| --- | ---: |
| **Part Entries** | **86** |
| **Total Piece Quantity (`sum(quantity)`)** | **117** |
| **Screw Entries (`imageName: "PartScrew"`)** | **12** |
| **Total Screw Quantity** | **24** *(22 movement/dial screws + 2 optional case-specific casing clamp screws — see §5 caveats)* |
| **Teardown / Reverse Rebuild Steps** | **18** (`order` 1..18 sequential; zero `stepNumber`) |
| **Troubleshooting Entries** | **7** |
| **Entries with `dimensions: null`** | **63** *(factory-only measurements not fabricated)* |
| **UTF-8 BOM / JSON Parse** | Clean UTF-8 (no BOM), validated via Python |

### Parts Breakdown by Sub-Assembly

| Sub-Assembly | Part Entries | Piece Quantity |
| --- | ---: | ---: |
| `rotor` | 13 | 16 |
| `balance` | 16 | 16 |
| `pallet` | 8 | 11 |
| `geartrain` | 21 | 40 |
| `keylessCalendar` *(no-date keyless + motion works only)* | 11 | 11 |
| `mainplate` | 17 | 23 |
| **Total** | **86** | **117** |

### Cleaning Rule Distribution

| Cleaning Rule | Part Entries |
| --- | ---: |
| `Ultrasonic Safe` | 36 |
| `Fine Mesh Basket` | 20 |
| `Hand Clean Only — No Ultrasonic!` | 30 |

---

## 2. Independent Sub-Agent Verification Runs

Two independent `horology-researcher` sub-agents were spawned and cross-checked before finalizing the JSON, plus one targeted follow-up web verification resolving a minor part-code discrepancy:

1. **BOM & Specs Auditor** (`689ef8a4-d312-41c9-8e3b-c650191021ff`)
   - Verified public specifications: 11½′′′, Ø26.00 mm overall / Ø25.60 mm casing, **3.90 mm** bare movement height (~5.64 mm total with lower no-date hand stack), **24 jewels**, **28,800 vph (4 Hz)**, **42+ h** power reserve, **51° lift angle**, winding stem `#065-A05` (std.) / `#065-A25` (24.0 mm long) Tap 10 (0.90 mm), unidirectional **clockwise** winding (viewed from caseback).
   - Verified Miyota **9039-specific** OEM spare codes distinct from the date-equipped 9015: rotor `119-B02`, rotor screws `923-999` (×3), cannon pinion with driving wheel `028-A49`, hour wheel `075-B28`, center wheel & pinion `012-A43`, fourth wheel & pinion `023-A59`, dial spacer `212-A47`, combined barrel & train wheel bridge `701-J09`.
   - Verified shared Miyota 9-series codes: balance complete `039-993`, balance bridge `710-204`, stud screw `927-020`, Parashock upper cap jewel `094-010`, lower cap jewel `094-040`, spiral spring & hole jewel pair `098-090`, pallet fork `035-702`, pallet bridge `708-091`, escape wheel `032-991`, hacking brake lever `269-402`, operating lever `257-152`, barrel complete `001-992`, ratchet wheel `059-805`, click `060-551`, click spring `903-A15`, crown wheel `058-502`, center wheel bridge `702-201`, third wheel `017-A11`, automatic guard `117-354`, manual guard `117-361`, reduction wheels `088-254`/`088-252`/`088-253`/`138-252`, spring clip `115-101`, reversing wheel `141-251`, ratchet sliding wheels `087-B08`/`087-C03`, keyless parts `063-351`/`064-991`/`076-751`/`071-999`/`067-995`/`906-A12`/`077-998`, minute wheel `072-998`, hour wheel guard `176-A04`, dial washer `078-400`, dial screws `929-808`, spacer `500-00228`, optional casing clamps `082-060` & screws `924-752`.
   - Confirmed hand hole diameters: **Hour Ø1.52 mm / Minute Ø1.00 mm / Seconds Ø0.17 mm**.
   - Confirmed **no date ring, no date jumper, no date driving wheel, no date maintaining plate, no ghost date crown position, and no Seiko Magic Lever**.

2. **Teardown Sequence Auditor** (`1ec1e725-abb5-438a-adec-07c44bc8c11c`)
   - Verified **Pos 0 stem release** rule (crown pushed FULLY IN before pressing detent dimple — pressing in Pos 1 risks uncoupling the yoke from the sliding pinion).
   - Verified mandatory **power let-down** ordering after removing the 3-screw rotor (`923-999`) and automatic guard (`117-354`) to expose ratchet wheel (`059-805`) and click (`060-551`).
   - Verified hacking brake lever (`269-402`) clearance check before lifting/seating balance bridge (`710-204`).
   - Verified Citizen **Parashock** circular wire spring lateral unlatching (never pry vertically).
   - Verified combined barrel & train wheel bridge (`701-J09`) flat-drop checkpoint before tightening screws (`923-998`).
   - Verified 9039's slimmer **1.75 mm** hand-stack height vs. 9015's **2.10 mm**, plus >= 0.40 mm dial/crystal clearances.
   - Verified Moebius lubrication cues (`9010`, `9415`, `9504`, `HP-1300`, `8200`/`8217`) and strict Hand-Clean Only exclusions.

3. **Targeted Cross-Check Resolution (Discrepancy Caught & Fixed)**
   - The second sub-agent initially cited `023-A21` for the fourth wheel; independent verification via public Boley catalog listings confirmed **`023-A59`** is the **Miyota 9039** (no-date) fourth wheel and pinion, while `023-A21` belongs to the date-equipped **Miyota 9015**. Used `023-A59`.
   - Ratchet wheel confirmed as **`059-805`** (with `059-802` noted as an alternate/earlier 9-series revision).

---

## 3. Schema & `layer3D` Alignment

- `id`: `"miyota-9039"`
- `layer3D`: `hasRotor: true`, `hasChronograph: false`, `hasCalendar: false`, `hasDayWheel: false`, `hasGMTHand: false`, `radiusScale: 0.93`, `thicknessScale: 0.78`, `finish: "nickel"`
- `windingType`: `"Automatic"` | `difficulty`: `"Intermediate"`
- `steps`: **18 sequential steps (`order` 1..18)**, zero `stepNumber` fields.
- `specs.screwCountApprox`: `24` (exact sum of all `PartScrew` quantities in this file).

---

## 4. Honest 24-Jewel Accounting

Miyota specifies **24 jewels** officially but does **not** publish a factory line-item map naming all 24 individual ruby coordinates across all production batches:

| Location | Jewels | Status |
| --- | ---: | --- |
| Balance roller impulse pin (ruby pin) | 1 | Publicly documented |
| Parashock upper cap jewel (`094-010`) & hole jewel | 2 | Publicly documented |
| Parashock lower cap jewel (`094-040`) & hole jewel | 2 | Publicly documented |
| Pallet fork stones (entry & exit) | 2 | Publicly documented |
| Pallet staff hole jewels (upper & lower) | 2 | Publicly documented |
| Core train & escape hole jewels (escape 2 + 4th 2 + 3rd 2 + center 2) | 8 | Publicly documented |
| Additional pressed ruby jewels (auto reduction/reversing &/or barrel arbor) | 7 | **Factory-only map unpublished** |
| Rotor hub (`119-B02` steel ball bearing) | 0 | Verified (no jewels in rotor bearing) |
| **Total** | **24** | **Official Miyota 9039 spec** |

---

## 5. Honestly Unverified / Factory-Only Data (Never Fabricated)

1. **All internal screw dimensions** (thread pitch, shank length, head diameter, slot width) — marked `dimensions: null`.
2. **All gear tooth counts, module, pitch diameters, pivot diameters, and mainspring strip dimensions** — marked `dimensions: null`.
3. **Automatic train wheel guard screw code ambiguity:** Public distributor tables list both `930-701` and `927-020` in overlapping slots near the automatic guard / stud screw. Documented explicitly on `miyota-9039-auto-guard-screw` without fabricating certainty.
4. **Standalone bare mainplate part number** — not offered as a standard spare part in Miyota's public 9039 list.
5. **Exact bridge assignment of the remaining 7 of 24 ruby jewels** (see §4).
6. **Proprietary factory Citizen oil-point chart** — Moebius grades listed reflect standard independent watchmaking practice for 28,800 vph automatic calibers.
7. **Loose mainspring / barrel sub-components:** Miyota sells `001-992` as a sealed barrel complete; drum, lid, arbor, and mainspring are itemized logically for anatomical completeness.

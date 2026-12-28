# Landeron 48 / 248 (`landeron-48`) — Independent Technical Audit

## 1. File & Validation Summary
- **Output JSON:** `PalletAndPinion/Resources/Calibers/landeron-48.json` (77,314 bytes, UTF-8, **zero BOM**)
- **Output Schema:** Single JSON object matching Swift `Codable` specification
- **`layer3D`:** `hasRotor: false`, `hasChronograph: true`, `hasCalendar: false`, `hasDayWheel: false`, `hasGMTHand: false`, `radiusScale: 1.04`, `thicknessScale: 1.24`, `finish: "nickel"`
- **Exact Part-Entry Count:** **102 entries**
- **Exact Sum of `quantity`:** **127 physical components**
- **Exact Screw Count (`PartScrew` sum):** **32** (`screwCountApprox: 32`)
- **Teardown / Rebuild Steps:** **20** (sequential `order` 1..20; zero `stepNumber` field)
- **Troubleshooting Entries:** **8**
- **Validation:** Python reloaded JSON, confirmed zero BOM, unique IDs, valid enums (`subAssembly`, `imageName`, `cleaningRule`, `recommendedBasket`), non-null `referenceCode` strings on every part, and `null` for unverified factory-only dimensions.

### Sub-Assembly Breakdown
| `subAssembly` | Entries | Total `quantity` |
|---|---:|---:|
| `chronograph` | 35 | 44 |
| `mainplate` (incl. jewels, dial, 5 hands, case BOM) | 21 | 34 |
| `geartrain` (incl. barrel & winding) | 19 | 21 |
| `keylessCalendar` (keyless & motion works; no calendar) | 14 | 14 |
| `balance` | 9 | 10 |
| `pallet` | 4 | 4 |
| **Total** | **102** | **127** |

---

## 2. Core Public Specifications & Exact 17-Jewel Breakdown
- **Diameter:** 31.00 mm nominal / 31.5 mm Dm (13.75''')
- **Height:** 6.20 mm
- **Beat Rate:** 18,000 vph (2.5 Hz)
- **Power Reserve:** ~41–42 h
- **Lift Angle:** 42°
- **Stem (`#401`):** Tap 10 (0.90 mm, Ofrei `200/1493`) common; Tap 6 (1.20 mm, Ofrei `200/1384`) & Tap 9 also exist across vintage batches — measure donor stem before ordering.
- **Mainspring (`#770`, GR `#3530` ref):** 1.35 mm (H) × 0.14–0.145 mm (T) × 360–380 mm (L), Ø 12.0 mm nominal barrel.
- **Hand Hole Sizes:** Hour 1.85 mm (1.80–1.85), Minute 1.30 mm, Small Sec (9h) 0.20 mm, Central Chrono Sec 0.25 mm (0.22–0.27), 30-Min Counter (3h) 0.27 mm (0.20–0.27).
- **Hacking / Hand-Winding:** `hacking: false`, `handWinding: true`.
- **Unique Pusher Logic:** **2 o'clock = Start ONLY** (pressing again does NOT stop or pause); **4 o'clock = Stop AND Reset** in a single press.

### Exact 17-Jewel Breakdown (All 17 in Base Timekeeping Movement)
| Location | Jewel Count |
|---|---:|
| Balance hole jewels (upper & lower) | 2 |
| Balance cap jewels / endstones (Incabloc on L248; `#330` plates on early L48) | 2 |
| Roller / impulse jewel (`#730`) | 1 |
| Pallet stones (entry + exit on `#710`) | 2 |
| Pallet staff hole jewels (upper & lower) | 2 |
| Escape wheel hole jewels (upper & lower; no escape cap jewels) | 2 |
| Fourth wheel hole jewels (upper & lower) | 2 |
| Third wheel hole jewels (upper & lower) | 2 |
| Center wheel hole jewels (upper & lower) | 2 |
| Chronograph switching/register layer | 0 |
| **Total** | **17** |

---

## 3. Landeron 48 vs. Landeron 248 Key Differences Documented
- **Balance Shock Protection:** Early Landeron 48 frequently uses plain unshocked balance bearings with endstone plates (`#330`) and retaining screw (`#5330`). Direct successor **Landeron 248** standardized **Incabloc** shock settings and lyre springs.
- **Reset Hammer Profile:** Early Landeron 48 uses a deep, curving hammer (`#8219`); later 148/248 generations adopted the revised **"JI" style** hammer and corresponding bridge/tolerance updates (`#8500`). Do not swap hammers or bridges blindly across generations without checking heart-cam alignment and clearance.

---

## 4. Independent Sub-Agent Verification & Corrections Integrated
Three independent `horology-researcher` sub-agents audited the BOM, chronograph module, and teardown/rebuild sequence in parallel, cross-checked against public web references:

1. **Base Movement Auditor (`44afd92f-464f-404f-bda8-cf0a7e340d31`)**
   - **Caught `#5425` vs `#5423`:** `#5425` is the **click screw**, NOT the crown wheel screw! `#5423` is the **crown wheel core screw** (standard right-hand thread per WatchGuy L48 sheet; bench tip warns to inspect head before torquing).
   - **Caught `#260` vs `#450`:** `#260` is the **minute wheel**, NOT `#450` (`#450` = setting wheel, `#455` alternate ref).
   - **Clarified 4th wheel numbering:** `#224` = long-pivot fourth wheel for chronograph driving wheel `#8060` + 9h small seconds (distinct from `#220` std and `#227` sweep second wheel).
   - **Clarified cannon pinion:** `#240` standard (`#242`/`#243` height variants).
   - Verified exact **17-jewel breakdown**, missing dial washer, dial foot screws, steady pins, and `#5105`/`#5110`/`#5121`/`#5125`/`#5443`/`#5445`/`#5330` base screws.

2. **Chronograph Module Auditor (`84e17f74-bdbe-41b0-8719-b3b360b87dd7`)**
   - **Caught `#8355` error:** `#8355` is the **pillar/column-wheel jumper** on column-wheel Landeron calibers (39/47) — Landeron 48/248 has NO column wheel! Replaced with **`#8350` (Hammer spring)**.
   - **Dropped `#8300`:** Not a standalone core L48 part (often confused with Moebius 8300 grease / group header).
   - **Excluded `#8330`:** Unverified edition reference; not asserted as a core L48 part.
   - **Added missing core chronograph parts:** `#8500` chronograph bridge, `#8100` sliding gear (30-min; `#8120` on 45-min), `#8200` blocking lever, `#8325` sliding gear spring, **5 verified eccentric adjusting studs** (`#8400` clutch pivot, `#8401` clutch banking, `#8403` sliding gear pivot, `#8406` finger depth, `#8407` minute jumper), and `#58xxx` fastener screws (`#58080`, `#58080/1`, `#58180` **LH thread!**, `#58220`/`#58220/1`, `#58270`, `#58290`, `#58320`, `#58500` group ref).
   - Verified exact 2h Start-only / 4h Stop+Reset mechanical cam/lever sequence.

3. **Teardown Sequence Auditor (`d8cfe3f0-5056-445e-80d4-47d4b058933a`)**
   - Confirmed **dependency-safe teardown sequence** (unwinding → caseback/pushers → stem release 1–1.5 turns → 5 hands reset-to-zero → dial → macro-photo eccentrics → `#8340`/`#8350` springs first → `#8139` & `#8180` (**LH `#58180`!**) → `#8080` & vertical-pull `#8060` → `#8219`/`#8220` & `#8200` → `#8500` & `#8020`/`#8000` → `#8100`/`#8270`/`#8320`/`#8325`/`#8290` → balance & shock → pallet → train → winding wheels → barrel → keyless/motion works → bare mainplate).
   - **Caught mainspring grease:** Specified **Moebius 8200** (NOT 8217, which is braking grease for automatic mainsprings).
   - Verified all 8 classic Landeron 48/248 troubleshooting faults and 7 reverse-rebuild adjustment checks.

---

## 5. Honest Disclosure — Unverified Factory-Only Data Left `null` / `"Unpublished factory ref"`
No factory-only numbers were guessed or fabricated:
- **Exact screw thread pitches, shaft diameters, and lengths** for all movement and chronograph screws (`#5105`–`#58500`) — `dimensions: null`.
- **Exact wheel/pinion tooth counts, gear moduli, and center distances** — `dimensions: null`.
- **Exact jewel OD/ID press-fit tolerances & barrel arbor shoulder specs** — `dimensions: null`.
- **Individual factory ref numbers** for: chronograph bridge steady pins, operating lever pivot screw, blocking lever pivot screw, aux spring screws (`#8335`/`#8340`/`#8350`/`#8325`), chronograph shoulder washers/clips, hairspring stud screw, curved dial washer, dial foot locking screws, base bridge steady pins, and pressed-in train/pallet/escape ruby jewels — marked `"Unpublished factory ref"`.
- **Case-dependent items** (dial, 5 hands, pushers/tubes/springs/clips, case clamps/screws, movement spacer ring, crown, crystal, caseback, gasket) — marked `"Case/Brand dependent"` or `"Case BOM — brand dependent"`.

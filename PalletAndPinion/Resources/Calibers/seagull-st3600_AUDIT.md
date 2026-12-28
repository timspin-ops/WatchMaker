# Technical Audit Report: Seagull ST3600 (TY3600)

- **Caliber ID:** `seagull-st3600`
- **Architecture:** Manual-wind Unitas / ETA 6497-1 clone (Lépine open-face layout, small seconds at 9 o'clock, no rotor, no date)
- **Output Files:**
  - `PalletAndPinion/Resources/Calibers/seagull-st3600.json`
  - `PalletAndPinion/Resources/Calibers/seagull-st3600_AUDIT.md`
- **IP / Legal Status:** 100% original wording; public factual horological specifications only; zero copied manufacturer PDFs, diagrams, logos, or prose.

---

## 1. Exact Quantitative Inventory

| Metric | Count | Status |
| :--- | :---: | :--- |
| **JSON Part Entries (`parts.length`)** | **72** | Validated |
| **Total Individual Physical Components (`sum(quantity)`)** | **96** | Validated |
| **Total Screws (`imageName == "PartScrew"`)** | **17** | Exact match to `specs.screwCountApprox: 17` (13 movement + 2 dial foot + 2 casing clamp) |
| **Total Ruby Jewels Accounted For** | **17** | Exact match to `specs.jewels: 17` (5 balance + 4 pallet + 8 train) |
| **Entries with `dimensions: null` (unverified / case-dependent)** | **67** | Zero fabricated measurements |
| **Service Steps (`steps.length`)** | **16** | Sequential `order` 1..16, zero `stepNumber` |
| **Troubleshooting Entries** | **7** | Validated |
| **UTF-8 BOM / Syntax / Enum Errors** | **0** | Passed Python validation |

### Exact 17-Jewel Mapping Verification
- **Balance Assembly (5):** 2 balance shock hole jewels (cock + dial), 2 balance shock cap jewels / endstones (cock + dial), 1 roller jewel (impulse pin).
- **Pallet Fork Assembly (4):** 2 pallet stones (entry + exit), 2 pallet arbor hole jewels (upper + lower).
- **Going Train (8):** 2 center wheel jewels, 2 third wheel jewels, 2 fourth wheel jewels (9h small seconds), 2 escape wheel jewels.
- **Mainspring Barrel (0):** Unjeweled — steel barrel arbor runs directly in brass bores.
- **Total:** `5 + 4 + 8 = 17` exact.

### Exact 17-Screw Breakdown Verification (Standard Non-Swan-Neck ST3600)
| Screw | Reference | Qty | Thread Direction / Note |
| :--- | :--- | :---: | :--- |
| Casing clamp screws | `ETA-ref #5101` | 2 | Right-hand |
| Dial foot side screws | `ETA-ref #5750` | 2 | Right-hand, lateral edge (loosen 1–2 turns only) |
| Balance cock screw | `ETA-ref #5121` | 1 | Right-hand |
| Pallet bridge screws | `ETA-ref #5125` | 2 | Right-hand |
| Train wheel bridge screws | `ETA-ref #5110` | 2 | Right-hand |
| Barrel bridge screws | `ETA-ref #5105` | 3 | Right-hand |
| Ratchet wheel screw | `ETA-ref #5415` | 1 | **Right-hand** (CCW to loosen) |
| Crown wheel screw | `ETA-ref #5420` | 1 | **LEFT-HAND** (CW to loosen, CCW to tighten!) |
| Click screw | `ETA-ref #5425` | 1 | Right-hand (click spring has **0 separate screws** — recess-seated) |
| Setting lever screw | `ETA-ref #5443` | 1 | Right-hand (loosen **1–1.5 turns CCW only**) |
| Setting lever jumper screw | `ETA-ref #5445` | 1 | Right-hand |
| **Total** | | **17** | Exact match |

*(Note: Some ETA/ST3600 revisions mount the yoke with a screw `#5435` instead of a pressed-in pivot post; our standard BOM models the pressed-in post and documents the `#5435` revision note inside `benchTip`.)*

---

## 2. Independent Sub-Agent Verification Runs

Two independent research sub-agents were spawned and their corrections were integrated before finalizing both files:

1. **`bom-verifier` (`623837f6-c060-4601-83d4-834b69d4ddfb`) — BOM, Specs, Jewel Map & Variant Cross-Check**
   - Confirmed standard ST3600 / TY3600 / ST3600-1 / ST3600-2 / ST3600K beat rate is **21,600 vph (3.0 Hz)** (vs. genuine Swiss ETA 6497-1 at **18,000 vph / 2.5 Hz** and ETA 6497-2 at **21,600 vph / 3.0 Hz**).
   - Verified dimensions: **36.60 mm** casing Ø, **37.20 mm** flange Ø, **4.50 mm** height, **1.85 mm** stem height, **16½‴**.
   - Verified factory lift angle **44°** (noting some budget clone batches empirically measure closer to 46°–50°).
   - Verified hand tube sizes **2.00 / 1.15 / 0.27 mm** (`200/115/27`), noting aftermarket small seconds hands sometimes measure 0.28–0.30 mm.
   - Flagged genuine supplier/batch conflict on ST3600 stem tap: **Tap 7 (1.20 mm)** (matching genuine ETA 6497-1) vs **Tap 9 (1.00 mm)** reported on some OEM ST3600 stems, plus conversion case crowns frequently tapped **Tap 10 (0.90 mm)**. Documented transparently in `specs.stemTap` (`"Tap 7 (1.20 mm)*"`), part `dimensions`, `benchTip`, and troubleshooting entry `st3600-tr-06`.
   - Verified exact **17-jewel map**, **3 barrel bridge screws**, **left-hand `#5420` crown wheel screw**, **right-hand `#5415` ratchet wheel screw**, and **recess-seated click spring with no separate screw**.
   - Verified swan-neck variant notes (frequently decorative/non-functional on low-cost ST3600 batches).

2. **`sequence-verifier` (`dd722585-bf2e-4468-a9a0-dfc0e2dfd1b8`) — Teardown & Reverse Rebuild Sequence Cross-Check**
   - Confirmed **Pos. 0 (winding position, pushed fully in)** is the safest standard starting position to loosen setting lever screw `#5443` **1–1.5 turns CCW maximum** (and to gently cycle Pos. 0 ↔ Pos. 2 only if clone tolerances bind, never backing past 1.5 turns).
   - Confirmed exact mainspring let-down protocol before touching any bridge (nudge crown slightly CW, deflect click tail with pegwood while guarding click spring, unwind slowly under thumb control).
   - Confirmed shock absorber removal timing: **after** lifting the balance cock and separating the balance complete from the cock; never press out outer metal shock blocks during routine cleaning.
   - Confirmed cleaning separation rules (pallet fork shellac, balance/hairspring, mainspring, dial, hands, rubber gaskets = **Hand Clean Only — No Ultrasonic!**).
   - Confirmed Moebius lubrication points (9010, 9415, HP-1300, 9504, 8200, silicone grease on gasket) and strictly dry parts (hairspring, roller jewel, fork horns/guard pin, pallet pivots per standard ETA rule, gear teeth, screw threads).

---

## 3. Practical ST3600 vs. Genuine ETA 6497-1 Bench Differences Documented

- **Beat rate:** Standard ST3600 runs at **21,600 vph (3.0 Hz)** vs. ETA 6497-1 **18,000 vph (2.5 Hz)**.
- **Factory lubrication:** Frequently arrives bone-dry on key pivots or over-oiled around keyless works/barrel. Full clean & relube recommended even on new movements.
- **Machining burrs:** Loose brass/steel flakes are more common in barrel recesses, screw holes, and train teeth — pegwood thoroughly before ultrasonic cleaning.
- **Screw steel & thread tolerances:** Softer slots (especially blued/dial/casing screws) strip easily; use exact-fitting hollow-ground drivers and avoid over-torquing.
- **Swan-neck regulator variants:** Optional on ST3600; budget variants may be purely decorative or under-tensioned.
- **Lyre shock springs:** Generic Chinese springs can be more brittle than genuine Swiss Incabloc springs.
- **Stem/crown compatibility:** Verify physical stem thread with caliper/micrometer before cutting or ordering crowns.

---

## 4. Honest Gaps & Factory-Only Dimensions Left as `null`

Because Seagull does not publish full CAD/engineering tolerance drawings publicly, the following values are intentionally left as `null` rather than guessed:
- Exact ST3600 factory **mainspring dimensions** (thickness × height × length in mm)
- Exact **screw thread pitches, lengths, and torque specifications** for individual bridge/keyless screws
- Exact **tooth counts** verified specifically on Seagull ST3600 wheels (as distinct from ETA 6497-1)
- Exact **pivot diameters, jewel outer diameters, and endshake tolerances**
- Exact **crown wheel ring (`#422`)** machined ID/OD
- Single universal **OEM stem tap size** across every TY3600/ST3600 factory batch (documented as Tap 7 / 1.20 mm vs Tap 9 / 1.00 mm conflict)
- Case-specific external components (case middle, caseback, gasket, crystal, spacer ring, dial diameter/thickness, crown outer diameter)

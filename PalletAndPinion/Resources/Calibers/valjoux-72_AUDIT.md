# Valjoux 72 (`valjoux-72`) — Horological Technical Audit Report

> **IP / Sourcing Notice:** All instructions, hints, cautions, lubrication notes, and troubleshooting prose in `valjoux-72.json` are freshly written original wording grounded exclusively in publicly documented horological specifications and Ebauches SA / Valjoux parts nomenclature. No copyrighted manufacturer PDFs, diagrams, logos, or prose were copied or embedded.

---

## 1. Exact Counts & Validation Summary

| Metric | Value | Notes |
|---|---|---|
| **Output JSON** | `PalletAndPinion/Resources/Calibers/valjoux-72.json` | 91,309 bytes, UTF-8 (zero BOM) |
| **Part Entries (`parts.count`)** | **131** | Individual components + identical-ref groups |
| **Sum of `quantity`** | **160** | Exact physical component count (includes case BOM: crystal, caseback, gasket, crown, spacer ring, clamps/screws, pushers/tubes/springs/C-clips) |
| **Total Screw Quantity** | **33** | Stored in `specs.screwCountApprox: 33` (excludes unthreaded push-in eccentrics `#8400–#8407` & `#8780` and steady pins) |
| **Jewel Breakdown Sum** | **17 exact** | Balance: 5 (2 hole + 2 cap + 1 impulse) · Pallet: 4 (2 stones + 2 hole) · Escape: 2 · 4th: 2 · 3rd: 2 · Center: 2 |
| **Teardown / Rebuild Steps** | **21** | Sequential `order: 1..21` (`stepNumber` omitted per schema) |
| **Troubleshooting Entries** | **7** | Covers chrono stutter, dual-hammer 12h reset, 30-min jump, LH crown screw, stop creep, `#5443` stem release, amplitude drop |
| **JSON Schema Validation** | **PASSED** | Python check: zero BOM, all enums valid, non-null `referenceCode`, unique IDs, sequential `order` 1..21 |

---

## 2. Independent Sub-Agent Verification Passes

Three independent `horology-researcher` sub-agents were invoked and their verified findings were integrated into `valjoux-72.json`:

1. **Base Movement & Dial-Side 12-Hour Recorder Verifier** (`14d11062-8c9c-4a00-98c5-d55a6af635b2`)
   - Confirmed **52° lift angle** (18,000 vph / 2.5 Hz) across EmmyWatch / Ranfft-derived tables.
   - Confirmed **17-jewel** breakdown resides strictly in the base movement (no chronograph jewels).
   - Confirmed **winding stem `#401`** exists in **Tap 10 (0.90 mm)** standard and **Tap 7 (1.20 mm)** alternative.
   - Confirmed **crown wheel screw `#5420` (core screw `#5423`)** is **LEFT-HAND (reverse) thread** (clockwise to loosen, counter-clockwise to tighten).
   - Confirmed **mainspring dimensions**: **1.30 mm H × 0.14 mm T × 360 mm L** (`GR33572`; `380 mm` / `GR3358` alt), barrel Ø **11.5–12.0 mm**.
   - Confirmed **shock absorber & hairspring evolution**: early unshocked plain cap jewels + Breguet overcoil → later Incabloc + flat hairspring (variant/brand dependent).
   - Verified dial-side **12-hour recorder** part numbers **`#8600–#8780`** (`#8600`, `#8610`, `#8620`, `#8630`, `#8640`, `#8650`, `#8680`, `#8681`, `#8700`, `#8720`, `#8740`, `#8750`, `#8760`, `#8780`, `#58620`, `#58640`, `#58681`).

2. **Column-Wheel Chronograph Verifier** (`aabd851a-3e52-49ee-b933-3f3ab59b5942`)
   - **Critical part-number corrections caught vs. initial brief:**
     - `#8000` is the **Chronograph Runner** (sweep seconds), NOT the chrono bridge.
     - `#8020` is the **Minute-Recording Runner** (30-min subdial at 3h), NOT the operating lever.
     - `#8060` is the **Chronograph Driving Wheel** (mounted on extended 4th wheel pivot), NOT the coupling wheel.
     - `#8500` is the **Chronograph Bridge** (not `#8001`).
     - `#8290` is the **Chronograph Runner Friction Spring**, NOT the jumper.
     - `#8355` is the **Pillar / Column Wheel Jumper** (not `#8270`/`#8290`).
   - Confirmed **9-pillar column wheel (`#8070`)** on standard 2-pusher Valjoux 72/23.
   - Confirmed **`#8080` coupling clutch** exists in **"Old Style" (S-shaped)** and **"New Style" (C-shaped)** executions (`X2296` new / `X2297` old).
   - Confirmed **`#8400–#8407`** are **unthreaded, push-in friction-fit eccentric studs**, NOT threaded screws.

3. **Teardown & Rebuild Sequence Verifier** (`856c9b5c-5faa-4f5f-adb4-52058cb60ff1`)
   - Confirmed **dual-hammer reset architecture**: Valjoux 72 does **NOT** use a single 3-arm hammer. It uses a **2-arm movement-side flyback hammer (`#8220`)** for seconds & 30-min hearts **plus** a separate **dial-side hour hammer (`#8680`)** linked via **connecting plate (`#8700`)** and timed with pawl/hammer eccentric **`#8780`**.
   - Confirmed **keyless stem release**: threaded setting lever screw **`#5443`** — turn **CCW 1.5–2 turns only** (do not remove fully).
   - Confirmed **DRY lubrication rules** per Valjoux technical sheet: coupling clutch teeth, sliding gear (`#8100`) pivots, and minute-recording runner (`#8020`) pivots remain **dry** on rebuild.
   - Confirmed exact **top-down dial-side 12-hour recorder teardown sequence** (`#8640` → `#8760` → `#8620` → `#8600` → `#8750` → `#8720` → `#8610` → `#8630` → `#8681` → `#8740` → `#8700` → `#8650` → `#8680`).

---

## 3. Honest Gaps, Source Conflicts & Unverified Factory-Only Items

No factory-only numbers or dimensions were fabricated. Every gap below is transparently flagged in `valjoux-72.json` (`dimensions: null` or `referenceCode: "Unpublished factory ref"`):

1. **Movement Height Conflict (`6.25 mm` vs `6.95 mm`):** EmmyWatch and vintage spec sheets list **6.95 mm** (rounded to **6.90 mm** in `specs.heightMM` per assignment brief); several dealer/article references quote **6.25 mm** for non-calendar Valjoux 72 and reserve **6.95 mm** for triple-calendar **Valjoux 72C**.
2. **Column Wheel `#8070` Ratchet Tooth Count:** Confirmed **9 pillars** on standard 2-pusher Valjoux 72. Secondary seller listings vary between describing "9 teeth" vs leaving ratchet tooth count unspecified; no authoritative primary blueprint confirming an 18-tooth ratchet ring was retrieved, so it is flagged as needing physical/blueprint verification.
3. **Crown Wheel Screw Part Number (`#5420` vs `#5423`):** Public material houses cross-list `#5420` (crown wheel screw) and `#5423` (crown wheel core screw), both confirmed **left-hand thread**. Both refs are listed honestly on `v72-crown-wheel-screw`.
4. **Standalone Coupling Wheel Sub-Number:** Public catalogs list the mounted coupling clutch assembly (`#8080`, `X2296`/`X2297`) rather than a universally confirmed standalone bare wheel sub-number.
5. **Part `#8280` & Standalone Movement-Side Hammer Eccentric:** Not confirmed with distinct Valjoux 72 descriptions in public sources reviewed — omitted rather than guessed.
6. **Base Plate/Bridge/Wheel Suffixes & Factory Dimensions:** Exact Valjoux 72-specific Ebauches SA part suffixes for mainplate, barrel bridge, train bridge, pallet bridge, balance cock, barrel drum/lid/arbor, 3rd wheel, 4th wheel, escape wheel, individual jewel dimensions, and screw thread/length specs were not verbatim-verified from an official Valjoux 72 fiche and are marked `"Unpublished factory ref"` with `dimensions: null`.
7. **Case BOM Components:** Dial, 6 hands, crystal, caseback, gasket, crown, spacer ring, clamps/screws, pushers, pusher tubes, springs, and C-clips vary by watch brand/case maker (e.g., Heuer, Rolex, Breitling, Universal Genève) and are labeled `"Case/Brand ref"`.
8. **Variant Differences:** Early vs late shock protection (unshocked plain cap jewels vs Incabloc) and hairspring (Breguet overcoil vs flat), plus screw lengths and spring covers across V72, V72C, V88, V726, and Rolex V727 modifications.

# Vostok 2416B — Horological Technical Audit (`vostok-2416b`)

## 1. Summary & File Counts
- **Target JSON:** `PalletAndPinion/Resources/Calibers/vostok-2416b.json`
- **Architecture:** Chistopol / Vostok **2416B** — 31-jewel bi-directional automatic, indirect-drive sweep seconds, semi-quickset date (`8→12→8`), non-hacking, hand-winding, flat hairspring, **NO Swiss Magic Lever**.
- **Exact JSON Metrics (Python-validated, zero UTF-8 BOM):**
  - **Part entries:** `74`
  - **Sum of `quantity`:** `101`
  - **Total modeled screws:** `26` (matches `specs.screwCountApprox: 26`)
  - **Teardown/rebuild steps:** `21` (sequential `order` 1..21, zero `stepNumber`)
  - **Troubleshooting entries:** `8`
- **Swift Codable `layer3D`:** `hasRotor: true`, `hasChronograph: false`, `hasCalendar: true`, `hasDayWheel: false`, `hasGMTHand: false`, `radiusScale: 0.90`, `thicknessScale: 1.16`, `finish: "nickel"`.

## 2. Verified Public Specifications
| Spec | Value | Notes |
|---|---|---|
| Diameter | `24.00 mm` | Up to ~28.0 mm with casing/spacer ring |
| Height | `6.30 mm` | Includes automatic winding module |
| Jewels | `31` | 17 base (10 hole + 4 balance shock + 2 pallet stones + 1 roller impulse) + 14 auto module (10 reversing wheel ruby rollers + 4 auto bridge jewels) |
| Beat Rate | `19,800 vph` (`2.75 Hz`) | Slow-beat classic architecture |
| Power Reserve | `31 h` | Factory spec (some aftermarket sheets cite 31–38 h) |
| Lift Angle | `42°` | Widely corroborated across watchmaker timegrapher references (do not use default 52°) |
| Hand Hole Sizes | Hour `Ø 1.40 mm` / Minute `Ø 0.88 mm` / Seconds `Ø 0.17 mm` | Cross-checked via EmmyWatch database |
| Stem Thread / Tap | `0.90 mm (Tap 10)` | Proprietary Soviet pitch warning; usually supplied as pre-assembled crown + stem per case ref |
| Hacking / Hand Wind | `false` / `true` | Non-hacking; manual winding supported |

## 3. Independent Sub-Agent Verification Log
Two dedicated `horology_auditor` sub-agents were invoked independently:
1. **Vostok 2416B BOM Auditor (`59dc7abf-8b29-4b17-8701-e4bd55d11cf0`):**
   - Verified 31-jewel breakdown (`17 base + 10 reversing ruby rollers [5×2] + 4 auto-bridge jewels = 31`), contrasting modern 2416B against early 21-jewel Soviet 2416.
   - Supplied verified public factory part reference codes: `514m-33/01` (rotor screw), `514m-u11` (reversing wheels), `514m-38` (fixation spring), `512m-60` (spring screw), `514m-u18` (barrel complete), `512m-u17/1` (balance complete), `512m-u6/3` (balance cock), `512m-u12` (escape wheel), `512m-u21` (pallet fork), `512mu-11` (second/center wheel), `513m-16` (date driving wheel), `512m-55` (dial fixation screws), `50k-14a` (case fixing screws).
   - Flagged flat hairspring (NOT Breguet overcoil) and Soviet spring-loaded shock absorber (comparable to Incabloc/Etachoc).
   - Flagged crown wheel screw thread discrepancy between general Vostok notes and horological guides → addressed with explicit no-force / head-groove check caution.
2. **Vostok 2416B Sequence Auditor (`94977daa-289c-475f-a6cf-9be72a74962a`):**
   - Confirmed exact two-piece bayonet/locking-ring caseback uncasing order (turn OUTER ring ONLY to protect flat rubber gasket).
   - Confirmed crown wheel screw as **left-hand (reverse) thread** (CW to loosen) and ratchet wheel screw as **right-hand thread** (CCW to loosen).
   - Confirmed indirect-drive sweep seconds friction leaf spring code **`512m-51`**.
   - Confirmed exact teardown sequence (hands `Seconds → Minute → Hour`, mainspring let-down before bridge removal, dial-side flying spring traps for date jumper spring and yoke spring, caged-roller reversing wheel ultrasonic caution, reverse rebuild sequence).
   - Added follow-up verification confirming stem release should be performed in the **outermost time-setting position (Position 3)** to avoid keyless-works misalignment.
3. **Python Validator Catch (Fixed):**
   - Caught duplicate click-screw counting (`vostok-2416b-click` was labeled `"Click & Click Pivot Screw"` while `vostok-2416b-click-screw` also existed). Fixed by separating `vostok-2416b-click` as `"Click"` (`PartGearTrain`) and keeping `vostok-2416b-click-screw` as `"Click Pivot Screw"` (`PartScrew`), bringing total modeled screws to an exact `26` matching `specs.screwCountApprox`.

## 4. Honest Gaps & Unverified Factory-Only Data (`dimensions: null`)
In accordance with zero-fabrication rules, the following factory-only measurements/details are explicitly left `null` or marked unverified:
- Exact factory **grand total screw count** and individual screw thread pitches/lengths/head diameters (total `26` reflects our modeled group breakdown).
- Exact **mainspring dimensions** (length, thickness, height) and **barrel internal diameter**.
- Exact **rotor mass** (grams).
- Exact **per-pivot blueprint allocation** of the 4 remaining automatic-module jewels beyond the 2×5 = 10 reversing wheel ruby rollers.
- Exact **Soviet proprietary stem thread pitch** tolerance beyond nominal `Ø 0.90 mm (Tap 10)`.
- Official factory **lubrication oil specification sheet** (standard modern Moebius equivalents `9010`, `9415`, `HP-1300`, `9504`, `8200` are recommended as watchmaker bench practice).
- Official factory **part numbers** for unlisted springs, minor wheels, case rings, gasket dimensions, and crystal tension rings.
- **Crown wheel screw thread production-batch ambiguity:** Most standard Vostok 24xx references cite left-hand (reverse) thread (CW to loosen), while some community notes disagree—always inspect the screw head for reverse-thread grooves and perform a no-force test first.

## 5. Legal / IP Compliance
- No copyrighted manufacturer PDFs, diagrams, logos, or verbatim manuals were copied or embedded.
- All step instructions, hints, cautions, bench tips, and troubleshooting guidance are original prose written from public factual horological architecture.

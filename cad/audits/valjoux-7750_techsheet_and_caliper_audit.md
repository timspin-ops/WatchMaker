# Valjoux / ETA 7750 Official Tech-Sheet & Caliper Audit

*Updated against official manufacturer PDF `CT 7750 ESI 414230 04 07.03.06` (32 pages; kept outside repo). Every sourced value cites document + page number; anything NOT in the PDF is explicitly marked `"unverified"` pending primary docs or physical caliper measurement.*

## 1. Confirmed Specs & Corrections vs. Official `CT 7750 ESI 414230 04`

| Parameter | Current JSON (`valjoux-7750.json`) | Official `CT 7750 ESI 414230 04` | Citation / Status |
| --- | --- | --- | --- |
| Caliber / Ligne | `13¼'''` | `13¼'''` | p. 1 — **Match** |
| Movement Diameter | `30.00 mm` | `Ø 30.00 mm` | p. 1 — **Match** |
| Movement Height | `7.90 mm` | `7.90 mm` (7750/7751/7753/7754; excl. hands) | p. 1 — **Match** |
| Total Height w/ Hands | *(missing)* | Post heights over dial seat: `I=1.40` (hr), `H=1.95` (min), `J=2.39 mm` (chrono sec). Full lengths: `A=4.05`, `B=3.00`, `C=9.13`, `D=4.10`, `E=5.81`, `F=7.51`, `G=2.78 mm`. Prior `10.78 mm` claim is **unverified** (not in PDF). | p. 27 (`Z0048782`) — **Flag** |
| Winding Stem (`401`) | `Tap 10 (0.90 mm)` | **`51.010.23` — Winding stem, thread diameter `1.20 mm`** *(NOT Tap 10 / 0.90 mm!)* | p. 2 — **CRITICAL FIX** |
| Hand Hole Diameters | `2.00 / 1.20 / 0.25 / ~0.18–0.20 mm` | Hour `Ø 2.00 (+0.04/-0.02)`, Minute `Ø 1.20 (+0.06/-0.04, 2% taper)`, Chrono Sec `Ø 0.25` (tube `Ø 0.80`, cyl. `0.256 +0.06/-0.04`), Subdials `Ø 0.18` (`0.186 +0.06/-0.04, 2% taper`) | p. 27 — **Match (exact)** |
| Jewel Count | `25` | Not stated in `CT 7750` PDF (only "jewelled" noted on `100`, `106`, `125`, `1142`, `8500`, `3024`, `3025`) | **unverified** (not in PDF) |
| Frequency / VPH | `28,800 vph / 4 Hz` | Not stated in `CT 7750` PDF | **unverified** (not in PDF) |
| Lift Angle | `49°` | Not stated in `CT 7750` PDF | **unverified** (not in PDF) |
| Power Reserve | `42–48 h` | Not stated in `CT 7750` PDF | **unverified** (not in PDF) |
| Setting Lever Release | Push-pin detent (Pos. 0) | Push-pin detent through bridge opening (no screw; `443/1` setting lever) | p. 2, p. 22 — **Match** |
| Min. Counter Driving Wheel | `ETA 8060` | **`8062` (`35.013.00`)** — Minute counter driving wheel, 30 min (`8060` does NOT appear in PDF) | p. 4, 6, 10, 21 — **FIX** |
| Blocking Lever vs Hammer | `58200` = hammer lock; `58220` = hammer screw | **`8200` (`55.281.00`) = Lock, 2 functions** (`58200` = Lock screw). **`8220` (`55.241.00`) = Hammer, 2 functions**. **`58220` does NOT appear in `CT 7750` PDF.** | p. 4, 5, 11, 12 — **FIX** |
| Day Indicator Ref | *(check)* | **`2561/1` (`91.441.42`)** = Day indicator for horizontal 3h aperture (`2558` is double-toothed hour wheel for 7751/7753/7765!) | p. 3 — **Flag** |
| Crown Wheel Core Screw (`5423`) | `qty = 1`, RH | **`2x 5423` (`81.136.01`)**, identical to `5415`, `5440`, `52551`. Thread handedness NOT stated in PDF (mark RH/LH `"unverified"` in PDF, verify physically on donor). | p. 5, p. 10 — **FIX** |
| Balance Bridge Screw (`5121`) | `qty = 1` | **`1x 5121` (`10.058.01`)** (previous GLB incorrectly had 2×) | p. 5, p. 10 — **Match (GLB fixed)** |
| Barrel & Train Bridge Screw (`5106`) | Split 2+2=4 | **`3x 5106` (`10.040.01`)** on combined bridge `106` | p. 5, p. 10 — **FIX** |
| Auto Bridge Screw (`51142`) | `qty = 3` | **`3x 51142` (`12.050.01`)** (previous GLB only had 2×) | p. 5, p. 12 — **Match (GLB fixed)** |
| Oscillating Weight Screw (`51143`) | `qty = 3` | **`1x 51143` (`22.010.01`)** central screw + **`1491` (`52.120.00`)** oscillating weight bolt | p. 3, 5, 12 — **FIX** |
| Chrono Bridge Screw (`58500`) | `qty = 2` | **`2x 58500` (`15.040.01`)** (previous GLB only had 1×, misplaced outside `8500`!) | p. 5, 11 — **Match (GLB fixed)** |
| Min. Counter Jumper Screw (`58270`) | Missing ref | **`1x 58270` (`55.143.01`)** (added to rebuilt GLB) | p. 5, 12 — **FIX** |
| Screw Finish & Dimensions | `blued` / `1.71 mm` placeholders | Finish and head/thread/height dimensions are **NOT** in `CT 7750` PDF. Use `"steel"` (plain/polished) in catalog until verified; all unmeasured dimensions must be `null`. | p. 5 — **FIX** |
| Driver Cannon Pinion (`240`) Clearance | *(missing)* | Driven on stud **`0.05 mm`** away from mainplate | p. 22 — **Added** |
| Chrono Finger (`8000`↔`8062`) Clearance | *(missing)* | **`0.02 mm`** clearance at zero-reset; `8086` mesh depth **`2/3 h`** via `8401` | p. 23, p. 24 — **Added** |

## 2. Official `CT 7750` p. 5 Screw Table — Cal. 7750 Only (30 numbered screws + 2 eccentrics)

**Identical-part groups (p. 5):**
- **Group 1:** `5106` (3×), `5125` (2×), `51142` (3×), `58200` (1×), `58270` (1×), `58500` (2×) *(note: `5425` & `58501` are 7760/7765 only — p. 6 confirms)*
- **Group 2:** `5415` (1×), `5423` (2×), `5440` (1×), `52551` (3×)
- **Group 4:** `52535` (1×), `52595` (2×)
- **Group 5:** `58139` (1×), `58171` (1×)

| ETA Ref | Part # | Qty | Role (verbatim `CT 7750` p. 5) | Group | Head Ø | Height | Thread | Finish |
| --- | --- | ---: | --- | --- | ---: | ---: | --- | --- |
| `5106` | `10.040.01` | 3 | Screw for barrel and train wheel bridge | 1) | `unverified` | `unverified` | `unverified` | `steel` (unverified in PDF) |
| `5121` | `10.058.01` | 1 | Screw for balance bridge | — | `unverified` | `unverified` | `unverified` | `steel` |
| `5125` | `10.057.01` | 2 | Screw for pallet bridge | 1) | `unverified` | `unverified` | `unverified` | `steel` |
| `5166` | `93.030.01` | 2 | Screw for casing clamp | — | `unverified` | `unverified` | `unverified` | `steel` |
| `5415` | `31.020.01` | 1 | Screw for ratchet wheel | 2) | `unverified` | `unverified` | `unverified` | `steel` |
| `5423` | `81.136.01` | 2 | Screw for crown wheel core | 2) | `unverified` | `unverified` | `unverified` | `steel` |
| `5440` | `61.100.01` | 1 | Screw for yoke spring | 2) | `unverified` | `unverified` | `unverified` | `steel` |
| `5445` | `51.090.01` | 2 | Screw for setting lever jumper | — | `unverified` | `unverified` | `unverified` | `steel` |
| `51142` | `12.050.01` | 3 | Screw for automatic device bridge | 1) | `unverified` | `unverified` | `unverified` | `steel` |
| `51143` | `22.010.01` | 1 | Screw for oscillating weight (into `1491` bolt) | — | `unverified` | `unverified` | `unverified` | `steel` |
| `52535` | `13.105.01` | 1 | Screw for date indicator maintaining plate | 4) | `unverified` | `unverified` | `unverified` | `steel` |
| `52551` | `13.020.01` | 3 | Screw for date platform (calendar) | 2) | `unverified` | `unverified` | `unverified` | `steel` |
| `52595` | `13.111.01` | 2 | Screw for date jumper maintaining plate | 4) | `unverified` | `unverified` | `unverified` | `steel` |
| `58139` | `55.041.01` | 1 | Screw for operating lever | 5) | `unverified` | `unverified` | `unverified` | `steel` |
| `58171` | `55.200.01` | 1 | Screw for chronograph cam | 5) | `unverified` | `unverified` | `unverified` | `steel` |
| `58200` | `55.281.01` | 1 | Screw for lock (`8200` blocking lever) | 1) | `unverified` | `unverified` | `unverified` | `steel` |
| `58270` | `55.143.01` | 1 | Screw for minute counter jumper | 1) | `unverified` | `unverified` | `unverified` | `steel` |
| `58500` | `15.040.01` | 2 | Screw for chronograph bridge | 1) | `unverified` | `unverified` | `unverified` | `steel` |
| `8401` | `55.447.00` | 1 | Clutch banking eccentric (p. 4, 11, 24) | — | `unverified` | `unverified` | `unverified` | `steel` |
| `8407` | `55.444.00` | 1 | Minute counter jumper eccentric (p. 4, 10, 23) | — | `unverified` | `unverified` | `unverified` | `steel` |
| `58220` | *(not in PDF)* | — | Legacy ref claimed by JSON; absent from `CT 7750` | — | `unverified` | `unverified` | `unverified` | — |

## 3. Official Assembly Order (`CT 7750` p. 10–12) — Key Stack Fact
- **p. 10 (Basic movement):** `100` → `3025`, `180/1`, `705`, `224`, `210`, `201/1`, `9433`, `106` (+ 3× `5106`), **`8062` (under `8500`!)**, `434`, `420`, `423` (+ 2× `5423`), `415` (+ 1× `5415`), `710`, `125` (+ 2× `5125`), `721`, `375`, `303/5`, `358`, `3024`, `121/4` (+ 1× `5121`).
- **p. 11 (Lower chrono/auto):** `8356`, `8171` (+ `58171`), `8660`, `1482`, `8290`, `8200` (+ `58200`), **`8500` (+ 2× `58500`)**, `8335`, `8139` (+ `58139`).
- **p. 12 (Upper chrono/auto):** **`8000`**, **`8020`**, **`8086`**, `8080`, `1481`, `8220`, `1535`, **`1142` (+ 3× `51142`, holds upper jewel for `8020`!)**, `8350`, `8270` (+ `58270`), `8320`, `1143/1` (+ `51143`).

*Note on `WatchmakerSceneBuilder.swift`:* Because `8000` and `8020` sit **above** `8500` (held down by `1142`), service teardown lifts `chronoRunners` (`8000`, `8020`) **after `autoBridge` (`1142`) and BEFORE `chronoBridge` (`8500`)** — opposite of the current Swift blocker graph!

## 4. GLB Height Datum & Rebuilt Verification Checklist
- **Movement datum:** `Valjoux7750_Outer_Ring` bottom `Y = -1.750 mm` (dial-side spacer datum) to `Oscillating_Weight_Rim` top `Y = +6.150 mm` → **`7.900 mm` EXACT** (excl. hands). With dial-side hands (`-2.160 mm`), overall envelope is `8.310 mm`.
- **Mainplate:** `Mainplate_100_Floor` `[0.000, 0.880]`, `Mainplate_100_Walls` `[0.860, 1.720]`, OD `29.840 mm`.
- **Rebuilt Blender orthographic views** (saved under `b20fbcdd-...\scratch\valjoux7750_renders\`):
  - `movement_side_full.png`
  - `movement_side_no_rotor.png`
  - `movement_side_chrono_layer.png`
  - `dial_side.png`
  - `dial_side_calendar.png`
  - `cross_section_3h_9h.png`

## 5. Illustrative-Only Meshes (Do Not Confuse With Removable Parts)
- **`*_Slot_Dark`** inlays — visual contrast inside screw slots.
- **`*_Counterbore`** collars — recessed screw seats bonded to bridges/mainplate only (omitted on levers/rotor/balance cock).
- **`*_Chaton`** collars — pressed-in jewel settings; **not** removed during normal service.
- **`Bearing_Race_Dark`** — shadow liner inside rotor bearing hub; **not** a seal.
- **`Mainplate_Well_Walls_Dark`** — cosmetic shadow walls inside mainplate recesses.
- **`Valjoux7750_Outer_Ring`, `Pusher_Start_Stop`, `Pusher_Reset`, `Winding_Crown_Fluted`** — case-side context parts.

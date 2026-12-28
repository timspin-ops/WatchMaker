# Soprod M100 (`soprod-m100`) — Technical Audit & Verification Report

## 1. Summary Metrics
- **Caliber ID:** `soprod-m100`
- **Display Name:** Soprod M100
- **Architecture Lineage:** Seiko Instruments **4L25 / 4L75** (c. 2006) → **Soprod A10 / A10-2** → **Soprod M100** (independent reference; shares ETA 2892-A2 casing, dial-foot, and hand-size footprint, **NOT** internal parts compatibility).
- **JSON Output:** `PalletAndPinion/Resources/Calibers/soprod-m100.json` (80,706 bytes, UTF-8, **no BOM**)
- **Total Part Entries:** **92**
- **Exact Sum of `quantity`:** **128** individual physical components
- **Exact Architectural Screw Count (`screwCountApprox`):** **26** screws across 13 distinct screw groups
- **Jewel Count Tally:** **25** rubies (2 automatic bridge + 2 cock-side Incabloc + 2 dial-side Incabloc + 2 pallet stones + 2 pallet hole jewels + 15 train/center/barrel bearings)
- **Teardown & Rebuild Steps:** **26** sequential steps (`order` 1..26; zero `stepNumber` fields)
- **Troubleshooting Entries:** **7**

## 2. Verified Core Specifications
| Specification | Value | Verification Notes |
|---|---|---|
| Size (Lignes) | `11½'''` | Shared with A10 / A10-2 / 4L25 / ETA 2892-A2 |
| Diameter | `25.60 mm` casing / `26.20 mm` overall | Verified publicly |
| Height / Thickness | `3.60 mm` | Slim ETA 2892-A2 footprint alternative |
| Jewels | `25` | Confirmed across M100 / A10 / 4L25 |
| Beat Rate | `28,800 vph` (`4 Hz`) | Confirmed |
| Power Reserve | `42 h` | Confirmed |
| Lift Angle | `49°` | Official M100 docs specify **49°**; legacy A10 / Seiko 4L25 sheets cited **47°** |
| Stem Tap | `Tap 10 (0.90 mm)` | Verified; stem profile (`98900401A10`) is Soprod-proprietary |
| Hand Hole Sizes (H/M/S) | `1.50 / 0.90 / 0.25 mm` | Matches ETA 2892-A2 nominal sizes |
| Hacking / Hand-Winding | `true` / `true` | Stop-second in Pos 3; quickset in Pos 2; manual wind in Pos 1 |
| Automatic Winding | Bi-directional geared reversing/pawl wheel module | **NO Seiko Magic Lever!** Seiko dropped Magic Lever on 4L25; A10/M100 inherited reversing/pawl wheel architecture with 7-ball-bearing rotor hub (3 screws on A10/4L25) |
| Shock Absorbers | Incabloc (double-cone, both sides) | Upgraded from Seiko 4L25 Diashock |
| Stem Release Position | **Position 1 (fully pushed in)** | Over-pressing dimple or pulling to Pos 3 flips setting lever/yoke |
| `layer3D` Config | `hasRotor: true`, `hasChronograph: false`, `hasCalendar: true`, `hasDayWheel: false`, `hasGMTHand: false`, `radiusScale: 0.93`, `thicknessScale: 0.72`, `finish: "nickel"` | Exact match to spec |

## 3. Publicly Verified Reference Codes Used
*(All other parts honestly set to `"Unpublished factory ref"` — zero fabricated codes.)*
- `A10.0100.xxx series` — Mainplate family prefix (Boley)
- `A10.0200.007 (#180)` — Complete mainspring barrel assembly (drum, lid, arbor, Nivaflex NM slipping-bridle mainspring)
- `A10.0336.016 (#1481)` — Automatic reduction wheel
- `A10.0336.026 (#1480)` — Reversing wheel
- `A10.0336.028 (#1482)` — Ratchet driving wheel
- `98901488A10 (#1488)` — Pawl winding / switcher wheel (also cataloged as `A10.0335.023`)
- `A10.0700.002` — Rotor 7-ball bearing assembly
- `A10.0706.002` — Rotor hub mounting screw (alt ref `A10.0850.006`)
- `98900401A10` — Winding stem

## 4. Independent Sub-Agent Verification Performed
Two independent `horology_researcher` sub-agents were spawned and awaited before final generation:

1. **BOM & Technical Specifications Researcher (`f782218a-63bf-411c-b1f7-2c47a5901b69`)**
   - Confirmed **25 jewels**, `25.60 mm` casing / `26.20 mm` overall Ø, `3.60 mm` height, `28,800 vph (4 Hz)`, `~42 h` reserve, `Tap 10 (0.90 mm)` stem tap, `1.50 / 0.90 / 0.25 mm` hand holes, and **Incabloc** shock absorbers on both sides.
   - Flagged the **lift angle discrepancy**: **49°** on official M100 sheets vs **47°** on earlier A10 / Seiko 4L25 legacy sheets.
   - Confirmed **NO Magic Lever** on 4L25, A10, or M100 — uses geared bi-directional reversing/pawl winding wheels.
   - Verified Boley/Soprod part codes (`A10.0200.007`, `A10.0336.016`, `A10.0336.026`, `A10.0336.028`, `#1488`).
   - Flagged factory-only unknowns: mainspring ribbon dimensions, total screw count, crown wheel screw thread direction.

2. **Service Order & Watchmaker Teardown Researcher (`6efa84c6-4cfd-4615-ac87-cf0f23eaf6a4`)**
   - Confirmed **Position 1 (fully pushed in)** stem release with warning against over-depressing the dimple.
   - Verified 3-screw 7-ball-bearing rotor hub (`A10.0700.002`, `A10.0706.002`/`A10.0850.006`), stem ref `98900401A10`, and pawl winding wheel ref `98901488A10` / `A10.0335.023`.
   - Cross-checked full teardown order (pre-check → caseback → power letdown → Pos 1 stem release & uncase → hands → dial → hour wheel/dial washer → date maintaining plate → date ring/jumper/wheels → minute/cannon pinion → keyless & hacking lever → rotor → auto bridge & reversing train → balance cock & complete → Incabloc cock & dial sides → pallet bridge & fork → ratchet/crown/click → barrel bridge & barrel → train bridge & wheels → barrel/mainspring service → bare mainplate & cleaning rules → reverse rebuild & lubrication).
   - Contributed Soprod-specific pitfalls (stem release slip, reversing wheel drag, early Serica M100 crown/winding feel sensitivity, hacking lever fouling, midnight quickset damage, loose rotor screws, non-interchangeability with ETA 2892-A2 internal parts).

## 5. Honest Gaps & Factory-Only Items Left `null` / Unpublished
Soprod SA (Festina Group) restricts public distribution of full after-sales PDF technical sheets and lubrication maps. The following items are therefore honestly left `dimensions: null` or `"Unpublished factory ref"` instead of guessing:
- **Mainspring ribbon dimensions** (thickness × height × length) — factory supplies complete barrel `A10.0200.007 (#180)`.
- **Exact factory total screw count** — our count (`26`) reflects a complete architectural screw tally (casing clamps, dial foot locks, 3-screw rotor hub, auto bridge, balance cock, pallet bridge, barrel bridge, ratchet, crown wheel, click, train bridge, setting lever jumper cover, date maintaining plate).
- **Crown wheel screw thread direction** — not publicly confirmed specifically for M100/A10; bench tip instructs inspecting screw head markings and testing gently (single-screw Swiss crown wheels are commonly left-hand / clockwise to loosen).
- **Exact regulator pin geometry & eccentric vs straight dial-foot screw cam profile** — flagged for visual inspection under loupe before turning.
- **Individual factory-only dimensions** for bridges, wheels, pinions, levers, springs, crystal, caseback, gaskets, and dial.
- **Proprietary factory oiling map** — modern standard 28,800 vph Swiss lubrication cues (Moebius 9010, 9415, 9504, HP-1300, 8200, Epilame) are used instead.
- **Seiko 4L25 individual factory part numbers** — none publicly surfaced.

## 6. Screw Breakdown Tally
| Screw Group | Quantity |
|---|---|
| Movement Casing Clamp Screws | 2 |
| Dial Foot Securing Screws / Locks | 2 |
| Rotor Hub Mounting Screws (`A10.0706.002`) | 3 |
| Automatic Winding Bridge Screws | 2 |
| Balance Cock Screw | 1 |
| Pallet Bridge Screws | 2 |
| Barrel Bridge Screws | 3 |
| Ratchet Wheel Screw | 1 |
| Crown Wheel Screw | 1 |
| Click Screw | 1 |
| Gear Train Bridge Screws | 3 |
| Setting Lever Jumper / Cover Plate Screws | 2 |
| Date Maintaining Plate Screws | 3 |
| **Total Screws** | **26** |

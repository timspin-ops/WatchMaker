# Orient F6922 — Horological Technical Audit Report

**Caliber ID:** `orient-f6922`  
**Name:** Orient F6922 (unbranded OEM equivalent: **Seiko Epson YN56 / YN56A**; date-only sibling: Orient F6722 / Epson YN55A)  
**Target JSON:** `PalletAndPinion/Resources/Calibers/orient-f6922.json`  
**Audit Status:** ✅ Passed Python schema, UTF-8 (no BOM), enum, and sequential-step validation.

---

## 1. Exact Quantitative Counts
| Metric | Exact Value |
| :--- | :---: |
| Unique `parts` entries | **71** |
| Sum of `parts[*].quantity` | **100** |
| Total screws (`imageName == "PartScrew"`, matches `specs.screwCountApprox`) | **17** |
| Parts with `dimensions: null` (unverified factory-only measurements) | **62 / 71** |
| Sequential teardown `steps` (`order` 1..22, zero `stepNumber`) | **22** |
| `troubleshooting` entries | **7** |
| Jewel count (`specs.jewels`) | **22** |

### Exact Screw Breakdown (Architectural Count — See Transparency Notes)
| Screw Location | Qty | Notes |
| :--- | :---: | :--- |
| Oscillating Weight (Rotor) Screw | 1 | Wide slot |
| Automatic Winding Bridge Screws | 2 | Verify lengths visually on batch |
| Balance Cock Screw | 1 | Standard precision |
| Pallet Cock / Bridge Screw | 1 | Standard precision |
| Train Wheel Bridge Screws | 3 | Clock-map during removal |
| Barrel Bridge Screws | 2 | Standard precision |
| Ratchet Wheel Screw | 1 | **LEFT-HAND (reverse) thread** — CW loosens! |
| Click Screw | 1 | Standard precision |
| Keyless Retaining Plate Screws | 2 | Architectural count |
| Date Maintaining Plate Micro-Screws | 3 | Architectural estimate |
| **Total** | **17** | Restricted from public Orient catalog |

---

## 2. Independent Sub-Agent Verification Runs
Two independent `horology-researcher` sub-agents were spawned and awaited before finalizing both files:

1. **BOM & Specs Auditor** (`e1cb486a-f9dd-45d3-a89a-088ebaaa05a5`):
   - Verified OEM twin: **Seiko Epson YN56 / YN56A** (day-date); date-only twin: **YN55 / YN55A**.
   - Verified core specs: `27.40 mm` Ø (`29.36 mm` casing Ø w/ spacer), `5.32 mm` base height (`~7.55 mm` w/ cannon pinion), `22 jewels`, `21,600 vph (3 Hz)`, `40 h` reserve, `52°` lift angle (community/timegrapher preset), `Tap 10 (0.90 mm × 0.25 pitch)`, hand holes `1.50 mm` (hour) / `0.90 mm` (minute) / `0.20 mm` (seconds).
   - Verified **left-hand (reverse) thread** on the ratchet wheel screw (loosen **clockwise**, tighten **counter-clockwise**).
   - Verified **Pos. 0** consensus stem release via recessed push-button dimple on movement side.
   - Verified **Diashock-style** shock protection (not Swiss Incabloc).
   - Verified **Orient 46943 → F6922** lineage (legacy 46943 had 21J, no hand-wind, no hacking, and a separate 2 o'clock day pusher; F6922 unified quickset at crown Pos. 1, added manual wind & hacking, and moved to 22J).
   - Flagged factory-restricted Orient/Seiko Epson spare-part numbers and exact jewel map for jewels #16–#22.

2. **Teardown Sequence Auditor** (`46145ce2-93f7-426e-a569-ec631cb31ca1`):
   - Verified uncasing → crown Pos. 0 detent release → mainspring let-down → spacer ring → hands → friction-fit dial removal → dial-side calendar (hour wheel → dial washer → day C-clip → day disc → day driving/corrector/jumper → date maintaining plate/ring → date driving/intermediate/corrector/jumper) → cannon pinion / keyless works / hacking lever → rotor → auto bridge / Magic Lever / reduction train → balance cock & balance → BOTH Diashock settings → pallet cock & fork → train bridge & gear train (cannon pinion MUST come off before center wheel) → ratchet wheel (**LH thread!**) / click / barrel bridge / barrel → bare mainplate.
   - Caught & documented **stem release position discrepancy** (Pos. 0 consensus across Orient/Epson YN guides vs. 1 third-party Caliber Corner note citing furthest-out).
   - Caught & documented **quickset danger zone** (`8:00 PM – 4:00 AM` per Orient manual).
   - Caught & documented **direct-drive center seconds** layout and **friction-fit dial feet into plastic spacer** (no lateral dial-foot screws on standard Ray II / Mako II / Kamasu builds).
   - Supplied standard Moebius lubrication equivalents (`9010`, `9415`, `9504`, `HP-1300/D5`, `8200`, `8217`) since Orient does not release an official factory oiling chart.

---

## 3. Honest 22-Jewel Accounting
Orient / Seiko Epson **does not publicly publish an official jewel-map schematic** for the F6922. Our BOM accounts for all 22 jewels honestly without inventing exact unverified placements:
- **7 individually broken-out jewels:**
  - Balance cock Diashock cap jewel + hole jewel (`2`)
  - Balance mainplate/dial-side Diashock cap jewel + hole jewel (`2`)
  - Pallet fork entry & exit stones (`2`)
  - Impulse jewel / roller pin (`1`)
- **15 grouped pressed-in ruby hole jewels** (`orient-f6922-pressed-hole-jewels`, `quantity: 15`):
  - Going train (escape, 4th, 3rd, and center wheel bearings — typical 8-jewel layout; exact upper/lower center jewel vs. bushing split not publicly verified in an official schematic)
  - Remaining **7 jewels** across pallet/automatic-winding/reduction/barrel/manual-winding interfaces (exact per-position factory confirmation for jewels #16–#22 is unverified publicly).

---

## 4. Public-Source Discrepancies & Unverified Factory-Only Gaps
For full horological transparency, these items are explicitly flagged:
1. **Height (`5.32 mm` vs `~5.72 mm`):** Base movement height on the Epson YN55/YN56 datasheet is **5.32 mm** (`~7.55 mm` total with cannon pinion); some older watch summaries quote `~5.72 mm`. JSON records `5.32 mm` base height.
2. **Center Seconds Drive:** `Teardown Sequence Auditor` and Orient architecture confirm a **direct-drive center seconds** 4th-wheel layout (requiring dial-side cannon pinion removal before extracting the center wheel). One note from `BOM & Specs Auditor` referenced indirect center seconds with tension spring; we use direct-drive center seconds and note the conflicting public claim here for live-bench verification.
3. **Stem Release Position:** Consensus across Orient/Epson YN56A watchmaker guides is **Pos. 0 (crown pushed fully in)**. One third-party database snippet cites furthest-out. Always verify the dimple visually before applying pressure.
4. **Factory Spare Part Numbers & Dimensions (`62/71` parts have `dimensions: null`):** Orient/Seiko Epson restricts official F6922 exploded parts PDFs, screw counts, thread pitches, torque specs, and exact factory part numbers to authorized service centers. All unverified codes are marked `"Factory-restricted (Orient/Epson YN56A)"` and all unverified dimensions are `null`.
5. **Hacking Lever Mounting Side:** Exact routing (dial-side vs. movement-side actuator link) is not confirmed in public text documentation; flagged in Step 13 for visual check on the live movement.
6. **Official Lift Angle:** `52°` is the standard Caliber Corner / community timegrapher preset for F6922 and YN56A, not sourced from an official Orient PDF.
7. **Exact Factory Screw Count & Date Plate Micro-Screws:** No official exploded sheet confirms the exact count; `17` screws (including `2` auto bridge, `3` train bridge, `2` barrel bridge, `2` keyless cover, `3` date plate micro-screws) is a transparent architectural count matching the BOM.

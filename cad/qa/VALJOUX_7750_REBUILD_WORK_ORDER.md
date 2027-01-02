# Valjoux 7750 Blender Rebuild Work Order

Source to edit: the Blender file that actually exports `valjoux-7750.glb` (likely `cad/valjoux_7750_v3.blend`). `valjoux_7750_v2_cad.py` is NOT the GLB source (it yields a 4.37 mm model; the GLB is 8.30 mm).

Needs before starting: an official ETA 7750 technical communication (exploded view + cross-section). Do not invent heights.

## Defects measured in the current GLB
| # | Defect | Measured | Required |
| --- | --- | --- | --- |
| 1 | `Chronograph_Bridge_8500` Y 2.860-3.500 sits below/flush with runners 8062 (3.480), 8000 (3.500), 8020 (3.520) | inverted stack | bridge above runner wheels, jewel seated |
| 2 | `Jewel_Minute_Counter_30` Y 4.99-5.21 | sits in auto bridge 1142 | confirm against tech sheet which bridge holds it |
| 3 | 9 floating jewels/counterbores, e.g. `Jewel_Auto_Reduction` 0.37 mm gap, `Screw_58139_Operating_Lever_Counterbore` 0.76 mm | floating | zero gap to host plate |
| 4 | 124 internal sweep conflicts (e.g. Hammer_Cam_Jumper_8350 under Blocking_Lever_8356, Pallet_Bridge_125 under Barrel_Train_Bridge_106) | conflicts | each part's +Y path clear of parts not yet removed, or teardown order corrected |
| 5 | Total height 8.30 mm vs spec 7.90 mm | +0.40 | 7.90 mm (verify datum: dial seat to top of auto bridge) |
| 6 | `Valjoux7750_Outer_Ring` unmapped (falls to mainplate) | unmapped | map to case-side piece |

Done when `run_fleet_audit.py` shows zero floating, zero conflicts, height within 0.05 mm of the sheet, and the overlay checklist (cad/audits/valjoux-7750_techsheet_and_caliper_audit.md) is ticked.

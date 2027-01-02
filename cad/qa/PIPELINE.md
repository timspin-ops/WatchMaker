# WatchBench Model Accuracy Pipeline

Goal: every caliber model is provably as good as it can be, and the app never claims more than has been measured.

## Gates (a caliber must pass them in order)

| Gate | Name | How | Automated? | Evidence stored |
| --- | --- | --- | --- | --- |
| G0 | Source of truth | `.blend`/`.py` that produced the shipped `.glb` is in `cad/` and reproducible | partly | commit hash, generator |
| G1 | Z-stack and clearance | `scripts/run_fleet_audit.py`: zero floating parts, zero teardown sweep conflicts, overall height matches spec | yes | `cad/audits/<cal>_zstack_report.md` |
| G2 | Tech-sheet overlay | Official exploded drawing as Blender background; outer diameter, height, stem height, bridge outlines, screw count/positions, jewel count | manual + helper | overlay renders + checklist signed |
| G3 | Caliper audit | Donor movement measured with micrometer; fills `screw_catalog.json` and CAD constants | manual | filled audit table |
| G4 | Watchmaker review | Practising watchmaker walks teardown and rebuild in the app | manual | name, date, notes |

## Tier rules (enforced by `scripts/validate_manifest.py`)
- `illustrativeCAD`: default. No claim of accuracy.
- `techSheetChecked`: G1 + G2 pass.
- `caliperVerified`: G1 + G2 + G3 pass.
- `watchmakerReviewed`: G1 to G4 pass.
A caliber that reuses another caliber's GLB inherits at most the tier of that base, and only for the parts that truly match.

## Per-caliber loop
1. Fix source in Blender or Build123d. Never hand-edit the GLB.
2. Export GLB, copy to `Resources/Web3D/`.
3. `python3.13 scripts/run_fleet_audit.py --baseline cad/audits/fleet_summary.json` must not get worse.
4. Fix mapping in `viewer.html` (`pieceKeysForMesh`, `explodeVectorFor`) so each mesh moves with its real host.
5. Update `screw_catalog.json` and caliber JSON from measured data only.
6. Update manifest, run `scripts/validate_manifest.py`, promote tier only if gates pass.

## Priorities
1. tmi-nh35a: closest to verified (documented trace from TMI guide). Target first caliper pass.
2. valjoux-7750: worst audit numbers, highest watchmaker interest. Rebuild in Blender to real 7.90 mm stack.
3. Rest of the 14 own-GLB calibers by audit leaderboard.
4. Shared-base calibers: add real GLBs or keep the amber warnings.

## Rule
No model gets a quality claim in the UI unless its manifest gate says pass.

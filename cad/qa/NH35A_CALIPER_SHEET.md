# NH35A Caliper Audit Sheet (donor movement)

Use a 0.01 mm micrometer, zero before each session. Current values come from `screw_catalog.json` (modelled, unverified). Fill "Measured", then update the catalog and `cad/tmi_nh35a_v5_cad.py` from measured numbers only.

Datum: dial seat = Y 0.

## Overall
| Item | Model (mm) | Measured (mm) |
| --- | ---: | ---: |
| Outer diameter (mainplate) | 27.32 | |
| Total height (dial seat to top of rotor bearing) | 7.43 | |
| Mainplate thickness | 1.48 | |
| Stem height from dial seat | | |

## Screws (paste catalog rows here once measured)
| Catalog id | Location | Model head Ø | Model H | Measured head Ø | Measured H | Thread dir |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Screw_Click_Spring | click spring | 0.92? | 0.90? | | | |
| (run `scripts/...` or copy rows from screw_catalog.json "tmi-nh35a") | | | | | | |

## Axial order (measure each top face height from dial seat)
Barrel bridge, train bridge, balance cock, pallet bridge, auto bridge, rotor bearing top, center/third/fourth wheel top pivots.

Record donor source (brand, lot) since clones differ.

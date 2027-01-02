# GLB Z-Stack & Clearance Audit: `vostok-2416b.glb`

- **File:** `C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\vostok-2416b.glb`
- **Mesh Nodes:** 115
- **Unit Scaling:** auto: meters -> mm (x1000)
- **Detected Modules:** `rotor=True`, `calendar=True`, `dayWheel=False`, `chronograph=False`
- **Thresholds:** `float_tol=0.050 mm`, `overlap_tol=0.005 mm`

## (a) Overall Movement Envelope

| Metric | Value |
| :--- | ---: |
| Mainplate Ø (max XZ) | `24.000 mm` |
| Mainplate X × Z | `23.962 × 24.000 mm` |
| Mainplate Y Range | `[0.000, 1.400] mm` |
| Overall Assembly X × Z | `29.800 × 24.000 mm` |
| Overall Y Range | `[-2.200, 5.000] mm` |
| Total Height (ΔY) | `7.200 mm` |

## (b) `Chronograph_Bridge_8500` vs. Chrono Runner Wheels

_`Chronograph_Bridge_8500` not found in this GLB._

## (c) Floating Jewels, Chatons & Counterbores (0 floating / 19 checked)

_No jewels, chatons, or counterbores exceed the float tolerance._

## (d) Teardown Order Conflicts Along `(0, +ΔY, 0)`

- **Movement-side structural conflicts:** 29 (29 excluding outer ring / mainplate walls)
- **Dial-side conflicts (below mainplate bottom):** 4
- **Counterbore/dark-slot/decorative overlaps:** 5

### Internal Movement-Side Conflicts (Excl. Outer Ring & Mainplate Walls — Top 25 by Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Barrel_Floor_14` | 53 | `mainspringBarrel` | `Mainplate_Vostok2416B` | 54 | `mainplate` | `6.22×0.16×6.22` | `6.190` |
| `Mainspring_Barrel_14` | 53 | `mainspringBarrel` | `Barrel_Lid_14` | 57 | `barrelLidAndMainspring` | `6.22×0.16×6.22` | `6.190` |
| `Center_Wheel_201` | 52 | `centerWheel` | `Mainplate_Vostok2416B` | 54 | `mainplate` | `5.38×0.18×5.38` | `5.214` |
| `Winding_Stem_2416B` | 3 | `windingStem` | `Mainplate_Vostok2416B` | 54 | `mainplate` | `7.76×0.76×0.76` | `4.482` |
| `Third_Wheel_210` | 51 | `thirdWheel` | `Mainplate_Vostok2416B` | 54 | `mainplate` | `3.96×0.18×3.96` | `2.822` |
| `Fourth_Wheel_220` | 50 | `fourthWheel` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `3.56×0.18×3.56` | `2.279` |
| `Fourth_Wheel_220` | 50 | `fourthWheel` | `Mainplate_Vostok2416B` | 54 | `mainplate` | `3.56×0.18×3.56` | `2.279` |
| `Escape_Wheel_705` | 49 | `escapeWheel` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `3.07×0.18×3.06` | `1.689` |
| `Escape_Wheel_705` | 49 | `escapeWheel` | `Mainplate_Vostok2416B` | 54 | `mainplate` | `3.07×0.18×3.06` | `1.689` |
| `Barrel_Bridge_16` | 48 | `barrelBridge` | `Barrel_Arbor_14` | 53 | `mainspringBarrel` | `1.24×0.94×1.24` | `1.445` |
| `Auto_Bridge_Framework_25` | 22 | `autoBridge` | `Reversing_Arbor_2` | 23 | `autoWindingWheels` | `0.68×2.04×0.68` | `0.943` |
| `Winding_Stem_2416B` | 3 | `windingStem` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `7.76×0.16×0.76` | `0.943` |
| `Center_Wheel_Pinion` | 52 | `centerWheel` | `Mainplate_Vostok2416B` | 54 | `mainplate` | `0.60×1.36×0.60` | `0.489` |
| `Pallet_Fork_710` | 34 | `palletFork` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `1.61×0.18×1.67` | `0.486` |
| `Pallet_Fork_710` | 34 | `palletFork` | `Mainplate_Vostok2416B` | 54 | `mainplate` | `1.61×0.18×1.67` | `0.486` |
| `Ratchet_Wheel_20` | 36 | `ratchetWheel` | `Barrel_Arbor_14` | 53 | `mainspringBarrel` | `1.24×0.24×1.24` | `0.369` |
| `Center_Wheel_201` | 52 | `centerWheel` | `Mainspring_Barrel_14` | 53 | `mainspringBarrel` | `2.73×0.18×0.73` | `0.362` |
| `Ratchet_Wheel_20` | 36 | `ratchetWheel` | `Crown_Wheel_19` | 38 | `crownWheel` | `0.36×0.24×2.86` | `0.244` |
| `Center_Wheel_Pinion` | 52 | `centerWheel` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `0.60×0.36×0.60` | `0.130` |
| `Pallet_Fork_710` | 34 | `palletFork` | `Escape_Wheel_705` | 49 | `escapeWheel` | `0.98×0.18×0.54` | `0.096` |
| `Balance_Regulator_Arm` | 30 | `balanceComplete` | `Soviet_Star_Shock_Spring` | 55 | `shockLyreSpring` | `1.14×0.04×0.86` | `0.034` |
| `Winding_Pinion_2416B` | 3 | `windingStem` | `Barrel_Bridge_16` | 48 | `barrelBridge` | `1.04×0.04×0.62` | `0.026` |
| `Pallet_Entry_Stone` | 34 | `palletFork` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `0.32×0.20×0.32` | `0.020` |
| `Pallet_Entry_Stone` | 34 | `palletFork` | `Mainplate_Vostok2416B` | 54 | `mainplate` | `0.32×0.20×0.32` | `0.020` |
| `Pallet_Exit_Stone` | 34 | `palletFork` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `0.32×0.20×0.32` | `0.020` |

### Dial-Side Conflicts (Top 15 by Overlap Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Dial_Washer_Shim` | 11 | `dialWasher` | `Date_Cover_Plate` | 14 | `dateCoverPlate` | `5.20×0.08×5.20` | `2.163` |
| `Dial_Washer_Shim` | 11 | `dialWasher` | `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `1.52×0.08×1.52` | `0.185` |
| `Date_Cover_Screw_1` | 13 | `dateCoverScrews` | `Date_Cover_Plate` | 14 | `dateCoverPlate` | `0.88×0.10×0.88` | `0.077` |
| `Date_Cover_Screw_2` | 13 | `dateCoverScrews` | `Date_Cover_Plate` | 14 | `dateCoverPlate` | `0.88×0.10×0.88` | `0.077` |

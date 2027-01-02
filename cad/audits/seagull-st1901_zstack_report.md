# GLB Z-Stack & Clearance Audit: `seagull-st1901.glb`

- **File:** `C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\seagull-st1901.glb`
- **Mesh Nodes:** 125
- **Unit Scaling:** auto: meters -> mm (x1000)
- **Detected Modules:** `rotor=False`, `calendar=False`, `dayWheel=False`, `chronograph=True`
- **Thresholds:** `float_tol=0.050 mm`, `overlap_tol=0.005 mm`

## (a) Overall Movement Envelope

| Metric | Value |
| :--- | ---: |
| Mainplate Ø (max XZ) | `31.220 mm` |
| Mainplate X × Z | `31.132 × 31.220 mm` |
| Mainplate Y Range | `[0.000, 2.720] mm` |
| Overall Assembly X × Z | `37.060 × 31.220 mm` |
| Overall Y Range | `[-1.740, 4.830] mm` |
| Total Height (ΔY) | `6.570 mm` |

## (b) `Chronograph_Bridge_8500` vs. Chrono Runner Wheels

_`Chronograph_Bridge_8500` not found in this GLB._

## (c) Floating Jewels, Chatons & Counterbores (0 floating / 19 checked)

_No jewels, chatons, or counterbores exceed the float tolerance._

## (d) Teardown Order Conflicts Along `(0, +ΔY, 0)`

- **Movement-side structural conflicts:** 44 (44 excluding outer ring / mainplate walls)
- **Dial-side conflicts (below mainplate bottom):** 0
- **Counterbore/dark-slot/decorative overlaps:** 1

### Internal Movement-Side Conflicts (Excl. Outer Ring & Mainplate Walls — Top 25 by Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Mainspring_Barrel_14` | 53 | `mainspringBarrel` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `10.45×0.70×10.45` | `76.395` |
| `Mainspring_Coil_14` | 53 | `mainspringBarrel` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `8.27×0.60×8.16` | `40.482` |
| `Balance_Wheel_23` | 30 | `balanceComplete` | `Barrel_And_Train_Bridge_106` | 45 | `trainBridge` | `9.90×0.34×9.90` | `33.323` |
| `Barrel_Floor_14` | 53 | `mainspringBarrel` | `Mainplate_ST1901` | 54 | `mainplate` | `9.24×0.16×9.24` | `13.660` |
| `Center_Wheel_201` | 52 | `centerWheel` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `6.50×0.20×6.50` | `8.461` |
| `Winding_Stem_ST19` | 3 | `windingStem` | `Mainplate_ST1901` | 54 | `mainplate` | `11.32×0.76×0.76` | `6.537` |
| `Third_Wheel_210` | 51 | `thirdWheel` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `4.98×0.20×4.98` | `4.967` |
| `Fourth_Wheel_220` | 50 | `fourthWheel` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `4.58×0.20×4.58` | `4.204` |
| `Escape_Wheel_705` | 49 | `escapeWheel` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `3.44×0.18×3.44` | `2.131` |
| `Pusher_Reset_Shaft` | 4 | `chronoPushers/pusherSpringsAndClips` | `Operating_Lever_Chrono` | 25 | `chronoBrakeAndJumper` | `1.86×0.26×4.14` | `1.999` |
| `Chronograph_Bridge_Y` | 27 | `chronoBridge` | `Screw_901_Balance_Cock` | 29 | `balanceCockScrew` | `1.76×1.52×0.70` | `1.872` |
| `Barrel_And_Train_Bridge_106` | 45 | `trainBridge` | `Barrel_Arbor_14` | 53 | `mainspringBarrel` | `1.36×0.52×1.36` | `0.961` |
| `Ratchet_Wheel_20` | 36 | `ratchetWheel` | `Crown_Wheel_19` | 38 | `crownWheel` | `2.57×0.24×1.53` | `0.941` |
| `Center_Wheel_201` | 52 | `centerWheel` | `Mainspring_Barrel_14` | 53 | `mainspringBarrel` | `1.68×0.20×2.28` | `0.762` |
| `Pallet_Fork_710` | 34 | `palletFork` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `2.01×0.18×1.61` | `0.583` |
| `Ratchet_Wheel_20` | 36 | `ratchetWheel` | `Barrel_Arbor_14` | 53 | `mainspringBarrel` | `1.36×0.24×1.36` | `0.444` |
| `Winding_Pinion_ST19` | 3 | `windingStem` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `1.06×0.24×1.64` | `0.417` |
| `Pusher_Reset_Return_Spring` | 4 | `chronoPushers/pusherSpringsAndClips` | `Operating_Spring_Chrono` | 25 | `chronoBrakeAndJumper` | `1.39×0.12×2.41` | `0.402` |
| `Pallet_Fork_710` | 34 | `palletFork` | `Escape_Wheel_705` | 49 | `escapeWheel` | `1.38×0.18×1.52` | `0.375` |
| `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `Center_Wheel_Pinion` | 52 | `centerWheel` | `0.72×0.72×0.72` | `0.373` |
| `Sliding_Pinion_ST19` | 3 | `windingStem` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `1.10×0.20×1.56` | `0.343` |
| `Barrel_And_Train_Bridge_106` | 45 | `trainBridge` | `Center_Wheel_Pinion` | 52 | `centerWheel` | `0.72×0.52×0.72` | `0.269` |
| `Pallet_Bridge_125` | 33 | `palletBridge` | `Barrel_And_Train_Bridge_106` | 45 | `trainBridge` | `2.28×0.04×2.08` | `0.190` |
| `Incabloc_Housing_Dark` | 30 | `balanceComplete` | `Incabloc_Lyre_Spring_Clip` | 55 | `shockLyreSpring` | `2.64×0.02×3.32` | `0.175` |
| `Escape_Pinion` | 49 | `escapeWheel` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `0.36×1.28×0.36` | `0.166` |

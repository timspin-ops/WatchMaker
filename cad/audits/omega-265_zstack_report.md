# GLB Z-Stack & Clearance Audit: `omega-265.glb`

- **File:** `C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\omega-265.glb`
- **Mesh Nodes:** 93
- **Unit Scaling:** auto: meters -> mm (x1000)
- **Detected Modules:** `rotor=False`, `calendar=False`, `dayWheel=False`, `chronograph=False`
- **Thresholds:** `float_tol=0.050 mm`, `overlap_tol=0.005 mm`

## (a) Overall Movement Envelope

| Metric | Value |
| :--- | ---: |
| Mainplate Ø (max XZ) | `30.500 mm` |
| Mainplate X × Z | `30.500 × 30.500 mm` |
| Mainplate Y Range | `[0.000, 1.368] mm` |
| Overall Assembly X × Z | `33.197 × 30.500 mm` |
| Overall Y Range | `[-1.204, 4.050] mm` |
| Total Height (ΔY) | `5.254 mm` |

## (b) `Chronograph_Bridge_8500` vs. Chrono Runner Wheels

_`Chronograph_Bridge_8500` not found in this GLB._

## (c) Floating Jewels, Chatons & Counterbores (0 floating / 29 checked)

_No jewels, chatons, or counterbores exceed the float tolerance._

## (d) Teardown Order Conflicts Along `(0, +ΔY, 0)`

- **Movement-side structural conflicts:** 79 (79 excluding outer ring / mainplate walls)
- **Dial-side conflicts (below mainplate bottom):** 0
- **Counterbore/dark-slot/decorative overlaps:** 2

### Internal Movement-Side Conflicts (Excl. Outer Ring & Mainplate Walls — Top 25 by Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Train_Wheel_Bridge_1003` | 45 | `trainBridge` | `Barrel_Bridge_1001` | 48 | `barrelBridge` | `3.99×1.64×16.34` | `107.075` |
| `Winding_Stem_401` | 3 | `windingStem` | `Barrel_Bridge_1001` | 48 | `barrelBridge` | `6.79×1.27×3.83` | `32.982` |
| `Keyless_Jumper_Bridge_445` | 17 | `yokeAndYokeSpring` | `Mainplate_100` | 54 | `mainplate` | `4.94×0.17×10.75` | `8.932` |
| `Balance_Wheel_23` | 30 | `balanceComplete` | `Train_Wheel_Bridge_1003` | 45 | `trainBridge` | `2.07×0.36×9.23` | `6.851` |
| `Dial_Minute_Wheel` | 12 | `cannonPinionAndMinute` | `Mainplate_100` | 54 | `mainplate` | `5.60×0.19×5.61` | `5.951` |
| `Dial_Hour_Wheel` | 12 | `cannonPinionAndMinute` | `Mainplate_100` | 54 | `mainplate` | `5.39×0.19×5.39` | `5.494` |
| `Setting_Wheel_450` | 12 | `cannonPinionAndMinute` | `Mainplate_100` | 54 | `mainplate` | `4.50×0.19×4.50` | `3.840` |
| `Keyless_Setting_Lever_6` | 2 | `settingLeverScrew` | `Mainplate_100` | 54 | `mainplate` | `5.22×0.19×3.60` | `3.561` |
| `Sliding_Pinion_407` | 3 | `windingStem` | `Mainplate_100` | 54 | `mainplate` | `2.28×0.67×2.28` | `3.507` |
| `Winding_Pinion_410` | 3 | `windingStem` | `Mainplate_100` | 54 | `mainplate` | `2.18×0.63×2.18` | `2.996` |
| `Train_Wheel_Bridge_1003` | 45 | `trainBridge` | `Screw_Barrel_Bot_5105` | 47 | `barrelBridgeScrew2` | `1.62×1.13×1.62` | `2.948` |
| `Mainspring_Barrel_180` | 53 | `mainspringBarrel` | `Barrel_Lid_182` | 57 | `barrelLidAndMainspring` | `11.14×0.02×11.14` | `2.612` |
| `Keyless_Setting_Lever_6` | 2 | `settingLeverScrew` | `Winding_Stem_401` | 3 | `windingStem` | `4.75×0.19×2.86` | `2.571` |
| `Dial_Washer_Shim` | 11 | `dialWasher` | `Mainplate_100` | 54 | `mainplate` | `5.50×0.08×5.50` | `2.544` |
| `Barrel_Bridge_1001` | 48 | `barrelBridge` | `Barrel_Arbor_195` | 53 | `mainspringBarrel` | `1.24×1.64×1.24` | `2.543` |
| `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `Mainplate_100` | 54 | `mainplate` | `1.91×0.69×1.91` | `2.530` |
| `Ratchet_Wheel_20` | 36 | `ratchetWheel` | `Crown_Wheel_19` | 38 | `crownWheel` | `3.62×0.29×1.95` | `2.081` |
| `Balance_Wheel_23` | 30 | `balanceComplete` | `Pallet_Bridge_1005` | 33 | `palletBridge` | `2.52×0.36×2.07` | `1.867` |
| `Keyless_Yoke_7` | 17 | `yokeAndYokeSpring` | `Mainplate_100` | 54 | `mainplate` | `2.96×0.19×3.27` | `1.834` |
| `Keyless_Yoke_Spring_8` | 17 | `yokeAndYokeSpring` | `Mainplate_100` | 54 | `mainplate` | `3.60×0.15×2.01` | `1.068` |
| `Pallet_Fork_710` | 34 | `palletFork` | `Train_Wheel_Bridge_1003` | 45 | `trainBridge` | `1.48×0.17×4.10` | `1.022` |
| `Watch_Dial_Face` | 10 | `watchDial` | `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `1.91×0.27×1.91` | `0.997` |
| `Keyless_Setting_Lever_6` | 2 | `settingLeverScrew` | `Sliding_Pinion_407` | 3 | `windingStem` | `2.28×0.19×2.09` | `0.901` |
| `Pallet_Fork_710` | 34 | `palletFork` | `Escape_Wheel_705` | 49 | `escapeWheel` | `3.36×0.15×1.76` | `0.872` |
| `Keyless_Setting_Lever_6` | 2 | `settingLeverScrew` | `Setting_Wheel_450` | 12 | `cannonPinionAndMinute` | `3.49×0.15×1.64` | `0.842` |

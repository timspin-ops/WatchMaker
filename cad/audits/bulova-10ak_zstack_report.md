# GLB Z-Stack & Clearance Audit: `bulova-10ak.glb`

- **File:** `C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\bulova-10ak.glb`
- **Mesh Nodes:** 93
- **Unit Scaling:** auto: meters -> mm (x1000)
- **Detected Modules:** `rotor=False`, `calendar=False`, `dayWheel=False`, `chronograph=False`
- **Thresholds:** `float_tol=0.050 mm`, `overlap_tol=0.005 mm`

## (a) Overall Movement Envelope

| Metric | Value |
| :--- | ---: |
| Mainplate Ø (max XZ) | `23.800 mm` |
| Mainplate X × Z | `23.800 × 23.800 mm` |
| Mainplate Y Range | `[0.000, 1.418] mm` |
| Overall Assembly X × Z | `25.905 × 23.800 mm` |
| Overall Y Range | `[-0.756, 4.200] mm` |
| Total Height (ΔY) | `4.956 mm` |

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
| `Train_Wheel_Bridge_106` | 45 | `trainBridge` | `Barrel_Bridge_105` | 48 | `barrelBridge` | `3.12×1.70×12.75` | `67.614` |
| `Winding_Stem_401` | 3 | `windingStem` | `Barrel_Bridge_105` | 48 | `barrelBridge` | `5.30×0.82×2.99` | `13.018` |
| `Keyless_Jumper_Bridge_445` | 17 | `yokeAndYokeSpring` | `Mainplate_100` | 54 | `mainplate` | `3.85×0.17×8.39` | `5.640` |
| `Balance_Wheel_23` | 30 | `balanceComplete` | `Train_Wheel_Bridge_106` | 45 | `trainBridge` | `1.62×0.37×7.20` | `4.326` |
| `Dial_Minute_Wheel` | 12 | `cannonPinionAndMinute` | `Mainplate_100` | 54 | `mainplate` | `4.37×0.20×4.38` | `3.758` |
| `Dial_Hour_Wheel` | 12 | `cannonPinionAndMinute` | `Mainplate_100` | 54 | `mainplate` | `4.20×0.20×4.20` | `3.469` |
| `Setting_Wheel_450` | 12 | `cannonPinionAndMinute` | `Mainplate_100` | 54 | `mainplate` | `3.51×0.20×3.51` | `2.425` |
| `Keyless_Setting_Lever_6` | 2 | `settingLeverScrew` | `Mainplate_100` | 54 | `mainplate` | `4.08×0.20×2.81` | `2.248` |
| `Sliding_Pinion_407` | 3 | `windingStem` | `Mainplate_100` | 54 | `mainplate` | `1.78×0.70×1.78` | `2.214` |
| `Winding_Pinion_410` | 3 | `windingStem` | `Mainplate_100` | 54 | `mainplate` | `1.70×0.65×1.70` | `1.892` |
| `Train_Wheel_Bridge_106` | 45 | `trainBridge` | `Screw_Barrel_Bot_5105` | 47 | `barrelBridgeScrew2` | `1.26×1.17×1.26` | `1.862` |
| `Mainspring_Barrel_180` | 53 | `mainspringBarrel` | `Barrel_Lid_182` | 57 | `barrelLidAndMainspring` | `8.69×0.02×8.69` | `1.649` |
| `Keyless_Setting_Lever_6` | 2 | `settingLeverScrew` | `Winding_Stem_401` | 3 | `windingStem` | `3.70×0.20×2.23` | `1.623` |
| `Dial_Washer_Shim` | 11 | `dialWasher` | `Mainplate_100` | 54 | `mainplate` | `4.29×0.09×4.29` | `1.607` |
| `Barrel_Bridge_105` | 48 | `barrelBridge` | `Barrel_Arbor_195` | 53 | `mainspringBarrel` | `0.97×1.70×0.97` | `1.606` |
| `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `Mainplate_100` | 54 | `mainplate` | `1.49×0.72×1.49` | `1.597` |
| `Ratchet_Wheel_20` | 36 | `ratchetWheel` | `Crown_Wheel_19` | 38 | `crownWheel` | `2.82×0.31×1.52` | `1.314` |
| `Balance_Wheel_23` | 30 | `balanceComplete` | `Pallet_Bridge_125` | 33 | `palletBridge` | `1.96×0.37×1.62` | `1.179` |
| `Keyless_Yoke_7` | 17 | `yokeAndYokeSpring` | `Mainplate_100` | 54 | `mainplate` | `2.31×0.20×2.55` | `1.158` |
| `Winding_Stem_401` | 3 | `windingStem` | `Barrel_Lid_182` | 57 | `barrelLidAndMainspring` | `3.81×0.14×1.63` | `0.901` |
| `Keyless_Yoke_Spring_8` | 17 | `yokeAndYokeSpring` | `Mainplate_100` | 54 | `mainplate` | `2.81×0.15×1.57` | `0.674` |
| `Pallet_Fork_710` | 34 | `palletFork` | `Train_Wheel_Bridge_106` | 45 | `trainBridge` | `1.15×0.17×3.20` | `0.645` |
| `Watch_Dial_Face` | 10 | `watchDial` | `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `1.49×0.28×1.49` | `0.629` |
| `Keyless_Setting_Lever_6` | 2 | `settingLeverScrew` | `Sliding_Pinion_407` | 3 | `windingStem` | `1.78×0.20×1.63` | `0.569` |
| `Pallet_Fork_710` | 34 | `palletFork` | `Escape_Wheel_705` | 49 | `escapeWheel` | `2.62×0.15×1.38` | `0.551` |

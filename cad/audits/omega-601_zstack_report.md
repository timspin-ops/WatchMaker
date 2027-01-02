# GLB Z-Stack & Clearance Audit: `omega-601.glb`

- **File:** `C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\omega-601.glb`
- **Mesh Nodes:** 99
- **Unit Scaling:** auto: meters -> mm (x1000)
- **Detected Modules:** `rotor=False`, `calendar=False`, `dayWheel=False`, `chronograph=False`
- **Thresholds:** `float_tol=0.050 mm`, `overlap_tol=0.005 mm`

## (a) Overall Movement Envelope

| Metric | Value |
| :--- | ---: |
| Mainplate Ø (max XZ) | `27.900 mm` |
| Mainplate X × Z | `27.900 × 27.900 mm` |
| Mainplate Y Range | `[0.000, 1.131] mm` |
| Overall Assembly X × Z | `30.367 × 27.900 mm` |
| Overall Y Range | `[-1.164, 3.350] mm` |
| Total Height (ΔY) | `4.514 mm` |

## (b) `Chronograph_Bridge_8500` vs. Chrono Runner Wheels

_`Chronograph_Bridge_8500` not found in this GLB._

## (c) Floating Jewels, Chatons & Counterbores (0 floating / 33 checked)

_No jewels, chatons, or counterbores exceed the float tolerance._

## (d) Teardown Order Conflicts Along `(0, +ΔY, 0)`

- **Movement-side structural conflicts:** 95 (95 excluding outer ring / mainplate walls)
- **Dial-side conflicts (below mainplate bottom):** 0
- **Counterbore/dark-slot/decorative overlaps:** 2

### Internal Movement-Side Conflicts (Excl. Outer Ring & Mainplate Walls — Top 25 by Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Train_Wheel_Bridge_106` | 45 | `trainBridge` | `Barrel_Bridge_105` | 48 | `barrelBridge` | `3.65×1.36×14.95` | `74.111` |
| `Winding_Stem_401` | 3 | `windingStem` | `Barrel_Bridge_105` | 48 | `barrelBridge` | `6.21×1.22×3.51` | `26.490` |
| `Keyless_Jumper_Bridge_445` | 17 | `yokeAndYokeSpring` | `Mainplate_100` | 54 | `mainplate` | `4.52×0.14×9.83` | `6.182` |
| `Balance_Wheel_23` | 30 | `balanceComplete` | `Train_Wheel_Bridge_106` | 45 | `trainBridge` | `1.90×0.30×8.45` | `4.742` |
| `Dial_Minute_Wheel` | 12 | `cannonPinionAndMinute` | `Mainplate_100` | 54 | `mainplate` | `5.13×0.16×5.13` | `4.119` |
| `Dial_Hour_Wheel` | 12 | `cannonPinionAndMinute` | `Mainplate_100` | 54 | `mainplate` | `4.93×0.16×4.93` | `3.803` |
| `Setting_Wheel_450` | 12 | `cannonPinionAndMinute` | `Mainplate_100` | 54 | `mainplate` | `4.12×0.16×4.12` | `2.658` |
| `Keyless_Setting_Lever_6` | 2 | `settingLeverScrew` | `Mainplate_100` | 54 | `mainplate` | `4.78×0.16×3.29` | `2.464` |
| `Sliding_Pinion_407` | 3 | `windingStem` | `Mainplate_100` | 54 | `mainplate` | `2.09×0.56×2.09` | `2.427` |
| `Winding_Pinion_410` | 3 | `windingStem` | `Mainplate_100` | 54 | `mainplate` | `1.99×0.52×1.99` | `2.073` |
| `Train_Wheel_Bridge_106` | 45 | `trainBridge` | `Screw_Barrel_Bot_5105` | 47 | `barrelBridgeScrew2` | `1.48×0.93×1.48` | `2.040` |
| `Mainspring_Barrel_180` | 53 | `mainspringBarrel` | `Barrel_Lid_182` | 57 | `barrelLidAndMainspring` | `10.19×0.02×10.19` | `1.808` |
| `Keyless_Setting_Lever_6` | 2 | `settingLeverScrew` | `Winding_Stem_401` | 3 | `windingStem` | `4.34×0.16×2.62` | `1.780` |
| `Dial_Washer_Shim` | 11 | `dialWasher` | `Mainplate_100` | 54 | `mainplate` | `5.03×0.07×5.03` | `1.761` |
| `Barrel_Bridge_105` | 48 | `barrelBridge` | `Barrel_Arbor_195` | 53 | `mainspringBarrel` | `1.14×1.36×1.14` | `1.760` |
| `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `Mainplate_100` | 54 | `mainplate` | `1.75×0.57×1.75` | `1.751` |
| `Ratchet_Wheel_20` | 36 | `ratchetWheel` | `Crown_Wheel_19` | 38 | `crownWheel` | `3.31×0.24×1.79` | `1.441` |
| `Balance_Wheel_23` | 30 | `balanceComplete` | `Pallet_Bridge_125` | 33 | `palletBridge` | `2.30×0.30×1.90` | `1.292` |
| `Keyless_Yoke_7` | 17 | `yokeAndYokeSpring` | `Mainplate_100` | 54 | `mainplate` | `2.71×0.16×2.99` | `1.270` |
| `Winding_Stem_401` | 3 | `windingStem` | `Screw_Crown_Wheel_5420` | 37 | `crownScrew` | `1.97×0.31×1.97` | `1.212` |
| `Keyless_Yoke_Spring_8` | 17 | `yokeAndYokeSpring` | `Mainplate_100` | 54 | `mainplate` | `3.30×0.12×1.84` | `0.739` |
| `Pallet_Fork_710` | 34 | `palletFork` | `Train_Wheel_Bridge_106` | 45 | `trainBridge` | `1.35×0.14×3.75` | `0.707` |
| `Watch_Dial_Face` | 10 | `watchDial` | `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `1.75×0.23×1.75` | `0.690` |
| `Keyless_Setting_Lever_6` | 2 | `settingLeverScrew` | `Sliding_Pinion_407` | 3 | `windingStem` | `2.09×0.16×1.91` | `0.624` |
| `Pallet_Fork_710` | 34 | `palletFork` | `Escape_Wheel_705` | 49 | `escapeWheel` | `3.07×0.12×1.61` | `0.603` |

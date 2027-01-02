# GLB Z-Stack & Clearance Audit: `longines-30l.glb`

- **File:** `C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\longines-30l.glb`
- **Mesh Nodes:** 97
- **Unit Scaling:** auto: meters -> mm (x1000)
- **Detected Modules:** `rotor=False`, `calendar=False`, `dayWheel=False`, `chronograph=False`
- **Thresholds:** `float_tol=0.050 mm`, `overlap_tol=0.005 mm`

## (a) Overall Movement Envelope

| Metric | Value |
| :--- | ---: |
| Mainplate Ø (max XZ) | `30.000 mm` |
| Mainplate X × Z | `30.000 × 30.000 mm` |
| Mainplate Y Range | `[0.000, 1.351] mm` |
| Overall Assembly X × Z | `32.653 × 30.000 mm` |
| Overall Y Range | `[-1.181, 4.000] mm` |
| Total Height (ΔY) | `5.181 mm` |

## (b) `Chronograph_Bridge_8500` vs. Chrono Runner Wheels

_`Chronograph_Bridge_8500` not found in this GLB._

## (c) Floating Jewels, Chatons & Counterbores (0 floating / 33 checked)

_No jewels, chatons, or counterbores exceed the float tolerance._

## (d) Teardown Order Conflicts Along `(0, +ΔY, 0)`

- **Movement-side structural conflicts:** 88 (88 excluding outer ring / mainplate walls)
- **Dial-side conflicts (below mainplate bottom):** 0
- **Counterbore/dark-slot/decorative overlaps:** 2

### Internal Movement-Side Conflicts (Excl. Outer Ring & Mainplate Walls — Top 25 by Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Train_Wheel_Bridge_125` | 45 | `trainBridge` | `Barrel_Bridge_121` | 48 | `barrelBridge` | `3.93×1.62×16.07` | `102.314` |
| `Winding_Stem_401` | 3 | `windingStem` | `Barrel_Bridge_121` | 48 | `barrelBridge` | `6.68×1.24×3.77` | `31.320` |
| `Keyless_Jumper_Bridge_445` | 17 | `yokeAndYokeSpring` | `Mainplate_100` | 54 | `mainplate` | `4.86×0.17×10.57` | `8.535` |
| `Balance_Wheel_23` | 30 | `balanceComplete` | `Train_Wheel_Bridge_125` | 45 | `trainBridge` | `2.04×0.35×9.08` | `6.546` |
| `Dial_Minute_Wheel` | 12 | `cannonPinionAndMinute` | `Mainplate_100` | 54 | `mainplate` | `5.51×0.19×5.52` | `5.686` |
| `Dial_Hour_Wheel` | 12 | `cannonPinionAndMinute` | `Mainplate_100` | 54 | `mainplate` | `5.30×0.19×5.30` | `5.250` |
| `Setting_Wheel_450` | 12 | `cannonPinionAndMinute` | `Mainplate_100` | 54 | `mainplate` | `4.43×0.19×4.43` | `3.670` |
| `Keyless_Setting_Lever_6` | 2 | `settingLeverScrew` | `Mainplate_100` | 54 | `mainplate` | `5.14×0.19×3.54` | `3.402` |
| `Sliding_Pinion_407` | 3 | `windingStem` | `Mainplate_100` | 54 | `mainplate` | `2.24×0.66×2.24` | `3.351` |
| `Winding_Pinion_410` | 3 | `windingStem` | `Mainplate_100` | 54 | `mainplate` | `2.14×0.62×2.14` | `2.862` |
| `Train_Wheel_Bridge_125` | 45 | `trainBridge` | `Screw_Barrel_Bot_5105` | 47 | `barrelBridgeScrew2` | `1.59×1.11×1.59` | `2.817` |
| `Mainspring_Barrel_180` | 53 | `mainspringBarrel` | `Barrel_Lid_182` | 57 | `barrelLidAndMainspring` | `10.96×0.02×10.96` | `2.496` |
| `Keyless_Setting_Lever_6` | 2 | `settingLeverScrew` | `Winding_Stem_401` | 3 | `windingStem` | `4.67×0.19×2.81` | `2.457` |
| `Dial_Washer_Shim` | 11 | `dialWasher` | `Mainplate_100` | 54 | `mainplate` | `5.41×0.08×5.41` | `2.431` |
| `Barrel_Bridge_121` | 48 | `barrelBridge` | `Barrel_Arbor_195` | 53 | `mainspringBarrel` | `1.22×1.62×1.22` | `2.430` |
| `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `Mainplate_100` | 54 | `mainplate` | `1.88×0.69×1.88` | `2.417` |
| `Ratchet_Wheel_20` | 36 | `ratchetWheel` | `Crown_Wheel_19` | 38 | `crownWheel` | `3.56×0.29×1.92` | `1.989` |
| `Balance_Wheel_23` | 30 | `balanceComplete` | `Pallet_Bridge_125` | 33 | `palletBridge` | `2.48×0.35×2.04` | `1.784` |
| `Keyless_Yoke_7` | 17 | `yokeAndYokeSpring` | `Mainplate_100` | 54 | `mainplate` | `2.92×0.19×3.21` | `1.753` |
| `Keyless_Yoke_Spring_8` | 17 | `yokeAndYokeSpring` | `Mainplate_100` | 54 | `mainplate` | `3.54×0.15×1.98` | `1.021` |
| `Pallet_Fork_710` | 34 | `palletFork` | `Train_Wheel_Bridge_125` | 45 | `trainBridge` | `1.46×0.17×4.04` | `0.976` |
| `Watch_Dial_Face` | 10 | `watchDial` | `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `1.88×0.27×1.88` | `0.952` |
| `Keyless_Setting_Lever_6` | 2 | `settingLeverScrew` | `Sliding_Pinion_407` | 3 | `windingStem` | `2.24×0.19×2.05` | `0.861` |
| `Pallet_Fork_710` | 34 | `palletFork` | `Escape_Wheel_705` | 49 | `escapeWheel` | `3.30×0.15×1.73` | `0.833` |
| `Keyless_Setting_Lever_6` | 2 | `settingLeverScrew` | `Setting_Wheel_450` | 12 | `cannonPinionAndMinute` | `3.43×0.15×1.61` | `0.805` |

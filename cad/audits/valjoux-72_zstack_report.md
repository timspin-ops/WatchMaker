# GLB Z-Stack & Clearance Audit: `valjoux-72.glb`

- **File:** `C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\valjoux-72.glb`
- **Mesh Nodes:** 142
- **Unit Scaling:** auto: meters -> mm (x1000)
- **Detected Modules:** `rotor=False`, `calendar=False`, `dayWheel=False`, `chronograph=True`
- **Thresholds:** `float_tol=0.050 mm`, `overlap_tol=0.005 mm`

## (a) Overall Movement Envelope

| Metric | Value |
| :--- | ---: |
| Mainplate Ø (max XZ) | `29.500 mm` |
| Mainplate X × Z | `29.413 × 29.500 mm` |
| Mainplate Y Range | `[0.000, 1.650] mm` |
| Overall Assembly X × Z | `35.300 × 29.500 mm` |
| Overall Y Range | `[-1.860, 6.250] mm` |
| Total Height (ΔY) | `8.110 mm` |

## (b) `Chronograph_Bridge_8500` vs. Chrono Runner Wheels

_`Chronograph_Bridge_8500` not found in this GLB._

## (c) Floating Jewels, Chatons & Counterbores (0 floating / 18 checked)

_No jewels, chatons, or counterbores exceed the float tolerance._

## (d) Teardown Order Conflicts Along `(0, +ΔY, 0)`

- **Movement-side structural conflicts:** 72 (72 excluding outer ring / mainplate walls)
- **Dial-side conflicts (below mainplate bottom):** 0
- **Counterbore/dark-slot/decorative overlaps:** 3

### Internal Movement-Side Conflicts (Excl. Outer Ring & Mainplate Walls — Top 25 by Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Chronograph_Bridge_Horseshoe` | 27 | `chronoBridge` | `Balance_Cock_24` | 30 | `balanceComplete` | `11.44×3.47×1.84` | `73.048` |
| `Balance_Wheel_23` | 30 | `balanceComplete` | `Barrel_And_Train_Bridge_106` | 45 | `trainBridge` | `9.50×0.40×7.45` | `28.310` |
| `Mainspring_Barrel_14` | 53 | `mainspringBarrel` | `Barrel_Lid_14` | 57 | `barrelLidAndMainspring` | `8.64×0.16×8.64` | `11.944` |
| `Barrel_Floor_14` | 53 | `mainspringBarrel` | `Mainplate_Valjoux72` | 54 | `mainplate` | `8.64×0.16×8.64` | `11.944` |
| `Pallet_Bridge_125` | 33 | `palletBridge` | `Barrel_And_Train_Bridge_106` | 45 | `trainBridge` | `2.32×1.65×2.12` | `8.115` |
| `Dial_Hour_Wheel` | 12 | `cannonPinionAndMinute` | `Mainplate_Valjoux72` | 54 | `mainplate` | `5.56×0.20×5.56` | `6.189` |
| `Hairspring_Nivarox` | 30 | `balanceComplete` | `Barrel_And_Train_Bridge_106` | 45 | `trainBridge` | `6.78×0.14×5.92` | `5.611` |
| `Winding_Stem_V72` | 3 | `windingStem` | `Mainplate_Valjoux72` | 54 | `mainplate` | `10.46×0.72×0.72` | `5.422` |
| `Keyless_Setting_Lever_6` | 2 | `settingLeverScrew` | `Mainplate_Valjoux72` | 54 | `mainplate` | `4.93×0.24×4.20` | `4.973` |
| `Dial_Minute_Wheel` | 12 | `cannonPinionAndMinute` | `Mainplate_Valjoux72` | 54 | `mainplate` | `4.74×0.20×4.74` | `4.485` |
| `Barrel_And_Train_Bridge_106` | 45 | `trainBridge` | `Barrel_Arbor_14` | 53 | `mainspringBarrel` | `1.36×2.09×1.36` | `3.864` |
| `Pusher_Start_Stop_Shaft` | 4 | `chronoPushers/pusherSpringsAndClips` | `Balance_Cock_24` | 30 | `balanceComplete` | `1.26×0.72×4.01` | `3.642` |
| `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `Mainplate_Valjoux72` | 54 | `mainplate` | `1.84×0.88×1.84` | `2.979` |
| `Dial_Washer_Shim` | 11 | `dialWasher` | `Mainplate_Valjoux72` | 54 | `mainplate` | `5.70×0.08×5.70` | `2.599` |
| `Keyless_Yoke_7` | 17 | `yokeAndYokeSpring` | `Mainplate_Valjoux72` | 54 | `mainplate` | `2.98×0.22×3.42` | `2.245` |
| `Pusher_Reset_Shaft` | 4 | `chronoPushers/pusherSpringsAndClips` | `Operating_Lever_Chrono` | 25 | `chronoBrakeAndJumper` | `2.51×0.22×4.01` | `2.214` |
| `Balance_Wheel_23` | 30 | `balanceComplete` | `Escape_Wheel_705` | 49 | `escapeWheel` | `3.33×0.18×3.33` | `1.996` |
| `Balance_Wheel_23` | 30 | `balanceComplete` | `Pallet_Bridge_125` | 33 | `palletBridge` | `2.32×0.40×2.12` | `1.967` |
| `Screw_58139_Chrono_2` | 24 | `chronoShoulderScrews` | `Balance_Cock_24` | 30 | `balanceComplete` | `1.48×1.35×0.90` | `1.798` |
| `Chronograph_Bridge_Horseshoe` | 27 | `chronoBridge` | `Center_Wheel_Pinion` | 52 | `centerWheel` | `0.68×3.47×0.68` | `1.604` |
| `Pusher_Start_Stop_Return_Spring` | 4 | `chronoPushers/pusherSpringsAndClips` | `Balance_Cock_24` | 30 | `balanceComplete` | `0.47×1.24×2.60` | `1.531` |
| `Keyless_Yoke_Spring_8` | 17 | `yokeAndYokeSpring` | `Mainplate_Valjoux72` | 54 | `mainplate` | `3.67×0.14×2.08` | `1.069` |
| `Barrel_And_Train_Bridge_106` | 45 | `trainBridge` | `Center_Wheel_Pinion` | 52 | `centerWheel` | `0.68×2.09×0.68` | `0.966` |
| `Winding_Pinion_V72` | 3 | `windingStem` | `Mainplate_Valjoux72` | 54 | `mainplate` | `1.06×0.92×0.92` | `0.897` |
| `Watch_Dial_Face` | 10 | `watchDial` | `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `1.84×0.26×1.84` | `0.880` |

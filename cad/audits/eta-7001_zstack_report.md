# GLB Z-Stack & Clearance Audit: `eta-7001.glb`

- **File:** `C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\eta-7001.glb`
- **Mesh Nodes:** 125
- **Unit Scaling:** auto: meters -> mm (x1000)
- **Detected Modules:** `rotor=False`, `calendar=False`, `dayWheel=False`, `chronograph=False`
- **Thresholds:** `float_tol=0.050 mm`, `overlap_tol=0.005 mm`

## (a) Overall Movement Envelope

| Metric | Value |
| :--- | ---: |
| Mainplate Ø (max XZ) | `23.300 mm` |
| Mainplate X × Z | `23.300 × 23.300 mm` |
| Mainplate Y Range | `[0.280, 0.840] mm` |
| Overall Assembly X × Z | `29.320 × 24.140 mm` |
| Overall Y Range | `[-1.240, 2.500] mm` |
| Total Height (ΔY) | `3.740 mm` |

## (b) `Chronograph_Bridge_8500` vs. Chrono Runner Wheels

_`Chronograph_Bridge_8500` not found in this GLB._

## (c) Floating Jewels, Chatons & Counterbores (0 floating / 41 checked)

_No jewels, chatons, or counterbores exceed the float tolerance._

## (d) Teardown Order Conflicts Along `(0, +ΔY, 0)`

- **Movement-side structural conflicts:** 81 (66 excluding outer ring / mainplate walls)
- **Dial-side conflicts (below mainplate bottom):** 15
- **Counterbore/dark-slot/decorative overlaps:** 33

### Internal Movement-Side Conflicts (Excl. Outer Ring & Mainplate Walls — Top 25 by Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Train_Wheel_Bridge_110` | 45 | `trainBridge` | `Barrel_Bridge_105` | 48 | `barrelBridge` | `13.15×0.88×4.48` | `51.835` |
| `Balance_Wheel_721` | 30 | `balanceComplete` | `Barrel_Bridge_105` | 48 | `barrelBridge` | `2.89×0.30×8.10` | `7.019` |
| `Balance_Wheel_721` | 30 | `balanceComplete` | `Train_Wheel_Bridge_110` | 45 | `trainBridge` | `6.77×0.30×3.38` | `6.860` |
| `Dial_Cannon_Pinion_240` | 12 | `cannonPinionAndMinute` | `Center_Wheel_Pinion_Arbor` | 52 | `centerWheel` | `2.14×1.43×2.17` | `6.638` |
| `Dial_Hour_Wheel_250` | 12 | `cannonPinionAndMinute` | `Center_Wheel_Pinion_Arbor` | 52 | `centerWheel` | `2.37×1.03×2.42` | `5.923` |
| `Train_Wheel_Bridge_110` | 45 | `trainBridge` | `Escape_Wheel_Pinion_Arbor` | 49 | `escapeWheel` | `2.09×0.88×2.12` | `3.901` |
| `Mainplate_100_Walls` | 54 | `mainplate` | `Barrel_Lid_182` | 57 | `barrelLidAndMainspring` | `8.90×0.04×8.90` | `3.168` |
| `Train_Wheel_Bridge_110` | 45 | `trainBridge` | `Third_Wheel_Pinion_Arbor` | 51 | `thirdWheel` | `1.86×0.88×1.86` | `3.044` |
| `Pallet_Bridge_125` | 33 | `palletBridge` | `Barrel_Bridge_105` | 48 | `barrelBridge` | `2.76×0.44×2.46` | `2.987` |
| `Pallet_Bridge_125` | 33 | `palletBridge` | `Train_Wheel_Bridge_110` | 45 | `trainBridge` | `2.76×0.44×2.41` | `2.926` |
| `Train_Wheel_Bridge_110` | 45 | `trainBridge` | `Fourth_Wheel_Pinion_Arbor` | 50 | `fourthWheel` | `1.74×0.88×1.74` | `2.651` |
| `Barrel_Bridge_105` | 48 | `barrelBridge` | `Barrel_Arbor_195` | 53 | `mainspringBarrel` | `1.66×0.88×1.70` | `2.485` |
| `Winding_Stem_401` | 3 | `windingStem` | `Barrel_Bridge_105` | 48 | `barrelBridge` | `8.27×0.23×0.90` | `1.709` |
| `Watch_Dial_Face` | 10 | `watchDial` | `Center_Wheel_Pinion_Arbor` | 52 | `centerWheel` | `2.37×0.22×2.42` | `1.265` |
| `Ratchet_Wheel_415` | 36 | `ratchetWheel` | `Barrel_Arbor_195` | 53 | `mainspringBarrel` | `1.66×0.32×1.70` | `0.903` |
| `Hairspring_Nivarox_Alloy` | 30 | `balanceComplete` | `Train_Wheel_Bridge_110` | 45 | `trainBridge` | `4.91×0.09×1.65` | `0.731` |
| `Watch_Dial_Face` | 10 | `watchDial` | `Fourth_Wheel_Pinion_Arbor` | 50 | `fourthWheel` | `1.74×0.22×1.74` | `0.663` |
| `Hairspring_Nivarox_Alloy` | 30 | `balanceComplete` | `Barrel_Bridge_105` | 48 | `barrelBridge` | `1.37×0.09×4.79` | `0.589` |
| `Sliding_Pinion_407` | 3 | `windingStem` | `Barrel_Bridge_105` | 48 | `barrelBridge` | `0.96×0.41×1.27` | `0.505` |
| `Pallet_Fork_710` | 34 | `palletFork` | `Train_Wheel_Bridge_110` | 45 | `trainBridge` | `2.02×0.10×2.47` | `0.499` |
| `Pallet_Fork_710` | 34 | `palletFork` | `Barrel_Bridge_105` | 48 | `barrelBridge` | `1.82×0.10×2.47` | `0.450` |
| `Click_Spring_430` | 41 | `clickReturnSpring` | `Barrel_Bridge_105` | 48 | `barrelBridge` | `1.74×0.18×1.35` | `0.422` |
| `Winding_Pinion_410` | 3 | `windingStem` | `Barrel_Bridge_105` | 48 | `barrelBridge` | `0.78×0.42×1.28` | `0.419` |
| `Hands_Hour_Dial` | 8 | `handsStack` | `Center_Wheel_Pinion_Arbor` | 52 | `centerWheel` | `2.26×0.08×2.17` | `0.393` |
| `Balance_Wheel_721` | 30 | `balanceComplete` | `Escape_Wheel_Pinion_Arbor` | 49 | `escapeWheel` | `1.71×0.30×0.70` | `0.360` |

### Dial-Side Conflicts (Top 15 by Overlap Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Watch_Dial_Face` | 10 | `watchDial` | `Dial_Hour_Wheel_250` | 12 | `cannonPinionAndMinute` | `4.93×0.22×4.93` | `5.340` |
| `Dial_Hour_Wheel_250` | 12 | `cannonPinionAndMinute` | `Mainplate_100_DialRim` | 54 | `mainplate` | `4.93×0.14×4.93` | `3.398` |
| `Dial_Minute_Wheel_260` | 12 | `cannonPinionAndMinute` | `Mainplate_100_DialRim` | 54 | `mainplate` | `3.03×0.16×3.04` | `1.471` |
| `Keyless_Yoke_435` | 17 | `yokeAndYokeSpring` | `Mainplate_100_DialRim` | 54 | `mainplate` | `3.11×0.18×2.46` | `1.377` |
| `Keyless_Setting_Lever_Jumper_445` | 2 | `settingLeverScrew` | `Mainplate_100_DialRim` | 54 | `mainplate` | `3.19×0.14×3.07` | `1.371` |
| `Keyless_Setting_Lever_443` | 2 | `settingLeverScrew` | `Mainplate_100_DialRim` | 54 | `mainplate` | `2.34×0.18×3.19` | `1.343` |
| `Dial_Cannon_Pinion_240` | 12 | `cannonPinionAndMinute` | `Mainplate_100_DialRim` | 54 | `mainplate` | `2.14×0.24×2.17` | `1.114` |
| `Watch_Dial_Face` | 10 | `watchDial` | `Dial_Cannon_Pinion_240` | 12 | `cannonPinionAndMinute` | `2.14×0.22×2.17` | `1.021` |
| `Setting_Wheel_450` | 12 | `cannonPinionAndMinute` | `Mainplate_100_DialRim` | 54 | `mainplate` | `2.21×0.15×2.21` | `0.734` |
| `Hands_Hour_Dial` | 8 | `handsStack` | `Dial_Hour_Wheel_250` | 12 | `cannonPinionAndMinute` | `3.54×0.03×3.42` | `0.364` |
| `Hands_Hour_Dial` | 8 | `handsStack` | `Dial_Cannon_Pinion_240` | 12 | `cannonPinionAndMinute` | `2.14×0.08×2.04` | `0.350` |
| `Keyless_Yoke_Spring_440` | 17 | `yokeAndYokeSpring` | `Mainplate_100_DialRim` | 54 | `mainplate` | `2.82×0.14×0.82` | `0.324` |
| `Hands_Minute_Dial` | 8 | `handsStack` | `Dial_Cannon_Pinion_240` | 12 | `cannonPinionAndMinute` | `2.14×0.03×2.04` | `0.131` |
| `Dial_Minute_Wheel_260` | 12 | `cannonPinionAndMinute` | `Keyless_Yoke_435` | 17 | `yokeAndYokeSpring` | `0.74×0.15×0.70` | `0.078` |
| `Keyless_Setting_Lever_Jumper_445` | 2 | `settingLeverScrew` | `Keyless_Yoke_Spring_440` | 17 | `yokeAndYokeSpring` | `2.68×0.09×0.31` | `0.075` |

## Note: Unmapped Meshes Defaulting to `mainplate` (1)

These meshes did not match any explicit rule in `pieceKeysForMesh()` and fell through to `['mainplate']`:

`Dial_Fastener_144`

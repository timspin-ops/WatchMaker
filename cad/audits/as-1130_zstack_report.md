# GLB Z-Stack & Clearance Audit: `as-1130.glb`

- **File:** `C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\as-1130.glb`
- **Mesh Nodes:** 112
- **Unit Scaling:** auto: meters -> mm (x1000)
- **Detected Modules:** `rotor=False`, `calendar=False`, `dayWheel=False`, `chronograph=False`
- **Thresholds:** `float_tol=0.050 mm`, `overlap_tol=0.005 mm`

## (a) Overall Movement Envelope

| Metric | Value |
| :--- | ---: |
| Mainplate Ø (max XZ) | `29.400 mm` |
| Mainplate X × Z | `29.346 × 29.400 mm` |
| Mainplate Y Range | `[0.000, 1.300] mm` |
| Overall Assembly X × Z | `34.500 × 29.400 mm` |
| Overall Y Range | `[-1.220, 3.850] mm` |
| Total Height (ΔY) | `5.070 mm` |

## (b) `Chronograph_Bridge_8500` vs. Chrono Runner Wheels

_`Chronograph_Bridge_8500` not found in this GLB._

## (c) Floating Jewels, Chatons & Counterbores (0 floating / 33 checked)

_No jewels, chatons, or counterbores exceed the float tolerance._

## (d) Teardown Order Conflicts Along `(0, +ΔY, 0)`

- **Movement-side structural conflicts:** 71 (71 excluding outer ring / mainplate walls)
- **Dial-side conflicts (below mainplate bottom):** 0
- **Counterbore/dark-slot/decorative overlaps:** 6

### Internal Movement-Side Conflicts (Excl. Outer Ring & Mainplate Walls — Top 25 by Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Train_Wheel_Bridge_106` | 45 | `trainBridge` | `Barrel_Bridge_105` | 48 | `barrelBridge` | `19.50×1.56×7.89` | `240.060` |
| `Barrel_Floor_14` | 53 | `mainspringBarrel` | `Mainplate_AS1130` | 54 | `mainplate` | `10.26×0.14×10.26` | `14.737` |
| `Barrel_Floor_14` | 53 | `mainspringBarrel` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `10.26×0.14×10.26` | `14.737` |
| `Mainspring_Barrel_14` | 53 | `mainspringBarrel` | `Barrel_Lid_14` | 57 | `barrelLidAndMainspring` | `10.26×0.14×10.26` | `14.737` |
| `Balance_Wheel_23` | 30 | `balanceComplete` | `Train_Wheel_Bridge_106` | 45 | `trainBridge` | `3.55×0.34×9.10` | `10.983` |
| `Pallet_Bridge_125` | 33 | `palletBridge` | `Train_Wheel_Bridge_106` | 45 | `trainBridge` | `3.01×1.02×3.06` | `9.409` |
| `Balance_Wheel_23` | 30 | `balanceComplete` | `Barrel_Bridge_105` | 48 | `barrelBridge` | `4.75×0.34×5.75` | `9.285` |
| `Keyless_Jumper_Bridge_445` | 17 | `yokeAndYokeSpring` | `Mainplate_AS1130` | 54 | `mainplate` | `4.76×0.16×10.36` | `7.890` |
| `Dial_Minute_Wheel` | 12 | `cannonPinionAndMinute` | `Mainplate_AS1130` | 54 | `mainplate` | `6.13×0.18×6.13` | `6.773` |
| `Setting_Wheel_450` | 12 | `cannonPinionAndMinute` | `Mainplate_AS1130` | 54 | `mainplate` | `5.44×0.18×5.44` | `5.326` |
| `Dial_Hour_Wheel` | 12 | `cannonPinionAndMinute` | `Mainplate_AS1130` | 54 | `mainplate` | `5.13×0.18×5.13` | `4.735` |
| `Winding_Stem_AS1130` | 3 | `windingStem` | `Mainplate_AS1130` | 54 | `mainplate` | `7.85×0.76×0.76` | `4.531` |
| `Keyless_Setting_Lever_6` | 2 | `settingLeverScrew` | `Mainplate_AS1130` | 54 | `mainplate` | `5.39×0.18×3.66` | `3.552` |
| `Winding_Stem_AS1130` | 3 | `windingStem` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `7.85×0.51×0.76` | `3.040` |
| `Barrel_Bridge_105` | 48 | `barrelBridge` | `Barrel_Arbor_14` | 53 | `mainspringBarrel` | `1.24×1.56×1.24` | `2.398` |
| `Ratchet_Wheel_20` | 36 | `ratchetWheel` | `Crown_Wheel_19` | 38 | `crownWheel` | `3.41×0.28×2.46` | `2.355` |
| `Dial_Washer_Shim` | 11 | `dialWasher` | `Mainplate_AS1130` | 54 | `mainplate` | `5.30×0.08×5.30` | `2.247` |
| `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `Mainplate_AS1130` | 54 | `mainplate` | `1.84×0.66×1.84` | `2.234` |
| `Hairspring_Nivarox` | 30 | `balanceComplete` | `Barrel_Bridge_105` | 48 | `barrelBridge` | `3.55×0.12×4.54` | `1.936` |
| `Hairspring_Nivarox` | 30 | `balanceComplete` | `Train_Wheel_Bridge_106` | 45 | `trainBridge` | `2.35×0.12×6.47` | `1.825` |
| `Keyless_Setting_Lever_6` | 2 | `settingLeverScrew` | `Setting_Wheel_450` | 12 | `cannonPinionAndMinute` | `4.28×0.14×2.90` | `1.739` |
| `Keyless_Yoke_7` | 17 | `yokeAndYokeSpring` | `Mainplate_AS1130` | 54 | `mainplate` | `2.86×0.18×3.15` | `1.620` |
| `Winding_Pinion_AS1130` | 3 | `windingStem` | `Mainplate_AS1130` | 54 | `mainplate` | `0.96×1.16×1.16` | `1.291` |
| `Sliding_Pinion_AS1130` | 3 | `windingStem` | `Mainplate_AS1130` | 54 | `mainplate` | `1.05×1.08×1.08` | `1.224` |
| `Dial_Minute_Wheel` | 12 | `cannonPinionAndMinute` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `6.13×0.03×6.13` | `1.129` |

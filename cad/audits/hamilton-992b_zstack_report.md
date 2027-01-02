# GLB Z-Stack & Clearance Audit: `hamilton-992b.glb`

- **File:** `C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\hamilton-992b.glb`
- **Mesh Nodes:** 106
- **Unit Scaling:** auto: meters -> mm (x1000)
- **Detected Modules:** `rotor=False`, `calendar=False`, `dayWheel=False`, `chronograph=False`
- **Thresholds:** `float_tol=0.050 mm`, `overlap_tol=0.005 mm`

## (a) Overall Movement Envelope

| Metric | Value |
| :--- | ---: |
| Mainplate Ø (max XZ) | `43.180 mm` |
| Mainplate X × Z | `43.180 × 43.180 mm` |
| Mainplate Y Range | `[0.000, 2.634] mm` |
| Overall Assembly X × Z | `46.999 × 43.180 mm` |
| Overall Y Range | `[-1.339, 7.800] mm` |
| Total Height (ΔY) | `9.139 mm` |

## (b) `Chronograph_Bridge_8500` vs. Chrono Runner Wheels

_`Chronograph_Bridge_8500` not found in this GLB._

## (c) Floating Jewels, Chatons & Counterbores (0 floating / 40 checked)

_No jewels, chatons, or counterbores exceed the float tolerance._

## (d) Teardown Order Conflicts Along `(0, +ΔY, 0)`

- **Movement-side structural conflicts:** 92 (92 excluding outer ring / mainplate walls)
- **Dial-side conflicts (below mainplate bottom):** 0
- **Counterbore/dark-slot/decorative overlaps:** 9

### Internal Movement-Side Conflicts (Excl. Outer Ring & Mainplate Walls — Top 25 by Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Train_Wheel_Bridge_106` | 45 | `trainBridge` | `Barrel_Bridge_105` | 48 | `barrelBridge` | `5.65×3.16×23.13` | `413.325` |
| `Winding_Stem_401` | 3 | `windingStem` | `Barrel_Bridge_105` | 48 | `barrelBridge` | `9.62×1.46×5.43` | `76.228` |
| `Keyless_Jumper_Bridge_445` | 17 | `yokeAndYokeSpring` | `Mainplate_100` | 54 | `mainplate` | `6.99×0.32×15.22` | `34.479` |
| `Balance_Wheel_23` | 30 | `balanceComplete` | `Train_Wheel_Bridge_106` | 45 | `trainBridge` | `2.94×0.69×13.07` | `26.444` |
| `Dial_Minute_Wheel` | 12 | `cannonPinionAndMinute` | `Mainplate_100` | 54 | `mainplate` | `7.93×0.36×7.94` | `22.970` |
| `Dial_Hour_Wheel` | 12 | `cannonPinionAndMinute` | `Mainplate_100` | 54 | `mainplate` | `7.62×0.36×7.63` | `21.208` |
| `Setting_Wheel_450` | 12 | `cannonPinionAndMinute` | `Mainplate_100` | 54 | `mainplate` | `6.38×0.36×6.38` | `14.825` |
| `Keyless_Setting_Lever_6` | 2 | `settingLeverScrew` | `Mainplate_100` | 54 | `mainplate` | `7.40×0.36×5.10` | `13.745` |
| `Sliding_Pinion_407` | 3 | `windingStem` | `Mainplate_100` | 54 | `mainplate` | `3.23×1.30×3.23` | `13.537` |
| `Balance_Wheel_23` | 30 | `balanceComplete` | `Pallet_Bridge_125` | 33 | `palletBridge` | `3.64×0.69×4.92` | `12.337` |
| `Winding_Pinion_410` | 3 | `windingStem` | `Mainplate_100` | 54 | `mainplate` | `3.08×1.22×3.08` | `11.564` |
| `Train_Wheel_Bridge_106` | 45 | `trainBridge` | `Screw_Barrel_Bot_5105` | 47 | `barrelBridgeScrew2` | `2.29×2.17×2.29` | `11.380` |
| `Keyless_Setting_Lever_SetTab` | 2 | `settingLeverScrew` | `Mainplate_100` | 54 | `mainplate` | `4.43×0.36×7.02` | `11.353` |
| `Mainspring_Barrel_180` | 53 | `mainspringBarrel` | `Barrel_Lid_182` | 57 | `barrelLidAndMainspring` | `15.77×0.04×15.77` | `10.082` |
| `Keyless_Setting_Lever_6` | 2 | `settingLeverScrew` | `Winding_Stem_401` | 3 | `windingStem` | `6.72×0.36×4.05` | `9.924` |
| `Dial_Washer_Shim` | 11 | `dialWasher` | `Mainplate_100` | 54 | `mainplate` | `7.78×0.16×7.78` | `9.821` |
| `Barrel_Bridge_105` | 48 | `barrelBridge` | `Barrel_Arbor_195` | 53 | `mainspringBarrel` | `1.76×3.16×1.76` | `9.817` |
| `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `Mainplate_100` | 54 | `mainplate` | `2.70×1.34×2.70` | `9.765` |
| `Ratchet_Wheel_20` | 36 | `ratchetWheel` | `Crown_Wheel_19` | 38 | `crownWheel` | `5.12×0.57×2.77` | `8.035` |
| `Keyless_Yoke_7` | 17 | `yokeAndYokeSpring` | `Mainplate_100` | 54 | `mainplate` | `4.20×0.36×4.63` | `7.081` |
| `Winding_Stem_401` | 3 | `windingStem` | `Barrel_Lid_182` | 57 | `barrelLidAndMainspring` | `6.91×0.20×2.96` | `4.192` |
| `Keyless_Yoke_Spring_8` | 17 | `yokeAndYokeSpring` | `Mainplate_100` | 54 | `mainplate` | `5.10×0.28×2.85` | `4.123` |
| `Pallet_Fork_710` | 34 | `palletFork` | `Train_Wheel_Bridge_106` | 45 | `trainBridge` | `2.09×0.32×5.81` | `3.945` |
| `Watch_Dial_Face` | 10 | `watchDial` | `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `2.70×0.53×2.70` | `3.847` |
| `Keyless_Setting_Lever_6` | 2 | `settingLeverScrew` | `Sliding_Pinion_407` | 3 | `windingStem` | `3.23×0.36×2.95` | `3.478` |

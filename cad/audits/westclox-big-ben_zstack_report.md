# GLB Z-Stack & Clearance Audit: `westclox-big-ben.glb`

- **File:** `C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\westclox-big-ben.glb`
- **Mesh Nodes:** 55
- **Unit Scaling:** auto: meters -> mm (x1000)
- **Detected Modules:** `rotor=False`, `calendar=False`, `dayWheel=False`, `chronograph=False`
- **Thresholds:** `float_tol=0.050 mm`, `overlap_tol=0.005 mm`

## (a) Overall Movement Envelope

| Metric | Value |
| :--- | ---: |
| Mainplate Ø (max XZ) | `90.763 mm` |
| Mainplate X × Z | `73.000 × 90.763 mm` |
| Mainplate Y Range | `[-9.000, 33.500] mm` |
| Overall Assembly X × Z | `73.000 × 90.763 mm` |
| Overall Y Range | `[-9.000, 45.600] mm` |
| Total Height (ΔY) | `54.600 mm` |

## (b) `Chronograph_Bridge_8500` vs. Chrono Runner Wheels

_`Chronograph_Bridge_8500` not found in this GLB._

## (c) Floating Jewels, Chatons & Counterbores (0 floating / 0 checked)

_No jewels, chatons, or counterbores exceed the float tolerance._

## (d) Teardown Order Conflicts Along `(0, +ΔY, 0)`

- **Movement-side structural conflicts:** 36 (36 excluding outer ring / mainplate walls)
- **Dial-side conflicts (below mainplate bottom):** 0
- **Counterbore/dark-slot/decorative overlaps:** 0

### Internal Movement-Side Conflicts (Excl. Outer Ring & Mainplate Walls — Top 25 by Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Center_Wheel_Clock` | 52 | `centerWheel` | `Mainspring_Coil_Time` | 53 | `mainspringBarrel` | `8.04×1.78×17.46` | `250.387` |
| `Fourth_Wheel_StrikePin` | 50 | `fourthWheel` | `Center_Wheel_Clock` | 52 | `centerWheel` | `11.46×1.62×12.68` | `235.706` |
| `Center_Wheel_Clock` | 52 | `centerWheel` | `Mainspring_Coil_Strike` | 53 | `mainspringBarrel` | `7.50×1.78×17.46` | `233.779` |
| `Fourth_Wheel_StrikePin` | 50 | `fourthWheel` | `Mainspring_Coil_Strike` | 53 | `mainspringBarrel` | `15.64×1.62×5.72` | `145.187` |
| `Escape_Wheel_Clock` | 49 | `escapeWheel` | `Third_Wheel_Clock` | 51 | `thirdWheel` | `9.02×1.46×9.42` | `124.033` |
| `Pallet_Fork_PinPallet` | 34 | `palletFork` | `Escape_Wheel_Clock` | 49 | `escapeWheel` | `12.82×1.30×2.27` | `37.773` |
| `Train_Bridge_Screw_Strike_WindStem` | 42 | `trainBridgeScrew1/trainBridgeScrew2/trainBridgeScrew3` | `Mainspring_Barrel_Strike_Arbor` | 53 | `mainspringBarrel` | `3.24×3.20×3.24` | `33.685` |
| `Train_Bridge_Screw_Time_WindStem` | 42 | `trainBridgeScrew1/trainBridgeScrew2/trainBridgeScrew3` | `Mainspring_Barrel_Time_Arbor` | 53 | `mainspringBarrel` | `3.24×3.20×3.24` | `33.685` |
| `Train_Wheel_Bridge_FrontPlate` | 45 | `trainBridge` | `Mainspring_Barrel_Strike_Arbor` | 53 | `mainspringBarrel` | `3.89×1.60×3.89` | `24.253` |
| `Train_Wheel_Bridge_FrontPlate` | 45 | `trainBridge` | `Mainspring_Barrel_Time_Arbor` | 53 | `mainspringBarrel` | `3.89×1.60×3.89` | `24.253` |
| `Keyless_Yoke_Rack` | 17 | `yokeAndYokeSpring` | `Mainspring_Barrel_Time_Arbor` | 53 | `mainspringBarrel` | `3.89×1.50×3.89` | `22.737` |
| `Pallet_Fork_PinPallet` | 34 | `palletFork` | `Third_Wheel_Clock` | 51 | `thirdWheel` | `7.17×1.30×2.27` | `21.146` |
| `Ratchet_Wheel_Strike` | 36 | `ratchetWheel` | `Mainspring_Barrel_Strike_Arbor` | 53 | `mainspringBarrel` | `3.89×1.14×3.89` | `17.213` |
| `Ratchet_Wheel_Time` | 36 | `ratchetWheel` | `Mainspring_Barrel_Time_Arbor` | 53 | `mainspringBarrel` | `3.89×1.14×3.89` | `17.213` |
| `Dial_Hour_Wheel_Snail` | 12 | `cannonPinionAndMinute` | `Center_Wheel_Arbor` | 52 | `centerWheel` | `3.08×1.60×3.08` | `15.200` |
| `Train_Wheel_Bridge_FrontPlate` | 45 | `trainBridge` | `Center_Wheel_Arbor` | 52 | `centerWheel` | `3.08×1.60×3.08` | `15.200` |
| `Fourth_Wheel_AlarmHammer` | 50 | `fourthWheel` | `Mainplate_Alarm_Bell` | 54 | `mainplate` | `1.54×2.80×3.00` | `12.949` |
| `Hands_Hour` | 8 | `handsStack` | `Center_Wheel_Arbor` | 52 | `centerWheel` | `3.08×1.30×3.08` | `12.350` |
| `Train_Wheel_Bridge_Bushing_StrikeDrv` | 45 | `trainBridge` | `Mainspring_Barrel_Strike_Arbor` | 53 | `mainspringBarrel` | `3.89×0.65×3.89` | `9.836` |
| `Train_Wheel_Bridge_Bushing_TimeDrv` | 45 | `trainBridge` | `Mainspring_Barrel_Time_Arbor` | 53 | `mainspringBarrel` | `3.89×0.65×3.89` | `9.836` |
| `Train_Wheel_Bridge_Bushing_Center` | 45 | `trainBridge` | `Center_Wheel_Arbor` | 52 | `centerWheel` | `3.08×0.65×3.08` | `6.164` |
| `Balance_Wheel_Alarm` | 30 | `balanceComplete` | `Escape_Wheel_Arbor` | 49 | `escapeWheel` | `1.78×1.46×1.78` | `4.649` |
| `Dial_Hour_Wheel_Snail` | 12 | `cannonPinionAndMinute` | `Click_Screw_Strike` | 39 | `clickScrew` | `2.76×1.60×1.02` | `4.523` |
| `Dial_Minute_Wheel` | 12 | `cannonPinionAndMinute` | `Mainspring_Barrel_Time_Arbor` | 53 | `mainspringBarrel` | `3.89×1.50×0.51` | `2.971` |
| `Balance_Wheel_Alarm` | 30 | `balanceComplete` | `Third_Wheel_Arbor` | 51 | `thirdWheel` | `1.46×1.46×1.30` | `2.766` |

# GLB Z-Stack & Clearance Audit: `seth-thomas-89.glb`

- **File:** `C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\seth-thomas-89.glb`
- **Mesh Nodes:** 56
- **Unit Scaling:** auto: meters -> mm (x1000)
- **Detected Modules:** `rotor=False`, `calendar=False`, `dayWheel=False`, `chronograph=False`
- **Thresholds:** `float_tol=0.050 mm`, `overlap_tol=0.005 mm`

## (a) Overall Movement Envelope

| Metric | Value |
| :--- | ---: |
| Mainplate Ø (max XZ) | `105.600 mm` |
| Mainplate X × Z | `105.600 × 105.600 mm` |
| Mainplate Y Range | `[-9.000, 36.840] mm` |
| Overall Assembly X × Z | `105.600 × 179.244 mm` |
| Overall Y Range | `[-9.000, 50.807] mm` |
| Total Height (ΔY) | `59.807 mm` |

## (b) `Chronograph_Bridge_8500` vs. Chrono Runner Wheels

_`Chronograph_Bridge_8500` not found in this GLB._

## (c) Floating Jewels, Chatons & Counterbores (0 floating / 0 checked)

_No jewels, chatons, or counterbores exceed the float tolerance._

## (d) Teardown Order Conflicts Along `(0, +ΔY, 0)`

- **Movement-side structural conflicts:** 28 (28 excluding outer ring / mainplate walls)
- **Dial-side conflicts (below mainplate bottom):** 0
- **Counterbore/dark-slot/decorative overlaps:** 0

### Internal Movement-Side Conflicts (Excl. Outer Ring & Mainplate Walls — Top 25 by Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Center_Wheel_Clock` | 52 | `centerWheel` | `Mainspring_Coil_Time` | 53 | `mainspringBarrel` | `11.01×2.44×23.91` | `643.641` |
| `Fourth_Wheel_StrikePin` | 50 | `fourthWheel` | `Center_Wheel_Clock` | 52 | `centerWheel` | `15.70×2.22×17.37` | `605.902` |
| `Center_Wheel_Clock` | 52 | `centerWheel` | `Mainspring_Coil_Strike` | 53 | `mainspringBarrel` | `10.28×2.44×23.91` | `600.947` |
| `Fourth_Wheel_StrikePin` | 50 | `fourthWheel` | `Mainspring_Coil_Strike` | 53 | `mainspringBarrel` | `21.43×2.22×7.84` | `373.215` |
| `Pallet_Fork_Anchor` | 34 | `palletFork` | `Escape_Wheel_Clock` | 49 | `escapeWheel` | `22.60×2.00×7.86` | `355.231` |
| `Escape_Wheel_Clock` | 49 | `escapeWheel` | `Third_Wheel_Clock` | 51 | `thirdWheel` | `12.35×2.00×12.91` | `318.874` |
| `Dial_Minute_Wheel` | 12 | `cannonPinionAndMinute` | `Ratchet_Wheel_Time` | 36 | `ratchetWheel` | `13.29×1.50×6.74` | `134.477` |
| `Train_Wheel_Bridge_FrontPlate` | 45 | `trainBridge` | `Mainspring_Barrel_Strike_Arbor` | 53 | `mainspringBarrel` | `5.33×2.40×5.33` | `68.267` |
| `Train_Wheel_Bridge_FrontPlate` | 45 | `trainBridge` | `Mainspring_Barrel_Time_Arbor` | 53 | `mainspringBarrel` | `5.33×2.40×5.33` | `68.267` |
| `Ratchet_Wheel_Strike` | 36 | `ratchetWheel` | `Mainspring_Barrel_Strike_Arbor` | 53 | `mainspringBarrel` | `5.33×1.56×5.33` | `44.247` |
| `Ratchet_Wheel_Time` | 36 | `ratchetWheel` | `Mainspring_Barrel_Time_Arbor` | 53 | `mainspringBarrel` | `5.33×1.56×5.33` | `44.247` |
| `Train_Wheel_Bridge_FrontPlate` | 45 | `trainBridge` | `Center_Wheel_Arbor` | 52 | `centerWheel` | `4.22×2.40×4.22` | `42.785` |
| `Keyless_Yoke_Rack` | 17 | `yokeAndYokeSpring` | `Mainspring_Barrel_Time_Arbor` | 53 | `mainspringBarrel` | `5.33×1.50×5.33` | `42.667` |
| `Dial_Hour_Wheel_Snail` | 12 | `cannonPinionAndMinute` | `Center_Wheel_Arbor` | 52 | `centerWheel` | `4.22×1.60×4.22` | `28.523` |
| `Train_Wheel_Bridge_Bushing_StrikeDrv` | 45 | `trainBridge` | `Mainspring_Barrel_Strike_Arbor` | 53 | `mainspringBarrel` | `5.33×0.89×5.33` | `25.284` |
| `Train_Wheel_Bridge_Bushing_TimeDrv` | 45 | `trainBridge` | `Mainspring_Barrel_Time_Arbor` | 53 | `mainspringBarrel` | `5.33×0.89×5.33` | `25.284` |
| `Hands_RetainingNut` | 8 | `handsStack` | `Center_Wheel_Arbor` | 52 | `centerWheel` | `4.22×1.40×4.22` | `24.958` |
| `Hands_Hour` | 8 | `handsStack` | `Center_Wheel_Arbor` | 52 | `centerWheel` | `4.22×1.30×4.22` | `23.175` |
| `Hands_Minute` | 8 | `handsStack` | `Center_Wheel_Arbor` | 52 | `centerWheel` | `4.22×1.30×4.22` | `23.175` |
| `Train_Wheel_Bridge_Bushing_Center` | 45 | `trainBridge` | `Center_Wheel_Arbor` | 52 | `centerWheel` | `4.22×0.89×4.22` | `15.846` |
| `Dial_Hour_Wheel_Snail` | 12 | `cannonPinionAndMinute` | `Click_Screw_Strike` | 39 | `clickScrew` | `3.78×1.60×1.40` | `8.487` |
| `Escape_Wheel_Clock` | 49 | `escapeWheel` | `Fourth_Wheel_FanFly` | 50 | `fourthWheel` | `2.41×2.00×1.44` | `6.961` |
| `Fourth_Wheel_StrikePin` | 50 | `fourthWheel` | `Center_Wheel_Arbor` | 52 | `centerWheel` | `1.09×2.22×2.76` | `6.674` |
| `Dial_Minute_Wheel` | 12 | `cannonPinionAndMinute` | `Mainspring_Barrel_Time_Arbor` | 53 | `mainspringBarrel` | `5.33×1.50×0.70` | `5.575` |
| `Escape_Wheel_Clock` | 49 | `escapeWheel` | `Third_Wheel_Arbor` | 51 | `thirdWheel` | `1.08×2.00×1.64` | `3.527` |

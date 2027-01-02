# GLB Z-Stack & Clearance Audit: `hermle-130.glb`

- **File:** `C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\hermle-130.glb`
- **Mesh Nodes:** 55
- **Unit Scaling:** auto: meters -> mm (x1000)
- **Detected Modules:** `rotor=False`, `calendar=False`, `dayWheel=False`, `chronograph=False`
- **Thresholds:** `float_tol=0.050 mm`, `overlap_tol=0.005 mm`

## (a) Overall Movement Envelope

| Metric | Value |
| :--- | ---: |
| Mainplate Ø (max XZ) | `115.700 mm` |
| Mainplate X × Z | `90.000 × 115.700 mm` |
| Mainplate Y Range | `[-9.500, 32.300] mm` |
| Overall Assembly X × Z | `90.000 × 115.700 mm` |
| Overall Y Range | `[-9.500, 45.000] mm` |
| Total Height (ΔY) | `54.500 mm` |

## (b) `Chronograph_Bridge_8500` vs. Chrono Runner Wheels

_`Chronograph_Bridge_8500` not found in this GLB._

## (c) Floating Jewels, Chatons & Counterbores (0 floating / 2 checked)

_No jewels, chatons, or counterbores exceed the float tolerance._

## (d) Teardown Order Conflicts Along `(0, +ΔY, 0)`

- **Movement-side structural conflicts:** 27 (27 excluding outer ring / mainplate walls)
- **Dial-side conflicts (below mainplate bottom):** 0
- **Counterbore/dark-slot/decorative overlaps:** 0

### Internal Movement-Side Conflicts (Excl. Outer Ring & Mainplate Walls — Top 25 by Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Center_Wheel_Clock` | 52 | `centerWheel` | `Mainspring_Barrel_Strike` | 53 | `mainspringBarrel` | `11.05×2.20×23.65` | `574.880` |
| `Center_Wheel_Clock` | 52 | `centerWheel` | `Mainspring_Barrel_Time` | 53 | `mainspringBarrel` | `11.05×2.20×23.65` | `574.880` |
| `Fourth_Wheel_StrikePin` | 50 | `fourthWheel` | `Center_Wheel_Clock` | 52 | `centerWheel` | `14.13×2.00×15.63` | `441.702` |
| `Fourth_Wheel_StrikePin` | 50 | `fourthWheel` | `Mainspring_Barrel_Strike` | 53 | `mainspringBarrel` | `21.08×2.00×9.18` | `387.068` |
| `Escape_Wheel_Clock` | 49 | `escapeWheel` | `Third_Wheel_Clock` | 51 | `thirdWheel` | `11.12×1.80×11.62` | `232.432` |
| `Fourth_Wheel_StrikeHammer` | 50 | `fourthWheel` | `Mainplate_Strike_Bell` | 54 | `mainplate` | `8.10×2.80×9.50` | `215.460` |
| `Train_Wheel_Bridge_FrontPlate` | 45 | `trainBridge` | `Mainspring_Barrel_Strike_Arbor` | 53 | `mainspringBarrel` | `4.60×2.20×4.60` | `46.552` |
| `Train_Wheel_Bridge_FrontPlate` | 45 | `trainBridge` | `Mainspring_Barrel_Time_Arbor` | 53 | `mainspringBarrel` | `4.60×2.20×4.60` | `46.552` |
| `Fourth_Wheel_WarningWheel` | 50 | `fourthWheel` | `Mainplate_Pillar_4` | 54 | `mainplate` | `5.30×1.60×3.80` | `32.278` |
| `Train_Wheel_Bridge_FrontPlate` | 45 | `trainBridge` | `Center_Wheel_Arbor` | 52 | `centerWheel` | `3.80×2.20×3.80` | `31.768` |
| `Keyless_Yoke_Rack` | 17 | `yokeAndYokeSpring` | `Mainspring_Barrel_Time_Arbor` | 53 | `mainspringBarrel` | `4.60×1.50×4.60` | `31.740` |
| `Ratchet_Wheel_Strike` | 36 | `ratchetWheel` | `Mainspring_Barrel_Strike_Arbor` | 53 | `mainspringBarrel` | `4.60×1.40×4.60` | `29.624` |
| `Ratchet_Wheel_Time` | 36 | `ratchetWheel` | `Mainspring_Barrel_Time_Arbor` | 53 | `mainspringBarrel` | `4.60×1.40×4.60` | `29.624` |
| `Dial_Hour_Wheel_Snail` | 12 | `cannonPinionAndMinute` | `Center_Wheel_Arbor` | 52 | `centerWheel` | `3.80×1.60×3.80` | `23.104` |
| `Hands_Minute` | 8 | `handsStack` | `Center_Wheel_Arbor` | 52 | `centerWheel` | `3.80×1.30×3.80` | `18.772` |
| `Hands_Hour` | 8 | `handsStack` | `Center_Wheel_Arbor` | 52 | `centerWheel` | `3.80×1.30×3.80` | `18.772` |
| `Train_Wheel_Bridge_Bushing_StrikeDrv` | 45 | `trainBridge` | `Mainspring_Barrel_Strike_Arbor` | 53 | `mainspringBarrel` | `4.60×0.80×4.60` | `16.928` |
| `Train_Wheel_Bridge_Bushing_TimeDrv` | 45 | `trainBridge` | `Mainspring_Barrel_Time_Arbor` | 53 | `mainspringBarrel` | `4.60×0.80×4.60` | `16.928` |
| `Train_Wheel_Bridge_Bushing_Center` | 45 | `trainBridge` | `Center_Wheel_Arbor` | 52 | `centerWheel` | `3.80×0.80×3.80` | `11.552` |
| `Dial_Hour_Wheel_Snail` | 12 | `cannonPinionAndMinute` | `Click_Screw_Strike` | 39 | `clickScrew` | `3.60×1.60×1.16` | `6.703` |
| `Escape_Wheel_Clock` | 49 | `escapeWheel` | `Fourth_Wheel_FanFly` | 50 | `fourthWheel` | `2.15×1.80×1.30` | `5.024` |
| `Fourth_Wheel_StrikePin` | 50 | `fourthWheel` | `Center_Wheel_Arbor` | 52 | `centerWheel` | `0.98×2.00×2.48` | `4.865` |
| `Dial_Minute_Wheel` | 12 | `cannonPinionAndMinute` | `Mainspring_Barrel_Time_Arbor` | 53 | `mainspringBarrel` | `4.60×1.50×0.53` | `3.638` |
| `Ratchet_Wheel_Strike` | 36 | `ratchetWheel` | `Click_Screw_Strike` | 39 | `clickScrew` | `0.65×1.40×3.60` | `3.273` |
| `Ratchet_Wheel_Time` | 36 | `ratchetWheel` | `Click_Screw_Time` | 39 | `clickScrew` | `0.65×1.40×3.60` | `3.273` |

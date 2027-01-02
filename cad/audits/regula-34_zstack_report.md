# GLB Z-Stack & Clearance Audit: `regula-34.glb`

- **File:** `C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\regula-34.glb`
- **Mesh Nodes:** 62
- **Unit Scaling:** auto: meters -> mm (x1000)
- **Detected Modules:** `rotor=False`, `calendar=False`, `dayWheel=False`, `chronograph=False`
- **Thresholds:** `float_tol=0.050 mm`, `overlap_tol=0.005 mm`

## (a) Overall Movement Envelope

| Metric | Value |
| :--- | ---: |
| Mainplate Ø (max XZ) | `108.711 mm` |
| Mainplate X × Z | `108.711 × 103.456 mm` |
| Mainplate Y Range | `[-14.822, 36.209] mm` |
| Overall Assembly X × Z | `108.711 × 158.753 mm` |
| Overall Y Range | `[-14.822, 42.600] mm` |
| Total Height (ΔY) | `57.422 mm` |

## (b) `Chronograph_Bridge_8500` vs. Chrono Runner Wheels

_`Chronograph_Bridge_8500` not found in this GLB._

## (c) Floating Jewels, Chatons & Counterbores (0 floating / 0 checked)

_No jewels, chatons, or counterbores exceed the float tolerance._

## (d) Teardown Order Conflicts Along `(0, +ΔY, 0)`

- **Movement-side structural conflicts:** 20 (20 excluding outer ring / mainplate walls)
- **Dial-side conflicts (below mainplate bottom):** 0
- **Counterbore/dark-slot/decorative overlaps:** 0

### Internal Movement-Side Conflicts (Excl. Outer Ring & Mainplate Walls — Top 25 by Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Fourth_Wheel_StrikePin` | 50 | `fourthWheel` | `Center_Wheel_Clock` | 52 | `centerWheel` | `11.93×1.69×13.20` | `265.976` |
| `Fourth_Wheel_StrikePin` | 50 | `fourthWheel` | `Mainspring_Barrel_Strike_GreatWheel` | 53 | `mainspringBarrel` | `16.71×1.69×8.46` | `238.733` |
| `Center_Wheel_Clock` | 52 | `centerWheel` | `Mainspring_Barrel_Strike_Sprocket` | 53 | `mainspringBarrel` | `6.35×1.86×18.80` | `221.613` |
| `Center_Wheel_Clock` | 52 | `centerWheel` | `Mainspring_Barrel_Time_Sprocket` | 53 | `mainspringBarrel` | `6.35×1.86×18.80` | `221.613` |
| `Fourth_Wheel_StrikePin` | 50 | `fourthWheel` | `Mainspring_Barrel_Strike_Sprocket` | 53 | `mainspringBarrel` | `14.82×1.69×6.58` | `164.643` |
| `Pallet_Fork_Anchor` | 34 | `palletFork` | `Escape_Wheel_Clock` | 49 | `escapeWheel` | `17.17×1.52×5.97` | `155.938` |
| `Fourth_Wheel_SpikePins` | 50 | `fourthWheel` | `Mainspring_Barrel_Strike_Sprocket` | 53 | `mainspringBarrel` | `12.60×2.70×4.36` | `148.326` |
| `Escape_Wheel_Clock` | 49 | `escapeWheel` | `Third_Wheel_Clock` | 51 | `thirdWheel` | `9.39×1.52×9.81` | `139.978` |
| `Train_Wheel_Bridge_FrontPlate` | 45 | `trainBridge` | `Mainspring_Barrel_Strike_Arbor` | 53 | `mainspringBarrel` | `3.72×2.00×3.72` | `27.611` |
| `Train_Wheel_Bridge_FrontPlate` | 45 | `trainBridge` | `Mainspring_Barrel_Time_Arbor` | 53 | `mainspringBarrel` | `3.72×2.00×3.72` | `27.611` |
| `Train_Wheel_Bridge_FrontPlate` | 45 | `trainBridge` | `Center_Wheel_Arbor` | 52 | `centerWheel` | `3.21×2.00×3.21` | `20.594` |
| `Dial_Hour_Wheel_Snail` | 12 | `cannonPinionAndMinute` | `Center_Wheel_Arbor` | 52 | `centerWheel` | `3.21×1.60×3.21` | `16.475` |
| `Hands_Hour` | 8 | `handsStack` | `Center_Wheel_Arbor` | 52 | `centerWheel` | `3.21×1.30×3.21` | `13.386` |
| `Train_Wheel_Bridge_Bushing_StrikeDrv` | 45 | `trainBridge` | `Mainspring_Barrel_Strike_Arbor` | 53 | `mainspringBarrel` | `3.72×0.68×3.72` | `9.326` |
| `Train_Wheel_Bridge_Bushing_TimeDrv` | 45 | `trainBridge` | `Mainspring_Barrel_Time_Arbor` | 53 | `mainspringBarrel` | `3.72×0.68×3.72` | `9.326` |
| `Train_Wheel_Bridge_Bushing_Center` | 45 | `trainBridge` | `Center_Wheel_Arbor` | 52 | `centerWheel` | `3.21×0.68×3.21` | `6.956` |
| `Escape_Wheel_Clock` | 49 | `escapeWheel` | `Fourth_Wheel_FanFly` | 50 | `fourthWheel` | `1.83×1.52×1.10` | `3.056` |
| `Fourth_Wheel_StrikePin` | 50 | `fourthWheel` | `Center_Wheel_Arbor` | 52 | `centerWheel` | `0.83×1.69×2.09` | `2.930` |
| `Dial_Minute_Wheel` | 12 | `cannonPinionAndMinute` | `Mainspring_Barrel_Time_Arbor` | 53 | `mainspringBarrel` | `3.54×1.50×0.36` | `1.917` |
| `Escape_Wheel_Clock` | 49 | `escapeWheel` | `Third_Wheel_Arbor` | 51 | `thirdWheel` | `0.82×1.52×1.25` | `1.548` |

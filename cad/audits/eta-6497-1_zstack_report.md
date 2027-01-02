# GLB Z-Stack & Clearance Audit: `eta-6497-1.glb`

- **File:** `C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\eta-6497-1.glb`
- **Mesh Nodes:** 114
- **Unit Scaling:** auto: meters -> mm (x1000)
- **Detected Modules:** `rotor=False`, `calendar=False`, `dayWheel=False`, `chronograph=False`
- **Thresholds:** `float_tol=0.050 mm`, `overlap_tol=0.005 mm`

## (a) Overall Movement Envelope

| Metric | Value |
| :--- | ---: |
| Mainplate Ø (max XZ) | `36.600 mm` |
| Mainplate X × Z | `36.600 × 36.600 mm` |
| Mainplate Y Range | `[0.000, 2.580] mm` |
| Overall Assembly X × Z | `45.680 × 37.760 mm` |
| Overall Y Range | `[-1.140, 4.500] mm` |
| Total Height (ΔY) | `5.640 mm` |

## (b) `Chronograph_Bridge_8500` vs. Chrono Runner Wheels

_`Chronograph_Bridge_8500` not found in this GLB._

## (c) Floating Jewels, Chatons & Counterbores (0 floating / 32 checked)

_No jewels, chatons, or counterbores exceed the float tolerance._

## (d) Teardown Order Conflicts Along `(0, +ΔY, 0)`

- **Movement-side structural conflicts:** 65 (59 excluding outer ring / mainplate walls)
- **Dial-side conflicts (below mainplate bottom):** 0
- **Counterbore/dark-slot/decorative overlaps:** 30

### Internal Movement-Side Conflicts (Excl. Outer Ring & Mainplate Walls — Top 25 by Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Mainspring_Barrel_17` | 53 | `mainspringBarrel` | `Mainplate_1_Walls` | 54 | `mainplate` | `16.17×1.04×16.17` | `271.922` |
| `Mainspring_Coil_17` | 53 | `mainspringBarrel` | `Mainplate_1_Walls` | 54 | `mainplate` | `12.35×0.80×12.16` | `120.085` |
| `Train_Wheel_Bridge_16` | 45 | `trainBridge` | `Barrel_Bridge_18` | 48 | `barrelBridge` | `6.23×0.84×22.84` | `119.518` |
| `Balance_Wheel_27` | 30 | `balanceComplete` | `Barrel_Bridge_18` | 48 | `barrelBridge` | `12.05×0.54×6.83` | `44.407` |
| `Balance_Wheel_27` | 30 | `balanceComplete` | `Train_Wheel_Bridge_16` | 45 | `trainBridge` | `7.28×0.54×8.87` | `34.855` |
| `Barrel_Floor_17` | 53 | `mainspringBarrel` | `Mainplate_1_Walls` | 54 | `mainplate` | `13.32×0.16×13.32` | `28.388` |
| `Center_Wheel_15` | 52 | `centerWheel` | `Mainplate_1_Walls` | 54 | `mainplate` | `10.85×0.22×10.85` | `25.893` |
| `Winding_Stem_5` | 3 | `windingStem` | `Mainplate_1_Walls` | 54 | `mainplate` | `13.17×1.22×1.24` | `19.863` |
| `Dial_Hour_Wheel` | 12 | `cannonPinionAndMinute` | `Mainplate_1_DialRim` | 54 | `mainplate` | `7.95×0.22×7.95` | `13.906` |
| `Third_Wheel_14` | 51 | `thirdWheel` | `Mainplate_1_Walls` | 54 | `mainplate` | `7.19×0.22×7.19` | `11.373` |
| `Fourth_Wheel_13` | 50 | `fourthWheel` | `Mainplate_1_Walls` | 54 | `mainplate` | `6.89×0.22×6.90` | `10.457` |
| `Escape_Wheel_12` | 49 | `escapeWheel` | `Mainplate_1_Walls` | 54 | `mainplate` | `5.76×0.24×5.75` | `7.948` |
| `Dial_Minute_Wheel` | 12 | `cannonPinionAndMinute` | `Mainplate_1_DialRim` | 54 | `mainplate` | `5.10×0.24×5.11` | `6.251` |
| `Pallet_Bridge_26` | 33 | `palletBridge` | `Mainplate_1_Walls` | 54 | `mainplate` | `5.20×0.32×3.53` | `5.874` |
| `Sliding_Pinion_4` | 3 | `windingStem` | `Mainplate_1_Walls` | 54 | `mainplate` | `1.75×1.63×2.05` | `5.848` |
| `Click_Spring_21` | 41 | `clickReturnSpring` | `Barrel_Bridge_18` | 48 | `barrelBridge` | `4.02×0.26×5.57` | `5.825` |
| `Ratchet_Wheel_23` | 36 | `ratchetWheel` | `Crown_Wheel_20` | 38 | `crownWheel` | `4.50×0.46×2.70` | `5.601` |
| `Hairspring_Nivarox_Alloy` | 30 | `balanceComplete` | `Barrel_Bridge_18` | 48 | `barrelBridge` | `8.35×0.14×4.28` | `5.000` |
| `Train_Wheel_Bridge_16` | 45 | `trainBridge` | `Screw_902_Barrel_BotLeft` | 47 | `barrelBridgeScrew2` | `2.56×0.84×2.18` | `4.696` |
| `Winding_Pinion_3` | 3 | `windingStem` | `Mainplate_1_Walls` | 54 | `mainplate` | `1.25×1.64×2.09` | `4.283` |
| `Hairspring_Nivarox_Alloy` | 30 | `balanceComplete` | `Train_Wheel_Bridge_16` | 45 | `trainBridge` | `4.83×0.14×6.32` | `4.270` |
| `Pallet_Fork_25` | 34 | `palletFork` | `Mainplate_1_Walls` | 54 | `mainplate` | `3.91×0.24×3.47` | `3.260` |
| `Watch_Dial_Face` | 10 | `watchDial` | `Fourth_Wheel_Pinion_Arbor` | 50 | `fourthWheel` | `2.95×0.36×2.95` | `3.127` |
| `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `Mainplate_1_DialRim` | 54 | `mainplate` | `3.51×0.24×3.54` | `2.983` |
| `Keyless_Setting_Lever_Jumper_11` | 2 | `settingLeverScrew` | `Mainplate_1_DialRim` | 54 | `mainplate` | `5.90×0.18×2.60` | `2.761` |

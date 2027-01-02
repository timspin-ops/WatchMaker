# GLB Z-Stack & Clearance Audit: `eta-2824-sw200.glb`

- **File:** `C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\eta-2824-sw200.glb`
- **Mesh Nodes:** 150
- **Unit Scaling:** auto: meters -> mm (x1000)
- **Detected Modules:** `rotor=True`, `calendar=True`, `dayWheel=False`, `chronograph=False`
- **Thresholds:** `float_tol=0.050 mm`, `overlap_tol=0.005 mm`

## (a) Overall Movement Envelope

| Metric | Value |
| :--- | ---: |
| Mainplate Ø (max XZ) | `25.600 mm` |
| Mainplate X × Z | `25.579 × 25.600 mm` |
| Mainplate Y Range | `[0.000, 1.000] mm` |
| Overall Assembly X × Z | `32.980 × 26.560 mm` |
| Overall Y Range | `[-1.880, 3.700] mm` |
| Total Height (ΔY) | `5.580 mm` |

## (b) `Chronograph_Bridge_8500` vs. Chrono Runner Wheels

_`Chronograph_Bridge_8500` not found in this GLB._

## (c) Floating Jewels, Chatons & Counterbores (0 floating / 37 checked)

_No jewels, chatons, or counterbores exceed the float tolerance._

## (d) Teardown Order Conflicts Along `(0, +ΔY, 0)`

- **Movement-side structural conflicts:** 67 (60 excluding outer ring / mainplate walls)
- **Dial-side conflicts (below mainplate bottom):** 3
- **Counterbore/dark-slot/decorative overlaps:** 14

### Internal Movement-Side Conflicts (Excl. Outer Ring & Mainplate Walls — Top 25 by Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Auto_Device_Framework_25` | 22 | `autoBridge` | `Balance_Cock_Etachron_24` | 30 | `balanceComplete` | `9.43×1.38×0.85` | `11.120` |
| `Pallet_Bridge_22` | 33 | `palletBridge` | `Train_Wheel_Bridge_13` | 45 | `trainBridge` | `5.18×0.62×2.47` | `7.932` |
| `Barrel_Floor_14` | 53 | `mainspringBarrel` | `Mainplate_1_Walls` | 54 | `mainplate` | `8.80×0.09×8.80` | `6.970` |
| `Intermediate_Wheel_10` | 52 | `centerWheel` | `Mainplate_1_Walls` | 54 | `mainplate` | `5.96×0.16×5.97` | `5.696` |
| `Auto_Device_Framework_25` | 22 | `autoBridge` | `Second_Wheel_Pinion_Arbor` | 50 | `fourthWheel` | `1.72×1.38×1.72` | `4.083` |
| `Winding_Stem_4` | 3 | `windingStem` | `Mainspring_Barrel_14` | 53 | `mainspringBarrel` | `6.33×0.58×0.96` | `3.515` |
| `Train_Wheel_Bridge_13` | 45 | `trainBridge` | `Intermediate_Pinion_Arbor` | 52 | `centerWheel` | `2.10×0.72×2.15` | `3.251` |
| `Train_Wheel_Bridge_13` | 45 | `trainBridge` | `Barrel_Bridge_16` | 48 | `barrelBridge` | `0.27×0.72×15.42` | `2.997` |
| `Train_Wheel_Bridge_13` | 45 | `trainBridge` | `Escape_Wheel_Pinion_Arbor` | 49 | `escapeWheel` | `2.00×0.72×2.03` | `2.923` |
| `Barrel_Bridge_16` | 48 | `barrelBridge` | `Barrel_Arbor_14` | 53 | `mainspringBarrel` | `1.95×0.72×1.99` | `2.786` |
| `Auto_Device_Framework_25` | 22 | `autoBridge` | `Reversing_Pinion_28` | 23 | `autoWindingWheels` | `2.04×0.64×2.08` | `2.718` |
| `Train_Wheel_Bridge_13` | 45 | `trainBridge` | `Third_Wheel_Pinion_Arbor` | 51 | `thirdWheel` | `1.87×0.72×1.87` | `2.508` |
| `Intermediate_Wheel_10` | 52 | `centerWheel` | `Mainspring_Barrel_14` | 53 | `mainspringBarrel` | `2.56×0.16×5.97` | `2.446` |
| `Auto_Device_Framework_25` | 22 | `autoBridge` | `Reversing_Pinion_27` | 23 | `autoWindingWheels` | `1.85×0.64×1.89` | `2.246` |
| `Train_Wheel_Bridge_13` | 45 | `trainBridge` | `Second_Wheel_Pinion_Arbor` | 50 | `fourthWheel` | `1.72×0.72×1.72` | `2.131` |
| `Second_Wheel_12` | 50 | `fourthWheel` | `Barrel_Lid_14` | 57 | `barrelLidAndMainspring` | `4.49×0.09×3.94` | `1.594` |
| `Intermediate_Wheel_10` | 52 | `centerWheel` | `Mainspring_Coil_14` | 53 | `mainspringBarrel` | `1.46×0.16×4.86` | `1.136` |
| `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `Second_Wheel_Pinion_Arbor` | 50 | `fourthWheel` | `1.72×0.34×1.72` | `1.006` |
| `Pallet_Fork_21` | 34 | `palletFork` | `Train_Wheel_Bridge_13` | 45 | `trainBridge` | `2.57×0.14×2.77` | `0.994` |
| `Auto_Device_Framework_25` | 22 | `autoBridge` | `Reduction_Pinion_29` | 23 | `autoWindingWheels` | `2.04×0.64×0.74` | `0.967` |
| `Mainspring_Barrel_14` | 53 | `mainspringBarrel` | `Barrel_Lid_14` | 57 | `barrelLidAndMainspring` | `9.72×0.01×9.72` | `0.945` |
| `Ratchet_Wheel_20` | 36 | `ratchetWheel` | `Barrel_Arbor_14` | 53 | `mainspringBarrel` | `1.95×0.24×1.99` | `0.929` |
| `Ratchet_Wheel_20` | 36 | `ratchetWheel` | `Crown_Wheel_19` | 38 | `crownWheel` | `1.00×0.24×3.22` | `0.774` |
| `Pallet_Bridge_22` | 33 | `palletBridge` | `Escape_Wheel_Pinion_Arbor` | 49 | `escapeWheel` | `2.00×0.62×0.62` | `0.767` |
| `Second_Wheel_12` | 50 | `fourthWheel` | `Intermediate_Pinion_Arbor` | 52 | `centerWheel` | `2.10×0.16×2.15` | `0.722` |

### Dial-Side Conflicts (Top 15 by Overlap Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Date_Ring_36` | 15 | `dateRing` | `Screw_900_Keyless_Jumper` | 17 | `yokeAndYokeSpring` | `0.80×0.16×0.80` | `0.102` |
| `Keyless_Setting_Lever_Jumper_8` | 2 | `settingLeverScrew` | `Screw_900_Keyless_Jumper` | 17 | `yokeAndYokeSpring` | `0.80×0.08×0.80` | `0.051` |
| `Keyless_Setting_Lever_6` | 2 | `settingLeverScrew` | `Keyless_Yoke_7` | 17 | `yokeAndYokeSpring` | `0.06×0.20×2.73` | `0.033` |

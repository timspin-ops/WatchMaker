# GLB Z-Stack & Clearance Audit: `valjoux-7750.glb`

- **File:** `C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\valjoux-7750.glb`
- **Mesh Nodes:** 197
- **Unit Scaling:** auto: meters -> mm (x1000)
- **Detected Modules:** `rotor=True`, `calendar=True`, `dayWheel=True`, `chronograph=True`
- **Thresholds:** `float_tol=0.050 mm`, `overlap_tol=0.005 mm`

## (a) Overall Movement Envelope

| Metric | Value |
| :--- | ---: |
| Mainplate Ø (max XZ) | `29.840 mm` |
| Mainplate X × Z | `29.840 × 29.832 mm` |
| Mainplate Y Range | `[0.000, 1.720] mm` |
| Overall Assembly X × Z | `38.250 × 31.100 mm` |
| Overall Y Range | `[-2.160, 6.150] mm` |
| Total Height (ΔY) | `8.310 mm` |

## (b) `Chronograph_Bridge_8500` vs. Chrono Runner Wheels

| Wheel | Status | Bridge Y (mm) | Wheel Y (mm) | Y Gap (mm) | XZ Overlap (mm) |
| :--- | :--- | :---: | :---: | ---: | :---: |
| `Chrono_Wheel_8000` | **CLEAR** | `[3.120, 3.560]` | `[3.600, 3.820]` | `+0.040` | `7.10 × 7.10` |
| `Minute_Counter_Wheel_8020` | **CLEAR** | `[3.120, 3.560]` | `[3.600, 3.820]` | `+0.040` | `5.94 × 2.79` |
| `Minute_Counter_Driving_8062` | **CLEAR** | `[3.120, 3.560]` | `[2.820, 3.060]` | `+0.060` | `4.00 × 4.00` |

## (c) Floating Jewels, Chatons & Counterbores (0 floating / 44 checked)

_No jewels, chatons, or counterbores exceed the float tolerance._

## (d) Teardown Order Conflicts Along `(0, +ΔY, 0)`

- **Movement-side structural conflicts:** 72 (51 excluding outer ring / mainplate walls)
- **Dial-side conflicts (below mainplate bottom):** 0
- **Counterbore/dark-slot/decorative overlaps:** 36

### Internal Movement-Side Conflicts (Excl. Outer Ring & Mainplate Walls — Top 25 by Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Stop_Lever_9433` | 26 | `chronoCamAndClutch` | `Chrono_Wheel_8000` | 28 | `chronoRunners` | `5.18×0.18×6.07` | `5.658` |
| `Ratchet_Driver_1482` | 23 | `autoWindingWheels` | `Crown_Wheel_420` | 38 | `crownWheel` | `3.50×0.24×6.34` | `5.329` |
| `Barrel_Train_Bridge_106` | 45 | `trainBridge` | `Barrel_Arbor_182` | 53 | `mainspringBarrel` | `2.14×0.74×2.19` | `3.469` |
| `Center_Wheel_201_1` | 52 | `centerWheel` | `Mainspring_Barrel_180_1` | 53 | `mainspringBarrel` | `6.69×0.24×2.11` | `3.380` |
| `Sliding_Pinion_407` | 3 | `windingStem` | `Barrel_Train_Bridge_106` | 45 | `trainBridge` | `1.50×0.70×2.51` | `2.618` |
| `Rotor_Center_Screw_51143` | 18 | `rotorScrew` | `Oscillating_Weight_Collar` | 19 | `rotor` | `2.35×0.39×2.36` | `2.161` |
| `Rotor_Center_Screw_51143` | 18 | `rotorScrew` | `Oscillating_Weight_Rim` | 19 | `rotor` | `2.35×0.63×1.26` | `1.864` |
| `Ratchet_Wheel_415` | 36 | `ratchetWheel` | `Crown_Wheel_420` | 38 | `crownWheel` | `2.84×0.24×2.43` | `1.657` |
| `Chronograph_Bridge_8500` | 27 | `chronoBridge` | `Hairspring_Nivarox_Alloy` | 30 | `balanceComplete` | `4.31×0.08×4.71` | `1.625` |
| `Escape_Wheel_705` | 49 | `escapeWheel` | `Fourth_Wheel_224` | 50 | `fourthWheel` | `2.91×0.16×3.08` | `1.433` |
| `Third_Wheel_210` | 51 | `thirdWheel` | `Center_Wheel_Pinion_Arbor` | 52 | `centerWheel` | `1.65×0.24×3.60` | `1.426` |
| `Third_Wheel_210` | 51 | `thirdWheel` | `Mainspring_Barrel_180_1` | 53 | `mainspringBarrel` | `3.71×0.24×1.54` | `1.373` |
| `Keyless_Setting_Lever_443` | 2 | `settingLeverScrew` | `Winding_Stem_401` | 3 | `windingStem` | `3.28×0.32×1.20` | `1.255` |
| `Ratchet_Driver_1482` | 23 | `autoWindingWheels` | `Crown_Wheel_Core_423` | 38 | `crownWheel` | `1.34×0.24×3.76` | `1.208` |
| `Balance_Roller_Table` | 30 | `balanceComplete` | `Barrel_Train_Bridge_106` | 45 | `trainBridge` | `2.24×0.20×2.24` | `1.004` |
| `Keyless_Yoke_Spring_440` | 17 | `yokeAndYokeSpring` | `Mainspring_Barrel_180_1` | 53 | `mainspringBarrel` | `2.80×0.28×1.11` | `0.870` |
| `Keyless_Setting_Lever_443` | 2 | `settingLeverScrew` | `Winding_Pinion_410` | 3 | `windingStem` | `1.05×0.32×2.44` | `0.821` |
| `Keyless_Yoke_435` | 17 | `yokeAndYokeSpring` | `Mainspring_Barrel_180_1` | 53 | `mainspringBarrel` | `2.24×0.36×0.79` | `0.638` |
| `Minute_Counter_Driving_8062` | 28 | `chronoRunners` | `Crown_Wheel_420` | 38 | `crownWheel` | `2.35×0.24×1.07` | `0.603` |
| `Pallet_Fork_710` | 34 | `palletFork` | `Escape_Wheel_705` | 49 | `escapeWheel` | `1.78×0.16×2.07` | `0.589` |
| `Winding_Stem_401` | 3 | `windingStem` | `Barrel_Train_Bridge_106` | 45 | `trainBridge` | `11.19×0.04×1.20` | `0.522` |
| `Pallet_Bridge_125` | 33 | `palletBridge` | `Fourth_Wheel_Pinion_Arbor` | 50 | `fourthWheel` | `1.82×0.28×0.61` | `0.313` |
| `Automatic_Device_Bridge_1142` | 22 | `autoBridge` | `Jewel_Minute_Counter_30_Chaton` | 28 | `chronoRunners` | `1.68×0.10×1.68` | `0.282` |
| `Barrel_Train_Bridge_106` | 45 | `trainBridge` | `Jewel_Escape_Fourth_Chaton` | 49 | `escapeWheel` | `1.56×0.10×1.56` | `0.243` |
| `Barrel_Train_Bridge_106` | 45 | `trainBridge` | `Jewel_Fourth_Seconds_Chaton` | 50 | `fourthWheel` | `1.52×0.10×1.52` | `0.231` |

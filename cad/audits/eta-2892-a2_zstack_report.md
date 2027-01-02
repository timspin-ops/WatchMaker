# GLB Z-Stack & Clearance Audit: `eta-2892-a2.glb`

- **File:** `C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\eta-2892-a2.glb`
- **Mesh Nodes:** 144
- **Unit Scaling:** auto: meters -> mm (x1000)
- **Detected Modules:** `rotor=True`, `calendar=True`, `dayWheel=False`, `chronograph=False`
- **Thresholds:** `float_tol=0.050 mm`, `overlap_tol=0.005 mm`

## (a) Overall Movement Envelope

| Metric | Value |
| :--- | ---: |
| Mainplate Ø (max XZ) | `25.600 mm` |
| Mainplate X × Z | `25.600 × 25.600 mm` |
| Mainplate Y Range | `[0.000, 0.900] mm` |
| Overall Assembly X × Z | `31.700 × 25.600 mm` |
| Overall Y Range | `[-2.400, 2.800] mm` |
| Total Height (ΔY) | `5.200 mm` |

## (b) `Chronograph_Bridge_8500` vs. Chrono Runner Wheels

_`Chronograph_Bridge_8500` not found in this GLB._

## (c) Floating Jewels, Chatons & Counterbores (0 floating / 33 checked)

_No jewels, chatons, or counterbores exceed the float tolerance._

## (d) Teardown Order Conflicts Along `(0, +ΔY, 0)`

- **Movement-side structural conflicts:** 53 (50 excluding outer ring / mainplate walls)
- **Dial-side conflicts (below mainplate bottom):** 0
- **Counterbore/dark-slot/decorative overlaps:** 17

### Internal Movement-Side Conflicts (Excl. Outer Ring & Mainplate Walls — Top 25 by Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Train_Wheel_Bridge_110` | 45 | `trainBridge` | `Barrel_Bridge_105` | 48 | `barrelBridge` | `1.40×0.48×15.30` | `10.310` |
| `Barrel_Bridge_105` | 48 | `barrelBridge` | `Barrel_Arbor_182` | 53 | `mainspringBarrel` | `1.94×0.48×1.98` | `1.845` |
| `Winding_Stem_401` | 3 | `windingStem` | `Barrel_Bridge_105` | 48 | `barrelBridge` | `9.25×0.17×0.90` | `1.411` |
| `Train_Wheel_Bridge_110` | 45 | `trainBridge` | `Second_Wheel_Pinion_Arbor` | 50 | `fourthWheel` | `1.71×0.48×1.71` | `1.409` |
| `Sliding_Pinion_407` | 3 | `windingStem` | `Auto_Device_Framework_Bridge_1134` | 22 | `autoBridge` | `1.15×0.54×1.63` | `1.005` |
| `Winding_Pinion_410` | 3 | `windingStem` | `Auto_Device_Framework_Bridge_1134` | 22 | `autoBridge` | `0.85×0.60×1.77` | `0.904` |
| `Winding_Stem_401` | 3 | `windingStem` | `Auto_Device_Framework_Bridge_1134` | 22 | `autoBridge` | `5.35×0.17×0.90` | `0.816` |
| `Ratchet_Wheel_415` | 36 | `ratchetWheel` | `Barrel_Arbor_182` | 53 | `mainspringBarrel` | `1.94×0.16×1.98` | `0.615` |
| `Barrel_Bridge_105` | 48 | `barrelBridge` | `Second_Wheel_Pinion_Arbor` | 50 | `fourthWheel` | `0.71×0.48×1.71` | `0.581` |
| `Ratchet_Wheel_415` | 36 | `ratchetWheel` | `Crown_Wheel_420` | 38 | `crownWheel` | `1.02×0.16×3.22` | `0.524` |
| `Auto_Lower_Bridge_1141` | 22 | `autoBridge` | `Ratchet_Driver_Pinion_1482` | 23 | `autoWindingWheels` | `1.76×0.12×2.12` | `0.448` |
| `Auto_Lower_Bridge_1141` | 22 | `autoBridge` | `Reduction_Pinion_1481` | 23 | `autoWindingWheels` | `2.03×0.12×1.76` | `0.429` |
| `Pallet_Fork_710` | 34 | `palletFork` | `Train_Wheel_Bridge_110` | 45 | `trainBridge` | `2.44×0.06×2.68` | `0.412` |
| `Auto_Bridge_Screw_2_51141` | 21 | `autoBridgeScrew2` | `Auto_Device_Framework_Bridge_1134` | 22 | `autoBridge` | `0.92×0.41×0.92` | `0.346` |
| `Second_Wheel_12` | 50 | `fourthWheel` | `Intermediate_Pinion_Arbor` | 52 | `centerWheel` | `2.17×0.07×2.21` | `0.311` |
| `Balance_Stop_Lever_9433` | 17 | `yokeAndYokeSpring` | `Balance_Cock_Etachron_121_4` | 30 | `balanceComplete` | `0.92×0.14×2.39` | `0.308` |
| `Screw_5125_Pallet_1` | 31 | `palletBridgeScrew1` | `Barrel_Bridge_105` | 48 | `barrelBridge` | `0.76×0.48×0.76` | `0.277` |
| `Screw_5125_Pallet_1` | 31 | `palletBridgeScrew1` | `Pallet_Bridge_125` | 33 | `palletBridge` | `0.76×0.48×0.76` | `0.277` |
| `Balance_Stop_Lever_9433` | 17 | `yokeAndYokeSpring` | `Auto_Device_Framework_Bridge_1134` | 22 | `autoBridge` | `0.92×0.14×1.83` | `0.235` |
| `Second_Wheel_12` | 50 | `fourthWheel` | `Third_Wheel_Pinion_Arbor` | 51 | `thirdWheel` | `1.31×0.07×1.86` | `0.158` |
| `Rotor_Mount_Screw_51497_3` | 18 | `rotorScrew` | `Oscillating_Weight_Rim` | 19 | `rotor` | `0.68×0.32×0.68` | `0.148` |
| `Rotor_Mount_Screw_51497_2` | 18 | `rotorScrew` | `Oscillating_Weight_Rim` | 19 | `rotor` | `0.68×0.32×0.68` | `0.148` |
| `Pallet_Fork_710` | 34 | `palletFork` | `Escape_Wheel_9` | 49 | `escapeWheel` | `1.56×0.06×1.31` | `0.129` |
| `Etachron_Regulator_303_5` | 30 | `balanceComplete` | `Incabloc_Lyre_Spring_Clip` | 55 | `shockLyreSpring` | `1.90×0.03×1.90` | `0.126` |
| `Rotor_Mount_Screw_51497_1` | 18 | `rotorScrew` | `Oscillating_Weight_Body` | 19 | `rotor` | `0.68×0.26×0.68` | `0.120` |

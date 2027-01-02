# GLB Z-Stack & Clearance Audit: `eta-6498-1.glb`

- **File:** `C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\eta-6498-1.glb`
- **Mesh Nodes:** 130
- **Unit Scaling:** auto: meters -> mm (x1000)
- **Detected Modules:** `rotor=False`, `calendar=False`, `dayWheel=False`, `chronograph=False`
- **Thresholds:** `float_tol=0.050 mm`, `overlap_tol=0.005 mm`

## (a) Overall Movement Envelope

| Metric | Value |
| :--- | ---: |
| Mainplate Ø (max XZ) | `36.600 mm` |
| Mainplate X × Z | `36.600 × 36.600 mm` |
| Mainplate Y Range | `[0.000, 1.750] mm` |
| Overall Assembly X × Z | `45.280 × 37.760 mm` |
| Overall Y Range | `[-1.840, 4.500] mm` |
| Total Height (ΔY) | `6.340 mm` |

## (b) `Chronograph_Bridge_8500` vs. Chrono Runner Wheels

_`Chronograph_Bridge_8500` not found in this GLB._

## (c) Floating Jewels, Chatons & Counterbores (0 floating / 43 checked)

_No jewels, chatons, or counterbores exceed the float tolerance._

## (d) Teardown Order Conflicts Along `(0, +ΔY, 0)`

- **Movement-side structural conflicts:** 71 (66 excluding outer ring / mainplate walls)
- **Dial-side conflicts (below mainplate bottom):** 0
- **Counterbore/dark-slot/decorative overlaps:** 31

### Internal Movement-Side Conflicts (Excl. Outer Ring & Mainplate Walls — Top 25 by Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Train_Wheel_Bridge_16` | 45 | `trainBridge` | `Barrel_Bridge_18` | 48 | `barrelBridge` | `23.86×1.88×6.84` | `306.880` |
| `Balance_Wheel_27` | 30 | `balanceComplete` | `Barrel_Bridge_18` | 48 | `barrelBridge` | `7.65×0.40×12.93` | `39.555` |
| `Pallet_Bridge_26` | 33 | `palletBridge` | `Barrel_Bridge_18` | 48 | `barrelBridge` | `5.50×1.10×5.20` | `31.459` |
| `Pallet_Bridge_26` | 33 | `palletBridge` | `Train_Wheel_Bridge_16` | 45 | `trainBridge` | `5.50×1.10×5.20` | `31.459` |
| `Barrel_Floor_17` | 53 | `mainspringBarrel` | `Mainplate_1_Walls` | 54 | `mainplate` | `13.44×0.16×13.44` | `28.901` |
| `Balance_Wheel_27` | 30 | `balanceComplete` | `Train_Wheel_Bridge_16` | 45 | `trainBridge` | `9.19×0.40×7.01` | `25.785` |
| `Barrel_Bridge_18` | 48 | `barrelBridge` | `Barrel_Arbor_17` | 53 | `mainspringBarrel` | `2.82×1.88×2.88` | `15.240` |
| `Train_Wheel_Bridge_16` | 45 | `trainBridge` | `Screw_902_Barrel_BotLeft` | 47 | `barrelBridgeScrew2` | `2.42×1.61×2.56` | `9.971` |
| `Hairspring_Nivarox_Alloy` | 30 | `balanceComplete` | `Barrel_Bridge_18` | 48 | `barrelBridge` | `5.36×0.14×8.09` | `6.064` |
| `Ratchet_Wheel_23` | 36 | `ratchetWheel` | `Crown_Wheel_20` | 38 | `crownWheel` | `4.48×0.44×2.68` | `5.293` |
| `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `Center_Wheel_Pinion_Arbor` | 52 | `centerWheel` | `3.61×0.38×3.63` | `4.973` |
| `Hairspring_Nivarox_Alloy` | 30 | `balanceComplete` | `Train_Wheel_Bridge_16` | 45 | `trainBridge` | `6.89×0.14×4.43` | `4.276` |
| `Ratchet_Wheel_23` | 36 | `ratchetWheel` | `Barrel_Arbor_17` | 53 | `mainspringBarrel` | `2.82×0.44×2.88` | `3.567` |
| `Watch_Dial_Face` | 10 | `watchDial` | `Fourth_Wheel_Pinion_Arbor` | 50 | `fourthWheel` | `2.92×0.36×2.92` | `3.064` |
| `Ratchet_Wheel_23` | 36 | `ratchetWheel` | `Click_Pawl_22` | 40 | `clickPawl` | `1.93×0.30×4.90` | `2.837` |
| `Pallet_Fork_25` | 34 | `palletFork` | `Barrel_Bridge_18` | 48 | `barrelBridge` | `3.47×0.18×3.91` | `2.445` |
| `Pallet_Fork_25` | 34 | `palletFork` | `Train_Wheel_Bridge_16` | 45 | `trainBridge` | `3.47×0.18×3.91` | `2.445` |
| `Sliding_Pinion_4` | 3 | `windingStem` | `Barrel_Bridge_18` | 48 | `barrelBridge` | `1.55×0.61×2.04` | `1.927` |
| `Pallet_Bridge_26` | 33 | `palletBridge` | `Escape_Wheel_Pinion_Arbor` | 49 | `escapeWheel` | `1.76×1.10×0.99` | `1.911` |
| `Winding_Stem_5` | 3 | `windingStem` | `Barrel_Bridge_18` | 48 | `barrelBridge` | `13.30×0.11×1.04` | `1.522` |
| `Winding_Pinion_3` | 3 | `windingStem` | `Barrel_Bridge_18` | 48 | `barrelBridge` | `1.15×0.63×2.07` | `1.495` |
| `Balance_Wheel_27` | 30 | `balanceComplete` | `Escape_Wheel_Pinion_Arbor` | 49 | `escapeWheel` | `2.31×0.40×1.56` | `1.439` |
| `Screw_906_Pallet_2` | 32 | `palletBridgeScrew2` | `Barrel_Bridge_18` | 48 | `barrelBridge` | `1.04×1.10×1.04` | `1.190` |
| `Screw_906_Pallet_2` | 32 | `palletBridgeScrew2` | `Pallet_Bridge_26` | 33 | `palletBridge` | `1.04×1.10×1.04` | `1.190` |
| `Screw_906_Pallet_2` | 32 | `palletBridgeScrew2` | `Train_Wheel_Bridge_16` | 45 | `trainBridge` | `1.04×1.10×1.04` | `1.190` |

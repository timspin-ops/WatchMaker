# GLB Z-Stack & Clearance Audit: `miyota-9015.glb`

- **File:** `C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\miyota-9015.glb`
- **Mesh Nodes:** 154
- **Unit Scaling:** auto: meters -> mm (x1000)
- **Detected Modules:** `rotor=True`, `calendar=True`, `dayWheel=False`, `chronograph=False`
- **Thresholds:** `float_tol=0.050 mm`, `overlap_tol=0.005 mm`

## (a) Overall Movement Envelope

| Metric | Value |
| :--- | ---: |
| Mainplate Ø (max XZ) | `25.980 mm` |
| Mainplate X × Z | `25.899 × 25.980 mm` |
| Mainplate Y Range | `[0.000, 1.380] mm` |
| Overall Assembly X × Z | `31.290 × 25.980 mm` |
| Overall Y Range | `[-2.900, 3.100] mm` |
| Total Height (ΔY) | `6.000 mm` |

## (b) `Chronograph_Bridge_8500` vs. Chrono Runner Wheels

_`Chronograph_Bridge_8500` not found in this GLB._

## (c) Floating Jewels, Chatons & Counterbores (0 floating / 27 checked)

_No jewels, chatons, or counterbores exceed the float tolerance._

## (d) Teardown Order Conflicts Along `(0, +ΔY, 0)`

- **Movement-side structural conflicts:** 55 (55 excluding outer ring / mainplate walls)
- **Dial-side conflicts (below mainplate bottom):** 14
- **Counterbore/dark-slot/decorative overlaps:** 9

### Internal Movement-Side Conflicts (Excl. Outer Ring & Mainplate Walls — Top 25 by Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Mainspring_Barrel_001` | 53 | `mainspringBarrel` | `Mainplate_Miyota9015` | 54 | `mainplate` | `8.72×1.00×8.72` | `76.110` |
| `Balance_Wheel_039` | 30 | `balanceComplete` | `Mainplate_Miyota9015` | 54 | `mainplate` | `9.30×0.38×9.30` | `32.866` |
| `Mainspring_Coil` | 53 | `mainspringBarrel` | `Mainplate_Miyota9015` | 54 | `mainplate` | `6.59×0.72×6.53` | `30.965` |
| `Barrel_Floor` | 53 | `mainspringBarrel` | `Mainplate_Miyota9015` | 54 | `mainplate` | `7.68×0.12×7.68` | `7.078` |
| `Mainspring_Barrel_001` | 53 | `mainspringBarrel` | `Barrel_Lid` | 57 | `barrelLidAndMainspring` | `7.68×0.12×7.68` | `7.078` |
| `Hairspring_039` | 30 | `balanceComplete` | `Mainplate_Miyota9015` | 54 | `mainplate` | `6.71×0.12×6.59` | `5.309` |
| `Third_Wheel_017` | 51 | `thirdWheel` | `Mainplate_Miyota9015` | 54 | `mainplate` | `4.78×0.18×4.79` | `4.121` |
| `Center_Wheel_012` | 52 | `centerWheel` | `Mainplate_Miyota9015` | 54 | `mainplate` | `4.44×0.18×4.45` | `3.557` |
| `Winding_Stem_065` | 3 | `windingStem` | `Mainplate_Miyota9015` | 54 | `mainplate` | `4.36×0.90×0.90` | `3.529` |
| `Fourth_Wheel_023` | 50 | `fourthWheel` | `Mainplate_Miyota9015` | 54 | `mainplate` | `3.97×0.18×3.97` | `2.835` |
| `Pallet_Bridge_708` | 33 | `palletBridge` | `Barrel_And_Train_Bridge_701_J09` | 45 | `trainBridge` | `3.44×0.26×2.59` | `2.316` |
| `Escape_Wheel_032` | 49 | `escapeWheel` | `Mainplate_Miyota9015` | 54 | `mainplate` | `3.11×0.18×3.10` | `1.738` |
| `Sliding_Pinion_064` | 3 | `windingStem` | `Mainplate_Miyota9015` | 54 | `mainplate` | `1.05×1.03×1.16` | `1.254` |
| `Winding_Pinion_063` | 3 | `windingStem` | `Mainplate_Miyota9015` | 54 | `mainplate` | `0.90×1.05×1.20` | `1.134` |
| `Third_Wheel_017` | 51 | `thirdWheel` | `Mainspring_Barrel_001` | 53 | `mainspringBarrel` | `1.00×0.18×4.79` | `0.865` |
| `Barrel_And_Train_Bridge_701_J09` | 45 | `trainBridge` | `Barrel_Arbor` | 53 | `mainspringBarrel` | `1.12×0.62×1.12` | `0.777` |
| `Ratchet_Wheel_059` | 36 | `ratchetWheel` | `Crown_Wheel_058` | 38 | `crownWheel` | `1.04×0.20×2.54` | `0.530` |
| `Screw_923_998_Center_Bridge` | 42 | `trainBridgeScrew1` | `Barrel_And_Train_Bridge_701_J09` | 45 | `trainBridge` | `1.08×0.43×1.08` | `0.501` |
| `Center_Wheel_012` | 52 | `centerWheel` | `Mainspring_Barrel_001` | 53 | `mainspringBarrel` | `1.68×0.18×1.59` | `0.481` |
| `Pallet_Fork_035` | 34 | `palletFork` | `Mainplate_Miyota9015` | 54 | `mainplate` | `1.33×0.16×2.11` | `0.447` |
| `Screw_922_820_Pallet_1` | 31 | `palletBridgeScrew1/palletBridgeScrew2` | `Barrel_And_Train_Bridge_701_J09` | 45 | `trainBridge` | `1.00×0.43×1.00` | `0.430` |
| `Screw_922_820_Pallet_2` | 31 | `palletBridgeScrew1/palletBridgeScrew2` | `Barrel_And_Train_Bridge_701_J09` | 45 | `trainBridge` | `1.00×0.43×1.00` | `0.430` |
| `Balance_Stop_Lever_269` | 17 | `yokeAndYokeSpring` | `Mainplate_Miyota9015` | 54 | `mainplate` | `1.48×0.14×1.68` | `0.348` |
| `Second_Reduction_Wheel_088` | 23 | `autoWindingWheels` | `Ratchet_Wheel_059` | 36 | `ratchetWheel` | `1.04×0.18×1.84` | `0.343` |
| `Rotor_Center_Screw_923_2_Well_Dark` | 18 | `rotorScrew` | `Oscillating_Weight_Rim` | 19 | `rotor` | `1.86×0.08×1.74` | `0.259` |

### Dial-Side Conflicts (Top 15 by Overlap Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Hands_Hour` | 8 | `handsStack` | `Dial_Hour_Pipe` | 12 | `cannonPinionAndMinute` | `1.52×0.11×1.52` | `0.254` |
| `Hands_Minute` | 8 | `handsStack` | `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `1.00×0.11×1.00` | `0.110` |
| `Hands_Hour` | 8 | `handsStack` | `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `1.00×0.11×1.00` | `0.110` |
| `Date_Cover_Screw_5` | 13 | `dateCoverScrews` | `Date_Ring_1_31` | 15 | `dateRing` | `0.80×0.07×0.80` | `0.045` |
| `Date_Cover_Screw_2` | 13 | `dateCoverScrews` | `Date_Driving_Wheel` | 15 | `dateRing` | `0.80×0.07×0.80` | `0.045` |
| `Date_Cover_Screw_2` | 13 | `dateCoverScrews` | `Date_Ring_1_31` | 15 | `dateRing` | `0.80×0.07×0.80` | `0.045` |
| `Date_Cover_Screw_4` | 13 | `dateCoverScrews` | `Date_Ring_1_31` | 15 | `dateRing` | `0.80×0.07×0.80` | `0.045` |
| `Date_Cover_Screw_3` | 13 | `dateCoverScrews` | `Date_Ring_1_31` | 15 | `dateRing` | `0.80×0.07×0.80` | `0.045` |
| `Date_Cover_Screw_1` | 13 | `dateCoverScrews` | `Date_Ring_1_31` | 15 | `dateRing` | `0.80×0.07×0.80` | `0.045` |
| `Watch_Dial_Face` | 10 | `watchDial` | `Dial_Seconds_Post` | 12 | `cannonPinionAndMinute` | `0.17×0.40×0.17` | `0.012` |
| `Hands_Minute` | 8 | `handsStack` | `Dial_Seconds_Post` | 12 | `cannonPinionAndMinute` | `0.17×0.11×0.17` | `0.003` |
| `Hands_Hour` | 8 | `handsStack` | `Dial_Seconds_Post` | 12 | `cannonPinionAndMinute` | `0.17×0.11×0.17` | `0.003` |
| `Hands_Seconds` | 8 | `handsStack` | `Dial_Seconds_Post` | 12 | `cannonPinionAndMinute` | `0.17×0.09×0.17` | `0.003` |
| `Dial_Washer_Shim` | 11 | `dialWasher` | `Dial_Seconds_Post` | 12 | `cannonPinionAndMinute` | `0.17×0.06×0.17` | `0.002` |

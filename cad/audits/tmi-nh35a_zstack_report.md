# GLB Z-Stack & Clearance Audit: `tmi-nh35a.glb`

- **File:** `C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\tmi-nh35a.glb`
- **Mesh Nodes:** 121
- **Unit Scaling:** auto: meters -> mm (x1000)
- **Detected Modules:** `rotor=True`, `calendar=True`, `dayWheel=False`, `chronograph=False`
- **Thresholds:** `float_tol=0.050 mm`, `overlap_tol=0.005 mm`

## (a) Overall Movement Envelope

| Metric | Value |
| :--- | ---: |
| Mainplate Ø (max XZ) | `27.400 mm` |
| Mainplate X × Z | `27.232 × 27.400 mm` |
| Mainplate Y Range | `[0.000, 0.900] mm` |
| Overall Assembly X × Z | `31.803 × 27.400 mm` |
| Overall Y Range | `[-1.820, 4.420] mm` |
| Total Height (ΔY) | `6.240 mm` |

## (b) `Chronograph_Bridge_8500` vs. Chrono Runner Wheels

_`Chronograph_Bridge_8500` not found in this GLB._

## (c) Floating Jewels, Chatons & Counterbores (0 floating / 26 checked)

_No jewels, chatons, or counterbores exceed the float tolerance._

## (d) Teardown Order Conflicts Along `(0, +ΔY, 0)`

- **Movement-side structural conflicts:** 32 (32 excluding outer ring / mainplate walls)
- **Dial-side conflicts (below mainplate bottom):** 4
- **Counterbore/dark-slot/decorative overlaps:** 4

### Internal Movement-Side Conflicts (Excl. Outer Ring & Mainplate Walls — Top 25 by Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Mainspring_Barrel_0201` | 53 | `mainspringBarrel` | `Barrel_Lid` | 57 | `barrelLidAndMainspring` | `9.00×0.14×9.00` | `11.340` |
| `Barrel_Floor` | 53 | `mainspringBarrel` | `Mainplate_NH35A` | 54 | `mainplate` | `9.00×0.14×9.00` | `11.340` |
| `Balance_Wheel_0310` | 30 | `balanceComplete` | `Barrel_And_Train_Bridge_0114` | 45 | `trainBridge` | `2.64×0.38×7.30` | `7.323` |
| `Balance_Stop_Lever_0601` | 17 | `yokeAndYokeSpring` | `Barrel_And_Train_Bridge_0114` | 45 | `trainBridge` | `8.63×0.14×3.43` | `4.144` |
| `Winding_Stem_0351` | 3 | `windingStem` | `Mainplate_NH35A` | 54 | `mainplate` | `8.68×0.64×0.64` | `3.554` |
| `Balance_Stop_Lever_0601` | 17 | `yokeAndYokeSpring` | `Balance_Bridge_0173` | 30 | `balanceComplete` | `4.53×0.14×5.03` | `3.190` |
| `Balance_Wheel_0310` | 30 | `balanceComplete` | `Pallet_Bridge_0161` | 33 | `palletBridge` | `2.11×0.38×3.57` | `2.854` |
| `Barrel_And_Train_Bridge_0114` | 45 | `trainBridge` | `Barrel_Arbor` | 53 | `mainspringBarrel` | `1.24×1.74×1.24` | `2.675` |
| `Hairspring_0310` | 30 | `balanceComplete` | `Barrel_And_Train_Bridge_0114` | 45 | `trainBridge` | `1.79×0.12×5.45` | `1.172` |
| `Sliding_Pinion_0282` | 3 | `windingStem` | `Mainplate_NH35A` | 54 | `mainplate` | `1.05×0.88×1.00` | `0.924` |
| `Winding_Pinion_0283` | 3 | `windingStem` | `Mainplate_NH35A` | 54 | `mainplate` | `1.00×0.89×1.02` | `0.907` |
| `Third_Wheel_0231` | 51 | `thirdWheel` | `Center_Wheel_Bridge_0122` | 52 | `centerWheel` | `2.48×0.16×2.15` | `0.854` |
| `Hairspring_0310` | 30 | `balanceComplete` | `Pallet_Bridge_0161` | 33 | `palletBridge` | `1.26×0.12×2.56` | `0.386` |
| `Lower_Plate_Train_Bridge_0436` | 45 | `trainBridge` | `Third_Wheel_Pinion` | 51 | `thirdWheel` | `0.46×1.34×0.48` | `0.298` |
| `Pallet_Fork_0301` | 34 | `palletFork` | `Barrel_And_Train_Bridge_0114` | 45 | `trainBridge` | `1.74×0.14×1.19` | `0.291` |
| `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `Center_Wheel_Pinion` | 52 | `centerWheel` | `0.72×0.52×0.72` | `0.269` |
| `Fourth_Wheel_0241` | 50 | `fourthWheel` | `Center_Wheel_Bridge_0122` | 52 | `centerWheel` | `1.42×0.16×0.87` | `0.199` |
| `Balance_Stop_Lever_0601` | 17 | `yokeAndYokeSpring` | `Pallet_Bridge_0161` | 33 | `palletBridge` | `4.55×0.14×0.24` | `0.153` |
| `Third_Wheel_0231` | 51 | `thirdWheel` | `Screw_0012_354_Center_Bridge` | 52 | `centerWheel` | `1.04×0.16×0.87` | `0.145` |
| `Keyless_Yoke_Spring_Screw_0012_168_1` | 17 | `yokeAndYokeSpring` | `Mainplate_NH35A` | 54 | `mainplate` | `0.84×0.20×0.84` | `0.141` |
| `Keyless_Yoke_Spring_Screw_0012_168_2` | 17 | `yokeAndYokeSpring` | `Mainplate_NH35A` | 54 | `mainplate` | `0.84×0.20×0.84` | `0.141` |
| `Keyless_Setting_Lever_6` | 2 | `settingLeverScrew` | `Winding_Pinion_0283` | 3 | `windingStem` | `1.00×0.09×1.02` | `0.092` |
| `Fourth_Wheel_0241` | 50 | `fourthWheel` | `Screw_0012_354_Center_Bridge` | 52 | `centerWheel` | `1.04×0.16×0.54` | `0.090` |
| `Dial_Hour_Wheel` | 12 | `cannonPinionAndMinute` | `Center_Wheel_Pinion` | 52 | `centerWheel` | `0.72×0.14×0.72` | `0.073` |
| `Pallet_Fork_0301` | 34 | `palletFork` | `Escape_Wheel_0251` | 49 | `escapeWheel` | `0.26×0.14×1.19` | `0.044` |

### Dial-Side Conflicts (Top 15 by Overlap Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Dial_Washer_Shim` | 11 | `dialWasher` | `Date_Cover_Plate` | 14 | `dateCoverPlate` | `5.30×0.06×5.30` | `1.685` |
| `Watch_Dial_Face` | 10 | `watchDial` | `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `2.00×0.28×2.00` | `1.120` |
| `Hands_Hour` | 8 | `handsStack` | `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `2.00×0.10×2.00` | `0.400` |
| `Dial_Washer_Shim` | 11 | `dialWasher` | `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `2.00×0.06×2.00` | `0.240` |

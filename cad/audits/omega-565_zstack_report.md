# GLB Z-Stack & Clearance Audit: `omega-565.glb`

- **File:** `C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\omega-565.glb`
- **Mesh Nodes:** 116
- **Unit Scaling:** auto: meters -> mm (x1000)
- **Detected Modules:** `rotor=True`, `calendar=True`, `dayWheel=False`, `chronograph=False`
- **Thresholds:** `float_tol=0.050 mm`, `overlap_tol=0.005 mm`

## (a) Overall Movement Envelope

| Metric | Value |
| :--- | ---: |
| Mainplate Ø (max XZ) | `27.900 mm` |
| Mainplate X × Z | `27.900 × 27.900 mm` |
| Mainplate Y Range | `[0.000, 1.900] mm` |
| Overall Assembly X × Z | `33.700 × 27.900 mm` |
| Overall Y Range | `[-1.650, 5.000] mm` |
| Total Height (ΔY) | `6.650 mm` |

## (b) `Chronograph_Bridge_8500` vs. Chrono Runner Wheels

_`Chronograph_Bridge_8500` not found in this GLB._

## (c) Floating Jewels, Chatons & Counterbores (0 floating / 26 checked)

_No jewels, chatons, or counterbores exceed the float tolerance._

## (d) Teardown Order Conflicts Along `(0, +ΔY, 0)`

- **Movement-side structural conflicts:** 59 (59 excluding outer ring / mainplate walls)
- **Dial-side conflicts (below mainplate bottom):** 0
- **Counterbore/dark-slot/decorative overlaps:** 14

### Internal Movement-Side Conflicts (Excl. Outer Ring & Mainplate Walls — Top 25 by Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Date_Ring_1_31` | 15 | `dateRing` | `Mainplate_Omega565` | 54 | `mainplate` | `26.00×0.18×26.00` | `121.680` |
| `Date_Cover_Plate` | 14 | `dateCoverPlate` | `Mainplate_Omega565` | 54 | `mainplate` | `19.10×0.10×19.10` | `36.481` |
| `Barrel_Floor_14` | 53 | `mainspringBarrel` | `Mainplate_Omega565` | 54 | `mainplate` | `7.94×0.14×7.94` | `8.826` |
| `Dial_Hour_Wheel` | 12 | `cannonPinionAndMinute` | `Mainplate_Omega565` | 54 | `mainplate` | `5.35×0.16×5.35` | `4.585` |
| `Date_Driving_Wheel` | 15 | `dateRing` | `Mainplate_Omega565` | 54 | `mainplate` | `5.16×0.16×5.16` | `4.254` |
| `Winding_Stem_565` | 3 | `windingStem` | `Mainplate_Omega565` | 54 | `mainplate` | `10.35×0.60×0.60` | `3.725` |
| `Dial_Minute_Wheel` | 12 | `cannonPinionAndMinute` | `Mainplate_Omega565` | 54 | `mainplate` | `4.42×0.16×4.42` | `3.125` |
| `Keyless_Setting_Lever_6` | 2 | `settingLeverScrew` | `Mainplate_Omega565` | 54 | `mainplate` | `3.71×0.18×3.02` | `2.016` |
| `Dial_Washer_Shim` | 11 | `dialWasher` | `Mainplate_Omega565` | 54 | `mainplate` | `5.50×0.06×5.50` | `1.815` |
| `Balance_Wheel_23` | 30 | `balanceComplete` | `Pallet_Bridge_125` | 33 | `palletBridge` | `2.22×0.34×2.14` | `1.619` |
| `Date_Jumper_Lever` | 15 | `dateRing` | `Mainplate_Omega565` | 54 | `mainplate` | `4.46×0.16×2.16` | `1.541` |
| `Keyless_Yoke_7` | 17 | `yokeAndYokeSpring` | `Mainplate_Omega565` | 54 | `mainplate` | `2.75×0.18×2.67` | `1.323` |
| `Keyless_Yoke_Spring_8` | 17 | `yokeAndYokeSpring` | `Mainplate_Omega565` | 54 | `mainplate` | `3.47×0.14×2.06` | `1.000` |
| `Automatic_Device_Bridge_25` | 22 | `autoBridge` | `Reversing_Arbor_2` | 23 | `autoWindingWheels` | `0.64×2.20×0.64` | `0.901` |
| `Automatic_Device_Bridge_25` | 22 | `autoBridge` | `Reversing_Arbor_1` | 23 | `autoWindingWheels` | `0.64×2.20×0.64` | `0.901` |
| `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `Center_Wheel_Pinion` | 52 | `centerWheel` | `0.68×1.86×0.68` | `0.860` |
| `Pallet_Bridge_125` | 33 | `palletBridge` | `Barrel_And_Train_Bridge_565` | 45 | `trainBridge` | `2.22×1.22×0.25` | `0.664` |
| `Watch_Dial_Face` | 10 | `watchDial` | `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `1.64×0.24×1.64` | `0.646` |
| `Sliding_Pinion_565` | 3 | `windingStem` | `Mainplate_Omega565` | 54 | `mainplate` | `0.92×0.76×0.76` | `0.531` |
| `Winding_Pinion_565` | 3 | `windingStem` | `Mainplate_Omega565` | 54 | `mainplate` | `0.88×0.76×0.76` | `0.508` |
| `Ratchet_Wheel_20` | 36 | `ratchetWheel` | `Barrel_Arbor_14` | 53 | `mainspringBarrel` | `1.24×0.28×1.24` | `0.430` |
| `Jewel_Auto_Upper_Chaton_Gold` | 22 | `autoBridge` | `Barrel_And_Train_Bridge_565` | 45 | `trainBridge` | `1.68×0.14×1.68` | `0.406` |
| `Date_Jumper_Spring` | 15 | `dateRing` | `Mainplate_Omega565` | 54 | `mainplate` | `2.62×0.12×1.27` | `0.399` |
| `Ratchet_Wheel_Teeth_Steel` | 36 | `ratchetWheel` | `Barrel_Arbor_14` | 53 | `mainspringBarrel` | `1.24×0.22×1.24` | `0.338` |
| `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `Mainplate_Jewel_Center` | 54 | `mainplate` | `1.44×0.14×1.44` | `0.290` |

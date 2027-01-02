# GLB Z-Stack & Clearance Audit: `miyota-8215.glb`

- **File:** `C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\miyota-8215.glb`
- **Mesh Nodes:** 148
- **Unit Scaling:** auto: meters -> mm (x1000)
- **Detected Modules:** `rotor=True`, `calendar=True`, `dayWheel=False`, `chronograph=False`
- **Thresholds:** `float_tol=0.050 mm`, `overlap_tol=0.005 mm`

## (a) Overall Movement Envelope

| Metric | Value |
| :--- | ---: |
| Mainplate Ø (max XZ) | `26.000 mm` |
| Mainplate X × Z | `25.895 × 26.000 mm` |
| Mainplate Y Range | `[0.000, 2.070] mm` |
| Overall Assembly X × Z | `30.400 × 26.000 mm` |
| Overall Y Range | `[-2.250, 5.670] mm` |
| Total Height (ΔY) | `7.920 mm` |

## (b) `Chronograph_Bridge_8500` vs. Chrono Runner Wheels

_`Chronograph_Bridge_8500` not found in this GLB._

## (c) Floating Jewels, Chatons & Counterbores (0 floating / 27 checked)

_No jewels, chatons, or counterbores exceed the float tolerance._

## (d) Teardown Order Conflicts Along `(0, +ΔY, 0)`

- **Movement-side structural conflicts:** 98 (98 excluding outer ring / mainplate walls)
- **Dial-side conflicts (below mainplate bottom):** 0
- **Counterbore/dark-slot/decorative overlaps:** 20

### Internal Movement-Side Conflicts (Excl. Outer Ring & Mainplate Walls — Top 25 by Volume)

| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |
| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |
| `Date_Ring_1_31` | 15 | `dateRing` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `23.00×0.20×23.00` | `105.800` |
| `Date_Cover_Plate` | 14 | `dateCoverPlate` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `17.10×0.10×17.10` | `29.241` |
| `Balance_Wheel_039` | 30 | `balanceComplete` | `Barrel_Bridge_701_263` | 48 | `barrelBridge` | `9.46×0.32×9.40` | `28.456` |
| `Barrel_Bridge_701_263` | 48 | `barrelBridge` | `Center_Wheel_Cock_711_074` | 52 | `centerWheel` | `4.90×1.45×3.90` | `27.706` |
| `Barrel_Floor` | 53 | `mainspringBarrel` | `Mainplate_Miyota8215` | 54 | `mainplate` | `8.64×0.16×8.64` | `11.944` |
| `Barrel_Floor` | 53 | `mainspringBarrel` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `8.64×0.16×8.64` | `11.944` |
| `Pallet_Bridge_708_095` | 33 | `palletBridge` | `Barrel_Bridge_701_263` | 48 | `barrelBridge` | `2.92×1.03×1.93` | `5.815` |
| `Dial_Hour_Wheel` | 12 | `cannonPinionAndMinute` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `5.12×0.16×5.12` | `4.187` |
| `Date_Driving_Wheel` | 15 | `dateRing` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `4.50×0.16×4.51` | `3.246` |
| `Minute_Wheel_Guard_079` | 12 | `cannonPinionAndMinute` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `6.07×0.10×4.96` | `3.009` |
| `Winding_Pinion_063` | 3 | `windingStem` | `Barrel_Bridge_701_263` | 48 | `barrelBridge` | `0.92×1.43×1.96` | `2.577` |
| `Third_Wheel_017` | 51 | `thirdWheel` | `Mainspring_Barrel_001` | 53 | `mainspringBarrel` | `3.28×0.16×4.82` | `2.526` |
| `Dial_Minute_Wheel` | 12 | `cannonPinionAndMinute` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `3.86×0.16×3.86` | `2.388` |
| `Barrel_Bridge_701_263` | 48 | `barrelBridge` | `Barrel_Arbor` | 53 | `mainspringBarrel` | `1.24×1.45×1.24` | `2.229` |
| `Winding_Stem_065` | 3 | `windingStem` | `Barrel_Bridge_701_263` | 48 | `barrelBridge` | `1.72×1.05×1.20` | `2.166` |
| `Center_Wheel_012` | 52 | `centerWheel` | `Mainspring_Barrel_001` | 53 | `mainspringBarrel` | `5.75×0.16×1.93` | `1.772` |
| `Dial_Washer_Shim` | 11 | `dialWasher` | `Date_Ring_1_31` | 15 | `dateRing` | `5.30×0.06×5.30` | `1.685` |
| `Dial_Washer_Shim` | 11 | `dialWasher` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `5.30×0.06×5.30` | `1.685` |
| `Intermediate_Date_Wheel_100` | 15 | `dateRing` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `3.08×0.16×3.09` | `1.524` |
| `Keyless_Setting_Lever_067` | 2 | `settingLeverScrew` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `4.19×0.14×2.59` | `1.519` |
| `Screw_929_610_Dial_2` | 9 | `dialFootScrews` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `1.16×1.02×1.16` | `1.372` |
| `Screw_929_610_Dial_1` | 9 | `dialFootScrews` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `1.16×1.02×1.16` | `1.372` |
| `Third_Wheel_017` | 51 | `thirdWheel` | `Mainspring_Coil` | 53 | `mainspringBarrel` | `2.15×0.16×3.69` | `1.273` |
| `Screw_923_600_Pallet_1` | 31 | `palletBridgeScrew1/palletBridgeScrew2` | `Barrel_Bridge_701_263` | 48 | `barrelBridge` | `1.16×0.94×1.16` | `1.264` |
| `Dial_Cannon_Pinion` | 12 | `cannonPinionAndMinute` | `Mainplate_Outer_Flange` | 54 | `mainplate` | `1.00×1.15×1.00` | `1.150` |

# Handoff: WatchBench 3D Model Accuracy Program

Updated: 2027-01-02 (after 14/14 own-GLB rebuild & verification pass)

## Executive State
- **35 calibers in the app:** 14 have their own Blender 5.3-exported GLB (`PalletAndPinion/Resources/Web3D/`); 21 share a base GLB (`familyBaseMap` in `PalletAndPinion/Views/WatchGLBViewer.swift`).
- **ALL 14 own-GLB calibers** now have standalone reproducible Build123d/Shapely + Blender 5.3 sources in **`cad/generators/<cal>_build.py` + `cad/generators/<cal>_export.py`** (replacing the lost Dec 30 scratch scripts; the old `cad/*.blend` files were legacy v2/v3 prototypes with 0–2 name matches to shipped GLBs).
- **NO third-party PDFs or reference images were copied into the repo.**
- **ALL 35 calibers remain honestly rated `tier: "illustrativeCAD"`** (`G1_zstack: "fail"`, `G2_techsheet_overlay: "not_run"`, `G3_caliper: "not_run"`, `G4_watchmaker_signoff: "not_run"`). `python3.13 scripts/validate_manifest.py` passes with **0 errors** (35 entries, 35 calibers).
- **Fleet audit turnaround (`scripts/run_fleet_audit.py` + `scripts/audit_rest_gaps.py`):**
  - Floating jewels/chatons/counterbores: **123 → 6** (12/14 calibers at **0 floating**; remaining 6 are verified false-positive counterbores on valid host parts whose names are omitted from `is_parent_plate_or_bridge()` in `audit_glb_zstack.py`: `1` on `eta-6498-1`, `5` on `eta-2824-sw200`).
  - Unmapped meshes: **49 → 1** (13/14 calibers at **0 unmapped**; `1` intentional `Dial_Fastener_144` on `eta-7001`).
  - Dial-side conflicts: **86 → 53** (8/14 calibers at **0 dial conflicts**).
  - Bridge rest gaps: **all 14 calibers seated flush (`+0.000 mm`)** on mainplate or supporting pillars/bridges (note: `audit_rest_gaps.py` only compares against mainplate top and ignores named pillars on `valjoux-7750` and `Auto_Device_Framework_25` on `eta-2824-sw200`).
  - Official PDFs verified on disk (outside repo): **9 of 14** (`tmi-nh35a`, `valjoux-7750`, `eta-2824-sw200`, `eta-2892-a2`, `eta-6497-1`, `eta-6498-1`, `eta-7001`, `miyota-8215`, `miyota-9015`) — **all 9 match exact official OD and movement height datum**.

## Final Fleet Summary (14 Own-GLB Calibers)

| Caliber | Meshes | OD (mm) | Bare Mov H / Datum | Overall Y (w/ hands) | Floating | Int. Conf. | Dial Conf. | Unmapped | Rest Gaps | Primary PDF on Disk? |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| `tmi-nh35a` | 121 | 27.400 | 5.320 (`-0.90→4.42`) | 6.240 | 0/26 | 32 | 8 | 0 | 6/6 ok | Y (`tmi_nh3_tg.pdf` p.2) |
| `valjoux-7750` | 197 | 29.840 | 7.900 (`-1.75→6.15`) | 8.310 | 0/44 | 108 | 0 | 0 | `125` ok; pillars seated | Y (`CT 7750 ESI 414230 04`) |
| `eta-2824-sw200` | 150 | 25.600 | 4.600 (`-0.90→3.70`) | 5.580 | 5/37\* | 80 | 4 | 0 | 4/5 ok (`30` on `25`) | Y (`CT 2824-2 FDE 481688 20`) |
| `eta-2892-a2` | 144 | 25.600 | 3.600 (`-0.80→2.80`) | 5.200 | 0/33 | 70 | 0 | 0 | 6/6 ok | Y (`ETA_2892A2.pdf` p.1) |
| `eta-6497-1` | 114 | 36.600 | 4.500 (`0.00→4.50`) | 5.640 | 0/32 | 95 | 0 | 0 | 4/4 ok | Y (`CT 6497-1 FDE 482160 09`) |
| `eta-6498-1` | 130 | 36.600 | 4.500 (`0.00→4.50`) | 6.340 | 1/43\* | 102 | 0 | 0 | 4/4 ok | Y (`CT 6498-1 FDE 482382 06`) |
| `eta-7001` | 125 | 23.300 | 2.500 (`0.00→2.50`) | 3.740 | 0/41 | 110 | 19 | 1 | 4/4 ok | Y (`ETA_701.pdf` `328 464`) |
| `miyota-8215` | 148 | 26.000 | 5.670 (`0.00→5.67`) | 7.920 | 0/27 | 114 | 4 | 0 | 4/4 ok | Y (`8215C020` / `m8215_parts`) |
| `miyota-9015` | 154 | 25.980 | 3.900 (`-0.80→3.10`) | 6.000 | 0/27 | 64 | 14 | 0 | 4/4 ok | Y (`901500C0` / `9015_parts`) |
| `as-1130` | 112 | 29.400 | 3.800 nominal | 5.020 | 0/33 | 77 | 0 | 0 | 4/4 ok | **N (needed)** |
| `omega-565` | 116 | 27.820 | 5.050 nominal | 6.700 | 0/26 | 73 | 0 | 0 | 4/4 ok | **N (needed)** |
| `valjoux-72` | 142 | 29.500 | 6.250 (vs 6.95 V72C) | 8.110 | 0/18 | 75 | 0 | 0 | 5/5 ok | **N (needed)** |
| `seagull-st1901` | 125 | 31.220 | 5.770 (vs 5.85–6.25) | 6.570 | 0/19 | 45 | 0 | 0 | 4/4 ok | **N (needed)** |
| `vostok-2416b` | 115 | 24.000 | 6.300 nominal | 7.200 | 0/19 | 34 | 4 | 0 | 4/4 ok | **N (needed)** |

\*`eta-6498-1` (1) and `eta-2824-sw200` (5) are bonded screw counterbores seated on valid hosts not yet listed in `audit_glb_zstack.py:is_parent_plate_or_bridge()`.

## Key Shared-File Fixes Applied Serially
- `PalletAndPinion/Resources/screw_catalog.json`: ALL 14 blocks rebuilt with plain `steel` finish (no standard ETA/Miyota/TMI sheet specifies blued screws), ALL unverified dimensions set to `null` (zero placeholders like `1.71 mm`), verified LH/RH threads corrected (`eta-2824-sw200` `902 Var` LH, `eta-6497-1`/`eta-6498-1` `903` LH, `seagull-st1901` ratchet LH / crown RH, `miyota-8215` crown RH, `tmi-nh35a` all RH, `eta-7001` `5423` flagged unverified).
- `PalletAndPinion/Views/ScrewTrayGuide.swift`: Updated `ScrewSpec` & `ScrewGroup` to `diameterMM: Double?` / `heightMM: Double?` so `null` renders honestly as `"unverified"` without breaking Swift `JSONDecoder`; added `palletBridgeScrew1`/`palletBridgeScrew2` matching. **NOT YET BUILD-TESTED IN XCODE.**
- `PalletAndPinion/Resources/Web3D/viewer.html` & `scripts/audit_glb_zstack.py`: Synced all new mesh mappings (`outer_ring`, `58270`, `5105`, `5110`, `5425`, `901_pallet_1/2`, `906_pallet_1/2`, `923_*`, `924_460_train_top`, `929_*`, `5750`, `timing_screw`, `reversing_arbor`, `jewel_chrono_` → `chronoBridge`, `setting_lever` before `keyless_`, `balance_stop_lever`, `lower_plate_train_bridge`, `0012_354_*`, `0012_100_train_right`, `incabloc_housing`, `parashock_housing`, `jewel_pallet`, `jewel_train_fourth`, `jewel_bridge_lower`, `pawl_winding`, `sweep_second_`, `friction_spring_903_690`, `minute_wheel_guard`, `intermediate_wheel_087`, `intermediate_date_wheel`, `dial_24hour_wheel`, `dial_seconds_post`, `dial_setting_wheel`, `minute_train_bridge`, `corrector_lever`, `screw_ratchet_wheel`, `51497`, `51141`, `5511`, `52595`, `52536`). Cleared `BLUED_SCREW_MODELS = []`.
- `PalletAndPinion/Resources/Calibers/valjoux-7750.json`: Fixed `stemTap` (`Tap 10 / 0.90 mm` → **`1.20 mm thread (ETA 401 / 51.010.23, CT 7750 p. 2)`**), `8060` → `8062`, `58220` marked absent from CT 7750, `v7750-rotor-retaining-screw` qty `3` → `1` (`51143`).

## Pending Code Follow-Ups (Next Engineering Pass)
1. **Chronograph teardown order in `WatchmakerSceneBuilder.swift`:**
   - `valjoux-7750` (CT 7750 p. 10–12): `chronoRunners` (`8000`/`8020`) lift **before** `chronoBridge` (`8500`); only `8062` sits under `8500`.
   - Column-wheel chronographs (`seagull-st1901`, `valjoux-72`): `chronoBridge`/`chronoRunners` lift **before** `chronoBrakeAndJumper`/`chronoCamAndClutch`; `valjoux-72` removes balance cock first and has a dial-side 12h recorder (`#8600–#8780`).
2. **Auditor upgrades (`audit_glb_zstack.py` / `audit_rest_gaps.py`):**
   - Switch from AABB-only overlap tests to 2D polygon/3D mesh intersection so integral bridge feet and hollow rings stop generating false positives.
   - Recognize `Auto_Device_Framework_25`, `Ball_Bearing_Hub`, `Crown_Wheel_Core_19`, `Ratchet_Wheel_20`, `Setting_Lever_Jumper_11` in `is_parent_plate_or_bridge()`.
   - Make `audit_rest_gaps.py` follow named support pillars.
3. **Caliber JSON cleanups flagged by audits:** `tmi-nh35a.json` (`0301 020` → `0301 383`, screw qtys ×2), `miyota-9015.json` (`090-A15` → `903-A15`, train/date screw qtys ×5), `eta-2892-a2.json` (remove `#434`/`#5415`/`#5420`/`#424`), `eta-7001.json` (omit `#5420`, 14+1 screws), `valjoux-7750.json` (5106 ×3, 5423 ×2, p.27 hand heights).
4. **Visual screw finish sync:** `eta-6497-1`, `eta-6498-1`, and `seagull-st1901` Blender exporters still bake blue material onto screw meshes even though `screw_catalog.json` and `viewer.html` use plain `steel`.

## 21 Shared-Base Calibers Triage
- **Needs own GLB (architecturally distinct — keep strong `REPRESENTATIVE BASE ONLY` warning until built):**
  `eta-2894-2` (modular Dubois-Dépraz auto chrono vs manual column-wheel V72), `landeron-48` (cam-operated vs column-wheel ST1901), `ronda-r150`, `soprod-m100`, `seiko-7s26`, `seiko-7s36`, `seiko-6309` (non-hacking/non-hand-wind), `orient-f6922` (Epson YN56A).
- **Variant overlay / derived GLB later (shares base train; keep honest warning banner):**
  `tmi-nh36a`, `seiko-4r36` (+day), `tmi-nh34a` (+GMT), `seiko-6r15` (Spron/50h — add warning in `WatchGLBViewer.mismatchWarning`!), `miyota-8205` (+day), `miyota-8315` (60h — add warning in `mismatchWarning`!), `miyota-9039` (no-date), `miyota-9075` (+flyer GMT), `eta-2836-2` (+day), `eta-2893-2` (+GMT).
- **Honest shared-base acceptable (drop-in dimensional clones; keep `SHARED BASE` note for small differences):**
  `sellita-sw500` (vs 7750), `pt5000` (Novodiac vs Incabloc), `seagull-st3600` (21,600 vs 18,000 vph).

## User-Only Items Required Next
1. **5 missing official technical documents:** A. Schild AS 1130 (Ebauches SA / Bestfit), Omega Cal. 560/565 Technical Guide, Valjoux Cal. 72 / 72C Technical Communication, Tianjin Sea-Gull ST1901 / Venus 175 datasheet, Chistopol / Vostok 2416B factory passport.
2. **Physical caliper/micrometer measurements (for G3):** Start with NH35A using `cad/qa/NH35A_CALIPER_SHEET.md`. All `screw_catalog.json` `diameterMM`/`heightMM` are now `null` until measured.
3. **Named watchmaker review (for G4).**
4. **Xcode / TestFlight build & test:** Earlier session changes + today's `ScrewTrayGuide.swift` optional-dimension update are untested in Xcode (`CameraControllerService.swift`, `CameraControllerView.swift`, `ScrewTrayGuide.swift`, `PieceByPieceBenchView.swift`, `VerificationTierBadge.swift`, `viewer.html`, `WatchGLBViewer.swift`).

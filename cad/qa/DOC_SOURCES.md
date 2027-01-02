# Technical Document Sources & Verification Status

Updated after inspecting official manufacturer PDFs directly (outside the repo; third-party PDFs are **never** copied into the repository).

> **Important boundary:** Official ETA, TMI/Seiko, Miyota, Omega, A. Schild, and Valjoux technical sheets publish **movement envelope dimensions, hand-fitting heights, and factory part/screw reference numbers**, **NOT** metric screw head diameters, shank lengths, or thread pitches. Those remain `null` / `"unverified"` in `screw_catalog.json` rather than fabricated.

## Primary Manufacturer Sheets Verified (12 of 14 Own-GLB Calibers)

| Caliber | Primary Document | Verified Key Specs | Still Missing / Unpublished |
| --- | --- | --- | --- |
| `tmi-nh35a` | TMI *Technical Guide & Parts Catalogue Cal. NH3 Series* (rev `25062025`, 20 pp.) | OD `27.40 mm` (`29.36 mm` w/ spacer), H `5.32 mm`, 21,600 vph, 53° lift, >41 h, screw refs | Stem height (`1.92 mm` secondary), hand-post stack `M`/`L` (`2.267`/`2.667 mm` secondary), metric screw dims |
| `valjoux-7750` | ETA `CT 7750 ESI 414230 04 07.03.06` (32 pp.) | OD `30.00 mm`, H `7.90 mm`, stem `401` thread `1.20 mm` (p. 2), hand heights p. 27 (`I=1.40`, `H=1.95`, `J=2.39 mm`), screw refs (`58200` blocking lever, `51143`×1 rotor) | Stem height (not in CT 7750; secondary snippets conflict `1.35` vs `1.90–2.00 mm`), metric screw dims |
| `eta-2824-sw200` | ETA `CT 2824-2 FDE 481688 20 12.06.2015` (24 pp.) | OD `25.60 mm`, H `4.60 mm`, `902 Var` crown screw **LH** (p. 13), complete screw refs | Stem height (`1.80 mm` secondary), metric screw dims |
| `eta-2892-a2` | ETA `2892A2 Technical Communication` (`01.10.2004`, 8 pp.) | OD `25.60 mm`, H `3.60 mm`, 21J, 28,800 vph, 51° lift, 42 h, stem `401` `0.90 mm`, screw refs (pp. 2–3) | Stem height (`1.50 mm` secondary), metric screw dims |
| `eta-6497-1` | ETA `CT 6497-1 FDE 482160 09 26.11.2014` (24 pp.) | OD `36.60 mm`, H `4.50 mm`, 17J, 18,000 vph, 44° lift, 46 h, `903 Var` crown **LH**, 13 mov + 2 dial screws (p. 3) | Stem height (`~1.80–1.85 mm` secondary), metric screw dims |
| `eta-6498-1` | ETA `CT 6498-1 FDE 482382 06 08.09.2015` (12 pp.) | OD `36.60 mm`, H `4.50 mm`, 17J, 18,000 vph, 44° lift, 46 h, `903 Var` crown **LH**, 13 mov + 2 dial screws (p. 3) | Stem height, metric screw dims |
| `eta-7001` | ETA `7001 Technical Communication` (`18.12.2003`, 8 pp.) | OD `23.30 mm`, H `2.50 mm`, stem `401` `0.90 mm`, screw refs (pp. 2–3) | Stem height (`1.35 mm` secondary), metric screw dims |
| `miyota-8215` | Miyota `8215` spec (2 pp.), drawing (`8215C020`/`821AD000`, 4 pp.), parts list | OD `26.00 mm`, H `5.67 mm`, hand pipes `1.520/1.000/0.170 mm`, screw refs | Metric screw dims |
| `miyota-9015` | Miyota `9015` spec (2 pp.), tech (`901500C0`/`901500D0`, 3 pp.), parts list | OD `26.00 mm`, H `3.90 mm`, stem height **`1.530 mm`** (`901500C0`), dial screw thread `S0.6` (`929-808`) | Screw head Ø/lengths |
| `omega-565` | **Omega `TG-19-C-097-FDES` (Version A, `13.08.2013`, 10 pp.)** *(provided by user)* | OD **`27.90 mm`**, H **`5.00 mm`**, 24J, 38 h, 19,800 vph, 49° lift (p. 1); hands `1219` `2.70` / `1232` `1.83` / `1253B` `5.24 mm` (p. 5); complete screw refs (pp. 7–8) | Separate *"General info 550–565/750–752"* doc referenced p. 3; stem height & thread Ø; screw handedness & metric dims |
| `as-1130` | **A. Schild S.A. `13''' 1130` (`4.1953`, 2 pp.)** *(provided by user)* | Total Ø **`29.40 mm`**, casing Ø **`29.00 mm`**, H over bridges **`3.85 mm`** (`3.93 mm` max), thread H `0.80 mm`, balance Ø `12.50 mm`, escapement `3.33/3.57/5.75 mm`, mainspring `1.75×0.135×345 mm`, hands `1.50/0.80/0.21–0.24`, stem `0.90/1.20 mm` (p. 1); complete screw refs incl. `#5116` (p. 2) | Pivot XY coords, tooth counts, bridge thicknesses, stem height, metric screw dims |
| `valjoux-72` | **Ebauches S.A. / Valjoux S.A. TC No. 2 (2nd ed., `03/1953`, 4 pp., base Cal. 23) + TC No. 11 (`03/1953`, 6 pp., Cal. 72/72c/88/90)** *(provided by user)* | `13'''` / `29.50 mm`, official **disassembly/assembly sequence** (TC 2 p. 3 + TC 11 p. 2), complete parts & **screw lists** (`#5101/#5106/#5118/#5121/#5125/#5423/#5425/#5430/#5435/#5440/#5443/#5445/#58070/#58080/#58140/#58200/#58270–#58500` + hour recorder `#58610–#58760`), **3 eccentrics `#8400/#8401/#8406`** (do NOT turn!) | Movement height (`6.25` vs `6.90/6.95 mm`), stem height, hand heights, ratchet wheel `#415` screw ref, screw handedness, metric screw dims |

## Still Missing Primary Manufacturer Sheets (2 of 14 Own-GLB Calibers)

| Caliber | Status | Secondary / Published Specs Found |
| --- | --- | --- |
| `seagull-st1901` | No Seagull manufacturer PDF; Venus 175 lineage PDF blocked/404 on `watchguy.co.uk` & `myretrowatches.co.uk` | `chinesewatchwiki.net` (secondary): casing `31.0`, OD `31.3`, H `5.85–6.25 mm`, hands `1.40/0.95/0.25–0.29`, 7-pillar column wheel |
| `vostok-2416b` | No official Chistopol factory drawing/passport published online | `chasogolik.ru`/`komandirskie.com` (secondary): mounting Ø `24.00 mm`, full plate `~26.45 mm`, H `6.30 mm`, hands `1.40/0.88/0.17 mm` |

## Secondary Stem-Height Leads (NOT verified on primary drawings except Miyota 9015)

| Caliber | Published Secondary Stem Height (from dial seat) | Status |
| --- | --- | --- |
| `miyota-9015` | `1.530 mm` (`901500C0`) | **Primary verified** |
| `tmi-nh35a` | `1.92 mm` (Type M hand stack `2.267`, Type L `2.667`) | Secondary consensus |
| `eta-2824-sw200` | `1.80 mm` | Secondary consensus |
| `eta-2892-a2` | `1.50 mm` | Secondary consensus |
| `eta-6497-1` | `~1.80–1.85 mm` | Secondary consensus |
| `eta-7001` | `1.35 mm` | Secondary consensus |
| `valjoux-7750` | **Conflict:** `1.35 mm` vs `1.90–2.00 mm` | Unresolved |

## Access Walls Encountered (Respected — Not Bypassed)
- `myretrowatches.co.uk`: HTTP `403 Forbidden` to automated requests.
- `sellita.ch`: HTTP `405 Method Not Allowed` to automated downloads.
- `watchguy.co.uk`: HTTP `200` for `Valjoux-72-72c-88.pdf`; HTTP `404` on guessed paths for Venus 175, Omega 565, AS 1130, Valjoux 23.

## Legal / Hygiene Note
Keep all downloaded third-party PDFs outside the repository (e.g. conversation scratch directories). Do not redistribute or embed them in the app.

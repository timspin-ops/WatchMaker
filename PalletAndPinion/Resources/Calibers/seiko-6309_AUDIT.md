# Seiko 6309A (`seiko-6309`) — Horological Technical Audit Report

## 1. File & Validation Summary
- **JSON file:** `PalletAndPinion/Resources/Calibers/seiko-6309.json`
- **Audit file:** `PalletAndPinion/Resources/Calibers/seiko-6309_AUDIT.md`
- **Schema check:** Passed Python validation (zero UTF-8 BOM, exact Swift Codable keys, valid enums, non-null `referenceCode` on every part, sequential `order` `1..14`, zero `stepNumber` keys).
- **Legal / IP compliance:** Independent factual public horological reference only. All descriptions, bench tips, instructions, hints, cautions, and troubleshooting entries are original wording. No copyrighted manufacturer PDFs, diagrams, logos, or prose were copied.

## 2. Exact Quantitative Counts
| Metric | Value |
|---|---|
| Total part entries (`parts.count`) | **76** |
| Total physical component quantity (`sum(quantity)`) | **95** |
| Total screw quantity (`PartScrew` sum) | **21** (matches `specs.screwCountApprox: 21`) |
| Total teardown / reverse rebuild steps (`steps.count`) | **14** (`order` 1–14) |
| Total troubleshooting entries | **5** |
| Parts marked `"Unpublished factory ref"` | **11** |
| Parts with `dimensions: null` (no public dimension verified) | **65** |

## 3. Core Verified Public Specifications
- **Caliber:** Seiko 6309A (vintage automatic-only day-date diver movement)
- **Casing Diameter:** `27.00 mm` (overall outer diameter ~27.40 mm / 12''')
- **Height:** `5.20 mm` (some catalogs cite up to 5.35 mm depending on inclusion of cannon pinion/rotor)
- **Jewels:** `17`
- **Beat Rate:** `21,600 vph` (`3 Hz`, 6 beats/s)
- **Power Reserve:** `~47 h`
- **Lift Angle:** `54.5°` (stored as integer `55` for Swift Codable `liftAngleDeg` and timegrapher compatibility)
- **Winding Stem:** Seiko `354 601`, **Tap 10 (0.90 mm)** *(note: one online storefront listing conflates it as Tap 9 / 1.00 mm; standard watchmaker cross-reference confirms 0.90 mm = Tap 10)*
- **Hacking:** `false`
- **Manual Hand-Winding:** `false` (automatic-only via bi-directional Magic Lever)
- **Hand Tube Sizes:** Hour `1.50 mm` / Minute `0.90 mm` / Sweep Seconds `0.20 mm`
- **Mainspring (`401 615`):** `1.05 × 0.115 × 420 mm` (automatic slipping bridle; ~10.50 mm barrel Ø)
- **3D Layer Config:** `hasRotor: true`, `hasChronograph: false`, `hasCalendar: true`, `hasDayWheel: true`, `hasGMTHand: false`, `radiusScale: 0.96`, `thicknessScale: 1.04`, `finish: "nickel"`

## 4. Independent Sub-Agent Verification Runs
Two independent `horology_auditor` sub-agents were spawned and reconciled before finalizing the JSON:

1. **Sub-Agent 1 — Seiko 6309A BOM Auditor (`18c93a4a-4e89-494a-9aad-3e46d5d971a9`)**
   - Cross-checked core specs, hand sizes, Seiko factory part codes, Diashock component codes (`011 210`, `014 317`, `014 363`, `014 364`, `014 365`), keyless/calendar codes, and typical 6309-7040/7049 diver exterior refs (`320W34GA00` Hardlex crystal, `0C3060B0A` caseback gasket, `OK0240` crown ref family).
   - **Key correction integrated:** Verified that unlike the newer Seiko 7S26 (which uses friction pins in a plastic spacer ring), the **Seiko 6309A uses side-facing dial foot holding screws (`022 761`) together with the dial holding ring / movement spacer (`884 931` / `884 007`)**.
   - **Key correction integrated:** Verified presence of the winding/keyless pinion (`0283 603`) in the 6309A keyless stack despite automatic-only operation (no connection to wind the mainspring barrel).
   - **Key correction integrated:** Verified separate click & integrated spring (`381 601`) and combined barrel & train wheel bridge (`0112 601`).
   - **Key nuance flagged:** Unlike the 7S26's separate 1st/2nd reduction wheels, public 6309A parts excerpts verify a single transmission wheel (`505 601`) inside the automatic framework (`839 601` / `193 601`).

2. **Sub-Agent 2 — Seiko 6309A Sequence Auditor (`09757b24-289a-4268-bbd4-5088040f63e5`)**
   - Cross-checked the complete teardown order and reverse rebuild checks (auto-only power let-down, Pos. 0 push-button detent stem release, rotor & Magic Lever removal, dial/hands, day disc C-clip `0963 300`, date ring maintaining plate/jumper, vintage plastic calendar driving wheels, keyless stack, balance cock, pallet fork, ratchet wheel RH screw `022 467`, combined barrel/train bridge, barrel/mainspring service, both Diashock settings).
   - **Key lubrication nuance integrated:** Distinguished **Moebius 8217 braking grease** on the inner barrel wall (for controlled automatic bridle slip) from light **Moebius 8200** along the mainspring blade.
   - **Key vintage pitfalls integrated:** Egg-shaped barrel arbor hole wear in unjeweled brass mainplate/bridge, brittle cracked teeth on aging plastic date driving wheels (`802 601`, `817 610`), worn Magic Lever pawl hooks (`831 611`), day disc C-clip launch hazard, and the 9:00 PM–3:00 AM quickset danger zone.

## 5. Honest Gaps & Unpublished Factory-Only Data
The following items could not be verified from non-copyrighted public sources and are transparently marked `"Unpublished factory ref"` or `dimensions: null` rather than guessed:
1. **11 parts with `"Unpublished factory ref"`:** Automatic device framework screws (`qty: 2`), pallet cock/bridge (`qty: 1`), mainplate (`qty: 1`), steady/locating pins (`qty: 4`), setting lever spring (`qty: 1`), dial (`qty: 1`), hour hand (`qty: 1`), minute hand (`qty: 1`), sweep seconds hand (`qty: 1`), screw-down caseback (`qty: 1`), and dial chapter ring (`qty: 1`).
2. **Exact full 17-jewel map:** Public parts excerpts confirm upper/lower center (`011 145/146`), transmission (`011 147/724`), lower third (`011 532`), upper/lower escape (`011 406`), upper/lower pallet (`011 503/723`), balance Diashock hole + cap jewels (`014 365` / `011 210`), and Magic Lever jewel (`831 611`), but the complete factory jewel chart is not published in full in public snippets.
3. **Screw thread directions beyond verified codes:** Ratchet wheel screw (`022 467`) and rotor screw (`022 458`) are verified standard RH threads; however, factory thread specs for every individual screw code are not universally published, so bench guidance explicitly cautions to test gently before applying torque on automatic reduction/framework screws.
4. **Separate barrel drum and barrel lid part numbers:** Supplied publicly as complete barrel (`205 613`); individual drum/lid refs are unpublished.
5. **Internal factory dimensions (65 entries `null`):** Pivot diameters, endshake tolerances, tooth counts, gear ratios, jewel bore/OD dimensions, and barrel arbor bore sizes for custom jeweling are unpublished and should be measured directly off the watch being serviced.
6. **Date Dial Guard A (`808 601`) screw count:** Service guides commonly cite 3 screws (`022 760`); verify exact count physically on the specific movement variant.

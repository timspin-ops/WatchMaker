# Miyota 9075 — Horological Technical Audit

**Caliber ID:** `miyota-9075`  
**Output JSON:** [miyota-9075.json](file:///c:/Users/timsp/OneDrive/Desktop/WatchMaker/PalletAndPinion/Resources/Calibers/miyota-9075.json)  
**Compatibility Framing:** Compatible with Miyota 9075 true/flyer GMT automatic architecture (independent reference).  
**Legal / IP Note:** Zero copyrighted manufacturer PDFs, diagrams, logos, or prose were copied. Only factual public horological specifications, dimensions, and part reference numbers are cited; all instructions, cautions, hints, bench tips, and troubleshooting notes are original wording.

---

## 1. Exact JSON Validation & Counts

Validated with Python (`strict UTF-8`, zero BOM, exact Swift `Codable` schema, valid enum values, sequential `order` `1..23`, zero forbidden `stepNumber` fields):

| Metric | Count |
|---|---|
| File size | **76,065 bytes** |
| Part entries (`parts[]`) | **84** |
| Total physical quantity sum (`sum(quantity)`) | **117** |
| Exact screw count (`imageName == "PartScrew"`) | **24** *(22 movement/dial screws + 2 casing clamp screws)* |
| Teardown & rebuild steps (`steps[]`) | **23** *(sequential `order` 1..23)* |
| Troubleshooting entries (`troubleshooting[]`) | **8** |

### Physical Quantity Breakdown by Sub-Assembly
| `subAssembly` | Total Physical Qty |
|---|---|
| `rotor` | 11 |
| `balance` | 12 |
| `pallet` | 3 |
| `geartrain` | 20 |
| `keylessCalendar` | 35 |
| `mainplate` | 36 |
| **Total** | **117** |

### Exact `layer3D` Configuration
- `hasRotor`: `true`
- `hasChronograph`: `false`
- `hasCalendar`: `true`
- `hasDayWheel`: `false`
- `hasGMTHand`: `true`
- `radiusScale`: `0.93`
- `thicknessScale`: `0.96`
- `finish`: `"nickel"`

---

## 2. Independent Sub-Agent Verification Runs

Two independent `horological_researcher` sub-agents were spawned and awaited before finalizing both output files:

1. **BOM & Spec Auditor (`521647a7-717d-4df5-81cc-9aca6cf7e1c0`)**
   - Verified official baseline specifications: **26.00 mm** overall Ø (25.60 mm casing Ø), **4.92 mm** height, **24 jewels**, **28,800 vph (4 Hz)**, **~42 h** power reserve, **51°** lift angle, **Tap 10 (0.90 mm)** stem (`065-A05`), unidirectional **CW** winding via 7-ball-bearing rotor (`119-B38`, **NO** Seiko Magic Lever).
   - Verified exact **Miyota 9075 hand hole sizes** (distinct from Seiko NH34):
     - 24h GMT hand: **Ø 2.00 mm** *(lowest in stack; NH34 is 2.20 mm)*
     - Local jumping Hour hand (12h): **Ø 1.50 mm**
     - Minute hand: **Ø 1.00 mm** *(NH34 is 0.89–0.90 mm)*
     - Sweep Seconds hand: **Ø 0.17 mm** *(top of stack)*
   - Verified **30+ official Miyota 9075 part reference codes** from public `miyotamovement.com` parts lists and supply catalogs (including `119-B38`, `923-999`, `701-J09`, `713-167`, `719-068`, `350-055`, `075-B43`, `087-C22`, `087-C23`, `087-A72`, `109-893`, `108-P7XX`, `293-A53`, `072-A07`, `079-A00`, `059-805`, `060-551`, `903-A15`, `065-A05`, `064-991`, `071-995`, `067-995`, `077-996`, `257-152`, `269-402`, `028-A57`, `012-A43`, `023-A65`, `001-992`, `058-502`, `032-991`, `035-702`, `708-091`, `039-993`, `710-204`, `212-B12`, `929-808`).
   - Flagged commonly omitted parts integrated into our BOM: **side-edge dial fixing screws (`929-808` ×2)**, **metal dial spacer (`212-B12`)**, **minute wheel guard (`079-A00`)**, **both upper & lower Parashock circular springs and cap/hole jewels**, **tiny loose GMT click & click spring** under the `350-055` cover plate, and **zero quickset date** architecture.

2. **Service Sequence Auditor (`30c7b47f-27e8-4286-81d8-e068cb90e51a`)**
   - Verified safe real-world teardown order: caseback/gasket → **stem release in Pos. 0** → uncasing → **remove 3-screw rotor & slim auto bridge early** to expose ratchet/click for **safe controlled mainspring let-down** before hands/train → hands top-to-bottom (`0.17` → `1.00` → `1.50` → `2.00 mm`) → **loosen lateral `929-808` screws only 1–2 turns** → dial & spacer → overlapping calendar plates → date jumper (eye-protection caution) & date disc → **double-toothed hour wheel (`350-055`) & tiny loose click/spring caution** → 24h GMT & intermediate corrector wheels → minute wheel guard, minute wheel, cannon pinion → keyless works & operating lever → balance bridge/complete + hacking brake lever inspection → **both** Parashock jewel sets (hand-clean only) → pallet fork & bridge → combined barrel & train bridge (`701-J09`) → train wheels → barrel/mainspring/ratchet/crown/click → bare mainplate pegging → reverse rebuild & timegrapher check at **51°**.
   - Verified Moebius bench lubrication mapping (`9010`, `HP-1300`, `9415`, `9504`, `8217`/`8200`) and strict **Hand Clean Only — No Ultrasonic!** rules.
   - Added 8 Miyota 9075-specific troubleshooting entries covering jumping-hour backlash, date midnight alignment, loose `350-055` click launch, normal CW/CCW rotor whir, hacking brake lever `269-402`, Pos. 0 stem release mistake, Parashock orientation, and NH34 hand mismatch.

### Key Fixes Applied After Verification
- Split casing clamps and casing clamp screws into two separate BOM rows (`miyota-9075-case-clamps`, `PartMainplate`, qty 2; `miyota-9075-case-clamp-screws`, `PartScrew`, qty 2) so `screwCountApprox` reflects **exact** screw count (`24`) with zero non-screw inflation.
- Aligned jewel accounting strictly to **24 jewels**: `4` Parashock jewels (`upper cap + upper hole + lower cap + lower hole`) + `20` non-Parashock jewels (including pallet stones, roller/impulse jewel, and train/auto pivot jewels) = **24 total**.

---

## 3. Honest Gaps & Unverified Factory-Only Items

No dimensions or OEM part numbers were fabricated. The following remain marked `null` or explicitly flagged as unverified in `miyota-9075.json`:

1. **Per-jewel factory schematic:** Miyota publicly rates both Cal. 9015 and Cal. 9075 at **24 jewels**, but does not publish a jewel-by-jewel diagram. Added GMT jumping-hour wheels share pivots/bushings rather than adding jewels.
2. **Individual OEM part suffixes not confirmed in indexed public snippets:**
   - Automatic winding bridge, automatic reduction/transmission/intermediate wheels, third wheel, crown wheel core, mainplate.
   - Winding pinion (`063-xxx` suffix unverified).
   - Separate loose click & click spring resting under the `350-055` cover plate.
   - Specific individual screw reference numbers for automatic bridge, balance bridge, pallet bridge, barrel/train bridge, ratchet wheel, crown wheel, click, minute wheel guard, calendar plates, date jumper, and setting lever spring.
   - Exact movement holder/spacer ref (`500-0000M` noted in secondary guide; marked unverified).
   - Upper & lower Parashock springs, cap jewels, and hole jewels.
3. **Factory-only micro-dimensions marked `null`:** Exact thread pitch/lengths of individual screws, rotor outer bearing race Ø, exact per-hand vertical step heights (total stack ~2.70 mm and stem height 2.55 mm cited from public summaries; confirm against official CAD drawing before custom machining), and exact anchor-side note for hacking brake lever (`269-402`) during bridge lift.
4. **Rotor screw quantity (`923-999`):** Confirmed `923-999` part number and standard 3-screw Miyota 9000-series triangle mount; verify qty `= 3` visually on the exploded PDF.
5. **Factory lubrication codes:** Miyota publishes proprietary AO-Oil/AO-Grease designations; `miyota-9075.json` provides standard watchmaker bench equivalents (Moebius `9010`, `HP-1300`, `9415`, `9504`, `8217`/`8200`).

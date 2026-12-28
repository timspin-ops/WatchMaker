# WatchBench — Full Movement Expansion Plan (Ordered by Popularity)

Every caliber added follows our **multi-agent specialist audit pipeline**:
1. Dedicated `caliber-specialist` agent per movement writing:
   - `PalletAndPinion/Resources/Calibers/<caliber_id>.json` (full unbundled BOM, zero fabricated dimensions — `null` where factory-only, sequential `order: 1..N`, zero `stepNumber`).
   - `PalletAndPinion/Resources/Calibers/<caliber_id>_AUDIT.md` (independent BOM + teardown sequence verification, exact screw/jewel math, transparent gaps).
2. Each specialist spawns **2–3 independent `research` sub-agents** (BOM/jewel audit, teardown sequence audit, and for chronographs a dedicated chrono-module audit).
3. Merge all JSONs into `calibers.json`, run strict Swift `Codable` + enum + cross-sibling consistency checks, update `CaliberSceneRouter` slim height-to-diameter ratio & stem-release detent rule.

---

## Completed Foundation (ALL 5 Waves — 35 Calibers Live!)
- **Wave 0 (10):** `eta-6497-1` · `tmi-nh35a` · `tmi-nh36a` · `tmi-nh34a` · `miyota-8215` · `miyota-9015` · `eta-2824-sw200` · `seiko-7s26` · `seiko-4r36` · `valjoux-7750`
- **Wave 1 (5):** `eta-2892-a2` · `eta-2836-2` · `seiko-6r15` · `miyota-9039` · `eta-6498-1`
- **Wave 2 (5):** `miyota-9075` · `eta-2893-2` · `eta-7001` · `miyota-8205` · `seiko-7s36`
- **Wave 3 (5):** `seagull-st1901` · `orient-f6922` · `pt5000` · `seagull-st3600` · `vostok-2416b`
- **Wave 4 (5):** `sellita-sw500` · `eta-2894-2` · `ronda-r150` · `soprod-m100` · `miyota-8315`
- **Wave 5 (5):** `seiko-6309` · `as-1130` · `landeron-48` · `valjoux-72` · `omega-565`
- **Totals:** `3,149` part entries · `4,153` physical pieces · `901` screws · `708` sequential steps.

---

## Wave 1 — COMPLETED ✅ (All 5 Merged & Validated)
1. **`eta-2892-a2`** — ETA 2892-A2 / Sellita SW300-1 (slim luxury Swiss auto, 21J/25J, 3.60 mm)
2. **`eta-2836-2`** — ETA 2836-2 / Sellita SW220-1 (day-date Swiss workhorse, 25J/26J)
3. **`seiko-6r15`** — Seiko 6R15 / NE15 / 6R35 (mid-tier Spron 510 upgrade over 4R35, 23J/24J)
4. **`miyota-9039`** — Miyota 9039 / 9019 (slim no-date hi-beat, 24J, 3.90 mm)
5. **`eta-6498-1`** — Unitas / ETA 6498-1 (6 o'clock small-seconds twin to 6497-1, 17J)

## Wave 2 — COMPLETED ✅ (All 5 Merged & Validated)
6. **`miyota-9075`** — Miyota 9075 (accessible flyer/true GMT, 24J, 28,800 vph)
7. **`eta-2893-2`** — ETA 2893-2 / Sellita SW330-2 (Swiss caller GMT, 21J/25J)
8. **`eta-7001`** — ETA / Peseux 7001 (ultra-thin 2.50 mm dress manual-wind, 17J)
9. **`miyota-8205`** — Miyota 8205 / 820A (classic day-date workhorse, 21J)
10. **`seiko-7s36`** — Seiko 7S36 (23J sibling to 7S26)

## Wave 3 — COMPLETED ✅ (All 5 Merged & Validated)
11. **`seagull-st1901`** — Seagull ST1901 (classic column-wheel manual chronograph, 21J — Venus 175 lineage)
12. **`orient-f6922`** — Orient F6922 (hacking/hand-winding day-date in-house auto, 22J)
13. **`pt5000`** — HKPT PT5000 (2824-2 architecture clone, 25J — differences & interchangeability)
14. **`seagull-st3600`** — Seagull ST3600 (6497-1 architecture beginner bench favorite, 17J)
15. **`vostok-2416b`** — Vostok 2416B (unique Russian auto date, 31J, indirect seconds & slip-spring layout)

## Wave 4 — COMPLETED ✅ (All 5 Merged & Validated)
16. **`sellita-sw500`** — Sellita SW500 / SW510 (7750-family chronograph, 25J/27J)
17. **`eta-2894-2`** — ETA 2894-2 (modular Dubois-Dépraz-style thin chrono, 37J)
18. **`ronda-r150`** — Ronda R150 (modern Swiss alternative auto, 25J)
19. **`soprod-m100`** — Soprod M100 (modern Swiss A10/4L25 architecture, 25J)
20. **`miyota-8315`** — Miyota 8315 (60h power-reserve upgraded 8-series, 21J)

## Wave 5 — COMPLETED ✅ (All 5 Merged & Validated)
21. **`seiko-6309`** — Seiko 6309A (iconic vintage diver auto day-date, 17J)
22. **`as-1130`** — A. Schild AS 1130 "Wehrmachtswerk" (classic vintage manual, 17J)
23. **`landeron-48`** — Landeron 48 / 248 (cam-switched vintage chronograph, 17J)
24. **`valjoux-72`** — Valjoux 72 (legendary column-wheel 3-register vintage chrono, 17J)
25. **`omega-565`** — Omega Cal. 565 (reference vintage quick-set pull-crown auto, 24J)

---

## Companion 3D Backlog Track
- **Dynamic BOM-backed 3D bench mode:** Replace the static 53-node `MovementPieceID` enum in `WatchmakerSceneBuilder.swift` with a data-driven list generated directly from `caliber.parts` so every single part/screw/clip/pin/spring in the `880`-entry catalog is individually tracked and checkable in the 3D teardown & rebuild workflow.
- **Unique 3D part silhouettes (`IndividualPart3DView`):** Maintain distinct procedural shapes (hands, washers, clamps, pins, chatons, endstones, Lyre/Parashock springs, cams, hammers, clicks, yokes, day/date discs, barrel lids, mainsprings) with zero accidental fallbacks to a generic bridge mesh.
- **Optional custom `.usdz` CAD imports:** Evaluate bespoke non-copyrighted CAD meshes for flagship calibers (`6497-1`, `NH35A`, `2824-2`, `7750`).

# Prompt to paste into a NEW chat (WatchBench: one agent per movement)

Copy everything in the box below into a fresh chat. Use High reasoning effort.

---

```
You are the lead on the WatchBench 3D accuracy program. Workspace: c:\Users\timsp\OneDrive\Desktop\WatchMaker.

STEP 0 (do this first, do not skip): read cad/qa/HANDOFF.md, cad/qa/PIPELINE.md, cad/qa/DOC_SOURCES.md, cad/qa/VALJOUX_7750_REBUILD_WORK_ORDER.md, cad/qa/NH35A_CALIPER_SHEET.md, cad/qa/verification_manifest.json. They hold the full state. Use `python3.13` on Windows (never bare `python`).

GOAL
Make every movement's 3D model (PalletAndPinion/Resources/Web3D/<caliber>.glb, exported from Blender) as accurate, complete and error-free as an AI can get it, and never let the app claim more accuracy than has been measured. Watchmakers will trust this, so honesty beats polish.

HARD RULES
- Never fabricate dimensions. Every number must come from a cited source (document + page, or a user caliper measurement). If a source is missing, record "unverified" and ask the user for the document/measurement; do not guess.
- Never hand-edit a GLB. Fix the Blender/Build123d source, re-export, re-audit. Confirm which source file really produces each GLB (the Valjoux GLB is 8.30 mm tall but cad/valjoux_7750_v2_cad.py yields 4.37 mm, so the real source is probably a .blend). If the true source cannot be found or edited, report it and stop for that caliber.
- Do not change UI quality claims or verification tiers unless cad/qa/verification_manifest.json gates justify it (scripts/validate_manifest.py must pass).
- Do not commit or push. Do not put third-party PDFs in the repo. Do not kill or close any CAD app.
- Dark recess walls, counterbores, and pressed-in jewel chatons are cosmetic, not removable parts; keep them bonded to their host.

ORCHESTRATION
Spin up one subagent per caliber that has its own GLB (14): valjoux-7750, tmi-nh35a, eta-2824-sw200, eta-2892-a2, eta-6497-1, eta-6498-1, eta-7001, miyota-8215, miyota-9015, as-1130, omega-565, valjoux-72, seagull-st1901, vostok-2416b. Run them in batches of ~4 so they do not collide on shared files (viewer.html, screw_catalog.json, manifest): agents only edit their own caliber's Blender source/CAD script/audit outputs/manifest entry and screw_catalog block, and send viewer.html change requests to you, the lead, who applies them serially. Start with tmi-nh35a and valjoux-7750.
Then handle the 21 shared-base calibers (see familyBaseMap in PalletAndPinion/Views/WatchGLBViewer.swift): decide per caliber whether it needs its own GLB or keeps an honest "representative base" warning. Do not claim they are accurate.

PER-CALIBER AGENT TASKS (in order; report after each)
1. PROVENANCE: find the real Blender/Build123d source of the GLB; list generator, scripts, .blend.
2. SOURCES: obtain the official technical communication / parts sheet. Candidate domains are in DOC_SOURCES.md (unverified). If you cannot fetch it, stop and request it from the user with the exact document name. Record dimensions (outer diameter, total height and its datum, stem height, hand heights, screw refs, jewel count) with page citations.
3. HEIGHT DATUM: resolve the known disagreement (NH35A GLB 7.43 mm vs ~5.32 mm quoted; Miyota 9015 6.27 mm vs ~3.90 mm quoted). Define the datum (movement only, with rotor, with dial side) and make model and app spec line agree.
4. REST STATE: run `python3.13 scripts/audit_rest_gaps.py`. Bridges/cocks float 0.2-2.8 mm above the mainplate at 0% explode and most models have no pillars. Seat each bridge on real pillars/feet or lower it to its true seat height so the unexploded movement looks assembled.
5. Z-STACK / CLEARANCE: `python3.13 scripts/run_fleet_audit.py`. Drive to zero floating parts and zero real teardown-sweep conflicts (each part's +Y removal path clear of parts not yet removed) or correct the teardown order in PalletAndPinion/Views/WatchmakerSceneBuilder.swift to match the real service sequence. Valjoux: bridge 8500 must sit above runner wheels 8000/8020/8062 and jewel placement must match the sheet.
6. COMPLETENESS: compare the GLB part list with PalletAndPinion/Resources/Calibers/<caliber>.json (parts/steps). List every real part missing from the model (dial side, calendar, keyless works, hands, rotor, shock springs, screws with shanks), and model them from sourced dimensions. Fix wrong placements (e.g. Valjoux stem and pushers at Z=0).
7. SCREWS: rebuild the caliber's block in PalletAndPinion/Resources/screw_catalog.json (diameter, height, finish, handedness, quantity, correct ETA/manufacturer ref and role) from sources or user measurements only. Remove placeholder values and fix mislabels (e.g. 58200 is the blocking lever screw; reset hammer is 58220).
8. VIEWER MAPPING: verify every mesh name maps to the right piece key and explode tier; jewels and counterbores move with their host. Send viewer.html patches to the lead.
9. VERIFY: re-export GLB, run audits against baseline (`--baseline cad/audits/fleet_baseline.json`), render orthographic views (dial side, movement side, cross-section) and actually look at them; overlay against the official drawing where legally available.
10. MANIFEST: update that caliber's gates in cad/qa/verification_manifest.json with evidence. Only mark G2 pass if the overlay check was really done, G3 only with user caliper data, G4 only with a named watchmaker review. Run scripts/validate_manifest.py.

USER-ONLY ITEMS (ask the user, do not attempt)
- Official technical documents that cannot be fetched (login-gated or unclear copyright).
- Caliper/micrometer measurements on donor movements (start with NH35A using cad/qa/NH35A_CALIPER_SHEET.md).
- Watchmaker review (G4).
- Building and testing in Xcode/TestFlight. Earlier changes this session are untested: camera ghost overlay and low-latency stream (Services/CameraControllerService.swift, Views/CameraControllerView.swift), screw lineup (Views/ScrewTrayGuide.swift, PieceByPieceBenchView.swift), verification badge (Views/VerificationTierBadge.swift), viewer.html explode fixes, photo-traced label fix.

FINAL REPORT (from the lead, after each batch)
A table per caliber: source found (Y/N), height datum resolved, rest gaps before/after, floating parts before/after, conflicts before/after, missing parts remaining, screw block status, gates passed, current tier. State plainly what is still unverified. Update cad/qa/HANDOFF.md at the end.

Begin with STEP 0, then show me the plan and the first batch (tmi-nh35a, valjoux-7750, eta-2824-sw200, miyota-9015) before spawning agents.
```

---

## Before you paste it
- Have ready (or be ready to find): the TMI NH3 technical guide PDF, an official ETA 7750 technical communication, and a donor NH35A with a micrometer. Without those, agents can only report gaps, not fix dimensions.
- Use a new chat with High reasoning effort.
- Expect agents to stop and ask for documents; that is intended.

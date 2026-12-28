# WatchBench — Post-v1.0 Roadmap

## v1.1 — iPad Bench Controller + iPhone Overhead Macro Camera (Peer-to-Peer)
See [CAMERA_CONTROLLER_PLAN.md](CAMERA_CONTROLLER_PLAN.md) for the full architecture, iPad landscape & 2nd iPhone wireframes, `MultipeerConnectivity` control protocol, Ghost Overlay workflow, and 4-phase implementation plan.
- **Transport:** 100% offline peer-to-peer via Apple `MultipeerConnectivity` (no backend, no accounts).
- **iPhone role:** Suspended over the watch on a gooseneck arm, streaming live macro camera frames (`AVCaptureSession`).
- **iPad role:** Big-screen bench guide displaying:
  - Live macro feed with semi-transparent alignment ghost overlays matching the active teardown/rebuild step.
  - Remote **Snap Photo**, **Record Clip**, **Torch / Focus / Exposure**, and **Macro Zoom** controls (never bump the suspended iPhone).
  - Tap-to-pin numbered screw markers directly on the iPad screen.
- **Optional Podcast / Streaming Mode:** Clean HDMI/AirPlay output or RTMP export overlay (caliber name, active step, live torque/oil cue) for watch repair creators & podcasters.

## v1.3 — Full Movement Catalog Expansion (25+ More Calibers)
See [MOVEMENT_EXPANSION_PLAN.md](MOVEMENT_EXPANSION_PLAN.md) for the complete 5-wave popularity-ordered expansion plan (ETA 2892-A2, 2836-2, Seiko 6R15/6R35, Miyota 9039/9075, ST1901 chrono, Orient F6922, Vostok 2416B, vintage AS 1130/Landeron 48/Valjoux 72, and more) using the multi-agent specialist audit pipeline.

## v1.4 — Dynamic BOM-Backed 3D Teardown
- Replace the static 53-node `MovementPieceID` enum in `WatchmakerSceneBuilder.swift` with a dynamic per-caliber piece graph driven directly by `caliber.parts`, keeping 1:1 parity between the 3D bench checklist and every single audited BOM part.

## v1.2 — Caliber-Exact Tech Sheet Nuances
- Differentiate **push-detent stem release** (`NH35/36/34`, `Seiko 7S26/4R36`, `Miyota 8215/9015`) vs. **threaded setting lever screw** (`Unitas 6497-1`, `ETA 2824-2`, `Valjoux 7750`).
- Reorder **Shock Lyre Spring & Endstone** service strictly *after* Balance Complete removal.
- Add **Unwind Mainspring** as the explicit gated Step #0 inside the 3D Bench view.
- Evaluate importing royalty-free/custom `.usdz` CAD meshes for flagship calibers.

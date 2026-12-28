# WatchBench — Post-v1.0 Roadmap

## v1.1 — iPad Bench Controller + iPhone Overhead Macro Camera (Peer-to-Peer)
- **Transport:** 100% offline peer-to-peer via Apple `MultipeerConnectivity` (no backend, no accounts).
- **iPhone role:** Suspended over the watch on a gooseneck arm, streaming live macro camera frames (`AVCaptureSession`).
- **iPad role:** Big-screen bench guide displaying:
  - Live macro feed with semi-transparent alignment ghost overlays matching the active teardown/rebuild step.
  - Remote **Snap Photo**, **Record Clip**, **Torch / Focus / Exposure**, and **Macro Zoom** controls (never bump the suspended iPhone).
  - Tap-to-pin numbered screw markers directly on the iPad screen.
- **Optional Podcast / Streaming Mode:** Clean HDMI/AirPlay output or RTMP export overlay (caliber name, active step, live torque/oil cue) for watch repair creators & podcasters.

## v1.2 — Caliber-Exact Tech Sheet Nuances
- Differentiate **push-detent stem release** (`NH35/36/34`, `Seiko 7S26/4R36`, `Miyota 8215/9015`) vs. **threaded setting lever screw** (`Unitas 6497-1`, `ETA 2824-2`, `Valjoux 7750`).
- Reorder **Shock Lyre Spring & Endstone** service strictly *after* Balance Complete removal.
- Add **Unwind Mainspring** as the explicit gated Step #0 inside the 3D Bench view.
- Evaluate importing royalty-free/custom `.usdz` CAD meshes for flagship calibers.

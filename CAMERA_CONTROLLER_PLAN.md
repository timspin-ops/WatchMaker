# WatchBench — iPad & 2nd iPhone Camera Controller Plan

A **100% offline, zero-backend, peer-to-peer** dual-device bench setup: mount **iPhone A** overhead on a gooseneck/arm as a hands-free macro camera, and use an **iPad** (or **2nd iPhone**) as your live **Controller, Guide & Overlay Monitor**.

---

## 1. Architecture (Zero Backend, Offline-First)
- **Discovery & Pairing:** Apple `MultipeerConnectivity` (`serviceType: "watchbench-cam"`), local Wi-Fi or peer-to-peer Bluetooth/AWDL — works with no internet connection and no accounts.
- **Video Transport:** `AVCaptureSession` (macro wide/ultra-wide camera) → H.264/HEVC low-latency frame chunks or `CMSampleBuffer` JPEG thumbnails over `MCSession` stream/data channel.
- **Control Channel:** Lightweight JSON command messages (`snapPhoto`, `startRecording`, `stopRecording`, `setTorch(Bool)`, `setZoom(Float)`, `setExposure(Float)`, `setFocusLocked(Bool)`, `addPin(x, y, label)`, `syncStep(caliberID, mode, stepOrder)`).
- **Local Storage:** Full-resolution macro photos & clips are captured directly on the camera iPhone, copied on-device to the controller iPad's Documents folder (`BenchSession`), and linked to the exact teardown/rebuild step.

---

## 2. iPad Landscape Layout (Primary Bench Mode)
Designed so a watchmaker with tweezers in both hands can see **everything at a glance without touching the suspended camera**:

```
┌──────────────────────────────────────────────┬─────────────────────────┐
│                                              │  CALIBER & MODE         │
│                                              │  NH35A · Teardown 6/18  │
│            LIVE MACRO CAMERA FEED            ├─────────────────────────┤
│          (65% width · full height)           │  ACTIVE STEP            │
│                                              │  Remove Balance Cock    │
│      [ Semi-transparent Ghost Overlay ]      │  Screw & Balance Wheel  │
│          (numbered pins ① ② ③)              ├─────────────────────────┤
│                                              │  TOOL: 1.00 mm blade    │
│                                              │  TORQUE: ~0.6 N·cm snug │
│                                              │  OIL: 9010 cap jewel    │
│                                              │  HINT: [ Show Hint ]    │
│                                              ├─────────────────────────┤
│  [Snap] [Rec] [Torch] [1× 2× 3×] [Ghost 40%] │  [ ← Prev ]  [ Next → ] │
├──────────────────────────────────────────────┴─────────────────────────┤
│  PINNED STEP STRIP:  [Step 1] [Step 2] [Step 3] [Step 4] [Step 5] ...  │
└────────────────────────────────────────────────────────────────────────┘
```

### Key iPad Ergonomics
- **Large high-contrast typography** (readable from arm's length at the bench).
- **Zero accidental taps:** Destructive actions (`Reset`, `Delete Photo`) require confirm; primary controls (`Snap`, `Next Step`, `Torch`, `Hint`) are large 56pt+ targets.
- **Ghost Overlay slider (`0%–100%`):** During **Rebuild**, overlays the user's own original teardown macro photo (with numbered pins!) transparently over the live camera feed so every screw, lever, and spring aligns dead-on before lowering the tweezers.
- **Tap-to-Pin directly on the iPad:** Tap any screw on the live/captured frame to drop a numbered marker (`①`, `②`, `③`) synced straight to that step's tray pocket (`Tray A1–C4`).

---

## 3. 2nd iPhone Layout (Compact Bench Mode)
When using a second iPhone instead of an iPad:
- **Top 55%:** Live macro feed with pinch-to-zoom, tap-to-pin, and floating `Snap` / `Torch` / `Ghost` pills.
- **Bottom 45%:** Compact scrollable Bench Cue card (Active Step, Tool, Torque, **Oiling Point**, Caution, Hint toggle, `Prev` / `Next` buttons).
- Supports Portrait on iPhone (respecting App Store orientation rules) while iPad uses full Landscape split layout.

---

## 4. Camera-Side (Mounted iPhone) Screen
- **Dimmed Battery-Saver Preview:** Shows only a minimal status pill (`CONNECTED TO iPAD · REC / LIVE`), live battery %, lens indicator, and a big **Unlock / Stop** button so the screen doesn't generate glare or waste battery overhead.
- Keeps `isIdleTimerDisabled = true` while streaming.

---

## 5. Optional Creator / Podcast Mode
- Clean **AirPlay / HDMI external display output** toggle that hides chrome and overlays only:
  - Caliber name & active step title
  - Current tool / torque / oiling cue
  - Optional live Timegrapher rate / beat-error ticker
- Ideal for filming watch repair tutorials, livestreams, and repair podcasts directly from the bench.

---

## 6. Phased Implementation Plan
1. **Phase 1 — Pairing & Control Channel (`~1 session`):** Build `BenchCameraSession.swift` using `MultipeerConnectivity` with Connect/Disconnect UI, `Torch`, `Zoom`, `Exposure`, and remote `Snap Photo` transfer.
2. **Phase 2 — Live Low-Latency Preview (`~1 session`):** Stream compressed `AVCaptureSession` frames from iPhone → iPad/2nd iPhone with minimal glass-to-glass latency and battery-dimmed camera screen.
3. **Phase 3 — Split-Screen Bench Guide & Ghost Overlay (`~1 session`):** Build `iPadCameraBenchView.swift` integrating the active step's Tool, Torque, **Oiling Point**, Hint, `Prev/Next`, tap-to-pin overlay, and Rebuild Ghost Overlay slider.
4. **Phase 4 — Video Clip Recording & Creator Overlay (`~1 session`):** Remote start/stop MP4 recording saved on the camera iPhone + clean external display overlay for tutorials/podcasts.

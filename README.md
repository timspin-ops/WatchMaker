# Pallet & Pinion

Offline-first, zero-backend, free-to-use **iOS 17+ SwiftUI Watch Repair & Mechanical Movement Guide**.

## Highlights
- **Interactive 3D Movement Viewer (SceneKit PBR):** Orbit 360°, pinch or slide to explode layers vertically, and tap sub-assemblies to jump straight to illustrated Part Cards.
- **10 Data-Driven Calibers (`calibers.json`):** ETA / Unitas 6497-1, TMI NH35A, NH36A, NH34A, Miyota 8215, Miyota 9015, ETA 2824-2 / SW200-1, Seiko 7S26, Seiko 4R36, and Valjoux / ETA 7750.
- **Original Artwork:** 100% original horology illustrations and opaque 1024×1024 RGB `AppIcon.png`.
- **Guided Teardown & Reverse Rebuild:** On-device macro photos with numbered pins, Ghost Overlay alignment camera, Tray `A1–C4` pocket tracking, cleaning baskets, oil cues, and end-shake checks.
- **Emergency HELP Rescue Mode:** Safety triage, visual loose-parts checklist, custom recovery rebuild order, and stuck-point troubleshooting.
- **CI & TestFlight:** XcodeGen (`project.yml`) + GitHub Actions (`macos-15-intel`) auto-selecting the newest installed Xcode and reading `MARKETING_VERSION` directly from `project.yml`.

## Local Setup (macOS)
```bash
brew install xcodegen
xcodegen generate
open PalletAndPinion.xcodeproj
```

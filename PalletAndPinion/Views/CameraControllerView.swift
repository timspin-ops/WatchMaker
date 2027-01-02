import SwiftUI
import UIKit

/// Peer-to-peer iPad ↔ iPhone Companion & Overhead Camera Bench (NO iPhone-to-iPhone):
/// - Auto-detects iPad vs iPhone and searches strictly for the opposite device class.
/// - Displays live discovered peers + clear Local Network / Camera permission diagnostics.
/// - iPad Landscape split bench uses the real WebGL 3D CAD viewer (`WatchGLBViewer`),
///   fixed drag-divider gesture, adjustable alignment overlay, and synced caliber selection.
struct CameraControllerView: View {
    @EnvironmentObject private var store: BenchStore
    @Environment(\.dismiss) private var dismiss
    @StateObject private var cam = CameraControllerService()

    @State private var selectedCaliberID: String = ""
    @State private var stepIndex: Int = 0
    @State private var explodeAmount: Double = 0.0
    @State private var resetToken: Int = 0

    @State private var inSplitBench = false

    // Fixed non-runaway split ratio dragging
    @State private var splitRatio: CGFloat = 0.54
    @GestureState private var dragDelta: CGFloat = 0

    enum CaptureSourceMode: String, CaseIterable, Identifiable {
        case both = "Both"
        case cameraOnly = "Camera"
        case modelOnly = "3D CAD"
        var id: String { rawValue }
    }
    @State private var captureMode: CaptureSourceMode = .both

    // Adjustable alignment overlay (handles off-angle overhead stands)
    @State private var showOverlayControls = false
    @State private var overlayOpacity: Double = 0.35
    @State private var overlayScale: Double = 1.0
    @State private var overlayRotation: Double = 0.0
    @State private var overlayTiltX: Double = 0.0
    @State private var overlayTiltY: Double = 0.0
    @State private var overlayOffset: CGSize = .zero

    private var activeCaliber: Caliber? {
        store.calibers.first(where: { $0.id == selectedCaliberID }) ?? store.calibers.first
    }

    var body: some View {
        NavigationStack {
            Group {
                if !inSplitBench {
                    pairingView
                } else if cam.myDevice == .iphone && cam.role == .camera {
                    cameraHostView
                } else if let cal = activeCaliber {
                    resizableSplitBench(for: cal)
                }
            }
            .benchBackdrop()
            .navigationTitle(inSplitBench ? (cam.role == .camera ? "iPhone Overhead Camera" : "iPad Dual Camera Bench") : "Connect \(cam.myDevice.peerTarget.label)")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    if inSplitBench {
                        Button("Pairing") {
                            cam.stop()
                            inSplitBench = false
                        }
                        .foregroundStyle(BenchTheme.brass)
                    }
                }
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") {
                        cam.stop()
                        dismiss()
                    }
                    .foregroundStyle(BenchTheme.brass)
                }
            }
            .onAppear {
                UIApplication.shared.isIdleTimerDisabled = true
                if selectedCaliberID.isEmpty {
                    selectedCaliberID = store.calibers.first?.id ?? ""
                }
                // Start opposite-device discovery automatically when opening!
                cam.startDiscovery()
            }
            .onChange(of: cam.state) { _, newState in
                if case .connected = newState {
                    inSplitBench = true
                }
            }
            .onChange(of: cam.syncedCaliberID) { _, newID in
                if let newID, store.calibers.contains(where: { $0.id == newID }) {
                    selectedCaliberID = newID
                    stepIndex = 0
                }
            }
            .onDisappear {
                UIApplication.shared.isIdleTimerDisabled = false
                cam.stop()
            }
        }
    }

    // MARK: - Clean iPad ↔ iPhone Pairing Screen (NO iPhone-to-iPhone!)
    private var pairingView: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                HStack(spacing: 12) {
                    Image(systemName: cam.myDevice == .ipad ? "ipad.landscape" : "iphone")
                        .font(.title2)
                        .foregroundStyle(BenchTheme.brassBright)
                        .frame(width: 48, height: 48)
                        .background(BenchTheme.slateSurface, in: Circle())
                    VStack(alignment: .leading, spacing: 3) {
                        Text("This device: \(cam.myDevice.label)")
                            .font(BenchTheme.displayTitle(20))
                            .foregroundStyle(BenchTheme.pearl)
                        Text("Looking strictly for a nearby \(cam.myDevice.peerTarget.label) (no iPhone-to-iPhone).")
                            .font(.caption)
                            .foregroundStyle(BenchTheme.pewter)
                    }
                }

                // Live discovery status banner
                VStack(alignment: .leading, spacing: 8) {
                    HStack(spacing: 8) {
                        if case .searching = cam.state {
                            ProgressView().tint(BenchTheme.brassBright).scaleEffect(0.85)
                        } else if case .error = cam.state {
                            Image(systemName: "exclamationmark.triangle.fill").foregroundStyle(BenchTheme.ruby)
                        } else {
                            Image(systemName: "dot.radiowaves.left.and.right").foregroundStyle(BenchTheme.emerald)
                        }
                        Text(cam.statusNote)
                            .font(.subheadline.weight(.medium))
                            .foregroundStyle(BenchTheme.pearl)
                            .fixedSize(horizontal: false, vertical: true)
                    }

                    if case .error = cam.state {
                        Button("Open iOS Settings") {
                            if let url = URL(string: UIApplication.openSettingsURLString) {
                                UIApplication.shared.open(url)
                            }
                        }
                        .font(.caption.weight(.bold))
                        .foregroundStyle(BenchTheme.brassBright)
                    }
                }
                .padding(14)
                .frame(maxWidth: .infinity, alignment: .leading)
                .benchCard(cornerRadius: 12, border: BenchTheme.brass.opacity(0.38))

                // Discovered opposite-type devices list
                if !cam.discoveredPeers.isEmpty {
                    Text("NEARBY \(cam.myDevice.peerTarget.label.uppercased())S")
                        .font(BenchTheme.monoSpec(9.5, weight: .bold))
                        .foregroundStyle(BenchTheme.brass)

                    VStack(spacing: 8) {
                        ForEach(cam.discoveredPeers) { peer in
                            Button {
                                HapticsManager.shared.detent(intensity: 0.45)
                                cam.connect(to: peer)
                            } label: {
                                HStack(spacing: 12) {
                                    Image(systemName: peer.deviceKind == "ipad" ? "ipad.landscape" : "iphone.rear.camera")
                                        .font(.title3)
                                        .foregroundStyle(BenchTheme.onAccent)
                                        .frame(width: 40, height: 40)
                                        .background(BenchTheme.brass, in: Circle())
                                    VStack(alignment: .leading, spacing: 2) {
                                        Text(peer.displayName)
                                            .font(.subheadline.weight(.semibold))
                                            .foregroundStyle(BenchTheme.pearl)
                                        Text("\(peer.deviceKind.uppercased()) · Tap to connect")
                                            .font(.caption2)
                                            .foregroundStyle(BenchTheme.emerald)
                                    }
                                    Spacer()
                                    Text("Connect")
                                        .font(.caption.weight(.bold))
                                        .foregroundStyle(BenchTheme.onAccent)
                                        .padding(.horizontal, 12).padding(.vertical, 6)
                                        .background(BenchTheme.emerald, in: Capsule())
                                }
                                .padding(12)
                                .benchCard(cornerRadius: 12, border: BenchTheme.emerald.opacity(0.5))
                            }
                            .buttonStyle(.plain)
                        }
                    }
                }

                // Helpful checklist when nothing is found yet
                VStack(alignment: .leading, spacing: 6) {
                    Text("WHY A DEVICE MIGHT NOT APPEAR")
                        .font(BenchTheme.monoSpec(9.0, weight: .bold))
                        .foregroundStyle(BenchTheme.brass)
                    Text("1. Both your iPad and iPhone need WatchBench open on this screen at the same time.")
                        .font(.caption).foregroundStyle(BenchTheme.pewter)
                    Text("2. Allow Local Network access for WatchBench on BOTH devices (iOS Settings → WatchBench → Local Network ON).")
                        .font(.caption).foregroundStyle(BenchTheme.pewter)
                    Text("3. Keep Wi-Fi and Bluetooth ON (some office/guest Wi-Fi routers block peer-to-peer Multipeer traffic; try turning Wi-Fi to personal hotspot or off so AWDL/Bluetooth pairs directly).")
                        .font(.caption).foregroundStyle(BenchTheme.pewter)
                }
                .padding(14)
                .benchCard(cornerRadius: 12)

                HStack(spacing: 10) {
                    Button {
                        HapticsManager.shared.detent(intensity: 0.45)
                        cam.startDiscovery()
                    } label: {
                        Label("Rescan", systemImage: "arrow.clockwise")
                            .font(.subheadline.weight(.bold))
                            .foregroundStyle(BenchTheme.onAccent)
                            .frame(maxWidth: .infinity)
                            .frame(height: 48)
                            .background(BenchTheme.brass, in: RoundedRectangle(cornerRadius: 12))
                    }

                    Button {
                        HapticsManager.shared.detent(intensity: 0.45)
                        cam.startDemoMode()
                        inSplitBench = true
                    } label: {
                        Label("Demo Split View", systemImage: "sparkles.tv")
                            .font(.subheadline.weight(.semibold))
                            .foregroundStyle(BenchTheme.pearl)
                            .frame(maxWidth: .infinity)
                            .frame(height: 48)
                            .benchCard(cornerRadius: 12, border: BenchTheme.emerald.opacity(0.55))
                    }
                }
            }
            .padding(20)
        }
    }

    // MARK: - Dimmed Overhead Camera Screen (iPhone — controlled remotely by iPad!)
    private var cameraHostView: some View {
        ZStack {
            Color.black.ignoresSafeArea()
            if let img = cam.latestFrame {
                Image(uiImage: img)
                    .resizable()
                    .scaledToFit()
                    .opacity(0.45)
            }
            VStack(spacing: 14) {
                Label(cam.statusNote, systemImage: cam.isCameraStreaming ? "video.fill" : "video.slash")
                    .font(.subheadline.weight(.semibold))
                    .foregroundStyle(cam.isCameraStreaming ? BenchTheme.emerald : BenchTheme.amberWarn)
                    .padding(.horizontal, 14)
                    .padding(.vertical, 8)
                    .background(BenchTheme.obsidian.opacity(0.88), in: Capsule())

                Text("Controlled by iPad · Light: \(cam.torchOn ? "ON" : "OFF") · Zoom: \(String(format: "%.1f×", cam.zoomFactor))")
                    .font(BenchTheme.monoSpec(10.5, weight: .semibold))
                    .foregroundStyle(BenchTheme.brassBright)
                    .padding(.horizontal, 12).padding(.vertical, 6)
                    .background(BenchTheme.obsidian.opacity(0.75), in: Capsule())

                if let err = cam.cameraError {
                    Text(err)
                        .font(.caption)
                        .foregroundStyle(BenchTheme.ruby)
                        .multilineTextAlignment(.center)
                        .padding(.horizontal, 24)
                } else {
                    Text("Screen dimmed to save battery & reduce glare overhead.")
                        .font(.caption)
                        .foregroundStyle(BenchTheme.pewter)
                }

                HStack(spacing: 12) {
                    Button(cam.isCameraStreaming ? "Pause Cam" : "Start Cam") {
                        if cam.isCameraStreaming { cam.stopLocalCapture() } else { cam.startLocalCapture() }
                    }
                    .buttonStyle(.bordered)
                    .tint(BenchTheme.pearl)

                    Button("Disconnect") {
                        cam.stop()
                        inSplitBench = false
                    }
                    .buttonStyle(.bordered)
                    .tint(BenchTheme.ruby)
                }
            }
        }
    }

    // MARK: - Full-Screen Resizable Split Bench (Side-by-Side Landscape, Stacked Portrait!)
    private func resizableSplitBench(for cal: Caliber) -> some View {
        GeometryReader { geo in
            let isLandscape = geo.size.width > geo.size.height
            let barThickness: CGFloat = 18
            let headerH: CGFloat = isLandscape ? 52 : 84
            let bodyH = max(geo.size.height - headerH, 200)
            let total = isLandscape ? geo.size.width : bodyH
            let liveRatio = min(0.75, max(0.25, splitRatio + dragDelta / max(total, 1)))

            VStack(spacing: 0) {
                // iPad Controller Top Bar (always shows Light ON/OFF, Zoom, Snap & View Mode!)
                if isLandscape {
                    HStack(spacing: 10) {
                        Picker("Source", selection: $captureMode) {
                            ForEach(CaptureSourceMode.allCases) { m in
                                Text(m.rawValue).tag(m)
                            }
                        }
                        .pickerStyle(.segmented)
                        .frame(maxWidth: 240)

                        Button {
                            HapticsManager.shared.detent(intensity: 0.45)
                            cam.sendToggleTorch()
                        } label: {
                            Label(cam.torchOn ? "Light ON" : "Light OFF", systemImage: cam.torchOn ? "flashlight.on.fill" : "flashlight.off.fill")
                                .font(.caption.weight(.bold))
                                .foregroundStyle(cam.torchOn ? BenchTheme.onAccent : BenchTheme.pearl)
                                .padding(.horizontal, 12).padding(.vertical, 7)
                                .background(cam.torchOn ? BenchTheme.brassBright : BenchTheme.slateSurface, in: Capsule())
                        }
                        .disabled(!cam.remoteHasTorch && cam.state != .demo)

                        HStack(spacing: 6) {
                            Image(systemName: "magnifyingglass")
                                .font(.caption2.weight(.bold))
                                .foregroundStyle(BenchTheme.brassBright)
                            Slider(
                                value: Binding(
                                    get: { Double(cam.zoomFactor) },
                                    set: { cam.sendZoom(CGFloat($0), liveDrag: true) }
                                ),
                                in: Double(cam.minZoomFactor)...Double(max(cam.maxZoomFactor, cam.minZoomFactor + 0.5)),
                                onEditingChanged: { editing in
                                    if !editing { cam.sendZoom(cam.zoomFactor, liveDrag: false) }
                                }
                            )
                            .tint(BenchTheme.brassBright)
                            .frame(width: 120)
                            Text(String(format: "%.1f×", cam.zoomFactor))
                                .font(BenchTheme.monoSpec(10.0, weight: .bold))
                                .foregroundStyle(BenchTheme.brassBright)
                                .frame(width: 36, alignment: .trailing)
                        }
                        .padding(.horizontal, 10).padding(.vertical, 5)
                        .background(Color.black.opacity(0.35), in: Capsule())

                        Spacer()

                        Text(cam.statusNote)
                            .font(BenchTheme.monoSpec(8.8))
                            .foregroundStyle(cam.state == .demo ? BenchTheme.amberWarn : BenchTheme.emerald)
                            .lineLimit(1)

                        Button {
                            cam.sendSnapPhoto()
                        } label: {
                            Label("Snap", systemImage: "camera.fill")
                                .font(.caption.weight(.bold))
                                .foregroundStyle(BenchTheme.onAccent)
                                .padding(.horizontal, 12).padding(.vertical, 7)
                                .background(BenchTheme.brass, in: Capsule())
                        }
                    }
                    .padding(.horizontal, 12)
                    .frame(height: headerH)
                    .background(BenchTheme.obsidian.opacity(0.95))
                } else {
                    VStack(spacing: 6) {
                        HStack(spacing: 8) {
                            Picker("Source", selection: $captureMode) {
                                ForEach(CaptureSourceMode.allCases) { m in
                                    Text(m.rawValue).tag(m)
                                }
                            }
                            .pickerStyle(.segmented)

                            Button {
                                HapticsManager.shared.detent(intensity: 0.45)
                                cam.sendToggleTorch()
                            } label: {
                                Label(cam.torchOn ? "ON" : "Light", systemImage: cam.torchOn ? "flashlight.on.fill" : "flashlight.off.fill")
                                    .font(.caption2.weight(.bold))
                                    .foregroundStyle(cam.torchOn ? BenchTheme.onAccent : BenchTheme.pearl)
                                    .padding(.horizontal, 10).padding(.vertical, 6)
                                    .background(cam.torchOn ? BenchTheme.brassBright : BenchTheme.slateSurface, in: Capsule())
                            }
                            .disabled(!cam.remoteHasTorch && cam.state != .demo)

                            Button {
                                cam.sendSnapPhoto()
                            } label: {
                                Image(systemName: "camera.fill")
                                    .font(.caption.weight(.bold))
                                    .foregroundStyle(BenchTheme.onAccent)
                                    .padding(7)
                                    .background(BenchTheme.brass, in: Circle())
                            }
                        }

                        HStack(spacing: 8) {
                            Text("ZOOM")
                                .font(BenchTheme.monoSpec(8.8, weight: .bold))
                                .foregroundStyle(BenchTheme.brassBright)
                            Slider(
                                value: Binding(
                                    get: { Double(cam.zoomFactor) },
                                    set: { cam.sendZoom(CGFloat($0), liveDrag: true) }
                                ),
                                in: Double(cam.minZoomFactor)...Double(max(cam.maxZoomFactor, cam.minZoomFactor + 0.5)),
                                onEditingChanged: { editing in
                                    if !editing { cam.sendZoom(cam.zoomFactor, liveDrag: false) }
                                }
                            )
                            .tint(BenchTheme.brassBright)
                            Text(String(format: "%.1f×", cam.zoomFactor))
                                .font(BenchTheme.monoSpec(9.5, weight: .bold))
                                .foregroundStyle(BenchTheme.brassBright)
                                .frame(width: 34, alignment: .trailing)
                        }
                    }
                    .padding(.horizontal, 12)
                    .padding(.vertical, 6)
                    .frame(height: headerH)
                    .background(BenchTheme.obsidian.opacity(0.95))
                }

                if captureMode == .cameraOnly {
                    cameraPane(for: cal)
                        .frame(width: geo.size.width, height: bodyH)
                } else if captureMode == .modelOnly {
                    guideAnd3DPane(for: cal)
                        .frame(width: geo.size.width, height: bodyH)
                } else if isLandscape {
                    let leftW = (geo.size.width - barThickness) * liveRatio
                    let rightW = geo.size.width - barThickness - leftW
                    HStack(spacing: 0) {
                        cameraPane(for: cal)
                            .frame(width: leftW, height: bodyH)
                        dividerBar(isVertical: true, total: geo.size.width)
                        guideAnd3DPane(for: cal)
                            .frame(width: rightW, height: bodyH)
                    }
                } else {
                    let topH = (bodyH - barThickness) * liveRatio
                    let botH = bodyH - barThickness - topH
                    VStack(spacing: 0) {
                        cameraPane(for: cal)
                            .frame(width: geo.size.width, height: topH)
                        dividerBar(isVertical: false, total: bodyH)
                        guideAnd3DPane(for: cal)
                            .frame(width: geo.size.width, height: botH)
                    }
                }
            }
        }
    }

    private func dividerBar(isVertical: Bool, total: CGFloat) -> some View {
        ZStack {
            Rectangle().fill(BenchTheme.obsidian)
            RoundedRectangle(cornerRadius: 3)
                .fill(BenchTheme.brass)
                .frame(width: isVertical ? 5 : 54, height: isVertical ? 54 : 5)
        }
        .frame(width: isVertical ? 18 : nil, height: isVertical ? nil : 18)
        .contentShape(Rectangle())
        .gesture(
            DragGesture()
                .updating($dragDelta) { value, state, _ in
                    state = isVertical ? value.translation.width : value.translation.height
                }
                .onEnded { value in
                    let delta = isVertical ? value.translation.width : value.translation.height
                    splitRatio = min(0.75, max(0.25, splitRatio + delta / max(total, 1)))
                }
        )
    }

    // MARK: - Pane A: Live iPhone Camera Feed + Adjustable Alignment Overlay
    private func cameraPane(for cal: Caliber) -> some View {
        ZStack {
            Color(red: 0.04, green: 0.045, blue: 0.055)

            if let frame = cam.latestFrame {
                Image(uiImage: frame)
                    .resizable()
                    .scaledToFit()
            } else {
                VStack(spacing: 8) {
                    Image(CaliberHeroArt.imageName(for: cal))
                        .resizable()
                        .scaledToFit()
                        .padding(16)
                    Text(cam.state == .demo ? "DEMO BENCH FEED · \(cal.name.uppercased())" : "WAITING FOR IPHONE CAMERA STREAM...")
                        .font(BenchTheme.monoSpec(9.5, weight: .bold))
                        .foregroundStyle(BenchTheme.brass)
                }
            }

            if showOverlayControls || (overlayOpacity > 0.01 && (cam.lastSnapshot != nil || cam.state == .demo)) {
                if let snap = cam.lastSnapshot {
                    Image(uiImage: snap)
                        .resizable()
                        .scaledToFit()
                        .opacity(overlayOpacity)
                        .scaleEffect(overlayScale)
                        .rotationEffect(.degrees(overlayRotation))
                        .rotation3DEffect(.degrees(overlayTiltX), axis: (x: 1, y: 0, z: 0))
                        .rotation3DEffect(.degrees(overlayTiltY), axis: (x: 0, y: 1, z: 0))
                        .offset(overlayOffset)
                        .allowsHitTesting(showOverlayControls)
                        .gesture(DragGesture().onChanged { v in overlayOffset = v.translation })
                } else {
                    // Fallback reference ghost overlay when connected without a frozen snapshot yet
                    Image(CaliberHeroArt.imageName(for: cal))
                        .resizable()
                        .scaledToFit()
                        .opacity(overlayOpacity)
                        .scaleEffect(overlayScale)
                        .rotationEffect(.degrees(overlayRotation))
                        .rotation3DEffect(.degrees(overlayTiltX), axis: (x: 1, y: 0, z: 0))
                        .rotation3DEffect(.degrees(overlayTiltY), axis: (x: 0, y: 1, z: 0))
                        .offset(overlayOffset)
                        .allowsHitTesting(showOverlayControls)
                        .gesture(DragGesture().onChanged { v in overlayOffset = v.translation })
                }
            }

            VStack {
                Spacer()
                if showOverlayControls {
                    VStack(spacing: 6) {
                        miniSlider("Opacity", $overlayOpacity, range: 0...0.9)
                        miniSlider("Scale", $overlayScale, range: 0.4...2.0)
                        miniSlider("Rotate", $overlayRotation, range: -180...180)
                        miniSlider("Tilt X", $overlayTiltX, range: -35...35)
                        miniSlider("Tilt Y", $overlayTiltY, range: -35...35)
                        Button("Reset Overlay") {
                            overlayOpacity = 0.35; overlayScale = 1.0
                            overlayRotation = 0; overlayTiltX = 0; overlayTiltY = 0; overlayOffset = .zero
                        }
                        .font(.caption2.weight(.bold))
                        .foregroundStyle(BenchTheme.brass)
                    }
                    .padding(10)
                    .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 12))
                    .padding(.horizontal, 10)
                }

                HStack(spacing: 8) {
                    camPill("camera.fill", cam.lastSnapshot == nil ? "Snap Ghost" : "Update Ghost") {
                        cam.sendSnapPhoto()
                        if overlayOpacity < 0.05 { overlayOpacity = 0.38 }
                    }
                    camPill("square.on.square", showOverlayControls ? "Hide Ghost" : "Ghost") {
                        withAnimation(.easeInOut(duration: 0.2)) {
                            showOverlayControls.toggle()
                            if showOverlayControls {
                                if overlayOpacity < 0.05 { overlayOpacity = 0.38 }
                                if cam.lastSnapshot == nil, let live = cam.latestFrame {
                                    cam.lastSnapshot = live
                                }
                            }
                        }
                    }
                    ForEach([1.0, 2.0, 3.0, 5.0].filter { $0 <= Double(max(cam.maxZoomFactor, 1.0)) }, id: \.self) { z in
                        let active = abs(Double(cam.zoomFactor) - z) < 0.25
                        Button {
                            HapticsManager.shared.detent(intensity: 0.35)
                            cam.sendZoom(CGFloat(z))
                        } label: {
                            Text("\(Int(z))×")
                                .font(BenchTheme.monoSpec(10.0, weight: .bold))
                                .foregroundStyle(active ? BenchTheme.onAccent : BenchTheme.pearl)
                                .padding(.horizontal, 9).padding(.vertical, 7)
                                .background(active ? BenchTheme.brassBright : Color.black.opacity(0.42), in: Capsule())
                        }
                    }
                }
                .padding(.bottom, 10)
            }
        }
        .clipped()
    }

    private func camPill(_ icon: String, _ label: String, action: @escaping () -> Void) -> some View {
        Button(action: action) {
            Label(label, systemImage: icon)
                .font(.caption2.weight(.bold))
                .foregroundStyle(BenchTheme.pearl)
                .padding(.horizontal, 10).padding(.vertical, 7)
                .background(.ultraThinMaterial, in: Capsule())
        }
    }

    private func miniSlider(_ title: String, _ value: Binding<Double>, range: ClosedRange<Double>) -> some View {
        HStack {
            Text(title)
                .font(BenchTheme.monoSpec(9.5, weight: .bold))
                .foregroundStyle(BenchTheme.pearl)
                .frame(width: 52, alignment: .leading)
            Slider(value: value, in: range).tint(BenchTheme.brass)
        }
    }

    // MARK: - Pane B: REAL WebGL 3D CAD Model + Active Step Guide (zero placeholder SceneKit rig!)
    private func guideAnd3DPane(for cal: Caliber) -> some View {
        let steps = cal.steps.sorted(by: { $0.order < $1.order })
        let safeIdx = min(max(stepIndex, 0), max(steps.count - 1, 0))
        let current = steps.isEmpty ? nil : steps[safeIdx]

        return ScrollView {
            VStack(alignment: .leading, spacing: 10) {
                HStack {
                    Picker("Caliber", selection: $selectedCaliberID) {
                        ForEach(store.calibers) { c in
                            Text(c.name).tag(c.id)
                        }
                    }
                    .pickerStyle(.menu)
                    .tint(BenchTheme.brass)
                    .onChange(of: selectedCaliberID) { _, newID in
                        stepIndex = 0
                        cam.sendSyncCaliber(newID)
                    }
                    Spacer()
                    Button {
                        resetToken += 1
                    } label: {
                        Image(systemName: "arrow.counterclockwise")
                            .font(.caption.weight(.bold))
                            .foregroundStyle(BenchTheme.brassBright)
                            .padding(6)
                            .background(Color.black.opacity(0.32), in: Circle())
                    }
                    .buttonStyle(.plain)
                }

                if let glb = WatchGLBViewer.bundledGLBFileName(for: cal.id) {
                    WatchGLBViewer(
                        modelFileName: glb,
                        explodeAmount: explodeAmount,
                        showRotor: true,
                        showCase: false,
                        highlightSubAssembly: current?.subAssembly.rawValue,
                        preset: "overhead",
                        autoPreset: explodeAmount > 0.08 ? "hero34" : "overhead",
                        resetToken: resetToken
                    )
                    .frame(height: 240)
                    .clipShape(RoundedRectangle(cornerRadius: 16, style: .continuous))
                    .overlay(RoundedRectangle(cornerRadius: 16).stroke(BenchTheme.brass.opacity(0.3), lineWidth: 1))
                } else {
                    Image(CaliberHeroArt.imageName(for: cal))
                        .resizable().scaledToFit().frame(height: 200)
                }

                HStack {
                    Text("EXPLODE")
                        .font(BenchTheme.monoSpec(9.5, weight: .bold))
                        .foregroundStyle(BenchTheme.brass)
                    Slider(value: $explodeAmount, in: 0...1).tint(BenchTheme.brass)
                    Text("\(Int(explodeAmount * 100))%")
                        .font(BenchTheme.monoSpec(9.5)).foregroundStyle(BenchTheme.brassBright)
                }

                if let st = current {
                    VStack(alignment: .leading, spacing: 6) {
                        Text("STEP \(st.order) OF \(steps.count)")
                            .font(BenchTheme.monoSpec(10, weight: .bold))
                            .foregroundStyle(BenchTheme.brass)
                        Text(st.title).font(.headline).foregroundStyle(BenchTheme.pearl)
                        Text(st.instruction).font(.caption).foregroundStyle(BenchTheme.pearl.opacity(0.9))
                        Divider().overlay(BenchTheme.slateBorder)
                        Text("TOOLS: \(st.tools.joined(separator: ", "))")
                            .font(.caption2.weight(.semibold)).foregroundStyle(BenchTheme.brass)
                        Text("OIL: \(st.rebuildOilCue)")
                            .font(.caption2.weight(.semibold)).foregroundStyle(BenchTheme.bluedSteel)
                        if let caution = st.caution {
                            Text("⚠︎ \(caution)")
                                .font(.caption2.weight(.semibold)).foregroundStyle(BenchTheme.ruby)
                        }
                    }
                    .padding(12)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .benchCard(cornerRadius: 14)

                    HStack(spacing: 10) {
                        Button {
                            if stepIndex > 0 { stepIndex -= 1 }
                        } label: {
                            Label("Back", systemImage: "chevron.left")
                                .font(.caption.weight(.bold))
                                .frame(maxWidth: .infinity)
                                .padding(.vertical, 10)
                                .background(BenchTheme.slateSurface, in: Capsule())
                        }
                        .disabled(stepIndex == 0)
                        Button {
                            if stepIndex < steps.count - 1 { stepIndex += 1 }
                        } label: {
                            Label("Next", systemImage: "chevron.right")
                                .font(.caption.weight(.bold))
                                .foregroundStyle(BenchTheme.onAccent)
                                .frame(maxWidth: .infinity)
                                .padding(.vertical, 10)
                                .background(BenchTheme.brass, in: Capsule())
                        }
                        .disabled(stepIndex >= steps.count - 1)
                    }
                }
            }
            .padding(12)
        }
    }
}

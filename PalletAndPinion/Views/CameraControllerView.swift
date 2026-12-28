import SwiftUI

/// Simple guided Dual-Device Camera Controller & Resizable Split-Screen Bench:
/// - 3-step setup wizard (Role -> Connect or Solo Demo -> Split Bench)
/// - Draggable middle divider bar to resize Camera vs 3D Teardown & Instructions (25%–75%)
/// - Adjustable AR-style semi-transparent alignment overlay (Opacity, Scale, Rotate, Tilt X/Y perspective, Drag nudge)
struct CameraControllerView: View {
    @EnvironmentObject private var store: BenchStore
    @Environment(\.dismiss) private var dismiss
    @StateObject private var cam = CameraControllerService()

    @State private var selectedCaliberID: String = ""
    @State private var stepIndex: Int = 0
    @State private var explodeAmount: Double = 0.0
    @State private var selectedSubAssembly: SubAssemblyID?

    // Wizard state
    @State private var inSplitBench = false
    @State private var wizardStep = 1 // 1=role, 2=connect/demo, 3=frame check

    // Draggable divider ratio (0.25 ... 0.75)
    @State private var splitRatio: CGFloat = 0.50

    // Stream / Record source mode & recording state
    enum CaptureSourceMode: String, CaseIterable, Identifiable {
        case both = "Both"
        case cameraOnly = "Camera"
        case modelOnly = "3D Model"
        var id: String { rawValue }
    }
    @State private var captureMode: CaptureSourceMode = .both
    @State private var isRecording = false
    @State private var recordStart: Date?
    @State private var recordStatusNote: String?

    // Adjustable AR-style overlay controls (handles off-angle overhead cameras!)
    @State private var showOverlayControls = false
    @State private var overlayOpacity: Double = 0.38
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
                    wizardView
                } else if cam.role == .camera {
                    cameraHostView
                } else if let cal = activeCaliber {
                    resizableSplitBench(for: cal)
                }
            }
            .benchBackdrop()
            .navigationTitle(inSplitBench ? "Dual-Device Bench" : "Camera Setup Wizard")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    if inSplitBench {
                        Button("Setup") {
                            cam.stop()
                            inSplitBench = false
                            wizardStep = 1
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
            }
            .onDisappear {
                UIApplication.shared.isIdleTimerDisabled = false
                cam.stop()
            }
        }
    }

    // MARK: - 3-Step Guided Setup Wizard
    private var wizardView: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 18) {
                HStack(spacing: 8) {
                    ForEach(1...3, id: \.self) { n in
                        Capsule()
                            .fill(n <= wizardStep ? BenchTheme.brass : BenchTheme.slateBorder)
                            .frame(height: 5)
                    }
                }

                if wizardStep == 1 {
                    Text("Step 1 of 3 · Pick This Device’s Role")
                        .font(BenchTheme.displayTitle(24))
                        .foregroundStyle(BenchTheme.pearl)
                    Text("Keep it simple: mount an iPhone overhead on a stand, and hold your iPad (or 2nd iPhone) on the bench as the guide & controller.")
                        .font(.subheadline)
                        .foregroundStyle(BenchTheme.pewter)

                    roleCard(role: .controller, icon: "ipad.landscape", title: "iPad / Controller Screen", desc: "Shows split view: live camera + 3D teardown + step hints + oil cues + AR overlay.")
                    roleCard(role: .camera, icon: "iphone.rear.camera", title: "Overhead Camera iPhone", desc: "Streams macro video with dimmed battery-saver screen. Controlled remotely.")

                    Button {
                        HapticsManager.shared.detent(intensity: 0.45)
                        wizardStep = 2
                    } label: {
                        Text("Next: Connect or Try Demo")
                            .font(.headline)
                            .foregroundStyle(BenchTheme.obsidian)
                            .frame(maxWidth: .infinity)
                            .frame(height: 50)
                            .background(BenchTheme.brass, in: RoundedRectangle(cornerRadius: 14))
                    }
                } else if wizardStep == 2 {
                    Text("Step 2 of 3 · Pair or Test Solo")
                        .font(BenchTheme.displayTitle(24))
                        .foregroundStyle(BenchTheme.pearl)
                    Text("No cables, no accounts, no internet needed. Both devices just need WatchBench open on the same Wi-Fi or Bluetooth.")
                        .font(.subheadline)
                        .foregroundStyle(BenchTheme.pewter)

                    Button {
                        HapticsManager.shared.detent(intensity: 0.5)
                        cam.start(as: cam.role)
                        wizardStep = 3
                    } label: {
                        Label(cam.role == .camera ? "Start Overhead Camera Stream" : "Search for Overhead Camera", systemImage: "antenna.radiowaves.left.and.right")
                            .font(.headline)
                            .foregroundStyle(BenchTheme.obsidian)
                            .frame(maxWidth: .infinity)
                            .frame(height: 50)
                            .background(BenchTheme.brass, in: RoundedRectangle(cornerRadius: 14))
                    }

                    Button {
                        HapticsManager.shared.detent(intensity: 0.45)
                        cam.startDemoMode()
                        inSplitBench = true
                    } label: {
                        Label("No Watch / 2nd Phone? Try Demo Preview", systemImage: "sparkles.tv")
                            .font(.subheadline.weight(.semibold))
                            .foregroundStyle(BenchTheme.pearl)
                            .frame(maxWidth: .infinity)
                            .frame(height: 48)
                            .benchCard(cornerRadius: 14, border: BenchTheme.emerald.opacity(0.55))
                    }

                    Button("← Back") { wizardStep = 1 }
                        .foregroundStyle(BenchTheme.pewter)
                } else {
                    Text("Step 3 of 3 · Ready to Frame")
                        .font(BenchTheme.displayTitle(24))
                        .foregroundStyle(BenchTheme.pearl)

                    VStack(alignment: .leading, spacing: 8) {
                        Label(cam.statusNote, systemImage: "dot.radiowaves.left.and.right")
                            .font(.subheadline.weight(.semibold))
                            .foregroundStyle(BenchTheme.emerald)
                        Text("Tip: Once inside, drag the middle gold bar to resize the camera vs. 3D teardown, and tap AR Overlay to adjust opacity, rotation, or X/Y tilt if your stand isn’t dead-level.")
                            .font(.caption)
                            .foregroundStyle(BenchTheme.pewter)
                    }
                    .padding(14)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .benchCard(cornerRadius: 14)

                    Button {
                        inSplitBench = true
                    } label: {
                        Text(cam.role == .camera ? "Open Dimmed Camera View" : "Open Split Bench View")
                            .font(.headline)
                            .foregroundStyle(BenchTheme.obsidian)
                            .frame(maxWidth: .infinity)
                            .frame(height: 50)
                            .background(BenchTheme.emerald, in: RoundedRectangle(cornerRadius: 14))
                    }

                    Button("Try Demo Preview Instead") {
                        cam.startDemoMode()
                        inSplitBench = true
                    }
                    .font(.subheadline)
                    .foregroundStyle(BenchTheme.brass)
                }
            }
            .padding(20)
        }
    }

    private func roleCard(role: BenchCameraRole, icon: String, title: String, desc: String) -> some View {
        let selected = (cam.role == role)
        return Button {
            HapticsManager.shared.detent(intensity: 0.4)
            cam.role = role
        } label: {
            HStack(spacing: 14) {
                Image(systemName: icon)
                    .font(.title2)
                    .foregroundStyle(selected ? BenchTheme.obsidian : BenchTheme.brass)
                    .frame(width: 48, height: 48)
                    .background(selected ? BenchTheme.brass : BenchTheme.slateSurface, in: Circle())
                VStack(alignment: .leading, spacing: 3) {
                    Text(title)
                        .font(.headline)
                        .foregroundStyle(BenchTheme.pearl)
                    Text(desc)
                        .font(.caption)
                        .foregroundStyle(BenchTheme.pewter)
                        .multilineTextAlignment(.leading)
                }
                Spacer()
                if selected {
                    Image(systemName: "checkmark.circle.fill")
                        .foregroundStyle(BenchTheme.brass)
                }
            }
            .padding(14)
            .benchCard(cornerRadius: 16, border: selected ? BenchTheme.brass : BenchTheme.slateBorder)
        }
        .buttonStyle(.plain)
    }

    // MARK: - Dimmed Overhead Camera Screen (Mounted iPhone)
    private var cameraHostView: some View {
        ZStack {
            Color.black.ignoresSafeArea()
            if let img = cam.latestFrame {
                Image(uiImage: img)
                    .resizable()
                    .scaledToFit()
                    .opacity(0.35) // dimmed battery-saver preview
            }
            VStack(spacing: 14) {
                Label(cam.statusNote, systemImage: "video.fill")
                    .font(.subheadline.weight(.semibold))
                    .foregroundStyle(BenchTheme.emerald)
                    .padding(.horizontal, 14)
                    .padding(.vertical, 8)
                    .background(BenchTheme.obsidian.opacity(0.85), in: Capsule())
                Text("Screen dimmed to save battery & reduce glare overhead.")
                    .font(.caption)
                    .foregroundStyle(BenchTheme.pewter)
                Button("Toggle Torch") { cam.sendToggleTorch() }
                    .buttonStyle(.borderedProminent)
                    .tint(BenchTheme.brass)
            }
        }
    }

    // MARK: - Draggable Resizable Split Bench (Side-by-Side on iPad Landscape, Top/Bottom on Portrait!)
    private func resizableSplitBench(for cal: Caliber) -> some View {
        VStack(spacing: 0) {
            // Stream / Record Source Bar (Camera Only · 3D Model Only · Both + REC toggle)
            HStack(spacing: 8) {
                Picker("Source", selection: $captureMode) {
                    ForEach(CaptureSourceMode.allCases) { m in
                        Text(m.rawValue).tag(m)
                    }
                }
                .pickerStyle(.segmented)

                Button {
                    HapticsManager.shared.detent(intensity: 0.55)
                    isRecording.toggle()
                    if isRecording {
                        recordStart = Date()
                        recordStatusNote = "Recording \(captureMode.rawValue) session locally on device."
                    } else {
                        let secs = Int(Date().timeIntervalSince(recordStart ?? Date()))
                        recordStatusNote = "Saved \(captureMode.rawValue) session marker (\(secs)s) locally."
                        recordStart = nil
                    }
                } label: {
                    Label(isRecording ? "Stop" : "REC", systemImage: isRecording ? "stop.circle.fill" : "record.circle")
                        .font(.caption.weight(.bold))
                        .foregroundStyle(isRecording ? .white : BenchTheme.obsidian)
                        .padding(.horizontal, 12)
                        .padding(.vertical, 7)
                        .background(isRecording ? BenchTheme.ruby : BenchTheme.brass, in: Capsule())
                }
            }
            .padding(.horizontal, 12)
            .padding(.vertical, 8)
            .background(BenchTheme.obsidian.opacity(0.95))

            if let note = recordStatusNote {
                Text(note)
                    .font(.caption2.weight(.semibold))
                    .foregroundStyle(isRecording ? BenchTheme.ruby : BenchTheme.emerald)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding(.horizontal, 12)
                    .padding(.bottom, 4)
                    .background(BenchTheme.obsidian.opacity(0.95))
            }

            GeometryReader { geo in
                let isLandscape = geo.size.width > geo.size.height
                let barThickness: CGFloat = 18

                if captureMode == .cameraOnly {
                    cameraPane(for: cal)
                        .frame(width: geo.size.width, height: geo.size.height)
                } else if captureMode == .modelOnly {
                    guideAnd3DPane(for: cal)
                        .frame(width: geo.size.width, height: geo.size.height)
                } else if isLandscape {
                    let leftW = (geo.size.width - barThickness) * splitRatio
                    let rightW = geo.size.width - barThickness - leftW
                    HStack(spacing: 0) {
                        cameraPane(for: cal)
                            .frame(width: leftW, height: geo.size.height)
                        dividerBar(isVertical: true, total: geo.size.width)
                        guideAnd3DPane(for: cal)
                            .frame(width: rightW, height: geo.size.height)
                    }
                } else {
                    let topH = (geo.size.height - barThickness) * splitRatio
                    let botH = geo.size.height - barThickness - topH
                    VStack(spacing: 0) {
                        cameraPane(for: cal)
                            .frame(width: geo.size.width, height: topH)
                        dividerBar(isVertical: false, total: geo.size.height)
                        guideAnd3DPane(for: cal)
                            .frame(width: geo.size.width, height: botH)
                    }
                }
            }
        }
    }

    private func dividerBar(isVertical: Bool, total: CGFloat) -> some View {
        ZStack {
            Rectangle()
                .fill(BenchTheme.obsidian)
            RoundedRectangle(cornerRadius: 3)
                .fill(BenchTheme.brass)
                .frame(width: isVertical ? 5 : 54, height: isVertical ? 54 : 5)
        }
        .frame(width: isVertical ? 18 : nil, height: isVertical ? nil : 18)
        .contentShape(Rectangle())
        .gesture(
            DragGesture()
                .onChanged { value in
                    let delta = isVertical ? value.translation.width : value.translation.height
                    let proposed = splitRatio + delta / max(total, 1) * 0.25
                    splitRatio = min(0.75, max(0.25, proposed))
                }
        )
    }

    // MARK: - Pane A: Live / Demo Camera Feed + Adjustable AR-Style Overlay
    private func cameraPane(for cal: Caliber) -> some View {
        ZStack {
            Color(red: 0.04, green: 0.045, blue: 0.055)

            if let frame = cam.latestFrame {
                Image(uiImage: frame)
                    .resizable()
                    .scaledToFit()
            } else {
                // Demo bench preview mat (so user can test immediately with NO watch & NO 2nd phone!)
                VStack(spacing: 8) {
                    Image("PartMainplate")
                        .resizable()
                        .scaledToFit()
                        .opacity(0.65)
                        .padding(24)
                    Text(cam.state == .demo ? "DEMO BENCH FEED · \(cal.name.uppercased())" : "WAITING FOR CAMERA FEED...")
                        .font(BenchTheme.monoSpec(9.5, weight: .bold))
                        .foregroundStyle(BenchTheme.brass)
                }
            }

            // Adjustable AR-style semi-transparent alignment overlay (handles off-angle cameras!)
            Image("PartGearTrain")
                .resizable()
                .scaledToFit()
                .opacity(overlayOpacity)
                .scaleEffect(overlayScale)
                .rotationEffect(.degrees(overlayRotation))
                .rotation3DEffect(.degrees(overlayTiltX), axis: (x: 1, y: 0, z: 0))
                .rotation3DEffect(.degrees(overlayTiltY), axis: (x: 0, y: 1, z: 0))
                .offset(overlayOffset)
                .allowsHitTesting(showOverlayControls)
                .gesture(
                    DragGesture()
                        .onChanged { v in overlayOffset = v.translation }
                )

            // Bottom floating camera & AR overlay toolbar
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
                            overlayOpacity = 0.38; overlayScale = 1.0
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
                    camPill("camera.fill", "Snap") { cam.sendSnapPhoto() }
                    camPill(cam.torchOn ? "flashlight.on.fill" : "flashlight.off.fill", "Torch") { cam.sendToggleTorch() }
                    camPill("arkit", "AR Align") {
                        withAnimation(.easeInOut(duration: 0.2)) { showOverlayControls.toggle() }
                    }
                    Button {
                        let next: CGFloat = cam.zoomFactor < 1.5 ? 2.0 : (cam.zoomFactor < 2.5 ? 3.0 : 1.0)
                        cam.sendZoom(next)
                    } label: {
                        Text("\(Int(cam.zoomFactor))×")
                            .font(BenchTheme.monoSpec(10.5, weight: .bold))
                            .foregroundStyle(BenchTheme.pearl)
                            .padding(.horizontal, 10)
                            .padding(.vertical, 7)
                            .background(.ultraThinMaterial, in: Capsule())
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
                .padding(.horizontal, 10)
                .padding(.vertical, 7)
                .background(.ultraThinMaterial, in: Capsule())
        }
    }

    private func miniSlider(_ title: String, _ value: Binding<Double>, range: ClosedRange<Double>) -> some View {
        HStack {
            Text(title)
                .font(BenchTheme.monoSpec(9.5, weight: .bold))
                .foregroundStyle(BenchTheme.pearl)
                .frame(width: 52, alignment: .leading)
            Slider(value: value, in: range)
                .tint(BenchTheme.brass)
        }
    }

    // MARK: - Pane B: 3D Teardown Model & Active Step Instructions / Oil Cues
    private func guideAnd3DPane(for cal: Caliber) -> some View {
        let steps = cal.steps.sorted(by: { $0.order < $1.order })
        let safeIdx = min(max(stepIndex, 0), max(steps.count - 1, 0))
        let current = steps.isEmpty ? nil : steps[safeIdx]

        return ScrollView {
            VStack(alignment: .leading, spacing: 10) {
                Picker("Caliber", selection: $selectedCaliberID) {
                    ForEach(store.calibers) { c in
                        Text(c.name).tag(c.id)
                    }
                }
                .pickerStyle(.menu)
                .tint(BenchTheme.brass)
                .onChange(of: selectedCaliberID) { _, _ in stepIndex = 0 }

                MovementScene3DView(
                    caliber: cal,
                    explodeAmount: $explodeAmount,
                    selectedSubAssembly: $selectedSubAssembly,
                    onTapSubAssembly: { _ in }
                )
                .frame(height: 220)
                .clipShape(RoundedRectangle(cornerRadius: 16, style: .continuous))
                .overlay(RoundedRectangle(cornerRadius: 16).stroke(BenchTheme.brass.opacity(0.3), lineWidth: 1))

                HStack {
                    Text("EXPLODE")
                        .font(BenchTheme.monoSpec(9.5, weight: .bold))
                        .foregroundStyle(BenchTheme.brass)
                    Slider(value: $explodeAmount, in: 0...1)
                        .tint(BenchTheme.brass)
                }

                if let st = current {
                    VStack(alignment: .leading, spacing: 6) {
                        Text("STEP \(st.order) OF \(steps.count)")
                            .font(BenchTheme.monoSpec(10, weight: .bold))
                            .foregroundStyle(BenchTheme.brass)
                        Text(st.title)
                            .font(.headline)
                            .foregroundStyle(BenchTheme.pearl)
                        Text(st.instruction)
                            .font(.caption)
                            .foregroundStyle(BenchTheme.pearl.opacity(0.9))
                        Divider().overlay(BenchTheme.slateBorder)
                        Text("TOOLS: \(st.tools.joined(separator: ", "))")
                            .font(.caption2.weight(.semibold))
                            .foregroundStyle(BenchTheme.brass)
                        Text("OIL: \(st.rebuildOilCue)")
                            .font(.caption2.weight(.semibold))
                            .foregroundStyle(BenchTheme.bluedSteel)
                        if let caution = st.caution {
                            Text("⚠︎ \(caution)")
                                .font(.caption2.weight(.semibold))
                                .foregroundStyle(BenchTheme.ruby)
                        }
                    }
                    .padding(12)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .benchCard(cornerRadius: 14)

                    HStack(spacing: 10) {
                        Button {
                            if stepIndex > 0 { stepIndex -= 1 }
                        } label: {
                            Label("Prev", systemImage: "chevron.left")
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
                                .foregroundStyle(BenchTheme.obsidian)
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

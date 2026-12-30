import SwiftUI
import UIKit

enum ServiceMode {
    case teardown
    case rebuild

    var title: String {
        switch self {
        case .teardown: return "Guided Teardown"
        case .rebuild: return "Reverse Rebuild"
        }
    }

    var accent: Color {
        switch self {
        case .teardown: return BenchTheme.brass
        case .rebuild: return BenchTheme.emerald
        }
    }
}

struct GuidedServiceView: View {
    let caliber: Caliber
    @State var mode: ServiceMode
    @EnvironmentObject private var store: BenchStore

    @State private var currentIndex: Int = 0
    @State private var explodeAmount: Double = 0.20
    @State private var showCameraSheet = false
    @State private var showLibrarySheet = false
    @State private var showGhostCamera = false
    @State private var showFullScreenCAD = false
    @State private var inspectedPart: PartItem?

    private var currentStepParts: [PartItem] {
        let stopWords: Set<String> = ["remove", "install", "check", "clean", "lift", "the", "and", "for", "with", "from", "into", "step", "side"]
        let keywords = Set(
            (currentStep.title + " " + currentStep.instruction)
                .lowercased()
                .components(separatedBy: CharacterSet.alphanumerics.inverted)
                .filter { $0.count >= 4 && !stopWords.contains($0) }
        )
        let candidates = caliber.parts.filter { $0.subAssembly == currentStep.subAssembly }
        let scored = candidates.map { part -> (PartItem, Int) in
            let nameTokens = Set(part.name.lowercased().components(separatedBy: CharacterSet.alphanumerics.inverted))
            return (part, nameTokens.intersection(keywords).count)
        }
        return scored
            .sorted { $0.1 == $1.1 ? $0.0.name < $1.0.name : $0.1 > $1.1 }
            .prefix(12)
            .map(\.0)
    }

    private let trayPockets = [
        "A1", "A2", "A3", "A4",
        "B1", "B2", "B3", "B4",
        "C1", "C2", "C3", "C4"
    ]

    private var orderedSteps: [ServiceStep] {
        mode == .teardown ? caliber.steps : caliber.steps.reversed()
    }

    private var currentStep: ServiceStep {
        orderedSteps[min(max(currentIndex, 0), orderedSteps.count - 1)]
    }

    private var currentRecord: StepProgressRecord {
        let session = store.activeSession(for: caliber.id)
        return session.steps[currentStep.id] ?? StepProgressRecord()
    }

    private var isCompleted: Bool {
        mode == .teardown ? currentRecord.teardownCompleted : currentRecord.rebuildCompleted
    }

    var body: some View {
        VStack(spacing: 0) {
            // Top progress ribbon + clear-as-day Tear Down / Build Up toggle
            VStack(spacing: 8) {
                HStack(spacing: 8) {
                    Button {
                        HapticsManager.shared.detent(intensity: 0.4)
                        mode = .teardown
                        currentIndex = 0
                    } label: {
                        Text("Tear Down")
                            .font(.caption.weight(.bold))
                            .foregroundStyle(mode == .teardown ? BenchTheme.obsidian : BenchTheme.pearl)
                            .frame(maxWidth: .infinity)
                            .padding(.vertical, 7)
                            .background(mode == .teardown ? BenchTheme.brass : BenchTheme.slateSurface, in: Capsule())
                    }
                    .buttonStyle(.plain)

                    Button {
                        HapticsManager.shared.detent(intensity: 0.4)
                        mode = .rebuild
                        currentIndex = 0
                    } label: {
                        Text("Build Up")
                            .font(.caption.weight(.bold))
                            .foregroundStyle(mode == .rebuild ? BenchTheme.obsidian : BenchTheme.pearl)
                            .frame(maxWidth: .infinity)
                            .padding(.vertical, 7)
                            .background(mode == .rebuild ? BenchTheme.emerald : BenchTheme.slateSurface, in: Capsule())
                    }
                    .buttonStyle(.plain)
                }

                HStack {
                    Text("STEP \(currentIndex + 1) OF \(orderedSteps.count)")
                        .font(BenchTheme.monoSpec(11, weight: .bold))
                        .foregroundStyle(mode.accent)
                    Spacer()
                    Label("Screen Awake", systemImage: "sun.max.fill")
                        .font(BenchTheme.monoSpec(10))
                        .foregroundStyle(BenchTheme.pewter)
                }

                ProgressView(value: Double(currentIndex + 1), total: Double(orderedSteps.count))
                    .tint(mode.accent)
            }
            .padding(.horizontal, 16)
            .padding(.vertical, 10)
            .background(BenchTheme.obsidian.opacity(0.85))

            ScrollView {
                VStack(alignment: .leading, spacing: 16) {
                    // ALWAYS-ON Interactive 3D Movement highlighting the current step's sub-assembly!
                    VStack(spacing: 6) {
                        ZStack(alignment: .topTrailing) {
                            Group {
                                if let glbFile = WatchGLBViewer.bundledGLBFileName(for: caliber.id) {
                                    WatchGLBViewer(
                                        modelFileName: glbFile,
                                        explodeAmount: explodeAmount,
                                        showRotor: currentStep.subAssembly == .rotor,
                                        highlightSubAssembly: currentStep.subAssembly.rawValue,
                                        preset: "overhead"
                                    )
                                } else {
                                    MovementScene3DView(
                                        caliber: caliber,
                                        explodeAmount: $explodeAmount,
                                        selectedSubAssembly: .constant(currentStep.subAssembly),
                                        onTapSubAssembly: { _ in }
                                    )
                                }
                            }
                            .frame(height: 230)
                            .clipShape(RoundedRectangle(cornerRadius: 18, style: .continuous))
                            .overlay(
                                RoundedRectangle(cornerRadius: 18, style: .continuous)
                                    .stroke(mode.accent.opacity(0.38), lineWidth: 1)
                            )

                            if WatchGLBViewer.bundledGLBFileName(for: caliber.id) != nil {
                                Button {
                                    HapticsManager.shared.detent(intensity: 0.4)
                                    showFullScreenCAD = true
                                } label: {
                                    Label("Expand", systemImage: "arrow.up.left.and.arrow.down.right")
                                        .font(BenchTheme.monoSpec(9.0, weight: .bold))
                                        .foregroundStyle(BenchTheme.onAccent)
                                        .padding(.horizontal, 9)
                                        .padding(.vertical, 6)
                                        .background(BenchTheme.brassBright, in: Capsule())
                                }
                                .buttonStyle(.plain)
                                .padding(10)
                            }
                        }
                        HStack(spacing: 8) {
                            Text("EXPLODE")
                                .font(BenchTheme.monoSpec(9.5, weight: .bold))
                                .foregroundStyle(mode.accent)
                            Slider(value: $explodeAmount, in: 0...1)
                                .tint(mode.accent)
                        }
                        .padding(.horizontal, 6)
                        if let mismatch = WatchGLBViewer.mismatchWarning(for: caliber.id) {
                            HStack(alignment: .top, spacing: 6) {
                                Image(systemName: "exclamationmark.triangle.fill")
                                    .font(.caption2)
                                    .foregroundStyle(mismatch.hasPrefix("REPRESENTATIVE BASE") ? BenchTheme.ruby : BenchTheme.amberWarn)
                                Text(mismatch)
                                    .font(BenchTheme.monoSpec(8.8, weight: .semibold))
                                    .foregroundStyle(BenchTheme.pearl.opacity(0.90))
                                    .fixedSize(horizontal: false, vertical: true)
                            }
                            .padding(.horizontal, 8)
                            .padding(.vertical, 6)
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .background(
                                (mismatch.hasPrefix("REPRESENTATIVE BASE") ? BenchTheme.ruby : BenchTheme.amberWarn).opacity(0.13),
                                in: RoundedRectangle(cornerRadius: 10, style: .continuous)
                            )
                        }
                    }

                    // Sub-assembly banner
                    HStack(spacing: 12) {
                        Image(currentStep.subAssembly.imageName)
                            .resizable()
                            .scaledToFill()
                            .frame(width: 60, height: 60)
                            .clipShape(RoundedRectangle(cornerRadius: 12, style: .continuous))
                        VStack(alignment: .leading, spacing: 3) {
                            Text(currentStep.subAssembly.displayName.uppercased())
                                .font(BenchTheme.monoSpec(10, weight: .semibold))
                                .foregroundStyle(mode.accent)
                            Text(mode == .rebuild ? "Reinstall: \(currentStep.title)" : currentStep.title)
                                .font(BenchTheme.displayTitle(22))
                                .foregroundStyle(BenchTheme.pearl)
                        }
                    }

                    // Caution Warning Banner
                    if let caution = currentStep.caution, !caution.isEmpty {
                        HStack(alignment: .top, spacing: 10) {
                            Image(systemName: "exclamationmark.triangle.fill")
                                .foregroundStyle(BenchTheme.ruby)
                                .padding(.top, 2)
                            VStack(alignment: .leading, spacing: 2) {
                                Text("CAUTION / FRAGILE")
                                    .font(BenchTheme.monoSpec(10, weight: .bold))
                                    .foregroundStyle(BenchTheme.ruby)
                                Text(caution)
                                    .font(.subheadline)
                                    .foregroundStyle(BenchTheme.pearl)
                            }
                        }
                        .padding(14)
                        .benchCard(cornerRadius: 16, border: BenchTheme.ruby.opacity(0.5))
                    }

                    // Instruction Card
                    VStack(alignment: .leading, spacing: 8) {
                        Text(mode == .teardown ? "INSTRUCTION" : "REASSEMBLY SEQUENCE")
                            .font(BenchTheme.monoSpec(10, weight: .bold))
                            .foregroundStyle(mode.accent)

                        Text(mode == .teardown ? currentStep.instruction : "Reverse the teardown order carefully for \(currentStep.subAssembly.shortName). Seat locating pins squarely before applying light, alternating screw pressure.")
                            .font(.body)
                            .foregroundStyle(BenchTheme.pearl)

                        if !currentStepParts.isEmpty {
                            Divider().overlay(BenchTheme.slateBorder).padding(.vertical, 2)
                            Text("MANUFACTURER PART NUMBERS (TAP FOR CARD)")
                                .font(BenchTheme.monoSpec(9.0, weight: .bold))
                                .foregroundStyle(BenchTheme.brassBright)
                            ScrollView(.horizontal, showsIndicators: false) {
                                HStack(spacing: 7) {
                                    ForEach(currentStepParts) { part in
                                        Button {
                                            HapticsManager.shared.detent(intensity: 0.35)
                                            inspectedPart = part
                                        } label: {
                                            VStack(alignment: .leading, spacing: 2) {
                                                Text("REF: \(part.referenceCode)")
                                                    .font(BenchTheme.monoSpec(9.5, weight: .bold))
                                                    .foregroundStyle(BenchTheme.brassBright)
                                                Text(part.name)
                                                    .font(.system(size: 10.5, weight: .medium))
                                                    .foregroundStyle(BenchTheme.pearl)
                                                    .lineLimit(1)
                                            }
                                            .padding(.horizontal, 10)
                                            .padding(.vertical, 6)
                                            .background(BenchTheme.slateSurface, in: RoundedRectangle(cornerRadius: 10, style: .continuous))
                                            .overlay(
                                                RoundedRectangle(cornerRadius: 10, style: .continuous)
                                                    .stroke(BenchTheme.brass.opacity(0.35), lineWidth: 0.8)
                                            )
                                        }
                                        .buttonStyle(.plain)
                                    }
                                }
                            }
                        }
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding(14)
                    .benchCard()

                    // Rebuild-specific Lubrication & Motion Check
                    if mode == .rebuild {
                        VStack(alignment: .leading, spacing: 10) {
                            Label("SCREW TORQUE / TIGHTNESS", systemImage: "dial.medium.fill")
                                .font(BenchTheme.monoSpec(10, weight: .bold))
                                .foregroundStyle(BenchTheme.bluedSteel)
                            Text("Seat bridge flat on locating pins first, then tighten opposing screws alternately to finger-snug (~0.5–0.8 N·cm; pallet bridge screws VERY light ~0.3 N·cm). Stop immediately at resistance.")
                                .font(.subheadline)
                                .foregroundStyle(BenchTheme.pearl)

                            Divider().overlay(BenchTheme.slateBorder)

                            Label("OILING CUE", systemImage: "drop.fill")
                                .font(BenchTheme.monoSpec(10, weight: .bold))
                                .foregroundStyle(BenchTheme.brassBright)
                            Text(currentStep.rebuildOilCue)
                                .font(.subheadline)
                                .foregroundStyle(BenchTheme.pearl)

                            Divider().overlay(BenchTheme.slateBorder)

                            Label("END-SHAKE & MOTION CHECK", systemImage: "checkmark.seal.fill")
                                .font(BenchTheme.monoSpec(10, weight: .bold))
                                .foregroundStyle(BenchTheme.emerald)
                            Text(currentStep.rebuildCheck)
                                .font(.subheadline)
                                .foregroundStyle(BenchTheme.pearl)
                        }
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .padding(14)
                        .benchCard(border: BenchTheme.emerald.opacity(0.4))
                    }

                    // Hints & Tools
                    VStack(alignment: .leading, spacing: 8) {
                        Text("HINTS & TIPS")
                            .font(BenchTheme.monoSpec(10, weight: .bold))
                            .foregroundStyle(BenchTheme.brass)
                        ForEach(currentStep.hints, id: \.self) { hint in
                            HStack(alignment: .top, spacing: 8) {
                                Text("•").foregroundStyle(BenchTheme.brass)
                                Text(hint)
                                    .font(.subheadline)
                                    .foregroundStyle(BenchTheme.pearl.opacity(0.9))
                            }
                        }
                        Divider().overlay(BenchTheme.slateBorder).padding(.vertical, 2)
                        ScrollView(.horizontal, showsIndicators: false) {
                            HStack(spacing: 6) {
                                ForEach(currentStep.tools, id: \.self) { tool in
                                    Label(tool, systemImage: "wrench.fill")
                                        .font(BenchTheme.monoSpec(10))
                                        .foregroundStyle(BenchTheme.pewter)
                                        .padding(.horizontal, 9)
                                        .padding(.vertical, 5)
                                        .background(BenchTheme.slateSurface, in: Capsule())
                                }
                            }
                        }
                    }
                    .padding(14)
                    .benchCard()

                    // On-Device Macro Photo & Pin Overlay
                    VStack(alignment: .leading, spacing: 10) {
                        HStack {
                            Label(mode == .teardown ? "MACRO PHOTO & PINS" : "YOUR REFERENCE PHOTO", systemImage: "camera.aperture")
                                .font(BenchTheme.monoSpec(10, weight: .bold))
                                .foregroundStyle(BenchTheme.brass)
                            Spacer()
                            if let photo = store.loadMacroPhoto(filename: currentRecord.macroPhotoFilename), mode == .rebuild {
                                Button {
                                    showGhostCamera = true
                                } label: {
                                    Label("Ghost Overlay", systemImage: "square.on.square.dashed")
                                        .font(.caption.weight(.semibold))
                                        .foregroundStyle(BenchTheme.emerald)
                                }
                                .opacity(photo.size.width > 0 ? 1 : 0)
                            }
                        }

                        if let photo = store.loadMacroPhoto(filename: currentRecord.macroPhotoFilename) {
                            PinnableMacroPhotoView(
                                image: photo,
                                pins: currentRecord.pins,
                                editable: mode == .teardown,
                                onAddPin: { nx, ny in
                                    let nextNum = (currentRecord.pins.map(\.number).max() ?? 0) + 1
                                    store.updateStep(caliberID: caliber.id, stepID: currentStep.id) { rec in
                                        rec.pins.append(PhotoPin(id: UUID(), number: nextNum, normalizedX: nx, normalizedY: ny, note: "Screw/Part \(nextNum)"))
                                    }
                                },
                                onRemoveLastPin: {
                                    store.updateStep(caliberID: caliber.id, stepID: currentStep.id) { rec in
                                        if !rec.pins.isEmpty { rec.pins.removeLast() }
                                    }
                                }
                            )
                            if mode == .teardown {
                                Button(role: .destructive) {
                                    store.deleteMacroPhoto(caliberID: caliber.id, stepID: currentStep.id)
                                } label: {
                                    Label("Remove Photo", systemImage: "trash")
                                        .font(.caption)
                                }
                            }
                        } else {
                            HStack(spacing: 10) {
                                Button {
                                    showCameraSheet = true
                                } label: {
                                    Label("Snap Photo", systemImage: "camera.fill")
                                        .font(.subheadline.weight(.semibold))
                                        .foregroundStyle(BenchTheme.onAccent)
                                        .frame(maxWidth: .infinity)
                                        .padding(.vertical, 10)
                                        .background(BenchTheme.brass, in: RoundedRectangle(cornerRadius: 12))
                                }

                                Button {
                                    showLibrarySheet = true
                                } label: {
                                    Label("Library", systemImage: "photo.on.rectangle")
                                        .font(.subheadline.weight(.semibold))
                                        .foregroundStyle(BenchTheme.pearl)
                                        .frame(maxWidth: .infinity)
                                        .padding(.vertical, 10)
                                        .background(BenchTheme.slateSurface, in: RoundedRectangle(cornerRadius: 12))
                                }
                            }
                        }
                    }
                    .padding(14)
                    .benchCard()

                    // Parts-Tray Pocket & Cleaning Basket Grid
                    VStack(alignment: .leading, spacing: 10) {
                        let activeTray = currentRecord.trayPocket.isEmpty ? currentStep.recommendedTray.replacingOccurrences(of: "Tray ", with: "") : currentRecord.trayPocket
                        let activeBasket = currentRecord.basket ?? currentStep.recommendedBasket

                        HStack {
                            Label("PARTS TRAY & BASKET", systemImage: "square.grid.4x3.fill")
                                .font(BenchTheme.monoSpec(10, weight: .bold))
                                .foregroundStyle(BenchTheme.brass)
                            Spacer()
                            Text("Pocket \(activeTray)")
                                .font(BenchTheme.monoSpec(11, weight: .semibold))
                                .foregroundStyle(BenchTheme.brassBright)
                        }

                        LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 6), count: 4), spacing: 6) {
                            ForEach(trayPockets, id: \.self) { pocket in
                                Button {
                                    HapticsManager.shared.detent(intensity: 0.35)
                                    store.updateStep(caliberID: caliber.id, stepID: currentStep.id) { rec in
                                        rec.trayPocket = pocket
                                    }
                                } label: {
                                    Text(pocket)
                                        .font(BenchTheme.monoSpec(12, weight: .semibold))
                                        .foregroundStyle(activeTray == pocket ? BenchTheme.obsidian : BenchTheme.pearl)
                                        .frame(maxWidth: .infinity)
                                        .padding(.vertical, 9)
                                        .background(
                                            RoundedRectangle(cornerRadius: 8)
                                                .fill(activeTray == pocket ? BenchTheme.brass : BenchTheme.slateSurface)
                                        )
                                }
                                .buttonStyle(.plain)
                            }
                        }

                        ScrollView(.horizontal, showsIndicators: false) {
                            HStack(spacing: 8) {
                                ForEach(CleaningBasket.allCases) { basket in
                                    Button {
                                        HapticsManager.shared.detent(intensity: 0.35)
                                        store.updateStep(caliberID: caliber.id, stepID: currentStep.id) { rec in
                                            rec.basket = basket
                                        }
                                    } label: {
                                        Text(basket.rawValue)
                                            .font(.caption.weight(.semibold))
                                            .foregroundStyle(activeBasket == basket ? BenchTheme.obsidian : basket.color)
                                            .padding(.horizontal, 10)
                                            .padding(.vertical, 6)
                                            .background(activeBasket == basket ? basket.color : basket.color.opacity(0.14), in: Capsule())
                                    }
                                    .buttonStyle(.plain)
                                }
                            }
                        }
                    }
                    .padding(14)
                    .benchCard()
                }
                .padding(16)
            }

            // Bottom Action Bar
            HStack(spacing: 12) {
                Button {
                    if currentIndex > 0 {
                        HapticsManager.shared.detent(intensity: 0.45)
                        currentIndex -= 1
                    }
                } label: {
                    Image(systemName: "chevron.left")
                        .font(.headline)
                        .foregroundStyle(currentIndex > 0 ? BenchTheme.pearl : BenchTheme.pewter.opacity(0.3))
                        .frame(width: 48, height: 48)
                        .background(BenchTheme.slateSurface, in: RoundedRectangle(cornerRadius: 14))
                }
                .disabled(currentIndex == 0)

                Button {
                    HapticsManager.shared.doubleClick()
                    store.updateStep(caliberID: caliber.id, stepID: currentStep.id) { rec in
                        if mode == .teardown {
                            rec.teardownCompleted.toggle()
                        } else {
                            rec.rebuildCompleted.toggle()
                        }
                    }
                    if !isCompleted && currentIndex < orderedSteps.count - 1 {
                        currentIndex += 1
                    }
                } label: {
                    Label(isCompleted ? "Completed — Tap to Undo" : "Mark Step Complete", systemImage: isCompleted ? "checkmark.circle.fill" : "circle")
                        .font(.headline)
                        .foregroundStyle(BenchTheme.onAccent)
                        .frame(maxWidth: .infinity)
                        .frame(height: 48)
                        .background(mode.accent, in: RoundedRectangle(cornerRadius: 14))
                }

                Button {
                    if currentIndex < orderedSteps.count - 1 {
                        HapticsManager.shared.detent(intensity: 0.45)
                        currentIndex += 1
                    }
                } label: {
                    Image(systemName: "chevron.right")
                        .font(.headline)
                        .foregroundStyle(currentIndex < orderedSteps.count - 1 ? BenchTheme.pearl : BenchTheme.pewter.opacity(0.3))
                        .frame(width: 48, height: 48)
                        .background(BenchTheme.slateSurface, in: RoundedRectangle(cornerRadius: 14))
                }
                .disabled(currentIndex == orderedSteps.count - 1)
            }
            .padding(14)
            .background(BenchTheme.obsidian.opacity(0.95))
        }
        .benchBackdrop()
        .navigationTitle(mode.title)
        .navigationBarTitleDisplayMode(.inline)
        .onAppear {
            UIApplication.shared.isIdleTimerDisabled = true
        }
        .onDisappear {
            UIApplication.shared.isIdleTimerDisabled = false
        }
        .sheet(isPresented: $showCameraSheet) {
            ImagePickerSheet(sourceType: .camera, ghostImage: nil) { img in
                _ = store.saveMacroPhoto(img, caliberID: caliber.id, stepID: currentStep.id)
            }
        }
        .sheet(isPresented: $showLibrarySheet) {
            ImagePickerSheet(sourceType: .photoLibrary, ghostImage: nil) { img in
                _ = store.saveMacroPhoto(img, caliberID: caliber.id, stepID: currentStep.id)
            }
        }
        .sheet(isPresented: $showGhostCamera) {
            ImagePickerSheet(sourceType: .camera, ghostImage: store.loadMacroPhoto(filename: currentRecord.macroPhotoFilename)) { _ in }
        }
        .sheet(item: $inspectedPart) { part in
            PartDetailSheet(part: part)
        }
        .fullScreenCover(isPresented: $showFullScreenCAD) {
            if let glbFile = WatchGLBViewer.bundledGLBFileName(for: caliber.id) {
                FullScreenCADExplorerView(
                    caliber: caliber,
                    modelFileName: glbFile,
                    explodeAmount: explodeAmount,
                    showRotor: currentStep.subAssembly == .rotor,
                    highlightSubAssembly: currentStep.subAssembly.rawValue,
                    preset: "overhead"
                )
            }
        }
    }
}

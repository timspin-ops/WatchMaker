import SwiftUI

struct CaliberDetailView: View {
    let caliber: Caliber
    @EnvironmentObject private var store: BenchStore

    @State private var explodeAmount: Double = 0.0
    @State private var selectedSubAssembly: SubAssemblyID?
    @State private var inspectedPart: PartItem?
    @State private var showRescue = false
    @State private var heroMode: HeroDisplayMode = .cad
    @State private var selectedUSDZPart: String? = nil
    @State private var showRotor: Bool = true
    @State private var webResetToken: Int = 0
    @State private var pdfCaptureToken: Int = 0
    @State private var exportedPDFURL: CaliberLibraryView.IdentifiablePDF? = nil
    @State private var showFullScreenCAD: Bool = false
    @StateObject private var gravity = RotorGravityMonitor()

    private var bundledGLB: String? {
        WatchGLBViewer.bundledGLBFileName(for: caliber.id)
    }

    private var bundledUSDZ: URL? {
        USDZMovementView.bundledURL(for: caliber.id)
    }

    enum HeroDisplayMode: String, CaseIterable, Identifiable {
        case macro = "Photo"
        case cad = "3D CAD"
        var id: String { rawValue }
    }

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 18) {
                // Clean 2-tab switcher: Photo ↔ unified interactive 3D CAD (orbit, 2-finger pan/zoom, 0–100% explode)
                Picker("Hero View", selection: $heroMode) {
                    Text(HeroDisplayMode.macro.rawValue).tag(HeroDisplayMode.macro)
                    Text(HeroDisplayMode.cad.rawValue).tag(HeroDisplayMode.cad)
                }
                .pickerStyle(.segmented)

                if heroMode == .macro {
                    InteractiveMacroHeroView(caliber: caliber) { sub in
                        selectedSubAssembly = sub
                        if let part = caliber.parts.first(where: { $0.subAssembly == sub }) {
                            inspectedPart = part
                        }
                    }
                    .frame(height: 360)
                    .clipShape(RoundedRectangle(cornerRadius: 24, style: .continuous))
                    .overlay(
                        RoundedRectangle(cornerRadius: 24, style: .continuous)
                            .stroke(BenchTheme.brass.opacity(0.32), lineWidth: 1)
                    )
                } else if heroMode == .cad, let glbFile = bundledGLB {
                    ZStack(alignment: .bottom) {
                        if !showFullScreenCAD {
                            WatchGLBViewer(
                                modelFileName: glbFile,
                                explodeAmount: explodeAmount,
                                showRotor: showRotor,
                                highlightSubAssembly: selectedSubAssembly?.rawValue,
                                preset: "overhead",
                                autoPreset: explodeAmount > 0.08 ? "hero34" : "overhead",
                                resetToken: webResetToken,
                                pdfCaptureToken: pdfCaptureToken,
                                rotorAngleRad: (WatchGLBViewer.hasAutomaticRotor(for: caliber.id) && gravity.isEnabled && showRotor) ? gravity.angleRadians : nil,
                                onSelectPart: { partName in
                                    selectedUSDZPart = partName
                                },
                                onCapturedPDFData: { img, callouts in
                                    if let url = SpecSheetPDFRenderer.render(caliber: caliber, explodedImage: img, callouts: callouts) {
                                        exportedPDFURL = CaliberLibraryView.IdentifiablePDF(url: url)
                                    }
                                }
                            )
                            .frame(height: 360)
                            .clipShape(RoundedRectangle(cornerRadius: 24, style: .continuous))
                            .overlay(
                                RoundedRectangle(cornerRadius: 24, style: .continuous)
                                    .stroke(BenchTheme.brass.opacity(0.38), lineWidth: 1)
                            )
                        } else {
                            RoundedRectangle(cornerRadius: 24, style: .continuous)
                                .fill(BenchTheme.benchMat)
                                .frame(height: 360)
                        }

                        VStack(alignment: .leading, spacing: 6) {
                            HStack(alignment: .top, spacing: 6) {
                                Text(WatchGLBViewer.photoTracedCalibers.contains(caliber.id) ? "VECTOR-TRACED CAD" : "PARAMETRIC CAD")
                                    .font(BenchTheme.monoSpec(8.2, weight: .bold))
                                    .foregroundStyle(BenchTheme.pearl)
                                    .padding(.horizontal, 9)
                                    .padding(.vertical, 5)
                                    .background(Color.black.opacity(0.45), in: Capsule())
                                    .overlay(Capsule().stroke(BenchTheme.brass.opacity(0.35), lineWidth: 0.6))
                                Spacer()

                                if selectedSubAssembly != nil {
                                    Button("All") {
                                        selectedSubAssembly = nil
                                        HapticsManager.shared.detent(intensity: 0.4)
                                    }
                                    .font(BenchTheme.monoSpec(9.0, weight: .bold))
                                    .foregroundStyle(BenchTheme.onAccent)
                                    .padding(.horizontal, 9)
                                    .padding(.vertical, 6)
                                    .background(BenchTheme.brassBright, in: Capsule())
                                }

                                if WatchGLBViewer.hasAutomaticRotor(for: caliber.id) {
                                    Button {
                                        HapticsManager.shared.detent(intensity: 0.45)
                                        showRotor.toggle()
                                    } label: {
                                        Image(systemName: showRotor ? "eye.slash" : "eye")
                                            .font(.caption.weight(.semibold))
                                            .foregroundStyle(showRotor ? BenchTheme.pearl : BenchTheme.onAccent)
                                            .frame(width: 30, height: 30)
                                            .background(showRotor ? Color.black.opacity(0.45) : BenchTheme.brass, in: Circle())
                                            .overlay(Circle().stroke(BenchTheme.brass.opacity(0.45), lineWidth: 0.7))
                                    }
                                    .buttonStyle(.plain)
                                    .accessibilityLabel(showRotor ? "Hide weight" : "Show weight")
                                }

                                Button {
                                    HapticsManager.shared.detent(intensity: 0.4)
                                    showFullScreenCAD = true
                                } label: {
                                    Image(systemName: "arrow.up.left.and.arrow.down.right")
                                        .font(.caption.weight(.semibold))
                                        .foregroundStyle(BenchTheme.onAccent)
                                        .frame(width: 30, height: 30)
                                        .background(BenchTheme.brassBright, in: Circle())
                                }
                                .buttonStyle(.plain)
                                .accessibilityLabel("Expand full-screen 3D explorer")

                                Button {
                                    HapticsManager.shared.detent(intensity: 0.35)
                                    webResetToken += 1
                                } label: {
                                    Image(systemName: "arrow.counterclockwise")
                                        .font(.caption.weight(.semibold))
                                        .foregroundStyle(BenchTheme.pearl)
                                        .frame(width: 30, height: 30)
                                        .background(Color.black.opacity(0.45), in: Circle())
                                        .overlay(Circle().stroke(BenchTheme.brass.opacity(0.45), lineWidth: 0.7))
                                }
                                .buttonStyle(.plain)
                                .accessibilityLabel("Reset view")
                            }
                            Spacer()

                            if let part = selectedUSDZPart {
                                Text("SELECTED: \(part.uppercased())")
                                    .font(BenchTheme.monoSpec(10, weight: .bold))
                                    .foregroundStyle(BenchTheme.onAccent)
                                    .padding(.horizontal, 12)
                                    .padding(.vertical, 5)
                                    .background(BenchTheme.brass, in: Capsule())
                            }

                            HStack(spacing: 12) {
                                Image(systemName: "square.stack.3d.down.right")
                                    .font(.caption.weight(.bold))
                                    .foregroundStyle(BenchTheme.brass)
                                Slider(value: $explodeAmount, in: 0...1)
                                    .tint(BenchTheme.brass)
                                Text("\(Int(explodeAmount * 100))%")
                                    .font(BenchTheme.monoSpec(11, weight: .semibold))
                                    .foregroundStyle(BenchTheme.brassBright)
                                    .frame(width: 38, alignment: .trailing)
                            }
                            .padding(.horizontal, 14)
                            .padding(.vertical, 9)
                            .background(BenchTheme.obsidian.opacity(0.80), in: Capsule())
                            .overlay(Capsule().stroke(BenchTheme.brass.opacity(0.32), lineWidth: 0.8))
                        }
                        .padding(12)
                    }
                    if let mismatch = WatchGLBViewer.mismatchWarning(for: caliber.id) {
                        HStack(alignment: .top, spacing: 8) {
                            Image(systemName: "exclamationmark.triangle.fill")
                                .font(.caption)
                                .foregroundStyle(mismatch.hasPrefix("REPRESENTATIVE BASE") ? BenchTheme.ruby : BenchTheme.amberWarn)
                            Text(mismatch)
                                .font(BenchTheme.monoSpec(9.5, weight: .semibold))
                                .foregroundStyle(BenchTheme.pearl.opacity(0.92))
                                .fixedSize(horizontal: false, vertical: true)
                        }
                        .padding(10)
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .background(
                            (mismatch.hasPrefix("REPRESENTATIVE BASE") ? BenchTheme.ruby : BenchTheme.amberWarn).opacity(0.14),
                            in: RoundedRectangle(cornerRadius: 12, style: .continuous)
                        )
                        .overlay(
                            RoundedRectangle(cornerRadius: 12, style: .continuous)
                                .stroke((mismatch.hasPrefix("REPRESENTATIVE BASE") ? BenchTheme.ruby : BenchTheme.amberWarn).opacity(0.45), lineWidth: 0.9)
                        )
                    }
                } else if heroMode == .cad, let usdzInfo = USDZMovementView.resolvedModelInfo(for: caliber.id) {
                    ZStack(alignment: .bottom) {
                        USDZMovementView(
                            usdzURL: usdzInfo.url,
                            explodeAmount: explodeAmount,
                            onSelectPart: { partName in
                                selectedUSDZPart = partName
                            }
                        )
                        .frame(height: 360)
                        .clipShape(RoundedRectangle(cornerRadius: 24, style: .continuous))
                        .overlay(
                            RoundedRectangle(cornerRadius: 24, style: .continuous)
                                .stroke(BenchTheme.brass.opacity(0.38), lineWidth: 1)
                        )

                        VStack(alignment: .leading, spacing: 6) {
                            HStack {
                                VStack(alignment: .leading, spacing: 4) {
                                    Text(usdzInfo.isFamilyBase
                                         ? "FAMILY BASE CAD (\(usdzInfo.baseID.uppercased())) · ORBIT · TAP PART"
                                         : "SCULPTED BLENDER CAD · ORBIT · TAP PART")
                                        .font(BenchTheme.monoSpec(9.0, weight: .bold))
                                        .foregroundStyle(BenchTheme.pearl)
                                        .padding(.horizontal, 10)
                                        .padding(.vertical, 5)
                                        .background(.ultraThinMaterial, in: Capsule())

                                    Text(USDZMovementView.toothCountHonestyNote(for: caliber.id))
                                        .font(BenchTheme.monoSpec(8.2, weight: .semibold))
                                        .foregroundStyle(BenchTheme.brassBright.opacity(0.92))
                                        .padding(.horizontal, 10)
                                        .padding(.vertical, 4)
                                        .background(BenchTheme.obsidian.opacity(0.78), in: Capsule())
                                }
                                Spacer()
                            }
                            Spacer()

                            if let part = selectedUSDZPart {
                                Text("SELECTED: \(part.uppercased())")
                                    .font(BenchTheme.monoSpec(10, weight: .bold))
                                    .foregroundStyle(BenchTheme.onAccent)
                                    .padding(.horizontal, 12)
                                    .padding(.vertical, 5)
                                    .background(BenchTheme.brass, in: Capsule())
                            }

                            HStack(spacing: 12) {
                                Image(systemName: "square.stack.3d.down.right")
                                    .font(.caption.weight(.bold))
                                    .foregroundStyle(BenchTheme.brass)
                                Slider(value: $explodeAmount, in: 0...1)
                                    .tint(BenchTheme.brass)
                                Text("\(Int(explodeAmount * 100))%")
                                    .font(BenchTheme.monoSpec(11, weight: .semibold))
                                    .foregroundStyle(BenchTheme.brassBright)
                                    .frame(width: 38, alignment: .trailing)
                            }
                            .padding(.horizontal, 14)
                            .padding(.vertical, 9)
                            .background(BenchTheme.obsidian.opacity(0.80), in: Capsule())
                            .overlay(Capsule().stroke(BenchTheme.brass.opacity(0.32), lineWidth: 0.8))
                        }
                        .padding(12)
                    }
                } else {
                // Hero Interactive 3D Movement Viewer
                ZStack(alignment: .bottom) {
                    MovementScene3DView(
                        caliber: caliber,
                        explodeAmount: $explodeAmount,
                        selectedSubAssembly: $selectedSubAssembly,
                        onTapSubAssembly: { sub in
                            if let part = caliber.parts.first(where: { $0.subAssembly == sub }) {
                                inspectedPart = part
                            }
                        }
                    )
                    .frame(height: 360)
                    .clipShape(RoundedRectangle(cornerRadius: 24, style: .continuous))
                    .overlay(
                        RoundedRectangle(cornerRadius: 24, style: .continuous)
                            .stroke(BenchTheme.brass.opacity(0.26), lineWidth: 1)
                    )

                    // Top floating hint & isolate reset
                    VStack {
                        HStack {
                            Text("ORBIT · PINCH TO ZOOM · SLIDER TO EXPLODE")
                                .font(BenchTheme.monoSpec(9.5, weight: .semibold))
                                .foregroundStyle(BenchTheme.pearl.opacity(0.85))
                                .padding(.horizontal, 10)
                                .padding(.vertical, 5)
                                .background(.ultraThinMaterial, in: Capsule())

                            Spacer()

                            if selectedSubAssembly != nil {
                                Button("Show All") {
                                    selectedSubAssembly = nil
                                    HapticsManager.shared.detent(intensity: 0.4)
                                }
                                .font(BenchTheme.monoSpec(10, weight: .semibold))
                                .foregroundStyle(BenchTheme.onAccent)
                                .padding(.horizontal, 10)
                                .padding(.vertical, 5)
                                .background(BenchTheme.brass, in: Capsule())
                            }
                        }
                        Spacer()

                        // Sleek Brass Explode Slider Overlay
                        HStack(spacing: 12) {
                            Image(systemName: "square.stack.3d.down.right")
                                .font(.caption.weight(.bold))
                                .foregroundStyle(BenchTheme.brass)
                            Slider(value: $explodeAmount, in: 0...1)
                                .tint(BenchTheme.brass)
                            Text("\(Int(explodeAmount * 100))%")
                                .font(BenchTheme.monoSpec(11, weight: .semibold))
                                .foregroundStyle(BenchTheme.brassBright)
                                .frame(width: 38, alignment: .trailing)
                        }
                        .padding(.horizontal, 14)
                        .padding(.vertical, 9)
                        .background(BenchTheme.obsidian.opacity(0.78), in: Capsule())
                        .overlay(Capsule().stroke(BenchTheme.brass.opacity(0.32), lineWidth: 0.8))
                    }
                    .padding(12)
                }
                } // end heroMode == .model3D

                // Title & Factual Attribution
                VStack(alignment: .leading, spacing: 6) {
                    ScrollView(.horizontal, showsIndicators: false) {
                        HStack(spacing: 8) {
                            VerificationTierBadge(tier: caliber.effectiveVerificationTier)

                            Text(caliber.difficulty.rawValue.uppercased())
                                .font(BenchTheme.monoSpec(10, weight: .bold))
                                .foregroundStyle(caliber.difficulty.color)
                                .padding(.horizontal, 8)
                                .padding(.vertical, 4)
                                .background(caliber.difficulty.color.opacity(0.15), in: Capsule())

                            Text(caliber.windingType.rawValue.uppercased())
                                .font(BenchTheme.monoSpec(10, weight: .semibold))
                                .foregroundStyle(BenchTheme.pewter)
                                .padding(.horizontal, 8)
                                .padding(.vertical, 4)
                                .background(BenchTheme.slateSurface, in: Capsule())

                            let arch = CaliberSceneRouter.familyArchitectureInfo(for: caliber.id)
                            if arch.isSharedBase {
                                Text("FAMILY BASE · \(arch.familyName.uppercased())")
                                    .font(BenchTheme.monoSpec(9.5, weight: .semibold))
                                    .foregroundStyle(BenchTheme.brassBright.opacity(0.92))
                                    .padding(.horizontal, 8)
                                    .padding(.vertical, 4)
                                    .background(BenchTheme.brass.opacity(0.14), in: Capsule())
                            }
                        }
                    }

                    Text(caliber.name)
                        .font(BenchTheme.displayTitle(30))
                        .foregroundStyle(BenchTheme.pearl)

                    Text(caliber.compatibilityNote)
                        .font(.caption)
                        .foregroundStyle(BenchTheme.pewter)

                    Text(caliber.summary)
                        .font(.subheadline)
                        .foregroundStyle(BenchTheme.pearl.opacity(0.88))
                        .padding(.top, 2)
                }

                // Primary Bench Action Cards
                HStack(spacing: 10) {
                    NavigationLink {
                        GuidedServiceView(caliber: caliber, mode: .teardown)
                    } label: {
                        actionButton(
                            title: "Teardown",
                            subtitle: "\(store.completedTeardownCount(for: caliber))/\(caliber.steps.count) done",
                            icon: "wrench.and.screwdriver.fill",
                            accent: BenchTheme.brass
                        )
                    }

                    NavigationLink {
                        GuidedServiceView(caliber: caliber, mode: .rebuild)
                    } label: {
                        actionButton(
                            title: "Rebuild",
                            subtitle: "\(store.completedRebuildCount(for: caliber))/\(caliber.steps.count) done",
                            icon: "arrow.uturn.backward.circle.fill",
                            accent: BenchTheme.emerald
                        )
                    }
                }

                HStack(spacing: 10) {
                    NavigationLink {
                        PartsListView(caliber: caliber)
                            .navigationTitle("\(caliber.name) Parts")
                            .navigationBarTitleDisplayMode(.inline)
                    } label: {
                        let totalQty = caliber.parts.reduce(0) { $0 + $1.quantity }
                        actionButton(
                            title: "Parts List",
                            subtitle: "\(totalQty) parts · \(caliber.specs.screwCountApprox) screws",
                            icon: "list.bullet.rectangle.portrait.fill",
                            accent: BenchTheme.bluedSteel
                        )
                    }

                    Button {
                        HapticsManager.shared.warning()
                        showRescue = true
                    } label: {
                        actionButton(
                            title: "HELP Rescue",
                            subtitle: "Stuck mid-teardown?",
                            icon: "lifepreserver.fill",
                            accent: BenchTheme.ruby
                        )
                    }
                    .buttonStyle(.plain)
                }

                // Virtual Teardown Sandbox & Screw-by-Screw Dependency-Gated Mode
                NavigationLink {
                    PieceByPieceBenchView(caliber: caliber)
                } label: {
                    HStack(spacing: 14) {
                        ZStack {
                            Circle()
                                .fill(BenchTheme.brass.opacity(0.18))
                                .frame(width: 44, height: 44)
                            Image(systemName: "cube.transparent.fill")
                                .font(.title3)
                                .foregroundStyle(BenchTheme.brassBright)
                        }
                        VStack(alignment: .leading, spacing: 2) {
                            Text("Screw-by-Screw 3D Teardown")
                                .font(.headline)
                                .foregroundStyle(BenchTheme.pearl)
                            Text("Every screw locks its bridge · exact blade grade, oil cue & baskets")
                                .font(.caption)
                                .foregroundStyle(BenchTheme.pewter)
                        }
                        Spacer()
                        Image(systemName: "chevron.right")
                            .foregroundStyle(BenchTheme.brass)
                    }
                    .padding(14)
                    .benchCard(cornerRadius: 16, border: BenchTheme.brass.opacity(0.42))
                }
                .buttonStyle(.plain)

                // Acoustic Timegrapher & Tuning Guide
                NavigationLink {
                    TimegrapherView(caliber: caliber)
                } label: {
                    HStack(spacing: 14) {
                        ZStack {
                            Circle()
                                .fill(BenchTheme.emerald.opacity(0.18))
                                .frame(width: 44, height: 44)
                            Image(systemName: "waveform.path.ecg")
                                .font(.title3)
                                .foregroundStyle(BenchTheme.emerald)
                        }
                        VStack(alignment: .leading, spacing: 2) {
                            Text("Mic Timegrapher & Tuning Guide")
                                .font(.headline)
                                .foregroundStyle(BenchTheme.pearl)
                            Text("Measure rate & beat error, before/after, hairspring & stem guides")
                                .font(.caption)
                                .foregroundStyle(BenchTheme.pewter)
                        }
                        Spacer()
                        Image(systemName: "chevron.right")
                            .foregroundStyle(BenchTheme.emerald)
                    }
                    .padding(14)
                    .benchCard(cornerRadius: 16, border: BenchTheme.emerald.opacity(0.42))
                }
                .buttonStyle(.plain)

                // Export Printable Manufacturer Spec Sheet (PDF) — lives here, off the 3D overlay!
                Button {
                    HapticsManager.shared.detent(intensity: 0.4)
                    if heroMode == .cad && bundledGLB != nil && !showFullScreenCAD {
                        pdfCaptureToken += 1
                    } else if let url = SpecSheetPDFRenderer.render(caliber: caliber, explodedImage: nil) {
                        exportedPDFURL = CaliberLibraryView.IdentifiablePDF(url: url)
                    }
                } label: {
                    HStack(spacing: 14) {
                        ZStack {
                            Circle()
                                .fill(BenchTheme.bluedSteel.opacity(0.18))
                                .frame(width: 44, height: 44)
                            Image(systemName: "printer.fill")
                                .font(.title3)
                                .foregroundStyle(BenchTheme.bluedSteel)
                        }
                        VStack(alignment: .leading, spacing: 2) {
                            Text("Export Spec Sheet (PDF)")
                                .font(.headline)
                                .foregroundStyle(BenchTheme.pearl)
                            Text("Printable white-paper exploded diagram, labels & parts list")
                                .font(.caption)
                                .foregroundStyle(BenchTheme.pewter)
                        }
                        Spacer()
                        Image(systemName: "square.and.arrow.up")
                            .foregroundStyle(BenchTheme.brass)
                    }
                    .padding(14)
                    .benchCard(cornerRadius: 16, border: BenchTheme.bluedSteel.opacity(0.38))
                }
                .buttonStyle(.plain)

                // Technical Specifications Grid
                VStack(alignment: .leading, spacing: 10) {
                    Text("TECHNICAL SPECIFICATIONS")
                        .font(BenchTheme.monoSpec(11, weight: .semibold))
                        .foregroundStyle(BenchTheme.brass)
                        .tracking(1.1)

                    LazyVGrid(columns: [GridItem(.flexible()), GridItem(.flexible())], spacing: 10) {
                        specTile("Diameter", caliber.specs.diameterMM)
                        specTile("Height", caliber.specs.heightMM)
                        specTile("Jewels", "\(caliber.specs.jewels)")
                        specTile("Beat Rate", "\(caliber.specs.vph) vph (\(caliber.specs.frequencyHz))")
                        specTile("Power Reserve", caliber.specs.powerReserveHours)
                        specTile("Lift Angle", "\(caliber.specs.liftAngleDeg)°")
                        specTile("Stem Tap", caliber.specs.stemTap)
                        specTile("Screws (approx.)", "~\(caliber.specs.screwCountApprox)")
                    }
                }

                // Layer Quick-Jump Pills
                VStack(alignment: .leading, spacing: 10) {
                    Text("TAP A LAYER TO ISOLATE")
                        .font(BenchTheme.monoSpec(11, weight: .semibold))
                        .foregroundStyle(BenchTheme.brass)
                        .tracking(1.1)

                    ScrollView(.horizontal, showsIndicators: false) {
                        HStack(spacing: 8) {
                            ForEach(SubAssemblyID.allCases) { sub in
                                if caliber.parts.contains(where: { $0.subAssembly == sub }) {
                                    Button {
                                        HapticsManager.shared.detent(intensity: 0.45)
                                        selectedSubAssembly = (selectedSubAssembly == sub) ? nil : sub
                                        if let part = caliber.parts.first(where: { $0.subAssembly == sub }) {
                                            inspectedPart = part
                                        }
                                    } label: {
                                        Text(sub.shortName)
                                            .font(.caption.weight(.semibold))
                                            .foregroundStyle(selectedSubAssembly == sub ? BenchTheme.obsidian : BenchTheme.pearl)
                                            .padding(.horizontal, 12)
                                            .padding(.vertical, 8)
                                            .background(selectedSubAssembly == sub ? BenchTheme.brass : BenchTheme.slateSurface, in: Capsule())
                                    }
                                    .buttonStyle(.plain)
                                }
                            }
                        }
                    }
                }
            }
            .padding(16)
        }
        .benchBackdrop()
        .navigationBarTitleDisplayMode(.inline)
        .toolbar {
            ToolbarItem(placement: .topBarTrailing) {
                Button {
                    HapticsManager.shared.detent(intensity: 0.4)
                    if heroMode == .cad && bundledGLB != nil && !showFullScreenCAD {
                        pdfCaptureToken += 1
                    } else if let url = SpecSheetPDFRenderer.render(caliber: caliber, explodedImage: nil) {
                        exportedPDFURL = CaliberLibraryView.IdentifiablePDF(url: url)
                    }
                } label: {
                    Label("PDF", systemImage: "printer")
                        .font(BenchTheme.monoSpec(10.0, weight: .bold))
                        .foregroundStyle(BenchTheme.brassBright)
                }
            }
        }
        .sheet(item: $exportedPDFURL) { item in
            PDFShareSheet(url: item.url)
        }
        .sheet(item: $inspectedPart) { part in
            PartDetailSheet(part: part)
        }
        .sheet(isPresented: $showRescue) {
            RescueModeView(preselectedCaliber: caliber)
        }
        .fullScreenCover(isPresented: $showFullScreenCAD) {
            if let glbFile = bundledGLB {
                FullScreenCADExplorerView(
                    caliber: caliber,
                    modelFileName: glbFile,
                    explodeAmount: explodeAmount,
                    showRotor: showRotor,
                    highlightSubAssembly: selectedSubAssembly?.rawValue,
                    preset: "overhead"
                )
            }
        }
        .onAppear {
            if WatchGLBViewer.hasAutomaticRotor(for: caliber.id) && gravity.isEnabled {
                gravity.start()
            }
        }
        .onDisappear {
            gravity.stop()
        }
        .onChange(of: showFullScreenCAD) { _, open in
            if open {
                gravity.stop()
            } else if WatchGLBViewer.hasAutomaticRotor(for: caliber.id) && gravity.isEnabled {
                gravity.start()
            }
        }
    }

    private func actionButton(title: String, subtitle: String, icon: String, accent: Color) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Image(systemName: icon)
                .font(.title3)
                .foregroundStyle(accent)
            Text(title)
                .font(.headline)
                .foregroundStyle(BenchTheme.pearl)
            Text(subtitle)
                .font(.caption)
                .foregroundStyle(BenchTheme.pewter)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(14)
        .benchCard(cornerRadius: 16, border: accent.opacity(0.32))
    }

    private func specTile(_ label: String, _ value: String) -> some View {
        VStack(alignment: .leading, spacing: 3) {
            Text(label.uppercased())
                .font(BenchTheme.monoSpec(9.5, weight: .semibold))
                .foregroundStyle(BenchTheme.pewter)
            Text(value)
                .font(BenchTheme.monoSpec(14, weight: .semibold))
                .foregroundStyle(BenchTheme.pearl)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(12)
        .benchCard(cornerRadius: 14)
    }
}

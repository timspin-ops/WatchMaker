import SwiftUI
import UIKit

struct RootTabView: View {
    @State private var selectedTab = 0
    @State private var showGlobalRescue = false

    var body: some View {
        TabView(selection: $selectedTab) {
            CaliberLibraryView(onOpenRescue: { showGlobalRescue = true })
                .tabItem {
                    Label("Workbench", systemImage: "wrench.and.screwdriver")
                }
                .tag(0)

            ActiveBenchView(onOpenRescue: { showGlobalRescue = true })
                .tabItem {
                    Label("My Bench", systemImage: "tray.full")
                }
                .tag(1)

            BenchGuideView()
                .tabItem {
                    Label("Oils & Rules", systemImage: "drop")
                }
                .tag(2)
        }
        .sheet(isPresented: $showGlobalRescue) {
            RescueModeView()
        }
    }
}

struct CaliberLibraryView: View {
    @EnvironmentObject private var store: BenchStore
    var onOpenRescue: () -> Void

    @State private var searchText = ""
    @State private var windingFilter: WindingType?
    @State private var difficultyFilter: DifficultyLevel?
    @State private var selectedHeroID: String = "valjoux-7750"
    @State private var showHeroRotor: Bool = true
    @State private var heroExplode: Double = 0.0
    @State private var heroHighlight: String? = nil
    @State private var heroResetToken: Int = 0
    @State private var heroZoomInToken: Int = 0
    @State private var heroZoomOutToken: Int = 0
    @State private var heroPDFToken: Int = 0
    @State private var exportedPDFURL: IdentifiablePDF? = nil
    @State private var showMovementID = false
    @State private var showCameraController = false
    @State private var showFullScreenHeroCAD = false
    @StateObject private var gravity = RotorGravityMonitor()

    struct IdentifiablePDF: Identifiable {
        let id = UUID()
        let url: URL
    }

    private static let showcaseOrder: [String] = [
        "valjoux-7750", "eta-6498-1", "eta-2824-sw200", "eta-6497-1",
        "eta-2892-a2", "eta-7001", "miyota-9015", "tmi-nh35a",
        "miyota-8215", "omega-565", "seagull-st1901", "valjoux-72",
        "as-1130", "vostok-2416b"
    ]

    private var orderedCatalog: [Caliber] {
        let rankMap = Dictionary(uniqueKeysWithValues: Self.showcaseOrder.enumerated().map { ($1, $0) })
        return store.calibers.sorted { a, b in
            let ra = rankMap[a.id] ?? 999
            let rb = rankMap[b.id] ?? 999
            if ra != rb { return ra < rb }
            return a.name < b.name
        }
    }

    private var filteredCalibers: [Caliber] {
        orderedCatalog.filter { cal in
            let matchesWinding = windingFilter == nil || cal.windingType == windingFilter
            let matchesDiff = difficultyFilter == nil || cal.difficulty == difficultyFilter
            let q = searchText.trimmingCharacters(in: .whitespacesAndNewlines)
            let matchesSearch = q.isEmpty
                || cal.name.localizedCaseInsensitiveContains(q)
                || cal.id.localizedCaseInsensitiveContains(q)
                || cal.summary.localizedCaseInsensitiveContains(q)
                || cal.windingType.rawValue.localizedCaseInsensitiveContains(q)
                || cal.complications.contains(where: { $0.localizedCaseInsensitiveContains(q) })
            return matchesWinding && matchesDiff && matchesSearch
        }
    }

    private var activeHeroCaliber: Caliber? {
        if let hit = filteredCalibers.first(where: { $0.id == selectedHeroID }) { return hit }
        return filteredCalibers.first ?? orderedCatalog.first
    }

    private var activeHeroIndex: Int {
        guard let cur = activeHeroCaliber,
              let idx = filteredCalibers.firstIndex(where: { $0.id == cur.id }) else { return 0 }
        return idx
    }

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 8) {
                    topHeader
                    searchAndIDBar

                    if let hero = activeHeroCaliber {
                        movementSwitcher(for: hero)
                        heroStage(for: hero)
                        assemblyRibbon(for: hero)
                        specPlate(for: hero)
                        heroActions(for: hero)
                    } else if store.loadError == nil {
                        emptySearchCard
                    }

                    utilityTilesRow
                    filtersStrip

                    if let err = store.loadError {
                        loadErrorCard(err)
                    }

                    HStack {
                        Text("MOVEMENT LIBRARY · \(filteredCalibers.count)")
                            .font(BenchTheme.monoSpec(9.0, weight: .bold))
                            .foregroundStyle(BenchTheme.brass)
                            .tracking(1.2)
                        Spacer()
                        Text("Tap to place on bench")
                            .font(.caption2)
                            .foregroundStyle(BenchTheme.pewter)
                    }
                    .padding(.horizontal, 16)
                    .padding(.top, 6)

                    catalogList
                }
                .padding(.top, 4)
                .padding(.bottom, 18)
            }
            .benchBackdrop()
            .toolbar(.hidden, for: .navigationBar)
            .onAppear {
                if let first = activeHeroCaliber, selectedHeroID != first.id {
                    selectedHeroID = first.id
                }
            }
            .onChange(of: searchText) { _, _ in
                if let first = filteredCalibers.first,
                   !filteredCalibers.contains(where: { $0.id == selectedHeroID }) {
                    selectedHeroID = first.id
                    resetHeroControls()
                }
            }
            .onChange(of: selectedHeroID) { _, _ in
                resetHeroControls()
            }
            .sheet(item: $exportedPDFURL) { item in
                PDFShareSheet(url: item.url)
            }
            .sheet(isPresented: $showCameraController) {
                CameraControllerView()
            }
            .sheet(isPresented: $showMovementID) {
                MovementIdentifierView { picked in
                    searchText = ""
                    windingFilter = nil
                    difficultyFilter = nil
                    selectedHeroID = picked.id
                    resetHeroControls()
                    HapticsManager.shared.doubleClick()
                }
            }
            .fullScreenCover(isPresented: $showFullScreenHeroCAD) {
                if let hero = activeHeroCaliber,
                   let glb = WatchGLBViewer.bundledGLBFileName(for: hero.id) {
                    FullScreenCADExplorerView(
                        caliber: hero,
                        modelFileName: glb,
                        explodeAmount: heroExplode,
                        showRotor: showHeroRotor,
                        highlightSubAssembly: heroHighlight,
                        preset: heroExplode > 0.2 ? "hero34" : "overhead"
                    )
                }
            }
        }
    }

    private func resetHeroControls() {
        showHeroRotor = true
        heroExplode = 0.0
        heroHighlight = nil
    }

    // MARK: - 1. Heritage Atelier Header

    private var topHeader: some View {
        HStack(alignment: .center) {
            VStack(alignment: .leading, spacing: 0) {
                Text("THE HERITAGE ATELIER · OFFLINE BENCH")
                    .font(BenchTheme.monoSpec(7.6, weight: .semibold))
                    .foregroundStyle(BenchTheme.brass)
                    .tracking(1.4)
                Text("WatchBench")
                    .font(BenchTheme.displayTitle(22))
                    .foregroundStyle(BenchTheme.pearl)
            }
            Spacer()
            Button {
                HapticsManager.shared.warning()
                onOpenRescue()
            } label: {
                HStack(spacing: 4) {
                    Image(systemName: "lifepreserver")
                        .font(.caption2.weight(.bold))
                    Text("Stuck?")
                        .font(BenchTheme.monoSpec(9.2, weight: .bold))
                }
                .foregroundStyle(BenchTheme.ruby)
                .padding(.horizontal, 9)
                .padding(.vertical, 6)
                .background(BenchTheme.slateDeep, in: Capsule())
                .overlay(Capsule().stroke(BenchTheme.ruby.opacity(0.55), lineWidth: 0.85))
            }
            .buttonStyle(.plain)
        }
        .padding(.horizontal, 16)
    }

    // MARK: - 2. Search + Simple 3-Step ID Help

    private var searchAndIDBar: some View {
        HStack(spacing: 8) {
            HStack(spacing: 7) {
                Image(systemName: "magnifyingglass")
                    .font(.caption.weight(.semibold))
                    .foregroundStyle(BenchTheme.brass)
                TextField("Search caliber, GMT, chrono…", text: $searchText)
                    .font(.subheadline)
                    .foregroundStyle(BenchTheme.pearl)
                    .tint(BenchTheme.brass)
                    .textInputAutocapitalization(.never)
                    .autocorrectionDisabled()
                if !searchText.isEmpty {
                    Button { searchText = "" } label: {
                        Image(systemName: "xmark.circle.fill")
                            .font(.caption)
                            .foregroundStyle(BenchTheme.pewter)
                    }
                    .buttonStyle(.plain)
                }
            }
            .padding(.horizontal, 10)
            .padding(.vertical, 7.5)
            .background(BenchTheme.slateDeep, in: RoundedRectangle(cornerRadius: 8, style: .continuous))
            .overlay(RoundedRectangle(cornerRadius: 8, style: .continuous).stroke(BenchTheme.slateBorder, lineWidth: 0.8))

            Button {
                HapticsManager.shared.detent(intensity: 0.4)
                showMovementID = true
            } label: {
                HStack(spacing: 4) {
                    Image(systemName: "questionmark.circle")
                        .font(.caption.weight(.bold))
                    Text("ID Help")
                        .font(BenchTheme.monoSpec(9.2, weight: .bold))
                }
                .foregroundStyle(BenchTheme.onAccent)
                .padding(.horizontal, 10)
                .padding(.vertical, 8.5)
                .background(BenchTheme.emerald, in: RoundedRectangle(cornerRadius: 8, style: .continuous))
            }
            .buttonStyle(.plain)
        }
        .padding(.horizontal, 16)
    }

    // MARK: - 3. Sleek Engraved `< Movement: ... >` Switcher

    private func movementSwitcher(for hero: Caliber) -> some View {
        HStack(spacing: 8) {
            Button { stepHero(by: -1) } label: {
                Image(systemName: "chevron.left")
                    .font(.caption2.weight(.bold))
                    .foregroundStyle(BenchTheme.brass)
                    .frame(width: 28, height: 26)
            }
            .buttonStyle(.plain)
            .disabled(filteredCalibers.count <= 1)

            Spacer()

            Text("\(hero.name)  ·  \(activeHeroIndex + 1)/\(max(filteredCalibers.count, 1))")
                .font(BenchTheme.displayTitle(14.5))
                .foregroundStyle(BenchTheme.pearl)
                .lineLimit(1)

            Spacer()

            Button { stepHero(by: 1) } label: {
                Image(systemName: "chevron.right")
                    .font(.caption2.weight(.bold))
                    .foregroundStyle(BenchTheme.brass)
                    .frame(width: 28, height: 26)
            }
            .buttonStyle(.plain)
            .disabled(filteredCalibers.count <= 1)
        }
        .padding(.horizontal, 6)
        .frame(height: 32)
        .background(BenchTheme.slateDeep, in: Capsule())
        .overlay(Capsule().stroke(BenchTheme.brass.opacity(0.45), lineWidth: 0.8))
        .padding(.horizontal, 16)
    }

    // MARK: - 4. Live 3D CAD Stage + Right-Edge Circular Tool Rail (1 WKWebView!)

    private func heroStage(for hero: Caliber) -> some View {
        let glbFile = WatchGLBViewer.bundledGLBFileName(for: hero.id)
        let hasRotor = WatchGLBViewer.hasAutomaticRotor(for: hero.id)

        return ZStack {
            BenchTheme.benchMat

            if !showFullScreenHeroCAD, let glb = glbFile {
                WatchGLBViewer(
                    modelFileName: glb,
                    explodeAmount: heroExplode,
                    showRotor: showHeroRotor,
                    showCase: false,
                    highlightSubAssembly: heroHighlight,
                    preset: heroExplode > 0.25 ? "hero34" : "overhead",
                    resetToken: heroResetToken,
                    zoomInToken: heroZoomInToken,
                    zoomOutToken: heroZoomOutToken,
                    pdfCaptureToken: heroPDFToken,
                    rotorAngleRad: (hasRotor && gravity.isEnabled && showHeroRotor) ? gravity.angleRadians : nil,
                    onCapturedPDFImage: { img in
                        if let url = SpecSheetPDFRenderer.render(caliber: hero, explodedImage: img) {
                            exportedPDFURL = IdentifiablePDF(url: url)
                        }
                    }
                )
            } else {
                Image(CaliberHeroArt.imageName(for: hero))
                    .resizable()
                    .scaledToFit()
                    .padding(24)
            }

            // Minimal top-left authenticity badge
            VStack {
                HStack {
                    if WatchGLBViewer.photoTracedCalibers.contains(hero.id) {
                        Text("PHOTO-TRACED CAD")
                            .font(BenchTheme.monoSpec(7.4, weight: .bold))
                            .foregroundStyle(BenchTheme.brassBright)
                            .padding(.horizontal, 7)
                            .padding(.vertical, 3.5)
                            .background(Color.black.opacity(0.48), in: Capsule())
                            .overlay(Capsule().stroke(BenchTheme.brass.opacity(0.38), lineWidth: 0.6))
                    } else {
                        Text(hero.difficulty.rawValue.uppercased())
                            .font(BenchTheme.monoSpec(7.4, weight: .bold))
                            .foregroundStyle(BenchTheme.pearl)
                            .padding(.horizontal, 7)
                            .padding(.vertical, 3.5)
                            .background(Color.black.opacity(0.45), in: Capsule())
                    }
                    Spacer()
                }
                .padding(8)
                Spacer()
                HStack {
                    Text(heroExplode > 0.1 ? "EXPLODED \(Int(heroExplode * 100))%" : "DRAG TO ORBIT · SPIN WEIGHT")
                        .font(BenchTheme.monoSpec(7.4, weight: .medium))
                        .foregroundStyle(BenchTheme.pearl.opacity(0.75))
                        .padding(.horizontal, 7)
                        .padding(.vertical, 3)
                        .background(Color.black.opacity(0.36), in: Capsule())
                    Spacer()
                }
                .padding(8)
            }

            // Right-edge circular horology tool rail: 360° | + | − | Layers | Rotor | PDF
            HStack {
                Spacer()
                VStack(spacing: 6) {
                    railButton(icon: "arrow.counterclockwise", active: false, label: "Reset") {
                        heroResetToken += 1
                    }
                    railButton(icon: "plus.magnifyingglass", active: false, label: "Zoom in") {
                        heroZoomInToken += 1
                    }
                    railButton(icon: "minus.magnifyingglass", active: false, label: "Zoom out") {
                        heroZoomOutToken += 1
                    }
                    railButton(icon: "square.3.layers.3d", active: heroExplode > 0.1, label: "Explode") {
                        heroExplode = (heroExplode > 0.1) ? 0.0 : 0.85
                    }
                    if hasRotor {
                        railButton(icon: showHeroRotor ? "eye.slash" : "eye", active: !showHeroRotor, label: "Weight") {
                            showHeroRotor.toggle()
                        }
                    }
                    railButton(icon: "doc.richtext", active: false, label: "Spec PDF") {
                        if glbFile != nil {
                            heroPDFToken += 1
                        } else if let url = SpecSheetPDFRenderer.render(caliber: hero, explodedImage: nil) {
                            exportedPDFURL = IdentifiablePDF(url: url)
                        }
                    }
                }
                .padding(.trailing, 8)
            }
        }
        .frame(height: 292)
        .clipShape(RoundedRectangle(cornerRadius: 12, style: .continuous))
        .overlay(
            RoundedRectangle(cornerRadius: 12, style: .continuous)
                .stroke(BenchTheme.brass.opacity(0.42), lineWidth: 0.9)
        )
        .padding(.horizontal, 16)
    }

    private func railButton(icon: String, active: Bool, label: String, action: @escaping () -> Void) -> some View {
        Button {
            HapticsManager.shared.detent(intensity: 0.35)
            action()
        } label: {
            Image(systemName: icon)
                .font(.system(size: 12, weight: .semibold))
                .foregroundStyle(active ? BenchTheme.onAccent : BenchTheme.pearl)
                .frame(width: 31, height: 31)
                .background(active ? BenchTheme.brass : Color(red: 0.08, green: 0.12, blue: 0.10).opacity(0.78), in: Circle())
                .overlay(Circle().stroke(BenchTheme.brass.opacity(0.55), lineWidth: 0.75))
        }
        .buttonStyle(.plain)
        .accessibilityLabel(label)
    }

    // MARK: - 5. Sub-Assembly Inspection Ribbon (Real CAD Layer Highlights!)

    private func assemblyRibbon(for hero: Caliber) -> some View {
        let items: [(String, String, String)] = [
            ("all", "All", "gearshape.2"),
            ("balance", "Balance", "circle.dotted"),
            ("pallet", "Escapement", "dial.low"),
            ("geartrain", "Gear Train", "gearshape"),
            ("rotor", "Auto", "arrow.triangle.2.circlepath"),
            ("keylessCalendar", "Dial/Date", "calendar"),
            ("mainplate", "Mainplate", "circle.grid.cross")
        ].filter { key, _, _ in
            if key == "rotor" && !hero.layer3D.hasRotor { return false }
            return true
        }

        return ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 6) {
                ForEach(items, id: \.0) { key, title, icon in
                    let isSel = (key == "all" && heroHighlight == nil) || (heroHighlight == key)
                    Button {
                        HapticsManager.shared.detent(intensity: 0.3)
                        heroHighlight = (key == "all") ? nil : key
                    } label: {
                        HStack(spacing: 4) {
                            Image(systemName: icon)
                                .font(.system(size: 10, weight: .semibold))
                            Text(title)
                                .font(BenchTheme.monoSpec(8.6, weight: isSel ? .bold : .medium))
                        }
                        .foregroundStyle(isSel ? BenchTheme.onAccent : BenchTheme.pearl)
                        .padding(.horizontal, 9)
                        .padding(.vertical, 6)
                        .background(isSel ? BenchTheme.brass : BenchTheme.slateDeep, in: RoundedRectangle(cornerRadius: 7, style: .continuous))
                        .overlay(RoundedRectangle(cornerRadius: 7, style: .continuous).stroke(isSel ? BenchTheme.brassBright : BenchTheme.slateBorder, lineWidth: 0.75))
                    }
                    .buttonStyle(.plain)
                }
            }
            .padding(.horizontal, 16)
        }
    }

    // MARK: - 6. Engraved Spec Plate

    private func specPlate(for hero: Caliber) -> some View {
        HStack(spacing: 0) {
            specCell("DIAM", hero.specs.diameterMM)
            specDivider
            specCell("HT", hero.specs.heightMM)
            specDivider
            specCell("JEWELS", "\(hero.specs.jewels)")
            specDivider
            specCell("VPH", "\(hero.specs.vph)")
            specDivider
            specCell("SCR", "\(hero.specs.screwCountApprox)")
        }
        .padding(.vertical, 7)
        .padding(.horizontal, 6)
        .benchCard(cornerRadius: 8, border: BenchTheme.brass.opacity(0.32))
        .padding(.horizontal, 16)
    }

    private var specDivider: some View {
        Rectangle().fill(BenchTheme.slateBorder).frame(width: 0.6, height: 22)
    }

    private func specCell(_ k: String, _ v: String) -> some View {
        VStack(spacing: 1) {
            Text(k)
                .font(BenchTheme.monoSpec(7.0, weight: .semibold))
                .foregroundStyle(BenchTheme.brass)
            Text(v)
                .font(BenchTheme.monoSpec(9.8, weight: .semibold))
                .foregroundStyle(BenchTheme.pearl)
                .lineLimit(1)
        }
        .frame(maxWidth: .infinity)
    }

    // MARK: - 7. Sharp Engraved Primary Actions

    private func heroActions(for hero: Caliber) -> some View {
        HStack(spacing: 8) {
            NavigationLink {
                PieceByPieceBenchView(caliber: hero, initialMode: .teardown)
            } label: {
                HStack(spacing: 6) {
                    Image(systemName: "arrow.down")
                        .font(.caption.weight(.bold))
                    Text("Tear Down")
                        .font(BenchTheme.monoSpec(11.0, weight: .bold))
                }
                .foregroundStyle(BenchTheme.onAccent)
                .frame(maxWidth: .infinity)
                .frame(height: 40)
                .background(BenchTheme.brassGradient, in: RoundedRectangle(cornerRadius: 8, style: .continuous))
            }
            .buttonStyle(.plain)

            NavigationLink {
                PieceByPieceBenchView(caliber: hero, initialMode: .rebuild)
            } label: {
                HStack(spacing: 6) {
                    Image(systemName: "arrow.up")
                        .font(.caption.weight(.bold))
                    Text("Build Up")
                        .font(BenchTheme.monoSpec(11.0, weight: .bold))
                }
                .foregroundStyle(BenchTheme.onAccent)
                .frame(maxWidth: .infinity)
                .frame(height: 40)
                .background(BenchTheme.emerald, in: RoundedRectangle(cornerRadius: 8, style: .continuous))
            }
            .buttonStyle(.plain)
        }
        .padding(.horizontal, 16)
    }

    // MARK: - 8. Equal-Height Utility Tiles

    private var utilityTilesRow: some View {
        HStack(spacing: 8) {
            Button {
                HapticsManager.shared.detent(intensity: 0.4)
                showCameraController = true
            } label: {
                tileContent(icon: "video", color: BenchTheme.bluedSteel, title: "Camera Bench", subtitle: "Dual-device AR")
            }
            .buttonStyle(.plain)

            if let hero = activeHeroCaliber {
                NavigationLink {
                    CaliberDetailView(caliber: hero)
                } label: {
                    tileContent(icon: "doc.text", color: BenchTheme.brass, title: "Specs & Oils", subtitle: "Parts list & PDF")
                }
                .buttonStyle(.plain)
            }
        }
        .padding(.horizontal, 16)
    }

    private func tileContent(icon: String, color: Color, title: String, subtitle: String) -> some View {
        HStack(spacing: 9) {
            Image(systemName: icon)
                .font(.subheadline.weight(.semibold))
                .foregroundStyle(color)
                .frame(width: 24)
            VStack(alignment: .leading, spacing: 1) {
                Text(title)
                    .font(.caption.weight(.bold))
                    .foregroundStyle(BenchTheme.pearl)
                    .lineLimit(1)
                Text(subtitle)
                    .font(.caption2)
                    .foregroundStyle(BenchTheme.pewter)
                    .lineLimit(1)
            }
            Spacer(minLength: 0)
            Image(systemName: "chevron.right")
                .font(.caption2.weight(.bold))
                .foregroundStyle(BenchTheme.pewter)
        }
        .padding(.horizontal, 11)
        .frame(maxWidth: .infinity, minHeight: 50, maxHeight: 50)
        .benchCard(cornerRadius: 9, border: color.opacity(0.32))
    }

    private var filtersStrip: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 6) {
                pill("All", selected: windingFilter == nil && difficultyFilter == nil) {
                    windingFilter = nil; difficultyFilter = nil
                }
                ForEach(WindingType.allCases) { wt in
                    pill(wt.rawValue, selected: windingFilter == wt) {
                        windingFilter = (windingFilter == wt) ? nil : wt
                    }
                }
                ForEach(DifficultyLevel.allCases) { dl in
                    pill(dl.rawValue, selected: difficultyFilter == dl) {
                        difficultyFilter = (difficultyFilter == dl) ? nil : dl
                    }
                }
            }
            .padding(.horizontal, 16)
            .padding(.top, 2)
        }
    }

    private var emptySearchCard: some View {
        VStack(spacing: 10) {
            Image(systemName: "magnifyingglass").font(.title2).foregroundStyle(BenchTheme.brass)
            Text("No movements match \"\(searchText)\"").font(.subheadline.weight(.semibold)).foregroundStyle(BenchTheme.pearl)
            Button("Open 3-Step ID Help") { showMovementID = true }
                .font(.caption.weight(.bold)).foregroundStyle(BenchTheme.onAccent)
                .padding(.horizontal, 14).padding(.vertical, 8)
                .background(BenchTheme.emerald, in: RoundedRectangle(cornerRadius: 7))
        }
        .frame(maxWidth: .infinity).padding(22).benchCard(cornerRadius: 10).padding(.horizontal, 16)
    }

    private func loadErrorCard(_ err: String) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Label("Catalog Load Error", systemImage: "exclamationmark.triangle.fill").font(.headline).foregroundStyle(BenchTheme.ruby)
            Text(err).font(.caption).foregroundStyle(BenchTheme.pearl)
        }
        .padding(14).frame(maxWidth: .infinity, alignment: .leading)
        .benchCard(cornerRadius: 9, border: BenchTheme.ruby.opacity(0.6)).padding(.horizontal, 16)
    }

    private var catalogList: some View {
        VStack(spacing: 7) {
            ForEach(filteredCalibers) { cal in
                let isSelected = cal.id == activeHeroCaliber?.id
                HStack(spacing: 10) {
                    Button {
                        HapticsManager.shared.detent(intensity: 0.35)
                        selectedHeroID = cal.id
                    } label: {
                        HStack(spacing: 10) {
                            Image(CaliberHeroArt.imageName(for: cal))
                                .resizable()
                                .scaledToFill()
                                .frame(width: 46, height: 46)
                                .clipShape(RoundedRectangle(cornerRadius: 6, style: .continuous))
                                .overlay(
                                    RoundedRectangle(cornerRadius: 6, style: .continuous)
                                        .stroke(isSelected ? BenchTheme.brassBright : BenchTheme.slateBorder, lineWidth: isSelected ? 1.4 : 0.7)
                                )
                            VStack(alignment: .leading, spacing: 2) {
                                Text(cal.name)
                                    .font(BenchTheme.displayTitle(15.5))
                                    .foregroundStyle(BenchTheme.pearl)
                                    .lineLimit(1)
                                Text("\(cal.windingType.rawValue) · \(cal.specs.diameterMM) · \(cal.specs.jewels)J · \(cal.specs.vph) vph")
                                    .font(BenchTheme.monoSpec(8.8))
                                    .foregroundStyle(BenchTheme.pewter)
                                    .lineLimit(1)
                            }
                            Spacer()
                        }
                    }
                    .buttonStyle(.plain)

                    NavigationLink {
                        CaliberDetailView(caliber: cal)
                    } label: {
                        Image(systemName: "chevron.right")
                            .font(.caption.weight(.bold))
                            .foregroundStyle(isSelected ? BenchTheme.brassBright : BenchTheme.pewter)
                            .padding(8)
                    }
                    .buttonStyle(.plain)
                }
                .padding(9)
                .benchCard(cornerRadius: 9, border: isSelected ? BenchTheme.brass : BenchTheme.slateBorder)
            }
        }
        .padding(.horizontal, 16)
    }

    private func stepHero(by delta: Int) {
        guard filteredCalibers.count > 1 else { return }
        HapticsManager.shared.detent(intensity: 0.35)
        let n = filteredCalibers.count
        let nextIdx = (activeHeroIndex + delta + n) % n
        withAnimation(.easeInOut(duration: 0.22)) {
            selectedHeroID = filteredCalibers[nextIdx].id
        }
    }

    private func pill(_ title: String, selected: Bool, action: @escaping () -> Void) -> some View {
        Button {
            HapticsManager.shared.detent(intensity: 0.35)
            action()
        } label: {
            Text(title)
                .font(BenchTheme.monoSpec(9.0, weight: selected ? .bold : .medium))
                .foregroundStyle(selected ? BenchTheme.onAccent : BenchTheme.pearl)
                .padding(.horizontal, 10)
                .padding(.vertical, 5.5)
                .background(selected ? BenchTheme.brass : BenchTheme.slateDeep, in: RoundedRectangle(cornerRadius: 6, style: .continuous))
                .overlay(RoundedRectangle(cornerRadius: 6, style: .continuous).stroke(selected ? BenchTheme.brassBright : BenchTheme.slateBorder, lineWidth: 0.75))
        }
        .buttonStyle(.plain)
    }
}

struct ActiveBenchView: View {
    @EnvironmentObject private var store: BenchStore
    var onOpenRescue: () -> Void

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 14) {
                    let active = store.recentActiveSessions()
                    if active.isEmpty {
                        VStack(spacing: 12) {
                            Image(systemName: "tray.full")
                                .font(.system(size: 38))
                                .foregroundStyle(BenchTheme.brass)
                            Text("Your bench is clear")
                                .font(BenchTheme.displayTitle(22))
                                .foregroundStyle(BenchTheme.pearl)
                            Text("Open any movement to start a guided teardown, keep macro photos offline, and track tray pockets.")
                                .font(.subheadline)
                                .foregroundStyle(BenchTheme.pewter)
                                .multilineTextAlignment(.center)
                            Button("Stuck Rebuilding or Taking Apart?", action: onOpenRescue)
                                .font(.subheadline.weight(.semibold))
                                .foregroundStyle(BenchTheme.onAccent)
                                .padding(.horizontal, 16)
                                .padding(.vertical, 10)
                                .background(BenchTheme.ruby, in: RoundedRectangle(cornerRadius: 7))
                        }
                        .frame(maxWidth: .infinity)
                        .padding(24)
                        .benchCard(cornerRadius: 10)
                    } else {
                        ForEach(active) { session in
                            if let cal = store.caliber(for: session.caliberID) {
                                NavigationLink {
                                    CaliberDetailView(caliber: cal)
                                } label: {
                                    VStack(alignment: .leading, spacing: 6) {
                                        Text(cal.name)
                                            .font(BenchTheme.displayTitle(20))
                                            .foregroundStyle(BenchTheme.pearl)
                                        Text("Teardown: \(store.completedTeardownCount(for: cal))/\(cal.steps.count) · Rebuild: \(store.completedRebuildCount(for: cal))/\(cal.steps.count)")
                                            .font(BenchTheme.monoSpec(11))
                                            .foregroundStyle(BenchTheme.brass)
                                    }
                                    .frame(maxWidth: .infinity, alignment: .leading)
                                    .padding(14)
                                    .benchCard(cornerRadius: 9)
                                }
                                .buttonStyle(.plain)
                            }
                        }
                    }
                }
                .padding(16)
            }
            .benchBackdrop()
            .navigationTitle("My Bench")
        }
    }
}

struct BenchGuideView: View {
    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 12) {
                    guideCard("Moebius 9010 (Light Oil)", "Fast-moving low-torque pivots: balance cap jewels, escape wheel pivots, fourth and third wheels.", BenchTheme.brass)
                    guideCard("Moebius 9415 (Escapement Grease)", "Specialized thixotropic grease strictly for pallet fork ruby impulse stones—stays put at high beat rates.", BenchTheme.ruby)
                    guideCard("Moebius HP-1300 / 9504", "High-pressure oil & grease for barrel arbors, cannon pinion friction fits, setting lever posts, and chronograph cams.", BenchTheme.bluedSteel)
                    guideCard("Moebius 8200 / 8217", "Mainspring lubrication (8200) and automatic slipping bridle braking grease (8217) on barrel walls.", BenchTheme.emerald)
                    guideCard("Cleaning Rule", "NEVER put balance hairsprings, pallet forks (shellac), or printed date/day wheels into an ultrasonic cleaner.", BenchTheme.amberWarn)
                    guideCard("Offline Privacy", "WatchBench runs 100% offline. Macro photos, pin maps, and notes stay strictly on your iPhone.", BenchTheme.pewter)
                }
                .padding(16)
            }
            .benchBackdrop()
            .navigationTitle("Oils & Rules")
        }
    }

    private func guideCard(_ title: String, _ body: String, _ color: Color) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(title)
                .font(.headline)
                .foregroundStyle(color)
            Text(body)
                .font(.subheadline)
                .foregroundStyle(BenchTheme.pearl.opacity(0.92))
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(13)
        .benchCard(cornerRadius: 8, border: color.opacity(0.35))
    }
}

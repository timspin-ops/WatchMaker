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
    @State private var showSearchBar = false
    @State private var windingFilter: WindingType?
    @State private var difficultyFilter: DifficultyLevel?
    @State private var selectedHeroID: String = "valjoux-7750"
    @State private var showHeroRotor: Bool = true
    @State private var heroExplode: Double = 0.0
    @State private var heroHighlight: String? = nil
    @State private var heroResetToken: Int = 0
    @State private var showMovementID = false
    @State private var showCameraController = false
    @State private var showSettings = false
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
        "as-1130", "vostok-2416b", "hamilton-992b", "bulova-10ak",
        "omega-601", "omega-265", "longines-30l",
        "hermle-130", "regula-34", "westclox-big-ben", "seth-thomas-89"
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
            GeometryReader { geo in
                let isPadLandscape = geo.size.width >= 760 && geo.size.width > geo.size.height
                ScrollView {
                    VStack(alignment: .leading, spacing: 10) {
                        atelierMasthead

                        if showSearchBar || !searchText.isEmpty {
                            collapsibleSearchRow
                        }

                        if let hero = activeHeroCaliber {
                            if isPadLandscape {
                                // iPad Landscape: Dual-column Hero (3D CAD left, Dropdown/Carousel/Controls right — ZERO scroll to launch!)
                                HStack(alignment: .center, spacing: 18) {
                                    VStack(spacing: 8) {
                                        heroStageOnMat(for: hero, height: min(max(geo.size.height - 235, 340), 520))
                                        heroExplodeBar
                                    }
                                    .frame(maxWidth: .infinity)

                                    VStack(spacing: 12) {
                                        switcherAndSpecs(for: hero)
                                        movementCarousel
                                        assemblyTextStrip(for: hero)
                                        primaryActions(for: hero)
                                        utilityRow
                                    }
                                    .frame(width: min(max(geo.size.width * 0.40, 340), 460))
                                }
                                .padding(.horizontal, 18)
                            } else {
                                heroStageOnMat(for: hero, height: 300)
                                heroExplodeBar
                                switcherAndSpecs(for: hero)
                                movementCarousel
                                assemblyTextStrip(for: hero)
                                primaryActions(for: hero)
                                utilityRow
                            }
                        } else if store.loadError == nil {
                            emptySearchCard
                            utilityRow
                        }

                        // Below the fold: quiet library section
                    Rectangle()
                        .fill(BenchTheme.brass.opacity(0.24))
                        .frame(height: 0.6)
                        .padding(.horizontal, 20)
                        .padding(.top, 10)

                    HStack {
                        Text("MOVEMENT LIBRARY")
                            .font(BenchTheme.monoSpec(9.0, weight: .semibold))
                            .foregroundStyle(BenchTheme.brass)
                            .tracking(1.6)
                        Spacer()
                        Text("\(filteredCalibers.count) calibers")
                            .font(BenchTheme.monoSpec(8.6))
                            .foregroundStyle(BenchTheme.pewter)
                    }
                    .padding(.horizontal, 20)

                    filtersStrip

                    if let err = store.loadError {
                        loadErrorCard(err)
                    }

                    catalogList
                }
                .padding(.top, 6)
                .padding(.bottom, 22)
            }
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
            .sheet(isPresented: $showSettings) {
                SettingsView()
            }
            .fullScreenCover(isPresented: $showCameraController) {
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

    // MARK: - 1. Calm Centered Serif Masthead (No Clutter!)

    private var atelierMasthead: some View {
        VStack(spacing: 8) {
            HStack {
                Button {
                    HapticsManager.shared.warning()
                    onOpenRescue()
                } label: {
                    Image(systemName: "lifepreserver")
                        .font(.system(size: 14, weight: .medium))
                        .foregroundStyle(BenchTheme.brassBright)
                        .frame(width: 34, height: 34)
                        .background(Color.black.opacity(0.28), in: Circle())
                        .overlay(Circle().stroke(BenchTheme.brass.opacity(0.45), lineWidth: 0.7))
                }
                .buttonStyle(.plain)
                .accessibilityLabel("Bench Rescue")

                Spacer()

                VStack(spacing: 1) {
                    Text("WatchBench")
                        .font(BenchTheme.displayTitle(25, weight: .regular))
                        .foregroundStyle(BenchTheme.pearl)
                    Text("OFFLINE HOROLOGY REFERENCE")
                        .font(BenchTheme.monoSpec(6.8, weight: .medium))
                        .foregroundStyle(BenchTheme.brass.opacity(0.9))
                        .tracking(2.0)
                }

                Spacer()

                HStack(spacing: 6) {
                    Button {
                        HapticsManager.shared.detent(intensity: 0.35)
                        withAnimation(.easeInOut(duration: 0.2)) { showSearchBar.toggle() }
                    } label: {
                        Image(systemName: showSearchBar ? "xmark" : "magnifyingglass")
                            .font(.system(size: 13.0, weight: .medium))
                            .foregroundStyle(BenchTheme.brassBright)
                            .frame(width: 32, height: 32)
                            .background(Color.black.opacity(0.32), in: Circle())
                            .overlay(Circle().stroke(BenchTheme.brass.opacity(0.45), lineWidth: 0.7))
                    }
                    .buttonStyle(.plain)
                    .accessibilityLabel("Search movements")

                    Button {
                        HapticsManager.shared.detent(intensity: 0.35)
                        showSettings = true
                    } label: {
                        Image(systemName: "gearshape")
                            .font(.system(size: 13.0, weight: .medium))
                            .foregroundStyle(BenchTheme.brassBright)
                            .frame(width: 32, height: 32)
                            .background(Color.black.opacity(0.32), in: Circle())
                            .overlay(Circle().stroke(BenchTheme.brass.opacity(0.45), lineWidth: 0.7))
                    }
                    .buttonStyle(.plain)
                    .accessibilityLabel("Settings and disclaimer")
                }
            }

            Rectangle()
                .fill(LinearGradient(
                    colors: [BenchTheme.brass.opacity(0.05), BenchTheme.brass.opacity(0.45), BenchTheme.brass.opacity(0.05)],
                    startPoint: .leading,
                    endPoint: .trailing
                ))
                .frame(height: 0.7)
        }
        .padding(.horizontal, 18)
    }

    private var collapsibleSearchRow: some View {
        HStack(spacing: 8) {
            HStack(spacing: 7) {
                Image(systemName: "magnifyingglass")
                    .font(.caption)
                    .foregroundStyle(BenchTheme.brass)
                TextField("Caliber, brand, GMT, chrono…", text: $searchText)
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
            .padding(.horizontal, 11)
            .padding(.vertical, 8)
            .background(Color.black.opacity(0.36), in: RoundedRectangle(cornerRadius: 8))
            .overlay(RoundedRectangle(cornerRadius: 8).stroke(BenchTheme.brass.opacity(0.4), lineWidth: 0.75))

            Button {
                HapticsManager.shared.detent(intensity: 0.35)
                showMovementID = true
            } label: {
                Text("ID Help")
                    .font(BenchTheme.monoSpec(9.5, weight: .bold))
                    .foregroundStyle(BenchTheme.onAccent)
                    .padding(.horizontal, 12)
                    .padding(.vertical, 9)
                    .background(BenchTheme.brassGradient, in: RoundedRectangle(cornerRadius: 8))
            }
            .buttonStyle(.plain)
        }
        .padding(.horizontal, 18)
    }

    // MARK: - 2. Borderless Live 3D CAD Movement Directly on the Green Leather Mat!

    private func heroStageOnMat(for hero: Caliber, height: CGFloat = 300) -> some View {
        let glbFile = WatchGLBViewer.bundledGLBFileName(for: hero.id)
        let hasRotor = WatchGLBViewer.hasAutomaticRotor(for: hero.id)

        return ZStack {
            // Soft grounded contact shadow resting directly on the stitched leather mat
            Ellipse()
                .fill(RadialGradient(
                    colors: [Color.black.opacity(0.55), Color.black.opacity(0.0)],
                    center: .center,
                    startRadius: 10,
                    endRadius: 145
                ))
                .frame(width: 280, height: 220)
                .offset(y: 10)
                .allowsHitTesting(false)

            if !showFullScreenHeroCAD, let glb = glbFile {
                WatchGLBViewer(
                    modelFileName: glb,
                    explodeAmount: heroExplode,
                    showRotor: showHeroRotor,
                    showCase: false,
                    transparentBackground: true,
                    highlightSubAssembly: heroHighlight,
                    preset: "overhead",
                    autoPreset: heroExplode > 0.08 ? "hero34" : "overhead",
                    resetToken: heroResetToken,
                    rotorAngleRad: (hasRotor && gravity.isEnabled && showHeroRotor) ? gravity.angleRadians : nil
                )
            } else {
                Image(CaliberHeroArt.imageName(for: hero))
                    .resizable()
                    .scaledToFit()
                    .padding(24)
            }

            // Minimal bottom-right corner controls (keeps top walnut tools + oil cup unobstructed!)
            VStack {
                Spacer()
                HStack {
                    Spacer()
                    VStack(spacing: 8) {
                        if glbFile != nil {
                            railIcon("arrow.up.left.and.arrow.down.right", active: false, label: "Full-screen 3D") {
                                showFullScreenHeroCAD = true
                            }
                        }
                        if hasRotor {
                            railIcon(showHeroRotor ? "eye.slash" : "eye", active: !showHeroRotor, label: showHeroRotor ? "Hide weight" : "Show weight") {
                                showHeroRotor.toggle()
                            }
                        }
                        railIcon("arrow.counterclockwise", active: false, label: "Reset view") {
                            heroResetToken += 1
                        }
                    }
                    .padding(.bottom, 12)
                    .padding(.trailing, 14)
                }
            }
        }
        .frame(height: height)
    }

    private var heroExplodeBar: some View {
        HStack(spacing: 10) {
            Image(systemName: "square.3.layers.3d")
                .font(.caption.weight(.semibold))
                .foregroundStyle(BenchTheme.brassBright)
            Text("EXPLODE")
                .font(BenchTheme.monoSpec(8.6, weight: .semibold))
                .foregroundStyle(BenchTheme.pearl.opacity(0.90))
                .tracking(0.8)
            Slider(value: $heroExplode, in: 0...1)
                .tint(BenchTheme.brass)
            Text("\(Int(heroExplode * 100))%")
                .font(BenchTheme.monoSpec(9.5, weight: .medium))
                .foregroundStyle(BenchTheme.brassBright)
                .frame(width: 34, alignment: .trailing)
        }
        .padding(.horizontal, 14)
        .padding(.vertical, 7)
        .background(Color.black.opacity(0.32), in: Capsule())
        .overlay(Capsule().stroke(BenchTheme.brass.opacity(0.42), lineWidth: 0.75))
        .padding(.horizontal, 24)
    }

    private func railIcon(_ systemName: String, active: Bool, label: String, action: @escaping () -> Void) -> some View {
        Button {
            HapticsManager.shared.detent(intensity: 0.35)
            action()
        } label: {
            Image(systemName: systemName)
                .font(.system(size: 12.5, weight: .light))
                .foregroundStyle(active ? BenchTheme.onAccent : BenchTheme.pearl.opacity(0.92))
                .frame(width: 32, height: 32)
                .background(active ? BenchTheme.brass : Color.black.opacity(0.32), in: Circle())
                .overlay(Circle().stroke(BenchTheme.brass.opacity(0.55), lineWidth: 0.7))
        }
        .buttonStyle(.plain)
        .accessibilityLabel(label)
    }

    // MARK: - 3. Dropdown Switcher Pill + Visual Thumbnail Carousel + Whisper-Clean Spec Line

    private func switcherAndSpecs(for hero: Caliber) -> some View {
        VStack(spacing: 7) {
            HStack(spacing: 6) {
                Button { stepHero(by: -1) } label: {
                    Image(systemName: "chevron.left")
                        .font(.caption2.weight(.semibold))
                        .foregroundStyle(BenchTheme.brassBright)
                        .frame(width: 28, height: 28)
                }
                .buttonStyle(.plain)

                // Grouped Dropdown Menu — jump straight to ANY of the 35 movements in 1 tap!
                Menu {
                    ForEach(WindingType.allCases) { wt in
                        let group = filteredCalibers.filter { $0.windingType == wt }
                        if !group.isEmpty {
                            Section(wt.rawValue) {
                                ForEach(group) { cal in
                                    Button {
                                        HapticsManager.shared.detent(intensity: 0.35)
                                        selectedHeroID = cal.id
                                    } label: {
                                        HStack {
                                            Text("\(cal.name)  (\(cal.specs.diameterMM) · \(cal.specs.jewels)J)")
                                            if cal.id == hero.id {
                                                Image(systemName: "checkmark")
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                } label: {
                    HStack(spacing: 5) {
                        Text(hero.name)
                            .font(BenchTheme.displayTitle(16, weight: .medium))
                            .foregroundStyle(BenchTheme.pearl)
                            .lineLimit(1)
                        Image(systemName: "chevron.down")
                            .font(.caption2.weight(.bold))
                            .foregroundStyle(BenchTheme.brassBright)
                    }
                    .padding(.horizontal, 6)
                }

                Button { stepHero(by: 1) } label: {
                    Image(systemName: "chevron.right")
                        .font(.caption2.weight(.semibold))
                        .foregroundStyle(BenchTheme.brassBright)
                        .frame(width: 28, height: 28)
                }
                .buttonStyle(.plain)
            }
            .padding(.horizontal, 6)
            .frame(height: 36)
            .background(Color.black.opacity(0.36), in: Capsule())
            .overlay(Capsule().stroke(BenchTheme.brass.opacity(0.55), lineWidth: 0.8))

            Text("\(hero.specs.diameterMM)  ·  \(hero.specs.heightMM)  ·  \(hero.specs.vph) vph  ·  \(hero.specs.jewels)J  ·  \(activeHeroIndex + 1)/\(max(filteredCalibers.count, 1))")
                .font(BenchTheme.monoSpec(9.0, weight: .regular))
                .foregroundStyle(BenchTheme.pewter)
        }
        .frame(maxWidth: .infinity)
        .padding(.horizontal, 18)
    }

    private var movementCarousel: some View {
        ScrollViewReader { proxy in
            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: 8) {
                    ForEach(filteredCalibers) { cal in
                        let isSel = cal.id == activeHeroCaliber?.id
                        Button {
                            HapticsManager.shared.detent(intensity: 0.32)
                            withAnimation(.easeInOut(duration: 0.2)) {
                                selectedHeroID = cal.id
                            }
                        } label: {
                            VStack(spacing: 4) {
                                Image(CaliberHeroArt.imageName(for: cal))
                                    .resizable()
                                    .scaledToFill()
                                    .frame(width: 56, height: 40)
                                    .clipShape(RoundedRectangle(cornerRadius: 6, style: .continuous))
                                    .overlay(
                                        RoundedRectangle(cornerRadius: 6, style: .continuous)
                                            .stroke(isSel ? BenchTheme.brassBright : BenchTheme.brass.opacity(0.22), lineWidth: isSel ? 1.5 : 0.7)
                                    )
                                Text(cal.name
                                    .replacingOccurrences(of: "Valjoux / ETA ", with: "")
                                    .replacingOccurrences(of: "ETA / Unitas ", with: "Unitas ")
                                    .replacingOccurrences(of: "ETA / Peseux ", with: "Peseux ")
                                    .replacingOccurrences(of: "Seiko / TMI ", with: "")
                                    .replacingOccurrences(of: " / Sellita ", with: "/"))
                                    .font(BenchTheme.monoSpec(7.8, weight: isSel ? .bold : .medium))
                                    .foregroundStyle(isSel ? BenchTheme.brassBright : BenchTheme.pearl.opacity(0.78))
                                    .lineLimit(1)
                                    .frame(width: 68)
                            }
                            .padding(.vertical, 5)
                            .padding(.horizontal, 4)
                            .background(Color.black.opacity(isSel ? 0.44 : 0.20), in: RoundedRectangle(cornerRadius: 8))
                            .overlay(RoundedRectangle(cornerRadius: 8).stroke(isSel ? BenchTheme.brass : Color.clear, lineWidth: 0.9))
                        }
                        .buttonStyle(.plain)
                        .id(cal.id)
                    }
                }
                .padding(.horizontal, 18)
            }
            .onChange(of: selectedHeroID) { _, newID in
                withAnimation(.easeInOut(duration: 0.25)) {
                    proxy.scrollTo(newID, anchor: .center)
                }
            }
        }
    }

    // MARK: - 4. Borderless Sub-Assembly Text Underline Strip

    private func assemblyTextStrip(for hero: Caliber) -> some View {
        let items: [(String, String)] = [
            ("all", "All"),
            ("balance", "Balance"),
            ("pallet", "Escapement"),
            ("geartrain", "Train"),
            ("rotor", "Auto"),
            ("keylessCalendar", "Dial/Date"),
            ("mainplate", "Plate")
        ].filter { k, _ in !(k == "rotor" && !hero.layer3D.hasRotor) }

        return ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 16) {
                ForEach(items, id: \.0) { key, title in
                    let isSel = (key == "all" && heroHighlight == nil) || (heroHighlight == key)
                    Button {
                        HapticsManager.shared.detent(intensity: 0.3)
                        heroHighlight = (key == "all") ? nil : key
                    } label: {
                        VStack(spacing: 4) {
                            Text(title)
                                .font(BenchTheme.monoSpec(9.2, weight: isSel ? .semibold : .regular))
                                .foregroundStyle(isSel ? BenchTheme.brassBright : BenchTheme.pewter)
                            Rectangle()
                                .fill(isSel ? BenchTheme.brass : Color.clear)
                                .frame(height: 1.4)
                        }
                    }
                    .buttonStyle(.plain)
                }
            }
            .padding(.horizontal, 22)
        }
        .padding(.top, 2)
    }

    // MARK: - 5. Refined Atelier Primary Actions

    private func primaryActions(for hero: Caliber) -> some View {
        HStack(spacing: 10) {
            NavigationLink {
                PieceByPieceBenchView(caliber: hero, initialMode: .teardown)
            } label: {
                HStack(spacing: 6) {
                    Image(systemName: "arrow.down")
                        .font(.caption.weight(.semibold))
                    Text("Tear Down")
                        .font(BenchTheme.monoSpec(10.8, weight: .bold))
                        .tracking(0.4)
                }
                .foregroundStyle(BenchTheme.onAccent)
                .frame(maxWidth: .infinity)
                .frame(height: 42)
                .background(BenchTheme.brassGradient, in: RoundedRectangle(cornerRadius: 8, style: .continuous))
            }
            .buttonStyle(.plain)

            NavigationLink {
                PieceByPieceBenchView(caliber: hero, initialMode: .rebuild)
            } label: {
                HStack(spacing: 6) {
                    Image(systemName: "arrow.up")
                        .font(.caption.weight(.semibold))
                    Text("Build Up")
                        .font(BenchTheme.monoSpec(10.8, weight: .semibold))
                        .tracking(0.4)
                }
                .foregroundStyle(BenchTheme.pearl)
                .frame(maxWidth: .infinity)
                .frame(height: 42)
                .background(Color.black.opacity(0.32), in: RoundedRectangle(cornerRadius: 8, style: .continuous))
                .overlay(RoundedRectangle(cornerRadius: 8, style: .continuous).stroke(BenchTheme.brass.opacity(0.55), lineWidth: 0.85))
            }
            .buttonStyle(.plain)
        }
        .padding(.horizontal, 18)
        .padding(.top, 2)
    }

    // MARK: - 6. Spacious Zero-Truncation Utility Row

    private var utilityRow: some View {
        HStack(spacing: 10) {
            Button {
                HapticsManager.shared.detent(intensity: 0.35)
                showMovementID = true
            } label: {
                miniAction(icon: "questionmark.circle", label: "ID Help")
            }
            .buttonStyle(.plain)

            Button {
                HapticsManager.shared.detent(intensity: 0.35)
                showCameraController = true
            } label: {
                miniAction(icon: "video", label: "Camera")
            }
            .buttonStyle(.plain)

            if let hero = activeHeroCaliber {
                NavigationLink {
                    CaliberDetailView(caliber: hero)
                } label: {
                    miniAction(icon: "doc.text", label: "Specs & PDF")
                }
                .buttonStyle(.plain)
            }
        }
        .padding(.horizontal, 18)
    }

    private func miniAction(icon: String, label: String) -> some View {
        HStack(spacing: 5) {
            Image(systemName: icon)
                .font(.system(size: 11.5, weight: .medium))
                .foregroundStyle(BenchTheme.brassBright)
            Text(label)
                .font(BenchTheme.monoSpec(8.8, weight: .medium))
                .foregroundStyle(BenchTheme.pearl.opacity(0.92))
                .lineLimit(1)
        }
        .frame(maxWidth: .infinity)
        .frame(height: 36)
        .background(Color.black.opacity(0.24), in: RoundedRectangle(cornerRadius: 8, style: .continuous))
        .overlay(RoundedRectangle(cornerRadius: 8, style: .continuous).stroke(BenchTheme.brass.opacity(0.28), lineWidth: 0.7))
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
            .padding(.horizontal, 18)
        }
    }

    private var emptySearchCard: some View {
        VStack(spacing: 10) {
            Image(systemName: "magnifyingglass").font(.title2).foregroundStyle(BenchTheme.brass)
            Text("No movements match \"\(searchText)\"").font(.subheadline.weight(.semibold)).foregroundStyle(BenchTheme.pearl)
            Button("Open 3-Step ID Help") { showMovementID = true }
                .font(.caption.weight(.bold)).foregroundStyle(BenchTheme.onAccent)
                .padding(.horizontal, 14).padding(.vertical, 8)
                .background(BenchTheme.brassGradient, in: RoundedRectangle(cornerRadius: 7))
        }
        .frame(maxWidth: .infinity).padding(22).benchCard(cornerRadius: 10).padding(.horizontal, 18)
    }

    private func loadErrorCard(_ err: String) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Label("Catalog Load Error", systemImage: "exclamationmark.triangle.fill").font(.headline).foregroundStyle(BenchTheme.ruby)
            Text(err).font(.caption).foregroundStyle(BenchTheme.pearl)
        }
        .padding(14).frame(maxWidth: .infinity, alignment: .leading)
        .benchCard(cornerRadius: 9, border: BenchTheme.ruby.opacity(0.6)).padding(.horizontal, 18)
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
                .background(Color.black.opacity(isSelected ? 0.38 : 0.22), in: RoundedRectangle(cornerRadius: 9))
                .overlay(RoundedRectangle(cornerRadius: 9).stroke(isSelected ? BenchTheme.brass : BenchTheme.brass.opacity(0.20), lineWidth: isSelected ? 1.0 : 0.65))
            }
        }
        .padding(.horizontal, 18)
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
                .foregroundStyle(selected ? BenchTheme.onAccent : BenchTheme.pearl.opacity(0.9))
                .padding(.horizontal, 10)
                .padding(.vertical, 5.5)
                .background(selected ? BenchTheme.brass : Color.black.opacity(0.24), in: RoundedRectangle(cornerRadius: 6))
                .overlay(RoundedRectangle(cornerRadius: 6).stroke(selected ? BenchTheme.brassBright : BenchTheme.brass.opacity(0.28), lineWidth: 0.7))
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

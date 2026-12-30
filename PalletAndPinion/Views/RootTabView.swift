import SwiftUI

struct RootTabView: View {
    @State private var selectedTab = 0
    @State private var showGlobalRescue = false

    var body: some View {
        TabView(selection: $selectedTab) {
            CaliberLibraryView(onOpenRescue: { showGlobalRescue = true })
                .tabItem {
                    Label("Bench", systemImage: "gearshape.2.fill")
                }
                .tag(0)

            ActiveBenchView(onOpenRescue: { showGlobalRescue = true })
                .tabItem {
                    Label("My Bench", systemImage: "wrench.and.screwdriver.fill")
                }
                .tag(1)

            BenchGuideView()
                .tabItem {
                    Label("Oils & Rules", systemImage: "drop.fill")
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
    @State private var heroResetToken: Int = 0
    @State private var showMovementID = false
    @State private var showCameraController = false
    @State private var showFullScreenHeroCAD = false
    @StateObject private var gravity = RotorGravityMonitor()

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
        if let hit = filteredCalibers.first(where: { $0.id == selectedHeroID }) {
            return hit
        }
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
                VStack(alignment: .leading, spacing: 14) {
                    topCommandBar

                    if let hero = activeHeroCaliber {
                        heroStage(for: hero)
                        heroCardDeck
                        heroActions(for: hero)
                        heroQuickDots
                    } else if store.loadError == nil {
                        emptySearchCard
                    }

                    quickToolsStrip
                    filtersStrip

                    if let err = store.loadError {
                        loadErrorCard(err)
                    }

                    HStack {
                        Text("ALL MOVEMENTS (\(filteredCalibers.count))")
                            .font(BenchTheme.monoSpec(10, weight: .bold))
                            .foregroundStyle(BenchTheme.brass)
                            .tracking(1.2)
                        Spacer()
                        Text("Tap to preview · chevron for specs")
                            .font(.caption2)
                            .foregroundStyle(BenchTheme.pewter)
                    }
                    .padding(.horizontal, 16)
                    .padding(.top, 4)

                    catalogList
                }
                .padding(.vertical, 10)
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
                    showHeroRotor = true
                }
            }
            .onChange(of: selectedHeroID) { _, _ in
                showHeroRotor = true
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
                    showHeroRotor = true
                    HapticsManager.shared.doubleClick()
                }
            }
            .fullScreenCover(isPresented: $showFullScreenHeroCAD) {
                if let hero = activeHeroCaliber,
                   let glb = WatchGLBViewer.bundledGLBFileName(for: hero.id) {
                    FullScreenCADExplorerView(
                        caliber: hero,
                        modelFileName: glb,
                        explodeAmount: 0.0,
                        showRotor: showHeroRotor,
                        preset: "overhead"
                    )
                }
            }
        }
    }

    // MARK: - Top Brand + Search + ID Wizard Bar

    private var topCommandBar: some View {
        VStack(alignment: .leading, spacing: 10) {
            HStack(alignment: .center) {
                VStack(alignment: .leading, spacing: 1) {
                    Text("OFFLINE HOROLOGY BENCH")
                        .font(BenchTheme.monoSpec(9.2, weight: .semibold))
                        .foregroundStyle(BenchTheme.brass)
                        .tracking(1.6)
                    Text("WatchBench")
                        .font(BenchTheme.displayTitle(26))
                        .foregroundStyle(BenchTheme.pearl)
                }
                Spacer()
                Button {
                    HapticsManager.shared.warning()
                    onOpenRescue()
                } label: {
                    HStack(spacing: 4) {
                        Image(systemName: "lifepreserver.fill")
                            .font(.caption.weight(.bold))
                        Text("HELP")
                            .font(BenchTheme.monoSpec(9.5, weight: .bold))
                    }
                    .foregroundStyle(BenchTheme.ruby)
                    .padding(.horizontal, 10)
                    .padding(.vertical, 7)
                    .background(BenchTheme.ruby.opacity(0.14), in: Capsule())
                    .overlay(Capsule().stroke(BenchTheme.ruby.opacity(0.45), lineWidth: 0.8))
                }
                .buttonStyle(.plain)
            }

            HStack(spacing: 8) {
                HStack(spacing: 8) {
                    Image(systemName: "magnifyingglass")
                        .font(.subheadline)
                        .foregroundStyle(BenchTheme.brass)
                    TextField("Search caliber, GMT, chrono…", text: $searchText)
                        .font(.subheadline)
                        .foregroundStyle(BenchTheme.pearl)
                        .tint(BenchTheme.brass)
                        .textInputAutocapitalization(.never)
                        .autocorrectionDisabled()
                    if !searchText.isEmpty {
                        Button {
                            searchText = ""
                        } label: {
                            Image(systemName: "xmark.circle.fill")
                                .font(.subheadline)
                                .foregroundStyle(BenchTheme.pewter)
                        }
                        .buttonStyle(.plain)
                    }
                }
                .padding(.horizontal, 12)
                .padding(.vertical, 10)
                .background(BenchTheme.slateDeep.opacity(0.92), in: Capsule())
                .overlay(Capsule().stroke(BenchTheme.brass.opacity(0.32), lineWidth: 0.9))

                Button {
                    HapticsManager.shared.detent(intensity: 0.45)
                    showMovementID = true
                } label: {
                    HStack(spacing: 5) {
                        Image(systemName: "wand.and.stars")
                            .font(.caption.weight(.bold))
                        Text("ID Wizard")
                            .font(BenchTheme.monoSpec(10.0, weight: .bold))
                    }
                    .foregroundStyle(BenchTheme.obsidian)
                    .padding(.horizontal, 12)
                    .padding(.vertical, 10)
                    .background(BenchTheme.emerald, in: Capsule())
                }
                .buttonStyle(.plain)
            }
        }
        .padding(.horizontal, 16)
    }

    // MARK: - Live Interactive 3D Hero Stage (ONE shared WKWebView!)

    private func heroStage(for hero: Caliber) -> some View {
        let glbFile = WatchGLBViewer.bundledGLBFileName(for: hero.id)
        let hasRotor = WatchGLBViewer.hasAutomaticRotor(for: hero.id)

        return ZStack {
            if let glb = glbFile {
                WatchGLBViewer(
                    modelFileName: glb,
                    explodeAmount: 0.0,
                    showRotor: showHeroRotor,
                    showCase: false,
                    preset: "overhead",
                    resetToken: heroResetToken,
                    rotorAngleRad: (hasRotor && gravity.isEnabled && showHeroRotor) ? gravity.angleRadians : nil
                )
            } else {
                Image(CaliberHeroArt.imageName(for: hero))
                    .resizable()
                    .scaledToFit()
                    .padding(24)
                    .frame(maxWidth: .infinity, maxHeight: .infinity)
                    .background(Color(red: 0.043, green: 0.051, blue: 0.067))
            }

            // Subtle top & bottom overlays so controls stay ultra-legible over gleaming steel
            VStack {
                HStack(alignment: .top, spacing: 6) {
                    Text("\(activeHeroIndex + 1) / \(max(filteredCalibers.count, 1))")
                        .font(BenchTheme.monoSpec(9.5, weight: .bold))
                        .foregroundStyle(BenchTheme.brassBright)
                        .padding(.horizontal, 9)
                        .padding(.vertical, 5)
                        .background(BenchTheme.obsidian.opacity(0.76), in: Capsule())
                        .overlay(Capsule().stroke(BenchTheme.brass.opacity(0.35), lineWidth: 0.7))

                    if WatchGLBViewer.photoTracedCalibers.contains(hero.id) {
                        Text("PHOTO-TRACED CAD")
                            .font(BenchTheme.monoSpec(8.2, weight: .bold))
                            .foregroundStyle(BenchTheme.emerald)
                            .padding(.horizontal, 8)
                            .padding(.vertical, 5)
                            .background(BenchTheme.obsidian.opacity(0.76), in: Capsule())
                    }

                    Spacer()

                    if hasRotor {
                        Button {
                            HapticsManager.shared.detent(intensity: 0.4)
                            showHeroRotor.toggle()
                        } label: {
                            Image(systemName: showHeroRotor ? "eye.slash" : "eye")
                                .font(.caption.weight(.bold))
                                .foregroundStyle(showHeroRotor ? BenchTheme.pearl : BenchTheme.obsidian)
                                .padding(8)
                                .background(showHeroRotor ? BenchTheme.obsidian.opacity(0.78) : BenchTheme.brass, in: Circle())
                        }
                        .buttonStyle(.plain)
                        .accessibilityLabel(showHeroRotor ? "Hide rotor weight" : "Show rotor weight")
                    }

                    Button {
                        HapticsManager.shared.detent(intensity: 0.35)
                        heroResetToken += 1
                    } label: {
                        Image(systemName: "arrow.counterclockwise")
                            .font(.caption.weight(.bold))
                            .foregroundStyle(BenchTheme.pearl)
                            .padding(8)
                            .background(BenchTheme.obsidian.opacity(0.78), in: Circle())
                    }
                    .buttonStyle(.plain)
                    .accessibilityLabel("Reset overhead view")

                    if glbFile != nil {
                        Button {
                            HapticsManager.shared.detent(intensity: 0.4)
                            showFullScreenHeroCAD = true
                        } label: {
                            Image(systemName: "arrow.up.left.and.arrow.down.right")
                                .font(.caption.weight(.bold))
                                .foregroundStyle(BenchTheme.obsidian)
                                .padding(8)
                                .background(BenchTheme.brassBright, in: Circle())
                        }
                        .buttonStyle(.plain)
                        .accessibilityLabel("Open full-screen 3D CAD")
                    }
                }
                .padding(10)

                Spacer()

                // Prev / Next edge chevrons for effortless one-thumb browsing
                HStack {
                    Button { stepHero(by: -1) } label: {
                        Image(systemName: "chevron.left")
                            .font(.subheadline.weight(.bold))
                            .foregroundStyle(BenchTheme.pearl)
                            .frame(width: 34, height: 34)
                            .background(BenchTheme.obsidian.opacity(0.72), in: Circle())
                            .overlay(Circle().stroke(BenchTheme.brass.opacity(0.32), lineWidth: 0.7))
                    }
                    .buttonStyle(.plain)
                    .disabled(filteredCalibers.count <= 1)
                    .opacity(filteredCalibers.count <= 1 ? 0.3 : 1.0)

                    Spacer()

                    Button { stepHero(by: 1) } label: {
                        Image(systemName: "chevron.right")
                            .font(.subheadline.weight(.bold))
                            .foregroundStyle(BenchTheme.pearl)
                            .frame(width: 34, height: 34)
                            .background(BenchTheme.obsidian.opacity(0.72), in: Circle())
                            .overlay(Circle().stroke(BenchTheme.brass.opacity(0.32), lineWidth: 0.7))
                    }
                    .buttonStyle(.plain)
                    .disabled(filteredCalibers.count <= 1)
                    .opacity(filteredCalibers.count <= 1 ? 0.3 : 1.0)
                }
                .padding(.horizontal, 10)
                .padding(.bottom, 10)

                HStack {
                    Text("OVERHEAD LIVE 3D · ORBIT · DRAG WEIGHT · SWIPE CARD BELOW →")
                        .font(BenchTheme.monoSpec(7.6, weight: .semibold))
                        .foregroundStyle(BenchTheme.pewter.opacity(0.92))
                        .padding(.horizontal, 9)
                        .padding(.vertical, 4)
                        .background(BenchTheme.obsidian.opacity(0.72), in: Capsule())
                    Spacer()
                }
                .padding([.horizontal, .bottom], 10)
            }
        }
        .frame(height: 315)
        .clipShape(RoundedRectangle(cornerRadius: 24, style: .continuous))
        .overlay(
            RoundedRectangle(cornerRadius: 24, style: .continuous)
                .stroke(BenchTheme.brass.opacity(0.45), lineWidth: 1.1)
        )
        .shadow(color: Color.black.opacity(0.45), radius: 14, y: 6)
        .padding(.horizontal, 16)
    }

    // MARK: - Swipeable Movement Card Deck (drives the live 3D movement above!)

    private var heroCardDeck: some View {
        TabView(selection: $selectedHeroID) {
            ForEach(filteredCalibers) { cal in
                VStack(alignment: .leading, spacing: 6) {
                    HStack(alignment: .center, spacing: 8) {
                        Text(cal.name)
                            .font(BenchTheme.displayTitle(23))
                            .foregroundStyle(BenchTheme.pearl)
                            .lineLimit(1)
                        Spacer()
                        Text(cal.difficulty.rawValue.uppercased())
                            .font(BenchTheme.monoSpec(9.0, weight: .bold))
                            .foregroundStyle(cal.difficulty.color)
                            .padding(.horizontal, 8)
                            .padding(.vertical, 4)
                            .background(cal.difficulty.color.opacity(0.16), in: Capsule())
                    }
                    Text("\(cal.windingType.rawValue) · \(cal.complications.joined(separator: " · "))")
                        .font(.caption)
                        .foregroundStyle(BenchTheme.pewter)
                        .lineLimit(1)
                    HStack(spacing: 14) {
                        specMini("Ø", cal.specs.diameterMM)
                        specMini("H", cal.specs.heightMM)
                        specMini("J", "\(cal.specs.jewels)")
                        specMini("VPH", "\(cal.specs.vph)")
                        specMini("SCR", "\(cal.specs.screwCountApprox)")
                    }
                }
                .padding(.horizontal, 16)
                .padding(.vertical, 12)
                .frame(maxWidth: .infinity, alignment: .leading)
                .benchCard(cornerRadius: 18, border: BenchTheme.brass.opacity(0.32))
                .padding(.horizontal, 16)
                .tag(cal.id)
            }
        }
        .tabViewStyle(.page(indexDisplayMode: .never))
        .frame(height: 112)
    }

    // MARK: - Direct Action Buttons tied to Displayed Movement

    private func heroActions(for hero: Caliber) -> some View {
        VStack(spacing: 8) {
            HStack(spacing: 8) {
                NavigationLink {
                    PieceByPieceBenchView(caliber: hero, initialMode: .teardown)
                } label: {
                    Label("Tear Down", systemImage: "arrow.up.circle.fill")
                        .font(.subheadline.weight(.bold))
                        .foregroundStyle(BenchTheme.obsidian)
                        .frame(maxWidth: .infinity)
                        .frame(height: 44)
                        .background(BenchTheme.brassBright, in: RoundedRectangle(cornerRadius: 14, style: .continuous))
                }
                .buttonStyle(.plain)

                NavigationLink {
                    PieceByPieceBenchView(caliber: hero, initialMode: .rebuild)
                } label: {
                    Label("Build Up", systemImage: "arrow.down.circle.fill")
                        .font(.subheadline.weight(.bold))
                        .foregroundStyle(BenchTheme.obsidian)
                        .frame(maxWidth: .infinity)
                        .frame(height: 44)
                        .background(BenchTheme.emerald, in: RoundedRectangle(cornerRadius: 14, style: .continuous))
                }
                .buttonStyle(.plain)
            }

            HStack(spacing: 8) {
                NavigationLink {
                    CaliberDetailView(caliber: hero)
                } label: {
                    Label("Specs, Oils & BOM", systemImage: "list.bullet.rectangle.portrait")
                        .font(.caption.weight(.bold))
                        .foregroundStyle(BenchTheme.pearl)
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 9)
                        .background(BenchTheme.slateSurface, in: Capsule())
                        .overlay(Capsule().stroke(BenchTheme.brass.opacity(0.28), lineWidth: 0.8))
                }
                .buttonStyle(.plain)

                if WatchGLBViewer.bundledGLBFileName(for: hero.id) != nil {
                    Button {
                        HapticsManager.shared.detent(intensity: 0.4)
                        showFullScreenHeroCAD = true
                    } label: {
                        Label("Full 3D", systemImage: "cube.transparent.fill")
                            .font(.caption.weight(.bold))
                            .foregroundStyle(BenchTheme.brassBright)
                            .padding(.horizontal, 16)
                            .padding(.vertical, 9)
                            .background(BenchTheme.slateSurface, in: Capsule())
                            .overlay(Capsule().stroke(BenchTheme.brass.opacity(0.35), lineWidth: 0.8))
                    }
                    .buttonStyle(.plain)
                }
            }
        }
        .padding(.horizontal, 16)
    }

    // MARK: - Horizontal Jump-To Movement Strip

    private var heroQuickDots: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 6) {
                ForEach(filteredCalibers) { cal in
                    let isActive = cal.id == activeHeroCaliber?.id
                    Button {
                        HapticsManager.shared.detent(intensity: 0.3)
                        withAnimation(.easeInOut(duration: 0.22)) {
                            selectedHeroID = cal.id
                        }
                    } label: {
                        Text(cal.name.replacingOccurrences(of: "ETA / Unitas ", with: "").replacingOccurrences(of: "ETA / Peseux ", with: ""))
                            .font(BenchTheme.monoSpec(9.0, weight: isActive ? .bold : .semibold))
                            .foregroundStyle(isActive ? BenchTheme.obsidian : BenchTheme.pearl.opacity(0.85))
                            .padding(.horizontal, 10)
                            .padding(.vertical, 6)
                            .background(isActive ? BenchTheme.brass : BenchTheme.slateDeep, in: Capsule())
                            .overlay(Capsule().stroke(isActive ? BenchTheme.brassBright : BenchTheme.slateBorder, lineWidth: 0.7))
                    }
                    .buttonStyle(.plain)
                }
            }
            .padding(.horizontal, 16)
        }
    }

    private func stepHero(by delta: Int) {
        guard filteredCalibers.count > 1 else { return }
        HapticsManager.shared.detent(intensity: 0.35)
        let n = filteredCalibers.count
        let nextIdx = (activeHeroIndex + delta + n) % n
        withAnimation(.easeInOut(duration: 0.24)) {
            selectedHeroID = filteredCalibers[nextIdx].id
        }
    }

    // MARK: - Secondary Tools & Filters Below the Fold

    private var quickToolsStrip: some View {
        HStack(spacing: 10) {
            Button {
                HapticsManager.shared.detent(intensity: 0.4)
                showCameraController = true
            } label: {
                HStack(spacing: 8) {
                    Image(systemName: "video.badge.waveform.fill")
                        .foregroundStyle(BenchTheme.bluedSteel)
                    VStack(alignment: .leading, spacing: 1) {
                        Text("Camera Bench")
                            .font(.caption.weight(.bold))
                            .foregroundStyle(BenchTheme.pearl)
                        Text("Dual-device AR")
                            .font(.caption2)
                            .foregroundStyle(BenchTheme.pewter)
                    }
                    Spacer()
                }
                .padding(11)
                .benchCard(cornerRadius: 14, border: BenchTheme.bluedSteel.opacity(0.35))
            }
            .buttonStyle(.plain)

            Button {
                HapticsManager.shared.detent(intensity: 0.4)
                showMovementID = true
            } label: {
                HStack(spacing: 8) {
                    Image(systemName: "wand.and.stars")
                        .foregroundStyle(BenchTheme.emerald)
                    VStack(alignment: .leading, spacing: 1) {
                        Text("ID Wizard")
                            .font(.caption.weight(.bold))
                            .foregroundStyle(BenchTheme.pearl)
                        Text("Marks & clones")
                            .font(.caption2)
                            .foregroundStyle(BenchTheme.pewter)
                    }
                    Spacer()
                }
                .padding(11)
                .benchCard(cornerRadius: 14, border: BenchTheme.emerald.opacity(0.35))
            }
            .buttonStyle(.plain)
        }
        .padding(.horizontal, 16)
    }

    private var filtersStrip: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 8) {
                pill("All", selected: windingFilter == nil && difficultyFilter == nil) {
                    windingFilter = nil
                    difficultyFilter = nil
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
        }
    }

    private var emptySearchCard: some View {
        VStack(spacing: 10) {
            Image(systemName: "magnifyingglass")
                .font(.title2)
                .foregroundStyle(BenchTheme.brass)
            Text("No movements match \"\(searchText)\"")
                .font(.subheadline.weight(.semibold))
                .foregroundStyle(BenchTheme.pearl)
            Button("Try Guided ID Wizard") {
                showMovementID = true
            }
            .font(.caption.weight(.bold))
            .foregroundStyle(BenchTheme.obsidian)
            .padding(.horizontal, 14)
            .padding(.vertical, 8)
            .background(BenchTheme.emerald, in: Capsule())
        }
        .frame(maxWidth: .infinity)
        .padding(24)
        .benchCard(cornerRadius: 20)
        .padding(.horizontal, 16)
    }

    private func loadErrorCard(_ err: String) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Label("Catalog Load Error", systemImage: "exclamationmark.triangle.fill")
                .font(.headline)
                .foregroundStyle(BenchTheme.ruby)
            Text(err)
                .font(.caption)
                .foregroundStyle(BenchTheme.pearl)
        }
        .padding(14)
        .frame(maxWidth: .infinity, alignment: .leading)
        .benchCard(cornerRadius: 14, border: BenchTheme.ruby.opacity(0.6))
        .padding(.horizontal, 16)
    }

    private var catalogList: some View {
        VStack(spacing: 10) {
            ForEach(filteredCalibers) { cal in
                let isSelected = cal.id == activeHeroCaliber?.id
                HStack(spacing: 10) {
                    Button {
                        HapticsManager.shared.detent(intensity: 0.35)
                        selectedHeroID = cal.id
                    } label: {
                        HStack(spacing: 12) {
                            Image(CaliberHeroArt.imageName(for: cal))
                                .resizable()
                                .scaledToFill()
                                .frame(width: 52, height: 52)
                                .clipShape(RoundedRectangle(cornerRadius: 11, style: .continuous))
                                .overlay(
                                    RoundedRectangle(cornerRadius: 11, style: .continuous)
                                        .stroke(isSelected ? BenchTheme.brassBright : BenchTheme.brass.opacity(0.3), lineWidth: isSelected ? 1.5 : 0.8)
                                )
                            VStack(alignment: .leading, spacing: 3) {
                                Text(cal.name)
                                    .font(BenchTheme.displayTitle(17))
                                    .foregroundStyle(BenchTheme.pearl)
                                    .lineLimit(1)
                                Text("\(cal.windingType.rawValue) · \(cal.specs.diameterMM) · \(cal.specs.jewels)J · \(cal.specs.vph) vph")
                                    .font(BenchTheme.monoSpec(9.5))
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
                        Image(systemName: "chevron.right.circle.fill")
                            .font(.title3)
                            .foregroundStyle(isSelected ? BenchTheme.brassBright : BenchTheme.brass.opacity(0.65))
                    }
                    .buttonStyle(.plain)
                }
                .padding(11)
                .benchCard(cornerRadius: 16, border: isSelected ? BenchTheme.brassBright.opacity(0.65) : BenchTheme.brass.opacity(0.18))
            }
        }
        .padding(.horizontal, 16)
    }

    private func specMini(_ k: String, _ v: String) -> some View {
        VStack(alignment: .leading, spacing: 1) {
            Text(k)
                .font(BenchTheme.monoSpec(8.5))
                .foregroundStyle(BenchTheme.pewter.opacity(0.8))
            Text(v)
                .font(BenchTheme.monoSpec(10.5, weight: .semibold))
                .foregroundStyle(BenchTheme.pearl)
        }
    }

    private func pill(_ title: String, selected: Bool, action: @escaping () -> Void) -> some View {
        Button {
            HapticsManager.shared.detent(intensity: 0.35)
            action()
        } label: {
            Text(title)
                .font(.caption.weight(.semibold))
                .foregroundStyle(selected ? BenchTheme.obsidian : BenchTheme.pearl)
                .padding(.horizontal, 12)
                .padding(.vertical, 7)
                .background(selected ? BenchTheme.brass : BenchTheme.slateSurface, in: Capsule())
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
                VStack(alignment: .leading, spacing: 16) {
                    let active = store.recentActiveSessions()
                    if active.isEmpty {
                        VStack(spacing: 14) {
                            Image(systemName: "tray.full.fill")
                                .font(.system(size: 42))
                                .foregroundStyle(BenchTheme.brass.opacity(0.8))
                            Text("Your bench is clear")
                                .font(BenchTheme.displayTitle(24))
                                .foregroundStyle(BenchTheme.pearl)
                            Text("Open any caliber to start a guided teardown, capture on-device macro photos, drop screw pins, and assign parts-tray pockets.")
                                .font(.subheadline)
                                .foregroundStyle(BenchTheme.pewter)
                                .multilineTextAlignment(.center)
                            Button("Launch HELP Rescue Mode", action: onOpenRescue)
                                .font(.subheadline.weight(.semibold))
                                .foregroundStyle(BenchTheme.obsidian)
                                .padding(.horizontal, 18)
                                .padding(.vertical, 10)
                                .background(BenchTheme.ruby, in: Capsule())
                        }
                        .frame(maxWidth: .infinity)
                        .padding(28)
                        .benchCard()
                    } else {
                        ForEach(active) { session in
                            if let cal = store.caliber(for: session.caliberID) {
                                NavigationLink {
                                    CaliberDetailView(caliber: cal)
                                } label: {
                                    VStack(alignment: .leading, spacing: 8) {
                                        Text(cal.name)
                                            .font(BenchTheme.displayTitle(22))
                                            .foregroundStyle(BenchTheme.pearl)
                                        Text("Teardown: \(store.completedTeardownCount(for: cal))/\(cal.steps.count) · Rebuild: \(store.completedRebuildCount(for: cal))/\(cal.steps.count)")
                                            .font(BenchTheme.monoSpec(12))
                                            .foregroundStyle(BenchTheme.brass)
                                    }
                                    .frame(maxWidth: .infinity, alignment: .leading)
                                    .padding(16)
                                    .benchCard()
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
                VStack(alignment: .leading, spacing: 14) {
                    guideCard("Moebius 9010 (Light Oil)", "Fast-moving low-torque pivots: balance cap jewels, escape wheel pivots, fourth and third wheels.", BenchTheme.brass)
                    guideCard("Moebius 9415 (Escapement Grease)", "Specialized thixotropic grease strictly for pallet fork ruby impulse stones—stays put at high beat rates.", BenchTheme.ruby)
                    guideCard("Moebius HP-1300 / 9504", "High-pressure oil & grease for barrel arbors, cannon pinion friction fits, setting lever posts, and chronograph cams.", BenchTheme.bluedSteel)
                    guideCard("Moebius 8200 / 8217", "Mainspring lubrication (8200) and automatic slipping bridle braking grease (8217) on barrel walls.", BenchTheme.emerald)
                    guideCard("Cleaning Golden Rule", "NEVER put balance hairsprings, pallet forks (shellac!), or printed date/day wheels into an ultrasonic cleaner.", BenchTheme.amberWarn)
                    guideCard("Zero Tracking Promise", "WatchBench works 100% offline. Macro photos, pin maps, and tray notes stay strictly inside your iPhone’s Documents storage.", BenchTheme.pewter)
                }
                .padding(16)
            }
            .benchBackdrop()
            .navigationTitle("Oils & Rules")
        }
    }

    private func guideCard(_ title: String, _ body: String, _ color: Color) -> some View {
        VStack(alignment: .leading, spacing: 5) {
            Text(title)
                .font(.headline)
                .foregroundStyle(color)
            Text(body)
                .font(.subheadline)
                .foregroundStyle(BenchTheme.pearl.opacity(0.9))
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(14)
        .benchCard(border: color.opacity(0.32))
    }
}

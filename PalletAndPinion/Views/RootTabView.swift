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
                VStack(alignment: .leading, spacing: 10) {
                    topCommandBar

                    if let hero = activeHeroCaliber {
                        heroStage(for: hero)
                        heroCardDeck
                        heroActions(for: hero)
                        heroQuickChips
                    } else if store.loadError == nil {
                        emptySearchCard
                    }

                    quickToolsRow
                    filtersStrip

                    if let err = store.loadError {
                        loadErrorCard(err)
                    }

                    HStack {
                        Text("CATALOG · \(filteredCalibers.count) MOVEMENTS")
                            .font(BenchTheme.monoSpec(9.5, weight: .bold))
                            .foregroundStyle(BenchTheme.brass)
                            .tracking(1.1)
                        Spacer()
                        Text("Tap to load on mat")
                            .font(.caption2)
                            .foregroundStyle(BenchTheme.pewter)
                    }
                    .padding(.horizontal, 16)
                    .padding(.top, 4)

                    catalogList
                }
                .padding(.top, 6)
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

    // MARK: - Engraved Header + Search + ID Button

    private var topCommandBar: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack(alignment: .center) {
                VStack(alignment: .leading, spacing: 0) {
                    Text("HOROLOGICAL SERVICE BENCH")
                        .font(BenchTheme.monoSpec(8.5, weight: .semibold))
                        .foregroundStyle(BenchTheme.brass)
                        .tracking(1.5)
                    Text("WatchBench")
                        .font(BenchTheme.displayTitle(24))
                        .foregroundStyle(BenchTheme.pearl)
                }
                Spacer()
                Button {
                    HapticsManager.shared.warning()
                    onOpenRescue()
                } label: {
                    HStack(spacing: 4) {
                        Image(systemName: "lifepreserver")
                            .font(.caption.weight(.semibold))
                        Text("Stuck?")
                            .font(BenchTheme.monoSpec(9.5, weight: .bold))
                    }
                    .foregroundStyle(BenchTheme.ruby)
                    .padding(.horizontal, 10)
                    .padding(.vertical, 6)
                    .background(BenchTheme.slateDeep, in: RoundedRectangle(cornerRadius: 6, style: .continuous))
                    .overlay(RoundedRectangle(cornerRadius: 6, style: .continuous).stroke(BenchTheme.ruby.opacity(0.45), lineWidth: 0.9))
                }
                .buttonStyle(.plain)
            }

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
                        Button {
                            searchText = ""
                        } label: {
                            Image(systemName: "xmark.circle.fill")
                                .font(.caption)
                                .foregroundStyle(BenchTheme.pewter)
                        }
                        .buttonStyle(.plain)
                    }
                }
                .padding(.horizontal, 10)
                .padding(.vertical, 8)
                .background(BenchTheme.slateDeep, in: RoundedRectangle(cornerRadius: 7, style: .continuous))
                .overlay(RoundedRectangle(cornerRadius: 7, style: .continuous).stroke(BenchTheme.slateBorder, lineWidth: 0.9))

                Button {
                    HapticsManager.shared.detent(intensity: 0.45)
                    showMovementID = true
                } label: {
                    HStack(spacing: 5) {
                        Image(systemName: "questionmark.circle")
                            .font(.caption.weight(.bold))
                        Text("ID Help")
                            .font(BenchTheme.monoSpec(9.5, weight: .bold))
                    }
                    .foregroundStyle(BenchTheme.onAccent)
                    .padding(.horizontal, 11)
                    .padding(.vertical, 9)
                    .background(BenchTheme.emerald, in: RoundedRectangle(cornerRadius: 7, style: .continuous))
                }
                .buttonStyle(.plain)
            }
        }
        .padding(.horizontal, 16)
    }

    // MARK: - Live Interactive 3D Movement on Bergeon Bench Mat

    private func heroStage(for hero: Caliber) -> some View {
        let glbFile = WatchGLBViewer.bundledGLBFileName(for: hero.id)
        let hasRotor = WatchGLBViewer.hasAutomaticRotor(for: hero.id)

        return ZStack {
            BenchTheme.benchMat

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
                    .padding(20)
            }

            VStack {
                HStack(alignment: .top, spacing: 6) {
                    Text("\(activeHeroIndex + 1)/\(max(filteredCalibers.count, 1))")
                        .font(BenchTheme.monoSpec(9.0, weight: .bold))
                        .foregroundStyle(BenchTheme.onAccent)
                        .padding(.horizontal, 7)
                        .padding(.vertical, 4)
                        .background(Color.black.opacity(0.45), in: RoundedRectangle(cornerRadius: 4, style: .continuous))

                    if WatchGLBViewer.photoTracedCalibers.contains(hero.id) {
                        Text("PHOTO-TRACED")
                            .font(BenchTheme.monoSpec(7.8, weight: .bold))
                            .foregroundStyle(Color(red: 0.72, green: 0.90, blue: 0.80))
                            .padding(.horizontal, 7)
                            .padding(.vertical, 4)
                            .background(Color.black.opacity(0.45), in: RoundedRectangle(cornerRadius: 4, style: .continuous))
                    }

                    Spacer()

                    if hasRotor {
                        Button {
                            HapticsManager.shared.detent(intensity: 0.4)
                            showHeroRotor.toggle()
                        } label: {
                            Image(systemName: showHeroRotor ? "eye.slash" : "eye")
                                .font(.caption2.weight(.bold))
                                .foregroundStyle(BenchTheme.onAccent)
                                .frame(width: 28, height: 28)
                                .background(showHeroRotor ? Color.black.opacity(0.45) : BenchTheme.brass, in: RoundedRectangle(cornerRadius: 5, style: .continuous))
                        }
                        .buttonStyle(.plain)
                    }

                    Button {
                        HapticsManager.shared.detent(intensity: 0.35)
                        heroResetToken += 1
                    } label: {
                        Image(systemName: "arrow.counterclockwise")
                            .font(.caption2.weight(.bold))
                            .foregroundStyle(BenchTheme.onAccent)
                            .frame(width: 28, height: 28)
                            .background(Color.black.opacity(0.45), in: RoundedRectangle(cornerRadius: 5, style: .continuous))
                    }
                    .buttonStyle(.plain)

                    if glbFile != nil {
                        Button {
                            HapticsManager.shared.detent(intensity: 0.4)
                            showFullScreenHeroCAD = true
                        } label: {
                            Image(systemName: "arrow.up.left.and.arrow.down.right")
                                .font(.caption2.weight(.bold))
                                .foregroundStyle(BenchTheme.onAccent)
                                .frame(width: 28, height: 28)
                                .background(BenchTheme.brass, in: RoundedRectangle(cornerRadius: 5, style: .continuous))
                        }
                        .buttonStyle(.plain)
                    }
                }
                .padding(8)

                Spacer()

                HStack {
                    Button { stepHero(by: -1) } label: {
                        Image(systemName: "chevron.left")
                            .font(.caption.weight(.bold))
                            .foregroundStyle(BenchTheme.onAccent)
                            .frame(width: 28, height: 28)
                            .background(Color.black.opacity(0.42), in: RoundedRectangle(cornerRadius: 5, style: .continuous))
                    }
                    .buttonStyle(.plain)
                    .disabled(filteredCalibers.count <= 1)

                    Spacer()

                    Button { stepHero(by: 1) } label: {
                        Image(systemName: "chevron.right")
                            .font(.caption.weight(.bold))
                            .foregroundStyle(BenchTheme.onAccent)
                            .frame(width: 28, height: 28)
                            .background(Color.black.opacity(0.42), in: RoundedRectangle(cornerRadius: 5, style: .continuous))
                    }
                    .buttonStyle(.plain)
                    .disabled(filteredCalibers.count <= 1)
                }
                .padding(.horizontal, 8)
                .padding(.bottom, 6)

                HStack {
                    Text("Drag to orbit · Spin weight · Swipe card below")
                        .font(BenchTheme.monoSpec(7.8, weight: .medium))
                        .foregroundStyle(Color.white.opacity(0.78))
                        .padding(.horizontal, 7)
                        .padding(.vertical, 3)
                        .background(Color.black.opacity(0.35), in: RoundedRectangle(cornerRadius: 4, style: .continuous))
                    Spacer()
                }
                .padding([.horizontal, .bottom], 8)
            }
        }
        .frame(height: 268)
        .clipShape(RoundedRectangle(cornerRadius: 10, style: .continuous))
        .overlay(
            RoundedRectangle(cornerRadius: 10, style: .continuous)
                .stroke(BenchTheme.brass.opacity(0.55), lineWidth: 1.1)
        )
        .padding(.horizontal, 16)
    }

    // MARK: - Swipeable Technical Spec Plate

    private var heroCardDeck: some View {
        TabView(selection: $selectedHeroID) {
            ForEach(filteredCalibers) { cal in
                let dedupComps = cal.complications.filter {
                    $0.caseInsensitiveCompare(cal.windingType.rawValue) != .orderedSame
                }
                let subtitle = ([cal.windingType.rawValue] + dedupComps).joined(separator: " · ")

                VStack(alignment: .leading, spacing: 5) {
                    HStack(alignment: .center, spacing: 8) {
                        Text(cal.name)
                            .font(BenchTheme.displayTitle(20))
                            .foregroundStyle(BenchTheme.pearl)
                            .lineLimit(1)
                        Spacer()
                        Text(cal.difficulty.rawValue.uppercased())
                            .font(BenchTheme.monoSpec(8.5, weight: .bold))
                            .foregroundStyle(cal.difficulty.color)
                            .padding(.horizontal, 7)
                            .padding(.vertical, 3)
                            .overlay(RoundedRectangle(cornerRadius: 4, style: .continuous).stroke(cal.difficulty.color.opacity(0.55), lineWidth: 0.8))
                    }
                    Text(subtitle)
                        .font(.caption)
                        .foregroundStyle(BenchTheme.pewter)
                        .lineLimit(1)

                    Rectangle()
                        .fill(BenchTheme.slateBorder)
                        .frame(height: 0.7)
                        .padding(.vertical, 1)

                    HStack(spacing: 0) {
                        specMini("DIAM", cal.specs.diameterMM)
                        specMini("HT", cal.specs.heightMM)
                        specMini("JEWELS", "\(cal.specs.jewels)")
                        specMini("VPH", "\(cal.specs.vph)")
                        specMini("SCREWS", "\(cal.specs.screwCountApprox)")
                    }
                }
                .padding(.horizontal, 13)
                .padding(.vertical, 10)
                .frame(maxWidth: .infinity, alignment: .leading)
                .benchCard(cornerRadius: 9, border: BenchTheme.brass.opacity(0.38))
                .padding(.horizontal, 16)
                .tag(cal.id)
            }
        }
        .tabViewStyle(.page(indexDisplayMode: .never))
        .frame(height: 98)
    }

    // MARK: - Sharp Machined Action Buttons (Tear Down ↓ / Build Up ↑)

    private func heroActions(for hero: Caliber) -> some View {
        VStack(spacing: 7) {
            HStack(spacing: 8) {
                NavigationLink {
                    PieceByPieceBenchView(caliber: hero, initialMode: .teardown)
                } label: {
                    HStack(spacing: 6) {
                        Image(systemName: "arrow.down")
                            .font(.caption.weight(.bold))
                        Text("Tear Down")
                            .font(BenchTheme.monoSpec(11.5, weight: .bold))
                    }
                    .foregroundStyle(BenchTheme.onAccent)
                    .frame(maxWidth: .infinity)
                    .frame(height: 38)
                    .background(BenchTheme.brass, in: RoundedRectangle(cornerRadius: 7, style: .continuous))
                    .overlay(RoundedRectangle(cornerRadius: 7, style: .continuous).stroke(BenchTheme.brassDim, lineWidth: 0.8))
                }
                .buttonStyle(.plain)

                NavigationLink {
                    PieceByPieceBenchView(caliber: hero, initialMode: .rebuild)
                } label: {
                    HStack(spacing: 6) {
                        Image(systemName: "arrow.up")
                            .font(.caption.weight(.bold))
                        Text("Build Up")
                            .font(BenchTheme.monoSpec(11.5, weight: .bold))
                    }
                    .foregroundStyle(BenchTheme.onAccent)
                    .frame(maxWidth: .infinity)
                    .frame(height: 38)
                    .background(BenchTheme.emerald, in: RoundedRectangle(cornerRadius: 7, style: .continuous))
                    .overlay(RoundedRectangle(cornerRadius: 7, style: .continuous).stroke(Color.black.opacity(0.18), lineWidth: 0.8))
                }
                .buttonStyle(.plain)
            }

            HStack(spacing: 8) {
                NavigationLink {
                    CaliberDetailView(caliber: hero)
                } label: {
                    HStack(spacing: 5) {
                        Image(systemName: "doc.text")
                            .font(.caption2.weight(.semibold))
                        Text("Specs, Oils & Parts List")
                            .font(BenchTheme.monoSpec(10.0, weight: .semibold))
                    }
                    .foregroundStyle(BenchTheme.pearl)
                    .frame(maxWidth: .infinity)
                    .frame(height: 32)
                    .background(BenchTheme.slateDeep, in: RoundedRectangle(cornerRadius: 7, style: .continuous))
                    .overlay(RoundedRectangle(cornerRadius: 7, style: .continuous).stroke(BenchTheme.slateBorder, lineWidth: 0.85))
                }
                .buttonStyle(.plain)

                if WatchGLBViewer.bundledGLBFileName(for: hero.id) != nil {
                    Button {
                        HapticsManager.shared.detent(intensity: 0.4)
                        showFullScreenHeroCAD = true
                    } label: {
                        HStack(spacing: 5) {
                            Image(systemName: "cube")
                                .font(.caption2.weight(.semibold))
                            Text("3D")
                                .font(BenchTheme.monoSpec(10.0, weight: .bold))
                        }
                        .foregroundStyle(BenchTheme.brass)
                        .padding(.horizontal, 14)
                        .frame(height: 32)
                        .background(BenchTheme.slateDeep, in: RoundedRectangle(cornerRadius: 7, style: .continuous))
                        .overlay(RoundedRectangle(cornerRadius: 7, style: .continuous).stroke(BenchTheme.brass.opacity(0.45), lineWidth: 0.85))
                    }
                    .buttonStyle(.plain)
                }
            }
        }
        .padding(.horizontal, 16)
    }

    // MARK: - Compact Engraved Movement Tabs

    private var heroQuickChips: some View {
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
                        Text(cal.name
                            .replacingOccurrences(of: "ETA / Unitas ", with: "")
                            .replacingOccurrences(of: "ETA / Peseux ", with: "")
                            .replacingOccurrences(of: "Valjoux / ETA ", with: "Valjoux "))
                            .font(BenchTheme.monoSpec(8.8, weight: isActive ? .bold : .medium))
                            .foregroundStyle(isActive ? BenchTheme.onAccent : BenchTheme.pewter)
                            .padding(.horizontal, 9)
                            .padding(.vertical, 5)
                            .background(isActive ? BenchTheme.pearl : BenchTheme.slateDeep, in: RoundedRectangle(cornerRadius: 5, style: .continuous))
                            .overlay(RoundedRectangle(cornerRadius: 5, style: .continuous).stroke(isActive ? BenchTheme.pearl : BenchTheme.slateBorder, lineWidth: 0.7))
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

    // MARK: - Equal-Height Secondary Tools Row

    private var quickToolsRow: some View {
        HStack(spacing: 8) {
            Button {
                HapticsManager.shared.detent(intensity: 0.4)
                showCameraController = true
            } label: {
                HStack(spacing: 9) {
                    Image(systemName: "video.fill")
                        .font(.subheadline)
                        .foregroundStyle(BenchTheme.bluedSteel)
                        .frame(width: 24)
                    VStack(alignment: .leading, spacing: 1) {
                        Text("Camera Bench")
                            .font(.caption.weight(.bold))
                            .foregroundStyle(BenchTheme.pearl)
                            .lineLimit(1)
                        Text("Dual-device overlay")
                            .font(.caption2)
                            .foregroundStyle(BenchTheme.pewter)
                            .lineLimit(1)
                    }
                    Spacer(minLength: 0)
                }
                .padding(.horizontal, 11)
                .frame(maxWidth: .infinity, minHeight: 50, maxHeight: 50)
                .benchCard(cornerRadius: 8, border: BenchTheme.bluedSteel.opacity(0.32))
            }
            .buttonStyle(.plain)

            Button {
                HapticsManager.shared.warning()
                onOpenRescue()
            } label: {
                HStack(spacing: 9) {
                    Image(systemName: "lifepreserver.fill")
                        .font(.subheadline)
                        .foregroundStyle(BenchTheme.ruby)
                        .frame(width: 24)
                    VStack(alignment: .leading, spacing: 1) {
                        Text("Stuck? Rescue")
                            .font(.caption.weight(.bold))
                            .foregroundStyle(BenchTheme.pearl)
                            .lineLimit(1)
                        Text("Rebuild or teardown")
                            .font(.caption2)
                            .foregroundStyle(BenchTheme.pewter)
                            .lineLimit(1)
                    }
                    Spacer(minLength: 0)
                }
                .padding(.horizontal, 11)
                .frame(maxWidth: .infinity, minHeight: 50, maxHeight: 50)
                .benchCard(cornerRadius: 8, border: BenchTheme.ruby.opacity(0.32))
            }
            .buttonStyle(.plain)
        }
        .padding(.horizontal, 16)
    }

    private var filtersStrip: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 6) {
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
            Button("Open 3-Step ID Help") {
                showMovementID = true
            }
            .font(.caption.weight(.bold))
            .foregroundStyle(BenchTheme.onAccent)
            .padding(.horizontal, 14)
            .padding(.vertical, 8)
            .background(BenchTheme.emerald, in: RoundedRectangle(cornerRadius: 6))
        }
        .frame(maxWidth: .infinity)
        .padding(22)
        .benchCard(cornerRadius: 10)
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
        .benchCard(cornerRadius: 9, border: BenchTheme.ruby.opacity(0.6))
        .padding(.horizontal, 16)
    }

    private var catalogList: some View {
        VStack(spacing: 8) {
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
                                .frame(width: 48, height: 48)
                                .clipShape(RoundedRectangle(cornerRadius: 6, style: .continuous))
                                .overlay(
                                    RoundedRectangle(cornerRadius: 6, style: .continuous)
                                        .stroke(isSelected ? BenchTheme.brass : BenchTheme.slateBorder, lineWidth: isSelected ? 1.5 : 0.8)
                                )
                            VStack(alignment: .leading, spacing: 2) {
                                Text(cal.name)
                                    .font(BenchTheme.displayTitle(16))
                                    .foregroundStyle(BenchTheme.pearl)
                                    .lineLimit(1)
                                Text("\(cal.windingType.rawValue) · \(cal.specs.diameterMM) · \(cal.specs.jewels)J · \(cal.specs.vph) vph")
                                    .font(BenchTheme.monoSpec(9.0))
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
                            .foregroundStyle(isSelected ? BenchTheme.brass : BenchTheme.pewter)
                            .padding(8)
                    }
                    .buttonStyle(.plain)
                }
                .padding(9)
                .benchCard(cornerRadius: 8, border: isSelected ? BenchTheme.brass : BenchTheme.slateBorder)
            }
        }
        .padding(.horizontal, 16)
    }

    private func specMini(_ k: String, _ v: String) -> some View {
        VStack(alignment: .leading, spacing: 1) {
            Text(k)
                .font(BenchTheme.monoSpec(7.6, weight: .semibold))
                .foregroundStyle(BenchTheme.pewter)
            Text(v)
                .font(BenchTheme.monoSpec(10.0, weight: .semibold))
                .foregroundStyle(BenchTheme.pearl)
                .lineLimit(1)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }

    private func pill(_ title: String, selected: Bool, action: @escaping () -> Void) -> some View {
        Button {
            HapticsManager.shared.detent(intensity: 0.35)
            action()
        } label: {
            Text(title)
                .font(BenchTheme.monoSpec(9.2, weight: selected ? .bold : .medium))
                .foregroundStyle(selected ? BenchTheme.onAccent : BenchTheme.pearl)
                .padding(.horizontal, 10)
                .padding(.vertical, 6)
                .background(selected ? BenchTheme.brass : BenchTheme.slateDeep, in: RoundedRectangle(cornerRadius: 5, style: .continuous))
                .overlay(RoundedRectangle(cornerRadius: 5, style: .continuous).stroke(selected ? BenchTheme.brass : BenchTheme.slateBorder, lineWidth: 0.8))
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
                .foregroundStyle(BenchTheme.pearl.opacity(0.9))
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(13)
        .benchCard(cornerRadius: 8, border: color.opacity(0.35))
    }
}

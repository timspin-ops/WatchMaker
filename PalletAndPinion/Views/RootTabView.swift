import SwiftUI

struct RootTabView: View {
    @State private var selectedTab = 0
    @State private var showGlobalRescue = false

    var body: some View {
        TabView(selection: $selectedTab) {
            CaliberLibraryView(onOpenRescue: { showGlobalRescue = true })
                .tabItem {
                    Label("Calibers", systemImage: "gearshape.2.fill")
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
    @State private var showTeardownPicker = false
    @State private var showMovementID = false
    @State private var showCameraController = false

    private var filteredCalibers: [Caliber] {
        store.calibers.filter { cal in
            let matchesWinding = windingFilter == nil || cal.windingType == windingFilter
            let matchesDiff = difficultyFilter == nil || cal.difficulty == difficultyFilter
            let q = searchText.trimmingCharacters(in: .whitespacesAndNewlines)
            let matchesSearch = q.isEmpty
                || cal.name.localizedCaseInsensitiveContains(q)
                || cal.summary.localizedCaseInsensitiveContains(q)
                || cal.complications.contains(where: { $0.localizedCaseInsensitiveContains(q) })
            return matchesWinding && matchesDiff && matchesSearch
        }
    }

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 18) {
                    // Header Brand Block
                    VStack(alignment: .leading, spacing: 4) {
                        Text("OFFLINE HOROLOGY BENCH")
                            .font(BenchTheme.monoSpec(10.5, weight: .semibold))
                            .foregroundStyle(BenchTheme.brass)
                            .tracking(1.6)
                        Text("WatchBench")
                            .font(BenchTheme.displayTitle(34))
                            .foregroundStyle(BenchTheme.pearl)
                        Text("No accounts · No ads · 100% on-device guides")
                            .font(.caption)
                            .foregroundStyle(BenchTheme.pewter)
                    }
                    .padding(.horizontal, 16)

                    // Prominent Screw-by-Screw 3D Teardown Launch Card (pick ANY of the 10 calibers!)
                    Button {
                        HapticsManager.shared.detent(intensity: 0.45)
                        showTeardownPicker = true
                    } label: {
                        HStack(spacing: 14) {
                            ZStack {
                                Circle()
                                    .fill(BenchTheme.brass.opacity(0.2))
                                    .frame(width: 46, height: 46)
                                Image(systemName: "cube.transparent.fill")
                                    .font(.title2)
                                    .foregroundStyle(BenchTheme.brassBright)
                            }
                            VStack(alignment: .leading, spacing: 2) {
                                Text("Screw-by-Screw 3D Teardown")
                                    .font(.headline)
                                    .foregroundStyle(BenchTheme.pearl)
                                Text("Choose any of the 10 movements for full 3D teardown, rebuild & baskets")
                                    .font(.caption)
                                    .foregroundStyle(BenchTheme.pewter)
                            }
                            Spacer()
                            Image(systemName: "chevron.right")
                                .foregroundStyle(BenchTheme.brass)
                        }
                        .padding(14)
                        .benchCard(cornerRadius: 18, border: BenchTheme.brass.opacity(0.42))
                        .padding(.horizontal, 16)
                    }
                    .buttonStyle(.plain)

                    // Prominent ID My Movement Card (Watches, Maker Marks & Clones/Equivalents)
                    Button {
                        HapticsManager.shared.detent(intensity: 0.45)
                        showMovementID = true
                    } label: {
                        HStack(spacing: 14) {
                            ZStack {
                                Circle()
                                    .fill(BenchTheme.emerald.opacity(0.2))
                                    .frame(width: 46, height: 46)
                                Image(systemName: "magnifyingglass.circle.fill")
                                    .font(.title2)
                                    .foregroundStyle(BenchTheme.emerald)
                            }
                            VStack(alignment: .leading, spacing: 2) {
                                Text("ID My Movement — What’s Inside?")
                                    .font(.headline)
                                    .foregroundStyle(BenchTheme.pearl)
                                Text("Lookup by watch make/model, bridge maker’s marks & clone equivalents")
                                    .font(.caption)
                                    .foregroundStyle(BenchTheme.pewter)
                            }
                            Spacer()
                            Image(systemName: "chevron.right")
                                .foregroundStyle(BenchTheme.emerald)
                        }
                        .padding(14)
                        .benchCard(cornerRadius: 18, border: BenchTheme.emerald.opacity(0.42))
                        .padding(.horizontal, 16)
                    }
                    .buttonStyle(.plain)

                    // Prominent Dual-Device Camera Controller Card (iPad Split Bench + AR Overlay)
                    Button {
                        HapticsManager.shared.detent(intensity: 0.45)
                        showCameraController = true
                    } label: {
                        HStack(spacing: 14) {
                            ZStack {
                                Circle()
                                    .fill(BenchTheme.bluedSteel.opacity(0.22))
                                    .frame(width: 46, height: 46)
                                Image(systemName: "video.badge.waveform.fill")
                                    .font(.title2)
                                    .foregroundStyle(BenchTheme.bluedSteel)
                            }
                            VStack(alignment: .leading, spacing: 2) {
                                Text("Dual-Device Camera Bench")
                                    .font(.headline)
                                    .foregroundStyle(BenchTheme.pearl)
                                Text("iPad split screen + overhead iPhone cam + adjustable AR overlay")
                                    .font(.caption)
                                    .foregroundStyle(BenchTheme.pewter)
                            }
                            Spacer()
                            Image(systemName: "chevron.right")
                                .foregroundStyle(BenchTheme.bluedSteel)
                        }
                        .padding(14)
                        .benchCard(cornerRadius: 18, border: BenchTheme.bluedSteel.opacity(0.42))
                        .padding(.horizontal, 16)
                    }
                    .buttonStyle(.plain)

                    // Prominent Emergency HELP Rescue Button
                    Button {
                        HapticsManager.shared.warning()
                        onOpenRescue()
                    } label: {
                        HStack(spacing: 14) {
                            ZStack {
                                Circle()
                                    .fill(BenchTheme.ruby.opacity(0.2))
                                    .frame(width: 46, height: 46)
                                Image(systemName: "lifepreserver.fill")
                                    .font(.title2)
                                    .foregroundStyle(BenchTheme.ruby)
                            }
                            VStack(alignment: .leading, spacing: 2) {
                                Text("HELP — Already Took It Apart?")
                                    .font(.headline)
                                    .foregroundStyle(BenchTheme.pearl)
                                Text("Interactive safety triage & custom rebuild rescue plan")
                                    .font(.caption)
                                    .foregroundStyle(BenchTheme.pewter)
                            }
                            Spacer()
                            Image(systemName: "chevron.right")
                                .foregroundStyle(BenchTheme.ruby)
                        }
                        .padding(14)
                        .benchCard(cornerRadius: 18, border: BenchTheme.ruby.opacity(0.5))
                        .padding(.horizontal, 16)
                    }
                    .buttonStyle(.plain)

                    // Filters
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

                    // Surface any JSON decode error loudly instead of rendering a blank catalog
                    if let err = store.loadError {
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

                    // Caliber Cards
                    VStack(spacing: 12) {
                        ForEach(filteredCalibers) { cal in
                            NavigationLink {
                                CaliberDetailView(caliber: cal)
                            } label: {
                                caliberCard(cal)
                            }
                            .buttonStyle(.plain)
                        }
                    }
                    .padding(.horizontal, 16)
                }
                .padding(.vertical, 12)
            }
            .searchable(text: $searchText, prompt: "Search calibers, GMT, chronograph...")
            .benchBackdrop()
            .toolbar(.hidden, for: .navigationBar)
            .sheet(isPresented: $showCameraController) {
                CameraControllerView()
            }
            .sheet(isPresented: $showMovementID) {
                MovementIdentifierView()
            }
            .sheet(isPresented: $showTeardownPicker) {
                NavigationStack {
                    ScrollView {
                        VStack(spacing: 10) {
                            ForEach(store.calibers) { cal in
                                NavigationLink {
                                    PieceByPieceBenchView(caliber: cal)
                                } label: {
                                    HStack {
                                        VStack(alignment: .leading, spacing: 3) {
                                            Text(cal.name)
                                                .font(.headline)
                                                .foregroundStyle(BenchTheme.pearl)
                                            Text("\(cal.windingType.rawValue) · \(cal.specs.diameterMM) · \(cal.specs.screwCountApprox) screws")
                                                .font(.caption)
                                                .foregroundStyle(BenchTheme.pewter)
                                        }
                                        Spacer()
                                        Text(cal.difficulty.rawValue.uppercased())
                                            .font(BenchTheme.monoSpec(9.5, weight: .bold))
                                            .foregroundStyle(cal.difficulty.color)
                                    }
                                    .padding(14)
                                    .benchCard(cornerRadius: 14)
                                }
                                .buttonStyle(.plain)
                            }
                        }
                        .padding(16)
                    }
                    .benchBackdrop()
                    .navigationTitle("Pick Movement for 3D Bench")
                    .navigationBarTitleDisplayMode(.inline)
                    .toolbar {
                        ToolbarItem(placement: .topBarTrailing) {
                            Button("Done") { showTeardownPicker = false }
                                .foregroundStyle(BenchTheme.brass)
                        }
                    }
                }
            }
        }
    }

    private func caliberCard(_ cal: Caliber) -> some View {
        VStack(alignment: .leading, spacing: 10) {
            HStack(alignment: .top, spacing: 12) {
                Image(CaliberHeroArt.imageName(for: cal))
                    .resizable()
                    .scaledToFill()
                    .frame(width: 60, height: 60)
                    .clipShape(RoundedRectangle(cornerRadius: 12, style: .continuous))
                    .overlay(
                        RoundedRectangle(cornerRadius: 12, style: .continuous)
                            .stroke(BenchTheme.brass.opacity(0.35), lineWidth: 0.9)
                    )

                VStack(alignment: .leading, spacing: 4) {
                    Text(cal.name)
                        .font(BenchTheme.displayTitle(20))
                        .foregroundStyle(BenchTheme.pearl)
                        .lineLimit(1)
                    Text(cal.complications.joined(separator: " · "))
                        .font(.caption)
                        .foregroundStyle(BenchTheme.pewter)
                        .lineLimit(1)
                }
                Spacer()
                Text(cal.difficulty.rawValue.uppercased())
                    .font(BenchTheme.monoSpec(10, weight: .bold))
                    .foregroundStyle(cal.difficulty.color)
                    .padding(.horizontal, 9)
                    .padding(.vertical, 4)
                    .background(cal.difficulty.color.opacity(0.15), in: Capsule())
            }

            HStack(spacing: 14) {
                specMini("Ø", cal.specs.diameterMM)
                specMini("H", cal.specs.heightMM)
                specMini("J", "\(cal.specs.jewels)")
                specMini("VPH", "\(cal.specs.vph)")
                specMini("LIFT", "\(cal.specs.liftAngleDeg)°")
            }

            HStack {
                let totalQty = cal.parts.reduce(0) { $0 + $1.quantity }
                Text("\(totalQty) parts · \(cal.specs.screwCountApprox) screws · \(cal.steps.count) steps")
                    .font(BenchTheme.monoSpec(10))
                    .foregroundStyle(BenchTheme.brass)
                Spacer()
                Image(systemName: "cube.transparent.fill")
                    .foregroundStyle(BenchTheme.brass)
            }
        }
        .padding(16)
        .benchCard(cornerRadius: 20, border: BenchTheme.brass.opacity(0.22))
    }

    private func specMini(_ k: String, _ v: String) -> some View {
        VStack(alignment: .leading, spacing: 1) {
            Text(k)
                .font(BenchTheme.monoSpec(9))
                .foregroundStyle(BenchTheme.pewter.opacity(0.8))
            Text(v)
                .font(BenchTheme.monoSpec(11, weight: .semibold))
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

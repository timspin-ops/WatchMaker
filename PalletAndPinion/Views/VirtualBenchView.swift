import SwiftUI
import SceneKit
import UIKit

// MARK: - Interactive Virtual Teardown 3D Scene (Supports removing individual layers!)

struct VirtualMovement3DView: UIViewRepresentable {
    let caliber: Caliber
    let removedLayers: Set<SubAssemblyID>
    let highlightedLayer: SubAssemblyID?
    let onTapLayer: (SubAssemblyID) -> Void

    func makeCoordinator() -> Coordinator {
        Coordinator(self)
    }

    func makeUIView(context: Context) -> SCNView {
        let scnView = SCNView()
        scnView.backgroundColor = UIColor(red: 0.063, green: 0.071, blue: 0.082, alpha: 1.0)
        scnView.antialiasingMode = .multisampling4X
        scnView.autoenablesDefaultLighting = false
        scnView.allowsCameraControl = true
        scnView.defaultCameraController.interactionMode = .orbitTurntable
        scnView.defaultCameraController.inertiaEnabled = true

        let built = HorologySceneBuilder.build(for: caliber, animated: true)
        scnView.scene = built.scene
        context.coordinator.layerNodes = built.layerNodes
        context.coordinator.basePositions = built.basePositions
        context.coordinator.nodeLayerMap = built.nodeLayerMap

        let tap = UITapGestureRecognizer(target: context.coordinator, action: #selector(Coordinator.handleTap(_:)))
        tap.cancelsTouchesInView = false
        scnView.addGestureRecognizer(tap)

        context.coordinator.scnView = scnView
        context.coordinator.syncLayers(removed: removedLayers, highlighted: highlightedLayer, animated: false)
        return scnView
    }

    func updateUIView(_ uiView: SCNView, context: Context) {
        context.coordinator.parent = self
        if context.coordinator.currentCaliberID != caliber.id {
            let built = HorologySceneBuilder.build(for: caliber, animated: true)
            uiView.scene = built.scene
            context.coordinator.layerNodes = built.layerNodes
            context.coordinator.basePositions = built.basePositions
            context.coordinator.nodeLayerMap = built.nodeLayerMap
            context.coordinator.currentCaliberID = caliber.id
        }
        context.coordinator.syncLayers(removed: removedLayers, highlighted: highlightedLayer, animated: true)
    }

    final class Coordinator: NSObject {
        var parent: VirtualMovement3DView
        weak var scnView: SCNView?
        var currentCaliberID: String = ""
        var layerNodes: [SubAssemblyID: SCNNode] = [:]
        var basePositions: [SubAssemblyID: Float] = [:]
        var nodeLayerMap: [ObjectIdentifier: SubAssemblyID] = [:]

        init(_ parent: VirtualMovement3DView) {
            self.parent = parent
            self.currentCaliberID = parent.caliber.id
        }

        func syncLayers(removed: Set<SubAssemblyID>, highlighted: SubAssemblyID?, animated: Bool) {
            SCNTransaction.begin()
            SCNTransaction.animationDuration = animated ? 0.42 : 0.0
            SCNTransaction.animationTimingFunction = CAMediaTimingFunction(name: .easeInEaseOut)
            for (id, node) in layerNodes {
                let baseY = basePositions[id] ?? 0
                if removed.contains(id) {
                    // Lift cleanly out and fade out like putting it onto the bench tray!
                    node.position.y = baseY + 3.2
                    node.opacity = 0.0
                } else {
                    node.position.y = baseY
                    node.opacity = (highlighted == nil || highlighted == id) ? 1.0 : 0.65
                }
            }
            SCNTransaction.commit()
        }

        @objc func handleTap(_ gesture: UITapGestureRecognizer) {
            guard let scnView else { return }
            let loc = gesture.location(in: scnView)
            let hits = scnView.hitTest(loc, options: [SCNHitTestOption.searchMode: SCNHitTestSearchMode.closest.rawValue])
            guard let first = hits.first else { return }
            var cursor: SCNNode? = first.node
            while let node = cursor {
                if let id = nodeLayerMap[ObjectIdentifier(node)],
                   !parent.removedLayers.contains(id) {
                    parent.onTapLayer(id)
                    return
                }
                cursor = node.parent
            }
        }
    }
}

// MARK: - Virtual Teardown Sandbox & "What Comes Next?" Bench Drill View

enum VirtualMode: String, CaseIterable, Identifiable {
    case sandbox = "Dry Run"
    case drillTeardown = "Teardown Drill"
    case drillRebuild = "Rebuild Drill"

    var id: String { rawValue }
}

struct VirtualBenchView: View {
    let caliber: Caliber

    @State private var mode: VirtualMode = .sandbox
    @State private var removedLayers: Set<SubAssemblyID> = []
    @State private var drillIndex: Int = 0
    @State private var feedbackText: String = "Tap any 3D layer to remove it onto your bench tray."
    @State private var feedbackColor: Color = BenchTheme.brassBright
    @State private var mistakes: Int = 0
    @State private var streak: Int = 0
    @State private var startDate: Date?
    @State private var elapsedSeconds: Int = 0
    @State private var completed = false
    @State private var inspectedPart: PartItem?

    private let timer = Timer.publish(every: 1, on: .main, in: .common).autoconnect()

    private var availableLayers: [SubAssemblyID] {
        var list: [SubAssemblyID] = []
        if caliber.layer3D.hasChronograph { list.append(.chronograph) }
        if caliber.layer3D.hasRotor { list.append(.rotor) }
        list.append(.balance)
        list.append(.pallet)
        list.append(.geartrain)
        list.append(.mainplate)
        list.append(.keylessCalendar)
        return list
    }

    private var targetOrder: [SubAssemblyID] {
        mode == .drillRebuild ? availableLayers.reversed() : availableLayers
    }

    private var currentTarget: SubAssemblyID? {
        guard mode != .sandbox, drillIndex < targetOrder.count else { return nil }
        return targetOrder[drillIndex]
    }

    private var bestKey: String {
        "bench_drill_pb_\(caliber.id)_\(mode.rawValue)"
    }

    private var personalBest: Int? {
        let val = UserDefaults.standard.integer(forKey: bestKey)
        return val > 0 ? val : nil
    }

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 14) {
                // Mode Selector
                Picker("Mode", selection: $mode) {
                    ForEach(VirtualMode.allCases) { m in
                        Text(m.rawValue).tag(m)
                    }
                }
                .pickerStyle(.segmented)
                .onChange(of: mode) { _, _ in resetSession() }

                // Live Scoreboard (for Drill modes)
                if mode != .sandbox {
                    HStack(spacing: 10) {
                        statPill("TIME", formatTime(elapsedSeconds), BenchTheme.pearl)
                        statPill("STREAK", "\(streak)", BenchTheme.emerald)
                        statPill("ERRORS", "\(mistakes)", mistakes == 0 ? BenchTheme.pewter : BenchTheme.ruby)
                        statPill("BEST", personalBest.map(formatTime) ?? "—", BenchTheme.brass)
                    }
                }

                // Interactive 3D Stage
                ZStack(alignment: .topLeading) {
                    VirtualMovement3DView(
                        caliber: caliber,
                        removedLayers: removedLayers,
                        highlightedLayer: nil,
                        onTapLayer: handleLayerTap
                    )
                    .frame(height: 330)
                    .clipShape(RoundedRectangle(cornerRadius: 22, style: .continuous))
                    .overlay(
                        RoundedRectangle(cornerRadius: 22, style: .continuous)
                            .stroke(completed ? BenchTheme.emerald.opacity(0.7) : BenchTheme.brass.opacity(0.28), lineWidth: 1)
                    )

                    HStack {
                        Text(mode == .sandbox ? "DRY RUN · TAP TO REMOVE" : "STEP \(min(drillIndex + 1, targetOrder.count)) / \(targetOrder.count)")
                            .font(BenchTheme.monoSpec(10, weight: .bold))
                            .foregroundStyle(BenchTheme.pearl)
                            .padding(.horizontal, 10)
                            .padding(.vertical, 5)
                            .background(.ultraThinMaterial, in: Capsule())

                        Spacer()

                        Button {
                            HapticsManager.shared.detent(intensity: 0.5)
                            resetSession()
                        } label: {
                            Label("Reset", systemImage: "arrow.counterclockwise")
                                .font(BenchTheme.monoSpec(10, weight: .bold))
                                .foregroundStyle(BenchTheme.obsidian)
                                .padding(.horizontal, 10)
                                .padding(.vertical, 5)
                                .background(BenchTheme.brass, in: Capsule())
                        }
                    }
                    .padding(12)
                }

                // Feedback / Coaching Banner
                HStack(alignment: .top, spacing: 10) {
                    Image(systemName: completed ? "checkmark.seal.fill" : (mode == .sandbox ? "hand.tap.fill" : "target"))
                        .font(.title3)
                        .foregroundStyle(feedbackColor)
                    VStack(alignment: .leading, spacing: 2) {
                        Text(completed ? "DRILL COMPLETE" : (mode == .sandbox ? "BENCH SANDBOX" : "WHAT COMES NEXT?"))
                            .font(BenchTheme.monoSpec(10, weight: .bold))
                            .foregroundStyle(feedbackColor)
                        Text(feedbackText)
                            .font(.subheadline)
                            .foregroundStyle(BenchTheme.pearl)
                    }
                    Spacer()
                }
                .padding(14)
                .benchCard(cornerRadius: 16, border: feedbackColor.opacity(0.45))

                // Virtual Drop Baskets Area (shows removed parts & screws dropped into cleaning zones!)
                VStack(alignment: .leading, spacing: 10) {
                    HStack {
                        Label("VIRTUAL CLEANING BASKETS", systemImage: "tray.2.fill")
                            .font(BenchTheme.monoSpec(10.5, weight: .semibold))
                            .foregroundStyle(BenchTheme.brass)
                        Spacer()
                        Text("\(removedLayers.count) / \(availableLayers.count) dropped")
                            .font(BenchTheme.monoSpec(10))
                            .foregroundStyle(BenchTheme.pewter)
                    }

                    HStack(spacing: 8) {
                        basketDropZone(
                            title: "Hand-Clean",
                            color: BenchTheme.ruby,
                            items: availableLayers.filter { removedLayers.contains($0) && ($0 == .balance || $0 == .pallet) }
                        )
                        basketDropZone(
                            title: "Fine Mesh",
                            color: BenchTheme.emerald,
                            items: availableLayers.filter { removedLayers.contains($0) && ($0 == .geartrain || $0 == .keylessCalendar) }
                        )
                        basketDropZone(
                            title: "Ultrasonic",
                            color: BenchTheme.bluedSteel,
                            items: availableLayers.filter { removedLayers.contains($0) && ($0 == .rotor || $0 == .mainplate || $0 == .chronograph) }
                        )
                    }
                }
                .padding(12)
                .benchCard(cornerRadius: 16)

                // Interactive Bench Tray / Sub-Assembly Controls
                VStack(alignment: .leading, spacing: 8) {
                    Text(mode == .drillRebuild ? "TAP NEXT PART TO REINSTALL" : "BENCH TRAY (TAP TO REMOVE / RE-SEAT)")
                        .font(BenchTheme.monoSpec(10.5, weight: .semibold))
                        .foregroundStyle(BenchTheme.brass)
                        .tracking(1.0)

                    LazyVGrid(columns: [GridItem(.flexible()), GridItem(.flexible())], spacing: 10) {
                        ForEach(availableLayers) { layer in
                            let isRemoved = removedLayers.contains(layer)
                            Button {
                                handleLayerTap(layer)
                            } label: {
                                HStack(spacing: 8) {
                                    Image(layer.imageName)
                                        .resizable()
                                        .scaledToFill()
                                        .frame(width: 36, height: 36)
                                        .clipShape(RoundedRectangle(cornerRadius: 8))
                                    VStack(alignment: .leading, spacing: 1) {
                                        Text(layer.shortName)
                                            .font(.caption.weight(.semibold))
                                            .foregroundStyle(BenchTheme.pearl)
                                            .lineLimit(1)
                                        Text(isRemoved ? "On Tray" : "Installed")
                                            .font(BenchTheme.monoSpec(9.5))
                                            .foregroundStyle(isRemoved ? BenchTheme.brass : BenchTheme.emerald)
                                    }
                                    Spacer(minLength: 0)
                                }
                                .padding(8)
                                .benchCard(
                                    cornerRadius: 12,
                                    border: isRemoved ? BenchTheme.brass.opacity(0.55) : BenchTheme.slateBorder
                                )
                            }
                            .buttonStyle(.plain)
                        }
                    }
                }

                if let part = inspectedPart {
                    Button {
                        // sheet binding handles display
                    } label: { EmptyView() }.hidden()
                    .id(part.id)
                }
            }
            .padding(16)
        }
        .benchBackdrop()
        .navigationTitle("Virtual Teardown")
        .navigationBarTitleDisplayMode(.inline)
        .onAppear { resetSession() }
        .onReceive(timer) { _ in
            guard mode != .sandbox, !completed, let start = startDate else { return }
            elapsedSeconds = Int(Date().timeIntervalSince(start))
        }
        .sheet(item: $inspectedPart) { part in
            PartDetailSheet(part: part)
        }
    }

    private func handleLayerTap(_ layer: SubAssemblyID) {
        if mode == .sandbox {
            HapticsManager.shared.detent(intensity: 0.55, sharpness: 0.78)
            if removedLayers.contains(layer) {
                removedLayers.remove(layer)
                feedbackText = "Re-seated \(layer.displayName)."
                feedbackColor = BenchTheme.emerald
            } else {
                removedLayers.insert(layer)
                feedbackText = "Removed \(layer.displayName) to your bench tray."
                feedbackColor = BenchTheme.brassBright
            }
            return
        }

        // Drill Game Mode
        guard !completed, let expected = currentTarget else { return }
        if startDate == nil { startDate = Date() }

        if layer == expected {
            HapticsManager.shared.doubleClick()
            if mode == .drillTeardown {
                removedLayers.insert(layer)
                feedbackText = "Spot on! \(layer.shortName) lifted safely."
            } else {
                removedLayers.remove(layer)
                feedbackText = "Seated cleanly! \(layer.shortName) locked in order."
            }
            feedbackColor = BenchTheme.emerald
            streak += 1
            drillIndex += 1

            if drillIndex >= targetOrder.count {
                completed = true
                let finalTime = max(elapsedSeconds, 1)
                if let pb = personalBest {
                    if finalTime < pb {
                        UserDefaults.standard.set(finalTime, forKey: bestKey)
                    }
                } else {
                    UserDefaults.standard.set(finalTime, forKey: bestKey)
                }
                feedbackText = "Completed \(caliber.name) in \(formatTime(finalTime)) with \(mistakes) mistake\(mistakes == 1 ? "" : "s")!"
                feedbackColor = BenchTheme.brassBright
            }
        } else {
            HapticsManager.shared.warning()
            mistakes += 1
            streak = 0
            feedbackColor = BenchTheme.ruby
            if mode == .drillTeardown {
                feedbackText = "Not yet! Removing \(layer.shortName) before \(expected.shortName) risks damaging pivots or springs."
            } else {
                feedbackText = "Out of sequence! Seat \(expected.shortName) before installing \(layer.shortName)."
            }
        }
    }

    private func resetSession() {
        drillIndex = 0
        mistakes = 0
        streak = 0
        elapsedSeconds = 0
        startDate = nil
        completed = false

        switch mode {
        case .sandbox:
            removedLayers = []
            feedbackText = "Tap any 3D layer or tray card to dry-run removing & re-seating."
            feedbackColor = BenchTheme.brassBright
        case .drillTeardown:
            removedLayers = []
            feedbackText = "Tap the FIRST sub-assembly you should remove safely."
            feedbackColor = BenchTheme.brass
        case .drillRebuild:
            removedLayers = Set(availableLayers)
            feedbackText = "Movement stripped bare! Tap the FIRST layer to reinstall."
            feedbackColor = BenchTheme.emerald
        }
    }

    private func basketDropZone(title: String, color: Color, items: [SubAssemblyID]) -> some View {
        VStack(alignment: .leading, spacing: 5) {
            Text(title.uppercased())
                .font(BenchTheme.monoSpec(8.5, weight: .bold))
                .foregroundStyle(color)
            if items.isEmpty {
                Text("Empty")
                    .font(BenchTheme.monoSpec(9))
                    .foregroundStyle(BenchTheme.pewter.opacity(0.45))
                    .frame(maxWidth: .infinity, minHeight: 34, alignment: .center)
            } else {
                ForEach(items) { item in
                    let screwCount = caliber.parts
                        .filter { $0.subAssembly == item && $0.name.localizedCaseInsensitiveContains("screw") }
                        .reduce(0) { $0 + $1.quantity }
                    Button {
                        if let part = caliber.parts.first(where: { $0.subAssembly == item }) {
                            inspectedPart = part
                        }
                    } label: {
                        HStack(spacing: 3) {
                            Image(systemName: "circle.fill")
                                .font(.system(size: 5))
                                .foregroundStyle(color)
                            Text(screwCount > 0 ? "\(item.shortName) (+\(screwCount)s)" : item.shortName)
                                .font(BenchTheme.monoSpec(8.5, weight: .semibold))
                                .foregroundStyle(BenchTheme.pearl)
                                .lineLimit(1)
                        }
                        .padding(.horizontal, 5)
                        .padding(.vertical, 3)
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .background(color.opacity(0.16), in: RoundedRectangle(cornerRadius: 6))
                    }
                    .buttonStyle(.plain)
                }
            }
        }
        .padding(8)
        .frame(maxWidth: .infinity, minHeight: 68, alignment: .topLeading)
        .background(BenchTheme.obsidian.opacity(0.65), in: RoundedRectangle(cornerRadius: 12))
        .overlay(
            RoundedRectangle(cornerRadius: 12)
                .stroke(items.isEmpty ? BenchTheme.slateBorder : color.opacity(0.5), style: StrokeStyle(lineWidth: 0.9, dash: items.isEmpty ? [3, 3] : []))
        )
    }

    private func statPill(_ label: String, _ value: String, _ color: Color) -> some View {
        VStack(spacing: 2) {
            Text(label)
                .font(BenchTheme.monoSpec(9, weight: .semibold))
                .foregroundStyle(BenchTheme.pewter)
            Text(value)
                .font(BenchTheme.monoSpec(14, weight: .bold))
                .foregroundStyle(color)
        }
        .frame(maxWidth: .infinity)
        .padding(.vertical, 8)
        .benchCard(cornerRadius: 12)
    }

    private func formatTime(_ sec: Int) -> String {
        String(format: "%d:%02d", sec / 60, sec % 60)
    }
}

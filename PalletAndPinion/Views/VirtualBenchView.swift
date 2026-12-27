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

        scnView.scene = buildScene(for: caliber, coordinator: context.coordinator)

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
            uiView.scene = buildScene(for: caliber, coordinator: context.coordinator)
            context.coordinator.currentCaliberID = caliber.id
        }
        context.coordinator.syncLayers(removed: removedLayers, highlighted: highlightedLayer, animated: true)
    }

    private func buildScene(for caliber: Caliber, coordinator: Coordinator) -> SCNScene {
        let scene = SCNScene()
        coordinator.layerNodes.removeAll()
        coordinator.basePositions.removeAll()
        coordinator.nodeLayerMap.removeAll()

        let keyLight = SCNNode()
        keyLight.light = SCNLight()
        keyLight.light?.type = .directional
        keyLight.light?.intensity = 1350
        keyLight.light?.color = UIColor(red: 1.0, green: 0.94, blue: 0.84, alpha: 1.0)
        keyLight.eulerAngles = SCNVector3(-Float.pi / 3.0, Float.pi / 4.2, 0)
        scene.rootNode.addChildNode(keyLight)

        let rimLight = SCNNode()
        rimLight.light = SCNLight()
        rimLight.light?.type = .directional
        rimLight.light?.intensity = 820
        rimLight.light?.color = UIColor(red: 0.72, green: 0.83, blue: 1.0, alpha: 1.0)
        rimLight.eulerAngles = SCNVector3(Float.pi / 5.0, -Float.pi * 0.75, 0)
        scene.rootNode.addChildNode(rimLight)

        let ambient = SCNNode()
        ambient.light = SCNLight()
        ambient.light?.type = .ambient
        ambient.light?.intensity = 340
        ambient.light?.color = UIColor(red: 0.45, green: 0.47, blue: 0.52, alpha: 1.0)
        scene.rootNode.addChildNode(ambient)

        let cameraNode = SCNNode()
        cameraNode.camera = SCNCamera()
        cameraNode.camera?.fieldOfView = 36
        cameraNode.position = SCNVector3(0, 4.3, 6.8)
        cameraNode.look(at: SCNVector3(0, 0.25, 0))
        scene.rootNode.addChildNode(cameraNode)

        let rScale = CGFloat(caliber.layer3D.radiusScale)
        let tScale = CGFloat(caliber.layer3D.thicknessScale)

        let brassMat = pbr(UIColor(red: 0.84, green: 0.69, blue: 0.41, alpha: 1), 0.92, 0.26)
        let brightGoldMat = pbr(UIColor(red: 0.94, green: 0.80, blue: 0.46, alpha: 1), 0.96, 0.18)
        let copperMat = pbr(UIColor(red: 0.79, green: 0.49, blue: 0.31, alpha: 1), 0.90, 0.28)
        let rhodiumMat = pbr(UIColor(red: 0.76, green: 0.79, blue: 0.83, alpha: 1), 0.93, 0.22)
        let slateMat = pbr(UIColor(red: 0.30, green: 0.33, blue: 0.37, alpha: 1), 0.80, 0.38)
        let bluedMat = pbr(UIColor(red: 0.16, green: 0.39, blue: 0.82, alpha: 1), 0.92, 0.16)
        let rubyMat = pbr(UIColor(red: 0.85, green: 0.10, blue: 0.24, alpha: 0.94), 0.2, 0.08, emit: UIColor(red: 0.32, green: 0.02, blue: 0.08, alpha: 1))
        let dateMat = pbr(UIColor(red: 0.18, green: 0.19, blue: 0.22, alpha: 1), 0.25, 0.55)

        let plateMat = caliber.layer3D.finish == "brass" ? brassMat : (caliber.layer3D.finish == "slate" ? slateMat : rhodiumMat)
        let root = SCNNode()
        scene.rootNode.addChildNode(root)

        func register(_ id: SubAssemblyID, _ node: SCNNode, baseY: Float) {
            node.position = SCNVector3(0, baseY, 0)
            coordinator.layerNodes[id] = node
            coordinator.basePositions[id] = baseY
            coordinator.tag(node, id)
            root.addChildNode(node)
        }

        // Keyless & Calendar
        let keyless = SCNNode()
        let stem = SCNNode(geometry: SCNCylinder(radius: 0.065, height: 1.5 * rScale))
        stem.geometry?.materials = [rhodiumMat]
        stem.eulerAngles = SCNVector3(0, 0, Float.pi / 2)
        stem.position = SCNVector3(1.55 * Float(rScale), 0, 0)
        keyless.addChildNode(stem)
        let crown = SCNNode(geometry: SCNCylinder(radius: 0.22, height: 0.20))
        crown.geometry?.materials = [brassMat]
        crown.eulerAngles = SCNVector3(0, 0, Float.pi / 2)
        crown.position = SCNVector3(2.35 * Float(rScale), 0, 0)
        keyless.addChildNode(crown)
        if caliber.layer3D.hasCalendar {
            let ring = SCNNode(geometry: SCNTube(innerRadius: 1.48 * rScale, outerRadius: 1.82 * rScale, height: 0.06))
            ring.geometry?.materials = [dateMat]
            ring.position = SCNVector3(0, -0.08, 0)
            keyless.addChildNode(ring)
        }
        register(.keylessCalendar, keyless, baseY: -0.45 * Float(tScale))

        // Mainplate
        let mainplate = SCNNode()
        let plate = SCNNode(geometry: SCNCylinder(radius: 1.92 * rScale, height: 0.22 * tScale))
        plate.geometry?.materials = [plateMat]
        mainplate.addChildNode(plate)
        let rim = SCNNode(geometry: SCNTorus(ringRadius: 1.90 * rScale, pipeRadius: 0.045))
        rim.geometry?.materials = [brassMat]
        rim.position = SCNVector3(0, 0.09 * Float(tScale), 0)
        mainplate.addChildNode(rim)
        register(.mainplate, mainplate, baseY: 0.0)

        // Barrel & Gear Train
        let train = SCNNode()
        let barrel = SCNNode(geometry: SCNCylinder(radius: 0.78 * rScale, height: 0.24 * tScale))
        barrel.geometry?.materials = [copperMat]
        barrel.position = SCNVector3(-0.72 * Float(rScale), 0, -0.42 * Float(rScale))
        train.addChildNode(barrel)
        let centerWheel = gear(0.56 * Float(rScale), 0.07, 24, brightGoldMat)
        centerWheel.runAction(.repeatForever(.rotateBy(x: 0, y: CGFloat.pi * 2, z: 0, duration: 22)))
        train.addChildNode(centerWheel)
        let thirdWheel = gear(0.40 * Float(rScale), 0.06, 18, brassMat)
        thirdWheel.position = SCNVector3(0.55 * Float(rScale), 0.06, 0.45 * Float(rScale))
        train.addChildNode(thirdWheel)
        let escapeWheel = gear(0.27 * Float(rScale), 0.05, 14, rhodiumMat)
        escapeWheel.position = SCNVector3(0.50 * Float(rScale), 0.08, -0.76 * Float(rScale))
        train.addChildNode(escapeWheel)
        let bridge = SCNNode(geometry: SCNBox(width: 1.55 * rScale, height: 0.11, length: 0.72 * rScale, chamferRadius: 0.06))
        bridge.geometry?.materials = [rhodiumMat]
        bridge.position = SCNVector3(-0.15 * Float(rScale), 0.20, 0.15 * Float(rScale))
        bridge.eulerAngles = SCNVector3(0, 0.55, 0)
        train.addChildNode(bridge)
        register(.geartrain, train, baseY: 0.34 * Float(tScale))

        // Pallet Fork
        let pallet = SCNNode()
        let fork = SCNNode(geometry: SCNBox(width: 0.58, height: 0.07, length: 0.15, chamferRadius: 0.02))
        fork.geometry?.materials = [rhodiumMat]
        fork.position = SCNVector3(0.75 * Float(rScale), 0, -0.35 * Float(rScale))
        fork.eulerAngles = SCNVector3(0, 0.65, 0)
        pallet.addChildNode(fork)
        let stone = SCNNode(geometry: SCNBox(width: 0.10, height: 0.08, length: 0.06, chamferRadius: 0.01))
        stone.geometry?.materials = [rubyMat]
        stone.position = SCNVector3(0.62 * Float(rScale), 0.02, -0.52 * Float(rScale))
        pallet.addChildNode(stone)
        let pBridge = SCNNode(geometry: SCNBox(width: 0.74, height: 0.10, length: 0.34, chamferRadius: 0.05))
        pBridge.geometry?.materials = [slateMat]
        pBridge.position = SCNVector3(0.78 * Float(rScale), 0.11, -0.32 * Float(rScale))
        pBridge.eulerAngles = SCNVector3(0, 0.65, 0)
        pallet.addChildNode(pBridge)
        register(.pallet, pallet, baseY: 0.64 * Float(tScale))

        // Balance
        let balance = SCNNode()
        let balCenter = SCNVector3(0.85 * Float(rScale), 0, 0.25 * Float(rScale))
        let wheelGroup = SCNNode()
        wheelGroup.position = balCenter
        let balRim = SCNNode(geometry: SCNTorus(ringRadius: 0.68 * rScale, pipeRadius: 0.055))
        balRim.geometry?.materials = [brightGoldMat]
        wheelGroup.addChildNode(balRim)
        for i in 0..<3 {
            let sp = SCNNode(geometry: SCNBox(width: 1.32 * rScale, height: 0.03, length: 0.055, chamferRadius: 0.01))
            sp.geometry?.materials = [brightGoldMat]
            sp.eulerAngles = SCNVector3(0, Float(i) * Float.pi / 3.0, 0)
            wheelGroup.addChildNode(sp)
        }
        let hs = SCNNode(geometry: SCNTorus(ringRadius: 0.28 * rScale, pipeRadius: 0.018))
        hs.geometry?.materials = [bluedMat]
        hs.position = SCNVector3(0, 0.06, 0)
        wheelGroup.addChildNode(hs)
        let l = SCNAction.rotateBy(x: 0, y: 1.2, z: 0, duration: 0.28); l.timingMode = .easeInEaseOut
        let r = SCNAction.rotateBy(x: 0, y: -1.2, z: 0, duration: 0.28); r.timingMode = .easeInEaseOut
        wheelGroup.runAction(.repeatForever(.sequence([l, r])))
        balance.addChildNode(wheelGroup)
        let cock = SCNNode(geometry: SCNBox(width: 0.95 * rScale, height: 0.11, length: 0.34 * rScale, chamferRadius: 0.07))
        cock.geometry?.materials = [rhodiumMat]
        cock.position = SCNVector3(1.05 * Float(rScale), 0.17, 0.25 * Float(rScale))
        balance.addChildNode(cock)
        let chaton = SCNNode(geometry: SCNCylinder(radius: 0.14, height: 0.07))
        chaton.geometry?.materials = [rubyMat]
        chaton.position = SCNVector3(balCenter.x, 0.22, balCenter.z)
        balance.addChildNode(chaton)
        register(.balance, balance, baseY: 0.94 * Float(tScale))

        // Rotor
        if caliber.layer3D.hasRotor {
            let rotor = SCNNode()
            let hub = SCNNode(geometry: SCNCylinder(radius: 0.36 * rScale, height: 0.14))
            hub.geometry?.materials = [brassMat]
            rotor.addChildNode(hub)
            let arc = SCNNode(geometry: SCNBox(width: 3.30 * rScale, height: 0.10, length: 1.30 * rScale, chamferRadius: 0.14))
            arc.geometry?.materials = [rhodiumMat]
            arc.position = SCNVector3(0, 0.04, 0.72 * rScale)
            rotor.addChildNode(arc)
            let weight = SCNNode(geometry: SCNBox(width: 3.10 * rScale, height: 0.15, length: 0.28 * rScale, chamferRadius: 0.06))
            weight.geometry?.materials = [brassMat]
            weight.position = SCNVector3(0, 0.04, 1.32 * Float(rScale))
            rotor.addChildNode(weight)
            register(.rotor, rotor, baseY: 1.30 * Float(tScale))
        }

        // Chronograph
        if caliber.layer3D.hasChronograph {
            let chrono = SCNNode()
            let lv1 = SCNNode(geometry: SCNBox(width: 1.45 * rScale, height: 0.09, length: 0.22, chamferRadius: 0.03))
            lv1.geometry?.materials = [rhodiumMat]
            lv1.position = SCNVector3(-0.35 * Float(rScale), 0, 0.55 * Float(rScale))
            lv1.eulerAngles = SCNVector3(0, -0.45, 0)
            chrono.addChildNode(lv1)
            let lv2 = SCNNode(geometry: SCNBox(width: 1.15 * rScale, height: 0.09, length: 0.20, chamferRadius: 0.03))
            lv2.geometry?.materials = [bluedMat]
            lv2.position = SCNVector3(0.45 * Float(rScale), 0.05, 0.35 * Float(rScale))
            lv2.eulerAngles = SCNVector3(0, 0.72, 0)
            chrono.addChildNode(lv2)
            register(.chronograph, chrono, baseY: 1.62 * Float(tScale))
        }

        return scene
    }

    private func pbr(_ color: UIColor, _ metal: CGFloat, _ rough: CGFloat, emit: UIColor? = nil) -> SCNMaterial {
        let m = SCNMaterial()
        m.lightingModel = .physicallyBased
        m.diffuse.contents = color
        m.metalness.contents = metal
        m.roughness.contents = rough
        if let emit { m.emission.contents = emit }
        return m
    }

    private func gear(_ radius: Float, _ thickness: CGFloat, _ teeth: Int, _ mat: SCNMaterial) -> SCNNode {
        let g = SCNNode()
        let body = SCNNode(geometry: SCNCylinder(radius: CGFloat(radius * 0.88), height: thickness))
        body.geometry?.materials = [mat]
        g.addChildNode(body)
        for i in 0..<teeth {
            let angle = (Float(i) / Float(teeth)) * Float.pi * 2
            let t = SCNNode(geometry: SCNBox(width: CGFloat(radius * 0.18), height: thickness * 0.96, length: CGFloat(radius * 0.26), chamferRadius: 0.008))
            t.geometry?.materials = [mat]
            t.position = SCNVector3(cos(angle) * radius * 0.93, 0, sin(angle) * radius * 0.93)
            t.eulerAngles = SCNVector3(0, -angle + Float.pi / 2, 0)
            g.addChildNode(t)
        }
        return g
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

        func tag(_ node: SCNNode, _ id: SubAssemblyID) {
            nodeLayerMap[ObjectIdentifier(node)] = id
            for child in node.childNodes { tag(child, id) }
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

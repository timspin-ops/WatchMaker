import SwiftUI
import SceneKit
import UIKit

/// Native SceneKit viewer for ALL 14 bundled full-coverage Blender 5.3.1 PBR `.usdz` family models
/// (covering **35 / 35 calibers**!). Supports:
/// - Smooth `.orbitArcball` 360° orbit + 2-finger pan + pinch zoom
/// - **Interactive Explode** separating every real sculpted CAD solid along its teardown axis
/// - **Tap any CAD solid** to highlight it and inspect its exact part name
/// - Camera-mounted close-up fill light so exploded interiors are never dark
struct USDZMovementView: UIViewRepresentable {
    let usdzURL: URL
    var explodeAmount: Double = 0.0
    var onSelectPart: ((String?) -> Void)? = nil

    /// Honest mapping of all 35 calibers to our 14 sculpted Blender 5.3.1 `.usdz` family models.
    private static let familyBaseMap: [String: String] = [
        // Manual-wind pocket / dress
        "eta-6497-1": "eta-6497-1",
        "seagull-st3600": "eta-6497-1",
        "eta-6498-1": "eta-6498-1",
        "eta-7001": "eta-7001",
        "as-1130": "as-1130",
        // Japanese NH / 4R / 6R / 7S / 6309 / Orient
        "tmi-nh35a": "tmi-nh35a",
        "tmi-nh36a": "tmi-nh35a",
        "tmi-nh34a": "tmi-nh35a",
        "seiko-4r36": "tmi-nh35a",
        "seiko-6r15": "tmi-nh35a",
        "seiko-7s26": "tmi-nh35a",
        "seiko-7s36": "tmi-nh35a",
        "seiko-6309": "tmi-nh35a",
        "orient-f6922": "tmi-nh35a",
        // Swiss workhorse automatic
        "eta-2824-sw200": "eta-2824-sw200",
        "eta-2836-2": "eta-2824-sw200",
        "pt5000": "eta-2824-sw200",
        // Slim Swiss automatic family
        "eta-2892-a2": "eta-2892-a2",
        "eta-2893-2": "eta-2892-a2",
        "ronda-r150": "eta-2892-a2",
        "soprod-m100": "eta-2892-a2",
        // Miyota 90xx & 82xx
        "miyota-9015": "miyota-9015",
        "miyota-9039": "miyota-9015",
        "miyota-9075": "miyota-9015",
        "miyota-8215": "miyota-8215",
        "miyota-8205": "miyota-8215",
        "miyota-8315": "miyota-8215",
        // Chronographs
        "valjoux-7750": "valjoux-7750",
        "sellita-sw500": "valjoux-7750",
        "seagull-st1901": "seagull-st1901",
        "landeron-48": "seagull-st1901",
        "valjoux-72": "valjoux-72",
        "eta-2894-2": "valjoux-72",
        // Heritage / specialty automatics
        "omega-565": "omega-565",
        "vostok-2416b": "vostok-2416b",
    ]

    static func resolvedModelInfo(for caliberID: String) -> (url: URL, isFamilyBase: Bool, baseID: String)? {
        let base = familyBaseMap[caliberID] ?? caliberID
        if let url = Bundle.main.url(forResource: caliberID, withExtension: "usdz", subdirectory: "USDZ")
            ?? Bundle.main.url(forResource: caliberID, withExtension: "usdz") {
            return (url, false, caliberID)
        }
        if let url = Bundle.main.url(forResource: base, withExtension: "usdz", subdirectory: "USDZ")
            ?? Bundle.main.url(forResource: base, withExtension: "usdz") {
            return (url, base != caliberID, base)
        }
        return nil
    }

    static func bundledURL(for caliberID: String) -> URL? {
        resolvedModelInfo(for: caliberID)?.url
    }

    static func toothCountHonestyNote(for caliberID: String) -> String {
        if caliberID == "eta-6497-1" {
            return "Published 18,000 vph train: 80 / 80 / 75 / 80 / 15T"
        }
        return "Escape wheel 15T exact · other gear teeth visual approx"
    }

    func makeCoordinator() -> Coordinator { Coordinator(self) }

    func makeUIView(context: Context) -> SCNView {
        let v = SCNView()
        v.backgroundColor = UIColor(red: 0.055, green: 0.062, blue: 0.078, alpha: 1.0)
        v.antialiasingMode = .multisampling4X
        v.allowsCameraControl = true
        v.defaultCameraController.interactionMode = .orbitArcball
        v.defaultCameraController.inertiaEnabled = true
        v.autoenablesDefaultLighting = false

        let tap = UITapGestureRecognizer(target: context.coordinator, action: #selector(Coordinator.handleTap(_:)))
        tap.cancelsTouchesInView = false
        tap.delegate = context.coordinator
        v.addGestureRecognizer(tap)

        context.coordinator.scnView = v
        context.coordinator.loadScene(url: usdzURL, into: v)
        context.coordinator.applyExplode(explodeAmount, animated: false)
        return v
    }

    func updateUIView(_ uiView: SCNView, context: Context) {
        context.coordinator.parent = self
        if context.coordinator.loadedURL != usdzURL {
            context.coordinator.loadScene(url: usdzURL, into: uiView)
            context.coordinator.applyExplode(explodeAmount, animated: false)
        } else {
            context.coordinator.applyExplode(explodeAmount, animated: true)
        }
    }

    final class Coordinator: NSObject, UIGestureRecognizerDelegate {
        var parent: USDZMovementView
        weak var scnView: SCNView?
        var loadedURL: URL?
        var partNodes: [SCNNode] = []
        var basePositions: [ObjectIdentifier: SCNVector3] = [:]
        var safeSpan: Float = 0.03
        var isYUpThinAxis: Bool = true
        weak var selectedNode: SCNNode?

        init(_ parent: USDZMovementView) { self.parent = parent }

        func gestureRecognizer(_ g: UIGestureRecognizer, shouldRecognizeSimultaneouslyWith o: UIGestureRecognizer) -> Bool {
            true
        }

        func loadScene(url: URL, into v: SCNView) {
            loadedURL = url
            partNodes.removeAll()
            basePositions.removeAll()
            selectedNode = nil

            guard let scene = try? SCNScene(url: url, options: [.checkConsistency: false]) else { return }
            addHorologyStudioLights(to: scene)

            // Collect top-level named CAD solids for smooth per-part explosion & tap inspection
            func collect(_ node: SCNNode) {
                if let geo = node.geometry {
                    geo.materials.forEach { $0.isDoubleSided = true }
                    partNodes.append(node)
                    basePositions[ObjectIdentifier(node)] = node.position
                    return
                }
                for c in node.childNodes { collect(c) }
            }
            collect(scene.rootNode)

            let (minB, maxB) = scene.rootNode.boundingBox
            let center = SCNVector3(
                (minB.x + maxB.x) * 0.5,
                (minB.y + maxB.y) * 0.5,
                (minB.z + maxB.z) * 0.5
            )
            let sizeX = maxB.x - minB.x
            let sizeY = maxB.y - minB.y
            let sizeZ = maxB.z - minB.z
            let span = max(sizeX, max(sizeY, sizeZ))
            safeSpan = max(span, 0.01)

            // Dynamically detect the thin flat-disc axis so camera & explode ALWAYS face the sculpted bridges
            // (never staring edge-on at the solid spacer wall, whether USD exports Y-up or Z-up!)
            isYUpThinAxis = (sizeY <= sizeZ)

            let cam = SCNNode()
            cam.camera = SCNCamera()
            cam.camera?.fieldOfView = 34
            cam.camera?.zNear = Double(safeSpan * 0.02)
            cam.camera?.zFar = Double(safeSpan * 40.0)
            if isYUpThinAxis {
                cam.position = SCNVector3(center.x + safeSpan * 0.08, center.y + safeSpan * 1.98, center.z + safeSpan * 0.42)
            } else {
                cam.position = SCNVector3(center.x + safeSpan * 0.08, center.y - safeSpan * 0.42, center.z + safeSpan * 1.98)
            }
            cam.look(at: center)

            // Camera-mounted gentle headlamp so exploded CAD interiors are never dark!
            let fill = SCNNode()
            fill.light = SCNLight()
            fill.light?.type = .omni
            fill.light?.intensity = 520
            fill.light?.color = UIColor(red: 0.96, green: 0.97, blue: 1.0, alpha: 1.0)
            cam.addChildNode(fill)

            scene.rootNode.addChildNode(cam)
            v.pointOfView = cam
            v.scene = scene
        }

        private func semanticLabel(for node: SCNNode) -> String {
            var cur: SCNNode? = node
            while let n = cur {
                if let nm = n.name, !nm.isEmpty, nm != "Root", nm != "Scene" {
                    return nm.replacingOccurrences(of: "_", with: " ")
                }
                cur = n.parent
            }
            return "CAD Component"
        }

        private func axisLift(_ delta: Float) -> SCNVector3 {
            isYUpThinAxis ? SCNVector3(0, delta, 0) : SCNVector3(0, 0, delta)
        }

        private func explodeVector(for label: String) -> SCNVector3 {
            let lo = label.lowercased()
            let s = safeSpan
            // Winding stem & pushers slide sideways OUT!
            if lo.contains("stem") || (lo.contains("crown") && !lo.contains("wheel")) {
                return SCNVector3(s * 0.34, 0, 0)
            }
            if lo.contains("pusher") {
                return SCNVector3(s * 0.28, 0, 0)
            }
            if lo.contains("spacer") { return axisLift(-s * 0.18) }
            if lo.contains("mainplate") { return SCNVector3(0, 0, 0) }
            if lo.contains("barrel") && !lo.contains("bridge") { return axisLift(s * 0.10) }
            if lo.contains("escape") || lo.contains("center") || lo.contains("third") || lo.contains("fourth") {
                return axisLift(s * 0.14)
            }
            if lo.contains("full bridge") || lo.contains("chrono bridge") || lo.contains("copper bridge") {
                return axisLift(s * 0.28)
            }
            if (lo.contains("ratchet") && !lo.contains("screw")) || lo.contains("crown wheel") || lo.contains("reversing") {
                return axisLift(s * 0.42)
            }
            if lo.contains("balance wheel") || lo.contains("hairspring") {
                return axisLift(s * 0.36)
            }
            if lo.contains("balance cock") || lo.contains("balance bridge") {
                return axisLift(s * 0.48)
            }
            if lo.contains("column") || lo.contains("cam") || lo.contains("lever") || lo.contains("hammer") {
                return axisLift(s * 0.44)
            }
            if lo.contains("hub") || lo.contains("bearing") {
                return axisLift(s * 0.62)
            }
            if lo.contains("screw") || lo.contains("s1") || lo.contains("s2") || lo.contains("s3") || lo.contains("s4") || lo.contains("s5") {
                return axisLift(s * 0.56)
            }
            if lo.contains("jewel") || lo.contains("chaton") {
                return axisLift(s * 0.38)
            }
            return axisLift(s * 0.24)
        }

        func applyExplode(_ amount: Double, animated: Bool) {
            let t = Float(min(max(amount, 0.0), 1.0))
            SCNTransaction.begin()
            SCNTransaction.animationDuration = animated ? 0.18 : 0.0
            for node in partNodes {
                guard let base = basePositions[ObjectIdentifier(node)] else { continue }
                let delta = explodeVector(for: semanticLabel(for: node))
                node.position = SCNVector3(base.x + delta.x * t, base.y + delta.y * t, base.z + delta.z * t)
            }
            SCNTransaction.commit()
        }

        @objc func handleTap(_ gr: UITapGestureRecognizer) {
            guard let v = scnView else { return }
            let pt = gr.location(in: v)
            let hits = v.hitTest(pt, options: [.searchMode: SCNHitTestSearchMode.closest.rawValue])
            if let prev = selectedNode {
                prev.geometry?.materials.forEach { $0.emission.contents = UIColor.black }
                selectedNode = nil
            }
            guard let hitNode = hits.first?.node else {
                parent.onSelectPart?(nil)
                return
            }
            selectedNode = hitNode
            hitNode.geometry?.materials.forEach {
                $0.emission.contents = UIColor(red: 0.34, green: 0.24, blue: 0.05, alpha: 1.0)
            }
            HapticsManager.shared.detent(intensity: 0.45)
            parent.onSelectPart?(semanticLabel(for: hitNode))
        }
    }
}

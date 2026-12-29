import SwiftUI
import SceneKit
import UIKit

/// Native SceneKit viewer for bundled Blender 5.3.1 Cycles-shaded `.usdz` CAD movements!
/// Looks up an exact `<caliber.id>.usdz` first, then falls back cleanly to its honest shared
/// mechanical family base (matching `cad/blender_watch_library.py`) inside `Resources/USDZ/`.
struct USDZMovementView: UIViewRepresentable {
    let usdzURL: URL

    /// Maps sibling movements only where the core gear-train / bridge architecture is truly shared.
    private static let familyBaseMap: [String: String] = [
        "eta-6497-1": "eta-6497-1",
        "seagull-st3600": "eta-6497-1",
        "tmi-nh35a": "tmi-nh35a",
        "tmi-nh36a": "tmi-nh35a",
        "tmi-nh34a": "tmi-nh35a",
        "seiko-4r36": "tmi-nh35a",
        "seiko-6r15": "tmi-nh35a",
        "seiko-7s26": "tmi-nh35a",
        "seiko-7s36": "tmi-nh35a",
        "seiko-6309": "tmi-nh35a",
        "orient-f6922": "tmi-nh35a",
        "eta-2824-sw200": "eta-2824-sw200",
        "eta-2836-2": "eta-2824-sw200",
        "pt5000": "eta-2824-sw200",
        "miyota-9015": "miyota-9015",
        "miyota-9039": "miyota-9015",
        "miyota-9075": "miyota-9015",
        "miyota-8215": "miyota-8215",
        "miyota-8205": "miyota-8215",
        "miyota-8315": "miyota-8215",
        "valjoux-7750": "valjoux-7750",
        "sellita-sw500": "valjoux-7750",
    ]

    static func resolvedModelInfo(for caliberID: String) -> (url: URL, isFamilyBase: Bool, baseID: String)? {
        if let url = Bundle.main.url(forResource: caliberID, withExtension: "usdz", subdirectory: "USDZ")
            ?? Bundle.main.url(forResource: caliberID, withExtension: "usdz") {
            return (url, false, caliberID)
        }
        if let base = familyBaseMap[caliberID],
           let url = Bundle.main.url(forResource: base, withExtension: "usdz", subdirectory: "USDZ")
            ?? Bundle.main.url(forResource: base, withExtension: "usdz") {
            return (url, true, base)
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

    func makeUIView(context: Context) -> SCNView {
        let v = SCNView()
        v.backgroundColor = UIColor(red: 0.055, green: 0.062, blue: 0.078, alpha: 1.0)
        v.antialiasingMode = .multisampling4X
        v.allowsCameraControl = true
        v.defaultCameraController.interactionMode = .orbitTurntable
        v.defaultCameraController.inertiaEnabled = true
        v.autoenablesDefaultLighting = false

        if let scene = try? SCNScene(url: usdzURL, options: [.checkConsistency: false]) {
            addHorologyStudioLights(to: scene)

            // Frame the USDZ bounding sphere cleanly regardless of export scale (mm vs m)!
            let (minB, maxB) = scene.rootNode.boundingBox
            let center = SCNVector3(
                (minB.x + maxB.x) * 0.5,
                (minB.y + maxB.y) * 0.5,
                (minB.z + maxB.z) * 0.5
            )
            let span = max(maxB.x - minB.x, max(maxB.y - minB.y, maxB.z - minB.z))
            let safeSpan = max(span, 0.01)

            let cam = SCNNode()
            cam.camera = SCNCamera()
            cam.camera?.fieldOfView = 35
            cam.camera?.zNear = Double(safeSpan * 0.02)
            cam.camera?.zFar = Double(safeSpan * 40.0)
            cam.position = SCNVector3(center.x + safeSpan * 0.25, center.y - safeSpan * 0.85, center.z + safeSpan * 1.95)
            cam.look(at: center)
            scene.rootNode.addChildNode(cam)
            v.pointOfView = cam
            v.scene = scene
        }
        return v
    }

    func updateUIView(_ uiView: SCNView, context: Context) {}
}

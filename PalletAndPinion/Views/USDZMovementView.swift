import SwiftUI
import SceneKit
import UIKit

/// Native SceneKit viewer for bundled Blender 5.3.1 Cycles-shaded `.usdz` CAD movements!
/// Looks up `<caliber.id>.usdz` automatically inside the app bundle (Resources/USDZ/).
struct USDZMovementView: UIViewRepresentable {
    let usdzURL: URL

    static func bundledURL(for caliberID: String) -> URL? {
        if let url = Bundle.main.url(forResource: caliberID, withExtension: "usdz", subdirectory: "USDZ") {
            return url
        }
        return Bundle.main.url(forResource: caliberID, withExtension: "usdz")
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

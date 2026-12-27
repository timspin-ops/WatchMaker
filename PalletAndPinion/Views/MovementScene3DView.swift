import SwiftUI
import SceneKit
import UIKit

struct MovementScene3DView: UIViewRepresentable {
    let caliber: Caliber
    @Binding var explodeAmount: Double
    @Binding var selectedSubAssembly: SubAssemblyID?
    let onTapSubAssembly: (SubAssemblyID) -> Void

    func makeCoordinator() -> Coordinator {
        Coordinator(self)
    }

    func makeUIView(context: Context) -> SCNView {
        let scnView = SCNView()
        scnView.backgroundColor = UIColor(red: 0.055, green: 0.062, blue: 0.074, alpha: 1.0)
        scnView.antialiasingMode = .multisampling4X
        scnView.autoenablesDefaultLighting = false
        scnView.allowsCameraControl = true
        scnView.defaultCameraController.interactionMode = .orbitTurntable
        scnView.defaultCameraController.inertiaEnabled = true
        scnView.defaultCameraController.minimumVerticalAngle = -85
        scnView.defaultCameraController.maximumVerticalAngle = 85

        let built = HorologySceneBuilder.build(for: caliber, animated: true)
        scnView.scene = built.scene
        context.coordinator.layerNodes = built.layerNodes
        context.coordinator.basePositions = built.basePositions
        context.coordinator.nodeLayerMap = built.nodeLayerMap

        let tap = UITapGestureRecognizer(target: context.coordinator, action: #selector(Coordinator.handleTap(_:)))
        tap.cancelsTouchesInView = false
        scnView.addGestureRecognizer(tap)

        let spread = UIPinchGestureRecognizer(target: context.coordinator, action: #selector(Coordinator.handleExplodePinch(_:)))
        spread.delegate = context.coordinator
        scnView.addGestureRecognizer(spread)

        context.coordinator.scnView = scnView
        context.coordinator.applyExplode(explodeAmount, animated: false)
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
        context.coordinator.applyExplode(explodeAmount, animated: true)
        context.coordinator.applyHighlight(selectedSubAssembly)
    }

    final class Coordinator: NSObject, UIGestureRecognizerDelegate {
        var parent: MovementScene3DView
        weak var scnView: SCNView?
        var currentCaliberID: String = ""
        var layerNodes: [SubAssemblyID: SCNNode] = [:]
        var basePositions: [SubAssemblyID: Float] = [:]
        var nodeLayerMap: [ObjectIdentifier: SubAssemblyID] = [:]
        private var lastDetentBucket: Int = 0
        private var pinchStartExplode: Double = 0

        init(_ parent: MovementScene3DView) {
            self.parent = parent
            self.currentCaliberID = parent.caliber.id
        }

        func gestureRecognizer(_ gestureRecognizer: UIGestureRecognizer, shouldRecognizeSimultaneouslyWith otherGestureRecognizer: UIGestureRecognizer) -> Bool {
            true
        }

        func applyExplode(_ amount: Double, animated: Bool) {
            let bucket = Int((amount * 5.0).rounded())
            if bucket != lastDetentBucket {
                lastDetentBucket = bucket
                HapticsManager.shared.detent(intensity: 0.38, sharpness: 0.78)
            }

            let offsetMap: [SubAssemblyID: Float] = [
                .chronograph: 2.45,
                .rotor: 1.78,
                .balance: 1.12,
                .pallet: 0.46,
                .geartrain: -0.08,
                .mainplate: -0.82,
                .keylessCalendar: -1.70
            ]

            SCNTransaction.begin()
            SCNTransaction.animationDuration = animated ? 0.22 : 0.0
            for (id, node) in layerNodes {
                let baseY = basePositions[id] ?? 0
                let spread = (offsetMap[id] ?? 0) * Float(amount)
                node.position.y = baseY + spread
            }
            SCNTransaction.commit()
        }

        func applyHighlight(_ selected: SubAssemblyID?) {
            SCNTransaction.begin()
            SCNTransaction.animationDuration = 0.25
            for (id, node) in layerNodes {
                node.opacity = (selected == nil || id == selected) ? 1.0 : 0.22
            }
            SCNTransaction.commit()
        }

        @objc func handleTap(_ gesture: UITapGestureRecognizer) {
            guard let scnView else { return }
            let location = gesture.location(in: scnView)
            let hits = scnView.hitTest(location, options: [SCNHitTestOption.searchMode: SCNHitTestSearchMode.closest.rawValue])
            guard let first = hits.first else {
                parent.selectedSubAssembly = nil
                return
            }
            var cursor: SCNNode? = first.node
            while let node = cursor {
                if let id = nodeLayerMap[ObjectIdentifier(node)] {
                    HapticsManager.shared.detent(intensity: 0.65, sharpness: 0.85)
                    parent.selectedSubAssembly = id
                    parent.onTapSubAssembly(id)
                    return
                }
                cursor = node.parent
            }
        }

        @objc func handleExplodePinch(_ gesture: UIPinchGestureRecognizer) {
            switch gesture.state {
            case .began:
                pinchStartExplode = parent.explodeAmount
            case .changed:
                let delta = Double(gesture.scale - 1.0) * 0.85
                let next = min(max(pinchStartExplode + delta, 0.0), 1.0)
                DispatchQueue.main.async {
                    self.parent.explodeAmount = next
                }
            default:
                break
            }
        }
    }
}

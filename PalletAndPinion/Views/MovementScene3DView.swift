import SwiftUI
import SceneKit
import UIKit

/// Hero Explodable 3D Movement Viewer powered by WatchmakerSceneBuilder (zero-float sandwiched plates, central hole, dial-side hands, jewels, curved rotor, flush screws!)
struct MovementScene3DView: UIViewRepresentable {
    let caliber: Caliber
    @Binding var explodeAmount: Double
    @Binding var selectedSubAssembly: SubAssemblyID?
    let onTapSubAssembly: (SubAssemblyID) -> Void

    func makeCoordinator() -> Coordinator { Coordinator(self) }

    func makeUIView(context: Context) -> SCNView {
        let v = SCNView()
        v.backgroundColor = UIColor(red: 0.055, green: 0.062, blue: 0.074, alpha: 1.0)
        v.antialiasingMode = .multisampling4X
        v.autoenablesDefaultLighting = false
        v.allowsCameraControl = true
        v.defaultCameraController.interactionMode = .orbitTurntable
        v.defaultCameraController.inertiaEnabled = true
        v.defaultCameraController.minimumVerticalAngle = -85
        v.defaultCameraController.maximumVerticalAngle = 85

        let built = CaliberSceneRouter.build(for: caliber, animated: true)
        v.scene = built.scene
        context.coordinator.pieceNodes = built.pieceNodes
        context.coordinator.baseY = built.baseY
        context.coordinator.nodePieceMap = built.nodePieceMap

        let tap = UITapGestureRecognizer(target: context.coordinator, action: #selector(Coordinator.handleTap(_:)))
        tap.cancelsTouchesInView = false
        v.addGestureRecognizer(tap)

        let spread = UIPinchGestureRecognizer(target: context.coordinator, action: #selector(Coordinator.handleExplodePinch(_:)))
        spread.delegate = context.coordinator
        v.addGestureRecognizer(spread)

        context.coordinator.scnView = v
        context.coordinator.applyExplode(explodeAmount, animated: false)
        return v
    }

    func updateUIView(_ uiView: SCNView, context: Context) {
        context.coordinator.parent = self
        if context.coordinator.currentCaliberID != caliber.id {
            let built = CaliberSceneRouter.build(for: caliber, animated: true)
            uiView.scene = built.scene
            context.coordinator.pieceNodes = built.pieceNodes
            context.coordinator.baseY = built.baseY
            context.coordinator.nodePieceMap = built.nodePieceMap
            context.coordinator.currentCaliberID = caliber.id
        }
        context.coordinator.applyExplode(explodeAmount, animated: true)
        context.coordinator.applyHighlight(selectedSubAssembly)
    }

    static func subAssembly(for piece: MovementPieceID) -> SubAssemblyID {
        switch piece {
        case .caseBackPlate, .movementHolderRing: return .mainplate
        case .rotorScrew, .rotor, .autoBridgeScrew1, .autoBridgeScrew2, .autoBridge: return .rotor
        case .balanceCockScrew, .balanceComplete: return .balance
        case .palletBridgeScrew1, .palletBridgeScrew2, .palletBridge, .palletFork: return .pallet
        case .trainBridgeScrew1, .trainBridgeScrew2, .trainBridgeScrew3, .trainBridge, .escapeWheel, .fourthWheel, .thirdWheel, .centerWheel, .ratchetScrew, .ratchetWheel, .crownScrew, .crownWheel, .clickScrew, .clickPawl, .barrelBridgeScrew1, .barrelBridgeScrew2, .barrelBridge, .mainspringBarrel: return .geartrain
        case .handsStack, .dateRing, .settingLeverScrew, .windingStem: return .keylessCalendar
        case .mainplate: return .mainplate
        }
    }

    final class Coordinator: NSObject, UIGestureRecognizerDelegate {
        var parent: MovementScene3DView
        weak var scnView: SCNView?
        var currentCaliberID = ""
        var pieceNodes: [MovementPieceID: SCNNode] = [:]
        var baseY: [MovementPieceID: Float] = [:]
        var nodePieceMap: [ObjectIdentifier: MovementPieceID] = [:]
        private var lastDetentBucket = 0
        private var pinchStartExplode = 0.0

        init(_ parent: MovementScene3DView) {
            self.parent = parent
            self.currentCaliberID = parent.caliber.id
        }

        func gestureRecognizer(_ g: UIGestureRecognizer, shouldRecognizeSimultaneouslyWith o: UIGestureRecognizer) -> Bool { true }

        func applyExplode(_ amount: Double, animated: Bool) {
            let bucket = Int((amount * 5.0).rounded())
            if bucket != lastDetentBucket {
                lastDetentBucket = bucket
                HapticsManager.shared.detent(intensity: 0.38, sharpness: 0.78)
            }

            let explodeOffsets: [MovementPieceID: Float] = [
                .caseBackPlate: 3.75,
                .movementHolderRing: -0.35,
                .rotorScrew: 3.10,
                .rotor: 2.55,
                .autoBridgeScrew1: 2.15, .autoBridgeScrew2: 2.15,
                .autoBridge: 1.80,
                .balanceCockScrew: 1.55,
                .balanceComplete: 1.25,
                .palletBridgeScrew1: 1.00, .palletBridgeScrew2: 1.00,
                .palletBridge: 0.78,
                .palletFork: 0.56,
                .trainBridgeScrew1: 0.40, .trainBridgeScrew2: 0.40, .trainBridgeScrew3: 0.40,
                .ratchetScrew: 0.45, .crownScrew: 0.45, .clickScrew: 0.45,
                .ratchetWheel: 0.25, .crownWheel: 0.25, .clickPawl: 0.25,
                .barrelBridgeScrew1: 0.16, .barrelBridgeScrew2: 0.16,
                .trainBridge: 0.08, .barrelBridge: 0.08,
                .escapeWheel: -0.18, .fourthWheel: -0.18, .thirdWheel: -0.18, .centerWheel: -0.18, .mainspringBarrel: -0.18,
                .mainplate: -0.65,
                .settingLeverScrew: -1.05, .windingStem: -0.95,
                .dateRing: -1.25,
                .handsStack: -1.60
            ]

            SCNTransaction.begin()
            SCNTransaction.animationDuration = animated ? 0.22 : 0.0
            for (id, node) in pieceNodes {
                let by = baseY[id] ?? 0
                node.position.y = by + (explodeOffsets[id] ?? 0) * Float(amount)
            }
            SCNTransaction.commit()
        }

        func applyHighlight(_ selected: SubAssemblyID?) {
            SCNTransaction.begin()
            SCNTransaction.animationDuration = 0.25
            for (id, node) in pieceNodes {
                let sub = MovementScene3DView.subAssembly(for: id)
                node.opacity = (selected == nil || sub == selected) ? 1.0 : 0.20
            }
            SCNTransaction.commit()
        }

        @objc func handleTap(_ gesture: UITapGestureRecognizer) {
            guard let scnView else { return }
            let loc = gesture.location(in: scnView)
            let hits = scnView.hitTest(loc, options: [SCNHitTestOption.searchMode: SCNHitTestSearchMode.closest.rawValue])
            guard let first = hits.first else {
                parent.selectedSubAssembly = nil
                return
            }
            var cursor: SCNNode? = first.node
            while let node = cursor {
                if let piece = nodePieceMap[ObjectIdentifier(node)] {
                    HapticsManager.shared.detent(intensity: 0.65, sharpness: 0.85)
                    let sub = MovementScene3DView.subAssembly(for: piece)
                    parent.selectedSubAssembly = sub
                    parent.onTapSubAssembly(sub)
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
                let next = min(max(pinchStartExplode + Double(gesture.scale - 1.0) * 0.85, 0.0), 1.0)
                DispatchQueue.main.async { self.parent.explodeAmount = next }
            default:
                break
            }
        }
    }
}

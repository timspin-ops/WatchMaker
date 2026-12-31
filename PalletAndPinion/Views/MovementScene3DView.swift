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
        let v = TouchLockingSCNView()
        v.backgroundColor = UIColor(red: 0.055, green: 0.062, blue: 0.074, alpha: 1.0)
        v.antialiasingMode = .multisampling4X
        v.autoenablesDefaultLighting = false
        v.allowsCameraControl = true
        v.defaultCameraController.interactionMode = .orbitArcball
        v.defaultCameraController.inertiaEnabled = true
        v.defaultCameraController.minimumVerticalAngle = -89.5
        v.defaultCameraController.maximumVerticalAngle = 89.5

        let built = CaliberSceneRouter.build(for: caliber, animated: true)
        Self.attachCloseUpFillLight(to: built.scene)
        v.scene = built.scene
        context.coordinator.pieceNodes = built.pieceNodes
        context.coordinator.baseY = built.baseY
        context.coordinator.nodePieceMap = built.nodePieceMap

        let tap = UITapGestureRecognizer(target: context.coordinator, action: #selector(Coordinator.handleTap(_:)))
        tap.cancelsTouchesInView = false
        v.addGestureRecognizer(tap)

        context.coordinator.scnView = v
        context.coordinator.applyExplode(explodeAmount, animated: false)
        return v
    }

    /// Attaches a gentle omni headlamp right onto the camera so close-up views between exploded layers are never dark!
    private static func attachCloseUpFillLight(to scene: SCNScene) {
        if let camNode = scene.rootNode.childNodes.first(where: { $0.camera != nil }) {
            let fill = SCNNode()
            fill.light = SCNLight()
            fill.light?.type = .omni
            fill.light?.intensity = 180
            fill.light?.color = UIColor(red: 0.96, green: 0.97, blue: 1.0, alpha: 1.0)
            fill.light?.attenuationStartDistance = 2.0
            fill.light?.attenuationEndDistance = 18.0
            camNode.addChildNode(fill)
        }
    }

    func updateUIView(_ uiView: SCNView, context: Context) {
        context.coordinator.parent = self
        if context.coordinator.currentCaliberID != caliber.id {
            let built = CaliberSceneRouter.build(for: caliber, animated: true)
            Self.attachCloseUpFillLight(to: built.scene)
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
        case .caseBackPlate, .casebackGasket, .chronoPushers, .pusherSpringsAndClips, .movementHolderRing, .frontCrystal, .mainplate:
            return .mainplate
        case .rotorScrew, .rotor, .autoBridgeScrew1, .autoBridgeScrew2, .autoBridge, .autoWindingWheels:
            return .rotor
        case .chronoShoulderScrews, .chronoBridge, .chronoBrakeAndJumper, .chronoCamAndClutch, .chronoRunners:
            return .chronograph
        case .shockLyreSpring, .capJewelEndstone, .balanceCockScrew, .balanceComplete:
            return .balance
        case .palletBridgeScrew1, .palletBridgeScrew2, .palletBridge, .palletFork:
            return .pallet
        case .trainBridgeScrew1, .trainBridgeScrew2, .trainBridgeScrew3, .trainBridge, .escapeWheel, .fourthWheel, .thirdWheel, .centerWheel, .ratchetScrew, .ratchetWheel, .crownScrew, .crownWheel, .clickScrew, .clickPawl, .clickReturnSpring, .barrelBridgeScrew1, .barrelBridgeScrew2, .barrelBridge, .mainspringBarrel, .barrelLidAndMainspring:
            return .geartrain
        case .handsStack, .dialFootScrews, .watchDial, .dialWasher, .cannonPinionAndMinute, .dateCoverScrews, .dateCoverPlate, .dateRing, .dayWheelCClip, .yokeAndYokeSpring, .settingLeverScrew, .windingStem:
            return .keylessCalendar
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

        init(_ parent: MovementScene3DView) {
            self.parent = parent
            self.currentCaliberID = parent.caliber.id
        }

        func applyExplode(_ amount: Double, animated: Bool) {
            let bucket = Int((amount * 5.0).rounded())
            if bucket != lastDetentBucket {
                lastDetentBucket = bucket
                HapticsManager.shared.detent(intensity: 0.38, sharpness: 0.78)
            }

            // Strictly ordered top-to-bottom matching real watchmaker teardown sequence!
            let explodeOffsets: [MovementPieceID: Float] = [
                .caseBackPlate: 4.10,
                .casebackGasket: 3.78,
                .chronoPushers: 3.50,
                .pusherSpringsAndClips: 3.30,
                .rotorScrew: 3.05,
                .rotor: 2.65,
                .chronoShoulderScrews: 2.40,
                .chronoBrakeAndJumper: 2.22,
                .autoBridgeScrew1: 2.02, .autoBridgeScrew2: 2.02,
                .autoBridge: 1.78,
                .shockLyreSpring: 1.60,
                .capJewelEndstone: 1.48,
                .balanceCockScrew: 1.36,
                .balanceComplete: 1.15,
                .palletBridgeScrew1: 0.96, .palletBridgeScrew2: 0.96,
                .palletBridge: 0.78,
                .palletFork: 0.58,
                .trainBridgeScrew1: 0.44, .trainBridgeScrew2: 0.44, .trainBridgeScrew3: 0.44,
                .trainBridge: 0.28,
                .ratchetScrew: 0.48, .ratchetWheel: 0.32,
                .crownScrew: 0.44, .crownWheel: 0.28,
                .clickScrew: 0.42, .clickPawl: 0.26, .clickReturnSpring: 0.22,
                .barrelBridgeScrew1: 0.20, .barrelBridgeScrew2: 0.20,
                .barrelBridge: 0.12,
                .barrelLidAndMainspring: 0.02,
                .escapeWheel: -0.14, .fourthWheel: -0.18, .thirdWheel: -0.22, .centerWheel: -0.26,
                .mainspringBarrel: -0.32,
                .movementHolderRing: -0.50,
                .mainplate: -0.78,
                .yokeAndYokeSpring: -1.00,
                .settingLeverScrew: -1.16, .windingStem: -1.10,
                .dayWheelCClip: -1.32,
                .dateRing: -1.48, .dateCoverPlate: -1.62, .dateCoverScrews: -1.72,
                .cannonPinionAndMinute: -1.86,
                .dialWasher: -2.00,
                .dialFootScrews: -2.12,
                .watchDial: -2.26,
                .handsStack: -2.50,
                .frontCrystal: -2.80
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
                node.opacity = (selected == nil || sub == selected) ? 1.0 : 0.38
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
    }
}

/// Synchronously locks every enclosing UIKit UIScrollView while the user interacts
/// with a SceneKit 3D viewport so vertical drags rotate the watch instead of scrolling the page.
final class TouchLockingSCNView: SCNView {
    private static func setEnclosingScrollEnabled(_ enabled: Bool, from view: UIView?) {
        var cursor = view?.superview
        while let v = cursor {
            if let sv = v as? UIScrollView {
                sv.isScrollEnabled = enabled
            }
            cursor = v.superview
        }
    }

    override func hitTest(_ point: CGPoint, with event: UIEvent?) -> UIView? {
        let hit = super.hitTest(point, with: event)
        Self.setEnclosingScrollEnabled(hit == nil, from: self)
        return hit
    }

    override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent?) {
        Self.setEnclosingScrollEnabled(false, from: self)
        super.touchesBegan(touches, with: event)
    }

    override func touchesEnded(_ touches: Set<UITouch>, with event: UIEvent?) {
        super.touchesEnded(touches, with: event)
        Self.setEnclosingScrollEnabled(true, from: self)
    }

    override func touchesCancelled(_ touches: Set<UITouch>, with event: UIEvent?) {
        super.touchesCancelled(touches, with: event)
        Self.setEnclosingScrollEnabled(true, from: self)
    }

    override func willMove(toSuperview newSuperview: UIView?) {
        if newSuperview == nil {
            Self.setEnclosingScrollEnabled(true, from: self)
        }
        super.willMove(toSuperview: newSuperview)
    }
}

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
        scnView.backgroundColor = UIColor(red: 0.063, green: 0.071, blue: 0.082, alpha: 1.0)
        scnView.antialiasingMode = .multisampling4X
        scnView.autoenablesDefaultLighting = false
        scnView.allowsCameraControl = true
        scnView.defaultCameraController.interactionMode = .orbitTurntable
        scnView.defaultCameraController.inertiaEnabled = true
        scnView.defaultCameraController.minimumVerticalAngle = -82
        scnView.defaultCameraController.maximumVerticalAngle = 82

        let scene = buildScene(for: caliber, coordinator: context.coordinator)
        scnView.scene = scene

        // Tap gesture to select 3D sub-assembly layer
        let tap = UITapGestureRecognizer(target: context.coordinator, action: #selector(Coordinator.handleTap(_:)))
        tap.cancelsTouchesInView = false
        scnView.addGestureRecognizer(tap)

        // Two-finger vertical spread/pinch gesture to explode layers smoothly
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
            uiView.scene = buildScene(for: caliber, coordinator: context.coordinator)
            context.coordinator.currentCaliberID = caliber.id
        }
        context.coordinator.applyExplode(explodeAmount, animated: true)
        context.coordinator.applyHighlight(selectedSubAssembly)
    }

    // MARK: - Scene Construction

    private func buildScene(for caliber: Caliber, coordinator: Coordinator) -> SCNScene {
        let scene = SCNScene()
        coordinator.layerNodes.removeAll()
        coordinator.basePositions.removeAll()
        coordinator.nodeLayerMap.removeAll()

        // Studio horology lighting rig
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
        ambient.light?.intensity = 320
        ambient.light?.color = UIColor(red: 0.45, green: 0.47, blue: 0.52, alpha: 1.0)
        scene.rootNode.addChildNode(ambient)

        // Camera positioned at dramatic luxury watchmaker angle
        let cameraNode = SCNNode()
        cameraNode.camera = SCNCamera()
        cameraNode.camera?.fieldOfView = 36
        cameraNode.camera?.zNear = 0.1
        cameraNode.camera?.zFar = 100
        cameraNode.position = SCNVector3(0, 4.2, 6.9)
        cameraNode.look(at: SCNVector3(0, 0.2, 0))
        scene.rootNode.addChildNode(cameraNode)

        // PBR Materials
        let rScale = CGFloat(caliber.layer3D.radiusScale)
        let tScale = CGFloat(caliber.layer3D.thicknessScale)

        let brassMat = makeMetallicMaterial(color: UIColor(red: 0.84, green: 0.69, blue: 0.41, alpha: 1), metalness: 0.92, roughness: 0.26)
        let brightGoldMat = makeMetallicMaterial(color: UIColor(red: 0.94, green: 0.80, blue: 0.46, alpha: 1), metalness: 0.96, roughness: 0.18)
        let copperMat = makeMetallicMaterial(color: UIColor(red: 0.79, green: 0.49, blue: 0.31, alpha: 1), metalness: 0.90, roughness: 0.28)
        let rhodiumMat = makeMetallicMaterial(color: UIColor(red: 0.76, green: 0.79, blue: 0.83, alpha: 1), metalness: 0.93, roughness: 0.22)
        let slateMat = makeMetallicMaterial(color: UIColor(red: 0.30, green: 0.33, blue: 0.37, alpha: 1), metalness: 0.80, roughness: 0.38)
        let bluedMat = makeMetallicMaterial(color: UIColor(red: 0.16, green: 0.39, blue: 0.82, alpha: 1), metalness: 0.92, roughness: 0.16)
        let rubyMat = makeRubyMaterial()
        let dateMat = makeMetallicMaterial(color: UIColor(red: 0.16, green: 0.17, blue: 0.20, alpha: 1), metalness: 0.25, roughness: 0.55)

        let primaryPlateMat: SCNMaterial = {
            switch caliber.layer3D.finish {
            case "brass": return brassMat
            case "slate": return slateMat
            default: return rhodiumMat
            }
        }()

        // Container node for subtle idle drift
        let root = SCNNode()
        root.name = "movement_root"
        scene.rootNode.addChildNode(root)

        func registerLayer(_ id: SubAssemblyID, node: SCNNode, baseY: Float) {
            node.name = "layer:\(id.rawValue)"
            node.position = SCNVector3(0, baseY, 0)
            coordinator.tagSubtree(node, layerID: id)
            coordinator.layerNodes[id] = node
            coordinator.basePositions[id] = baseY
            root.addChildNode(node)
        }

        // 6. Keyless & Dial-Side Calendar Works (Bottom)
        let keylessNode = SCNNode()
        let stem = SCNNode(geometry: SCNCylinder(radius: 0.065, height: 1.5 * rScale))
        stem.geometry?.materials = [rhodiumMat]
        stem.eulerAngles = SCNVector3(0, 0, Float.pi / 2)
        stem.position = SCNVector3(1.55 * Float(rScale), 0, 0)
        keylessNode.addChildNode(stem)

        let crown = SCNNode(geometry: SCNCylinder(radius: 0.22, height: 0.20))
        crown.geometry?.materials = [brassMat]
        crown.eulerAngles = SCNVector3(0, 0, Float.pi / 2)
        crown.position = SCNVector3(2.35 * Float(rScale), 0, 0)
        keylessNode.addChildNode(crown)

        let clutch = makeGearNode(radius: 0.28, thickness: 0.14, teeth: 14, material: slateMat)
        clutch.position = SCNVector3(0.95 * Float(rScale), 0.03, 0)
        keylessNode.addChildNode(clutch)

        if caliber.layer3D.hasCalendar {
            let dateRing = SCNNode(geometry: SCNTube(innerRadius: 1.48 * rScale, outerRadius: 1.82 * rScale, height: 0.06))
            dateRing.geometry?.materials = [dateMat]
            dateRing.position = SCNVector3(0, -0.10, 0)
            keylessNode.addChildNode(dateRing)
        }
        if caliber.layer3D.hasDayWheel {
            let dayWheel = makeGearNode(radius: 0.92 * Float(rScale), thickness: 0.05, teeth: 7, material: slateMat)
            dayWheel.position = SCNVector3(0, -0.02, 0)
            keylessNode.addChildNode(dayWheel)
        }
        if caliber.layer3D.hasGMTHand {
            let gmtWheel = makeGearNode(radius: 0.62 * Float(rScale), thickness: 0.06, teeth: 24, material: bluedMat)
            gmtWheel.position = SCNVector3(0, -0.16, 0)
            keylessNode.addChildNode(gmtWheel)
        }
        registerLayer(.keylessCalendar, node: keylessNode, baseY: -0.45 * Float(tScale))

        // 5. Mainplate
        let mainplateNode = SCNNode()
        let plate = SCNNode(geometry: SCNCylinder(radius: 1.92 * rScale, height: 0.22 * tScale))
        plate.geometry?.materials = [primaryPlateMat]
        mainplateNode.addChildNode(plate)

        // Outer beveled brass ring accent
        let rim = SCNNode(geometry: SCNTorus(ringRadius: 1.90 * rScale, pipeRadius: 0.045))
        rim.geometry?.materials = [brassMat]
        rim.position = SCNVector3(0, 0.09 * Float(tScale), 0)
        mainplateNode.addChildNode(rim)

        // Embedded ruby jewels
        for angle in [0.0, 1.2, 2.5, 4.1] {
            let j = makeJewelNode(radius: 0.11, rubyMat: rubyMat, brassMat: brightGoldMat)
            j.position = SCNVector3(Float(cos(angle)) * 0.85, 0.11 * Float(tScale), Float(sin(angle)) * 0.85)
            mainplateNode.addChildNode(j)
        }
        registerLayer(.mainplate, node: mainplateNode, baseY: 0.0)

        // 4. Barrel & Gear Train
        let trainNode = SCNNode()
        let barrel = SCNNode(geometry: SCNCylinder(radius: 0.78 * rScale, height: 0.24 * tScale))
        barrel.geometry?.materials = [copperMat]
        barrel.position = SCNVector3(-0.72 * Float(rScale), 0, -0.42 * Float(rScale))
        trainNode.addChildNode(barrel)

        let centerWheel = makeGearNode(radius: 0.56 * Float(rScale), thickness: 0.07, teeth: 28, material: brightGoldMat)
        centerWheel.position = SCNVector3(0, 0.04, 0)
        trainNode.addChildNode(centerWheel)

        let thirdWheel = makeGearNode(radius: 0.42 * Float(rScale), thickness: 0.06, teeth: 22, material: brassMat)
        thirdWheel.position = SCNVector3(0.55 * Float(rScale), 0.08, 0.48 * Float(rScale))
        trainNode.addChildNode(thirdWheel)

        let fourthWheel = makeGearNode(radius: 0.34 * Float(rScale), thickness: 0.06, teeth: 18, material: brightGoldMat)
        fourthWheel.position = SCNVector3(-0.18 * Float(rScale), 0.06, 0.90 * Float(rScale))
        trainNode.addChildNode(fourthWheel)

        let escapeWheel = makeGearNode(radius: 0.27 * Float(rScale), thickness: 0.05, teeth: 15, material: rhodiumMat)
        escapeWheel.position = SCNVector3(0.52 * Float(rScale), 0.08, -0.78 * Float(rScale))
        trainNode.addChildNode(escapeWheel)

        // Subtle continuous slow gear rotation for wow factor
        centerWheel.runAction(.repeatForever(.rotateBy(x: 0, y: CGFloat.pi * 2, z: 0, duration: 24)))
        escapeWheel.runAction(.repeatForever(.rotateBy(x: 0, y: -CGFloat.pi * 2, z: 0, duration: 6)))

        // Train bridge arc
        let trainBridge = SCNNode(geometry: SCNBox(width: 1.55 * rScale, height: 0.11, length: 0.72 * rScale, chamferRadius: 0.06))
        trainBridge.geometry?.materials = [rhodiumMat]
        trainBridge.position = SCNVector3(-0.15 * Float(rScale), 0.20, 0.15 * Float(rScale))
        trainBridge.eulerAngles = SCNVector3(0, 0.55, 0)
        trainNode.addChildNode(trainBridge)

        for sx in [-0.55, 0.45] {
            let screw = makeBluedScrew(material: bluedMat)
            screw.position = SCNVector3(Float(sx) * Float(rScale), 0.26, Float(sx) * -0.25)
            trainNode.addChildNode(screw)
        }
        registerLayer(.geartrain, node: trainNode, baseY: 0.32 * Float(tScale))

        // 3. Pallet Fork & Bridge
        let palletNode = SCNNode()
        let forkArm = SCNNode(geometry: SCNBox(width: 0.56, height: 0.06, length: 0.12, chamferRadius: 0.02))
        forkArm.geometry?.materials = [rhodiumMat]
        forkArm.position = SCNVector3(0.75 * Float(rScale), 0, -0.35 * Float(rScale))
        forkArm.eulerAngles = SCNVector3(0, 0.65, 0)
        palletNode.addChildNode(forkArm)

        let rubyStone1 = SCNNode(geometry: SCNBox(width: 0.09, height: 0.07, length: 0.05, chamferRadius: 0.01))
        rubyStone1.geometry?.materials = [rubyMat]
        rubyStone1.position = SCNVector3(0.62 * Float(rScale), 0.02, -0.52 * Float(rScale))
        palletNode.addChildNode(rubyStone1)

        let rubyStone2 = rubyStone1.clone()
        rubyStone2.position = SCNVector3(0.84 * Float(rScale), 0.02, -0.44 * Float(rScale))
        palletNode.addChildNode(rubyStone2)

        let palletBridge = SCNNode(geometry: SCNBox(width: 0.72, height: 0.09, length: 0.32, chamferRadius: 0.05))
        palletBridge.geometry?.materials = [slateMat]
        palletBridge.position = SCNVector3(0.78 * Float(rScale), 0.10, -0.32 * Float(rScale))
        palletBridge.eulerAngles = SCNVector3(0, 0.65, 0)
        palletNode.addChildNode(palletBridge)

        let pScrew = makeBluedScrew(material: bluedMat)
        pScrew.position = SCNVector3(0.95 * Float(rScale), 0.15, -0.22 * Float(rScale))
        palletNode.addChildNode(pScrew)
        registerLayer(.pallet, node: palletNode, baseY: 0.60 * Float(tScale))

        // 2. Balance Cock & Oscillating Balance Wheel
        let balanceNode = SCNNode()
        let balCenter = SCNVector3(0.85 * Float(rScale), 0, 0.25 * Float(rScale))

        let wheelGroup = SCNNode()
        wheelGroup.position = balCenter
        let balRim = SCNNode(geometry: SCNTorus(ringRadius: 0.68 * rScale, pipeRadius: 0.055))
        balRim.geometry?.materials = [brightGoldMat]
        wheelGroup.addChildNode(balRim)

        for spokeIdx in 0..<3 {
            let spoke = SCNNode(geometry: SCNBox(width: 1.32 * rScale, height: 0.03, length: 0.055, chamferRadius: 0.01))
            spoke.geometry?.materials = [brightGoldMat]
            spoke.eulerAngles = SCNVector3(0, Float(spokeIdx) * Float.pi / 3.0, 0)
            wheelGroup.addChildNode(spoke)
        }
        let hairspring = SCNNode(geometry: SCNTorus(ringRadius: 0.28 * rScale, pipeRadius: 0.018))
        hairspring.geometry?.materials = [bluedMat]
        hairspring.position = SCNVector3(0, 0.06, 0)
        wheelGroup.addChildNode(hairspring)

        // Authentic oscillating balance beat!
        let oscLeft = SCNAction.rotateBy(x: 0, y: 1.25, z: 0, duration: 0.28)
        oscLeft.timingMode = .easeInEaseOut
        let oscRight = SCNAction.rotateBy(x: 0, y: -1.25, z: 0, duration: 0.28)
        oscRight.timingMode = .easeInEaseOut
        wheelGroup.runAction(.repeatForever(.sequence([oscLeft, oscRight])))
        balanceNode.addChildNode(wheelGroup)

        let cock = SCNNode(geometry: SCNBox(width: 0.95 * rScale, height: 0.11, length: 0.34 * rScale, chamferRadius: 0.07))
        cock.geometry?.materials = [rhodiumMat]
        cock.position = SCNVector3(1.05 * Float(rScale), 0.17, 0.25 * Float(rScale))
        balanceNode.addChildNode(cock)

        let shockJewel = makeJewelNode(radius: 0.14, rubyMat: rubyMat, brassMat: brightGoldMat)
        shockJewel.position = SCNVector3(balCenter.x, 0.22, balCenter.z)
        balanceNode.addChildNode(shockJewel)

        let cockScrew = makeBluedScrew(material: bluedMat)
        cockScrew.position = SCNVector3(1.38 * Float(rScale), 0.23, 0.25 * Float(rScale))
        balanceNode.addChildNode(cockScrew)
        registerLayer(.balance, node: balanceNode, baseY: 0.88 * Float(tScale))

        // 1. Optional Automatic Rotor & Winding Bridge
        if caliber.layer3D.hasRotor {
            let rotorNode = SCNNode()
            let hub = SCNNode(geometry: SCNCylinder(radius: 0.36 * rScale, height: 0.14))
            hub.geometry?.materials = [brassMat]
            rotorNode.addChildNode(hub)

            let arc = SCNNode(geometry: SCNBox(width: 3.30 * rScale, height: 0.10, length: 1.30 * rScale, chamferRadius: 0.14))
            arc.geometry?.materials = [rhodiumMat]
            arc.position = SCNVector3(0, 0.04, 0.72 * rScale)
            rotorNode.addChildNode(arc)

            let weightEdge = SCNNode(geometry: SCNBox(width: 3.10 * rScale, height: 0.15, length: 0.28 * rScale, chamferRadius: 0.06))
            weightEdge.geometry?.materials = [brassMat]
            weightEdge.position = SCNVector3(0, 0.04, 1.32 * Float(rScale))
            rotorNode.addChildNode(weightEdge)

            let bearingJewel = makeJewelNode(radius: 0.10, rubyMat: rubyMat, brassMat: brightGoldMat)
            bearingJewel.position = SCNVector3(0, 0.08, 0)
            rotorNode.addChildNode(bearingJewel)

            let swayA = SCNAction.rotateBy(x: 0, y: 0.8, z: 0, duration: 3.6)
            swayA.timingMode = .easeInEaseOut
            let swayB = SCNAction.rotateBy(x: 0, y: -0.8, z: 0, duration: 3.6)
            swayB.timingMode = .easeInEaseOut
            rotorNode.runAction(.repeatForever(.sequence([swayA, swayB])))

            registerLayer(.rotor, node: rotorNode, baseY: 1.24 * Float(tScale))
        }

        // 0. Optional Chronograph Module Layer
        if caliber.layer3D.hasChronograph {
            let chronoNode = SCNNode()
            let lever1 = SCNNode(geometry: SCNBox(width: 1.45 * rScale, height: 0.08, length: 0.20, chamferRadius: 0.03))
            lever1.geometry?.materials = [rhodiumMat]
            lever1.position = SCNVector3(-0.35 * Float(rScale), 0, 0.55 * Float(rScale))
            lever1.eulerAngles = SCNVector3(0, -0.45, 0)
            chronoNode.addChildNode(lever1)

            let lever2 = SCNNode(geometry: SCNBox(width: 1.15 * rScale, height: 0.08, length: 0.18, chamferRadius: 0.03))
            lever2.geometry?.materials = [bluedMat]
            lever2.position = SCNVector3(0.45 * Float(rScale), 0.05, 0.35 * Float(rScale))
            lever2.eulerAngles = SCNVector3(0, 0.72, 0)
            chronoNode.addChildNode(lever2)

            let cam = makeGearNode(radius: 0.36 * Float(rScale), thickness: 0.10, teeth: 8, material: brightGoldMat)
            cam.position = SCNVector3(-0.15 * Float(rScale), 0.03, -0.40 * Float(rScale))
            chronoNode.addChildNode(cam)

            registerLayer(.chronograph, node: chronoNode, baseY: 1.56 * Float(tScale))
        }

        return scene
    }

    // MARK: - Geometry & PBR Helpers

    private func makeMetallicMaterial(color: UIColor, metalness: CGFloat, roughness: CGFloat) -> SCNMaterial {
        let mat = SCNMaterial()
        mat.lightingModel = .physicallyBased
        mat.diffuse.contents = color
        mat.metalness.contents = metalness
        mat.roughness.contents = roughness
        return mat
    }

    private func makeRubyMaterial() -> SCNMaterial {
        let mat = SCNMaterial()
        mat.lightingModel = .physicallyBased
        mat.diffuse.contents = UIColor(red: 0.85, green: 0.10, blue: 0.24, alpha: 0.94)
        mat.emission.contents = UIColor(red: 0.32, green: 0.02, blue: 0.08, alpha: 1.0)
        mat.metalness.contents = 0.2
        mat.roughness.contents = 0.08
        return mat
    }

    private func makeBluedScrew(material: SCNMaterial) -> SCNNode {
        let screw = SCNNode(geometry: SCNCylinder(radius: 0.085, height: 0.06))
        screw.geometry?.materials = [material]
        return screw
    }

    private func makeJewelNode(radius: CGFloat, rubyMat: SCNMaterial, brassMat: SCNMaterial) -> SCNNode {
        let group = SCNNode()
        let chaton = SCNNode(geometry: SCNCylinder(radius: radius * 1.25, height: 0.05))
        chaton.geometry?.materials = [brassMat]
        let ruby = SCNNode(geometry: SCNCylinder(radius: radius, height: 0.065))
        ruby.geometry?.materials = [rubyMat]
        group.addChildNode(chaton)
        group.addChildNode(ruby)
        return group
    }

    private func makeGearNode(radius: Float, thickness: CGFloat, teeth: Int, material: SCNMaterial) -> SCNNode {
        let group = SCNNode()
        let body = SCNNode(geometry: SCNCylinder(radius: CGFloat(radius * 0.88), height: thickness))
        body.geometry?.materials = [material]
        group.addChildNode(body)

        let toothWidth = CGFloat(radius * 0.18)
        let toothLength = CGFloat(radius * 0.26)
        for i in 0..<teeth {
            let angle = (Float(i) / Float(teeth)) * Float.pi * 2
            let tooth = SCNNode(geometry: SCNBox(width: toothWidth, height: thickness * 0.96, length: toothLength, chamferRadius: 0.008))
            tooth.geometry?.materials = [material]
            tooth.position = SCNVector3(cos(angle) * radius * 0.93, 0, sin(angle) * radius * 0.93)
            tooth.eulerAngles = SCNVector3(0, -angle + Float.pi / 2, 0)
            group.addChildNode(tooth)
        }
        return group
    }

    // MARK: - Coordinator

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

        func tagSubtree(_ node: SCNNode, layerID: SubAssemblyID) {
            nodeLayerMap[ObjectIdentifier(node)] = layerID
            for child in node.childNodes {
                tagSubtree(child, layerID: layerID)
            }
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
                .chronograph: 2.35,
                .rotor: 1.70,
                .balance: 1.05,
                .pallet: 0.42,
                .geartrain: -0.10,
                .mainplate: -0.78,
                .keylessCalendar: -1.62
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
                if let selected {
                    node.opacity = (id == selected) ? 1.0 : 0.24
                } else {
                    node.opacity = 1.0
                }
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

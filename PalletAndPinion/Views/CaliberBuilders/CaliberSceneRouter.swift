import UIKit
import SceneKit

/// Routes EVERY caliber strictly to its own dedicated mechanical 3D architectural builder,
/// and encloses every movement inside a solid Case Spacer Ring & Screw-Down Exhibition Backplate
/// so NOTHING ever appears to hang in mid-air!
enum CaliberSceneRouter {
    static func build(for caliber: Caliber, animated: Bool = true) -> WatchmakerSceneBuilder.BuiltWatch {
        let base: WatchmakerSceneBuilder.BuiltWatch = {
            switch caliber.id {
            case "valjoux-7750":
                return Valjoux7750Builder.build(animated: animated)
            case "eta-6497-1":
                return Unitas6497Builder.build(animated: animated)
            case "tmi-nh35a", "tmi-nh36a", "tmi-nh34a", "seiko-7s26", "seiko-4r36":
                return NHFamilyBuilder.build(caliber: caliber, animated: animated)
            case "miyota-8215", "miyota-9015":
                return MiyotaBuilder.build(caliber: caliber, animated: animated)
            case "eta-2824-sw200":
                return ETA2824Builder.build(animated: animated)
            default:
                return WatchmakerSceneBuilder.build(for: caliber, animated: animated)
            }
        }()

        var pieceNodes = base.pieceNodes
        var baseY = base.baseY
        var nodePieceMap = base.nodePieceMap
        var orderedPieces = base.orderedPieces

        let rf = caliber.layer3D.radiusScale
        let caseR = CGFloat(2.08 * rf)
        let is6497 = (caliber.id == "eta-6497-1")
        let is7750 = (caliber.id == "valjoux-7750")
        let is9015 = (caliber.id == "miyota-9015")
        let topY: Float = is7750 ? 0.96 : (is6497 ? 0.60 : (is9015 ? 0.72 : 0.84))
        // Slimmer real-watch case thickness hugging the actual movement height!
        let midH: CGFloat = CGFloat(topY + 0.14)

        func tag(_ n: SCNNode, _ id: MovementPieceID) {
            nodePieceMap[ObjectIdentifier(n)] = id
            for c in n.childNodes { tag(c, id) }
        }

        // Slim Case Spacer / Movement Holder Ring encircling the movement
        let ringNode = SCNNode()
        let wall = SCNNode(geometry: SCNTube(innerRadius: caseR - 0.08, outerRadius: caseR + 0.09, height: midH))
        wall.geometry?.materials = [HorologyMaterials.gunmetal]
        ringNode.addChildNode(wall)

        let topBevel = SCNNode(geometry: SCNTorus(ringRadius: caseR + 0.01, pipeRadius: 0.04))
        topBevel.geometry?.materials = [HorologyMaterials.polishedSteel]
        topBevel.position = SCNVector3(0, Float(midH / 2), 0)
        ringNode.addChildNode(topBevel)

        let botBevel = topBevel.clone()
        botBevel.position = SCNVector3(0, Float(-midH / 2), 0)
        ringNode.addChildNode(botBevel)

        // Two case-clamp tabs seated on the ring rim
        for a in [1.1, 4.2] {
            let tab = SCNNode(geometry: SCNBox(width: 0.24, height: 0.048, length: 0.15, chamferRadius: 0.015))
            tab.geometry?.materials = [HorologyMaterials.polishedSteel]
            tab.position = SCNVector3(Float(cos(a)) * Float(caseR - 0.11), Float(midH / 2 - 0.06), Float(sin(a)) * Float(caseR - 0.11))
            tab.eulerAngles = SCNVector3(0, -Float(a), 0)
            ringNode.addChildNode(tab)
        }

        let ringY = (topY - 0.16) * 0.5
        ringNode.position.y = ringY
        base.scene.rootNode.addChildNode(ringNode)
        pieceNodes[.movementHolderRing] = ringNode
        baseY[.movementHolderRing] = ringY
        orderedPieces.insert(.movementHolderRing, at: 0)
        tag(ringNode, .movementHolderRing)

        // Slim Screw-Down Exhibition Caseback (unscrews as ONE piece CCW!)
        let backNode = SCNNode()
        let backRim = SCNNode(geometry: SCNTube(innerRadius: caseR - 0.14, outerRadius: caseR + 0.09, height: 0.065))
        backRim.geometry?.materials = [HorologyMaterials.gunmetal]
        backNode.addChildNode(backRim)

        // 6 crisp caseback wrench notches around slim bezel perimeter
        for i in 0..<6 {
            let a = (Float(i) / 6.0) * Float.pi * 2
            let notch = SCNNode(geometry: SCNBox(width: 0.11, height: 0.08, length: 0.06, chamferRadius: 0.008))
            notch.geometry?.materials = [HorologyMaterials.polishedSteel]
            notch.position = SCNVector3(cos(a) * Float(caseR - 0.01), 0.003, sin(a) * Float(caseR - 0.01))
            notch.eulerAngles = SCNVector3(0, -a, 0)
            backNode.addChildNode(notch)
        }

        // Subtle sapphire exhibition crystal pane so the movement gleams beneath until unscrewed!
        let glass = SCNNode(geometry: SCNCylinder(radius: caseR - 0.14, height: 0.016))
        let glassMat = SCNMaterial()
        glassMat.lightingModel = .physicallyBased
        glassMat.diffuse.contents = UIColor(red: 0.65, green: 0.74, blue: 0.86, alpha: 0.09)
        glassMat.metalness.contents = 0.05
        glassMat.roughness.contents = 0.04
        glass.geometry?.materials = [glassMat]
        backNode.addChildNode(glass)

        backNode.position.y = topY + 0.045
        base.scene.rootNode.addChildNode(backNode)
        pieceNodes[.caseBackPlate] = backNode
        baseY[.caseBackPlate] = topY + 0.045
        orderedPieces.insert(.caseBackPlate, at: 0)
        tag(backNode, .caseBackPlate)

        // Authentic Sunburst Watch Dial (Face) mounted on the dial side with central arbor hole!
        let dialNode = SCNNode()
        let dialDisc = SCNNode(geometry: SCNTube(innerRadius: 0.12, outerRadius: CGFloat(1.94 * rf), height: 0.03))
        let dialMat = SCNMaterial()
        dialMat.lightingModel = .physicallyBased
        dialMat.diffuse.contents = HorologyTextures.watchDialTexture(
            isChrono: is7750,
            isSmallSeconds: is6497,
            hasDate: caliber.layer3D.hasCalendar
        )
        dialMat.metalness.contents = 0.25
        dialMat.roughness.contents = 0.42
        dialDisc.geometry?.materials = [dialMat]
        dialNode.addChildNode(dialDisc)

        let dialY: Float = is7750 ? -0.22 : (is6497 ? -0.20 : -0.19)
        dialNode.position.y = dialY
        base.scene.rootNode.addChildNode(dialNode)
        pieceNodes[.watchDial] = dialNode
        baseY[.watchDial] = dialY
        orderedPieces.append(.watchDial)
        tag(dialNode, .watchDial)

        // Optional Front Sapphire Crystal (domed/flat clear glass protecting the dial & hands!)
        let crystalNode = SCNNode()
        let crystalDisc = SCNNode(geometry: SCNCylinder(radius: caseR - 0.04, height: 0.032))
        let crystalMat = SCNMaterial()
        crystalMat.lightingModel = .physicallyBased
        crystalMat.diffuse.contents = UIColor(red: 0.80, green: 0.88, blue: 0.98, alpha: 0.14)
        crystalMat.metalness.contents = 0.06
        crystalMat.roughness.contents = 0.03
        crystalDisc.geometry?.materials = [crystalMat]
        crystalNode.addChildNode(crystalDisc)
        let crystalBezel = SCNNode(geometry: SCNTorus(ringRadius: caseR - 0.03, pipeRadius: 0.025))
        crystalBezel.geometry?.materials = [HorologyMaterials.polishedSteel]
        crystalNode.addChildNode(crystalBezel)
        let crystalY: Float = dialY - 0.24
        crystalNode.position.y = crystalY
        base.scene.rootNode.addChildNode(crystalNode)
        pieceNodes[.frontCrystal] = crystalNode
        baseY[.frontCrystal] = crystalY
        orderedPieces.append(.frontCrystal)
        tag(crystalNode, .frontCrystal)

        // Caseback O-Ring Gasket seated inside the caseback channel!
        let gasketNode = SCNNode(geometry: SCNTorus(ringRadius: caseR + 0.01, pipeRadius: 0.026))
        gasketNode.geometry?.materials = [HorologyMaterials.gunmetal]
        let gasketY = topY + 0.012
        gasketNode.position.y = gasketY
        base.scene.rootNode.addChildNode(gasketNode)
        pieceNodes[.casebackGasket] = gasketNode
        baseY[.casebackGasket] = gasketY
        orderedPieces.append(.casebackGasket)
        tag(gasketNode, .casebackGasket)

        // REAL Chronograph Side Pushers (2 o'clock Start/Stop & 4 o'clock Reset!) on Valjoux 7750!
        if is7750 {
            let pushersNode = SCNNode()
            for angleDeg in [32.0, -32.0] {
                let rad = Float(angleDeg * Double.pi / 180.0)
                let pGroup = SCNNode()
                let tube = SCNNode(geometry: SCNCylinder(radius: 0.11, height: 0.34))
                tube.geometry?.materials = [HorologyMaterials.gunmetal]
                tube.eulerAngles = SCNVector3(0, 0, Float.pi / 2)
                pGroup.addChildNode(tube)

                let cap = SCNNode(geometry: SCNCylinder(radius: 0.15, height: 0.14))
                cap.geometry?.materials = [HorologyMaterials.polishedSteel]
                cap.eulerAngles = SCNVector3(0, 0, Float.pi / 2)
                cap.position = SCNVector3(0.20, 0, 0)
                pGroup.addChildNode(cap)

                let dist = Float(caseR + 0.18)
                pGroup.position = SCNVector3(cos(rad) * dist, 0.04, sin(rad) * dist)
                pGroup.eulerAngles = SCNVector3(0, -rad, 0)
                pushersNode.addChildNode(pGroup)
            }
            base.scene.rootNode.addChildNode(pushersNode)
            pieceNodes[.chronoPushers] = pushersNode
            baseY[.chronoPushers] = 0.0
            orderedPieces.append(.chronoPushers)
            tag(pushersNode, .chronoPushers)
        }

        return WatchmakerSceneBuilder.BuiltWatch(
            scene: base.scene,
            pieceNodes: pieceNodes,
            baseY: baseY,
            nodePieceMap: nodePieceMap,
            orderedPieces: orderedPieces
        )
    }
}

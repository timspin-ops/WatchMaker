import UIKit
import SceneKit

/// Shared precision micro-part primitives used across ALL caliber-specific architectural builders.
/// Guarantees zero floating parts, proper curved silhouettes, recessed screw slots, and exact pillar connections.
enum CaliberPrimitives {
    static func addPillar(to parent: SCNNode, x: Float, z: Float, bottomY: Float, topY: Float, radius: CGFloat = 0.062, mat: SCNMaterial = HorologyMaterials.goldWheel) {
        let h = max(CGFloat(topY - bottomY), 0.02)
        let p = SCNNode(geometry: SCNCylinder(radius: radius, height: h))
        p.geometry?.materials = [mat]
        p.position = SCNVector3(x, bottomY + Float(h / 2), z)
        parent.addChildNode(p)
    }

    static func addRecessedPocket(to plate: SCNNode, x: Float, z: Float, radius: CGFloat, surfaceY: Float, isBottom: Bool = false) {
        // Real 3D stepped CNC-milled recess: outer beveled wall + deeper satin inner floor + crisp lip!
        let wallH: CGFloat = 0.022
        let floor = SCNNode(geometry: SCNCylinder(radius: radius * 0.96, height: 0.010))
        let recessMat = SCNMaterial()
        recessMat.lightingModel = .physicallyBased
        recessMat.diffuse.contents = UIColor(red: 0.22, green: 0.24, blue: 0.29, alpha: 1)
        recessMat.metalness.contents = 0.80
        recessMat.roughness.contents = 0.44
        floor.geometry?.materials = [recessMat]
        floor.position = SCNVector3(x, isBottom ? surfaceY + 0.008 : surfaceY - 0.008, z)
        plate.addChildNode(floor)

        // Vertical carved inner wall ring giving unmistakable 3D pocket depth!
        let wall = SCNNode(geometry: SCNTube(innerRadius: radius * 0.94, outerRadius: radius, height: wallH))
        wall.geometry?.materials = [HorologyMaterials.gunmetal]
        wall.position = SCNVector3(x, isBottom ? surfaceY + 0.002 : surfaceY - 0.002, z)
        plate.addChildNode(wall)

        let chamfer = SCNNode(geometry: SCNTorus(ringRadius: radius, pipeRadius: 0.006))
        chamfer.geometry?.materials = [HorologyMaterials.polishedSteel]
        chamfer.position = SCNVector3(x, isBottom ? surfaceY - 0.004 : surfaceY + 0.004, z)
        plate.addChildNode(chamfer)
    }

    static func makeCClip(radius: CGFloat, thickness: CGFloat = 0.028, mat: SCNMaterial = HorologyMaterials.polishedSteel) -> SCNNode {
        let p = UIBezierPath()
        p.addArc(withCenter: .zero, radius: radius, startAngle: 0.35, endAngle: CGFloat.pi * 2 - 0.35, clockwise: true)
        p.addArc(withCenter: .zero, radius: radius * 0.68, startAngle: CGFloat.pi * 2 - 0.35, endAngle: 0.35, clockwise: false)
        p.close()
        let s = SCNShape(path: p, extrusionDepth: thickness)
        s.chamferRadius = 0.004
        s.materials = [mat]
        let n = SCNNode(geometry: s)
        n.eulerAngles = SCNVector3(-Float.pi / 2, 0, 0)
        return n
    }

    static func makeHeartCam(scale: CGFloat = 0.22, mat: SCNMaterial = HorologyMaterials.goldWheel) -> SCNNode {
        let p = UIBezierPath()
        p.move(to: CGPoint(x: 0, y: scale * 0.95))
        p.addCurve(to: CGPoint(x: scale * 0.85, y: -scale * 0.35),
                   controlPoint1: CGPoint(x: scale * 0.72, y: scale * 0.60),
                   controlPoint2: CGPoint(x: scale * 1.05, y: scale * 0.05))
        p.addCurve(to: CGPoint(x: 0, y: -scale * 0.65),
                   controlPoint1: CGPoint(x: scale * 0.60, y: -scale * 0.78),
                   controlPoint2: CGPoint(x: scale * 0.18, y: -scale * 0.72))
        p.addCurve(to: CGPoint(x: -scale * 0.85, y: -scale * 0.35),
                   controlPoint1: CGPoint(x: -scale * 0.18, y: -scale * 0.72),
                   controlPoint2: CGPoint(x: -scale * 0.60, y: -scale * 0.78))
        p.addCurve(to: CGPoint(x: 0, y: scale * 0.95),
                   controlPoint1: CGPoint(x: -scale * 1.05, y: scale * 0.05),
                   controlPoint2: CGPoint(x: -scale * 0.72, y: scale * 0.60))
        p.close()
        let s = SCNShape(path: p, extrusionDepth: 0.055)
        s.chamferRadius = 0.008
        s.materials = [mat]
        let n = SCNNode(geometry: s)
        n.eulerAngles = SCNVector3(-Float.pi / 2, 0, 0)
        return n
    }

    static func makeJumperSpring(length: CGFloat, mat: SCNMaterial = HorologyMaterials.bluedSteel) -> SCNNode {
        let g = SCNNode()
        let arm = SCNNode(geometry: SCNBox(width: length, height: 0.025, length: 0.045, chamferRadius: 0.005))
        arm.geometry?.materials = [mat]
        g.addChildNode(arm)
        let tip = SCNNode(geometry: SCNBox(width: 0.08, height: 0.032, length: 0.08, chamferRadius: 0.008))
        tip.geometry?.materials = [HorologyMaterials.polishedSteel]
        tip.position = SCNVector3(Float(length / 2), 0, 0)
        tip.eulerAngles = SCNVector3(0, Float.pi / 4, 0)
        g.addChildNode(tip)
        return g
    }

    static func makeRegulatorArmAndStud(balanceCenter: SCNVector3, radius: Float) -> SCNNode {
        let g = SCNNode()
        let regArm = HorologyShapes.makeCurvedBridge(length: CGFloat(radius * 0.72), width: 0.075, thickness: 0.032, mat: HorologyMaterials.polishedSteel)
        regArm.position = SCNVector3(balanceCenter.x - radius * 0.25, 0.02, balanceCenter.z + radius * 0.22)
        regArm.eulerAngles = SCNVector3(-Float.pi / 2, -0.55, 0)
        g.addChildNode(regArm)

        let studCarrier = HorologyShapes.makeCurvedBridge(length: CGFloat(radius * 0.56), width: 0.068, thickness: 0.03, mat: HorologyMaterials.goldWheel)
        studCarrier.position = SCNVector3(balanceCenter.x + radius * 0.18, 0.015, balanceCenter.z - radius * 0.24)
        studCarrier.eulerAngles = SCNVector3(-Float.pi / 2, 0.85, 0)
        g.addChildNode(studCarrier)
        return g
    }

    static func makeYokeAndSpring(x: Float, z: Float) -> SCNNode {
        let g = SCNNode()
        let yoke = HorologyShapes.makeCurvedBridge(length: 0.62, width: 0.13, thickness: 0.045, mat: HorologyMaterials.polishedSteel)
        yoke.position = SCNVector3(x, 0, z)
        yoke.eulerAngles = SCNVector3(-Float.pi / 2, 0.45, 0)
        g.addChildNode(yoke)

        let spring = makeJumperSpring(length: 0.48, mat: HorologyMaterials.bluedSteel)
        spring.position = SCNVector3(x - 0.18, 0.015, z - 0.18)
        spring.eulerAngles = SCNVector3(0, -0.62, 0)
        g.addChildNode(spring)
        return g
    }

    static func makeBalanceSubAssembly(x: Float, z: Float, radius: Float, bridgeY: Float, mainplateTopY: Float, animated: Bool, withBreguetOvercoil: Bool = false) -> SCNNode {
        let balNode = SCNNode()
        let wheelGrp = SCNNode()
        wheelGrp.position = SCNVector3(x, bridgeY - 0.22, z)

        let rim = SCNNode(geometry: SCNTorus(ringRadius: CGFloat(radius), pipeRadius: CGFloat(radius * 0.075)))
        rim.geometry?.materials = [HorologyMaterials.goldWheel]
        wheelGrp.addChildNode(rim)

        // 8 gold poise / timing screws around balance rim
        for i in 0..<8 {
            let a = (Float(i) / 8.0) * Float.pi * 2
            let poise = SCNNode(geometry: SCNCylinder(radius: CGFloat(radius * 0.045), height: CGFloat(radius * 0.08)))
            poise.geometry?.materials = [HorologyMaterials.roseCopper]
            poise.position = SCNVector3(cos(a) * radius * 1.07, 0, sin(a) * radius * 1.07)
            poise.eulerAngles = SCNVector3(0, -a, Float.pi / 2)
            wheelGrp.addChildNode(poise)
        }
        for i in 0..<3 {
            let sp = SCNNode(geometry: SCNBox(width: CGFloat(radius * 1.94), height: 0.025, length: 0.048, chamferRadius: 0.008))
            sp.geometry?.materials = [HorologyMaterials.goldWheel]
            sp.eulerAngles = SCNVector3(0, Float(i) * Float.pi / 3, 0)
            wheelGrp.addChildNode(sp)
        }
        // Brass hairspring collet + true Archimedean spiral hairspring
        let collet = SCNNode(geometry: SCNCylinder(radius: CGFloat(radius * 0.12), height: 0.05))
        collet.geometry?.materials = [HorologyMaterials.goldWheel]
        collet.position = SCNVector3(0, 0.045, 0)
        wheelGrp.addChildNode(collet)

        let spiral = HorologyShapes.makeSpiralHairspring(turns: withBreguetOvercoil ? 5.5 : 4.5, startR: radius * 0.12, endR: radius * 0.66, mat: HorologyMaterials.bluedSteel)
        spiral.position = SCNVector3(0, 0.048, 0)
        wheelGrp.addChildNode(spiral)

        if animated {
            let swL = SCNAction.rotateBy(x: 0, y: 1.35, z: 0, duration: 0.25); swL.timingMode = .easeInEaseOut
            let swR = SCNAction.rotateBy(x: 0, y: -1.35, z: 0, duration: 0.25); swR.timingMode = .easeInEaseOut
            wheelGrp.runAction(.repeatForever(.sequence([swL, swR])))
        }
        balNode.addChildNode(wheelGrp)

        // Shaped beveled Balance Cock clearly elevated ABOVE the balance wheel + vertical jewel boss + solid pillar to mainplate
        let cock = HorologyShapes.makeCurvedBridge(length: CGFloat(radius * 1.88), width: CGFloat(radius * 0.72), thickness: 0.12, mat: HorologyMaterials.rhodiumGeneva)
        cock.position = SCNVector3(x + radius * 0.36, bridgeY, z)
        balNode.addChildNode(cock)
        // Central downward pivot-jewel housing boss connecting the raised balance cock down to the balance staff!
        let boss = SCNNode(geometry: SCNCylinder(radius: CGFloat(radius * 0.24), height: 0.20))
        boss.geometry?.materials = [HorologyMaterials.rhodiumGeneva]
        boss.position = SCNVector3(x, bridgeY - 0.08, z)
        balNode.addChildNode(boss)
        addPillar(to: balNode, x: x + radius * 0.96, z: z, bottomY: mainplateTopY, topY: bridgeY - 0.02)
        // Outer mounting foot pad anchoring the cock flat onto the mainplate
        let foot = SCNNode(geometry: SCNCylinder(radius: CGFloat(radius * 0.22), height: 0.08))
        foot.geometry?.materials = [HorologyMaterials.rhodiumGeneva]
        foot.position = SCNVector3(x + radius * 0.96, mainplateTopY + 0.04, z)
        balNode.addChildNode(foot)

        // Incabloc / Diashock ruby chaton + endstone + steel lyre shock spring
        let shock = HorologyShapes.makeJewel(radius: CGFloat(radius * 0.22), rubyMat: HorologyMaterials.ruby, chatonMat: HorologyMaterials.goldWheel)
        shock.position = SCNVector3(x, bridgeY + 0.095, z)
        balNode.addChildNode(shock)
        let lyre = SCNNode(geometry: SCNTorus(ringRadius: CGFloat(radius * 0.185), pipeRadius: 0.016))
        lyre.geometry?.materials = [HorologyMaterials.polishedSteel]
        lyre.position = SCNVector3(x, bridgeY + 0.128, z)
        balNode.addChildNode(lyre)

        // Regulator lever + beat-error stud carrier
        balNode.addChildNode(makeRegulatorArmAndStud(balanceCenter: SCNVector3(x, bridgeY + 0.075, z), radius: radius))
        return balNode
    }

    static func makeStandardSceneBase() -> SCNScene {
        let scene = SCNScene()
        addHorologyStudioLights(to: scene)
        let cam = SCNNode()
        cam.camera = SCNCamera()
        cam.camera?.fieldOfView = 40
        cam.camera?.zNear = 0.05
        cam.camera?.zFar = 100
        cam.position = SCNVector3(0.18, 9.6, 0.01)
        cam.look(at: SCNVector3(0.18, 0.15, 0))
        scene.rootNode.addChildNode(cam)
        return scene
    }
}

// MARK: - 1. FLAGSHIP: Valjoux / ETA 7750 Full Cam Chronograph Architecture

enum Valjoux7750Builder {
    static func build(animated: Bool = true, isThreadedSettingLever: Bool = false) -> WatchmakerSceneBuilder.BuiltWatch {
        let scene = CaliberPrimitives.makeStandardSceneBase()
        var pieceNodes: [MovementPieceID: SCNNode] = [:]
        var baseY: [MovementPieceID: Float] = [:]
        var nodePieceMap: [ObjectIdentifier: MovementPieceID] = [:]
        var orderedPieces: [MovementPieceID] = []
        let root = SCNNode()
        scene.rootNode.addChildNode(root)

        func tag(_ node: SCNNode, _ id: MovementPieceID) {
            nodePieceMap[ObjectIdentifier(node)] = id
            for c in node.childNodes { tag(c, id) }
        }
        func register(_ id: MovementPieceID, _ node: SCNNode, y: Float) {
            node.position.y = y
            pieceNodes[id] = node
            baseY[id] = y
            orderedPieces.append(id)
            tag(node, id)
            root.addChildNode(node)
        }

        // Authentic thick 7750 chassis (30.00 x 7.90 mm proportions)
        let rf: Float = 1.06
        let rScale = CGFloat(rf)
        let plateTop: Float = 0.14
        let plateBot: Float = -0.14

        // MAINPLATE with central hole, machined recesses, dial-side date groove & keyless bay
        let mp = SCNNode()
        let tube = SCNNode(geometry: SCNTube(innerRadius: 0.14, outerRadius: 2.02 * rScale, height: CGFloat(plateTop - plateBot)))
        tube.geometry?.materials = [HorologyMaterials.slatePerlage]
        mp.addChildNode(tube)
        let topRim = SCNNode(geometry: SCNTorus(ringRadius: 2.00 * rScale, pipeRadius: 0.04))
        topRim.geometry?.materials = [HorologyMaterials.goldWheel]
        topRim.position = SCNVector3(0, plateTop - 0.012, 0)
        mp.addChildNode(topRim)
        let botRim = topRim.clone(); botRim.position = SCNVector3(0, plateBot + 0.012, 0)
        mp.addChildNode(botRim)

        // Train & barrel machined pockets
        CaliberPrimitives.addRecessedPocket(to: mp, x: -0.84, z: -0.44, radius: 0.72, surfaceY: plateTop)
        CaliberPrimitives.addRecessedPocket(to: mp, x: 0.0, z: 0.0, radius: 0.48, surfaceY: plateTop)
        CaliberPrimitives.addRecessedPocket(to: mp, x: 0.54, z: 0.42, radius: 0.36, surfaceY: plateTop)
        CaliberPrimitives.addRecessedPocket(to: mp, x: -0.06, z: 0.84, radius: 0.30, surfaceY: plateTop)
        CaliberPrimitives.addRecessedPocket(to: mp, x: 0.44, z: -0.62, radius: 0.26, surfaceY: plateTop)
        CaliberPrimitives.addRecessedPocket(to: mp, x: 0.86, z: 0.20, radius: 0.62, surfaceY: plateTop)
        // Dial-side recesses (date ring channel + day wheel seat + keyless bay)
        let dateGroove = SCNNode(geometry: SCNTube(innerRadius: 1.50 * rScale, outerRadius: 1.92 * rScale, height: 0.02))
        dateGroove.geometry?.materials = [HorologyMaterials.gunmetal]
        dateGroove.position = SCNVector3(0, plateBot + 0.005, 0)
        mp.addChildNode(dateGroove)
        let klBay = SCNNode(geometry: SCNBox(width: 0.96, height: 0.022, length: 0.82, chamferRadius: 0.08))
        klBay.geometry?.materials = [HorologyMaterials.gunmetal]
        klBay.position = SCNVector3(1.16, plateBot + 0.005, 0.06)
        mp.addChildNode(klBay)
        register(.mainplate, mp, y: 0.0)

        // DIAL SIDE: Hands (central sweep chrono + sub-seconds + day star wheel + C-clip + printed date ring + keyless!)
        let hands = SCNNode()
        let post = SCNNode(geometry: SCNCylinder(radius: 0.068, height: 0.52))
        post.geometry?.materials = [HorologyMaterials.polishedSteel]
        hands.addChildNode(post)
        let hr = SCNNode(geometry: SCNBox(width: 0.095, height: 0.025, length: 0.95, chamferRadius: 0.01))
        hr.geometry?.materials = [HorologyMaterials.goldWheel]; hr.pivot = SCNMatrix4MakeTranslation(0, 0, -0.36); hr.position = SCNVector3(0, -0.10, 0); hr.eulerAngles = SCNVector3(0, -0.85, 0)
        let mn = SCNNode(geometry: SCNBox(width: 0.065, height: 0.022, length: 1.48, chamferRadius: 0.01))
        mn.geometry?.materials = [HorologyMaterials.polishedSteel]; mn.pivot = SCNMatrix4MakeTranslation(0, 0, -0.60); mn.position = SCNVector3(0, -0.145, 0); mn.eulerAngles = SCNVector3(0, 0.72, 0)
        let chSec = SCNNode(geometry: SCNBox(width: 0.026, height: 0.018, length: 1.72, chamferRadius: 0.005))
        chSec.geometry?.materials = [HorologyMaterials.ruby]; chSec.pivot = SCNMatrix4MakeTranslation(0, 0, -0.72); chSec.position = SCNVector3(0, -0.185, 0)
        if animated { chSec.runAction(.repeatForever(.rotateBy(x: 0, y: -CGFloat.pi * 2, z: 0, duration: 60))) }
        hands.addChildNode(hr); hands.addChildNode(mn); hands.addChildNode(chSec)
        register(.handsStack, hands, y: plateBot - 0.02)

        let dateAndDay = SCNNode()
        let dRing = SCNNode(geometry: SCNTube(innerRadius: 1.52 * rScale, outerRadius: 1.90 * rScale, height: 0.055))
        dRing.geometry?.materials = [HorologyMaterials.dateRing]
        dateAndDay.addChildNode(dRing)
        // Printed Day-of-Week Ring (SUN–SAT) + steel retaining C-clip!
        let dayWheel = SCNNode(geometry: SCNTube(innerRadius: 0.34, outerRadius: 0.96, height: 0.045))
        dayWheel.geometry?.materials = [HorologyMaterials.dayRing]
        dayWheel.position = SCNVector3(0, 0.04, 0)
        dateAndDay.addChildNode(dayWheel)
        let cClip = CaliberPrimitives.makeCClip(radius: 0.24)
        cClip.position = SCNVector3(0, 0.075, 0)
        dateAndDay.addChildNode(cClip)
        let jumper = CaliberPrimitives.makeJumperSpring(length: 0.44)
        jumper.position = SCNVector3(1.18, 0.01, -0.82)
        jumper.eulerAngles = SCNVector3(0, 0.55, 0)
        dateAndDay.addChildNode(jumper)
        register(.dateRing, dateAndDay, y: plateBot - 0.06)

        // Keyless Works (winding stem + fluted crown + sliding pinion + yoke & spring)
        let stemGrp = SCNNode()
        let stemShaft = SCNNode(geometry: SCNCylinder(radius: 0.055, height: 1.58 * rScale))
        stemShaft.geometry?.materials = [HorologyMaterials.polishedSteel]; stemShaft.eulerAngles = SCNVector3(0, 0, Float.pi / 2); stemShaft.position = SCNVector3(1.62 * rf, 0, 0)
        stemGrp.addChildNode(stemShaft)
        let crown = HorologyShapes.makeFlutedCrown(radius: 0.26, height: 0.24, mat: HorologyMaterials.goldWheel)
        crown.position = SCNVector3(2.44 * rf, 0, 0)
        stemGrp.addChildNode(crown)
        stemGrp.addChildNode(CaliberPrimitives.makeYokeAndSpring(x: 1.04, z: -0.26))
        register(.windingStem, stemGrp, y: -0.02)

        // Bridge-side setting lever axle / detent beside 3:00 stem channel (NOT under the mainplate!)
        let slDetent = SCNNode()
        if isThreadedSettingLever {
            let slScrew = HorologyShapes.makeSlottedScrew(radius: 0.068, shaftLen: 0.14, mat: HorologyMaterials.bluedSteel)
            slDetent.addChildNode(slScrew)
        } else {
            let collar = SCNNode(geometry: SCNTube(innerRadius: 0.064, outerRadius: 0.10, height: 0.028))
            collar.geometry?.materials = [HorologyMaterials.gunmetal]; slDetent.addChildNode(collar)
            let btn = SCNNode(geometry: SCNCylinder(radius: 0.058, height: 0.05))
            btn.geometry?.materials = [HorologyMaterials.polishedSteel]; btn.position.y = 0.008; slDetent.addChildNode(btn)
        }
        slDetent.position = SCNVector3(1.48 * rf, 0, 0.28 * rf)
        register(.settingLeverScrew, slDetent, y: plateTop + 0.02)

        // TRAIN & BARREL (Seated strictly at Y=0.22 inside [0.14, 0.30])
        let wheelY: Float = 0.22
        let bx: Float = -0.84; let bz: Float = -0.44
        let barrel = SCNNode(geometry: SCNCylinder(radius: 0.68, height: 0.16))
        barrel.geometry?.materials = [HorologyMaterials.roseCopper]; barrel.position = SCNVector3(bx, 0, bz)
        register(.mainspringBarrel, barrel, y: wheelY)

        let cw = HorologyShapes.makeWheelWithPinion(radius: 0.46, thickness: 0.055, teeth: 32, spokes: 5, rimMat: HorologyMaterials.goldWheel, pinionRadius: 0.13, pinionTeeth: 10)
        if animated { cw.runAction(.repeatForever(.rotateBy(x: 0, y: CGFloat.pi * 2, z: 0, duration: 24))) }
        register(.centerWheel, cw, y: wheelY)

        let tw = HorologyShapes.makeWheelWithPinion(radius: 0.35, thickness: 0.05, teeth: 24, spokes: 4, rimMat: HorologyMaterials.goldWheel, pinionRadius: 0.11, pinionTeeth: 8)
        tw.position = SCNVector3(0.54, 0, 0.42)
        if animated { tw.runAction(.repeatForever(.rotateBy(x: 0, y: -CGFloat.pi * 2, z: 0, duration: 15))) }
        register(.thirdWheel, tw, y: wheelY)

        let fw = HorologyShapes.makeWheelWithPinion(radius: 0.29, thickness: 0.05, teeth: 20, spokes: 4, rimMat: HorologyMaterials.roseCopper, pinionRadius: 0.095, pinionTeeth: 8)
        fw.position = SCNVector3(-0.06, 0, 0.84)
        if animated { fw.runAction(.repeatForever(.rotateBy(x: 0, y: CGFloat.pi * 2, z: 0, duration: 10))) }
        register(.fourthWheel, fw, y: wheelY)

        let ew = HorologyShapes.makeWheelWithPinion(radius: 0.24, thickness: 0.045, teeth: 15, spokes: 3, rimMat: HorologyMaterials.polishedSteel, pinionRadius: 0.08, pinionTeeth: 7)
        ew.position = SCNVector3(0.44, 0, -0.62)
        if animated { ew.runAction(.repeatForever(.rotateBy(x: 0, y: -CGFloat.pi * 2, z: 0, duration: 5.5))) }
        register(.escapeWheel, ew, y: wheelY)

        // BRIDGES (Y = 0.30..0.385 with solid gold pillars to mainplate!)
        let bBot: Float = 0.30
        let bTop: Float = 0.385
        let bb = SCNNode()
        let bbPlate = HorologyShapes.makeCurvedBridge(length: 1.98, width: 1.42, thickness: 0.11, mat: HorologyMaterials.rhodiumGeneva)
        bbPlate.position = SCNVector3(bx + 0.12, 0, bz); bb.addChildNode(bbPlate)
        CaliberPrimitives.addPillar(to: bb, x: bx - 0.56, z: bz + 0.26, bottomY: plateTop - bBot, topY: 0)
        CaliberPrimitives.addPillar(to: bb, x: bx + 0.62, z: bz - 0.26, bottomY: plateTop - bBot, topY: 0)
        let bbJ = HorologyShapes.makeJewel(radius: 0.10, rubyMat: HorologyMaterials.ruby, chatonMat: HorologyMaterials.goldWheel)
        bbJ.position = SCNVector3(bx, 0.08, bz); bb.addChildNode(bbJ)
        register(.barrelBridge, bb, y: bBot)

        let bbs1 = HorologyShapes.makeSlottedScrew(radius: 0.072, shaftLen: 0.18, mat: HorologyMaterials.bluedSteel); bbs1.position = SCNVector3(bx - 0.56, 0, bz + 0.26)
        register(.barrelBridgeScrew1, bbs1, y: bTop + 0.015)
        let bbs2 = HorologyShapes.makeSlottedScrew(radius: 0.072, shaftLen: 0.18, mat: HorologyMaterials.bluedSteel); bbs2.position = SCNVector3(bx + 0.62, 0, bz - 0.26)
        register(.barrelBridgeScrew2, bbs2, y: bTop + 0.015)

        // Ratchet, Crown Wheel, Click & Click Spring
        let ratchet = HorologyShapes.makeWheelWithPinion(radius: 0.52, thickness: 0.055, teeth: 28, spokes: 0, rimMat: HorologyMaterials.polishedSteel); ratchet.position = SCNVector3(bx, 0, bz)
        register(.ratchetWheel, ratchet, y: bTop + 0.03)
        let rSc = HorologyShapes.makeSlottedScrew(radius: 0.095, shaftLen: 0.18, mat: HorologyMaterials.bluedSteel); rSc.position = SCNVector3(bx, 0, bz)
        register(.ratchetScrew, rSc, y: bTop + 0.085)

        let crownW = HorologyShapes.makeWheelWithPinion(radius: 0.34, thickness: 0.055, teeth: 20, spokes: 0, rimMat: HorologyMaterials.polishedSteel); crownW.position = SCNVector3(bx + 0.68, 0, bz - 0.44)
        register(.crownWheel, crownW, y: bTop + 0.03)
        let cSc = HorologyShapes.makeSlottedScrew(radius: 0.082, shaftLen: 0.16, mat: HorologyMaterials.bluedSteel); cSc.position = SCNVector3(bx + 0.68, 0, bz - 0.44)
        register(.crownScrew, cSc, y: bTop + 0.085)

        let click = HorologyShapes.makeCurvedBridge(length: 0.36, width: 0.14, thickness: 0.045, mat: HorologyMaterials.gunmetal); click.position = SCNVector3(bx - 0.52, 0, bz - 0.36)
        register(.clickPawl, click, y: bTop + 0.03)
        let clSc = HorologyShapes.makeSlottedScrew(radius: 0.064, shaftLen: 0.14, mat: HorologyMaterials.polishedSteel); clSc.position = SCNVector3(bx - 0.52, 0, bz - 0.36)
        register(.clickScrew, clSc, y: bTop + 0.075)

        // Train Bridge
        let tb = SCNNode()
        let tbPlate = HorologyShapes.makeCurvedBridge(length: 1.96, width: 1.12, thickness: 0.11, mat: HorologyMaterials.rhodiumGeneva)
        tbPlate.position = SCNVector3(0.18, 0, 0.32); tbPlate.eulerAngles = SCNVector3(-Float.pi / 2, 0.54, 0); tb.addChildNode(tbPlate)
        for (px, pz) in [(-0.32, 0.62), (0.64, 0.14), (0.28, 0.74)] { CaliberPrimitives.addPillar(to: tb, x: Float(px), z: Float(pz), bottomY: plateTop - bBot, topY: 0) }
        for (jx, jz) in [(0.0, 0.0), (0.54, 0.42), (-0.06, 0.84)] {
            let j = HorologyShapes.makeJewel(radius: 0.088, rubyMat: HorologyMaterials.ruby, chatonMat: HorologyMaterials.goldWheel)
            j.position = SCNVector3(Float(jx), 0.08, Float(jz)); tb.addChildNode(j)
        }
        register(.trainBridge, tb, y: bBot - 0.012)

        for (id, sx, sz) in [(MovementPieceID.trainBridgeScrew1, Float(-0.32), Float(0.62)), (.trainBridgeScrew2, 0.64, 0.14), (.trainBridgeScrew3, 0.28, 0.74)] {
            let s = HorologyShapes.makeSlottedScrew(radius: 0.068, shaftLen: 0.18, mat: HorologyMaterials.bluedSteel); s.position = SCNVector3(sx, 0, sz)
            register(id, s, y: bTop + 0.015)
        }

        // Pallet Fork + Ruby Stones + Guard Pin + Pallet Bridge
        let pf = SCNNode()
        let pfb = HorologyShapes.makeCurvedBridge(length: 0.60, width: 0.14, thickness: 0.05, mat: HorologyMaterials.polishedSteel)
        pfb.position = SCNVector3(0.66, 0, -0.28); pfb.eulerAngles = SCNVector3(-Float.pi / 2, 0.65, 0); pf.addChildNode(pfb)
        let s1 = SCNNode(geometry: SCNBox(width: 0.095, height: 0.06, length: 0.042, chamferRadius: 0.006)); s1.geometry?.materials = [HorologyMaterials.ruby]; s1.position = SCNVector3(0.47, 0.02, -0.46)
        let s2 = s1.clone(); s2.position = SCNVector3(0.64, 0.02, -0.42)
        pf.addChildNode(s1); pf.addChildNode(s2)
        register(.palletFork, pf, y: wheelY + 0.02)

        let pb = SCNNode()
        let pbp = HorologyShapes.makeCurvedBridge(length: 0.72, width: 0.30, thickness: 0.075, mat: HorologyMaterials.gunmetal)
        pbp.position = SCNVector3(0.66, 0, -0.28); pbp.eulerAngles = SCNVector3(-Float.pi / 2, 0.65, 0); pb.addChildNode(pbp)
        let pbj = HorologyShapes.makeJewel(radius: 0.072, rubyMat: HorologyMaterials.ruby, chatonMat: HorologyMaterials.goldWheel); pbj.position = SCNVector3(0.66, 0.07, -0.28); pb.addChildNode(pbj)
        register(.palletBridge, pb, y: 0.40)

        let pbs1 = HorologyShapes.makeSlottedScrew(radius: 0.056, shaftLen: 0.16, mat: HorologyMaterials.bluedSteel); pbs1.position = SCNVector3(0.46, 0, -0.40)
        register(.palletBridgeScrew1, pbs1, y: 0.485)
        let pbs2 = HorologyShapes.makeSlottedScrew(radius: 0.056, shaftLen: 0.16, mat: HorologyMaterials.bluedSteel); pbs2.position = SCNVector3(0.86, 0, -0.16)
        register(.palletBridgeScrew2, pbs2, y: 0.485)

        // Balance + Shock + Regulator + Stud Carrier
        let bal = CaliberPrimitives.makeBalanceSubAssembly(x: 0.86, z: 0.20, radius: 0.60, bridgeY: 0.14, mainplateTopY: plateTop - 0.36, animated: animated)
        register(.balanceComplete, bal, y: 0.36)
        let bcs = HorologyShapes.makeSlottedScrew(radius: 0.078, shaftLen: 0.22, mat: HorologyMaterials.bluedSteel); bcs.position = SCNVector3(0.86 + 0.55, 0, 0.20)
        register(.balanceCockScrew, bcs, y: 0.59)

        // FULL 7750 CHRONOGRAPH UPPER MODULE (Cam + Heart Cams + Reset Hammers + Coupling Clutch + Operating Levers + Top Bridge!)
        let chronoY: Float = 0.64
        let ab = SCNNode()
        // Sculpted 7750 chronograph plate bridge
        let cbPlate = HorologyShapes.makeCurvedBridge(length: 1.98, width: 1.18, thickness: 0.08, mat: HorologyMaterials.rhodiumGeneva)
        cbPlate.position = SCNVector3(-0.08, 0, 0.22)
        ab.addChildNode(cbPlate)
        // Gold Control Cam (multi-step 7750 shuttle cam!)
        let cam = HorologyShapes.makeWheelWithPinion(radius: 0.32, thickness: 0.085, teeth: 8, spokes: 0, rimMat: HorologyMaterials.goldWheel)
        cam.position = SCNVector3(-0.46, 0.09, 0.52)
        ab.addChildNode(cam)
        // Central Chronograph Heart Cam + Reset Hammer!
        let heart = CaliberPrimitives.makeHeartCam(scale: 0.24)
        heart.position = SCNVector3(0.0, 0.10, 0.0)
        ab.addChildNode(heart)
        let hammer = HorologyShapes.makeCurvedBridge(length: 0.96, width: 0.18, thickness: 0.06, mat: HorologyMaterials.bluedSteel)
        hammer.position = SCNVector3(0.32, 0.11, 0.42); hammer.eulerAngles = SCNVector3(-Float.pi / 2, -0.58, 0)
        ab.addChildNode(hammer)
        // Operating Lever + Oscillating Pinion Coupling Clutch
        let opLever = HorologyShapes.makeCurvedBridge(length: 1.12, width: 0.16, thickness: 0.055, mat: HorologyMaterials.polishedSteel)
        opLever.position = SCNVector3(-0.28, 0.11, -0.44); opLever.eulerAngles = SCNVector3(-Float.pi / 2, 0.42, 0)
        ab.addChildNode(opLever)
        let clutch = HorologyShapes.makeWheelWithPinion(radius: 0.22, thickness: 0.09, teeth: 14, spokes: 0, rimMat: HorologyMaterials.roseCopper)
        clutch.position = SCNVector3(0.56, 0.09, -0.14)
        ab.addChildNode(clutch)
        // Reset return spring
        let rSpring = CaliberPrimitives.makeJumperSpring(length: 0.52)
        rSpring.position = SCNVector3(-0.62, 0.11, 0.04); rSpring.eulerAngles = SCNVector3(0, 0.35, 0)
        ab.addChildNode(rSpring)
        // Solid pillars down to mainplate
        CaliberPrimitives.addPillar(to: ab, x: -0.78, z: 0.22, bottomY: plateTop - chronoY, topY: 0)
        CaliberPrimitives.addPillar(to: ab, x: 0.64, z: 0.22, bottomY: plateTop - chronoY, topY: 0)
        register(.autoBridge, ab, y: chronoY)

        let abs1 = HorologyShapes.makeSlottedScrew(radius: 0.072, shaftLen: 0.20, mat: HorologyMaterials.bluedSteel); abs1.position = SCNVector3(-0.78, 0, 0.22)
        register(.autoBridgeScrew1, abs1, y: chronoY + 0.09)
        let abs2 = HorologyShapes.makeSlottedScrew(radius: 0.072, shaftLen: 0.20, mat: HorologyMaterials.bluedSteel); abs2.position = SCNVector3(0.64, 0, 0.22)
        register(.autoBridgeScrew2, abs2, y: chronoY + 0.09)

        // Heavy 7750 Unidirectional Curved Crescent Rotor
        let rotor = HorologyShapes.makeRealisticRotor(outerRadius: 1.98 * rScale, hubMat: HorologyMaterials.goldWheel, bladeMat: HorologyMaterials.rhodiumGeneva, rimMat: HorologyMaterials.gunmetal, steelMat: HorologyMaterials.polishedSteel, screwMat: HorologyMaterials.bluedSteel)
        if animated {
            let sA = SCNAction.rotateBy(x: 0, y: 1.2, z: 0, duration: 3.4); sA.timingMode = .easeInEaseOut
            let sB = SCNAction.rotateBy(x: 0, y: -1.2, z: 0, duration: 3.4); sB.timingMode = .easeInEaseOut
            rotor.runAction(.repeatForever(.sequence([sA, sB])))
        }
        register(.rotor, rotor, y: 0.84)

        let rScrew = HorologyShapes.makeSlottedScrew(radius: 0.098, shaftLen: 0.22, mat: HorologyMaterials.bluedSteel)
        register(.rotorScrew, rScrew, y: 0.93)

        return WatchmakerSceneBuilder.BuiltWatch(scene: scene, pieceNodes: pieceNodes, baseY: baseY, nodePieceMap: nodePieceMap, orderedPieces: orderedPieces)
    }
}

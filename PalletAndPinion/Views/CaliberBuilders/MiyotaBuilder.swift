import UIKit
import SceneKit

// MARK: - 4. Miyota 8215 & 9015 (Unidirectional Rotor; Indirect Seconds on 8215 / Ultra-Slim 3.90 mm on 9015)

enum MiyotaBuilder {
    static func build(caliber: Caliber, animated: Bool = true) -> WatchmakerSceneBuilder.BuiltWatch {
        let is9015 = (caliber.id == "miyota-9015")
        let scene = CaliberPrimitives.makeStandardSceneBase()
        var pieceNodes: [MovementPieceID: SCNNode] = [:]
        var baseY: [MovementPieceID: Float] = [:]
        var nodePieceMap: [ObjectIdentifier: MovementPieceID] = [:]
        var orderedPieces: [MovementPieceID] = []
        let root = SCNNode(); scene.rootNode.addChildNode(root)

        func tag(_ n: SCNNode, _ id: MovementPieceID) { nodePieceMap[ObjectIdentifier(n)] = id; for c in n.childNodes { tag(c, id) } }
        func register(_ id: MovementPieceID, _ n: SCNNode, y: Float) { n.position.y = y; pieceNodes[id] = n; baseY[id] = y; orderedPieces.append(id); tag(n, id); root.addChildNode(n) }

        let tMul: Float = is9015 ? 0.72 : 1.05
        let plateTop: Float = 0.11 * tMul
        let plateBot: Float = -0.11 * tMul

        let mp = SCNNode()
        let tube = SCNNode(geometry: SCNTube(innerRadius: 0.13, outerRadius: 1.84, height: CGFloat(plateTop - plateBot)))
        tube.geometry?.materials = [is9015 ? HorologyMaterials.rhodiumGeneva : HorologyMaterials.brassPerlage]; mp.addChildNode(tube)
        let rim = SCNNode(geometry: SCNTorus(ringRadius: 1.82, pipeRadius: 0.034))
        rim.geometry?.materials = [HorologyMaterials.goldWheel]; rim.position = SCNVector3(0, plateTop - 0.01, 0); mp.addChildNode(rim)
        CaliberPrimitives.addRecessedPocket(to: mp, x: -0.74, z: -0.42, radius: 0.65, surfaceY: plateTop)
        CaliberPrimitives.addRecessedPocket(to: mp, x: 0, z: 0, radius: 0.45, surfaceY: plateTop)
        CaliberPrimitives.addRecessedPocket(to: mp, x: 0.50, z: 0.38, radius: 0.34, surfaceY: plateTop)
        CaliberPrimitives.addRecessedPocket(to: mp, x: 0.44, z: -0.58, radius: 0.24, surfaceY: plateTop)
        let dateGroove = SCNNode(geometry: SCNTube(innerRadius: 1.38, outerRadius: 1.74, height: 0.018))
        dateGroove.geometry?.materials = [HorologyMaterials.gunmetal]; dateGroove.position = SCNVector3(0, plateBot + 0.004, 0); mp.addChildNode(dateGroove)
        register(.mainplate, mp, y: 0.0)

        let hands = SCNNode()
        let post = SCNNode(geometry: SCNCylinder(radius: 0.06, height: 0.38))
        post.geometry?.materials = [HorologyMaterials.polishedSteel]; hands.addChildNode(post)
        let hr = SCNNode(geometry: SCNBox(width: 0.085, height: 0.022, length: 0.88, chamferRadius: 0.01))
        hr.geometry?.materials = [HorologyMaterials.goldWheel]; hr.pivot = SCNMatrix4MakeTranslation(0, 0, -0.34); hr.position = SCNVector3(0, -0.09, 0); hr.eulerAngles = SCNVector3(0, -0.8, 0)
        let mn = SCNNode(geometry: SCNBox(width: 0.06, height: 0.02, length: 1.38, chamferRadius: 0.01))
        mn.geometry?.materials = [HorologyMaterials.polishedSteel]; mn.pivot = SCNMatrix4MakeTranslation(0, 0, -0.56); mn.position = SCNVector3(0, -0.13, 0); mn.eulerAngles = SCNVector3(0, 0.7, 0)
        let sec = SCNNode(geometry: SCNBox(width: 0.024, height: 0.018, length: 1.50, chamferRadius: 0.005))
        sec.geometry?.materials = [HorologyMaterials.ruby]; sec.pivot = SCNMatrix4MakeTranslation(0, 0, -0.62); sec.position = SCNVector3(0, -0.17, 0)
        if animated { sec.runAction(.repeatForever(.rotateBy(x: 0, y: -CGFloat.pi * 2, z: 0, duration: 60))) }
        hands.addChildNode(hr); hands.addChildNode(mn); hands.addChildNode(sec)
        register(.handsStack, hands, y: plateBot - 0.01)

        let dRing = SCNNode(geometry: SCNTube(innerRadius: 1.40, outerRadius: 1.72, height: 0.05))
        dRing.geometry?.materials = [HorologyMaterials.dateRing]
        register(.dateRing, dRing, y: plateBot - 0.04)

        let stem = SCNNode()
        let shaft = SCNNode(geometry: SCNCylinder(radius: 0.048, height: 1.46))
        shaft.geometry?.materials = [HorologyMaterials.polishedSteel]; shaft.eulerAngles = SCNVector3(0, 0, Float.pi / 2); shaft.position = SCNVector3(1.44, 0, 0); stem.addChildNode(shaft)
        let crown = HorologyShapes.makeFlutedCrown(radius: 0.22, height: 0.20, mat: HorologyMaterials.goldWheel); crown.position = SCNVector3(2.20, 0, 0); stem.addChildNode(crown)
        stem.addChildNode(CaliberPrimitives.makeYokeAndSpring(x: 0.92, z: -0.22))
        register(.windingStem, stem, y: -0.01)
        // Bridge-side recessed push-detent button beside 3:00 stem channel (NOT a screw under the mainplate!)
        let detent = SCNNode()
        let collar = SCNNode(geometry: SCNTube(innerRadius: 0.062, outerRadius: 0.098, height: 0.028))
        collar.geometry?.materials = [HorologyMaterials.gunmetal]; detent.addChildNode(collar)
        let btn = SCNNode(geometry: SCNCylinder(radius: 0.056, height: 0.05))
        btn.geometry?.materials = [HorologyMaterials.polishedSteel]; btn.position.y = 0.008; detent.addChildNode(btn)
        detent.position = SCNVector3(1.52, 0, 0.24)
        register(.settingLeverScrew, detent, y: plateTop + 0.018)

        let wy: Float = plateTop + 0.075 * tMul
        let bx: Float = -0.74; let bz: Float = -0.42
        let barrel = SCNNode(geometry: SCNCylinder(radius: 0.62, height: CGFloat(0.14 * tMul)))
        barrel.geometry?.materials = [HorologyMaterials.roseCopper]; barrel.position = SCNVector3(bx, 0, bz)
        register(.mainspringBarrel, barrel, y: wy)

        let cw = HorologyShapes.makeWheelWithPinion(radius: 0.44, thickness: 0.05, teeth: 32, spokes: 5, rimMat: HorologyMaterials.goldWheel, pinionRadius: 0.12, pinionTeeth: 10)
        if animated { cw.runAction(.repeatForever(.rotateBy(x: 0, y: CGFloat.pi * 2, z: 0, duration: 24))) }
        register(.centerWheel, cw, y: wy)

        let tw = HorologyShapes.makeWheelWithPinion(radius: 0.32, thickness: 0.048, teeth: 24, spokes: 4, rimMat: HorologyMaterials.goldWheel, pinionRadius: 0.10, pinionTeeth: 8)
        tw.position = SCNVector3(0.50, 0, 0.38)
        if animated { tw.runAction(.repeatForever(.rotateBy(x: 0, y: -CGFloat.pi * 2, z: 0, duration: 14))) }
        register(.thirdWheel, tw, y: wy)

        let fw = HorologyShapes.makeWheelWithPinion(radius: 0.28, thickness: 0.048, teeth: 20, spokes: 4, rimMat: HorologyMaterials.roseCopper, pinionRadius: 0.088, pinionTeeth: 8)
        fw.position = SCNVector3(-0.08, 0, 0.76)
        if animated { fw.runAction(.repeatForever(.rotateBy(x: 0, y: CGFloat.pi * 2, z: 0, duration: 9))) }
        register(.fourthWheel, fw, y: wy)

        let ew = HorologyShapes.makeWheelWithPinion(radius: 0.23, thickness: 0.042, teeth: 15, spokes: 3, rimMat: HorologyMaterials.polishedSteel, pinionRadius: 0.075, pinionTeeth: 7)
        ew.position = SCNVector3(0.44, 0, -0.58)
        if animated { ew.runAction(.repeatForever(.rotateBy(x: 0, y: -CGFloat.pi * 2, z: 0, duration: 5.0))) }
        register(.escapeWheel, ew, y: wy)

        let bBot: Float = wy + 0.07 * tMul
        let bTop: Float = bBot + 0.075 * tMul
        let bb = SCNNode()
        let bbS = HorologyShapes.makeCurvedBridge(length: 1.88, width: 1.32, thickness: CGFloat(0.105 * tMul), mat: HorologyMaterials.rhodiumGeneva)
        bbS.position = SCNVector3(bx + 0.10, 0, bz); bb.addChildNode(bbS)
        CaliberPrimitives.addPillar(to: bb, x: bx - 0.50, z: bz + 0.24, bottomY: plateTop - bBot, topY: 0)
        CaliberPrimitives.addPillar(to: bb, x: bx + 0.54, z: bz - 0.24, bottomY: plateTop - bBot, topY: 0)
        register(.barrelBridge, bb, y: bBot)

        let bbs1 = HorologyShapes.makeSlottedScrew(radius: 0.066, shaftLen: 0.15, mat: HorologyMaterials.polishedSteel); bbs1.position = SCNVector3(bx - 0.50, 0, bz + 0.24)
        register(.barrelBridgeScrew1, bbs1, y: bTop + 0.012)
        let bbs2 = HorologyShapes.makeSlottedScrew(radius: 0.066, shaftLen: 0.15, mat: HorologyMaterials.polishedSteel); bbs2.position = SCNVector3(bx + 0.54, 0, bz - 0.24)
        register(.barrelBridgeScrew2, bbs2, y: bTop + 0.012)

        let ratchet = HorologyShapes.makeWheelWithPinion(radius: 0.48, thickness: 0.05, teeth: 28, spokes: 0, rimMat: HorologyMaterials.polishedSteel); ratchet.position = SCNVector3(bx, 0, bz)
        register(.ratchetWheel, ratchet, y: bTop + 0.025)
        let rSc = HorologyShapes.makeSlottedScrew(radius: 0.088, shaftLen: 0.16, mat: HorologyMaterials.polishedSteel); rSc.position = SCNVector3(bx, 0, bz)
        register(.ratchetScrew, rSc, y: bTop + 0.075)

        let crownW = HorologyShapes.makeWheelWithPinion(radius: 0.32, thickness: 0.05, teeth: 20, spokes: 0, rimMat: HorologyMaterials.polishedSteel); crownW.position = SCNVector3(bx + 0.62, 0, bz - 0.40)
        register(.crownWheel, crownW, y: bTop + 0.025)
        let cSc = HorologyShapes.makeSlottedScrew(radius: 0.074, shaftLen: 0.14, mat: HorologyMaterials.polishedSteel); cSc.position = SCNVector3(bx + 0.62, 0, bz - 0.40)
        register(.crownScrew, cSc, y: bTop + 0.075)

        let click = HorologyShapes.makeCurvedBridge(length: 0.32, width: 0.12, thickness: 0.04, mat: HorologyMaterials.gunmetal); click.position = SCNVector3(bx - 0.46, 0, bz - 0.32)
        register(.clickPawl, click, y: bTop + 0.025)
        let clSc = HorologyShapes.makeSlottedScrew(radius: 0.058, shaftLen: 0.12, mat: HorologyMaterials.polishedSteel); clSc.position = SCNVector3(bx - 0.46, 0, bz - 0.32)
        register(.clickScrew, clSc, y: bTop + 0.068)

        let tb = SCNNode()
        let tbS = HorologyShapes.makeCurvedBridge(length: 1.86, width: 1.06, thickness: CGFloat(0.105 * tMul), mat: HorologyMaterials.rhodiumGeneva)
        tbS.position = SCNVector3(0.14, 0, 0.28); tbS.eulerAngles = SCNVector3(-Float.pi / 2, 0.54, 0); tb.addChildNode(tbS)
        // Miyota 8215 distinctive indirect seconds tension friction spring!
        if !is9015 {
            let fSpring = CaliberPrimitives.makeJumperSpring(length: 0.56, mat: HorologyMaterials.goldWheel)
            fSpring.position = SCNVector3(-0.08, 0.08, 0.38); fSpring.eulerAngles = SCNVector3(0, Float.pi / 2, 0)
            tb.addChildNode(fSpring)
        }
        for (px, pz) in [(-0.30, 0.54), (0.56, 0.12), (0.24, 0.66)] { CaliberPrimitives.addPillar(to: tb, x: Float(px), z: Float(pz), bottomY: plateTop - bBot, topY: 0) }
        register(.trainBridge, tb, y: bBot - 0.012)

        for (id, sx, sz) in [(MovementPieceID.trainBridgeScrew1, Float(-0.30), Float(0.54)), (.trainBridgeScrew2, 0.56, 0.12), (.trainBridgeScrew3, 0.24, 0.66)] {
            let s = HorologyShapes.makeSlottedScrew(radius: 0.062, shaftLen: 0.15, mat: HorologyMaterials.polishedSteel); s.position = SCNVector3(sx, 0, sz)
            register(id, s, y: bTop + 0.012)
        }

        let pf = SCNNode()
        let pfb = HorologyShapes.makeCurvedBridge(length: 0.54, width: 0.12, thickness: 0.045, mat: HorologyMaterials.polishedSteel)
        pfb.position = SCNVector3(0.62, 0, -0.26); pfb.eulerAngles = SCNVector3(-Float.pi / 2, 0.65, 0); pf.addChildNode(pfb)
        let s1 = SCNNode(geometry: SCNBox(width: 0.085, height: 0.055, length: 0.038, chamferRadius: 0.005)); s1.geometry?.materials = [HorologyMaterials.ruby]; s1.position = SCNVector3(0.46, 0.02, -0.43)
        let s2 = s1.clone(); s2.position = SCNVector3(0.60, 0.02, -0.39)
        pf.addChildNode(s1); pf.addChildNode(s2)
        register(.palletFork, pf, y: wy + 0.015)

        let pb = SCNNode()
        let pbp = HorologyShapes.makeCurvedBridge(length: 0.66, width: 0.26, thickness: 0.065, mat: HorologyMaterials.gunmetal)
        pbp.position = SCNVector3(0.62, 0, -0.26); pbp.eulerAngles = SCNVector3(-Float.pi / 2, 0.65, 0); pb.addChildNode(pbp)
        register(.palletBridge, pb, y: bTop + 0.03)
        let pbs1 = HorologyShapes.makeSlottedScrew(radius: 0.052, shaftLen: 0.14, mat: HorologyMaterials.polishedSteel); pbs1.position = SCNVector3(0.44, 0, -0.36)
        register(.palletBridgeScrew1, pbs1, y: bTop + 0.10)
        let pbs2 = HorologyShapes.makeSlottedScrew(radius: 0.052, shaftLen: 0.14, mat: HorologyMaterials.polishedSteel); pbs2.position = SCNVector3(0.80, 0, -0.16)
        register(.palletBridgeScrew2, pbs2, y: bTop + 0.10)

        let bal = CaliberPrimitives.makeBalanceSubAssembly(x: 0.80, z: 0.18, radius: 0.54, bridgeY: 0.12, mainplateTopY: plateTop - (bTop + 0.02), animated: animated)
        register(.balanceComplete, bal, y: bTop + 0.02)
        let bcs = HorologyShapes.makeSlottedScrew(radius: 0.072, shaftLen: 0.18, mat: HorologyMaterials.polishedSteel); bcs.position = SCNVector3(0.80 + 0.50, 0, 0.18)
        register(.balanceCockScrew, bcs, y: bTop + 0.22)

        // Miyota Auto Bridge & Unidirectional Curved Crescent Rotor
        let abY: Float = bTop + 0.26 * tMul
        let ab = SCNNode()
        let abS = HorologyShapes.makeCurvedBridge(length: 1.48, width: 0.62, thickness: 0.065, mat: HorologyMaterials.rhodiumGeneva)
        abS.position = SCNVector3(-0.20, 0, 0.06); ab.addChildNode(abS)
        CaliberPrimitives.addPillar(to: ab, x: -0.74, z: 0.06, bottomY: plateTop - abY, topY: 0)
        CaliberPrimitives.addPillar(to: ab, x: 0.34, z: 0.06, bottomY: plateTop - abY, topY: 0)
        register(.autoBridge, ab, y: abY)

        let abs1 = HorologyShapes.makeSlottedScrew(radius: 0.062, shaftLen: 0.16, mat: HorologyMaterials.polishedSteel); abs1.position = SCNVector3(-0.74, 0, 0.06)
        register(.autoBridgeScrew1, abs1, y: abY + 0.075)
        let abs2 = HorologyShapes.makeSlottedScrew(radius: 0.062, shaftLen: 0.16, mat: HorologyMaterials.polishedSteel); abs2.position = SCNVector3(0.34, 0, 0.06)
        register(.autoBridgeScrew2, abs2, y: abY + 0.075)

        let rotor = HorologyShapes.makeRealisticRotor(outerRadius: 1.78, hubMat: HorologyMaterials.goldWheel, bladeMat: is9015 ? HorologyMaterials.rhodiumGeneva : HorologyMaterials.goldWheel, rimMat: HorologyMaterials.gunmetal, steelMat: HorologyMaterials.polishedSteel, screwMat: HorologyMaterials.bluedSteel)
        if animated { rotor.runAction(.repeatForever(.rotateBy(x: 0, y: CGFloat.pi * 2, z: 0, duration: 7.5))) }
        register(.rotor, rotor, y: abY + 0.16)
        let rScrew = HorologyShapes.makeSlottedScrew(radius: 0.088, shaftLen: 0.18, mat: HorologyMaterials.bluedSteel)
        register(.rotorScrew, rScrew, y: abY + 0.24)

        return WatchmakerSceneBuilder.BuiltWatch(scene: scene, pieceNodes: pieceNodes, baseY: baseY, nodePieceMap: nodePieceMap, orderedPieces: orderedPieces)
    }
}

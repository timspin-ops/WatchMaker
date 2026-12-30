import UIKit
import SceneKit

// MARK: - 2. ETA / Unitas 6497-1 Large Manual-Wind Pocket/Pilot Architecture (36.60 mm, Small Seconds at 9, NO Rotor, NO Date)

enum Unitas6497Builder {
    static func build(animated: Bool = true) -> WatchmakerSceneBuilder.BuiltWatch {
        let scene = CaliberPrimitives.makeStandardSceneBase()
        var pieceNodes: [MovementPieceID: SCNNode] = [:]
        var baseY: [MovementPieceID: Float] = [:]
        var nodePieceMap: [ObjectIdentifier: MovementPieceID] = [:]
        var orderedPieces: [MovementPieceID] = []
        let root = SCNNode()
        scene.rootNode.addChildNode(root)

        func tag(_ n: SCNNode, _ id: MovementPieceID) {
            nodePieceMap[ObjectIdentifier(n)] = id
            for c in n.childNodes { tag(c, id) }
        }
        func register(_ id: MovementPieceID, _ n: SCNNode, y: Float) {
            n.position.y = y
            pieceNodes[id] = n
            baseY[id] = y
            orderedPieces.append(id)
            tag(n, id)
            root.addChildNode(n)
        }

        let rf: Float = 1.14
        let rScale = CGFloat(rf)
        let plateTop: Float = 0.115
        let plateBot: Float = -0.115

        // Iconic LARGE brass perlage 16½-ligne mainplate with central bore hole & small-seconds well at 9 o'clock
        let mp = SCNNode()
        let plate = SCNNode(geometry: SCNTube(innerRadius: 0.13, outerRadius: 2.02 * rScale, height: CGFloat(plateTop - plateBot)))
        plate.geometry?.materials = [HorologyMaterials.brassPerlage]
        mp.addChildNode(plate)
        let rim = SCNNode(geometry: SCNTorus(ringRadius: 2.00 * rScale, pipeRadius: 0.04))
        rim.geometry?.materials = [HorologyMaterials.goldWheel]; rim.position = SCNVector3(0, plateTop - 0.01, 0)
        mp.addChildNode(rim)
        let botRim = rim.clone(); botRim.position = SCNVector3(0, plateBot + 0.01, 0); mp.addChildNode(botRim)

        // Recessed wheel wells (oversized barrel + center + 3rd + small-seconds 4th + escape + balance)
        CaliberPrimitives.addRecessedPocket(to: mp, x: -0.96, z: -0.46, radius: 0.84, surfaceY: plateTop)
        CaliberPrimitives.addRecessedPocket(to: mp, x: 0.0, z: 0.0, radius: 0.54, surfaceY: plateTop)
        CaliberPrimitives.addRecessedPocket(to: mp, x: 0.62, z: 0.44, radius: 0.40, surfaceY: plateTop)
        CaliberPrimitives.addRecessedPocket(to: mp, x: -1.10, z: 0.68, radius: 0.36, surfaceY: plateTop)
        CaliberPrimitives.addRecessedPocket(to: mp, x: 0.52, z: -0.68, radius: 0.28, surfaceY: plateTop)
        CaliberPrimitives.addRecessedPocket(to: mp, x: 0.94, z: 0.20, radius: 0.72, surfaceY: plateTop)
        // Dial-side keyless pocket (NO date groove on 6497-1!)
        let klBay = SCNNode(geometry: SCNBox(width: 1.05, height: 0.02, length: 0.88, chamferRadius: 0.08))
        klBay.geometry?.materials = [HorologyMaterials.gunmetal]; klBay.position = SCNVector3(1.22, plateBot + 0.004, 0.04)
        mp.addChildNode(klBay)
        register(.mainplate, mp, y: 0.0)

        // DIAL SIDE: Classic 2-hand Hour/Minute + Small Seconds sub-dial hand at 9 o'clock!
        let hands = SCNNode()
        let post = SCNNode(geometry: SCNCylinder(radius: 0.065, height: 0.40))
        post.geometry?.materials = [HorologyMaterials.polishedSteel]; hands.addChildNode(post)
        let hr = SCNNode(geometry: SCNBox(width: 0.11, height: 0.026, length: 1.02, chamferRadius: 0.01))
        hr.geometry?.materials = [HorologyMaterials.bluedSteel]; hr.pivot = SCNMatrix4MakeTranslation(0, 0, -0.38); hr.position = SCNVector3(0, -0.10, 0); hr.eulerAngles = SCNVector3(0, -0.95, 0)
        let mn = SCNNode(geometry: SCNBox(width: 0.075, height: 0.022, length: 1.58, chamferRadius: 0.01))
        mn.geometry?.materials = [HorologyMaterials.bluedSteel]; mn.pivot = SCNMatrix4MakeTranslation(0, 0, -0.64); mn.position = SCNVector3(0, -0.14, 0); mn.eulerAngles = SCNVector3(0, 0.65, 0)
        let subSec = SCNNode(geometry: SCNBox(width: 0.032, height: 0.02, length: 0.46, chamferRadius: 0.006))
        subSec.geometry?.materials = [HorologyMaterials.ruby]; subSec.pivot = SCNMatrix4MakeTranslation(0, 0, -0.18); subSec.position = SCNVector3(-1.10, -0.12, 0.68)
        if animated { subSec.runAction(.repeatForever(.rotateBy(x: 0, y: -CGFloat.pi * 2, z: 0, duration: 60))) }
        hands.addChildNode(hr); hands.addChildNode(mn); hands.addChildNode(subSec)
        register(.handsStack, hands, y: plateBot - 0.01)

        // Manual Winding Stem, Fluted Crown & Yoke/Spring
        let stem = SCNNode()
        let shaft = SCNNode(geometry: SCNCylinder(radius: 0.06, height: 1.72))
        shaft.geometry?.materials = [HorologyMaterials.polishedSteel]; shaft.eulerAngles = SCNVector3(0, 0, Float.pi / 2); shaft.position = SCNVector3(1.74, 0, 0)
        stem.addChildNode(shaft)
        let crown = HorologyShapes.makeFlutedCrown(radius: 0.29, height: 0.26, mat: HorologyMaterials.goldWheel)
        crown.position = SCNVector3(2.62, 0, 0); stem.addChildNode(crown)
        stem.addChildNode(CaliberPrimitives.makeYokeAndSpring(x: 1.12, z: -0.26))
        register(.windingStem, stem, y: -0.02)

        // Bridge-side threaded setting lever screw #5443 beside 3:00 stem channel (NOT under the mainplate!)
        let slSc = HorologyShapes.makeSlottedScrew(radius: 0.075, shaftLen: 0.14, mat: HorologyMaterials.bluedSteel)
        slSc.position = SCNVector3(1.54, 0, 0.30)
        register(.settingLeverScrew, slSc, y: plateTop + 0.025)

        // Massive Barrel & Gear Train
        let wy: Float = 0.19
        let bx: Float = -0.96; let bz: Float = -0.46
        let barrel = SCNNode(geometry: SCNCylinder(radius: 0.80, height: 0.15))
        barrel.geometry?.materials = [HorologyMaterials.roseCopper]; barrel.position = SCNVector3(bx, 0, bz)
        register(.mainspringBarrel, barrel, y: wy)

        let cw = HorologyShapes.makeWheelWithPinion(radius: 0.52, thickness: 0.06, teeth: 32, spokes: 5, rimMat: HorologyMaterials.goldWheel, pinionRadius: 0.14, pinionTeeth: 10)
        if animated { cw.runAction(.repeatForever(.rotateBy(x: 0, y: CGFloat.pi * 2, z: 0, duration: 28))) }
        register(.centerWheel, cw, y: wy)

        let tw = HorologyShapes.makeWheelWithPinion(radius: 0.38, thickness: 0.055, teeth: 24, spokes: 4, rimMat: HorologyMaterials.goldWheel, pinionRadius: 0.12, pinionTeeth: 8)
        tw.position = SCNVector3(0.62, 0, 0.44)
        if animated { tw.runAction(.repeatForever(.rotateBy(x: 0, y: -CGFloat.pi * 2, z: 0, duration: 18))) }
        register(.thirdWheel, tw, y: wy)

        let fw = HorologyShapes.makeWheelWithPinion(radius: 0.34, thickness: 0.055, teeth: 20, spokes: 4, rimMat: HorologyMaterials.roseCopper, pinionRadius: 0.10, pinionTeeth: 8)
        fw.position = SCNVector3(-1.10, 0, 0.68)
        if animated { fw.runAction(.repeatForever(.rotateBy(x: 0, y: CGFloat.pi * 2, z: 0, duration: 12))) }
        register(.fourthWheel, fw, y: wy)

        let ew = HorologyShapes.makeWheelWithPinion(radius: 0.27, thickness: 0.05, teeth: 15, spokes: 3, rimMat: HorologyMaterials.polishedSteel, pinionRadius: 0.09, pinionTeeth: 7)
        ew.position = SCNVector3(0.52, 0, -0.68)
        if animated { ew.runAction(.repeatForever(.rotateBy(x: 0, y: -CGFloat.pi * 2, z: 0, duration: 6.5))) }
        register(.escapeWheel, ew, y: wy)

        // Iconic broad Geneva-striped Barrel Bridge & Sweeping Train Bridge (solid coverage, NOT skinny strips!)
        let bBot: Float = 0.265; let bTop: Float = 0.355
        let bb = SCNNode()
        let bbShape = HorologyShapes.makeCurvedBridge(length: 2.78, width: 1.88, thickness: 0.125, mat: HorologyMaterials.rhodiumGeneva)
        bbShape.position = SCNVector3(bx + 0.18, 0, bz); bb.addChildNode(bbShape)
        CaliberPrimitives.addPillar(to: bb, x: bx - 0.66, z: bz + 0.32, bottomY: plateTop - bBot, topY: 0)
        CaliberPrimitives.addPillar(to: bb, x: bx + 0.78, z: bz - 0.32, bottomY: plateTop - bBot, topY: 0)
        let bbJ = HorologyShapes.makeJewel(radius: 0.11, rubyMat: HorologyMaterials.ruby, chatonMat: HorologyMaterials.goldWheel)
        bbJ.position = SCNVector3(bx, 0.09, bz); bb.addChildNode(bbJ)
        register(.barrelBridge, bb, y: bBot)

        let bbs1 = HorologyShapes.makeSlottedScrew(radius: 0.084, shaftLen: 0.18, mat: HorologyMaterials.bluedSteel); bbs1.position = SCNVector3(bx - 0.66, 0, bz + 0.32)
        register(.barrelBridgeScrew1, bbs1, y: bTop + 0.015)
        let bbs2 = HorologyShapes.makeSlottedScrew(radius: 0.084, shaftLen: 0.18, mat: HorologyMaterials.bluedSteel); bbs2.position = SCNVector3(bx + 0.78, 0, bz - 0.32)
        register(.barrelBridgeScrew2, bbs2, y: bTop + 0.015)

        // Oversized Ratchet Wheel, Left-Hand Crown Wheel & Click with curved spring
        let ratchet = HorologyShapes.makeWheelWithPinion(radius: 0.62, thickness: 0.06, teeth: 32, spokes: 0, rimMat: HorologyMaterials.polishedSteel); ratchet.position = SCNVector3(bx, 0, bz)
        register(.ratchetWheel, ratchet, y: bTop + 0.03)
        let rSc = HorologyShapes.makeSlottedScrew(radius: 0.11, shaftLen: 0.18, mat: HorologyMaterials.bluedSteel); rSc.position = SCNVector3(bx, 0, bz)
        register(.ratchetScrew, rSc, y: bTop + 0.09)

        let crownW = HorologyShapes.makeWheelWithPinion(radius: 0.42, thickness: 0.06, teeth: 24, spokes: 0, rimMat: HorologyMaterials.polishedSteel); crownW.position = SCNVector3(bx + 0.80, 0, bz - 0.46)
        register(.crownWheel, crownW, y: bTop + 0.03)
        let cSc = HorologyShapes.makeSlottedScrew(radius: 0.095, shaftLen: 0.16, mat: HorologyMaterials.bluedSteel); cSc.position = SCNVector3(bx + 0.80, 0, bz - 0.46)
        register(.crownScrew, cSc, y: bTop + 0.09)

        let click = HorologyShapes.makeCurvedBridge(length: 0.44, width: 0.16, thickness: 0.05, mat: HorologyMaterials.polishedSteel); click.position = SCNVector3(bx - 0.58, 0, bz - 0.42)
        click.addChildNode(CaliberPrimitives.makeJumperSpring(length: 0.34))
        register(.clickPawl, click, y: bTop + 0.03)
        let clSc = HorologyShapes.makeSlottedScrew(radius: 0.072, shaftLen: 0.14, mat: HorologyMaterials.bluedSteel); clSc.position = SCNVector3(bx - 0.58, 0, bz - 0.42)
        register(.clickScrew, clSc, y: bTop + 0.08)

        // Sweeping WIDE Train Bridge covering Center, Third, Small-Seconds & Escape
        let tb = SCNNode()
        let tbShape = HorologyShapes.makeCurvedBridge(length: 2.84, width: 1.54, thickness: 0.125, mat: HorologyMaterials.rhodiumGeneva)
        tbShape.position = SCNVector3(-0.18, 0, 0.38); tbShape.eulerAngles = SCNVector3(-Float.pi / 2, -0.22, 0); tb.addChildNode(tbShape)
        for (px, pz) in [(-0.88, 0.58), (0.64, 0.24), (0.04, 0.68)] { CaliberPrimitives.addPillar(to: tb, x: Float(px), z: Float(pz), bottomY: plateTop - bBot, topY: 0) }
        for (jx, jz) in [(0.0, 0.0), (0.62, 0.44), (-1.10, 0.68)] {
            let j = HorologyShapes.makeJewel(radius: 0.095, rubyMat: HorologyMaterials.ruby, chatonMat: HorologyMaterials.goldWheel); j.position = SCNVector3(Float(jx), 0.085, Float(jz)); tb.addChildNode(j)
        }
        register(.trainBridge, tb, y: bBot - 0.012)

        for (id, sx, sz) in [(MovementPieceID.trainBridgeScrew1, Float(-0.88), Float(0.58)), (.trainBridgeScrew2, 0.64, 0.24), (.trainBridgeScrew3, 0.04, 0.68)] {
            let sc = HorologyShapes.makeSlottedScrew(radius: 0.078, shaftLen: 0.18, mat: HorologyMaterials.bluedSteel); sc.position = SCNVector3(sx, 0, sz)
            register(id, sc, y: bTop + 0.015)
        }

        // Pallet Fork & Bridge
        let pf = SCNNode()
        let pfb = HorologyShapes.makeCurvedBridge(length: 0.68, width: 0.16, thickness: 0.055, mat: HorologyMaterials.polishedSteel)
        pfb.position = SCNVector3(0.74, 0, -0.32); pfb.eulerAngles = SCNVector3(-Float.pi / 2, 0.65, 0); pf.addChildNode(pfb)
        let s1 = SCNNode(geometry: SCNBox(width: 0.10, height: 0.065, length: 0.045, chamferRadius: 0.006)); s1.geometry?.materials = [HorologyMaterials.ruby]; s1.position = SCNVector3(0.54, 0.02, -0.50)
        let s2 = s1.clone(); s2.position = SCNVector3(0.72, 0.02, -0.46)
        pf.addChildNode(s1); pf.addChildNode(s2)
        register(.palletFork, pf, y: wy + 0.02)

        let pb = SCNNode()
        let pbp = HorologyShapes.makeCurvedBridge(length: 0.78, width: 0.34, thickness: 0.08, mat: HorologyMaterials.rhodiumGeneva)
        pbp.position = SCNVector3(0.74, 0, -0.32); pbp.eulerAngles = SCNVector3(-Float.pi / 2, 0.65, 0); pb.addChildNode(pbp)
        let pbj = HorologyShapes.makeJewel(radius: 0.08, rubyMat: HorologyMaterials.ruby, chatonMat: HorologyMaterials.goldWheel); pbj.position = SCNVector3(0.74, 0.075, -0.32); pb.addChildNode(pbj)
        register(.palletBridge, pb, y: 0.36)

        let pbs1 = HorologyShapes.makeSlottedScrew(radius: 0.064, shaftLen: 0.16, mat: HorologyMaterials.bluedSteel); pbs1.position = SCNVector3(0.52, 0, -0.44)
        register(.palletBridgeScrew1, pbs1, y: 0.45)
        let pbs2 = HorologyShapes.makeSlottedScrew(radius: 0.064, shaftLen: 0.16, mat: HorologyMaterials.bluedSteel); pbs2.position = SCNVector3(0.96, 0, -0.20)
        register(.palletBridgeScrew2, pbs2, y: 0.45)

        // Large 18,000 vph Breguet-overcoil style Balance Wheel!
        let bal = CaliberPrimitives.makeBalanceSubAssembly(x: 0.94, z: 0.20, radius: 0.68, bridgeY: 0.14, mainplateTopY: plateTop - 0.34, animated: animated, withBreguetOvercoil: true)
        register(.balanceComplete, bal, y: 0.34)
        let bcs = HorologyShapes.makeSlottedScrew(radius: 0.088, shaftLen: 0.22, mat: HorologyMaterials.bluedSteel); bcs.position = SCNVector3(0.94 + 0.62, 0, 0.20)
        register(.balanceCockScrew, bcs, y: 0.56)

        return WatchmakerSceneBuilder.BuiltWatch(scene: scene, pieceNodes: pieceNodes, baseY: baseY, nodePieceMap: nodePieceMap, orderedPieces: orderedPieces)
    }
}

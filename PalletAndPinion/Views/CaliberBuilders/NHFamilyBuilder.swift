import UIKit
import SceneKit

// MARK: - 3. TMI NH35A / NH36A / NH34A & Seiko 7S26 / 4R36 (Magic Lever Automatic Family!)

enum NHFamilyBuilder {
    static func build(caliber: Caliber, animated: Bool = true) -> WatchmakerSceneBuilder.BuiltWatch {
        let scene = CaliberPrimitives.makeStandardSceneBase()
        var pieceNodes: [MovementPieceID: SCNNode] = [:]
        var baseY: [MovementPieceID: Float] = [:]
        var nodePieceMap: [ObjectIdentifier: MovementPieceID] = [:]
        var orderedPieces: [MovementPieceID] = []
        let root = SCNNode()
        scene.rootNode.addChildNode(root)

        let hasDay = caliber.layer3D.hasDayWheel
        let hasGMT = caliber.layer3D.hasGMTHand
        let is7S26 = (caliber.id == "seiko-7s26")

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

        let plateTop: Float = 0.115
        let plateBot: Float = -0.115
        let plateMat = is7S26 ? HorologyMaterials.slatePerlage : HorologyMaterials.nickelPerlage

        let mp = SCNNode()
        let tube = SCNNode(geometry: SCNTube(innerRadius: 0.13, outerRadius: 1.90, height: CGFloat(plateTop - plateBot)))
        tube.geometry?.materials = [plateMat]; mp.addChildNode(tube)
        let rim = SCNNode(geometry: SCNTorus(ringRadius: 1.88, pipeRadius: 0.036))
        rim.geometry?.materials = [HorologyMaterials.goldWheel]; rim.position = SCNVector3(0, plateTop - 0.01, 0); mp.addChildNode(rim)
        let botRim = rim.clone(); botRim.position = SCNVector3(0, plateBot + 0.01, 0); mp.addChildNode(botRim)

        CaliberPrimitives.addRecessedPocket(to: mp, x: -0.78, z: -0.44, radius: 0.68, surfaceY: plateTop)
        CaliberPrimitives.addRecessedPocket(to: mp, x: 0.0, z: 0.0, radius: 0.48, surfaceY: plateTop)
        CaliberPrimitives.addRecessedPocket(to: mp, x: 0.54, z: 0.40, radius: 0.36, surfaceY: plateTop)
        CaliberPrimitives.addRecessedPocket(to: mp, x: -0.08, z: 0.80, radius: 0.30, surfaceY: plateTop)
        CaliberPrimitives.addRecessedPocket(to: mp, x: 0.46, z: -0.60, radius: 0.25, surfaceY: plateTop)
        CaliberPrimitives.addRecessedPocket(to: mp, x: 0.82, z: 0.18, radius: 0.60, surfaceY: plateTop)

        let dateGroove = SCNNode(geometry: SCNTube(innerRadius: 1.42, outerRadius: 1.80, height: 0.02))
        dateGroove.geometry?.materials = [HorologyMaterials.gunmetal]; dateGroove.position = SCNVector3(0, plateBot + 0.004, 0); mp.addChildNode(dateGroove)
        let klBay = SCNNode(geometry: SCNBox(width: 0.90, height: 0.02, length: 0.74, chamferRadius: 0.08))
        klBay.geometry?.materials = [HorologyMaterials.gunmetal]; klBay.position = SCNVector3(1.06, plateBot + 0.004, 0.05); mp.addChildNode(klBay)
        register(.mainplate, mp, y: 0.0)

        // DIAL SIDE: Hands (+ GMT 24h hand on NH34A!)
        let hands = SCNNode()
        let postH: CGFloat = hasGMT ? 0.52 : 0.40
        let post = SCNNode(geometry: SCNCylinder(radius: 0.065, height: postH))
        post.geometry?.materials = [HorologyMaterials.polishedSteel]; hands.addChildNode(post)
        let hr = SCNNode(geometry: SCNBox(width: 0.09, height: 0.024, length: 0.90, chamferRadius: 0.01))
        hr.geometry?.materials = [HorologyMaterials.goldWheel]; hr.pivot = SCNMatrix4MakeTranslation(0, 0, -0.35); hr.position = SCNVector3(0, -0.10, 0); hr.eulerAngles = SCNVector3(0, -0.9, 0)
        let mn = SCNNode(geometry: SCNBox(width: 0.065, height: 0.022, length: 1.42, chamferRadius: 0.01))
        mn.geometry?.materials = [HorologyMaterials.polishedSteel]; mn.pivot = SCNMatrix4MakeTranslation(0, 0, -0.58); mn.position = SCNVector3(0, -0.14, 0); mn.eulerAngles = SCNVector3(0, 0.7, 0)
        let sec = SCNNode(geometry: SCNBox(width: 0.026, height: 0.018, length: 1.56, chamferRadius: 0.006))
        sec.geometry?.materials = [HorologyMaterials.ruby]; sec.pivot = SCNMatrix4MakeTranslation(0, 0, -0.66); sec.position = SCNVector3(0, -0.18, 0)
        if animated { sec.runAction(.repeatForever(.rotateBy(x: 0, y: -CGFloat.pi * 2, z: 0, duration: 60))) }
        hands.addChildNode(hr); hands.addChildNode(mn); hands.addChildNode(sec)
        if hasGMT {
            let gmtHand = SCNNode(geometry: SCNBox(width: 0.045, height: 0.02, length: 1.48, chamferRadius: 0.006))
            gmtHand.geometry?.materials = [HorologyMaterials.bluedSteel]; gmtHand.pivot = SCNMatrix4MakeTranslation(0, 0, -0.62); gmtHand.position = SCNVector3(0, -0.22, 0); gmtHand.eulerAngles = SCNVector3(0, 2.2, 0)
            hands.addChildNode(gmtHand)
        }
        register(.handsStack, hands, y: plateBot - 0.01)

        // Calendar Stack: Printed Date Ring + Jumper (+ Day Star Wheel + C-Clip on NH36/7S26/4R36, + 24h GMT Wheel on NH34A!)
        let calGrp = SCNNode()
        let dRing = SCNNode(geometry: SCNTube(innerRadius: 1.44, outerRadius: 1.78, height: 0.055))
        dRing.geometry?.materials = [HorologyMaterials.dateRing]; calGrp.addChildNode(dRing)
        let jumper = CaliberPrimitives.makeJumperSpring(length: 0.42)
        jumper.position = SCNVector3(1.10, 0.01, -0.78); jumper.eulerAngles = SCNVector3(0, 0.55, 0); calGrp.addChildNode(jumper)
        if hasDay {
            let day = SCNNode(geometry: SCNTube(innerRadius: 0.34, outerRadius: 0.96, height: 0.045))
            day.geometry?.materials = [HorologyMaterials.dayRing]
            day.position = SCNVector3(0, -0.025, 0); calGrp.addChildNode(day)
            let clip = CaliberPrimitives.makeCClip(radius: 0.24); clip.position = SCNVector3(0, -0.055, 0); calGrp.addChildNode(clip)
        }
        if hasGMT {
            let gmtW = SCNNode(geometry: SCNTube(innerRadius: 0.36, outerRadius: 0.88, height: 0.05))
            gmtW.geometry?.materials = [HorologyMaterials.gmtRing]
            gmtW.position = SCNVector3(0, -0.045, 0); calGrp.addChildNode(gmtW)
        }
        register(.dateRing, calGrp, y: plateBot - 0.04)

        let stem = SCNNode()
        let shaft = SCNNode(geometry: SCNCylinder(radius: 0.05, height: 1.50))
        shaft.geometry?.materials = [HorologyMaterials.polishedSteel]; shaft.eulerAngles = SCNVector3(0, 0, Float.pi / 2); shaft.position = SCNVector3(1.50, 0, 0); stem.addChildNode(shaft)
        let crown = HorologyShapes.makeFlutedCrown(radius: 0.23, height: 0.21, mat: HorologyMaterials.goldWheel); crown.position = SCNVector3(2.26, 0, 0); stem.addChildNode(crown)
        stem.addChildNode(CaliberPrimitives.makeYokeAndSpring(x: 0.96, z: -0.24))
        register(.windingStem, stem, y: -0.02)

        // Push-button detent ("A" dot on bridge side — NOT a screw underneath the dial/rotor!)
        let detent = SCNNode()
        let collar = SCNNode(geometry: SCNTube(innerRadius: 0.068, outerRadius: 0.105, height: 0.03))
        collar.geometry?.materials = [HorologyMaterials.gunmetal]; detent.addChildNode(collar)
        let btn = SCNNode(geometry: SCNCylinder(radius: 0.062, height: 0.055))
        btn.geometry?.materials = [HorologyMaterials.polishedSteel]; btn.position.y = 0.01; detent.addChildNode(btn)
        detent.position = SCNVector3(1.58, 0, 0.24)
        register(.settingLeverScrew, detent, y: plateTop + 0.018)

        // Barrel & Gear Train
        let wy: Float = 0.185
        let bx: Float = -0.78; let bz: Float = -0.44
        let barrel = SCNNode(geometry: SCNCylinder(radius: 0.66, height: 0.15))
        barrel.geometry?.materials = [HorologyMaterials.roseCopper]; barrel.position = SCNVector3(bx, 0, bz)
        register(.mainspringBarrel, barrel, y: wy)

        let cw = HorologyShapes.makeWheelWithPinion(radius: 0.46, thickness: 0.055, teeth: 32, spokes: 5, rimMat: HorologyMaterials.goldWheel, pinionRadius: 0.13, pinionTeeth: 10)
        if animated { cw.runAction(.repeatForever(.rotateBy(x: 0, y: CGFloat.pi * 2, z: 0, duration: 24))) }
        register(.centerWheel, cw, y: wy)

        let tw = HorologyShapes.makeWheelWithPinion(radius: 0.34, thickness: 0.05, teeth: 24, spokes: 4, rimMat: HorologyMaterials.goldWheel, pinionRadius: 0.105, pinionTeeth: 8)
        tw.position = SCNVector3(0.54, 0, 0.40)
        if animated { tw.runAction(.repeatForever(.rotateBy(x: 0, y: -CGFloat.pi * 2, z: 0, duration: 15))) }
        register(.thirdWheel, tw, y: wy)

        let fw = HorologyShapes.makeWheelWithPinion(radius: 0.29, thickness: 0.05, teeth: 20, spokes: 4, rimMat: HorologyMaterials.roseCopper, pinionRadius: 0.09, pinionTeeth: 8)
        fw.position = SCNVector3(-0.08, 0, 0.80)
        if animated { fw.runAction(.repeatForever(.rotateBy(x: 0, y: CGFloat.pi * 2, z: 0, duration: 10))) }
        register(.fourthWheel, fw, y: wy)

        let ew = HorologyShapes.makeWheelWithPinion(radius: 0.24, thickness: 0.045, teeth: 15, spokes: 3, rimMat: HorologyMaterials.polishedSteel, pinionRadius: 0.08, pinionTeeth: 7)
        ew.position = SCNVector3(0.46, 0, -0.60)
        if animated { ew.runAction(.repeatForever(.rotateBy(x: 0, y: -CGFloat.pi * 2, z: 0, duration: 5.5))) }
        register(.escapeWheel, ew, y: wy)

        // Bridges (Satin industrial NH finish!)
        let bBot: Float = 0.26; let bTop: Float = 0.345
        let bb = SCNNode()
        let bbS = HorologyShapes.makeCurvedBridge(length: 1.94, width: 1.38, thickness: 0.11, mat: HorologyMaterials.nickelPerlage)
        bbS.position = SCNVector3(bx + 0.10, 0, bz); bb.addChildNode(bbS)
        CaliberPrimitives.addPillar(to: bb, x: bx - 0.54, z: bz + 0.25, bottomY: plateTop - bBot, topY: 0)
        CaliberPrimitives.addPillar(to: bb, x: bx + 0.58, z: bz - 0.25, bottomY: plateTop - bBot, topY: 0)
        register(.barrelBridge, bb, y: bBot)

        let bbs1 = HorologyShapes.makeSlottedScrew(radius: 0.070, shaftLen: 0.17, mat: HorologyMaterials.polishedSteel); bbs1.position = SCNVector3(bx - 0.54, 0, bz + 0.25)
        register(.barrelBridgeScrew1, bbs1, y: bTop + 0.015)
        let bbs2 = HorologyShapes.makeSlottedScrew(radius: 0.070, shaftLen: 0.17, mat: HorologyMaterials.polishedSteel); bbs2.position = SCNVector3(bx + 0.58, 0, bz - 0.25)
        register(.barrelBridgeScrew2, bbs2, y: bTop + 0.015)

        let ratchet = HorologyShapes.makeWheelWithPinion(radius: 0.50, thickness: 0.055, teeth: 28, spokes: 0, rimMat: HorologyMaterials.polishedSteel); ratchet.position = SCNVector3(bx, 0, bz)
        register(.ratchetWheel, ratchet, y: bTop + 0.03)
        let rSc = HorologyShapes.makeSlottedScrew(radius: 0.092, shaftLen: 0.18, mat: HorologyMaterials.polishedSteel); rSc.position = SCNVector3(bx, 0, bz)
        register(.ratchetScrew, rSc, y: bTop + 0.085)

        // 7S26 omits hand-winding pinion; NH35/36/34/4R36 include full crown winding wheel
        let crownW = HorologyShapes.makeWheelWithPinion(radius: is7S26 ? 0.22 : 0.34, thickness: 0.055, teeth: is7S26 ? 14 : 20, spokes: 0, rimMat: HorologyMaterials.polishedSteel); crownW.position = SCNVector3(bx + 0.64, 0, bz - 0.42)
        register(.crownWheel, crownW, y: bTop + 0.03)
        let cSc = HorologyShapes.makeSlottedScrew(radius: 0.078, shaftLen: 0.16, mat: HorologyMaterials.polishedSteel); cSc.position = SCNVector3(bx + 0.64, 0, bz - 0.42)
        register(.crownScrew, cSc, y: bTop + 0.085)

        let click = HorologyShapes.makeCurvedBridge(length: 0.34, width: 0.13, thickness: 0.045, mat: HorologyMaterials.gunmetal); click.position = SCNVector3(bx - 0.48, 0, bz - 0.34)
        register(.clickPawl, click, y: bTop + 0.03)
        let clSc = HorologyShapes.makeSlottedScrew(radius: 0.062, shaftLen: 0.14, mat: HorologyMaterials.polishedSteel); clSc.position = SCNVector3(bx - 0.48, 0, bz - 0.34)
        register(.clickScrew, clSc, y: bTop + 0.075)

        let tb = SCNNode()
        let tbS = HorologyShapes.makeCurvedBridge(length: 1.92, width: 1.12, thickness: 0.11, mat: HorologyMaterials.nickelPerlage)
        tbS.position = SCNVector3(0.16, 0, 0.30); tbS.eulerAngles = SCNVector3(-Float.pi / 2, 0.54, 0); tb.addChildNode(tbS)
        for (px, pz) in [(-0.32, 0.58), (0.60, 0.14), (0.26, 0.70)] { CaliberPrimitives.addPillar(to: tb, x: Float(px), z: Float(pz), bottomY: plateTop - bBot, topY: 0) }
        for (jx, jz) in [(0.0, 0.0), (0.54, 0.40), (-0.08, 0.80)] {
            let j = HorologyShapes.makeJewel(radius: 0.085, rubyMat: HorologyMaterials.ruby, chatonMat: HorologyMaterials.goldWheel); j.position = SCNVector3(Float(jx), 0.08, Float(jz)); tb.addChildNode(j)
        }
        register(.trainBridge, tb, y: bBot - 0.012)

        for (id, sx, sz) in [(MovementPieceID.trainBridgeScrew1, Float(-0.32), Float(0.58)), (.trainBridgeScrew2, 0.60, 0.14), (.trainBridgeScrew3, 0.26, 0.70)] {
            let s = HorologyShapes.makeSlottedScrew(radius: 0.066, shaftLen: 0.18, mat: HorologyMaterials.polishedSteel); s.position = SCNVector3(sx, 0, sz)
            register(id, s, y: bTop + 0.015)
        }

        // Pallet Fork & Bridge
        let pf = SCNNode()
        let pfb = HorologyShapes.makeCurvedBridge(length: 0.58, width: 0.13, thickness: 0.05, mat: HorologyMaterials.polishedSteel)
        pfb.position = SCNVector3(0.66, 0, -0.28); pfb.eulerAngles = SCNVector3(-Float.pi / 2, 0.65, 0); pf.addChildNode(pfb)
        let s1 = SCNNode(geometry: SCNBox(width: 0.09, height: 0.06, length: 0.04, chamferRadius: 0.006)); s1.geometry?.materials = [HorologyMaterials.ruby]; s1.position = SCNVector3(0.48, 0.02, -0.45)
        let s2 = s1.clone(); s2.position = SCNVector3(0.64, 0.02, -0.41)
        pf.addChildNode(s1); pf.addChildNode(s2)
        register(.palletFork, pf, y: wy + 0.02)

        let pb = SCNNode()
        let pbp = HorologyShapes.makeCurvedBridge(length: 0.70, width: 0.28, thickness: 0.075, mat: HorologyMaterials.gunmetal)
        pbp.position = SCNVector3(0.66, 0, -0.28); pbp.eulerAngles = SCNVector3(-Float.pi / 2, 0.65, 0); pb.addChildNode(pbp)
        register(.palletBridge, pb, y: 0.36)
        let pbs1 = HorologyShapes.makeSlottedScrew(radius: 0.054, shaftLen: 0.16, mat: HorologyMaterials.polishedSteel); pbs1.position = SCNVector3(0.46, 0, -0.39)
        register(.palletBridgeScrew1, pbs1, y: 0.445)
        let pbs2 = HorologyShapes.makeSlottedScrew(radius: 0.054, shaftLen: 0.16, mat: HorologyMaterials.polishedSteel); pbs2.position = SCNVector3(0.86, 0, -0.17)
        register(.palletBridgeScrew2, pbs2, y: 0.445)

        // Balance + Diashock Jewel + Hacking Lever (omitted on 7S26)
        let bal = CaliberPrimitives.makeBalanceSubAssembly(x: 0.82, z: 0.18, radius: 0.58, bridgeY: 0.14, mainplateTopY: plateTop - 0.34, animated: animated)
        if !is7S26 {
            let hackArm = CaliberPrimitives.makeJumperSpring(length: 0.46, mat: HorologyMaterials.polishedSteel)
            hackArm.position = SCNVector3(0.32, 0.0, 0.36); hackArm.eulerAngles = SCNVector3(0, 0.42, 0)
            bal.addChildNode(hackArm)
        }
        register(.balanceComplete, bal, y: 0.34)
        let bcs = HorologyShapes.makeSlottedScrew(radius: 0.076, shaftLen: 0.22, mat: HorologyMaterials.polishedSteel); bcs.position = SCNVector3(0.82 + 0.54, 0, 0.18)
        register(.balanceCockScrew, bcs, y: 0.56)

        // ICONIC SEIKO / TMI MAGIC LEVER FORKED PAWL (distinct from Swiss dual-reversers!)
        let autoY: Float = 0.54
        let ab = SCNNode()
        let abS = HorologyShapes.makeCurvedBridge(length: 1.56, width: 0.68, thickness: 0.075, mat: HorologyMaterials.nickelPerlage)
        abS.position = SCNVector3(-0.24, 0, 0.08); ab.addChildNode(abS)
        // Forked Magic Lever claw engaging the ratchet-side transmission wheel!
        let magicFork = SCNNode()
        let mStem = SCNNode(geometry: SCNBox(width: 0.62, height: 0.035, length: 0.08, chamferRadius: 0.008)); mStem.geometry?.materials = [HorologyMaterials.bluedSteel]
        let mProng1 = SCNNode(geometry: SCNBox(width: 0.32, height: 0.032, length: 0.04, chamferRadius: 0.006)); mProng1.geometry?.materials = [HorologyMaterials.polishedSteel]; mProng1.position = SCNVector3(-0.40, 0, 0.08); mProng1.eulerAngles = SCNVector3(0, -0.32, 0)
        let mProng2 = mProng1.clone(); mProng2.position = SCNVector3(-0.40, 0, -0.08); mProng2.eulerAngles = SCNVector3(0, 0.32, 0)
        magicFork.addChildNode(mStem); magicFork.addChildNode(mProng1); magicFork.addChildNode(mProng2)
        magicFork.position = SCNVector3(-0.34, 0.08, -0.14); magicFork.eulerAngles = SCNVector3(0, 0.35, 0)
        ab.addChildNode(magicFork)
        CaliberPrimitives.addPillar(to: ab, x: -0.78, z: 0.08, bottomY: plateTop - autoY, topY: 0)
        CaliberPrimitives.addPillar(to: ab, x: 0.34, z: 0.08, bottomY: plateTop - autoY, topY: 0)
        register(.autoBridge, ab, y: autoY)

        let abs1 = HorologyShapes.makeSlottedScrew(radius: 0.068, shaftLen: 0.18, mat: HorologyMaterials.polishedSteel); abs1.position = SCNVector3(-0.78, 0, 0.08)
        register(.autoBridgeScrew1, abs1, y: autoY + 0.085)
        let abs2 = HorologyShapes.makeSlottedScrew(radius: 0.068, shaftLen: 0.18, mat: HorologyMaterials.polishedSteel); abs2.position = SCNVector3(0.34, 0, 0.08)
        register(.autoBridgeScrew2, abs2, y: autoY + 0.085)

        let rotor = HorologyShapes.makeRealisticRotor(outerRadius: 1.84, hubMat: HorologyMaterials.goldWheel, bladeMat: HorologyMaterials.nickelPerlage, rimMat: HorologyMaterials.gunmetal, steelMat: HorologyMaterials.polishedSteel, screwMat: HorologyMaterials.polishedSteel)
        if animated {
            let sA = SCNAction.rotateBy(x: 0, y: 1.0, z: 0, duration: 3.6); sA.timingMode = .easeInEaseOut
            let sB = SCNAction.rotateBy(x: 0, y: -1.0, z: 0, duration: 3.6); sB.timingMode = .easeInEaseOut
            rotor.runAction(.repeatForever(.sequence([sA, sB])))
        }
        register(.rotor, rotor, y: 0.72)

        let rScrew = HorologyShapes.makeSlottedScrew(radius: 0.095, shaftLen: 0.22, mat: HorologyMaterials.polishedSteel)
        register(.rotorScrew, rScrew, y: 0.805)

        return WatchmakerSceneBuilder.BuiltWatch(scene: scene, pieceNodes: pieceNodes, baseY: baseY, nodePieceMap: nodePieceMap, orderedPieces: orderedPieces)
    }
}

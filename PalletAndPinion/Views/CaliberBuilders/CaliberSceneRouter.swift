import UIKit
import SceneKit

/// Routes EVERY caliber strictly to its own dedicated mechanical 3D architectural builder,
/// and encloses every movement inside a solid Case Spacer Ring & Screw-Down Exhibition Backplate
/// so NOTHING ever appears to hang in mid-air!
enum CaliberSceneRouter {
    /// Honest disclosure of which calibers use a shared procedural family builder
    /// versus their own primary architecture layout.
    static func familyArchitectureInfo(for caliberID: String) -> (familyName: String, isSharedBase: Bool) {
        switch caliberID {
        case "valjoux-7750":
            return ("Valjoux 7750", false)
        case "sellita-sw500", "eta-2894-2", "seagull-st1901", "landeron-48", "valjoux-72":
            return ("Valjoux 7750", true)
        case "miyota-8215":
            return ("Miyota 82xx", false)
        case "miyota-8205", "miyota-8315", "vostok-2416b":
            return ("Miyota 82xx", true)
        case "miyota-9015":
            return ("Miyota 90xx", false)
        case "miyota-9039", "miyota-9075":
            return ("Miyota 90xx", true)
        case "eta-2824-sw200":
            return ("ETA 2824-2", false)
        case "eta-2836-2", "eta-2892-a2", "eta-2893-2", "pt5000", "ronda-r150", "soprod-m100", "omega-565":
            return ("ETA 2824-2", true)
        case "eta-6497-1":
            return ("Unitas 6497-1", false)
        case "eta-6498-1", "eta-7001", "seagull-st3600", "as-1130":
            return ("Unitas 6497-1", true)
        case "tmi-nh35a":
            return ("NH35A / 4R", false)
        case "tmi-nh36a", "tmi-nh34a", "seiko-7s26", "seiko-7s36", "seiko-4r36", "seiko-6r15", "seiko-6309", "orient-f6922":
            return ("NH35A / 4R", true)
        default:
            return ("Generic", true)
        }
    }

    static func build(for caliber: Caliber, animated: Bool = true) -> WatchmakerSceneBuilder.BuiltWatch {
        let base: WatchmakerSceneBuilder.BuiltWatch = {
            switch caliber.id {
            case "valjoux-7750", "sellita-sw500", "eta-2894-2", "seagull-st1901", "landeron-48", "valjoux-72":
                return Valjoux7750Builder.build(animated: animated, isThreadedSettingLever: caliber.id == "valjoux-72" || caliber.id == "landeron-48")
            case "miyota-8215", "miyota-8205", "miyota-8315", "miyota-9015", "miyota-9039", "miyota-9075", "vostok-2416b":
                return MiyotaBuilder.build(caliber: caliber, animated: animated)
            case "eta-2824-sw200", "eta-2836-2", "eta-2892-a2", "eta-2893-2", "pt5000", "ronda-r150", "soprod-m100", "omega-565":
                return ETA2824Builder.build(animated: animated)
            case "eta-6497-1", "eta-6498-1", "eta-7001", "seagull-st3600", "as-1130":
                return Unitas6497Builder.build(animated: animated)
            case "tmi-nh35a", "tmi-nh36a", "tmi-nh34a", "seiko-7s26", "seiko-7s36", "seiko-4r36", "seiko-6r15", "seiko-6309", "orient-f6922":
                return NHFamilyBuilder.build(caliber: caliber, animated: animated)
            default:
                return WatchmakerSceneBuilder.build(for: caliber, animated: animated)
            }
        }()

        var pieceNodes = base.pieceNodes
        var baseY = base.baseY
        var nodePieceMap = base.nodePieceMap
        var orderedPieces = base.orderedPieces

        // Never leave a phantom automatic rotor/autoBridge on manual-wind chronographs (e.g. Valjoux 72, ST1901, Landeron 48)
        if !caliber.layer3D.hasRotor {
            for rPiece in [MovementPieceID.rotor, .rotorScrew, .autoBridge, .autoBridgeScrew1, .autoBridgeScrew2] {
                if let rn = pieceNodes.removeValue(forKey: rPiece) {
                    rn.removeFromParentNode()
                }
                baseY.removeValue(forKey: rPiece)
                orderedPieces.removeAll { $0 == rPiece }
            }
        }

        let rf = caliber.layer3D.radiusScale
        let caseR = CGFloat(2.18 * rf)
        let is6497 = (caliber.id == "eta-6497-1" || caliber.id == "eta-6498-1" || caliber.id == "eta-7001" || caliber.id == "seagull-st3600" || caliber.id == "as-1130")
        let is7750 = (caliber.id == "valjoux-7750" || caliber.id == "sellita-sw500" || caliber.id == "eta-2894-2" || caliber.id == "seagull-st1901" || caliber.id == "landeron-48" || caliber.id == "valjoux-72")
        let is9015 = (caliber.id == "miyota-9015" || caliber.id == "miyota-9039" || caliber.id == "eta-2892-a2" || caliber.id == "eta-2893-2" || caliber.id == "soprod-m100")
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

        // 4 sculpted wristwatch case lugs (makes it unmistakably a watch body on open!)
        for (lx, lz) in [(-0.88, -1.0), (0.88, -1.0), (-0.88, 1.0), (0.88, 1.0)] {
            let lug = SCNNode(geometry: SCNBox(width: 0.36, height: midH * 0.72, length: 0.78, chamferRadius: 0.09))
            lug.geometry?.materials = [HorologyMaterials.polishedSteel]
            lug.position = SCNVector3(Float(lx) * rf, -0.02, Float(lz) * Float(caseR + 0.16))
            ringNode.addChildNode(lug)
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

            // Pusher internal micro-springs & retaining C-clips (7750)
            let pSprings = SCNNode()
            for angleDeg in [32.0, -32.0] {
                let rad = Float(angleDeg * Double.pi / 180.0)
                let clip = CaliberPrimitives.makeCClip(radius: 0.11, thickness: 0.025, mat: HorologyMaterials.bluedSteel)
                let dist = Float(caseR - 0.02)
                clip.position = SCNVector3(cos(rad) * dist, 0.04, sin(rad) * dist)
                pSprings.addChildNode(clip)
            }
            base.scene.rootNode.addChildNode(pSprings)
            pieceNodes[.pusherSpringsAndClips] = pSprings
            baseY[.pusherSpringsAndClips] = 0.0
            orderedPieces.append(.pusherSpringsAndClips)
            tag(pSprings, .pusherSpringsAndClips)

            // 5x Chronograph lever step-shoulder screws (7750)
            let shScrews = SCNNode()
            for (sx, sz) in [(-0.78, 0.44), (-0.46, 0.52), (0.0, 0.0), (0.32, 0.42), (-0.28, -0.44)] {
                let s = HorologyShapes.makeSlottedScrew(radius: 0.056, shaftLen: 0.12, mat: HorologyMaterials.bluedSteel)
                s.position = SCNVector3(Float(sx), 0, Float(sz))
                shScrews.addChildNode(s)
            }
            // Seat cleanly on autoBridge (0.78) when automatic, or directly on train/barrel bridge (0.375) when manual-wind!
            let shY: Float = caliber.layer3D.hasRotor ? 0.78 : 0.375
            shScrews.position.y = shY
            base.scene.rootNode.addChildNode(shScrews)
            pieceNodes[.chronoShoulderScrews] = shScrews
            baseY[.chronoShoulderScrews] = shY
            orderedPieces.append(.chronoShoulderScrews)
            tag(shScrews, .chronoShoulderScrews)

            // Chronograph brake lever & minute recording jumper (7750)
            let brY: Float = caliber.layer3D.hasRotor ? 0.74 : 0.365
            let brake = CaliberPrimitives.makeJumperSpring(length: 0.58, mat: HorologyMaterials.bluedSteel)
            brake.position = SCNVector3(0.18, brY, -0.32)
            base.scene.rootNode.addChildNode(brake)
            pieceNodes[.chronoBrakeAndJumper] = brake
            baseY[.chronoBrakeAndJumper] = brY
            orderedPieces.append(.chronoBrakeAndJumper)
            tag(brake, .chronoBrakeAndJumper)
        }

        // UNIVERSAL MICRO-PARTS FOR 100% COVERAGE ACROSS ALL 10 CALIBER ARCHITECTURES:
        // 1) Dial Foot Securing Screws (×2)
        let dfNode = SCNNode()
        for a in [1.2, 4.35] {
            let ds = HorologyShapes.makeSlottedScrew(radius: 0.048, shaftLen: 0.09, mat: HorologyMaterials.polishedSteel)
            ds.position = SCNVector3(Float(cos(a)) * Float(1.78 * rf), 0, Float(sin(a)) * Float(1.78 * rf))
            dfNode.addChildNode(ds)
        }
        let dfY = dialY + 0.06
        dfNode.position.y = dfY
        base.scene.rootNode.addChildNode(dfNode)
        pieceNodes[.dialFootScrews] = dfNode
        baseY[.dialFootScrews] = dfY
        orderedPieces.append(.dialFootScrews)
        tag(dfNode, .dialFootScrews)

        // 2) Dial Washer (curved brass foil hour-wheel spring)
        let dWasher = SCNNode(geometry: SCNTube(innerRadius: 0.14, outerRadius: 0.34, height: 0.015))
        dWasher.geometry?.materials = [HorologyMaterials.goldWheel]
        let dwY = dialY + 0.04
        dWasher.position.y = dwY
        base.scene.rootNode.addChildNode(dWasher)
        pieceNodes[.dialWasher] = dWasher
        baseY[.dialWasher] = dwY
        orderedPieces.append(.dialWasher)
        tag(dWasher, .dialWasher)

        // 3) Cannon Pinion & Minute Wheel Stack
        let cpNode = HorologyShapes.makeWheelWithPinion(radius: 0.28, thickness: 0.045, teeth: 20, spokes: 0, rimMat: HorologyMaterials.polishedSteel, pinionRadius: 0.14, pinionTeeth: 10)
        let cpY = dialY + 0.08
        cpNode.position.y = cpY
        base.scene.rootNode.addChildNode(cpNode)
        pieceNodes[.cannonPinionAndMinute] = cpNode
        baseY[.cannonPinionAndMinute] = cpY
        orderedPieces.append(.cannonPinionAndMinute)
        tag(cpNode, .cannonPinionAndMinute)

        // 4) Date Cover Plate + 3× Micro Screws (calibers with calendar)
        if caliber.layer3D.hasCalendar {
            let dcPlate = SCNNode(geometry: SCNTube(innerRadius: 1.38 * CGFloat(rf), outerRadius: 1.82 * CGFloat(rf), height: 0.02))
            dcPlate.geometry?.materials = [HorologyMaterials.polishedSteel]
            let dcY = dialY + 0.10
            dcPlate.position.y = dcY
            base.scene.rootNode.addChildNode(dcPlate)
            pieceNodes[.dateCoverPlate] = dcPlate
            baseY[.dateCoverPlate] = dcY
            orderedPieces.append(.dateCoverPlate)
            tag(dcPlate, .dateCoverPlate)

            let dcScrews = SCNNode()
            for a in [0.4, 2.5, 4.6] {
                let ms = HorologyShapes.makeSlottedScrew(radius: 0.044, shaftLen: 0.08, mat: HorologyMaterials.polishedSteel)
                ms.position = SCNVector3(Float(cos(a)) * Float(1.58 * rf), 0, Float(sin(a)) * Float(1.58 * rf))
                dcScrews.addChildNode(ms)
            }
            dcScrews.position.y = dcY - 0.015
            base.scene.rootNode.addChildNode(dcScrews)
            pieceNodes[.dateCoverScrews] = dcScrews
            baseY[.dateCoverScrews] = dcY - 0.015
            orderedPieces.append(.dateCoverScrews)
            tag(dcScrews, .dateCoverScrews)
        }

        // 5) Day Wheel Retaining C-Clip (day-date calibers)
        if caliber.layer3D.hasDayWheel {
            let dcClip = CaliberPrimitives.makeCClip(radius: 0.24, thickness: 0.028, mat: HorologyMaterials.polishedSteel)
            let dcClipY = dialY + 0.07
            dcClip.position.y = dcClipY
            base.scene.rootNode.addChildNode(dcClip)
            pieceNodes[.dayWheelCClip] = dcClip
            baseY[.dayWheelCClip] = dcClipY
            orderedPieces.append(.dayWheelCClip)
            tag(dcClip, .dayWheelCClip)
        }

        // 6) Yoke & Tension Yoke Spring (all calibers)
        let yNode = CaliberPrimitives.makeYokeAndSpring(x: 0.96 * rf, z: -0.24 * rf)
        let yY = dialY + 0.12
        yNode.position.y = yY
        base.scene.rootNode.addChildNode(yNode)
        pieceNodes[.yokeAndYokeSpring] = yNode
        baseY[.yokeAndYokeSpring] = yY
        orderedPieces.append(.yokeAndYokeSpring)
        tag(yNode, .yokeAndYokeSpring)

        // 7) Shock Absorber Lyre Spring (Hinge) + Flat Cap Jewel Endstone (all calibers!)
        let bx: Float = is6497 ? 0.94 : (is7750 ? 0.86 : 0.82)
        let bz: Float = is6497 ? 0.20 : 0.18
        let shockY: Float = is7750 ? 0.62 : (is6497 ? 0.60 : 0.56)

        let lyre = SCNNode(geometry: SCNTorus(ringRadius: 0.12, pipeRadius: 0.016))
        lyre.geometry?.materials = [HorologyMaterials.polishedSteel]
        lyre.position = SCNVector3(bx, shockY, bz)
        base.scene.rootNode.addChildNode(lyre)
        pieceNodes[.shockLyreSpring] = lyre
        baseY[.shockLyreSpring] = shockY
        orderedPieces.append(.shockLyreSpring)
        tag(lyre, .shockLyreSpring)

        let endstone = HorologyShapes.makeJewel(radius: 0.105, rubyMat: HorologyMaterials.ruby, chatonMat: HorologyMaterials.goldWheel)
        endstone.position = SCNVector3(bx, shockY - 0.025, bz)
        base.scene.rootNode.addChildNode(endstone)
        pieceNodes[.capJewelEndstone] = endstone
        baseY[.capJewelEndstone] = shockY - 0.025
        orderedPieces.append(.capJewelEndstone)
        tag(endstone, .capJewelEndstone)

        // 8) Click Return Spring (all calibers!)
        let cSpring = CaliberPrimitives.makeJumperSpring(length: 0.34, mat: HorologyMaterials.bluedSteel)
        let barX: Float = is6497 ? -0.96 : (is7750 ? -0.84 : -0.78)
        let barZ: Float = is6497 ? -0.46 : -0.44
        cSpring.position = SCNVector3(barX - 0.42, 0.40, barZ - 0.28)
        base.scene.rootNode.addChildNode(cSpring)
        pieceNodes[.clickReturnSpring] = cSpring
        baseY[.clickReturnSpring] = 0.40
        orderedPieces.append(.clickReturnSpring)
        tag(cSpring, .clickReturnSpring)

        // 9) Coiled Steel Mainspring Ribbon + Barrel Arbor (thick, unmistakable 3D coils clearly visible when barrel lifts or explodes!)
        let msNode = SCNNode()
        for k in 0..<6 {
            let innerR = CGFloat(0.14 + Float(k) * 0.068)
            let coil = SCNNode(geometry: SCNTube(innerRadius: innerR, outerRadius: innerR + 0.028, height: 0.115))
            coil.geometry?.materials = [HorologyMaterials.bluedSteel]
            msNode.addChildNode(coil)
        }
        // Central steel barrel arbor shaft
        let arbor = SCNNode(geometry: SCNCylinder(radius: 0.095, height: 0.16))
        arbor.geometry?.materials = [HorologyMaterials.polishedSteel]
        msNode.addChildNode(arbor)
        // Outer barrel lid rim ring (shows clearly separate from the copper drum!)
        let lidRim = SCNNode(geometry: SCNTorus(ringRadius: 0.56, pipeRadius: 0.018))
        lidRim.geometry?.materials = [HorologyMaterials.polishedSteel]
        lidRim.position.y = 0.055
        msNode.addChildNode(lidRim)

        msNode.position = SCNVector3(barX, 0.26, barZ)
        base.scene.rootNode.addChildNode(msNode)
        pieceNodes[.barrelLidAndMainspring] = msNode
        baseY[.barrelLidAndMainspring] = 0.26
        orderedPieces.append(.barrelLidAndMainspring)
        tag(msNode, .barrelLidAndMainspring)

        // Apply REAL physical height-to-diameter aspect ratio so EVERY movement looks accurately slim!
        // Reference ratios: 6497 (4.5/36.6=0.123), 9015 (3.9/26=0.150), 2824 (4.6/25.6=0.180),
        // 7S26 (4.9/27.4=0.179), NH3x/4R36 (5.32/27.4=0.194), 8215 (5.67/26=0.218), 7750 (7.9/30=0.263).
        let slimYScale: Float = {
            switch caliber.id {
            case "eta-7001": return 0.50 // 2.50/23.30 ultra-thin manual dress
            case "eta-6497-1", "eta-6498-1", "seagull-st3600": return 0.54
            case "as-1130", "eta-2892-a2", "soprod-m100": return 0.56 // 3.60–3.80 slim
            case "eta-2893-2": return 0.61 // 4.10/25.60 = 0.160
            case "ronda-r150": return 0.63 // 4.40/25.60 = 0.172
            case "miyota-9015", "miyota-9039": return 0.78 // MiyotaBuilder already applies tMul=0.72 -> net 0.56
            case "miyota-9075": return 0.84 // 4.92/26.00 = 0.189 flyer GMT
            case "seiko-7s26", "seiko-7s36": return 0.64  // 4.90/27.4 = 0.179
            case "eta-2824-sw200", "pt5000": return 0.65 // 4.60/25.6 = 0.180
            case "omega-565": return 0.67 // 5.05/27.90 vintage auto
            case "eta-2836-2", "seiko-6309": return 0.68 // 5.05–5.20
            case "tmi-nh35a", "tmi-nh36a", "tmi-nh34a", "seiko-4r36", "seiko-6r15", "orient-f6922": return 0.69
            case "miyota-8215", "miyota-8205", "miyota-8315": return 0.72 // MiyotaBuilder already applies tMul=1.05 -> net 0.756
            case "vostok-2416b": return 0.86 // 6.30/24.00 auto date
            case "seagull-st1901", "landeron-48": return 0.78 // 6.20–6.25 manual chrono
            case "eta-2894-2": return 0.76 // 6.10/28.00 modular chrono
            case "valjoux-72": return 0.81 // 6.90/29.50 column-wheel 3-register chrono
            case "valjoux-7750", "sellita-sw500": return 0.82
            default: return 0.68
            }
        }()
        for (id, node) in pieceNodes {
            // Scale vertical positions and main structural chassis thickness proportionally to real H/D ratio.
            let origY = baseY[id] ?? node.position.y
            let scaledY = origY * slimYScale
            node.position.y = scaledY
            baseY[id] = scaledY
            if id == .movementHolderRing || id == .mainplate {
                node.scale = SCNVector3(1.0, slimYScale, 1.0)
            } else if id == .autoBridge || id == .trainBridge || id == .barrelBridge || id == .palletBridge || id == .balanceComplete {
                let bridgeScaleY = min(1.0, slimYScale + 0.14)
                node.scale = SCNVector3(1.0, bridgeScaleY, 1.0)
            }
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

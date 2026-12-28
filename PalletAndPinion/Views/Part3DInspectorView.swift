import SwiftUI
import SceneKit
import UIKit

/// Renders ANY single part, screw, clip, spring, jewel, hand, or plate in crisp, rotatable 3D studio lighting.
/// Uses 35+ distinct horological silhouettes so catalog items stop falling through to a generic bridge shape!
struct IndividualPart3DView: UIViewRepresentable {
    let part: PartItem
    var interactive: Bool = true

    func makeUIView(context: Context) -> SCNView {
        let v = SCNView()
        v.backgroundColor = UIColor(red: 0.075, green: 0.084, blue: 0.100, alpha: 1.0)
        v.antialiasingMode = .multisampling4X
        v.autoenablesDefaultLighting = false
        v.allowsCameraControl = interactive
        v.defaultCameraController.interactionMode = .orbitTurntable
        v.defaultCameraController.inertiaEnabled = true
        v.scene = buildPartScene(for: part)
        return v
    }

    func updateUIView(_ uiView: SCNView, context: Context) {
        if uiView.scene?.rootNode.name != part.id {
            uiView.scene = buildPartScene(for: part)
        }
    }

    private func buildPartScene(for part: PartItem) -> SCNScene {
        let scene = SCNScene()
        scene.rootNode.name = part.id
        addHorologyStudioLights(to: scene)

        let cam = SCNNode()
        cam.camera = SCNCamera()
        cam.camera?.fieldOfView = 34
        cam.position = SCNVector3(0, 1.8, 3.2)
        cam.look(at: SCNVector3(0, 0, 0))
        scene.rootNode.addChildNode(cam)

        let node = makeMesh(for: part)
        if !interactive {
            node.runAction(.repeatForever(.rotateBy(x: 0, y: CGFloat.pi * 2, z: 0, duration: 10)))
        }
        scene.rootNode.addChildNode(node)
        return scene
    }

    private func makeMesh(for part: PartItem) -> SCNNode {
        let n = part.name.lowercased()

        // 1. SCREWS (distinguish eccentric, shoulder, blued, and standard steel!)
        if n.contains("screw") && !n.contains("clamp") && !n.contains("pusher") && !n.contains("spacer") {
            let isBlued = n.contains("balance") || n.contains("pallet") || n.contains("ratchet") || n.contains("crown") || n.contains("train") || n.contains("rotor") || n.contains("auto") || n.contains("barrel")
            let mat = isBlued ? HorologyMaterials.bluedSteel : HorologyMaterials.polishedSteel
            let s = HorologyShapes.makeSlottedScrew(radius: 0.46, shaftLen: n.contains("shoulder") ? 1.25 : 0.98, mat: mat)
            if n.contains("shoulder") {
                let collar = SCNNode(geometry: SCNCylinder(radius: 0.30, height: 0.24))
                collar.geometry?.materials = [mat]
                collar.position = SCNVector3(0, -0.18, 0)
                s.addChildNode(collar)
            }
            if n.contains("eccentric") {
                let cam = SCNNode(geometry: SCNCylinder(radius: 0.26, height: 0.14))
                cam.geometry?.materials = [HorologyMaterials.goldWheel]
                cam.position = SCNVector3(0.14, 0.08, 0)
                s.addChildNode(cam)
            }
            s.eulerAngles = SCNVector3(0.35, 0.2, 0.2)
            s.position = SCNVector3(0, 0.32, 0)
            return s
        }

        // 2. INDIVIDUAL HANDS (Hour, Minute, Seconds, GMT, Subdial, or Full Stack)
        if n.contains("hands") {
            let g = SCNNode()
            let hr = SCNNode(geometry: SCNBox(width: 0.12, height: 0.03, length: 0.78, chamferRadius: 0.01)); hr.geometry?.materials = [HorologyMaterials.goldWheel]; hr.position = SCNVector3(0, 0.03, -0.28)
            let mn = SCNNode(geometry: SCNBox(width: 0.08, height: 0.026, length: 1.18, chamferRadius: 0.01)); mn.geometry?.materials = [HorologyMaterials.polishedSteel]; mn.position = SCNVector3(0.24, 0.06, 0.14); mn.eulerAngles = SCNVector3(0, 0.8, 0)
            let sc = SCNNode(geometry: SCNBox(width: 0.04, height: 0.02, length: 1.28, chamferRadius: 0.006)); sc.geometry?.materials = [HorologyMaterials.ruby]; sc.position = SCNVector3(-0.20, 0.09, -0.10); sc.eulerAngles = SCNVector3(0, -0.9, 0)
            g.addChildNode(hr); g.addChildNode(mn); g.addChildNode(sc)
            return g
        }
        if n.contains("gmt hand") || n.contains("24-hour hand") || n.contains("24h hand") {
            return makeSingleHand(length: 1.48, width: 0.065, pipeR: 0.12, mat: HorologyMaterials.ruby, hasArrow: true)
        }
        if n.contains("hour hand") {
            return makeSingleHand(length: 0.92, width: 0.125, pipeR: 0.11, mat: HorologyMaterials.goldWheel, hasArrow: false)
        }
        if n.contains("minute hand") {
            return makeSingleHand(length: 1.42, width: 0.082, pipeR: 0.08, mat: HorologyMaterials.polishedSteel, hasArrow: false)
        }
        if n.contains("subdial hand") || n.contains("small seconds hand") || n.contains("counter hand") || n.contains("register hand") {
            return makeSingleHand(length: 0.68, width: 0.05, pipeR: 0.055, mat: HorologyMaterials.bluedSteel, hasArrow: false)
        }
        if n.contains("seconds hand") || n.contains("sweep hand") || n.contains("chronograph seconds") {
            let h = makeSingleHand(length: 1.56, width: 0.032, pipeR: 0.05, mat: HorologyMaterials.ruby, hasArrow: false)
            let lollipop = SCNNode(geometry: SCNTorus(ringRadius: 0.08, pipeRadius: 0.015))
            lollipop.geometry?.materials = [HorologyMaterials.ruby]
            lollipop.position = SCNVector3(0, 0.02, -0.52)
            h.addChildNode(lollipop)
            return h
        }

        // 3. CASE / EXTERIOR / DIAL / CRYSTAL
        if n.contains("caseback") {
            let rim = SCNNode(geometry: SCNTube(innerRadius: 0.78, outerRadius: 1.05, height: 0.14))
            rim.geometry?.materials = [HorologyMaterials.gunmetal]
            for i in 0..<6 {
                let a = (Float(i) / 6.0) * Float.pi * 2
                let notch = SCNNode(geometry: SCNBox(width: 0.12, height: 0.16, length: 0.07, chamferRadius: 0.01))
                notch.geometry?.materials = [HorologyMaterials.polishedSteel]
                notch.position = SCNVector3(cos(a) * 0.90, 0, sin(a) * 0.90)
                notch.eulerAngles = SCNVector3(0, -a, 0)
                rim.addChildNode(notch)
            }
            return rim
        }
        if n.contains("case middle") || n.contains("case body") {
            let g = SCNNode()
            let wall = SCNNode(geometry: SCNTube(innerRadius: 0.86, outerRadius: 1.05, height: 0.42))
            wall.geometry?.materials = [HorologyMaterials.polishedSteel]
            g.addChildNode(wall)
            for (lx, lz) in [(-0.44, -0.98), (0.44, -0.98), (-0.44, 0.98), (0.44, 0.98)] {
                let lug = SCNNode(geometry: SCNBox(width: 0.18, height: 0.30, length: 0.36, chamferRadius: 0.05))
                lug.geometry?.materials = [HorologyMaterials.polishedSteel]
                lug.position = SCNVector3(Float(lx), 0, Float(lz))
                g.addChildNode(lug)
            }
            return g
        }
        if n.contains("dial washer") || n.contains("foil washer") || n.contains("friction washer") {
            let g = SCNNode()
            let ring = SCNNode(geometry: SCNTube(innerRadius: 0.34, outerRadius: 0.72, height: 0.018))
            ring.geometry?.materials = [HorologyMaterials.goldWheel]
            ring.eulerAngles = SCNVector3(0.18, 0, 0.08)
            g.addChildNode(ring)
            return g
        }
        if n.contains("dial clamp") || n.contains("casing clamp") || n.contains("case clamp") {
            let g = SCNNode()
            let tab = SCNNode(geometry: SCNBox(width: 0.92, height: 0.08, length: 0.34, chamferRadius: 0.02))
            tab.geometry?.materials = [HorologyMaterials.polishedSteel]
            g.addChildNode(tab)
            let hook = SCNNode(geometry: SCNBox(width: 0.22, height: 0.16, length: 0.34, chamferRadius: 0.015))
            hook.geometry?.materials = [HorologyMaterials.polishedSteel]
            hook.position = SCNVector3(0.38, -0.06, 0)
            g.addChildNode(hook)
            return g
        }
        if n.contains("dial foot") || n.contains("dial feet") || n.contains("steady pin") || n.contains("locating pin") {
            let g = SCNNode()
            for xOff in [-0.26, 0.26] {
                let pin = SCNNode(geometry: SCNCylinder(radius: 0.08, height: 0.85))
                pin.geometry?.materials = [HorologyMaterials.polishedSteel]
                pin.position = SCNVector3(Float(xOff), 0, 0)
                g.addChildNode(pin)
            }
            return g
        }
        if n.contains("spacer") || n.contains("holder ring") {
            let ring = SCNNode(geometry: SCNTube(innerRadius: 0.86, outerRadius: 1.06, height: 0.42))
            ring.geometry?.materials = [HorologyMaterials.gunmetal]
            return ring
        }
        if n.contains("crystal") {
            let c = SCNNode(geometry: SCNCylinder(radius: 1.0, height: 0.06))
            let mat = SCNMaterial()
            mat.lightingModel = .physicallyBased
            mat.diffuse.contents = UIColor(red: 0.78, green: 0.88, blue: 0.98, alpha: 0.32)
            mat.roughness.contents = 0.04
            c.geometry?.materials = [mat]
            return c
        }
        if n.contains("dial guard") || n.contains("maintaining plate") || n.contains("date cover") || n.contains("date retaining") {
            let ring = SCNNode(geometry: SCNTube(innerRadius: 0.76, outerRadius: 1.08, height: 0.045))
            ring.geometry?.materials = [HorologyMaterials.polishedSteel]
            return ring
        }
        if n.contains("dial face") || n.contains("watch dial") || n.contains("chronograph dial") || n == "dial" || n.hasPrefix("dial ") {
            let d = SCNNode(geometry: SCNTube(innerRadius: 0.08, outerRadius: 1.06, height: 0.04))
            let mat = SCNMaterial()
            mat.lightingModel = .physicallyBased
            mat.diffuse.contents = HorologyTextures.watchDialTexture(isChrono: false, isSmallSeconds: false, hasDate: true)
            mat.metalness.contents = 0.25
            mat.roughness.contents = 0.42
            d.geometry?.materials = [mat]
            return d
        }
        if n.contains("gasket") || n.contains("o-ring") {
            let o = SCNNode(geometry: SCNTorus(ringRadius: 0.94, pipeRadius: 0.045))
            o.geometry?.materials = [HorologyMaterials.gunmetal]
            return o
        }
        if n.contains("pusher") {
            let g = SCNNode()
            for xOff in [-0.45, 0.45] {
                let p = SCNNode()
                let tube = SCNNode(geometry: SCNCylinder(radius: 0.16, height: 0.85))
                tube.geometry?.materials = [HorologyMaterials.gunmetal]
                p.addChildNode(tube)
                let cap = SCNNode(geometry: SCNCylinder(radius: 0.24, height: 0.22))
                cap.geometry?.materials = [HorologyMaterials.polishedSteel]
                cap.position = SCNVector3(0, 0.46, 0)
                p.addChildNode(cap)
                let clip = CaliberPrimitives.makeCClip(radius: 0.20, thickness: 0.04, mat: HorologyMaterials.bluedSteel)
                clip.position = SCNVector3(0, -0.34, 0)
                p.addChildNode(clip)
                p.position = SCNVector3(Float(xOff), 0, 0)
                g.addChildNode(p)
            }
            return g
        }
        if n.contains("c-clip") || n.contains("snap ring") || n.contains("retaining clip") || n.contains("clip") {
            return CaliberPrimitives.makeCClip(radius: 0.72, thickness: 0.06, mat: HorologyMaterials.polishedSteel)
        }
        if n.contains("crown") && !n.contains("wheel") {
            return HorologyShapes.makeFlutedCrown(radius: 0.62, height: 0.46, mat: HorologyMaterials.polishedSteel)
        }

        // 4. AUTOMATIC ROTOR
        if n.contains("rotor") && !n.contains("bridge") && !n.contains("bearing") {
            let r = HorologyShapes.makeRealisticRotor(
                outerRadius: 1.18,
                hubMat: HorologyMaterials.goldWheel,
                bladeMat: HorologyMaterials.rhodiumGeneva,
                rimMat: HorologyMaterials.gunmetal,
                steelMat: HorologyMaterials.polishedSteel,
                screwMat: HorologyMaterials.bluedSteel
            )
            r.eulerAngles = SCNVector3(0.25, 0, 0)
            return r
        }
        if n.contains("ball bearing") || n.contains("rotor bearing") {
            let g = SCNNode()
            let outer = SCNNode(geometry: SCNTube(innerRadius: 0.56, outerRadius: 0.74, height: 0.16))
            outer.geometry?.materials = [HorologyMaterials.polishedSteel]
            g.addChildNode(outer)
            for i in 0..<7 {
                let a = (Float(i) / 7.0) * Float.pi * 2
                let ball = SCNNode(geometry: SCNSphere(radius: 0.10))
                ball.geometry?.materials = [HorologyMaterials.polishedSteel]
                ball.position = SCNVector3(cos(a) * 0.46, 0, sin(a) * 0.46)
                g.addChildNode(ball)
            }
            let inner = SCNNode(geometry: SCNTube(innerRadius: 0.20, outerRadius: 0.36, height: 0.18))
            inner.geometry?.materials = [HorologyMaterials.goldWheel]
            g.addChildNode(inner)
            return g
        }

        // 5. SHOCK ABSORBERS, JEWELS & REGULATING ORGAN (ALL SEPARATED!)
        if n.contains("parashock") {
            let g = SCNNode()
            let ring = SCNNode(geometry: SCNTorus(ringRadius: 0.68, pipeRadius: 0.045))
            ring.geometry?.materials = [HorologyMaterials.polishedSteel]
            g.addChildNode(ring)
            for i in 0..<3 {
                let a = (Float(i) / 3.0) * Float.pi * 2
                let arm = SCNNode(geometry: SCNBox(width: 0.36, height: 0.04, length: 0.05, chamferRadius: 0.01))
                arm.geometry?.materials = [HorologyMaterials.polishedSteel]
                arm.position = SCNVector3(cos(a) * 0.52, 0, sin(a) * 0.52)
                arm.eulerAngles = SCNVector3(0, -a, 0)
                g.addChildNode(arm)
            }
            return g
        }
        if n.contains("lyre") || n.contains("incabloc spring") || n.contains("diashock spring") {
            let g = SCNNode()
            let base = SCNNode(geometry: SCNTorus(ringRadius: 0.62, pipeRadius: 0.045))
            base.geometry?.materials = [HorologyMaterials.polishedSteel]
            g.addChildNode(base)
            for side in [-1.0, 1.0] {
                let leg = SCNNode(geometry: SCNBox(width: 0.08, height: 0.05, length: 0.52, chamferRadius: 0.015))
                leg.geometry?.materials = [HorologyMaterials.goldWheel]
                leg.position = SCNVector3(Float(side) * 0.22, 0.02, 0.44)
                leg.eulerAngles = SCNVector3(0, Float(side) * 0.28, 0)
                g.addChildNode(leg)
            }
            return g
        }
        if n.contains("cap jewel") || n.contains("endstone") {
            let disc = SCNNode(geometry: SCNCylinder(radius: 0.58, height: 0.14))
            disc.geometry?.materials = [HorologyMaterials.ruby]
            return disc
        }
        if n.contains("chaton") || n.contains("shock setting") || n.contains("diashock frame") || n.contains("shock absorber setting block") || n.contains("shock block") {
            let cup = SCNNode(geometry: SCNTube(innerRadius: 0.24, outerRadius: 0.64, height: 0.22))
            cup.geometry?.materials = [HorologyMaterials.goldWheel]
            return cup
        }
        if n.contains("jewel") || n.contains("end-stone") || n.contains("impulse pin") {
            return HorologyShapes.makeJewel(radius: 0.58, rubyMat: HorologyMaterials.ruby, chatonMat: HorologyMaterials.goldWheel)
        }
        if n.contains("hairspring") {
            let hs = HorologyShapes.makeSpiralHairspring(turns: 5.0, startR: 0.14, endR: 1.05, mat: HorologyMaterials.bluedSteel)
            hs.eulerAngles = SCNVector3(0.35, 0, 0)
            return hs
        }
        if n.contains("balance staff") || n.contains("barrel arbor") {
            let g = SCNNode()
            let shaft = SCNNode(geometry: SCNCylinder(radius: 0.10, height: 1.65))
            shaft.geometry?.materials = [HorologyMaterials.polishedSteel]
            let shoulder = SCNNode(geometry: SCNCylinder(radius: 0.24, height: 0.28))
            shoulder.geometry?.materials = [HorologyMaterials.polishedSteel]
            g.addChildNode(shaft); g.addChildNode(shoulder)
            return g
        }
        if n.contains("collet") || n.contains("roller") {
            let c = SCNNode(geometry: SCNTube(innerRadius: 0.22, outerRadius: 0.52, height: 0.18))
            c.geometry?.materials = [HorologyMaterials.goldWheel]
            return c
        }
        if n.contains("regulator") || n.contains("stud") || n.contains("etachron") {
            let g = SCNNode()
            let ring = SCNNode(geometry: SCNTube(innerRadius: 0.36, outerRadius: 0.54, height: 0.12))
            ring.geometry?.materials = [HorologyMaterials.polishedSteel]
            let pointer = SCNNode(geometry: SCNBox(width: 0.96, height: 0.08, length: 0.14, chamferRadius: 0.02))
            pointer.geometry?.materials = [HorologyMaterials.polishedSteel]
            pointer.position = SCNVector3(0.76, 0, 0)
            g.addChildNode(ring); g.addChildNode(pointer)
            return g
        }
        if n.contains("balance wheel") {
            let g = SCNNode()
            let rim = SCNNode(geometry: SCNTorus(ringRadius: 0.92, pipeRadius: 0.08))
            rim.geometry?.materials = [HorologyMaterials.goldWheel]
            g.addChildNode(rim)
            for i in 0..<3 {
                let sp = SCNNode(geometry: SCNBox(width: 1.78, height: 0.05, length: 0.08, chamferRadius: 0.01))
                sp.geometry?.materials = [HorologyMaterials.goldWheel]
                sp.eulerAngles = SCNVector3(0, Float(i) * Float.pi / 3, 0)
                g.addChildNode(sp)
            }
            return g
        }

        // 6. ESCAPEMENT
        if n.contains("pallet stone") || n.contains("ruby stone") {
            let g = SCNNode()
            for xOff in [-0.34, 0.34] {
                let s = SCNNode(geometry: SCNBox(width: 0.22, height: 0.20, length: 0.62, chamferRadius: 0.02))
                s.geometry?.materials = [HorologyMaterials.ruby]
                s.position = SCNVector3(Float(xOff), 0, 0)
                s.eulerAngles = SCNVector3(0, Float(xOff) * 0.6, 0)
                g.addChildNode(s)
            }
            return g
        }
        if n.contains("pallet fork") || n.contains("guard pin") || n.contains("safety dart") {
            let g = SCNNode()
            let body = HorologyShapes.makeCurvedBridge(length: 1.6, width: 0.30, thickness: 0.12, mat: HorologyMaterials.polishedSteel)
            g.addChildNode(body)
            let s1 = SCNNode(geometry: SCNBox(width: 0.24, height: 0.16, length: 0.13, chamferRadius: 0.02))
            s1.geometry?.materials = [HorologyMaterials.ruby]
            s1.position = SCNVector3(-0.62, 0.05, 0.22)
            let s2 = s1.clone()
            s2.position = SCNVector3(-0.62, 0.05, -0.22)
            g.addChildNode(s1); g.addChildNode(s2)
            return g
        }

        // 7. STEM, BARREL & MAINSPRING
        if n.contains("stem") {
            let g = SCNNode()
            let shaft = SCNNode(geometry: SCNCylinder(radius: 0.09, height: 1.9))
            shaft.geometry?.materials = [HorologyMaterials.polishedSteel]
            shaft.eulerAngles = SCNVector3(0, 0, Float.pi / 2)
            g.addChildNode(shaft)
            let sq = SCNNode(geometry: SCNBox(width: 0.52, height: 0.16, length: 0.16, chamferRadius: 0.01))
            sq.geometry?.materials = [HorologyMaterials.gunmetal]
            sq.position = SCNVector3(-0.35, 0, 0)
            g.addChildNode(sq)
            let crown = HorologyShapes.makeFlutedCrown(radius: 0.34, height: 0.30, mat: HorologyMaterials.goldWheel)
            crown.position = SCNVector3(1.02, 0, 0)
            g.addChildNode(crown)
            return g
        }
        if n.contains("mainspring") && !n.contains("barrel") {
            let ms = HorologyShapes.makeSpiralHairspring(turns: 5.5, startR: 0.22, endR: 1.02, mat: HorologyMaterials.bluedSteel)
            ms.eulerAngles = SCNVector3(0.32, 0, 0)
            return ms
        }
        if n.contains("barrel lid") || n.contains("barrel cover") {
            let lid = SCNNode(geometry: SCNTube(innerRadius: 0.16, outerRadius: 0.94, height: 0.06))
            lid.geometry?.materials = [HorologyMaterials.polishedSteel]
            return lid
        }
        if n.contains("barrel") && !n.contains("bridge") {
            let g = SCNNode()
            let drum = SCNNode(geometry: SCNCylinder(radius: 0.92, height: 0.42))
            drum.geometry?.materials = [HorologyMaterials.roseCopper]
            g.addChildNode(drum)
            let spring = HorologyShapes.makeSpiralHairspring(turns: 5.5, startR: 0.18, endR: 0.78, mat: HorologyMaterials.bluedSteel)
            spring.position = SCNVector3(0, 0.23, 0)
            g.addChildNode(spring)
            return g
        }

        // 8. CALENDAR RINGS
        if n.contains("day disc") || n.contains("day ring") || n.contains("day indicator") || n.contains("day wheel") {
            let r = SCNNode(geometry: SCNTube(innerRadius: 0.56, outerRadius: 0.90, height: 0.07))
            r.geometry?.materials = [HorologyMaterials.dateRing]
            return r
        }
        if n.contains("date indicator") || n.contains("date ring") || n.contains("date disc") || n.contains("date dial") {
            let r = SCNNode(geometry: SCNTube(innerRadius: 0.85, outerRadius: 1.15, height: 0.08))
            r.geometry?.materials = [HorologyMaterials.dateRing]
            return r
        }

        // 9. WHEELS, PINIONS, CAMS & CLUTCHES
        if n.contains("cannon pinion") {
            let g = SCNNode()
            let tube = SCNNode(geometry: SCNCylinder(radius: 0.14, height: 1.25))
            tube.geometry?.materials = [HorologyMaterials.polishedSteel]
            let gear = HorologyShapes.makeWheelWithPinion(radius: 0.52, thickness: 0.16, teeth: 14, spokes: 0, rimMat: HorologyMaterials.polishedSteel, pinionRadius: 0.22, pinionTeeth: 8)
            gear.position = SCNVector3(0, -0.45, 0)
            g.addChildNode(tube); g.addChildNode(gear)
            return g
        }
        if n.contains("escape wheel") {
            return HorologyShapes.makeWheelWithPinion(radius: 0.96, thickness: 0.075, teeth: 15, spokes: 3, rimMat: HorologyMaterials.goldWheel, pinionRadius: 0.20, pinionTeeth: 7)
        }
        if n.contains("cam") || n.contains("navette") || n.contains("shuttle") {
            let g = SCNNode()
            let lobe1 = SCNNode(geometry: SCNCylinder(radius: 0.52, height: 0.18))
            lobe1.geometry?.materials = [HorologyMaterials.polishedSteel]
            lobe1.position = SCNVector3(-0.22, 0, 0)
            let lobe2 = SCNNode(geometry: SCNCylinder(radius: 0.36, height: 0.26))
            lobe2.geometry?.materials = [HorologyMaterials.gunmetal]
            lobe2.position = SCNVector3(0.28, 0.04, 0.14)
            g.addChildNode(lobe1); g.addChildNode(lobe2)
            return g
        }
        if n.contains("wheel") || n.contains("pinion") || n.contains("clutch") || n.contains("runner") || n.contains("star") || n.contains("reduction gear") || n.contains("corrector") {
            let isRose = n.contains("fourth")
            let isSteel = n.contains("ratchet") || n.contains("crown") || n.contains("sliding") || n.contains("winding")
            let mat = isRose ? HorologyMaterials.roseCopper : (isSteel ? HorologyMaterials.polishedSteel : HorologyMaterials.goldWheel)
            let spokes = (n.contains("ratchet") || n.contains("crown") || n.contains("sliding")) ? 0 : 5
            return HorologyShapes.makeWheelWithPinion(radius: 0.95, thickness: 0.11, teeth: 24, spokes: spokes, rimMat: mat, pinionRadius: 0.26, pinionTeeth: 8)
        }

        // 10. LEVERS, PAWLS, HAMMERS & YOKES
        if n.contains("hammer") {
            let g = SCNNode()
            let spine = SCNNode(geometry: SCNBox(width: 1.48, height: 0.10, length: 0.22, chamferRadius: 0.02))
            spine.geometry?.materials = [HorologyMaterials.polishedSteel]
            let headL = SCNNode(geometry: SCNBox(width: 0.22, height: 0.14, length: 0.62, chamferRadius: 0.02))
            headL.geometry?.materials = [HorologyMaterials.polishedSteel]
            headL.position = SCNVector3(-0.56, 0, 0.28)
            let headR = headL.clone()
            headR.position = SCNVector3(0.56, 0, -0.22)
            g.addChildNode(spine); g.addChildNode(headL); g.addChildNode(headR)
            return g
        }
        if n.contains("click") && !n.contains("spring") {
            let g = SCNNode()
            let body = SCNNode(geometry: SCNBox(width: 0.95, height: 0.12, length: 0.34, chamferRadius: 0.04))
            body.geometry?.materials = [HorologyMaterials.polishedSteel]
            let beak = SCNNode(geometry: SCNCone(topRadius: 0.02, bottomRadius: 0.14, height: 0.44))
            beak.geometry?.materials = [HorologyMaterials.bluedSteel]
            beak.eulerAngles = SCNVector3(0, 0, -Float.pi / 2)
            beak.position = SCNVector3(0.56, 0, 0.06)
            g.addChildNode(body); g.addChildNode(beak)
            return g
        }
        if n.contains("yoke") && !n.contains("spring") {
            return CaliberPrimitives.makeYokeAndSpring(x: 0, z: 0)
        }
        if n.contains("blocking lever") {
            return HorologyShapes.makeCurvedBridge(length: 1.45, width: 0.34, thickness: 0.10, mat: HorologyMaterials.gunmetal)
        }
        if n.contains("mainplate") {
            let g = SCNNode()
            let p = SCNNode(geometry: SCNTube(innerRadius: 0.12, outerRadius: 1.12, height: 0.16))
            p.geometry?.materials = [HorologyMaterials.nickelPerlage]
            g.addChildNode(p)
            for (px, pz, pr) in [(-0.46, -0.26, 0.42), (0.34, 0.24, 0.24), (-0.06, 0.48, 0.20), (0.28, -0.36, 0.17), (0.48, 0.10, 0.36)] {
                let well = SCNNode(geometry: SCNCylinder(radius: pr, height: 0.02))
                well.geometry?.materials = [HorologyMaterials.gunmetal]
                well.position = SCNVector3(Float(px), 0.075, Float(pz))
                g.addChildNode(well)
                let lip = SCNNode(geometry: SCNTorus(ringRadius: pr, pipeRadius: 0.009))
                lip.geometry?.materials = [HorologyMaterials.goldWheel]
                lip.position = SCNVector3(Float(px), 0.082, Float(pz))
                g.addChildNode(lip)
            }
            let groove = SCNNode(geometry: SCNTube(innerRadius: 0.80, outerRadius: 1.06, height: 0.018))
            groove.geometry?.materials = [HorologyMaterials.gunmetal]
            groove.position = SCNVector3(0, -0.076, 0)
            g.addChildNode(groove)
            return g
        }
        // True curved tapered leaf spring / jumper with mounting eyelet
        if n.contains("spring") || n.contains("jumper") {
            let g = SCNNode()
            let segs = 18
            var prev = SCNVector3(-0.78, 0, 0.22)
            for i in 1...segs {
                let t = Float(i) / Float(segs)
                let x = -0.78 + t * 1.56
                let z = 0.22 - sin(t * Float.pi) * 0.42
                let cur = SCNVector3(x, 0, z)
                let dx = cur.x - prev.x; let dz = cur.z - prev.z
                let len = sqrt(dx * dx + dz * dz)
                let w = CGFloat(0.09 * (1.0 - t * 0.62))
                let seg = SCNNode(geometry: SCNBox(width: CGFloat(len * 1.15), height: 0.045, length: w, chamferRadius: 0.008))
                seg.geometry?.materials = [HorologyMaterials.bluedSteel]
                seg.position = SCNVector3((cur.x + prev.x) / 2, 0, (cur.z + prev.z) / 2)
                seg.eulerAngles = SCNVector3(0, -atan2(dz, dx), 0)
                g.addChildNode(seg)
                prev = cur
            }
            let eye = SCNNode(geometry: SCNTube(innerRadius: 0.06, outerRadius: 0.13, height: 0.055))
            eye.geometry?.materials = [HorologyMaterials.polishedSteel]
            eye.position = SCNVector3(-0.78, 0, 0.22)
            g.addChildNode(eye)
            return g
        }
        // Default curved beveled bridge / lever
        let mat = (n.contains("lever") || n.contains("magic lever")) ? HorologyMaterials.gunmetal : HorologyMaterials.rhodiumGeneva
        return HorologyShapes.makeCurvedBridge(length: 1.65, width: 0.62, thickness: 0.14, mat: mat)
    }

    private func makeSingleHand(length: CGFloat, width: CGFloat, pipeR: CGFloat, mat: SCNMaterial, hasArrow: Bool) -> SCNNode {
        let g = SCNNode()
        let blade = SCNNode(geometry: SCNBox(width: width, height: 0.03, length: length, chamferRadius: 0.008))
        blade.geometry?.materials = [mat]
        blade.position = SCNVector3(0, 0, Float(-length * 0.36))
        g.addChildNode(blade)
        let pipe = SCNNode(geometry: SCNTube(innerRadius: pipeR * 0.55, outerRadius: pipeR, height: 0.12))
        pipe.geometry?.materials = [HorologyMaterials.polishedSteel]
        g.addChildNode(pipe)
        if hasArrow {
            let arrow = SCNNode(geometry: SCNCone(topRadius: 0.0, bottomRadius: width * 1.9, height: width * 2.8))
            arrow.geometry?.materials = [mat]
            arrow.eulerAngles = SCNVector3(-Float.pi / 2, 0, 0)
            arrow.position = SCNVector3(0, 0, Float(-length * 0.86))
            g.addChildNode(arrow)
        }
        return g
    }
}

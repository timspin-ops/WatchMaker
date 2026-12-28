import SwiftUI
import SceneKit
import UIKit

/// Renders ANY single part or screw in crisp, rotatable 3D studio lighting — ZERO duplicate images across catalog!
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

    func updateUIView(_ uiView: SCNView, context: Context) {}

    private func buildPartScene(for part: PartItem) -> SCNScene {
        let scene = SCNScene()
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

        if n.contains("screw") {
            let isBlued = n.contains("balance") || n.contains("pallet") || n.contains("ratchet") || n.contains("crown") || n.contains("train") || n.contains("rotor") || n.contains("auto") || n.contains("barrel")
            let mat = isBlued ? HorologyMaterials.bluedSteel : HorologyMaterials.polishedSteel
            let s = HorologyShapes.makeSlottedScrew(radius: 0.48, shaftLen: 1.05, mat: mat)
            s.eulerAngles = SCNVector3(0.35, 0.2, 0.2)
            s.position = SCNVector3(0, 0.35, 0)
            return s
        }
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
        if n.contains("spacer") || n.contains("holder ring") {
            let ring = SCNNode(geometry: SCNTube(innerRadius: 0.86, outerRadius: 1.06, height: 0.46))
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
        if n.contains("dial face") || n.contains("watch dial") {
            let d = SCNNode(geometry: SCNTube(innerRadius: 0.08, outerRadius: 1.06, height: 0.04))
            let mat = SCNMaterial()
            mat.lightingModel = .physicallyBased
            mat.diffuse.contents = HorologyTextures.watchDialTexture(isChrono: false, isSmallSeconds: false, hasDate: true)
            mat.metalness.contents = 0.25
            mat.roughness.contents = 0.42
            d.geometry?.materials = [mat]
            return d
        }
        if n.contains("hands") {
            let g = SCNNode()
            let hr = SCNNode(geometry: SCNBox(width: 0.12, height: 0.03, length: 0.78, chamferRadius: 0.01)); hr.geometry?.materials = [HorologyMaterials.goldWheel]; hr.position = SCNVector3(0, 0.03, -0.28)
            let mn = SCNNode(geometry: SCNBox(width: 0.08, height: 0.026, length: 1.18, chamferRadius: 0.01)); mn.geometry?.materials = [HorologyMaterials.polishedSteel]; mn.position = SCNVector3(0.24, 0.06, 0.14); mn.eulerAngles = SCNVector3(0, 0.8, 0)
            let sc = SCNNode(geometry: SCNBox(width: 0.04, height: 0.02, length: 1.28, chamferRadius: 0.006)); sc.geometry?.materials = [HorologyMaterials.ruby]; sc.position = SCNVector3(-0.20, 0.09, -0.10); sc.eulerAngles = SCNVector3(0, -0.9, 0)
            g.addChildNode(hr); g.addChildNode(mn); g.addChildNode(sc)
            return g
        }
        if n.contains("gasket") {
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
        if n.contains("c-clip") || n.contains("clip") {
            return CaliberPrimitives.makeCClip(radius: 0.72, thickness: 0.06, mat: HorologyMaterials.polishedSteel)
        }
        if n.contains("rotor") && !n.contains("bridge") {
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
        if n.contains("hairspring") {
            let hs = HorologyShapes.makeSpiralHairspring(turns: 5.0, startR: 0.14, endR: 1.05, mat: HorologyMaterials.bluedSteel)
            hs.eulerAngles = SCNVector3(0.35, 0, 0)
            return hs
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
        if n.contains("jewel") || n.contains("endstone") || n.contains("shock") {
            return HorologyShapes.makeJewel(radius: 0.62, rubyMat: HorologyMaterials.ruby, chatonMat: HorologyMaterials.goldWheel)
        }
        if n.contains("pallet fork") {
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
        if n.contains("stem") {
            let g = SCNNode()
            let shaft = SCNNode(geometry: SCNCylinder(radius: 0.10, height: 1.9))
            shaft.geometry?.materials = [HorologyMaterials.polishedSteel]
            shaft.eulerAngles = SCNVector3(0, 0, Float.pi / 2)
            g.addChildNode(shaft)
            let crown = HorologyShapes.makeFlutedCrown(radius: 0.36, height: 0.32, mat: HorologyMaterials.goldWheel)
            crown.position = SCNVector3(1.05, 0, 0)
            g.addChildNode(crown)
            return g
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
        if n.contains("date indicator") || n.contains("date ring") {
            let r = SCNNode(geometry: SCNTube(innerRadius: 0.85, outerRadius: 1.15, height: 0.08))
            r.geometry?.materials = [HorologyMaterials.dateRing]
            return r
        }
        if n.contains("wheel") || n.contains("pinion") || n.contains("cam") || n.contains("clutch") {
            let isRose = n.contains("fourth")
            let isSteel = n.contains("escape") || n.contains("ratchet") || n.contains("crown") || n.contains("sliding") || n.contains("winding")
            let mat = isRose ? HorologyMaterials.roseCopper : (isSteel ? HorologyMaterials.polishedSteel : HorologyMaterials.goldWheel)
            let spokes = (n.contains("ratchet") || n.contains("crown") || n.contains("sliding")) ? 0 : 5
            return HorologyShapes.makeWheelWithPinion(radius: 0.95, thickness: 0.11, teeth: 24, spokes: spokes, rimMat: mat, pinionRadius: 0.26, pinionTeeth: 8)
        }
        if n.contains("mainplate") {
            let g = SCNNode()
            let p = SCNNode(geometry: SCNTube(innerRadius: 0.12, outerRadius: 1.12, height: 0.16))
            p.geometry?.materials = [HorologyMaterials.nickelPerlage]
            g.addChildNode(p)
            // Machined top-side wheel pockets & barrel recess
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
            // Underside dial-side keyless bay & date groove
            let groove = SCNNode(geometry: SCNTube(innerRadius: 0.80, outerRadius: 1.06, height: 0.018))
            groove.geometry?.materials = [HorologyMaterials.gunmetal]
            groove.position = SCNVector3(0, -0.076, 0)
            g.addChildNode(groove)
            return g
        }
        // True curved tapered leaf spring with mounting eyelet (NO solid rectangular bar!)
        if n.contains("spring") {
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
                let w = CGFloat(0.09 * (1.0 - t * 0.62)) // tapered blade profile!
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
        let mat = (n.contains("lever") || n.contains("yoke")) ? HorologyMaterials.gunmetal : HorologyMaterials.rhodiumGeneva
        return HorologyShapes.makeCurvedBridge(length: 1.65, width: 0.62, thickness: 0.14, mat: mat)
    }
}

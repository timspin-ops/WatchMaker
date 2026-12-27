import UIKit
import SceneKit

// MARK: - Procedural Studio Environment & Horological Surface Textures

enum HorologyTextures {
    private static var cachedEnv: UIImage?
    private static var cachedPerlage: UIImage?
    private static var cachedGeneva: UIImage?
    private static var cachedBrushed: UIImage?
    private static var cachedDateRing: UIImage?

    /// Equirectangular studio softbox reflection map — the secret to realistic metal in SceneKit PBR.
    static func studioEnvironment() -> UIImage {
        if let cachedEnv { return cachedEnv }
        let size = CGSize(width: 512, height: 256)
        let renderer = UIGraphicsImageRenderer(size: size)
        let img = renderer.image { ctx in
            let cg = ctx.cgContext
            // Rich studio ambient gradient (warm top, cool mid, deep bench bottom)
            let colors = [
                UIColor(red: 0.96, green: 0.92, blue: 0.84, alpha: 1).cgColor,
                UIColor(red: 0.42, green: 0.45, blue: 0.50, alpha: 1).cgColor,
                UIColor(red: 0.08, green: 0.09, blue: 0.11, alpha: 1).cgColor,
                UIColor(red: 0.22, green: 0.19, blue: 0.15, alpha: 1).cgColor,
                UIColor(red: 0.04, green: 0.04, blue: 0.06, alpha: 1).cgColor
            ] as CFArray
            let locs: [CGFloat] = [0.0, 0.28, 0.52, 0.72, 1.0]
            if let grad = CGGradient(colorsSpace: CGColorSpaceCreateDeviceRGB(), colors: colors, locations: locs) {
                cg.drawLinearGradient(grad, start: .zero, end: CGPoint(x: 0, y: size.height), options: [])
            }

            // Overhead warm softbox strips (creates crisp luxury specular gleams across chamfered bridges)
            let boxes: [(CGRect, UIColor)] = [
                (CGRect(x: 40, y: 18, width: 140, height: 52), UIColor(red: 1.0, green: 0.97, blue: 0.90, alpha: 0.98)),
                (CGRect(x: 260, y: 26, width: 170, height: 42), UIColor(red: 0.88, green: 0.93, blue: 1.0, alpha: 0.92)),
                (CGRect(x: 110, y: 90, width: 95, height: 22), UIColor(red: 1.0, green: 0.86, blue: 0.62, alpha: 0.75)),
                (CGRect(x: 340, y: 96, width: 120, height: 18), UIColor(red: 0.75, green: 0.86, blue: 1.0, alpha: 0.65))
            ]
            for (rect, color) in boxes {
                cg.setFillColor(color.cgColor)
                let path = UIBezierPath(roundedRect: rect, cornerRadius: 8)
                cg.addPath(path.cgPath)
                cg.fillPath()
            }
        }
        cachedEnv = img
        return img
    }

    /// Overlapping circular satin engine-turning (Perlage) for the mainplate.
    static func perlageNormal() -> UIImage {
        if let cachedPerlage { return cachedPerlage }
        let size = CGSize(width: 512, height: 512)
        let renderer = UIGraphicsImageRenderer(size: size)
        let img = renderer.image { ctx in
            let cg = ctx.cgContext
            cg.setFillColor(UIColor(white: 0.72, alpha: 1).cgColor)
            cg.fill(CGRect(origin: .zero, size: size))

            let step: CGFloat = 34
            for row in 0...16 {
                for col in 0...16 {
                    let offsetX = (row % 2 == 0) ? 0 : step * 0.5
                    let cx = CGFloat(col) * step + offsetX
                    let cy = CGFloat(row) * step * 0.85
                    for r in stride(from: CGFloat(19), through: CGFloat(4), by: -3.5) {
                        let shade: CGFloat = (Int(r) % 2 == 0) ? 0.94 : 0.44
                        cg.setStrokeColor(UIColor(white: shade, alpha: 0.55).cgColor)
                        cg.setLineWidth(1.6)
                        cg.strokeEllipse(in: CGRect(x: cx - r, y: cy - r, width: r * 2, height: r * 2))
                    }
                }
            }
        }
        cachedPerlage = img
        return img
    }

    /// Crisp vertical Côtes de Genève striping for bridges & automatic rotor.
    static func genevaStripes() -> UIImage {
        if let cachedGeneva { return cachedGeneva }
        let size = CGSize(width: 512, height: 512)
        let renderer = UIGraphicsImageRenderer(size: size)
        let img = renderer.image { ctx in
            let cg = ctx.cgContext
            let stripeWidth: CGFloat = 32
            for i in 0..<Int(size.width / stripeWidth) {
                let x = CGFloat(i) * stripeWidth
                let colors = [
                    UIColor(white: 0.42, alpha: 1).cgColor,
                    UIColor(white: 0.92, alpha: 1).cgColor,
                    UIColor(white: 0.65, alpha: 1).cgColor,
                    UIColor(white: 0.34, alpha: 1).cgColor
                ] as CFArray
                let locs: [CGFloat] = [0.0, 0.35, 0.72, 1.0]
                if let g = CGGradient(colorsSpace: CGColorSpaceCreateDeviceRGB(), colors: colors, locations: locs) {
                    cg.saveGState()
                    cg.clip(to: CGRect(x: x, y: 0, width: stripeWidth, height: size.height))
                    cg.drawLinearGradient(g, start: CGPoint(x: x, y: 0), end: CGPoint(x: x + stripeWidth, y: 0), options: [])
                    // Subtle fine brushed grain across each stripe
                    cg.setStrokeColor(UIColor(white: 1.0, alpha: 0.14).cgColor)
                    cg.setLineWidth(1.0)
                    for y in stride(from: CGFloat(0), to: size.height, by: 6) {
                        cg.move(to: CGPoint(x: x, y: y))
                        cg.addLine(to: CGPoint(x: x + stripeWidth, y: y + 4))
                    }
                    cg.strokePath()
                    cg.restoreGState()
                }
            }
        }
        cachedGeneva = img
        return img
    }

    /// Fine linear brushed metal texture for levers, barrels, and keyless works.
    static func brushedGrain() -> UIImage {
        if let cachedBrushed { return cachedBrushed }
        let size = CGSize(width: 256, height: 256)
        let renderer = UIGraphicsImageRenderer(size: size)
        let img = renderer.image { ctx in
            let cg = ctx.cgContext
            cg.setFillColor(UIColor(white: 0.68, alpha: 1).cgColor)
            cg.fill(CGRect(origin: .zero, size: size))
            for y in 0..<256 {
                let v = 0.50 + 0.38 * sin(Double(y) * 1.9) * cos(Double(y) * 0.43)
                cg.setStrokeColor(UIColor(white: CGFloat(v), alpha: 0.35).cgColor)
                cg.setLineWidth(1.0)
                cg.move(to: CGPoint(x: 0, y: y))
                cg.addLine(to: CGPoint(x: 256, y: y))
                cg.strokePath()
            }
        }
        cachedBrushed = img
        return img
    }

    /// Crisp printed date wheel ring texture (1–31) on matte obsidian slate.
    static func dateRingTexture() -> UIImage {
        if let cachedDateRing { return cachedDateRing }
        let size = CGSize(width: 1024, height: 1024)
        let renderer = UIGraphicsImageRenderer(size: size)
        let img = renderer.image { ctx in
            let cg = ctx.cgContext
            cg.setFillColor(UIColor(red: 0.11, green: 0.12, blue: 0.14, alpha: 1).cgColor)
            cg.fill(CGRect(origin: .zero, size: size))

            let center = CGPoint(x: 512, y: 512)
            let radius: CGFloat = 430
            for d in 1...31 {
                let angle = (CGFloat(d - 1) / 31.0) * CGFloat.pi * 2 - CGFloat.pi / 2
                let x = center.x + cos(angle) * radius
                let y = center.y + sin(angle) * radius
                cg.saveGState()
                cg.translateBy(x: x, y: y)
                cg.rotate(by: angle + CGFloat.pi / 2)
                let attrs: [NSAttributedString.Key: Any] = [
                    .font: UIFont.monospacedDigitSystemFont(ofSize: 34, weight: .semibold),
                    .foregroundColor: d == 1 ? UIColor(red: 0.90, green: 0.32, blue: 0.36, alpha: 1) : UIColor(red: 0.94, green: 0.92, blue: 0.87, alpha: 1)
                ]
                let s = "\(d)" as NSString
                let sz = s.size(withAttributes: attrs)
                s.draw(at: CGPoint(x: -sz.width / 2, y: -sz.height / 2), withAttributes: attrs)
                cg.restoreGState()
            }
        }
        cachedDateRing = img
        return img
    }
}

// MARK: - Glorious Shared Horology 3D Scene Builder

enum HorologySceneBuilder {
    struct BuiltScene {
        let scene: SCNScene
        let layerNodes: [SubAssemblyID: SCNNode]
        let basePositions: [SubAssemblyID: Float]
        let nodeLayerMap: [ObjectIdentifier: SubAssemblyID]
    }

    static func build(for caliber: Caliber, animated: Bool = true) -> BuiltScene {
        let scene = SCNScene()
        var layerNodes: [SubAssemblyID: SCNNode] = [:]
        var basePositions: [SubAssemblyID: Float] = [:]
        var nodeLayerMap: [ObjectIdentifier: SubAssemblyID] = [:]

        // THE SECRET SAUCE: Real softbox reflection environment so metals gleam instead of looking flat/merged!
        scene.lightingEnvironment.contents = HorologyTextures.studioEnvironment()
        scene.lightingEnvironment.intensity = 1.65

        // Warm key + cool rim + crisp top specular fill
        let keyLight = SCNNode()
        keyLight.light = SCNLight()
        keyLight.light?.type = .directional
        keyLight.light?.intensity = 1450
        keyLight.light?.color = UIColor(red: 1.0, green: 0.95, blue: 0.86, alpha: 1)
        keyLight.eulerAngles = SCNVector3(-Float.pi / 2.8, Float.pi / 4.2, 0)
        scene.rootNode.addChildNode(keyLight)

        let rimLight = SCNNode()
        rimLight.light = SCNLight()
        rimLight.light?.type = .directional
        rimLight.light?.intensity = 920
        rimLight.light?.color = UIColor(red: 0.72, green: 0.84, blue: 1.0, alpha: 1)
        rimLight.eulerAngles = SCNVector3(Float.pi / 4.5, -Float.pi * 0.78, 0)
        scene.rootNode.addChildNode(rimLight)

        let fillLight = SCNNode()
        fillLight.light = SCNLight()
        fillLight.light?.type = .omni
        fillLight.light?.intensity = 420
        fillLight.light?.color = UIColor(red: 1.0, green: 0.91, blue: 0.74, alpha: 1)
        fillLight.position = SCNVector3(-2.5, 4.5, 3.0)
        scene.rootNode.addChildNode(fillLight)

        let ambient = SCNNode()
        ambient.light = SCNLight()
        ambient.light?.type = .ambient
        ambient.light?.intensity = 210
        ambient.light?.color = UIColor(red: 0.36, green: 0.39, blue: 0.44, alpha: 1)
        scene.rootNode.addChildNode(ambient)

        // Hero camera
        let cameraNode = SCNNode()
        cameraNode.camera = SCNCamera()
        cameraNode.camera?.fieldOfView = 35
        cameraNode.camera?.zNear = 0.05
        cameraNode.camera?.zFar = 100
        cameraNode.position = SCNVector3(0, 4.4, 6.7)
        cameraNode.look(at: SCNVector3(0, 0.22, 0))
        scene.rootNode.addChildNode(cameraNode)

        let rScale = CGFloat(caliber.layer3D.radiusScale)
        let tScale = CGFloat(caliber.layer3D.thicknessScale)
        let rf = Float(rScale)
        let tf = Float(tScale)

        // High-Contrast Distinct Horological PBR Materials (ZERO merging!)
        let perlageImg = HorologyTextures.perlageNormal()
        let genevaImg = HorologyTextures.genevaStripes()
        let brushedImg = HorologyTextures.brushedGrain()

        let nickelPlateMat = makePBR(
            diffuse: UIColor(red: 0.62, green: 0.65, blue: 0.69, alpha: 1),
            metalness: 0.90, roughness: 0.30, bump: perlageImg, bumpIntensity: 0.32
        )
        let brassPlateMat = makePBR(
            diffuse: UIColor(red: 0.78, green: 0.63, blue: 0.35, alpha: 1),
            metalness: 0.91, roughness: 0.29, bump: perlageImg, bumpIntensity: 0.30
        )
        let slatePlateMat = makePBR(
            diffuse: UIColor(red: 0.28, green: 0.31, blue: 0.36, alpha: 1),
            metalness: 0.86, roughness: 0.34, bump: perlageImg, bumpIntensity: 0.28
        )
        let bridgeGenevaMat = makePBR(
            diffuse: UIColor(red: 0.82, green: 0.85, blue: 0.89, alpha: 1),
            metalness: 0.95, roughness: 0.20, bump: genevaImg, bumpIntensity: 0.28
        )
        let darkGunmetalMat = makePBR(
            diffuse: UIColor(red: 0.21, green: 0.23, blue: 0.27, alpha: 1),
            metalness: 0.88, roughness: 0.26, bump: brushedImg, bumpIntensity: 0.22
        )
        let goldWheelMat = makePBR(
            diffuse: UIColor(red: 0.95, green: 0.78, blue: 0.34, alpha: 1),
            metalness: 0.96, roughness: 0.16, bump: brushedImg, bumpIntensity: 0.10
        )
        let roseGoldMat = makePBR(
            diffuse: UIColor(red: 0.88, green: 0.54, blue: 0.34, alpha: 1),
            metalness: 0.94, roughness: 0.22, bump: brushedImg, bumpIntensity: 0.18
        )
        let steelPinionMat = makePBR(
            diffuse: UIColor(red: 0.90, green: 0.92, blue: 0.95, alpha: 1),
            metalness: 0.98, roughness: 0.11
        )
        let bluedScrewMat = makePBR(
            diffuse: UIColor(red: 0.11, green: 0.35, blue: 0.88, alpha: 1),
            metalness: 0.95, roughness: 0.14, emit: UIColor(red: 0.03, green: 0.10, blue: 0.28, alpha: 1)
        )
        let rubyMat = makePBR(
            diffuse: UIColor(red: 0.88, green: 0.08, blue: 0.22, alpha: 0.92),
            metalness: 0.15, roughness: 0.06, emit: UIColor(red: 0.42, green: 0.02, blue: 0.09, alpha: 1)
        )
        let dateMat = SCNMaterial()
        dateMat.lightingModel = .physicallyBased
        dateMat.diffuse.contents = HorologyTextures.dateRingTexture()
        dateMat.metalness.contents = 0.08
        dateMat.roughness.contents = 0.52

        let mainplateMat: SCNMaterial = {
            switch caliber.layer3D.finish {
            case "brass": return brassPlateMat
            case "slate": return slatePlateMat
            default: return nickelPlateMat
            }
        }()

        let root = SCNNode()
        scene.rootNode.addChildNode(root)

        func tag(_ node: SCNNode, _ id: SubAssemblyID) {
            nodeLayerMap[ObjectIdentifier(node)] = id
            for c in node.childNodes { tag(c, id) }
        }

        func register(_ id: SubAssemblyID, _ node: SCNNode, baseY: Float) {
            node.name = "layer:\(id.rawValue)"
            node.position = SCNVector3(0, baseY, 0)
            layerNodes[id] = node
            basePositions[id] = baseY
            tag(node, id)
            root.addChildNode(node)
        }

        // ------------------------------------------------------------------
        // 6. KEYLESS WORKS & DIAL-SIDE CALENDAR (Bottom)
        // ------------------------------------------------------------------
        let keyless = SCNNode()
        let stem = SCNNode(geometry: SCNCylinder(radius: 0.055, height: 1.55 * rScale))
        stem.geometry?.materials = [steelPinionMat]
        stem.eulerAngles = SCNVector3(0, 0, Float.pi / 2)
        stem.position = SCNVector3(1.52 * rf, 0, 0)
        keyless.addChildNode(stem)

        let crown = makeFlutedCrown(radius: 0.24, height: 0.22, mat: goldWheelMat)
        crown.position = SCNVector3(2.34 * rf, 0, 0)
        keyless.addChildNode(crown)

        let clutch = makeSpokedGear(radius: 0.28, thickness: 0.14, teeth: 14, spokes: 0, rimMat: steelPinionMat, hubMat: darkGunmetalMat)
        clutch.position = SCNVector3(1.05 * rf, 0.02, 0)
        keyless.addChildNode(clutch)

        let slidingPinion = makeSpokedGear(radius: 0.22, thickness: 0.12, teeth: 12, spokes: 0, rimMat: darkGunmetalMat, hubMat: steelPinionMat)
        slidingPinion.position = SCNVector3(1.36 * rf, 0.02, 0)
        keyless.addChildNode(slidingPinion)

        // Setting lever & yoke with real blued screws
        let settingLever = SCNNode(geometry: SCNBox(width: 0.85 * rScale, height: 0.06, length: 0.16, chamferRadius: 0.02))
        settingLever.geometry?.materials = [darkGunmetalMat]
        settingLever.position = SCNVector3(0.92 * rf, 0.08, 0.34 * rf)
        settingLever.eulerAngles = SCNVector3(0, -0.32, 0)
        keyless.addChildNode(settingLever)
        addScrew(to: keyless, at: SCNVector3(1.18 * rf, 0.12, 0.28 * rf), mat: bluedScrewMat, radius: 0.065)

        let yoke = SCNNode(geometry: SCNBox(width: 0.72 * rScale, height: 0.055, length: 0.13, chamferRadius: 0.02))
        yoke.geometry?.materials = [steelPinionMat]
        yoke.position = SCNVector3(0.88 * rf, 0.08, -0.30 * rf)
        yoke.eulerAngles = SCNVector3(0, 0.42, 0)
        keyless.addChildNode(yoke)
        addScrew(to: keyless, at: SCNVector3(0.68 * rf, 0.12, -0.44 * rf), mat: bluedScrewMat, radius: 0.06)

        if caliber.layer3D.hasCalendar {
            let ring = SCNNode(geometry: SCNTube(innerRadius: 1.46 * rScale, outerRadius: 1.84 * rScale, height: 0.055))
            ring.geometry?.materials = [dateMat]
            ring.position = SCNVector3(0, -0.10, 0)
            keyless.addChildNode(ring)
            // Thin date guard screws (×3)
            for a in [0.4, 2.5, 4.6] {
                addScrew(to: keyless, at: SCNVector3(Float(cos(a)) * 1.32 * rf, -0.04, Float(sin(a)) * 1.32 * rf), mat: steelPinionMat, radius: 0.055)
            }
        }
        if caliber.layer3D.hasDayWheel {
            let dayWheel = makeSpokedGear(radius: 0.90 * rf, thickness: 0.05, teeth: 7, spokes: 4, rimMat: darkGunmetalMat, hubMat: goldWheelMat)
            dayWheel.position = SCNVector3(0, -0.03, 0)
            keyless.addChildNode(dayWheel)
        }
        if caliber.layer3D.hasGMTHand {
            let gmt = makeSpokedGear(radius: 0.62 * rf, thickness: 0.06, teeth: 24, spokes: 5, rimMat: bluedScrewMat, hubMat: goldWheelMat)
            gmt.position = SCNVector3(0, -0.16, 0)
            keyless.addChildNode(gmt)
        }
        register(.keylessCalendar, keyless, baseY: -0.50 * tf)

        // ------------------------------------------------------------------
        // 5. MAINPLATE (Perlage satin + chamfered gold rim + recessed wells + jewels)
        // ------------------------------------------------------------------
        let mainplate = SCNNode()
        let plate = SCNNode(geometry: SCNCylinder(radius: 1.94 * rScale, height: 0.24 * tScale))
        plate.geometry?.materials = [mainplateMat]
        mainplate.addChildNode(plate)

        let outerChamfer = SCNNode(geometry: SCNTorus(ringRadius: 1.92 * rScale, pipeRadius: 0.045))
        outerChamfer.geometry?.materials = [goldWheelMat]
        outerChamfer.position = SCNVector3(0, 0.10 * tf, 0)
        mainplate.addChildNode(outerChamfer)

        let innerWell = SCNNode(geometry: SCNCylinder(radius: 0.82 * rScale, height: 0.03))
        innerWell.geometry?.materials = [darkGunmetalMat]
        innerWell.position = SCNVector3(-0.70 * rf, 0.115 * tf, -0.38 * rf)
        mainplate.addChildNode(innerWell)

        // Mainplate bearing jewels in beveled gold chatons
        let jewelSpots: [(Float, Float, CGFloat)] = [
            (0, 0, 0.12),
            (0.54 * rf, 0.48 * rf, 0.09),
            (-0.18 * rf, 0.88 * rf, 0.09),
            (0.50 * rf, -0.76 * rf, 0.08),
            (0.84 * rf, 0.25 * rf, 0.11)
        ]
        for (jx, jz, jr) in jewelSpots {
            let j = makeJewel(radius: jr, rubyMat: rubyMat, chatonMat: goldWheelMat)
            j.position = SCNVector3(jx, 0.12 * tf, jz)
            mainplate.addChildNode(j)
        }
        // Mainplate perimeter casing/dial screws
        for a in [0.95, 2.25, 3.65, 5.15] {
            addScrew(to: mainplate, at: SCNVector3(Float(cos(a)) * 1.72 * rf, 0.125 * tf, Float(sin(a)) * 1.72 * rf), mat: steelPinionMat, radius: 0.065)
        }
        register(.mainplate, mainplate, baseY: 0.0)

        // ------------------------------------------------------------------
        // 4. BARREL & SPOKED GEAR TRAIN + INDIVIDUAL SCREWS
        // ------------------------------------------------------------------
        let train = SCNNode()

        // Rose-copper Mainspring Barrel + Ratchet Wheel + Crown Wheel
        let barrel = SCNNode(geometry: SCNCylinder(radius: 0.76 * rScale, height: 0.24 * tScale))
        barrel.geometry?.materials = [roseGoldMat]
        barrel.position = SCNVector3(-0.70 * rf, 0, -0.38 * rf)
        train.addChildNode(barrel)

        let ratchet = makeSpokedGear(radius: 0.56 * rf, thickness: 0.06, teeth: 28, spokes: 0, rimMat: steelPinionMat, hubMat: darkGunmetalMat)
        ratchet.position = SCNVector3(-0.70 * rf, 0.18 * tf, -0.38 * rf)
        train.addChildNode(ratchet)
        addScrew(to: train, at: SCNVector3(-0.70 * rf, 0.23 * tf, -0.38 * rf), mat: bluedScrewMat, radius: 0.095)

        let crownWheel = makeSpokedGear(radius: 0.36 * rf, thickness: 0.06, teeth: 20, spokes: 0, rimMat: steelPinionMat, hubMat: goldWheelMat)
        crownWheel.position = SCNVector3(-0.18 * rf, 0.18 * tf, -0.96 * rf)
        train.addChildNode(crownWheel)
        addScrew(to: train, at: SCNVector3(-0.18 * rf, 0.23 * tf, -0.96 * rf), mat: bluedScrewMat, radius: 0.085)

        // Spoked Gold Center Wheel, Third Wheel, Fourth Wheel & Escape Wheel
        let centerWheel = makeSpokedGear(radius: 0.56 * rf, thickness: 0.065, teeth: 32, spokes: 5, rimMat: goldWheelMat, hubMat: steelPinionMat)
        centerWheel.position = SCNVector3(0, 0.03, 0)
        train.addChildNode(centerWheel)

        let thirdWheel = makeSpokedGear(radius: 0.42 * rf, thickness: 0.055, teeth: 24, spokes: 4, rimMat: goldWheelMat, hubMat: steelPinionMat)
        thirdWheel.position = SCNVector3(0.54 * rf, 0.06, 0.48 * rf)
        train.addChildNode(thirdWheel)

        let fourthWheel = makeSpokedGear(radius: 0.34 * rf, thickness: 0.055, teeth: 20, spokes: 4, rimMat: roseGoldMat, hubMat: steelPinionMat)
        fourthWheel.position = SCNVector3(-0.18 * rf, 0.05, 0.88 * rf)
        train.addChildNode(fourthWheel)

        let escapeWheel = makeSpokedGear(radius: 0.27 * rf, thickness: 0.045, teeth: 15, spokes: 3, rimMat: steelPinionMat, hubMat: goldWheelMat)
        escapeWheel.position = SCNVector3(0.50 * rf, 0.07, -0.76 * rf)
        train.addChildNode(escapeWheel)

        if animated {
            centerWheel.runAction(.repeatForever(.rotateBy(x: 0, y: CGFloat.pi * 2, z: 0, duration: 24)))
            thirdWheel.runAction(.repeatForever(.rotateBy(x: 0, y: -CGFloat.pi * 2, z: 0, duration: 14)))
            fourthWheel.runAction(.repeatForever(.rotateBy(x: 0, y: CGFloat.pi * 2, z: 0, duration: 10)))
            escapeWheel.runAction(.repeatForever(.rotateBy(x: 0, y: -CGFloat.pi * 2, z: 0, duration: 5.5)))
        }

        // Geneva-striped beveled Train Bridge + 3 individual blued screws + ruby jewels
        let trainBridge = SCNNode(geometry: SCNBox(width: 1.56 * rScale, height: 0.11, length: 0.72 * rScale, chamferRadius: 0.055))
        trainBridge.geometry?.materials = [bridgeGenevaMat]
        trainBridge.position = SCNVector3(-0.12 * rf, 0.22 * tf, 0.14 * rf)
        trainBridge.eulerAngles = SCNVector3(0, 0.56, 0)
        train.addChildNode(trainBridge)

        for (sx, sz) in [(-0.62, -0.18), (0.34, 0.42), (-0.08, 0.04)] {
            addScrew(to: train, at: SCNVector3(Float(sx) * rf, 0.285 * tf, Float(sz) * rf), mat: bluedScrewMat, radius: 0.072)
        }
        let tbJewel = makeJewel(radius: 0.095, rubyMat: rubyMat, chatonMat: goldWheelMat)
        tbJewel.position = SCNVector3(0.18 * rf, 0.28 * tf, 0.12 * rf)
        train.addChildNode(tbJewel)

        register(.geartrain, train, baseY: 0.34 * tf)

        // ------------------------------------------------------------------
        // 3. SWISS LEVER PALLET FORK, RUBY STONES & BRIDGE
        // ------------------------------------------------------------------
        let pallet = SCNNode()
        let forkBody = SCNNode(geometry: SCNBox(width: 0.58, height: 0.055, length: 0.11, chamferRadius: 0.02))
        forkBody.geometry?.materials = [steelPinionMat]
        forkBody.position = SCNVector3(0.72 * rf, 0, -0.34 * rf)
        forkBody.eulerAngles = SCNVector3(0, 0.65, 0)
        pallet.addChildNode(forkBody)

        let entryStone = SCNNode(geometry: SCNBox(width: 0.10, height: 0.068, length: 0.05, chamferRadius: 0.01))
        entryStone.geometry?.materials = [rubyMat]
        entryStone.position = SCNVector3(0.56 * rf, 0.02, -0.52 * rf)
        pallet.addChildNode(entryStone)

        let exitStone = entryStone.clone()
        exitStone.position = SCNVector3(0.84 * rf, 0.02, -0.44 * rf)
        pallet.addChildNode(exitStone)

        let palletBridge = SCNNode(geometry: SCNBox(width: 0.78, height: 0.095, length: 0.34, chamferRadius: 0.048))
        palletBridge.geometry?.materials = [darkGunmetalMat]
        palletBridge.position = SCNVector3(0.78 * rf, 0.10, -0.32 * rf)
        palletBridge.eulerAngles = SCNVector3(0, 0.65, 0)
        pallet.addChildNode(palletBridge)

        addScrew(to: pallet, at: SCNVector3(0.98 * rf, 0.155, -0.20 * rf), mat: bluedScrewMat, radius: 0.068)
        addScrew(to: pallet, at: SCNVector3(0.60 * rf, 0.155, -0.40 * rf), mat: bluedScrewMat, radius: 0.058)
        let pfJewel = makeJewel(radius: 0.075, rubyMat: rubyMat, chatonMat: goldWheelMat)
        pfJewel.position = SCNVector3(0.78 * rf, 0.155, -0.31 * rf)
        pallet.addChildNode(pfJewel)

        register(.pallet, pallet, baseY: 0.66 * tf)

        // ------------------------------------------------------------------
        // 2. BALANCE COCK, GOLD REGULATING WHEEL & TRUE SPIRAL HAIRSPRING
        // ------------------------------------------------------------------
        let balance = SCNNode()
        let balCenter = SCNVector3(0.84 * rf, 0, 0.24 * rf)

        let wheelGroup = SCNNode()
        wheelGroup.position = balCenter
        let balRim = SCNNode(geometry: SCNTorus(ringRadius: 0.68 * rScale, pipeRadius: 0.052))
        balRim.geometry?.materials = [goldWheelMat]
        wheelGroup.addChildNode(balRim)

        // Tiny gold poise weights around balance rim!
        for w in 0..<8 {
            let a = (Float(w) / 8.0) * Float.pi * 2
            let poise = SCNNode(geometry: SCNCylinder(radius: 0.032, height: 0.06))
            poise.geometry?.materials = [roseGoldMat]
            poise.position = SCNVector3(cos(a) * 0.72 * rf, 0, sin(a) * 0.72 * rf)
            poise.eulerAngles = SCNVector3(0, -a, Float.pi / 2)
            wheelGroup.addChildNode(poise)
        }
        for i in 0..<3 {
            let sp = SCNNode(geometry: SCNBox(width: 1.32 * rScale, height: 0.028, length: 0.052, chamferRadius: 0.01))
            sp.geometry?.materials = [goldWheelMat]
            sp.eulerAngles = SCNVector3(0, Float(i) * Float.pi / 3.0, 0)
            wheelGroup.addChildNode(sp)
        }
        // True Archimedean spiral hairspring!
        let spiral = makeSpiralHairspring(turns: 4.0, startRadius: 0.08 * rf, endRadius: 0.42 * rf, mat: bluedScrewMat)
        spiral.position = SCNVector3(0, 0.055, 0)
        wheelGroup.addChildNode(spiral)

        if animated {
            let swingL = SCNAction.rotateBy(x: 0, y: 1.35, z: 0, duration: 0.26)
            swingL.timingMode = .easeInEaseOut
            let swingR = SCNAction.rotateBy(x: 0, y: -1.35, z: 0, duration: 0.26)
            swingR.timingMode = .easeInEaseOut
            wheelGroup.runAction(.repeatForever(.sequence([swingL, swingR])))
        }
        balance.addChildNode(wheelGroup)

        let cock = SCNNode(geometry: SCNBox(width: 1.02 * rScale, height: 0.115, length: 0.36 * rScale, chamferRadius: 0.065))
        cock.geometry?.materials = [bridgeGenevaMat]
        cock.position = SCNVector3(1.06 * rf, 0.17, 0.24 * rf)
        balance.addChildNode(cock)

        let shock = makeJewel(radius: 0.145, rubyMat: rubyMat, chatonMat: goldWheelMat)
        shock.position = SCNVector3(balCenter.x, 0.23, balCenter.z)
        balance.addChildNode(shock)

        addScrew(to: balance, at: SCNVector3(1.42 * rf, 0.24, 0.24 * rf), mat: bluedScrewMat, radius: 0.082)
        register(.balance, balance, baseY: 0.96 * tf)

        // ------------------------------------------------------------------
        // 1. AUTOMATIC ROTOR & WINDING BRIDGE (Geneva + Heavy Gunmetal Rim)
        // ------------------------------------------------------------------
        if caliber.layer3D.hasRotor {
            let rotor = SCNNode()
            let hub = SCNNode(geometry: SCNCylinder(radius: 0.38 * rScale, height: 0.13))
            hub.geometry?.materials = [goldWheelMat]
            rotor.addChildNode(hub)

            let blade = SCNNode(geometry: SCNBox(width: 3.32 * rScale, height: 0.095, length: 1.28 * rScale, chamferRadius: 0.14))
            blade.geometry?.materials = [bridgeGenevaMat]
            blade.position = SCNVector3(0, 0.04, 0.72 * rf)
            rotor.addChildNode(blade)

            let tungstenRim = SCNNode(geometry: SCNBox(width: 3.16 * rScale, height: 0.16, length: 0.30 * rScale, chamferRadius: 0.065))
            tungstenRim.geometry?.materials = [darkGunmetalMat]
            tungstenRim.position = SCNVector3(0, 0.045, 1.32 * rf)
            rotor.addChildNode(tungstenRim)

            let bearing = makeJewel(radius: 0.11, rubyMat: rubyMat, chatonMat: steelPinionMat)
            bearing.position = SCNVector3(0, 0.085, 0)
            rotor.addChildNode(bearing)

            addScrew(to: rotor, at: SCNVector3(0, 0.10, 0), mat: bluedScrewMat, radius: 0.085)
            addScrew(to: rotor, at: SCNVector3(-0.92 * rf, 0.095, 0.72 * rf), mat: steelPinionMat, radius: 0.06)
            addScrew(to: rotor, at: SCNVector3(0.92 * rf, 0.095, 0.72 * rf), mat: steelPinionMat, radius: 0.06)

            if animated {
                let swA = SCNAction.rotateBy(x: 0, y: 0.85, z: 0, duration: 3.6); swA.timingMode = .easeInEaseOut
                let swB = SCNAction.rotateBy(x: 0, y: -0.85, z: 0, duration: 3.6); swB.timingMode = .easeInEaseOut
                rotor.runAction(.repeatForever(.sequence([swA, swB])))
            }
            register(.rotor, rotor, baseY: 1.32 * tf)
        }

        // ------------------------------------------------------------------
        // 0. CHRONOGRAPH MODULE (Cam, Coupling Levers, Hammers & Screws)
        // ------------------------------------------------------------------
        if caliber.layer3D.hasChronograph {
            let chrono = SCNNode()
            let lv1 = SCNNode(geometry: SCNBox(width: 1.52 * rScale, height: 0.085, length: 0.21, chamferRadius: 0.03))
            lv1.geometry?.materials = [bridgeGenevaMat]
            lv1.position = SCNVector3(-0.34 * rf, 0, 0.56 * rf)
            lv1.eulerAngles = SCNVector3(0, -0.45, 0)
            chrono.addChildNode(lv1)

            let lv2 = SCNNode(geometry: SCNBox(width: 1.18 * rScale, height: 0.085, length: 0.18, chamferRadius: 0.03))
            lv2.geometry?.materials = [bluedScrewMat]
            lv2.position = SCNVector3(0.45 * rf, 0.05, 0.35 * rf)
            lv2.eulerAngles = SCNVector3(0, 0.72, 0)
            chrono.addChildNode(lv2)

            let cam = makeSpokedGear(radius: 0.36 * rf, thickness: 0.10, teeth: 8, spokes: 0, rimMat: goldWheelMat, hubMat: darkGunmetalMat)
            cam.position = SCNVector3(-0.15 * rf, 0.03, -0.40 * rf)
            chrono.addChildNode(cam)

            addScrew(to: chrono, at: SCNVector3(-0.88 * rf, 0.06, 0.80 * rf), mat: bluedScrewMat, radius: 0.068)
            addScrew(to: chrono, at: SCNVector3(0.18 * rf, 0.06, 0.32 * rf), mat: steelPinionMat, radius: 0.065)
            addScrew(to: chrono, at: SCNVector3(-0.15 * rf, 0.10, -0.40 * rf), mat: bluedScrewMat, radius: 0.072)

            register(.chronograph, chrono, baseY: 1.66 * tf)
        }

        return BuiltScene(scene: scene, layerNodes: layerNodes, basePositions: basePositions, nodeLayerMap: nodeLayerMap)
    }

    // MARK: - Precision Component Helpers

    private static func makePBR(
        diffuse: UIColor,
        metalness: CGFloat,
        roughness: CGFloat,
        bump: UIImage? = nil,
        bumpIntensity: CGFloat = 0.25,
        emit: UIColor? = nil
    ) -> SCNMaterial {
        let m = SCNMaterial()
        m.lightingModel = .physicallyBased
        m.diffuse.contents = diffuse
        m.metalness.contents = metalness
        m.roughness.contents = roughness
        if let bump {
            m.normal.contents = bump
            m.normal.intensity = bumpIntensity
            m.normal.wrapS = .repeat
            m.normal.wrapT = .repeat
        }
        if let emit {
            m.emission.contents = emit
        }
        return m
    }

    private static func addScrew(to parent: SCNNode, at pos: SCNVector3, mat: SCNMaterial, radius: CGFloat) {
        let screw = SCNNode()
        screw.position = pos

        let head = SCNNode(geometry: SCNCylinder(radius: radius, height: radius * 0.55))
        head.geometry?.materials = [mat]
        screw.addChildNode(head)

        // Real recessed screwdriver slot!
        let slotMat = SCNMaterial()
        slotMat.lightingModel = .physicallyBased
        slotMat.diffuse.contents = UIColor(white: 0.04, alpha: 1)
        slotMat.roughness.contents = 0.9
        let slot = SCNNode(geometry: SCNBox(width: radius * 1.92, height: radius * 0.22, length: radius * 0.28, chamferRadius: 0))
        slot.geometry?.materials = [slotMat]
        slot.position = SCNVector3(0, Float(radius * 0.24), 0)
        screw.addChildNode(slot)

        parent.addChildNode(screw)
    }

    private static func makeJewel(radius: CGFloat, rubyMat: SCNMaterial, chatonMat: SCNMaterial) -> SCNNode {
        let g = SCNNode()
        let chaton = SCNNode(geometry: SCNCylinder(radius: radius * 1.28, height: 0.05))
        chaton.geometry?.materials = [chatonMat]
        let ruby = SCNNode(geometry: SCNTube(innerRadius: radius * 0.22, outerRadius: radius, height: 0.068))
        ruby.geometry?.materials = [rubyMat]
        g.addChildNode(chaton)
        g.addChildNode(ruby)
        return g
    }

    private static func makeSpokedGear(
        radius: Float,
        thickness: CGFloat,
        teeth: Int,
        spokes: Int,
        rimMat: SCNMaterial,
        hubMat: SCNMaterial
    ) -> SCNNode {
        let g = SCNNode()
        if spokes > 0 {
            let rim = SCNNode(geometry: SCNTube(innerRadius: CGFloat(radius * 0.72), outerRadius: CGFloat(radius * 0.90), height: thickness))
            rim.geometry?.materials = [rimMat]
            g.addChildNode(rim)
            for s in 0..<spokes {
                let a = (Float(s) / Float(spokes)) * Float.pi * 2
                let arm = SCNNode(geometry: SCNBox(width: CGFloat(radius * 1.56), height: thickness * 0.85, length: CGFloat(radius * 0.14), chamferRadius: 0.005))
                arm.geometry?.materials = [rimMat]
                arm.eulerAngles = SCNVector3(0, a, 0)
                g.addChildNode(arm)
            }
            let hub = SCNNode(geometry: SCNCylinder(radius: CGFloat(radius * 0.22), height: thickness * 1.65))
            hub.geometry?.materials = [hubMat]
            g.addChildNode(hub)
        } else {
            let body = SCNNode(geometry: SCNCylinder(radius: CGFloat(radius * 0.88), height: thickness))
            body.geometry?.materials = [rimMat]
            g.addChildNode(body)
            let hub = SCNNode(geometry: SCNCylinder(radius: CGFloat(radius * 0.28), height: thickness * 1.45))
            hub.geometry?.materials = [hubMat]
            g.addChildNode(hub)
        }

        let tw = CGFloat(radius * 0.16)
        let tl = CGFloat(radius * 0.24)
        for i in 0..<teeth {
            let a = (Float(i) / Float(teeth)) * Float.pi * 2
            let tooth = SCNNode(geometry: SCNBox(width: tw, height: thickness * 0.94, length: tl, chamferRadius: 0.006))
            tooth.geometry?.materials = [rimMat]
            tooth.position = SCNVector3(cos(a) * radius * 0.93, 0, sin(a) * radius * 0.93)
            tooth.eulerAngles = SCNVector3(0, -a + Float.pi / 2, 0)
            g.addChildNode(tooth)
        }
        return g
    }

    private static func makeFlutedCrown(radius: CGFloat, height: CGFloat, mat: SCNMaterial) -> SCNNode {
        let g = SCNNode()
        let base = SCNNode(geometry: SCNCylinder(radius: radius * 0.92, height: height))
        base.geometry?.materials = [mat]
        base.eulerAngles = SCNVector3(0, 0, Float.pi / 2)
        g.addChildNode(base)
        for i in 0..<14 {
            let a = (Float(i) / 14.0) * Float.pi * 2
            let ridge = SCNNode(geometry: SCNBox(width: height * 0.96, height: radius * 0.22, length: radius * 0.16, chamferRadius: 0.008))
            ridge.geometry?.materials = [mat]
            ridge.position = SCNVector3(0, cos(a) * Float(radius * 0.92), sin(a) * Float(radius * 0.92))
            ridge.eulerAngles = SCNVector3(a, 0, 0)
            g.addChildNode(ridge)
        }
        return g
    }

    private static func makeSpiralHairspring(turns: Float, startRadius: Float, endRadius: Float, mat: SCNMaterial) -> SCNNode {
        let g = SCNNode()
        let segments = 56
        var prev = SCNVector3(startRadius, 0, 0)
        for i in 1...segments {
            let t = Float(i) / Float(segments)
            let angle = t * turns * Float.pi * 2
            let r = startRadius + (endRadius - startRadius) * t
            let cur = SCNVector3(cos(angle) * r, 0, sin(angle) * r)
            let dx = cur.x - prev.x
            let dz = cur.z - prev.z
            let len = sqrt(dx * dx + dz * dz)
            let seg = SCNNode(geometry: SCNBox(width: CGFloat(len * 1.12), height: 0.018, length: 0.016, chamferRadius: 0.004))
            seg.geometry?.materials = [mat]
            seg.position = SCNVector3((cur.x + prev.x) / 2, 0, (cur.z + prev.z) / 2)
            seg.eulerAngles = SCNVector3(0, -atan2(dz, dx), 0)
            g.addChildNode(seg)
            prev = cur
        }
        return g
    }
}

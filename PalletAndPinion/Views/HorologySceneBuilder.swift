import UIKit
import SceneKit

// MARK: - Procedural Studio Environment & Horological Surface Textures

enum HorologyTextures {
    private static var cachedEnv: UIImage?
    private static var cachedPerlage: UIImage?
    private static var cachedGeneva: UIImage?
    private static var cachedBrushed: UIImage?
    private static var cachedDateRing: UIImage?

    /// Crisp procedural luxury watch dial face texture (indices, minute track, sub-dials for chrono / small seconds!)
    static func watchDialTexture(isChrono: Bool, isSmallSeconds: Bool, hasDate: Bool) -> UIImage {
        let size = CGSize(width: 1024, height: 1024)
        return UIGraphicsImageRenderer(size: size).image { ctx in
            let cg = ctx.cgContext
            let c = CGPoint(x: 512, y: 512)
            // Balanced slate-charcoal sunburst dial gradient (hands always pop clearly!)
            let cols = [
                UIColor(red: 0.28, green: 0.31, blue: 0.37, alpha: 1).cgColor,
                UIColor(red: 0.14, green: 0.16, blue: 0.20, alpha: 1).cgColor
            ] as CFArray
            if let g = CGGradient(colorsSpace: CGColorSpaceCreateDeviceRGB(), colors: cols, locations: [0, 1]) {
                cg.drawRadialGradient(g, startCenter: c, startRadius: 20, endCenter: c, endRadius: 512, options: [])
            }

            // Outer minute railroad track
            cg.setStrokeColor(UIColor(red: 0.88, green: 0.78, blue: 0.54, alpha: 0.78).cgColor)
            cg.setLineWidth(3)
            cg.strokeEllipse(in: CGRect(x: 44, y: 44, width: 936, height: 936))
            for m in 0..<60 {
                let a = (CGFloat(m) / 60.0) * CGFloat.pi * 2 - CGFloat.pi / 2
                let rIn: CGFloat = (m % 5 == 0) ? 406 : 444
                let rOut: CGFloat = 466
                cg.setStrokeColor(UIColor(red: 0.94, green: 0.84, blue: 0.60, alpha: m % 5 == 0 ? 1.0 : 0.75).cgColor)
                cg.setLineWidth(m % 5 == 0 ? 10 : 3)
                cg.move(to: CGPoint(x: c.x + cos(a) * rIn, y: c.y + sin(a) * rIn))
                cg.addLine(to: CGPoint(x: c.x + cos(a) * rOut, y: c.y + sin(a) * rOut))
                cg.strokePath()
            }

            // Chronograph sub-dials (12 / 6 / 9) for Valjoux 7750 WITH printed numerals!
            if isChrono {
                let labels = ["30", "12", "60"]
                for (i, pos) in [(512.0, 290.0), (512.0, 734.0), (290.0, 512.0)].enumerated() {
                    let (dx, dy) = pos
                    cg.setFillColor(UIColor(red: 0.11, green: 0.12, blue: 0.15, alpha: 1).cgColor)
                    cg.fillEllipse(in: CGRect(x: dx - 115, y: dy - 115, width: 230, height: 230))
                    cg.setStrokeColor(UIColor(red: 0.85, green: 0.71, blue: 0.43, alpha: 0.9).cgColor)
                    cg.setLineWidth(3)
                    cg.strokeEllipse(in: CGRect(x: dx - 115, y: dy - 115, width: 230, height: 230))
                    let lbl = labels[i] as NSString
                    let la: [NSAttributedString.Key: Any] = [
                        .font: UIFont.monospacedDigitSystemFont(ofSize: 28, weight: .semibold),
                        .foregroundColor: UIColor(red: 0.93, green: 0.86, blue: 0.66, alpha: 0.95)
                    ]
                    let ls = lbl.size(withAttributes: la)
                    lbl.draw(at: CGPoint(x: dx - ls.width / 2, y: dy - 94), withAttributes: la)
                }
            }
            // Small seconds sub-dial at 9 o'clock for Unitas 6497-1 WITH 60/30 numerals!
            if isSmallSeconds {
                cg.setFillColor(UIColor(red: 0.11, green: 0.12, blue: 0.15, alpha: 1).cgColor)
                cg.fillEllipse(in: CGRect(x: 185, y: 407, width: 210, height: 210))
                cg.setStrokeColor(UIColor(red: 0.85, green: 0.71, blue: 0.43, alpha: 0.9).cgColor)
                cg.setLineWidth(3)
                cg.strokeEllipse(in: CGRect(x: 185, y: 407, width: 210, height: 210))
                let la: [NSAttributedString.Key: Any] = [
                    .font: UIFont.monospacedDigitSystemFont(ofSize: 24, weight: .semibold),
                    .foregroundColor: UIColor(red: 0.93, green: 0.86, blue: 0.66, alpha: 0.95)
                ]
                ("60" as NSString).draw(at: CGPoint(x: 274, y: 422), withAttributes: la)
                ("30" as NSString).draw(at: CGPoint(x: 274, y: 575), withAttributes: la)
            }
            // Date aperture at 3 o'clock WITH crisp printed date number!
            if hasDate {
                cg.setFillColor(UIColor(red: 0.06, green: 0.07, blue: 0.09, alpha: 1).cgColor)
                cg.fill(CGRect(x: 745, y: 472, width: 108, height: 80))
                cg.setStrokeColor(UIColor(red: 0.85, green: 0.71, blue: 0.43, alpha: 0.95).cgColor)
                cg.setLineWidth(4)
                cg.stroke(CGRect(x: 745, y: 472, width: 108, height: 80))
                let dateStr = "28" as NSString
                let dAttrs: [NSAttributedString.Key: Any] = [
                    .font: UIFont.monospacedDigitSystemFont(ofSize: 48, weight: .bold),
                    .foregroundColor: UIColor(red: 0.96, green: 0.95, blue: 0.90, alpha: 1)
                ]
                let dsz = dateStr.size(withAttributes: dAttrs)
                dateStr.draw(at: CGPoint(x: 799 - dsz.width / 2, y: 512 - dsz.height / 2), withAttributes: dAttrs)
            }
            // Crisp brand signature at 12 o'clock
            let brand = "WATCHBENCH" as NSString
            let attrs: [NSAttributedString.Key: Any] = [
                .font: UIFont.systemFont(ofSize: 28, weight: .semibold),
                .foregroundColor: UIColor(red: 0.94, green: 0.85, blue: 0.62, alpha: 0.95),
                .kern: 4.0
            ]
            let sz = brand.size(withAttributes: attrs)
            brand.draw(at: CGPoint(x: c.x - sz.width / 2, y: isChrono ? 140 : 210), withAttributes: attrs)
        }
    }

    /// Balanced bright studio reflection map (clear gleaming metals — never dark, never washed out!)
    static func studioEnvironment() -> UIImage {
        if let cachedEnv { return cachedEnv }
        let size = CGSize(width: 1024, height: 512)
        let renderer = UIGraphicsImageRenderer(size: size)
        let img = renderer.image { ctx in
            let cg = ctx.cgContext
            // Deep luxury watchmaker light-tent (dark walls + sharp specular softboxes = real gleaming metal!)
            let colors = [
                UIColor(red: 0.24, green: 0.25, blue: 0.28, alpha: 1).cgColor,
                UIColor(red: 0.08, green: 0.09, blue: 0.12, alpha: 1).cgColor,
                UIColor(red: 0.04, green: 0.05, blue: 0.07, alpha: 1).cgColor,
                UIColor(red: 0.09, green: 0.10, blue: 0.13, alpha: 1).cgColor,
                UIColor(red: 0.22, green: 0.21, blue: 0.20, alpha: 1).cgColor
            ] as CFArray
            let locs: [CGFloat] = [0.0, 0.24, 0.50, 0.78, 1.0]
            if let grad = CGGradient(colorsSpace: CGColorSpaceCreateDeviceRGB(), colors: colors, locations: locs) {
                cg.drawLinearGradient(grad, start: .zero, end: CGPoint(x: 0, y: size.height), options: [])
            }
            // Razor-sharp warm & cool softbox strips (gives gleaming brushed-steel & gold bevel reflections!)
            let boxes: [(CGRect, UIColor)] = [
                (CGRect(x: 70, y: 42, width: 290, height: 42), UIColor(red: 1.0, green: 0.96, blue: 0.88, alpha: 1.0)),
                (CGRect(x: 540, y: 48, width: 320, height: 34), UIColor(red: 0.84, green: 0.91, blue: 1.0, alpha: 0.96)),
                (CGRect(x: 190, y: 175, width: 120, height: 14), UIColor(red: 1.0, green: 0.90, blue: 0.72, alpha: 0.90)),
                (CGRect(x: 210, y: 392, width: 300, height: 36), UIColor(red: 0.96, green: 0.88, blue: 0.76, alpha: 0.85)),
                (CGRect(x: 640, y: 384, width: 270, height: 32), UIColor(red: 0.78, green: 0.86, blue: 1.0, alpha: 0.80))
            ]
            for (rect, color) in boxes {
                cg.setFillColor(color.cgColor)
                cg.addPath(UIBezierPath(roundedRect: rect, cornerRadius: 10).cgPath)
                cg.fillPath()
            }
        }
        cachedEnv = img
        return img
    }

    /// Subtle micro-perlage (fine overlapping engine-turning — NOT giant yellow honeycomb dots!)
    static func perlageNormal() -> UIImage {
        if let cachedPerlage { return cachedPerlage }
        let size = CGSize(width: 512, height: 512)
        let img = UIGraphicsImageRenderer(size: size).image { ctx in
            let cg = ctx.cgContext
            cg.setFillColor(UIColor(white: 0.50, alpha: 1).cgColor)
            cg.fill(CGRect(origin: .zero, size: size))
            let step: CGFloat = 18
            for row in 0...32 {
                for col in 0...32 {
                    let ox = (row % 2 == 0) ? 0 : step * 0.5
                    let cx = CGFloat(col) * step + ox
                    let cy = CGFloat(row) * step * 0.85
                    cg.setStrokeColor(UIColor(white: 0.62, alpha: 0.30).cgColor)
                    cg.setLineWidth(1.0)
                    cg.strokeEllipse(in: CGRect(x: cx - 7, y: cy - 7, width: 14, height: 14))
                    cg.setStrokeColor(UIColor(white: 0.38, alpha: 0.25).cgColor)
                    cg.strokeEllipse(in: CGRect(x: cx - 4, y: cy - 4, width: 8, height: 8))
                }
            }
        }
        cachedPerlage = img
        return img
    }

    static func genevaStripes() -> UIImage {
        if let cachedGeneva { return cachedGeneva }
        let size = CGSize(width: 512, height: 512)
        let img = UIGraphicsImageRenderer(size: size).image { ctx in
            let cg = ctx.cgContext
            let w: CGFloat = 32
            for i in 0..<Int(size.width / w) {
                let x = CGFloat(i) * w
                let cols = [
                    UIColor(white: 0.44, alpha: 1).cgColor,
                    UIColor(white: 0.95, alpha: 1).cgColor,
                    UIColor(white: 0.66, alpha: 1).cgColor,
                    UIColor(white: 0.36, alpha: 1).cgColor
                ] as CFArray
                if let g = CGGradient(colorsSpace: CGColorSpaceCreateDeviceRGB(), colors: cols, locations: [0, 0.35, 0.7, 1]) {
                    cg.saveGState()
                    cg.clip(to: CGRect(x: x, y: 0, width: w, height: size.height))
                    cg.drawLinearGradient(g, start: CGPoint(x: x, y: 0), end: CGPoint(x: x + w, y: 0), options: [])
                    cg.setStrokeColor(UIColor(white: 1.0, alpha: 0.16).cgColor)
                    cg.setLineWidth(1)
                    for y in stride(from: CGFloat(0), to: size.height, by: 6) {
                        cg.move(to: CGPoint(x: x, y: y))
                        cg.addLine(to: CGPoint(x: x + w, y: y + 4))
                    }
                    cg.strokePath()
                    cg.restoreGState()
                }
            }
        }
        cachedGeneva = img
        return img
    }

    static func brushedGrain() -> UIImage {
        if let cachedBrushed { return cachedBrushed }
        let size = CGSize(width: 256, height: 256)
        let img = UIGraphicsImageRenderer(size: size).image { ctx in
            let cg = ctx.cgContext
            cg.setFillColor(UIColor(white: 0.70, alpha: 1).cgColor)
            cg.fill(CGRect(origin: .zero, size: size))
            for y in 0..<256 {
                let v = 0.50 + 0.38 * sin(Double(y) * 1.9) * cos(Double(y) * 0.43)
                cg.setStrokeColor(UIColor(white: CGFloat(v), alpha: 0.35).cgColor)
                cg.setLineWidth(1)
                cg.move(to: CGPoint(x: 0, y: y))
                cg.addLine(to: CGPoint(x: 256, y: y))
                cg.strokePath()
            }
        }
        cachedBrushed = img
        return img
    }

    static func dateRingTexture() -> UIImage {
        if let cachedDateRing { return cachedDateRing }
        let size = CGSize(width: 1024, height: 1024)
        let img = UIGraphicsImageRenderer(size: size).image { ctx in
            let cg = ctx.cgContext
            cg.setFillColor(UIColor(red: 0.13, green: 0.14, blue: 0.17, alpha: 1).cgColor)
            cg.fill(CGRect(origin: .zero, size: size))
            let c = CGPoint(x: 512, y: 512)
            let r: CGFloat = 432
            for d in 1...31 {
                let a = (CGFloat(d - 1) / 31.0) * CGFloat.pi * 2 - CGFloat.pi / 2
                cg.saveGState()
                cg.translateBy(x: c.x + cos(a) * r, y: c.y + sin(a) * r)
                cg.rotate(by: a + CGFloat.pi / 2)
                let attrs: [NSAttributedString.Key: Any] = [
                    .font: UIFont.monospacedDigitSystemFont(ofSize: 34, weight: .bold),
                    .foregroundColor: d == 1 ? UIColor(red: 0.92, green: 0.34, blue: 0.38, alpha: 1) : UIColor(red: 0.96, green: 0.94, blue: 0.89, alpha: 1)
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

    /// Printed Day-of-Week Ring (SUN–SAT, with SUN in crimson red!)
    static func dayRingTexture() -> UIImage {
        let size = CGSize(width: 1024, height: 1024)
        return UIGraphicsImageRenderer(size: size).image { ctx in
            let cg = ctx.cgContext
            cg.setFillColor(UIColor(red: 0.13, green: 0.15, blue: 0.18, alpha: 1).cgColor)
            cg.fill(CGRect(origin: .zero, size: size))
            let days = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]
            let c = CGPoint(x: 512, y: 512)
            let r: CGFloat = 390
            for (i, d) in days.enumerated() {
                let a = (CGFloat(i) / 7.0) * CGFloat.pi * 2 - CGFloat.pi / 2
                cg.saveGState()
                cg.translateBy(x: c.x + cos(a) * r, y: c.y + sin(a) * r)
                cg.rotate(by: a + CGFloat.pi / 2)
                let attrs: [NSAttributedString.Key: Any] = [
                    .font: UIFont.systemFont(ofSize: 46, weight: .bold),
                    .foregroundColor: i == 0 ? UIColor(red: 0.92, green: 0.32, blue: 0.36, alpha: 1) : UIColor(red: 0.96, green: 0.94, blue: 0.89, alpha: 1)
                ]
                let s = d as NSString
                let sz = s.size(withAttributes: attrs)
                s.draw(at: CGPoint(x: -sz.width / 2, y: -sz.height / 2), withAttributes: attrs)
                cg.restoreGState()
            }
        }
    }

    /// Printed 24-Hour GMT Ring (2–24 in champagne gold on deep navy-slate)
    static func gmtRingTexture() -> UIImage {
        let size = CGSize(width: 1024, height: 1024)
        return UIGraphicsImageRenderer(size: size).image { ctx in
            let cg = ctx.cgContext
            cg.setFillColor(UIColor(red: 0.08, green: 0.16, blue: 0.32, alpha: 1).cgColor)
            cg.fill(CGRect(origin: .zero, size: size))
            let c = CGPoint(x: 512, y: 512)
            let r: CGFloat = 415
            for h in stride(from: 2, through: 24, by: 2) {
                let a = (CGFloat(h) / 24.0) * CGFloat.pi * 2 - CGFloat.pi / 2
                cg.saveGState()
                cg.translateBy(x: c.x + cos(a) * r, y: c.y + sin(a) * r)
                cg.rotate(by: a + CGFloat.pi / 2)
                let attrs: [NSAttributedString.Key: Any] = [
                    .font: UIFont.monospacedDigitSystemFont(ofSize: 42, weight: .bold),
                    .foregroundColor: UIColor(red: 0.95, green: 0.84, blue: 0.56, alpha: 1)
                ]
                let s = "\(h)" as NSString
                let sz = s.size(withAttributes: attrs)
                s.draw(at: CGPoint(x: -sz.width / 2, y: -sz.height / 2), withAttributes: attrs)
                cg.restoreGState()
            }
        }
    }
}

// MARK: - Studio Materials Palette

enum HorologyMaterials {
    static func pbr(diffuse: UIColor, metal: CGFloat, roughness: CGFloat, bump: UIImage? = nil, bumpIntensity: CGFloat = 0.25, emit: UIColor? = nil) -> SCNMaterial {
        let m = SCNMaterial()
        m.lightingModel = .physicallyBased
        m.diffuse.contents = diffuse
        m.metalness.contents = metal
        m.roughness.contents = roughness
        if let bump {
            m.normal.contents = bump
            m.normal.intensity = bumpIntensity
            m.normal.wrapS = .repeat
            m.normal.wrapT = .repeat
        }
        if let emit { m.emission.contents = emit }
        return m
    }

    static var nickelPerlage: SCNMaterial { pbr(diffuse: UIColor(red: 0.58, green: 0.61, blue: 0.66, alpha: 1), metal: 0.89, roughness: 0.28, bump: HorologyTextures.perlageNormal(), bumpIntensity: 0.20) }
    static var brassPerlage: SCNMaterial { pbr(diffuse: UIColor(red: 0.72, green: 0.58, blue: 0.30, alpha: 1), metal: 0.90, roughness: 0.26, bump: HorologyTextures.perlageNormal(), bumpIntensity: 0.20) }
    static var slatePerlage: SCNMaterial { pbr(diffuse: UIColor(red: 0.48, green: 0.51, blue: 0.57, alpha: 1), metal: 0.89, roughness: 0.28, bump: HorologyTextures.perlageNormal(), bumpIntensity: 0.22) }
    static var rhodiumGeneva: SCNMaterial { pbr(diffuse: UIColor(red: 0.84, green: 0.87, blue: 0.91, alpha: 1), metal: 0.93, roughness: 0.18, bump: HorologyTextures.genevaStripes(), bumpIntensity: 0.20) }
    static var gunmetal: SCNMaterial { pbr(diffuse: UIColor(red: 0.20, green: 0.23, blue: 0.28, alpha: 1), metal: 0.84, roughness: 0.28, bump: HorologyTextures.brushedGrain(), bumpIntensity: 0.16) }
    static var goldWheel: SCNMaterial { pbr(diffuse: UIColor(red: 0.92, green: 0.74, blue: 0.30, alpha: 1), metal: 0.93, roughness: 0.18, bump: HorologyTextures.brushedGrain(), bumpIntensity: 0.08) }
    static var roseCopper: SCNMaterial { pbr(diffuse: UIColor(red: 0.82, green: 0.48, blue: 0.28, alpha: 1), metal: 0.91, roughness: 0.24, bump: HorologyTextures.brushedGrain(), bumpIntensity: 0.14) }
    static var polishedSteel: SCNMaterial { pbr(diffuse: UIColor(red: 0.80, green: 0.83, blue: 0.88, alpha: 1), metal: 0.94, roughness: 0.14) }
    static var bluedSteel: SCNMaterial { pbr(diffuse: UIColor(red: 0.12, green: 0.36, blue: 0.86, alpha: 1), metal: 0.94, roughness: 0.14, emit: UIColor(red: 0.02, green: 0.08, blue: 0.24, alpha: 1)) }
    static var ruby: SCNMaterial { pbr(diffuse: UIColor(red: 0.82, green: 0.06, blue: 0.18, alpha: 0.94), metal: 0.15, roughness: 0.06, emit: UIColor(red: 0.32, green: 0.01, blue: 0.06, alpha: 1)) }
    static var dateRing: SCNMaterial {
        let m = SCNMaterial()
        m.lightingModel = .physicallyBased
        m.diffuse.contents = HorologyTextures.dateRingTexture()
        m.metalness.contents = 0.06
        m.roughness.contents = 0.48
        return m
    }
    static var dayRing: SCNMaterial {
        let m = SCNMaterial()
        m.lightingModel = .physicallyBased
        m.diffuse.contents = HorologyTextures.dayRingTexture()
        m.metalness.contents = 0.06
        m.roughness.contents = 0.48
        return m
    }
    static var gmtRing: SCNMaterial {
        let m = SCNMaterial()
        m.lightingModel = .physicallyBased
        m.diffuse.contents = HorologyTextures.gmtRingTexture()
        m.metalness.contents = 0.14
        m.roughness.contents = 0.40
        return m
    }
}

// MARK: - Studio Lighting Rig (Bright Top + Bright Underside Bounce!)

func addHorologyStudioLights(to scene: SCNScene) {
    scene.lightingEnvironment.contents = HorologyTextures.studioEnvironment()
    scene.lightingEnvironment.intensity = 0.92

    // Key Top-Front Warm WITH CRISP, READABLE contact shadows (makes stacked bridges clearly float ABOVE gears!)
    let key = SCNNode()
    key.light = SCNLight()
    key.light?.type = .directional
    key.light?.intensity = 820
    key.light?.color = UIColor(red: 1.0, green: 0.96, blue: 0.88, alpha: 1)
    key.light?.castsShadow = true
    key.light?.shadowMode = .deferred
    key.light?.shadowRadius = 3.5
    key.light?.shadowSampleCount = 16
    key.light?.shadowColor = UIColor(white: 0.0, alpha: 0.62)
    key.light?.shadowBias = 0.015
    key.eulerAngles = SCNVector3(-Float.pi / 2.6, Float.pi / 4.0, 0)
    scene.rootNode.addChildNode(key)

    // Cool Side Rim (sharp gleaming bevel edge highlights!)
    let rim = SCNNode()
    rim.light = SCNLight(); rim.light?.type = .directional; rim.light?.intensity = 440
    rim.light?.color = UIColor(red: 0.78, green: 0.88, blue: 1.0, alpha: 1)
    rim.eulerAngles = SCNVector3(Float.pi / 5.5, -Float.pi * 0.78, 0)
    scene.rootNode.addChildNode(rim)

    // Bright Dial-Side / Underside Studio Fill (front face & hands gleam clearly in teardown & explode!)
    let bottom = SCNNode()
    bottom.light = SCNLight(); bottom.light?.type = .directional; bottom.light?.intensity = 820
    bottom.light?.color = UIColor(red: 0.96, green: 0.97, blue: 1.0, alpha: 1)
    bottom.eulerAngles = SCNVector3(Float.pi / 2.2, Float.pi / 3.5, 0)
    scene.rootNode.addChildNode(bottom)

    let dialFill = SCNNode()
    dialFill.light = SCNLight(); dialFill.light?.type = .directional; dialFill.light?.intensity = 420
    dialFill.light?.color = UIColor(red: 1.0, green: 0.96, blue: 0.90, alpha: 1)
    dialFill.eulerAngles = SCNVector3(Float.pi / 2.8, -Float.pi / 3.0, 0)
    scene.rootNode.addChildNode(dialFill)

    // Balanced ambient so exploded interiors & dial face stay bright and legible while keeping bevel contrast
    let ambient = SCNNode()
    ambient.light = SCNLight(); ambient.light?.type = .ambient; ambient.light?.intensity = 220
    ambient.light?.color = UIColor(red: 0.62, green: 0.65, blue: 0.72, alpha: 1)
    scene.rootNode.addChildNode(ambient)
}

// MARK: - Curved Horological Geometry Primitives

enum HorologyShapes {
    /// GUARANTEED 100% curved semi-circular crescent automatic oscillating weight (built from wedge segments — NEVER rectangular on any iOS version!)
    static func makeRealisticRotor(outerRadius: CGFloat, hubMat: SCNMaterial, bladeMat: SCNMaterial, rimMat: SCNMaterial, steelMat: SCNMaterial, screwMat: SCNMaterial) -> SCNNode {
        let g = SCNNode()
        let segs = 22
        let rIn = Float(outerRadius * 0.25)
        let rMid = Float(outerRadius * 0.78)
        let rOut = Float(outerRadius)

        // Fan blade curved crescent segments (0° → 180°)
        for i in 0..<segs {
            let a0 = (Float(i) / Float(segs)) * Float.pi
            let a1 = (Float(i + 1) / Float(segs)) * Float.pi
            let aMid = (a0 + a1) * 0.5
            let dA = a1 - a0

            // Inner lighter Geneva-striped fan wedge
            let bladeLen = CGFloat(rMid - rIn)
            let bladeArc = CGFloat(rMid * dA * 1.12)
            let bladeSeg = SCNNode(geometry: SCNBox(width: bladeLen, height: 0.065, length: bladeArc, chamferRadius: 0.008))
            bladeSeg.geometry?.materials = [bladeMat]
            let bR = (rIn + rMid) * 0.5
            bladeSeg.position = SCNVector3(cos(aMid) * bR, 0.03, sin(aMid) * bR)
            bladeSeg.eulerAngles = SCNVector3(0, -aMid, 0)
            g.addChildNode(bladeSeg)

            // Outer heavy stepped tungsten/gunmetal crescent mass (unmistakable semi-circle!)
            let rimLen = CGFloat(rOut - rMid * 0.96)
            let rimArc = CGFloat(rOut * dA * 1.14)
            let rimSeg = SCNNode(geometry: SCNBox(width: rimLen, height: 0.145, length: rimArc, chamferRadius: 0.014))
            rimSeg.geometry?.materials = [rimMat]
            let mR = (rMid * 0.96 + rOut) * 0.5
            rimSeg.position = SCNVector3(cos(aMid) * mR, 0.055, sin(aMid) * mR)
            rimSeg.eulerAngles = SCNVector3(0, -aMid, 0)
            g.addChildNode(rimSeg)
        }

        // Central ball-bearing race with 7 visible steel bearing balls
        let race = SCNNode(geometry: SCNTube(innerRadius: outerRadius * 0.13, outerRadius: outerRadius * 0.27, height: 0.13))
        race.geometry?.materials = [hubMat]
        g.addChildNode(race)

        for i in 0..<7 {
            let a = (Float(i) / 7.0) * Float.pi * 2
            let ball = SCNNode(geometry: SCNSphere(radius: outerRadius * 0.032))
            ball.geometry?.materials = [steelMat]
            let br = Float(outerRadius * 0.20)
            ball.position = SCNVector3(cos(a) * br, 0.05, sin(a) * br)
            g.addChildNode(ball)
        }

        return g
    }

    /// Bulletproof solid rounded Swiss bridge (native SCNBox + SCNCylinder end-caps).
    /// NEVER uses SCNShape/UIBezierPath(roundedRect:) which silently fails to tessellate in SceneKit!
    static func makeCurvedBridge(length: CGFloat, width: CGFloat, thickness: CGFloat, mat: SCNMaterial) -> SCNNode {
        let safeW = max(width, 0.04)
        let safeL = max(length, safeW)
        let safeT = max(thickness, 0.02)
        let capR = safeW * 0.5
        let bodyLen = max(safeL - safeW, 0.01)

        let bridge = SCNNode()
        let body = SCNNode(geometry: SCNBox(width: bodyLen, height: safeT, length: safeW, chamferRadius: min(safeT * 0.28, 0.018)))
        body.geometry?.materials = [mat]
        bridge.addChildNode(body)

        let leftCap = SCNNode(geometry: SCNCylinder(radius: capR, height: safeT - 0.002))
        leftCap.geometry?.materials = [mat]
        leftCap.position = SCNVector3(Float(-bodyLen * 0.5), 0, 0)
        bridge.addChildNode(leftCap)

        let rightCap = SCNNode(geometry: SCNCylinder(radius: capR, height: safeT - 0.002))
        rightCap.geometry?.materials = [mat]
        rightCap.position = SCNVector3(Float(bodyLen * 0.5), 0, 0)
        bridge.addChildNode(rightCap)

        // Wrap so callers setting `node.eulerAngles = (-pi/2, yaw, 0)` keep the bridge perfectly flat in XZ!
        let wrapper = SCNNode()
        bridge.eulerAngles = SCNVector3(Float.pi / 2, 0, 0)
        wrapper.addChildNode(bridge)
        wrapper.eulerAngles = SCNVector3(-Float.pi / 2, 0, 0)
        return wrapper
    }

    /// True spoked wheel + OPTIONAL stacked steel pinion gear on the same arbor!
    static func makeWheelWithPinion(
        radius: Float,
        thickness: CGFloat,
        teeth: Int,
        spokes: Int,
        rimMat: SCNMaterial,
        pinionRadius: Float? = nil,
        pinionTeeth: Int = 8,
        pinionMat: SCNMaterial = HorologyMaterials.polishedSteel
    ) -> SCNNode {
        let g = SCNNode()
        if spokes > 0 {
            let rim = SCNNode(geometry: SCNTube(innerRadius: CGFloat(radius * 0.72), outerRadius: CGFloat(radius * 0.90), height: thickness))
            rim.geometry?.materials = [rimMat]
            g.addChildNode(rim)
            for s in 0..<spokes {
                let a = (Float(s) / Float(spokes)) * Float.pi * 2
                let arm = SCNNode(geometry: SCNBox(width: CGFloat(radius * 1.54), height: thickness * 0.85, length: CGFloat(radius * 0.12), chamferRadius: 0.005))
                arm.geometry?.materials = [rimMat]
                arm.eulerAngles = SCNVector3(0, a, 0)
                g.addChildNode(arm)
            }
        } else {
            let body = SCNNode(geometry: SCNCylinder(radius: CGFloat(radius * 0.88), height: thickness))
            body.geometry?.materials = [rimMat]
            g.addChildNode(body)
        }

        // Outer involute-style teeth
        let tw = CGFloat(radius * 0.145)
        let tl = CGFloat(radius * 0.23)
        for i in 0..<teeth {
            let a = (Float(i) / Float(teeth)) * Float.pi * 2
            let tooth = SCNNode(geometry: SCNBox(width: tw, height: thickness * 0.94, length: tl, chamferRadius: 0.005))
            tooth.geometry?.materials = [rimMat]
            tooth.position = SCNVector3(cos(a) * radius * 0.93, 0, sin(a) * radius * 0.93)
            tooth.eulerAngles = SCNVector3(0, -a + Float.pi / 2, 0)
            g.addChildNode(tooth)
        }

        // Stacked steel pinion leaf gear (so dual-gear wheels visibly show BOTH gears!)
        if let pr = pinionRadius {
            let pinion = SCNNode()
            let pCore = SCNNode(geometry: SCNCylinder(radius: CGFloat(pr * 0.82), height: thickness * 2.2))
            pCore.geometry?.materials = [pinionMat]
            pinion.addChildNode(pCore)
            for i in 0..<pinionTeeth {
                let a = (Float(i) / Float(pinionTeeth)) * Float.pi * 2
                let leaf = SCNNode(geometry: SCNBox(width: CGFloat(pr * 0.28), height: thickness * 2.0, length: CGFloat(pr * 0.42), chamferRadius: 0.004))
                leaf.geometry?.materials = [pinionMat]
                leaf.position = SCNVector3(cos(a) * pr * 0.90, 0, sin(a) * pr * 0.90)
                leaf.eulerAngles = SCNVector3(0, -a + Float.pi / 2, 0)
                pinion.addChildNode(leaf)
            }
            pinion.position = SCNVector3(0, Float(-thickness * 0.95), 0)
            g.addChildNode(pinion)
        }

        // Central arbor pivot pin
        let arbor = SCNNode(geometry: SCNCylinder(radius: CGFloat(radius * 0.08), height: thickness * 4.4))
        arbor.geometry?.materials = [pinionMat]
        g.addChildNode(arbor)
        return g
    }

    /// Individual precision slotted screw with chamfered head AND visible machined threaded shaft!
    static func makeSlottedScrew(radius: CGFloat, shaftLen: CGFloat, mat: SCNMaterial) -> SCNNode {
        let g = SCNNode()
        let head = SCNNode(geometry: SCNCylinder(radius: radius, height: radius * 0.52))
        head.geometry?.materials = [mat]
        g.addChildNode(head)

        let slotMat = SCNMaterial()
        slotMat.lightingModel = .physicallyBased
        slotMat.diffuse.contents = UIColor(white: 0.04, alpha: 1)
        let slot = SCNNode(geometry: SCNBox(width: radius * 1.94, height: radius * 0.24, length: radius * 0.26, chamferRadius: 0))
        slot.geometry?.materials = [slotMat]
        slot.position = SCNVector3(0, Float(radius * 0.22), 0)
        g.addChildNode(slot)

        // Threaded shaft extending underneath
        let shaft = SCNNode(geometry: SCNCylinder(radius: radius * 0.48, height: shaftLen))
        shaft.geometry?.materials = [mat]
        shaft.position = SCNVector3(0, Float(-shaftLen / 2 - radius * 0.20), 0)
        g.addChildNode(shaft)

        // Thread ridges (short stubby 2-turn threads on 1/4-turn setting-lever & clamp screws, finer pitch on long bridge screws!)
        let rings = shaftLen <= 0.14 ? 2 : max(3, Int(shaftLen / (radius * 0.35)))
        for i in 0..<rings {
            let r = SCNNode(geometry: SCNTorus(ringRadius: radius * 0.50, pipeRadius: radius * 0.08))
            r.geometry?.materials = [mat]
            let y = -Float(radius * 0.40) - Float(i) * Float(shaftLen * 0.78 / CGFloat(rings))
            r.position = SCNVector3(0, y, 0)
            g.addChildNode(r)
        }
        return g
    }

    static func makeJewel(radius: CGFloat, rubyMat: SCNMaterial, chatonMat: SCNMaterial) -> SCNNode {
        let g = SCNNode()
        let chaton = SCNNode(geometry: SCNCylinder(radius: radius * 1.30, height: 0.05))
        chaton.geometry?.materials = [chatonMat]
        let ruby = SCNNode(geometry: SCNTube(innerRadius: radius * 0.22, outerRadius: radius, height: 0.07))
        ruby.geometry?.materials = [rubyMat]
        g.addChildNode(chaton)
        g.addChildNode(ruby)
        return g
    }

    static func makeFlutedCrown(radius: CGFloat, height: CGFloat, mat: SCNMaterial) -> SCNNode {
        let g = SCNNode()
        let core = SCNNode(geometry: SCNCylinder(radius: radius * 0.90, height: height))
        core.geometry?.materials = [mat]
        core.eulerAngles = SCNVector3(0, 0, Float.pi / 2)
        g.addChildNode(core)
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

    static func makeSpiralHairspring(turns: Float, startR: Float, endR: Float, mat: SCNMaterial) -> SCNNode {
        let g = SCNNode()
        let segs = 64
        var prev = SCNVector3(startR, 0, 0)
        for i in 1...segs {
            let t = Float(i) / Float(segs)
            let a = t * turns * Float.pi * 2
            let r = startR + (endR - startR) * t
            let cur = SCNVector3(cos(a) * r, 0, sin(a) * r)
            let dx = cur.x - prev.x; let dz = cur.z - prev.z
            let len = sqrt(dx * dx + dz * dz)
            let seg = SCNNode(geometry: SCNBox(width: CGFloat(len * 1.12), height: 0.018, length: 0.015, chamferRadius: 0.003))
            seg.geometry?.materials = [mat]
            seg.position = SCNVector3((cur.x + prev.x) / 2, 0, (cur.z + prev.z) / 2)
            seg.eulerAngles = SCNVector3(0, -atan2(dz, dx), 0)
            g.addChildNode(seg)
            prev = cur
        }
        return g
    }
}

// MARK: - Full Movement Scene Builder (Meshing Gears, Curved Rotor & Underside Lights!)

enum HorologySceneBuilder {
    struct BuiltScene {
        let scene: SCNScene
        let layerNodes: [SubAssemblyID: SCNNode]
        let basePositions: [SubAssemblyID: Float]
        let nodeLayerMap: [ObjectIdentifier: SubAssemblyID]
    }

    static func build(for caliber: Caliber, animated: Bool = true) -> BuiltScene {
        let scene = SCNScene()
        addHorologyStudioLights(to: scene)

        var layerNodes: [SubAssemblyID: SCNNode] = [:]
        var basePositions: [SubAssemblyID: Float] = [:]
        var nodeLayerMap: [ObjectIdentifier: SubAssemblyID] = [:]

        let camera = SCNNode()
        camera.camera = SCNCamera()
        camera.camera?.fieldOfView = 40
        camera.camera?.zNear = 0.05
        camera.camera?.zFar = 100
        camera.position = SCNVector3(0.18, 9.8, 0.01)
        camera.look(at: SCNVector3(0.18, 0.15, 0))
        scene.rootNode.addChildNode(camera)

        let rf = caliber.layer3D.radiusScale
        let tf = caliber.layer3D.thicknessScale
        let rScale = CGFloat(rf)
        let tScale = CGFloat(tf)

        let mainplateMat: SCNMaterial = {
            switch caliber.layer3D.finish {
            case "brass": return HorologyMaterials.brassPerlage
            case "slate": return HorologyMaterials.slatePerlage
            default: return HorologyMaterials.nickelPerlage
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

        // 6. KEYLESS WORKS & CALENDAR (Dial side — brightly lit from beneath!)
        let keyless = SCNNode()
        let stem = SCNNode(geometry: SCNCylinder(radius: 0.052, height: 1.55 * rScale))
        stem.geometry?.materials = [HorologyMaterials.polishedSteel]
        stem.eulerAngles = SCNVector3(0, 0, Float.pi / 2)
        stem.position = SCNVector3(1.52 * rf, 0, 0)
        keyless.addChildNode(stem)

        let crown = HorologyShapes.makeFlutedCrown(radius: 0.24, height: 0.22, mat: HorologyMaterials.goldWheel)
        crown.position = SCNVector3(2.34 * rf, 0, 0)
        keyless.addChildNode(crown)

        let clutch = HorologyShapes.makeWheelWithPinion(radius: 0.26 * rf, thickness: 0.12, teeth: 14, spokes: 0, rimMat: HorologyMaterials.polishedSteel, pinionRadius: 0.16 * rf, pinionTeeth: 10, pinionMat: HorologyMaterials.gunmetal)
        clutch.position = SCNVector3(1.06 * rf, 0.01, 0)
        keyless.addChildNode(clutch)

        let settingLever = HorologyShapes.makeCurvedBridge(length: 0.78 * rScale, width: 0.16, thickness: 0.055, mat: HorologyMaterials.gunmetal)
        settingLever.position = SCNVector3(0.95 * rf, 0.06, 0.34 * rf)
        settingLever.eulerAngles = SCNVector3(-Float.pi / 2, -0.30, 0)
        keyless.addChildNode(settingLever)

        let slScrew = HorologyShapes.makeSlottedScrew(radius: 0.062, shaftLen: 0.12, mat: HorologyMaterials.bluedSteel)
        slScrew.position = SCNVector3(1.18 * rf, 0.09, 0.28 * rf)
        keyless.addChildNode(slScrew)

        if caliber.layer3D.hasCalendar {
            let ring = SCNNode(geometry: SCNTube(innerRadius: 1.44 * rScale, outerRadius: 1.84 * rScale, height: 0.055))
            ring.geometry?.materials = [HorologyMaterials.dateRing]
            ring.position = SCNVector3(0, -0.11, 0)
            keyless.addChildNode(ring)
            for a in [0.4, 2.5, 4.6] {
                let sc = HorologyShapes.makeSlottedScrew(radius: 0.052, shaftLen: 0.10, mat: HorologyMaterials.polishedSteel)
                sc.position = SCNVector3(Float(cos(a)) * 1.30 * rf, -0.04, Float(sin(a)) * 1.30 * rf)
                keyless.addChildNode(sc)
            }
        }
        if caliber.layer3D.hasDayWheel {
            let day = HorologyShapes.makeWheelWithPinion(radius: 0.88 * rf, thickness: 0.045, teeth: 7, spokes: 4, rimMat: HorologyMaterials.gunmetal, pinionRadius: 0.24 * rf, pinionTeeth: 8, pinionMat: HorologyMaterials.goldWheel)
            day.position = SCNVector3(0, -0.03, 0)
            keyless.addChildNode(day)
        }
        if caliber.layer3D.hasGMTHand {
            let gmt = HorologyShapes.makeWheelWithPinion(radius: 0.62 * rf, thickness: 0.055, teeth: 24, spokes: 5, rimMat: HorologyMaterials.bluedSteel, pinionRadius: 0.20 * rf, pinionTeeth: 12, pinionMat: HorologyMaterials.goldWheel)
            gmt.position = SCNVector3(0, -0.16, 0)
            keyless.addChildNode(gmt)
        }
        register(.keylessCalendar, keyless, baseY: -0.50 * tf)

        // 5. MAINPLATE (Perlage satin + gold chamfer + dark barrel recess + jewels)
        let mainplate = SCNNode()
        let plate = SCNNode(geometry: SCNCylinder(radius: 1.94 * rScale, height: 0.24 * tScale))
        plate.geometry?.materials = [mainplateMat]
        mainplate.addChildNode(plate)

        let chamfer = SCNNode(geometry: SCNTorus(ringRadius: 1.92 * rScale, pipeRadius: 0.042))
        chamfer.geometry?.materials = [HorologyMaterials.goldWheel]
        chamfer.position = SCNVector3(0, 0.10 * tf, 0)
        mainplate.addChildNode(chamfer)

        let bottomChamfer = chamfer.clone()
        bottomChamfer.position = SCNVector3(0, -0.10 * tf, 0)
        mainplate.addChildNode(bottomChamfer)

        for a in [0.95, 2.25, 3.65, 5.15] {
            let cs = HorologyShapes.makeSlottedScrew(radius: 0.062, shaftLen: 0.14, mat: HorologyMaterials.polishedSteel)
            cs.position = SCNVector3(Float(cos(a)) * 1.72 * rf, 0.13 * tf, Float(sin(a)) * 1.72 * rf)
            mainplate.addChildNode(cs)
        }
        register(.mainplate, mainplate, baseY: 0.0)

        // 4. BARREL & MATHEMATICALLY INTERMESHING DUAL-GEAR TRAIN!
        let train = SCNNode()

        // Barrel positioned at distance = rBarrel + rCenterWheel so teeth interlock!
        let rBarrel: Float = 0.72 * rf
        let rCenter: Float = 0.50 * rf
        let rThird: Float = 0.36 * rf
        let rFourth: Float = 0.30 * rf
        let rEscape: Float = 0.24 * rf

        let barrel = SCNNode(geometry: SCNCylinder(radius: CGFloat(rBarrel), height: 0.24 * tScale))
        barrel.geometry?.materials = [HorologyMaterials.roseCopper]
        barrel.position = SCNVector3(-(rBarrel + rCenter) * 0.80, 0, -(rBarrel + rCenter) * 0.42)
        train.addChildNode(barrel)

        let ratchet = HorologyShapes.makeWheelWithPinion(radius: rBarrel * 0.74, thickness: 0.055, teeth: 28, spokes: 0, rimMat: HorologyMaterials.polishedSteel)
        ratchet.position = SCNVector3(barrel.position.x, 0.17 * tf, barrel.position.z)
        train.addChildNode(ratchet)
        let rScrew = HorologyShapes.makeSlottedScrew(radius: 0.088, shaftLen: 0.18, mat: HorologyMaterials.bluedSteel)
        rScrew.position = SCNVector3(barrel.position.x, 0.22 * tf, barrel.position.z)
        train.addChildNode(rScrew)

        // Center Wheel (origin) -> Third Wheel (d = rCenter + rThird) -> Fourth -> Escape!
        let centerWheel = HorologyShapes.makeWheelWithPinion(radius: rCenter, thickness: 0.06, teeth: 32, spokes: 5, rimMat: HorologyMaterials.goldWheel, pinionRadius: 0.14 * rf, pinionTeeth: 10)
        centerWheel.position = SCNVector3(0, 0.04, 0)
        train.addChildNode(centerWheel)

        let dCT = rCenter + rThird - 0.04 * rf
        let thirdWheel = HorologyShapes.makeWheelWithPinion(radius: rThird, thickness: 0.055, teeth: 24, spokes: 4, rimMat: HorologyMaterials.goldWheel, pinionRadius: 0.11 * rf, pinionTeeth: 8)
        thirdWheel.position = SCNVector3(dCT * 0.80, 0.06, dCT * 0.60)
        train.addChildNode(thirdWheel)

        let dTF = rThird + rFourth - 0.04 * rf
        let fourthWheel = HorologyShapes.makeWheelWithPinion(radius: rFourth, thickness: 0.05, teeth: 20, spokes: 4, rimMat: HorologyMaterials.roseCopper, pinionRadius: 0.095 * rf, pinionTeeth: 8)
        fourthWheel.position = SCNVector3(thirdWheel.position.x - dTF * 0.92, 0.05, thirdWheel.position.z + dTF * 0.39)
        train.addChildNode(fourthWheel)

        let dFE = rFourth + rEscape - 0.03 * rf
        let escapeWheel = HorologyShapes.makeWheelWithPinion(radius: rEscape, thickness: 0.045, teeth: 15, spokes: 3, rimMat: HorologyMaterials.polishedSteel, pinionRadius: 0.08 * rf, pinionTeeth: 7)
        escapeWheel.position = SCNVector3(fourthWheel.position.x + dFE * 0.85, 0.07, -0.68 * rf)
        train.addChildNode(escapeWheel)

        if animated {
            centerWheel.runAction(.repeatForever(.rotateBy(x: 0, y: CGFloat.pi * 2, z: 0, duration: 24)))
            thirdWheel.runAction(.repeatForever(.rotateBy(x: 0, y: -CGFloat.pi * 2, z: 0, duration: 16)))
            fourthWheel.runAction(.repeatForever(.rotateBy(x: 0, y: CGFloat.pi * 2, z: 0, duration: 11)))
            escapeWheel.runAction(.repeatForever(.rotateBy(x: 0, y: -CGFloat.pi * 2, z: 0, duration: 5.5)))
        }

        // Curved Geneva-striped Train Bridge + 3 individual blued screws + jewels
        let trainBridge = HorologyShapes.makeCurvedBridge(length: 1.50 * rScale, width: 0.64 * rScale, thickness: 0.10, mat: HorologyMaterials.rhodiumGeneva)
        trainBridge.position = SCNVector3(-0.08 * rf, 0.18 * tf, 0.22 * rf)
        trainBridge.eulerAngles = SCNVector3(-Float.pi / 2, 0.56, 0)
        train.addChildNode(trainBridge)

        for (sx, sz) in [(-0.56, -0.10), (0.42, 0.44), (-0.06, 0.26)] {
            let sc = HorologyShapes.makeSlottedScrew(radius: 0.068, shaftLen: 0.14, mat: HorologyMaterials.bluedSteel)
            sc.position = SCNVector3(Float(sx) * rf, 0.295 * tf, Float(sz) * rf)
            train.addChildNode(sc)
        }
        let tbJewel = HorologyShapes.makeJewel(radius: 0.088, rubyMat: HorologyMaterials.ruby, chatonMat: HorologyMaterials.goldWheel)
        tbJewel.position = SCNVector3(0.02 * rf, 0.29 * tf, 0.04 * rf)
        train.addChildNode(tbJewel)

        register(.geartrain, train, baseY: 0.34 * tf)

        // 3. PALLET FORK & CURVED BRIDGE
        let pallet = SCNNode()
        let fork = HorologyShapes.makeCurvedBridge(length: 0.56, width: 0.13, thickness: 0.05, mat: HorologyMaterials.polishedSteel)
        fork.position = SCNVector3(0.68 * rf, 0.0, -0.34 * rf)
        fork.eulerAngles = SCNVector3(-Float.pi / 2, 0.65, 0)
        pallet.addChildNode(fork)

        let stone1 = SCNNode(geometry: SCNBox(width: 0.09, height: 0.065, length: 0.048, chamferRadius: 0.008))
        stone1.geometry?.materials = [HorologyMaterials.ruby]
        stone1.position = SCNVector3(0.50 * rf, 0.03, -0.52 * rf)
        pallet.addChildNode(stone1)

        let stone2 = stone1.clone()
        stone2.position = SCNVector3(0.72 * rf, 0.03, -0.44 * rf)
        pallet.addChildNode(stone2)

        let pBridge = HorologyShapes.makeCurvedBridge(length: 0.72, width: 0.30, thickness: 0.085, mat: HorologyMaterials.gunmetal)
        pBridge.position = SCNVector3(0.76 * rf, 0.08, -0.32 * rf)
        pBridge.eulerAngles = SCNVector3(-Float.pi / 2, 0.65, 0)
        pallet.addChildNode(pBridge)

        let ps = HorologyShapes.makeSlottedScrew(radius: 0.064, shaftLen: 0.13, mat: HorologyMaterials.bluedSteel)
        ps.position = SCNVector3(0.96 * rf, 0.18, -0.20 * rf)
        pallet.addChildNode(ps)

        register(.pallet, pallet, baseY: 0.66 * tf)

        // 2. BALANCE COCK, GOLD POISE WHEEL & TRUE SPIRAL HAIRSPRING
        let balance = SCNNode()
        let balCenter = SCNVector3(0.84 * rf, 0, 0.24 * rf)
        let wheelGroup = SCNNode()
        wheelGroup.position = balCenter
        let balRim = SCNNode(geometry: SCNTorus(ringRadius: 0.68 * rScale, pipeRadius: 0.052))
        balRim.geometry?.materials = [HorologyMaterials.goldWheel]
        wheelGroup.addChildNode(balRim)
        for i in 0..<3 {
            let sp = SCNNode(geometry: SCNBox(width: 1.32 * rScale, height: 0.028, length: 0.052, chamferRadius: 0.01))
            sp.geometry?.materials = [HorologyMaterials.goldWheel]
            sp.eulerAngles = SCNVector3(0, Float(i) * Float.pi / 3.0, 0)
            wheelGroup.addChildNode(sp)
        }
        let spiral = HorologyShapes.makeSpiralHairspring(turns: 4.5, startR: 0.08 * rf, endR: 0.44 * rf, mat: HorologyMaterials.bluedSteel)
        spiral.position = SCNVector3(0, 0.055, 0)
        wheelGroup.addChildNode(spiral)

        if animated {
            let l = SCNAction.rotateBy(x: 0, y: 1.35, z: 0, duration: 0.26); l.timingMode = .easeInEaseOut
            let r = SCNAction.rotateBy(x: 0, y: -1.35, z: 0, duration: 0.26); r.timingMode = .easeInEaseOut
            wheelGroup.runAction(.repeatForever(.sequence([l, r])))
        }
        balance.addChildNode(wheelGroup)

        let cock = HorologyShapes.makeCurvedBridge(length: 1.04 * rScale, width: 0.34 * rScale, thickness: 0.10, mat: HorologyMaterials.rhodiumGeneva)
        cock.position = SCNVector3(1.06 * rf, 0.13, 0.24 * rf)
        balance.addChildNode(cock)

        let shock = HorologyShapes.makeJewel(radius: 0.14, rubyMat: HorologyMaterials.ruby, chatonMat: HorologyMaterials.goldWheel)
        shock.position = SCNVector3(balCenter.x, 0.24, balCenter.z)
        balance.addChildNode(shock)

        let cScrew = HorologyShapes.makeSlottedScrew(radius: 0.078, shaftLen: 0.16, mat: HorologyMaterials.bluedSteel)
        cScrew.position = SCNVector3(1.42 * rf, 0.25, 0.24 * rf)
        balance.addChildNode(cScrew)

        register(.balance, balance, baseY: 0.96 * tf)

        // 1. REAL CURVED SEMI-CIRCULAR AUTOMATIC ROTOR (Zero rectangular blocks!)
        if caliber.layer3D.hasRotor {
            let rotor = HorologyShapes.makeRealisticRotor(
                outerRadius: 1.88 * rScale,
                hubMat: HorologyMaterials.goldWheel,
                bladeMat: HorologyMaterials.rhodiumGeneva,
                rimMat: HorologyMaterials.gunmetal,
                steelMat: HorologyMaterials.polishedSteel,
                screwMat: HorologyMaterials.bluedSteel
            )
            if animated {
                let swA = SCNAction.rotateBy(x: 0, y: 1.0, z: 0, duration: 3.8); swA.timingMode = .easeInEaseOut
                let swB = SCNAction.rotateBy(x: 0, y: -1.0, z: 0, duration: 3.8); swB.timingMode = .easeInEaseOut
                rotor.runAction(.repeatForever(.sequence([swA, swB])))
            }
            register(.rotor, rotor, baseY: 1.32 * tf)
        }

        // 0. CHRONOGRAPH MODULE (Curved levers + control cam + blued screws)
        if caliber.layer3D.hasChronograph {
            let chrono = SCNNode()
            let lv1 = HorologyShapes.makeCurvedBridge(length: 1.48 * rScale, width: 0.20, thickness: 0.08, mat: HorologyMaterials.rhodiumGeneva)
            lv1.position = SCNVector3(-0.34 * rf, 0, 0.56 * rf)
            lv1.eulerAngles = SCNVector3(-Float.pi / 2, -0.45, 0)
            chrono.addChildNode(lv1)
            let lv2 = HorologyShapes.makeCurvedBridge(length: 1.18 * rScale, width: 0.17, thickness: 0.08, mat: HorologyMaterials.bluedSteel)
            lv2.position = SCNVector3(0.45 * rf, 0.05, 0.35 * rf)
            lv2.eulerAngles = SCNVector3(-Float.pi / 2, 0.72, 0)
            chrono.addChildNode(lv2)
            let cam = HorologyShapes.makeWheelWithPinion(radius: 0.34 * rf, thickness: 0.09, teeth: 8, spokes: 0, rimMat: HorologyMaterials.goldWheel)
            cam.position = SCNVector3(-0.15 * rf, 0.04, -0.40 * rf)
            chrono.addChildNode(cam)
            let s1 = HorologyShapes.makeSlottedScrew(radius: 0.068, shaftLen: 0.14, mat: HorologyMaterials.bluedSteel)
            s1.position = SCNVector3(-0.15 * rf, 0.10, -0.40 * rf)
            chrono.addChildNode(s1)
            register(.chronograph, chrono, baseY: 1.66 * tf)
        }

        return BuiltScene(scene: scene, layerNodes: layerNodes, basePositions: basePositions, nodeLayerMap: nodeLayerMap)
    }
}

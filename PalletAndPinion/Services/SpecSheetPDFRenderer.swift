import SwiftUI
import UIKit

/// Generates a tight, manufacturer-style printable white-paper PDF specification sheet
/// (US Letter 612 x 792 pt) — includes our real exploded 3D CAD diagram, labeled sub-assembly
/// callouts, technical specs, lubrication guide, and full parts list with reference numbers!
enum SpecSheetPDFRenderer {
    static func render(caliber: Caliber, explodedImage: UIImage?) -> URL? {
        let pageW: CGFloat = 612
        let pageH: CGFloat = 792
        let margin: CGFloat = 34
        let contentW = pageW - margin * 2
        let bounds = CGRect(x: 0, y: 0, width: pageW, height: pageH)

        let ink = UIColor(red: 0.08, green: 0.08, blue: 0.08, alpha: 1.0)
        let muted = UIColor(red: 0.34, green: 0.33, blue: 0.30, alpha: 1.0)
        let brass = UIColor(red: 0.48, green: 0.36, blue: 0.13, alpha: 1.0)
        let ruleCol = UIColor(red: 0.78, green: 0.74, blue: 0.65, alpha: 1.0)
        let stripeBg = UIColor(red: 0.955, green: 0.945, blue: 0.922, alpha: 1.0)
        let headerBg = UIColor(red: 0.12, green: 0.19, blue: 0.16, alpha: 1.0)

        let renderer = UIGraphicsPDFRenderer(bounds: bounds)
        let safeID = caliber.id.replacingOccurrences(of: "/", with: "-")
        let outURL = FileManager.default.temporaryDirectory.appendingPathComponent("WatchBench-\(safeID)-SpecSheet.pdf")

        let data = renderer.pdfData { ctx in
            // Helper: draw header band on any page
            func drawHeader(pageTitle: String, pageNum: Int) -> CGFloat {
                let barH: CGFloat = 46
                headerBg.setFill()
                UIRectFill(CGRect(x: 0, y: 0, width: pageW, height: barH))

                let eyebrowAttrs: [NSAttributedString.Key: Any] = [
                    .font: UIFont.monospacedSystemFont(ofSize: 7.5, weight: .semibold),
                    .foregroundColor: UIColor(red: 0.87, green: 0.76, blue: 0.50, alpha: 1.0)
                ]
                "WATCHBENCH · TECHNICAL COMMUNICATION".draw(at: CGPoint(x: margin, y: 10), withAttributes: eyebrowAttrs)

                let titleAttrs: [NSAttributedString.Key: Any] = [
                    .font: UIFont(name: "Georgia-Bold", size: 15) ?? UIFont.systemFont(ofSize: 15, weight: .bold),
                    .foregroundColor: UIColor.white
                ]
                caliber.name.draw(at: CGPoint(x: margin, y: 21), withAttributes: titleAttrs)

                let rightAttrs: [NSAttributedString.Key: Any] = [
                    .font: UIFont.monospacedSystemFont(ofSize: 8.5, weight: .semibold),
                    .foregroundColor: UIColor.white.withAlphaComponent(0.9)
                ]
                let rightStr = "\(pageTitle)  ·  P.\(pageNum)"
                let rSize = rightStr.size(withAttributes: rightAttrs)
                rightStr.draw(at: CGPoint(x: pageW - margin - rSize.width, y: 25), withAttributes: rightAttrs)

                brass.setFill()
                UIRectFill(CGRect(x: 0, y: barH, width: pageW, height: 2.2))
                return barH + 14
            }

            func drawFooter() {
                ruleCol.setStroke()
                let p = UIBezierPath()
                p.move(to: CGPoint(x: margin, y: pageH - 28))
                p.addLine(to: CGPoint(x: pageW - margin, y: pageH - 28))
                p.lineWidth = 0.6
                p.stroke()
                let footAttrs: [NSAttributedString.Key: Any] = [
                    .font: UIFont.monospacedSystemFont(ofSize: 6.8, weight: .regular),
                    .foregroundColor: muted
                ]
                caliber.compatibilityNote.draw(in: CGRect(x: margin, y: pageH - 23, width: contentW, height: 14), withAttributes: footAttrs)
            }

            // -----------------------------------------------------------------
            // PAGE 1: Manufacturer Spec Grid + Exploded 3D CAD View + Legend
            // -----------------------------------------------------------------
            ctx.beginPage()
            var y = drawHeader(pageTitle: "SPECIFICATION & EXPLODED VIEW", pageNum: 1)

            // Tight 5-column × 2-row technical specification matrix
            let specs: [(String, String)] = [
                ("DIAMETER", caliber.specs.diameterMM),
                ("HEIGHT", caliber.specs.heightMM),
                ("JEWELS", "\(caliber.specs.jewels)"),
                ("FREQUENCY", "\(caliber.specs.vph) vph (\(caliber.specs.frequencyHz))"),
                ("POWER RESERVE", caliber.specs.powerReserveHours),
                ("LIFT ANGLE", "\(caliber.specs.liftAngleDeg)°"),
                ("STEM TAP", caliber.specs.stemTap),
                ("SCREWS", "~\(caliber.specs.screwCountApprox)"),
                ("HACKING", caliber.specs.hacking ? "Yes" : "No"),
                ("HAND-WIND", caliber.specs.handWinding ? "Yes" : "No")
            ]
            let cols = 5
            let cellW = contentW / CGFloat(cols)
            let cellH: CGFloat = 29
            for (idx, item) in specs.enumerated() {
                let c = idx % cols
                let r = idx / cols
                let rect = CGRect(x: margin + CGFloat(c) * cellW, y: y + CGFloat(r) * cellH, width: cellW, height: cellH)
                if r == 0 { stripeBg.setFill(); UIRectFill(rect) }
                ruleCol.setStroke()
                UIRectFrame(rect)
                item.0.draw(at: CGPoint(x: rect.minX + 5, y: rect.minY + 4), withAttributes: [
                    .font: UIFont.monospacedSystemFont(ofSize: 6.2, weight: .bold),
                    .foregroundColor: brass
                ])
                item.1.draw(in: CGRect(x: rect.minX + 5, y: rect.minY + 13, width: cellW - 8, height: 14), withAttributes: [
                    .font: UIFont.monospacedSystemFont(ofSize: 8.6, weight: .semibold),
                    .foregroundColor: ink
                ])
            }
            y += cellH * 2 + 12

            // Concise summary line
            let sumAttrs: [NSAttributedString.Key: Any] = [
                .font: UIFont.systemFont(ofSize: 8.4, weight: .regular),
                .foregroundColor: muted
            ]
            let sumBox = CGRect(x: margin, y: y, width: contentW, height: 34)
            caliber.summary.draw(in: sumBox, withAttributes: sumAttrs)
            y += 38

            // Real Exploded CAD Diagram Frame (white paper, crisp antique-brass border!)
            let imgBoxH: CGFloat = 330
            let imgRect = CGRect(x: margin, y: y, width: contentW, height: imgBoxH)
            UIColor.white.setFill()
            UIRectFill(imgRect)
            ruleCol.setStroke()
            let framePath = UIBezierPath(rect: imgRect)
            framePath.lineWidth = 0.9
            framePath.stroke()

            let drawImg = explodedImage ?? UIImage(named: CaliberHeroArt.imageName(for: caliber))
            if let img = drawImg {
                let aspect = img.size.width / max(img.size.height, 1)
                var drawW = contentW - 14
                var drawH = drawW / aspect
                if drawH > imgBoxH - 22 {
                    drawH = imgBoxH - 22
                    drawW = drawH * aspect
                }
                let ix = imgRect.midX - drawW * 0.5
                let iy = imgRect.midY - drawH * 0.5 + 4
                img.draw(in: CGRect(x: ix, y: iy, width: drawW, height: drawH))
            }
            "FIG. 1 — EXPLODED ASSEMBLY (WATCHBENCH 3D CAD)".draw(at: CGPoint(x: imgRect.minX + 8, y: imgRect.minY + 6), withAttributes: [
                .font: UIFont.monospacedSystemFont(ofSize: 7.0, weight: .bold),
                .foregroundColor: brass
            ])
            y += imgBoxH + 12

            // Numbered Sub-Assembly Callout Legend (2 columns, tight!)
            "ASSEMBLY GROUPS & KEY PART NUMBERS".draw(at: CGPoint(x: margin, y: y), withAttributes: [
                .font: UIFont.monospacedSystemFont(ofSize: 7.8, weight: .bold),
                .foregroundColor: brass
            ])
            y += 13

            let subs = SubAssemblyID.allCases.sorted { $0.defaultOrderIndex < $1.defaultOrderIndex }
                .filter { s in caliber.parts.contains { $0.subAssembly == s } }
            let legColW = (contentW - 14) * 0.5
            for (i, sub) in subs.enumerated() {
                let col = i % 2
                let row = i / 2
                let lx = margin + CGFloat(col) * (legColW + 14)
                let ly = y + CGFloat(row) * 26
                let items = caliber.parts.filter { $0.subAssembly == sub }
                let refs = items.prefix(4).map(\.referenceCode).filter { !$0.isEmpty }.joined(separator: ", ")

                let badge = CGRect(x: lx, y: ly + 1, width: 15, height: 15)
                headerBg.setFill()
                UIBezierPath(ovalIn: badge).fill()
                "\(i + 1)".draw(in: badge.offsetBy(dx: 0, dy: 2.5), withAttributes: [
                    .font: UIFont.monospacedSystemFont(ofSize: 7.5, weight: .bold),
                    .foregroundColor: UIColor.white,
                    .paragraphStyle: {
                        let ps = NSMutableParagraphStyle(); ps.alignment = .center; return ps
                    }()
                ])
                "\(sub.displayName) (\(items.count) entries)".draw(at: CGPoint(x: lx + 20, y: ly), withAttributes: [
                    .font: UIFont.systemFont(ofSize: 7.8, weight: .bold),
                    .foregroundColor: ink
                ])
                (refs.isEmpty ? "See full parts list →" : "Refs: \(refs)").draw(
                    in: CGRect(x: lx + 20, y: ly + 10.5, width: legColW - 22, height: 12),
                    withAttributes: [
                        .font: UIFont.monospacedSystemFont(ofSize: 6.6, weight: .regular),
                        .foregroundColor: muted
                    ]
                )
            }
            y += CGFloat((subs.count + 1) / 2) * 26 + 10

            // Compact Lubrication & Cleaning Key Box
            let oilRect = CGRect(x: margin, y: y, width: contentW, height: 74)
            stripeBg.setFill(); UIRectFill(oilRect)
            ruleCol.setStroke(); UIRectFrame(oilRect)
            "LUBRICATION & CLEANING NOTES".draw(at: CGPoint(x: oilRect.minX + 8, y: oilRect.minY + 6), withAttributes: [
                .font: UIFont.monospacedSystemFont(ofSize: 7.2, weight: .bold),
                .foregroundColor: brass
            ])
            let oilLines = [
                "• 9010 (light): Balance cap jewels, escape, 4th & 3rd wheel pivots (dry hairspring!).",
                "• 9415 (grease): Pallet fork ruby impulse stones ONLY — NO ultrasonic (shellac!).",
                "• HP-1300 / 9504: Barrel arbor, keyless works, cannon pinion, chrono levers.",
                "• 8200 / 8217: Mainspring coils (8200) & auto barrel wall braking grease (8217).",
                "• Printed dials, date rings & day discs: dry Rodico / air bulb only."
            ]
            for (k, ln) in oilLines.enumerated() {
                ln.draw(at: CGPoint(x: oilRect.minX + 8, y: oilRect.minY + 19 + CGFloat(k) * 10.2), withAttributes: [
                    .font: UIFont.systemFont(ofSize: 7.2, weight: .regular),
                    .foregroundColor: ink
                ])
            }
            drawFooter()

            // -----------------------------------------------------------------
            // PAGE 2+: Tight Manufacturer-Style Parts List (1:1 w/ caliber.parts)
            // -----------------------------------------------------------------
            let colWidths: [CGFloat] = [56, 152, 68, 24, 96, 84, 64] // total = 544 == contentW!
            let colTitles = ["REF #", "PART NAME", "GROUP", "QTY", "DIMS / NOTE", "OIL", "CLEAN"]

            func drawTableHeader(at topY: CGFloat) -> CGFloat {
                let h: CGFloat = 16
                headerBg.setFill()
                UIRectFill(CGRect(x: margin, y: topY, width: contentW, height: h))
                var cx = margin
                for (i, t) in colTitles.enumerated() {
                    t.draw(at: CGPoint(x: cx + 3, y: topY + 3.5), withAttributes: [
                        .font: UIFont.monospacedSystemFont(ofSize: 6.6, weight: .bold),
                        .foregroundColor: UIColor.white
                    ])
                    cx += colWidths[i]
                }
                return topY + h
            }

            let orderedParts = caliber.parts.sorted {
                if $0.subAssembly.defaultOrderIndex != $1.subAssembly.defaultOrderIndex {
                    return $0.subAssembly.defaultOrderIndex < $1.subAssembly.defaultOrderIndex
                }
                return $0.referenceCode < $1.referenceCode
            }

            var pageNum = 2
            ctx.beginPage()
            var ty = drawHeader(pageTitle: "PARTS LIST (\(orderedParts.count) ENTRIES · \(orderedParts.reduce(0){$0+$1.quantity}) PCS)", pageNum: pageNum)
            ty = drawTableHeader(at: ty)

            for (rowIdx, part) in orderedParts.enumerated() {
                let rowH: CGFloat = 15.5
                if ty + rowH > pageH - 40 {
                    drawFooter()
                    pageNum += 1
                    ctx.beginPage()
                    ty = drawHeader(pageTitle: "PARTS LIST (CONT.)", pageNum: pageNum)
                    ty = drawTableHeader(at: ty)
                }
                let rRect = CGRect(x: margin, y: ty, width: contentW, height: rowH)
                if rowIdx % 2 == 1 { stripeBg.setFill(); UIRectFill(rRect) }
                ruleCol.setStroke()
                let bp = UIBezierPath()
                bp.move(to: CGPoint(x: margin, y: rRect.maxY))
                bp.addLine(to: CGPoint(x: margin + contentW, y: rRect.maxY))
                bp.lineWidth = 0.35
                bp.stroke()

                let cleanShort: String = {
                    switch part.cleaningRule {
                    case .ultrasonicSafe: return "Ultrasonic"
                    case .fineMeshBasket: return "Fine Basket"
                    case .handCleanOnly: return "HAND ONLY"
                    }
                }()
                let vals = [
                    part.referenceCode,
                    part.name,
                    part.subAssembly.shortName,
                    "×\(part.quantity)",
                    part.dimensions ?? "—",
                    part.oilType,
                    cleanShort
                ]
                var cx = margin
                for (i, v) in vals.enumerated() {
                    let isHand = (i == 6 && part.cleaningRule == .handCleanOnly)
                    let f: UIFont = (i == 0 || i == 3)
                        ? UIFont.monospacedSystemFont(ofSize: 6.5, weight: .semibold)
                        : UIFont.systemFont(ofSize: 6.4, weight: isHand ? .bold : .regular)
                    let col: UIColor = isHand ? UIColor(red: 0.62, green: 0.12, blue: 0.20, alpha: 1.0) : ink
                    let ps = NSMutableParagraphStyle()
                    ps.lineBreakMode = .byTruncatingTail
                    v.draw(in: CGRect(x: cx + 3, y: ty + 3.5, width: colWidths[i] - 5, height: rowH - 4), withAttributes: [
                        .font: f,
                        .foregroundColor: col,
                        .paragraphStyle: ps
                    ])
                    cx += colWidths[i]
                }
                ty += rowH
            }
            drawFooter()
        }

        do {
            try data.write(to: outURL, options: .atomic)
            return outURL
        } catch {
            return nil
        }
    }
}

/// Reusable UIKit share/AirPrint sheet for SwiftUI.
struct PDFShareSheet: UIViewControllerRepresentable {
    let url: URL
    func makeUIViewController(context: Context) -> UIActivityViewController {
        UIActivityViewController(activityItems: [url], applicationActivities: nil)
    }
    func updateUIViewController(_ uiViewController: UIActivityViewController, context: Context) {}
}

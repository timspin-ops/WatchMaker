import SwiftUI
import CoreHaptics

enum BenchTheme {
    // Heritage Atelier Palette (Bergeon #6808 green felt + antique brass + warm ivory)
    static let obsidian = Color(red: 0.086, green: 0.137, blue: 0.114)      // #16231D deep Bergeon felt
    static let slateDeep = Color(red: 0.122, green: 0.188, blue: 0.157)     // #1F3028 elevated mat card
    static let slateSurface = Color(red: 0.161, green: 0.243, blue: 0.204)  // #293E34 recessed tool tray
    static let slateBorder = Color(red: 0.773, green: 0.635, blue: 0.365).opacity(0.30) // Antique brass hairline

    // Crisp Warm Ivory & Sage-Pewter Inks (14.1:1 & 7.2:1 contrast)
    static let pearl = Color(red: 0.961, green: 0.937, blue: 0.886)         // #F5EFE2 warm ivory
    static let pewter = Color(red: 0.706, green: 0.737, blue: 0.675)        // #B4BCAC sage-pewter

    // Dark Espresso-Pine Ink for text sitting ON bright brass / emerald / ruby buttons (7.0:1 contrast)
    static let onAccent = Color(red: 0.078, green: 0.122, blue: 0.102)      // #141F1A

    // WebGL 3D Bench Mat Backdrop
    static let benchMat = Color(red: 0.118, green: 0.188, blue: 0.157)      // #1E3028

    // Antique Brass & Horological Accents
    static let brass = Color(red: 0.773, green: 0.635, blue: 0.365)         // #C5A25D
    static let brassBright = Color(red: 0.875, green: 0.761, blue: 0.498)   // #DFC27F
    static let brassDim = Color(red: 0.561, green: 0.431, blue: 0.196)      // #8F6E32

    static let ruby = Color(red: 0.898, green: 0.478, blue: 0.525)          // #E57A86
    static let bluedSteel = Color(red: 0.478, green: 0.635, blue: 0.831)    // #7AA2D4
    static let emerald = Color(red: 0.345, green: 0.659, blue: 0.510)       // #58A882
    static let amberWarn = Color(red: 0.894, green: 0.663, blue: 0.322)     // #E4A952

    static let brassGradient = LinearGradient(
        colors: [brassBright, brass, brassDim],
        startPoint: .topLeading,
        endPoint: .bottomTrailing
    )

    static let cardFill = LinearGradient(
        colors: [
            Color.white.opacity(0.055),
            Color.black.opacity(0.12)
        ],
        startPoint: .topLeading,
        endPoint: .bottomTrailing
    )

    static func displayTitle(_ size: CGFloat, weight: Font.Weight = .semibold) -> Font {
        .system(size: size, weight: weight, design: .serif)
    }

    static func monoSpec(_ size: CGFloat, weight: Font.Weight = .medium) -> Font {
        .system(size: size, weight: weight, design: .monospaced).monospacedDigit()
    }
}

struct GlassCardModifier: ViewModifier {
    var cornerRadius: CGFloat = 10
    var borderColor: Color = BenchTheme.slateBorder

    func body(content: Content) -> some View {
        content
            .background(
                RoundedRectangle(cornerRadius: cornerRadius, style: .continuous)
                    .fill(BenchTheme.slateDeep)
                    .overlay(
                        RoundedRectangle(cornerRadius: cornerRadius, style: .continuous)
                            .fill(BenchTheme.cardFill)
                    )
                    .overlay(
                        RoundedRectangle(cornerRadius: cornerRadius, style: .continuous)
                            .stroke(borderColor, lineWidth: 0.8)
                    )
            )
            .shadow(color: Color.black.opacity(0.24), radius: 6, y: 3)
    }
}

/// Deep Bergeon #6808 green felt bench-mat backdrop with subtle vignette & drafting rules.
struct BenchBackdropModifier: ViewModifier {
    func body(content: Content) -> some View {
        content
            .scrollContentBackground(.hidden)
            .background {
                ZStack {
                    RadialGradient(
                        colors: [
                            Color(red: 0.133, green: 0.212, blue: 0.176),
                            BenchTheme.obsidian,
                            Color(red: 0.059, green: 0.094, blue: 0.078)
                        ],
                        center: .init(x: 0.5, y: 0.28),
                        startRadius: 20,
                        endRadius: 560
                    )
                    Canvas { ctx, size in
                        let step: CGFloat = 32
                        let lineCol = BenchTheme.brass.opacity(0.045)
                        var path = Path()
                        var x: CGFloat = 0
                        while x <= size.width {
                            path.move(to: CGPoint(x: x, y: 0))
                            path.addLine(to: CGPoint(x: x, y: size.height))
                            x += step
                        }
                        var y: CGFloat = 0
                        while y <= size.height {
                            path.move(to: CGPoint(x: 0, y: y))
                            path.addLine(to: CGPoint(x: size.width, y: y))
                            y += step
                        }
                        ctx.stroke(path, with: .color(lineCol), lineWidth: 0.5)
                    }
                }
                .ignoresSafeArea()
            }
    }
}

extension View {
    func benchCard(cornerRadius: CGFloat = 10, border: Color = BenchTheme.slateBorder) -> some View {
        modifier(GlassCardModifier(cornerRadius: cornerRadius, borderColor: border))
    }

    func benchBackdrop() -> some View {
        modifier(BenchBackdropModifier())
    }
}

final class HapticsManager {
    static let shared = HapticsManager()
    private var engine: CHHapticEngine?

    private init() {
        prepareEngine()
    }

    private func prepareEngine() {
        guard CHHapticEngine.capabilitiesForHardware().supportsHaptics else { return }
        do {
            let e = try CHHapticEngine()
            e.playsHapticsOnly = true
            e.resetHandler = { [weak self] in
                try? self?.engine?.start()
            }
            try e.start()
            engine = e
        } catch {
            engine = nil
        }
    }

    func detent(intensity: Float = 0.5, sharpness: Float = 0.7) {
        let gen = UIImpactFeedbackGenerator(style: intensity > 0.65 ? .medium : .light)
        gen.impactOccurred(intensity: CGFloat(intensity))
    }

    func doubleClick() {
        let gen = UIImpactFeedbackGenerator(style: .medium)
        gen.impactOccurred()
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.08) {
            UIImpactFeedbackGenerator(style: .rigid).impactOccurred(intensity: 0.65)
        }
    }

    func warning() {
        UINotificationFeedbackGenerator().notificationOccurred(.warning)
    }
}

import SwiftUI
import CoreHaptics

enum BenchTheme {
    // Classic Swiss Watchmaker's Bench Palette
    // Warm parchment drafting paper, ivory index cards, antique brass,
    // Bergeon #6808 green bench mat, heat-blued steel & ruby jewel accents.
    static let obsidian = Color(red: 0.945, green: 0.918, blue: 0.863)      // Warm parchment bench canvas (#F1EADC)
    static let slateDeep = Color(red: 0.980, green: 0.969, blue: 0.941)     // Crisp ivory technical card (#FAF7F0)
    static let slateSurface = Color(red: 0.898, green: 0.863, blue: 0.796)  // Warm linen tray/pill fill (#E5DCCB)
    static let slateBorder = Color(red: 0.44, green: 0.36, blue: 0.25).opacity(0.28) // Engraved hairline rule

    // Primary & Secondary Inks (high contrast on parchment)
    static let pearl = Color(red: 0.114, green: 0.098, blue: 0.078)         // Deep espresso ink (#1D1914)
    static let pewter = Color(red: 0.349, green: 0.314, blue: 0.263)        // Warm slate-graphite (#595043)

    // Warm Ivory Ink for text sitting ON solid brass / green / ruby / blued-steel fills
    static let onAccent = Color(red: 0.988, green: 0.976, blue: 0.949)

    // Watchmaker Bench Mat (dark sage-slate backdrop strictly behind gleaming 3D steel movements!)
    static let benchMat = Color(red: 0.149, green: 0.204, blue: 0.180)      // #26342E Bergeon mat green-slate

    // Burnished Antique Brass & Horology Accents
    static let brass = Color(red: 0.561, green: 0.400, blue: 0.145)         // Antique brass (#8F6625)
    static let brassBright = Color(red: 0.690, green: 0.510, blue: 0.196)   // Brushed gold-brass (#B08232)
    static let brassDim = Color(red: 0.412, green: 0.294, blue: 0.106)      // Deep bronze (#694B1B)

    // Authentic Semantic Horology Colors
    static let ruby = Color(red: 0.620, green: 0.118, blue: 0.196)          // Synthetic corundum ruby (#9E1E32)
    static let bluedSteel = Color(red: 0.106, green: 0.259, blue: 0.471)    // Heat-blued screw steel (#1B4278)
    static let emerald = Color(red: 0.141, green: 0.325, blue: 0.251)       // Bergeon bench-mat green (#245340)
    static let amberWarn = Color(red: 0.651, green: 0.369, blue: 0.078)     // Moebius oil amber (#A65E14)

    static let brassGradient = LinearGradient(
        colors: [brassBright, brass, brassDim],
        startPoint: .topLeading,
        endPoint: .bottomTrailing
    )

    static let cardFill = LinearGradient(
        colors: [
            Color.white.opacity(0.65),
            Color.white.opacity(0.20)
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
                            .stroke(borderColor, lineWidth: 0.9)
                    )
            )
            .shadow(color: Color(red: 0.20, green: 0.15, blue: 0.09).opacity(0.06), radius: 5, y: 2)
    }
}

/// Tactile warm watchmaker drafting-paper & subtle millimeter-rule mat backdrop.
struct BenchBackdropModifier: ViewModifier {
    func body(content: Content) -> some View {
        content
            .scrollContentBackground(.hidden)
            .background {
                ZStack {
                    LinearGradient(
                        colors: [
                            Color(red: 0.957, green: 0.933, blue: 0.886),
                            BenchTheme.obsidian,
                            Color(red: 0.918, green: 0.882, blue: 0.816)
                        ],
                        startPoint: .topLeading,
                        endPoint: .bottomTrailing
                    )
                    // Subtle drafting-mat millimeter grid lines (authentic watchmaker bench feel!)
                    Canvas { ctx, size in
                        let step: CGFloat = 28
                        let lineCol = Color(red: 0.42, green: 0.35, blue: 0.24).opacity(0.065)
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
                        ctx.stroke(path, with: .color(lineCol), lineWidth: 0.6)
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

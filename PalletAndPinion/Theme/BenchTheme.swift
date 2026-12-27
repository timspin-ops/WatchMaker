import SwiftUI
import CoreHaptics

enum BenchTheme {
    // Obsidian & Brushed Slate Palette
    static let obsidian = Color(red: 0.063, green: 0.071, blue: 0.082)
    static let slateDeep = Color(red: 0.090, green: 0.102, blue: 0.118)
    static let slateSurface = Color(red: 0.125, green: 0.137, blue: 0.161)
    static let slateBorder = Color.white.opacity(0.09)

    // Warm Champagne Brass & Accents
    static let brass = Color(red: 0.847, green: 0.706, blue: 0.435)
    static let brassBright = Color(red: 0.945, green: 0.835, blue: 0.592)
    static let brassDim = Color(red: 0.635, green: 0.518, blue: 0.302)
    static let pearl = Color(red: 0.953, green: 0.941, blue: 0.914)
    static let pewter = Color(red: 0.651, green: 0.678, blue: 0.718)

    // Semantic Horology Colors
    static let ruby = Color(red: 0.835, green: 0.243, blue: 0.322)
    static let bluedSteel = Color(red: 0.286, green: 0.529, blue: 0.863)
    static let emerald = Color(red: 0.278, green: 0.737, blue: 0.561)
    static let amberWarn = Color(red: 0.933, green: 0.620, blue: 0.239)

    static let brassGradient = LinearGradient(
        colors: [brassBright, brass, brassDim],
        startPoint: .topLeading,
        endPoint: .bottomTrailing
    )

    static let cardFill = LinearGradient(
        colors: [
            Color.white.opacity(0.075),
            Color.white.opacity(0.032)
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
    var cornerRadius: CGFloat = 18
    var borderColor: Color = BenchTheme.slateBorder

    func body(content: Content) -> some View {
        content
            .background(
                RoundedRectangle(cornerRadius: cornerRadius, style: .continuous)
                    .fill(BenchTheme.slateDeep.opacity(0.72))
                    .overlay(
                        RoundedRectangle(cornerRadius: cornerRadius, style: .continuous)
                            .fill(BenchTheme.cardFill)
                    )
                    .overlay(
                        RoundedRectangle(cornerRadius: cornerRadius, style: .continuous)
                            .stroke(borderColor, lineWidth: 0.85)
                    )
            )
    }
}

struct BenchBackdropModifier: ViewModifier {
    func body(content: Content) -> some View {
        content
            .scrollContentBackground(.hidden)
            .background {
                ZStack {
                    BenchTheme.obsidian
                    Image("BenchBackdrop")
                        .resizable()
                        .scaledToFill()
                        .opacity(0.55)
                    LinearGradient(
                        colors: [
                            BenchTheme.obsidian.opacity(0.45),
                            BenchTheme.obsidian.opacity(0.65),
                            BenchTheme.obsidian.opacity(0.92)
                        ],
                        startPoint: .top,
                        endPoint: .bottom
                    )
                }
                .ignoresSafeArea()
            }
    }
}

extension View {
    func benchCard(cornerRadius: CGFloat = 18, border: Color = BenchTheme.slateBorder) -> some View {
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
            self.engine = e
        } catch {
            self.engine = nil
        }
    }

    func detent(intensity: Float = 0.55, sharpness: Float = 0.72) {
        if let engine {
            do {
                let event = CHHapticEvent(
                    eventType: .hapticTransient,
                    parameters: [
                        CHHapticEventParameter(parameterID: .hapticIntensity, value: intensity),
                        CHHapticEventParameter(parameterID: .hapticSharpness, value: sharpness)
                    ],
                    relativeTime: 0
                )
                let pattern = try CHHapticPattern(events: [event], parameters: [])
                let player = try engine.makePlayer(with: pattern)
                try player.start(atTime: 0)
                return
            } catch {
                // Fallback below
            }
        }
        let gen = UIImpactFeedbackGenerator(style: .light)
        gen.impactOccurred(intensity: CGFloat(intensity))
    }

    func doubleClick() {
        guard CHHapticEngine.capabilitiesForHardware().supportsHaptics, let engine else {
            let gen = UINotificationFeedbackGenerator()
            gen.notificationOccurred(.success)
            return
        }
        do {
            let e1 = CHHapticEvent(
                eventType: .hapticTransient,
                parameters: [
                    CHHapticEventParameter(parameterID: .hapticIntensity, value: 0.45),
                    CHHapticEventParameter(parameterID: .hapticSharpness, value: 0.8)
                ],
                relativeTime: 0
            )
            let e2 = CHHapticEvent(
                eventType: .hapticTransient,
                parameters: [
                    CHHapticEventParameter(parameterID: .hapticIntensity, value: 0.85),
                    CHHapticEventParameter(parameterID: .hapticSharpness, value: 0.65)
                ],
                relativeTime: 0.085
            )
            let pattern = try CHHapticPattern(events: [e1, e2], parameters: [])
            let player = try engine.makePlayer(with: pattern)
            try player.start(atTime: 0)
        } catch {
            let gen = UIImpactFeedbackGenerator(style: .medium)
            gen.impactOccurred()
        }
    }

    func warning() {
        let gen = UINotificationFeedbackGenerator()
        gen.notificationOccurred(.warning)
    }
}

import SwiftUI

/// Dedicated zero-ScrollView full-screen CAD explorer so Orbit, Move/Pan, Pinch-Zoom,
/// Explode/De-Explode, Hide Weight & Gravity Swing work effortlessly with zero page scrolling!
struct FullScreenCADExplorerView: View {
    let caliber: Caliber
    let modelFileName: String
    @State private var explodeAmount: Double
    @State private var showRotor: Bool
    private let highlightSubAssembly: String?
    private let initialPreset: String
    @State private var selectedPart: String? = nil
    @State private var resetToken: Int = 0
    @StateObject private var gravity = RotorGravityMonitor()
    @Environment(\.dismiss) private var dismiss

    init(
        caliber: Caliber,
        modelFileName: String,
        explodeAmount: Double,
        showRotor: Bool,
        highlightSubAssembly: String? = nil,
        preset: String? = nil
    ) {
        self.caliber = caliber
        self.modelFileName = modelFileName
        self._explodeAmount = State(initialValue: explodeAmount)
        self._showRotor = State(initialValue: showRotor)
        self.highlightSubAssembly = highlightSubAssembly
        self.initialPreset = preset ?? (explodeAmount > 0.35 ? "hero34" : "overhead")
    }

    private var hasRotor: Bool {
        WatchGLBViewer.hasAutomaticRotor(for: caliber.id)
    }

    var body: some View {
        ZStack {
            BenchTheme.benchMat.ignoresSafeArea()

            WatchGLBViewer(
                modelFileName: modelFileName,
                explodeAmount: explodeAmount,
                showRotor: showRotor,
                highlightSubAssembly: highlightSubAssembly,
                preset: initialPreset,
                resetToken: resetToken,
                rotorAngleRad: (hasRotor && gravity.isEnabled && showRotor) ? gravity.angleRadians : nil,
                onSelectPart: { name in selectedPart = name }
            )
            .ignoresSafeArea()

            VStack(spacing: 10) {
                HStack(spacing: 8) {
                    VStack(alignment: .leading, spacing: 2) {
                        Text(caliber.name)
                            .font(BenchTheme.displayTitle(20))
                            .foregroundStyle(BenchTheme.onAccent)
                        Text(WatchGLBViewer.badgeTitle(for: caliber.id))
                            .font(BenchTheme.monoSpec(8.5, weight: .bold))
                            .foregroundStyle(Color(red: 0.94, green: 0.84, blue: 0.59))
                    }
                    Spacer()
                    Button {
                        HapticsManager.shared.detent(intensity: 0.4)
                        dismiss()
                    } label: {
                        Image(systemName: "xmark")
                            .font(.subheadline.weight(.bold))
                            .foregroundStyle(BenchTheme.onAccent)
                            .padding(10)
                            .background(Color.black.opacity(0.42), in: Circle())
                    }
                    .buttonStyle(.plain)
                }

                HStack(spacing: 8) {
                    if hasRotor {
                        Button {
                            HapticsManager.shared.detent(intensity: 0.4)
                            showRotor.toggle()
                        } label: {
                            Label(showRotor ? "Hide Weight" : "Show Weight", systemImage: showRotor ? "eye.slash" : "eye")
                                .font(BenchTheme.monoSpec(9.5, weight: .bold))
                                .foregroundStyle(showRotor ? BenchTheme.onAccent : BenchTheme.pearl)
                                .padding(.horizontal, 10)
                                .padding(.vertical, 6)
                                .background(showRotor ? BenchTheme.brass : BenchTheme.slateSurface, in: Capsule())
                        }
                        .buttonStyle(.plain)

                        Button {
                            HapticsManager.shared.detent(intensity: 0.4)
                            gravity.setEnabled(!gravity.isEnabled)
                        } label: {
                            Label(gravity.isEnabled ? "Tilt Swing On" : "Tilt Swing Off", systemImage: "gyroscope")
                                .font(BenchTheme.monoSpec(9.5, weight: .bold))
                                .foregroundStyle(gravity.isEnabled ? BenchTheme.onAccent : BenchTheme.pearl)
                                .padding(.horizontal, 10)
                                .padding(.vertical, 6)
                                .background(gravity.isEnabled ? BenchTheme.emerald : BenchTheme.slateSurface, in: Capsule())
                        }
                        .buttonStyle(.plain)
                    }

                    Spacer()

                    Button {
                        HapticsManager.shared.detent(intensity: 0.35)
                        resetToken += 1
                    } label: {
                        Label("Center", systemImage: "arrow.counterclockwise")
                            .font(BenchTheme.monoSpec(9.5, weight: .bold))
                            .foregroundStyle(BenchTheme.onAccent)
                            .padding(.horizontal, 10)
                            .padding(.vertical, 6)
                            .background(Color.black.opacity(0.42), in: Capsule())
                    }
                    .buttonStyle(.plain)
                }

                Spacer()

                if let part = selectedPart {
                    Text("SELECTED: \(part.uppercased())")
                        .font(BenchTheme.monoSpec(10, weight: .bold))
                        .foregroundStyle(BenchTheme.onAccent)
                        .padding(.horizontal, 12)
                        .padding(.vertical, 6)
                        .background(BenchTheme.brass, in: Capsule())
                }

                HStack(spacing: 12) {
                    Image(systemName: "square.stack.3d.down.right")
                        .font(.caption.weight(.bold))
                        .foregroundStyle(BenchTheme.brassBright)
                    Text("EXPLODE")
                        .font(BenchTheme.monoSpec(9.5, weight: .bold))
                        .foregroundStyle(BenchTheme.pearl)
                    Slider(value: $explodeAmount, in: 0...1)
                        .tint(BenchTheme.brass)
                    Text("\(Int(explodeAmount * 100))%")
                        .font(BenchTheme.monoSpec(11, weight: .semibold))
                        .foregroundStyle(BenchTheme.brassBright)
                        .frame(width: 38, alignment: .trailing)
                }
                .padding(.horizontal, 14)
                .padding(.vertical, 10)
                .background(BenchTheme.obsidian.opacity(0.86), in: Capsule())
                .overlay(Capsule().stroke(BenchTheme.brass.opacity(0.38), lineWidth: 0.9))
            }
            .padding(16)
        }
        .onAppear {
            if hasRotor && gravity.isEnabled { gravity.start() }
        }
        .onDisappear { gravity.stop() }
    }
}

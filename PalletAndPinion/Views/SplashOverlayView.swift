import SwiftUI

/// Architectural horology blueprint / technical pencil drafting splash screen
/// featuring a mechanical chronograph plan view (12 / 6 / 9 sub-dials, train circles, compass ticks & live sweep).
struct SplashOverlayView: View {
    var onFinish: () -> Void

    @State private var drawProgress: CGFloat = 0.0
    @State private var sweepAngle: Double = -40
    @State private var titleOpacity: Double = 0.0
    @State private var isDismissing = false

    var body: some View {
        ZStack {
            // Deep architectural Prussian blueprint slate backdrop
            LinearGradient(
                colors: [
                    Color(red: 0.045, green: 0.075, blue: 0.125),
                    Color(red: 0.032, green: 0.052, blue: 0.088),
                    Color(red: 0.024, green: 0.035, blue: 0.060)
                ],
                startPoint: .topLeading,
                endPoint: .bottomTrailing
            )
            .ignoresSafeArea()

            // Fine millimeter drafting grid
            Canvas { ctx, size in
                let step: CGFloat = 24
                var path = Path()
                for x in stride(from: CGFloat(0), through: size.width, by: step) {
                    path.move(to: CGPoint(x: x, y: 0))
                    path.addLine(to: CGPoint(x: x, y: size.height))
                }
                for y in stride(from: CGFloat(0), through: size.height, by: step) {
                    path.move(to: CGPoint(x: 0, y: y))
                    path.addLine(to: CGPoint(x: size.width, y: y))
                }
                ctx.stroke(path, with: .color(Color.white.opacity(0.045)), lineWidth: 0.6)
            }
            .ignoresSafeArea()

            VStack(spacing: 28) {
                // Chronograph Blueprint Plan Diagram
                ZStack {
                    // Outer case blueprint ring & 60 minute drafting ticks
                    Circle()
                        .trim(from: 0, to: drawProgress)
                        .stroke(BenchTheme.brassBright.opacity(0.85), style: StrokeStyle(lineWidth: 1.4))
                        .frame(width: 248, height: 248)

                    Circle()
                        .trim(from: 0, to: drawProgress)
                        .stroke(Color.white.opacity(0.32), style: StrokeStyle(lineWidth: 0.8, dash: [4, 4]))
                        .frame(width: 274, height: 274)

                    // Center crosshairs & drafting axes
                    Path { p in
                        p.move(to: CGPoint(x: 0, y: 145))
                        p.addLine(to: CGPoint(x: 290, y: 145))
                        p.move(to: CGPoint(x: 145, y: 0))
                        p.addLine(to: CGPoint(x: 145, y: 290))
                    }
                    .trim(from: 0, to: drawProgress)
                    .stroke(Color.white.opacity(0.18), style: StrokeStyle(lineWidth: 0.7, dash: [5, 5]))
                    .frame(width: 290, height: 290)

                    // Chronograph Sub-Dial Circles (12 / 6 / 9 plan layout)
                    Circle()
                        .trim(from: 0, to: drawProgress)
                        .stroke(Color.white.opacity(0.55), lineWidth: 0.9)
                        .frame(width: 66, height: 66)
                        .offset(y: -58)

                    Circle()
                        .trim(from: 0, to: drawProgress)
                        .stroke(Color.white.opacity(0.55), lineWidth: 0.9)
                        .frame(width: 66, height: 66)
                        .offset(y: 58)

                    Circle()
                        .trim(from: 0, to: drawProgress)
                        .stroke(Color.white.opacity(0.55), lineWidth: 0.9)
                        .frame(width: 66, height: 66)
                        .offset(x: -58)

                    // Date window blueprint callout at 3 o'clock
                    RoundedRectangle(cornerRadius: 2)
                        .trim(from: 0, to: drawProgress)
                        .stroke(BenchTheme.brassBright.opacity(0.85), lineWidth: 0.9)
                        .frame(width: 34, height: 22)
                        .offset(x: 62)

                    // Internal gear-train meshing pitch circles
                    Circle()
                        .trim(from: 0, to: drawProgress)
                        .stroke(BenchTheme.brass.opacity(0.55), style: StrokeStyle(lineWidth: 1.0, dash: [3, 3]))
                        .frame(width: 112, height: 112)

                    Circle()
                        .trim(from: 0, to: drawProgress)
                        .stroke(Color.white.opacity(0.45), style: StrokeStyle(lineWidth: 0.8, dash: [2, 3]))
                        .frame(width: 82, height: 82)
                        .offset(x: 34, y: -32)

                    // Rotating balance-wheel blueprint sweep
                    Circle()
                        .trim(from: 0, to: 0.35)
                        .stroke(BenchTheme.brassBright, style: StrokeStyle(lineWidth: 2.0, lineCap: .round))
                        .frame(width: 248, height: 248)
                        .rotationEffect(.degrees(sweepAngle))

                    // Drafting coordinate labels
                    Text("Ø 30.0 mm")
                        .font(BenchTheme.monoSpec(9, weight: .semibold))
                        .foregroundStyle(BenchTheme.brassBright.opacity(0.8))
                        .offset(x: 92, y: -116)

                    Text("28,800 vph · 4 Hz")
                        .font(BenchTheme.monoSpec(8.5, weight: .medium))
                        .foregroundStyle(Color.white.opacity(0.58))
                        .offset(x: -74, y: 122)

                    // Center pivot dot
                    Circle()
                        .fill(BenchTheme.brassBright)
                        .frame(width: 6, height: 6)

                    // Pencil drafting hands silhouette
                    Rectangle()
                        .fill(Color.white.opacity(0.82))
                        .frame(width: 1.6, height: 86)
                        .offset(y: -43)
                        .rotationEffect(.degrees(sweepAngle * 0.18 + 38))
                    Rectangle()
                        .fill(BenchTheme.brassBright.opacity(0.95))
                        .frame(width: 2.2, height: 56)
                        .offset(y: -28)
                        .rotationEffect(.degrees(-52))
                }
                .rotation3DEffect(.degrees(14), axis: (x: 1, y: -0.35, z: 0))

                VStack(spacing: 6) {
                    Text("Pallet & Pinion")
                        .font(BenchTheme.displayTitle(36))
                        .foregroundStyle(BenchTheme.pearl)

                    Text("CALIBRATION & TEARDOWN BLUEPRINT")
                        .font(BenchTheme.monoSpec(10.5, weight: .semibold))
                        .foregroundStyle(BenchTheme.brassBright)
                        .tracking(2.0)
                }
                .opacity(titleOpacity)
            }
        }
        .opacity(isDismissing ? 0 : 1)
        .contentShape(Rectangle())
        .onTapGesture { dismiss() }
        .onAppear {
            withAnimation(.easeOut(duration: 1.15)) {
                drawProgress = 1.0
            }
            withAnimation(.easeOut(duration: 0.85).delay(0.2)) {
                titleOpacity = 1.0
            }
            withAnimation(.linear(duration: 2.0)) {
                sweepAngle = 320
            }
            DispatchQueue.main.asyncAfter(deadline: .now() + 2.0) {
                dismiss()
            }
        }
    }

    private func dismiss() {
        guard !isDismissing else { return }
        withAnimation(.easeInOut(duration: 0.42)) {
            isDismissing = true
        }
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.44) {
            onFinish()
        }
    }
}

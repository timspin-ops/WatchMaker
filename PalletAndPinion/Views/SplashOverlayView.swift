import SwiftUI

/// Architectural WatchBench blueprint splash screen:
/// 1) Draws as a perfectly circular 2D plan view of a mechanical chronograph
/// 2) Smoothly EXPANDS along its vertical axis into a 3D exploded blueprint stack with hairline guide rails!
struct SplashOverlayView: View {
    var onFinish: () -> Void

    @State private var drawProgress: CGFloat = 0.0
    @State private var explodeProgress: CGFloat = 0.0
    @State private var sweepAngle: Double = -35
    @State private var titleOpacity: Double = 0.0
    @State private var isDismissing = false

    var body: some View {
        ZStack {
            LinearGradient(
                colors: [
                    Color(red: 0.040, green: 0.068, blue: 0.118),
                    Color(red: 0.028, green: 0.048, blue: 0.084),
                    Color(red: 0.020, green: 0.032, blue: 0.055)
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

            VStack(spacing: 30) {
                ZStack {
                    // Vertical exploded blueprint guide rail (fades in as 2D -> 3D expands!)
                    Path { p in
                        p.move(to: CGPoint(x: 150, y: 40))
                        p.addLine(to: CGPoint(x: 150, y: 260))
                    }
                    .stroke(BenchTheme.brassBright.opacity(0.38 * explodeProgress), style: StrokeStyle(lineWidth: 0.8, dash: [4, 4]))
                    .frame(width: 300, height: 300)

                    // LAYER 1 (Bottom): Mainplate dashed outer circle
                    Circle()
                        .trim(from: 0, to: drawProgress)
                        .stroke(Color.white.opacity(0.35), style: StrokeStyle(lineWidth: 1.0, dash: [4, 4]))
                        .frame(width: 244, height: 244)
                        .offset(y: 52 * explodeProgress)

                    // LAYER 2: Gear-train meshing pitch circles
                    ZStack {
                        Circle()
                            .trim(from: 0, to: drawProgress)
                            .stroke(BenchTheme.brass.opacity(0.65), style: StrokeStyle(lineWidth: 1.1, dash: [3, 3]))
                            .frame(width: 112, height: 112)
                        Circle()
                            .trim(from: 0, to: drawProgress)
                            .stroke(Color.white.opacity(0.50), style: StrokeStyle(lineWidth: 0.9, dash: [2, 3]))
                            .frame(width: 78, height: 78)
                            .offset(x: 34, y: -30)
                        Circle()
                            .trim(from: 0, to: drawProgress)
                            .stroke(BenchTheme.brass.opacity(0.55), style: StrokeStyle(lineWidth: 0.9, dash: [2, 3]))
                            .frame(width: 62, height: 62)
                            .offset(x: -36, y: 32)
                    }
                    .offset(y: 16 * explodeProgress)

                    // LAYER 3: Perfectly circular outer dial + 12/6/9 chronograph sub-dials + date window
                    ZStack {
                        Circle()
                            .trim(from: 0, to: drawProgress)
                            .stroke(BenchTheme.brassBright.opacity(0.92), lineWidth: 1.5)
                            .frame(width: 218, height: 218)

                        // Center crosshairs
                        Path { p in
                            p.move(to: CGPoint(x: 0, y: 120)); p.addLine(to: CGPoint(x: 240, y: 120))
                            p.move(to: CGPoint(x: 120, y: 0)); p.addLine(to: CGPoint(x: 120, y: 240))
                        }
                        .trim(from: 0, to: drawProgress)
                        .stroke(Color.white.opacity(0.22), style: StrokeStyle(lineWidth: 0.7, dash: [5, 5]))
                        .frame(width: 240, height: 240)

                        Circle()
                            .trim(from: 0, to: drawProgress)
                            .stroke(Color.white.opacity(0.62), lineWidth: 0.95)
                            .frame(width: 58, height: 58)
                            .offset(y: -52)
                        Circle()
                            .trim(from: 0, to: drawProgress)
                            .stroke(Color.white.opacity(0.62), lineWidth: 0.95)
                            .frame(width: 58, height: 58)
                            .offset(y: 52)
                        Circle()
                            .trim(from: 0, to: drawProgress)
                            .stroke(Color.white.opacity(0.62), lineWidth: 0.95)
                            .frame(width: 58, height: 58)
                            .offset(x: -52)

                        RoundedRectangle(cornerRadius: 2)
                            .trim(from: 0, to: drawProgress)
                            .stroke(BenchTheme.brassBright.opacity(0.90), lineWidth: 1.0)
                            .frame(width: 30, height: 20)
                            .offset(x: 56)
                    }
                    .offset(y: -18 * explodeProgress)

                    // LAYER 4 (Top): Sweep ring & technical drafting hands
                    ZStack {
                        Circle()
                            .trim(from: 0, to: 0.34)
                            .stroke(BenchTheme.brassBright, style: StrokeStyle(lineWidth: 2.0, lineCap: .round))
                            .frame(width: 218, height: 218)
                            .rotationEffect(.degrees(sweepAngle))

                        Rectangle()
                            .fill(Color.white.opacity(0.88))
                            .frame(width: 1.6, height: 76)
                            .offset(y: -38)
                            .rotationEffect(.degrees(sweepAngle * 0.16 + 38))
                        Rectangle()
                            .fill(BenchTheme.brassBright)
                            .frame(width: 2.2, height: 50)
                            .offset(y: -25)
                            .rotationEffect(.degrees(-52))
                        Circle()
                            .fill(BenchTheme.brassBright)
                            .frame(width: 6, height: 6)
                    }
                    .offset(y: -54 * explodeProgress)

                    // Drafting dimension callouts
                    Text("Ø 30.0 mm")
                        .font(BenchTheme.monoSpec(9, weight: .semibold))
                        .foregroundStyle(BenchTheme.brassBright.opacity(0.82))
                        .offset(x: 92, y: -128)
                    Text("28,800 vph · 4 Hz")
                        .font(BenchTheme.monoSpec(8.5, weight: .medium))
                        .foregroundStyle(Color.white.opacity(0.60))
                        .offset(x: -74, y: 132)
                }
                .frame(width: 300, height: 300)

                VStack(spacing: 6) {
                    Text("WatchBench")
                        .font(BenchTheme.displayTitle(36))
                        .foregroundStyle(BenchTheme.pearl)

                    Text("2D PLAN → 3D TEARDOWN BLUEPRINT")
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
            withAnimation(.easeOut(duration: 0.9)) {
                drawProgress = 1.0
            }
            withAnimation(.easeOut(duration: 0.75).delay(0.15)) {
                titleOpacity = 1.0
            }
            withAnimation(.easeInOut(duration: 1.05).delay(0.85)) {
                explodeProgress = 1.0
            }
            withAnimation(.linear(duration: 2.5)) {
                sweepAngle = 325
            }
            DispatchQueue.main.asyncAfter(deadline: .now() + 2.55) {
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

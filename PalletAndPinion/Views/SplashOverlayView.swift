import SwiftUI

/// Full 8-layer WatchBench blueprint explosion:
/// Draws as a crisp circular 2D plan view, then smoothly separates into 8 distinct watch layers:
/// Crystal -> Hands -> Dial/Sub-dials -> Date/Day Rings -> Balance & Hairspring -> Gear Train -> Bridges & Screws -> Mainplate + Case Lugs!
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
                    Color(red: 0.036, green: 0.064, blue: 0.114),
                    Color(red: 0.024, green: 0.044, blue: 0.080),
                    Color(red: 0.018, green: 0.030, blue: 0.052)
                ],
                startPoint: .topLeading,
                endPoint: .bottomTrailing
            )
            .ignoresSafeArea()

            // Fine millimeter drafting grid
            Canvas { ctx, size in
                let step: CGFloat = 22
                var path = Path()
                for x in stride(from: CGFloat(0), through: size.width, by: step) {
                    path.move(to: CGPoint(x: x, y: 0)); path.addLine(to: CGPoint(x: x, y: size.height))
                }
                for y in stride(from: CGFloat(0), through: size.height, by: step) {
                    path.move(to: CGPoint(x: 0, y: y)); path.addLine(to: CGPoint(x: size.width, y: y))
                }
                ctx.stroke(path, with: .color(Color.white.opacity(0.042)), lineWidth: 0.6)
            }
            .ignoresSafeArea()

            VStack(spacing: 24) {
                ZStack {
                    // Vertical blueprint guide axis
                    Path { p in
                        p.move(to: CGPoint(x: 150, y: 12)); p.addLine(to: CGPoint(x: 150, y: 318))
                    }
                    .stroke(BenchTheme.brassBright.opacity(0.35 * explodeProgress), style: StrokeStyle(lineWidth: 0.8, dash: [4, 4]))
                    .frame(width: 300, height: 330)

                    // L8: Case Body + 4 Sculpted Lugs
                    ZStack {
                        ForEach([(-58, -108), (58, -108), (-58, 108), (58, 108)], id: \.0) { pair in
                            RoundedRectangle(cornerRadius: 4)
                                .stroke(Color.white.opacity(0.40), lineWidth: 1.0)
                                .frame(width: 24, height: 38)
                                .offset(x: CGFloat(pair.0), y: CGFloat(pair.1))
                        }
                        Circle()
                            .trim(from: 0, to: drawProgress)
                            .stroke(Color.white.opacity(0.42), lineWidth: 1.2)
                            .frame(width: 212, height: 212)
                    }
                    .offset(y: 92 * explodeProgress)

                    // L7: Mainplate + Recessed Wells + Jewel Dots
                    ZStack {
                        Circle()
                            .trim(from: 0, to: drawProgress)
                            .stroke(BenchTheme.brass.opacity(0.65), style: StrokeStyle(lineWidth: 1.0, dash: [4, 3]))
                            .frame(width: 196, height: 196)
                        ForEach(0..<6, id: \.self) { i in
                            let a = Double(i) * .pi / 3.0
                            Circle()
                                .stroke(Color(red: 0.90, green: 0.25, blue: 0.35).opacity(0.75), lineWidth: 1.2)
                                .frame(width: 10, height: 10)
                                .offset(x: cos(a) * 52, y: sin(a) * 52)
                        }
                    }
                    .offset(y: 66 * explodeProgress)

                    // L6: Bridges & Slotted Screw Callouts
                    ZStack {
                        Capsule()
                            .stroke(Color.white.opacity(0.55), lineWidth: 1.0)
                            .frame(width: 146, height: 52)
                            .offset(x: -16, y: -18)
                        Capsule()
                            .stroke(Color.white.opacity(0.50), lineWidth: 1.0)
                            .frame(width: 120, height: 42)
                            .offset(x: 24, y: 24)
                    }
                    .offset(y: 40 * explodeProgress)

                    // L5: Meshing Gear Train Pitch Circles
                    ZStack {
                        Circle().stroke(BenchTheme.brass.opacity(0.78), style: StrokeStyle(lineWidth: 1.1, dash: [3, 2])).frame(width: 84, height: 84)
                        Circle().stroke(Color.white.opacity(0.55), style: StrokeStyle(lineWidth: 0.9, dash: [2, 2])).frame(width: 58, height: 58).offset(x: 36, y: -22)
                        Circle().stroke(BenchTheme.brass.opacity(0.65), style: StrokeStyle(lineWidth: 0.9, dash: [2, 2])).frame(width: 48, height: 48).offset(x: -36, y: 24)
                        Circle().stroke(Color.white.opacity(0.55), style: StrokeStyle(lineWidth: 0.9, dash: [2, 2])).frame(width: 42, height: 42).offset(x: 30, y: 30)
                    }
                    .offset(y: 14 * explodeProgress)

                    // L4: Balance Wheel & Hairspring Spiral
                    ZStack {
                        Circle().stroke(BenchTheme.brassBright.opacity(0.9), lineWidth: 1.3).frame(width: 68, height: 68)
                        Circle().stroke(Color(red: 0.32, green: 0.58, blue: 0.96).opacity(0.8), style: StrokeStyle(lineWidth: 0.9, dash: [2, 2])).frame(width: 44, height: 44)
                        Circle().stroke(Color(red: 0.32, green: 0.58, blue: 0.96).opacity(0.7), lineWidth: 0.8).frame(width: 24, height: 24)
                    }
                    .offset(x: 38 * explodeProgress, y: -12 * explodeProgress)

                    // L3: Date & Day Rings (1-31 / SUN-SAT)
                    ZStack {
                        Circle().stroke(Color.white.opacity(0.52), style: StrokeStyle(lineWidth: 1.0, dash: [5, 3])).frame(width: 174, height: 174)
                        Circle().stroke(BenchTheme.brass.opacity(0.55), style: StrokeStyle(lineWidth: 0.8, dash: [3, 3])).frame(width: 130, height: 130)
                    }
                    .offset(y: -38 * explodeProgress)

                    // L2: Dial Face + 12/6/9 Chronograph Sub-dials + Date Aperture
                    ZStack {
                        Circle().trim(from: 0, to: drawProgress).stroke(BenchTheme.brassBright.opacity(0.95), lineWidth: 1.4).frame(width: 192, height: 192)
                        Circle().stroke(Color.white.opacity(0.60), lineWidth: 0.9).frame(width: 48, height: 48).offset(y: -44)
                        Circle().stroke(Color.white.opacity(0.60), lineWidth: 0.9).frame(width: 48, height: 48).offset(y: 44)
                        Circle().stroke(Color.white.opacity(0.60), lineWidth: 0.9).frame(width: 48, height: 48).offset(x: -44)
                        RoundedRectangle(cornerRadius: 2).stroke(BenchTheme.brassBright, lineWidth: 1.0).frame(width: 26, height: 18).offset(x: 48)
                    }
                    .offset(y: -64 * explodeProgress)

                    // L1: Sweep Hands + Outer Sapphire Crystal Ring
                    ZStack {
                        Circle().trim(from: 0, to: 0.34).stroke(BenchTheme.brassBright, style: StrokeStyle(lineWidth: 2.0, lineCap: .round)).frame(width: 196, height: 196).rotationEffect(.degrees(sweepAngle))
                        Rectangle().fill(Color.white.opacity(0.90)).frame(width: 1.5, height: 68).offset(y: -34).rotationEffect(.degrees(sweepAngle * 0.16 + 38))
                        Rectangle().fill(BenchTheme.brassBright).frame(width: 2.1, height: 46).offset(y: -23).rotationEffect(.degrees(-52))
                        Circle().fill(BenchTheme.brassBright).frame(width: 6, height: 6)
                    }
                    .offset(y: -90 * explodeProgress)
                }
                .frame(width: 300, height: 330)

                VStack(spacing: 5) {
                    Text("WatchBench")
                        .font(BenchTheme.displayTitle(36))
                        .foregroundStyle(BenchTheme.pearl)
                    Text("8-LAYER FULL-PARTS BLUEPRINT")
                        .font(BenchTheme.monoSpec(10, weight: .semibold))
                        .foregroundStyle(BenchTheme.brassBright)
                        .tracking(2.2)
                }
                .opacity(titleOpacity)
            }
        }
        .opacity(isDismissing ? 0 : 1)
        .contentShape(Rectangle())
        .onTapGesture { dismiss() }
        .onAppear {
            withAnimation(.easeOut(duration: 0.85)) { drawProgress = 1.0 }
            withAnimation(.easeOut(duration: 0.70).delay(0.15)) { titleOpacity = 1.0 }
            withAnimation(.easeInOut(duration: 1.15).delay(0.75)) { explodeProgress = 1.0 }
            withAnimation(.linear(duration: 2.6)) { sweepAngle = 325 }
            DispatchQueue.main.asyncAfter(deadline: .now() + 2.65) { dismiss() }
        }
    }

    private func dismiss() {
        guard !isDismissing else { return }
        withAnimation(.easeInOut(duration: 0.42)) { isDismissing = true }
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.44) { onFinish() }
    }
}

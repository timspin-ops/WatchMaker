import SwiftUI

struct SplashOverlayView: View {
    var onFinish: () -> Void

    @State private var logoScale: CGFloat = 0.86
    @State private var logoOpacity: Double = 0
    @State private var ringRotation: Double = -28
    @State private var isDismissing = false

    var body: some View {
        ZStack {
            BenchTheme.obsidian.ignoresSafeArea()

            Image("BenchBackdrop")
                .resizable()
                .scaledToFill()
                .ignoresSafeArea()
                .opacity(0.45)

            RadialGradient(
                colors: [BenchTheme.brass.opacity(0.18), .clear],
                center: .center,
                startRadius: 20,
                endRadius: 260
            )
            .ignoresSafeArea()

            VStack(spacing: 22) {
                ZStack {
                    Circle()
                        .stroke(
                            AngularGradient(
                                colors: [BenchTheme.brass.opacity(0.05), BenchTheme.brassBright, BenchTheme.brass.opacity(0.1)],
                                center: .center
                            ),
                            lineWidth: 2
                        )
                        .frame(width: 152, height: 152)
                        .rotationEffect(.degrees(ringRotation))

                    Image("PartBalance")
                        .resizable()
                        .scaledToFill()
                        .frame(width: 124, height: 124)
                        .clipShape(Circle())
                        .overlay(
                            Circle()
                                .stroke(BenchTheme.brass.opacity(0.65), lineWidth: 1.5)
                        )
                        .shadow(color: BenchTheme.brass.opacity(0.28), radius: 24)
                }
                .scaleEffect(logoScale)
                .opacity(logoOpacity)

                VStack(spacing: 6) {
                    Text("Pallet & Pinion")
                        .font(BenchTheme.displayTitle(36))
                        .foregroundStyle(BenchTheme.pearl)

                    Text("OFFLINE HOROLOGY BENCH")
                        .font(BenchTheme.monoSpec(11, weight: .semibold))
                        .foregroundStyle(BenchTheme.brass)
                        .tracking(2.4)
                }
                .opacity(logoOpacity)
            }
        }
        .opacity(isDismissing ? 0 : 1)
        .contentShape(Rectangle())
        .onTapGesture {
            dismiss()
        }
        .onAppear {
            withAnimation(.easeOut(duration: 0.75)) {
                logoScale = 1.0
                logoOpacity = 1.0
            }
            withAnimation(.linear(duration: 1.55)) {
                ringRotation = 260
            }
            DispatchQueue.main.asyncAfter(deadline: .now() + 1.55) {
                dismiss()
            }
        }
    }

    private func dismiss() {
        guard !isDismissing else { return }
        withAnimation(.easeInOut(duration: 0.4)) {
            isDismissing = true
        }
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.42) {
            onFinish()
        }
    }
}

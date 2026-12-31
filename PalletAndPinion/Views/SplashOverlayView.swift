import SwiftUI

/// Understated, luxury macro horology splash screen using real original WatchBench studio artwork.
struct SplashOverlayView: View {
    var onFinish: () -> Void

    @State private var appear = false
    @State private var isDismissing = false

    var body: some View {
        ZStack {
            BenchTheme.obsidian.ignoresSafeArea()

            GeometryReader { geo in
                Image("BenchBackdrop")
                    .resizable()
                    .scaledToFill()
                    .frame(width: geo.size.width, height: geo.size.height)
                    .clipped()
                    .opacity(0.60)
            }
            .ignoresSafeArea()

            RadialGradient(
                colors: [BenchTheme.brass.opacity(0.18), .clear],
                center: .center,
                startRadius: 10,
                endRadius: 280
            )
            .ignoresSafeArea()

            VStack(spacing: 24) {
                Image("PartBalance")
                    .resizable()
                    .scaledToFill()
                    .frame(width: 176, height: 176)
                    .clipShape(Circle())
                    .overlay(
                        Circle()
                            .stroke(BenchTheme.brassGradient, lineWidth: 2.0)
                    )
                    .shadow(color: BenchTheme.brass.opacity(0.28), radius: 28)
                    .scaleEffect(appear ? 1.0 : 0.90)
                    .opacity(appear ? 1.0 : 0.0)

                VStack(spacing: 6) {
                    Text("WatchBench")
                        .font(BenchTheme.displayTitle(38))
                        .foregroundStyle(BenchTheme.pearl)

                    Text("OFFLINE HOROLOGY BENCH")
                        .font(BenchTheme.monoSpec(10.5, weight: .semibold))
                        .foregroundStyle(BenchTheme.brass)
                        .tracking(2.4)
                }
                .opacity(appear ? 1.0 : 0.0)
            }
        }
        .opacity(isDismissing ? 0 : 1)
        .contentShape(Rectangle())
        .onTapGesture { dismiss() }
        .onAppear {
            withAnimation(.easeOut(duration: 0.75)) {
                appear = true
            }
            DispatchQueue.main.asyncAfter(deadline: .now() + 1.45) {
                dismiss()
            }
        }
    }

    private func dismiss() {
        guard !isDismissing else { return }
        withAnimation(.easeInOut(duration: 0.35)) {
            isDismissing = true
        }
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.38) {
            onFinish()
        }
    }
}

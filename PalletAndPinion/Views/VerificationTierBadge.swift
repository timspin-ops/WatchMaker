import SwiftUI

struct VerificationTierBadge: View {
    let tier: VerificationTier
    var compact: Bool = false

    @State private var showExplanation = false

    var body: some View {
        Button {
            HapticsManager.shared.detent(intensity: 0.35)
            showExplanation = true
        } label: {
            HStack(spacing: compact ? 4 : 5) {
                Image(systemName: tier.icon)
                    .font(.system(size: compact ? 9.5 : 10.5, weight: .semibold))
                Text((compact ? tier.shortLabel : tier.label).uppercased())
                    .font(BenchTheme.monoSpec(compact ? 8.8 : 9.5, weight: .bold))
                    .lineLimit(1)
            }
            .foregroundStyle(tier.color)
            .padding(.horizontal, compact ? 7 : 9)
            .padding(.vertical, compact ? 4 : 4.5)
            .background(tier.color.opacity(0.14), in: Capsule())
            .overlay(
                Capsule()
                    .stroke(tier.color.opacity(0.45), lineWidth: 0.8)
            )
        }
        .buttonStyle(.plain)
        .accessibilityLabel("Verification tier: \(tier.label). Tap for details.")
        .sheet(isPresented: $showExplanation) {
            VerificationTierExplanationSheet(currentTier: tier)
                .presentationDetents([.medium, .large])
                .presentationDragIndicator(.visible)
        }
    }
}

private struct VerificationTierExplanationSheet: View {
    let currentTier: VerificationTier
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 16) {
                    // Active Tier Card
                    VStack(alignment: .leading, spacing: 8) {
                        HStack(spacing: 8) {
                            Image(systemName: currentTier.icon)
                                .font(.title3.weight(.semibold))
                                .foregroundStyle(currentTier.color)
                            Text(currentTier.label)
                                .font(BenchTheme.displayTitle(22))
                                .foregroundStyle(BenchTheme.pearl)
                        }

                        Text(currentTier.honestSummary)
                            .font(.subheadline)
                            .foregroundStyle(BenchTheme.pearl.opacity(0.9))
                            .fixedSize(horizontal: false, vertical: true)
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding(14)
                    .benchCard(cornerRadius: 14, border: currentTier.color.opacity(0.5))

                    // Non-removable Geometry Reminder
                    HStack(alignment: .top, spacing: 10) {
                        Image(systemName: "exclamationmark.triangle.fill")
                            .font(.subheadline)
                            .foregroundStyle(BenchTheme.amberWarn)
                            .padding(.top, 1)
                        VStack(alignment: .leading, spacing: 4) {
                            Text("BENCH REMINDER · NON-REMOVABLE FEATURES")
                                .font(BenchTheme.monoSpec(9.5, weight: .bold))
                                .foregroundStyle(BenchTheme.amberWarn)
                            Text("Dark recess walls, chamfer counterbores, and pressed-in jewel settings shown in the 3D view are machined or friction-fit features—NOT removable parts. Never pry or attempt to unscrew them during teardown.")
                                .font(.caption)
                                .foregroundStyle(BenchTheme.pearl.opacity(0.88))
                                .fixedSize(horizontal: false, vertical: true)
                        }
                    }
                    .padding(12)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .background(BenchTheme.amberWarn.opacity(0.12), in: RoundedRectangle(cornerRadius: 12, style: .continuous))
                    .overlay(
                        RoundedRectangle(cornerRadius: 12, style: .continuous)
                            .stroke(BenchTheme.amberWarn.opacity(0.45), lineWidth: 0.9)
                    )

                    // Full Verification Ladder
                    VStack(alignment: .leading, spacing: 8) {
                        Text("VERIFICATION TIERS")
                            .font(BenchTheme.monoSpec(10, weight: .semibold))
                            .foregroundStyle(BenchTheme.brass)
                            .tracking(1.0)

                        ForEach(VerificationTier.allCases) { tier in
                            let isCurrent = (tier == currentTier)
                            HStack(alignment: .top, spacing: 10) {
                                Image(systemName: tier.icon)
                                    .font(.caption.weight(.bold))
                                    .foregroundStyle(isCurrent ? tier.color : BenchTheme.pewter)
                                    .frame(width: 20)
                                    .padding(.top, 2)

                                VStack(alignment: .leading, spacing: 2) {
                                    HStack(spacing: 6) {
                                        Text(tier.label)
                                            .font(.subheadline.weight(isCurrent ? .bold : .medium))
                                            .foregroundStyle(isCurrent ? tier.color : BenchTheme.pearl)
                                        if isCurrent {
                                            Text("CURRENT")
                                                .font(BenchTheme.monoSpec(8.0, weight: .bold))
                                                .foregroundStyle(BenchTheme.onAccent)
                                                .padding(.horizontal, 6)
                                                .padding(.vertical, 2)
                                                .background(tier.color, in: Capsule())
                                        }
                                    }
                                    Text(tier.honestSummary)
                                        .font(.caption2)
                                        .foregroundStyle(BenchTheme.pewter)
                                        .fixedSize(horizontal: false, vertical: true)
                                }
                            }
                            .padding(10)
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .background(
                                isCurrent ? tier.color.opacity(0.10) : BenchTheme.slateSurface.opacity(0.45),
                                in: RoundedRectangle(cornerRadius: 10, style: .continuous)
                            )
                            .overlay(
                                RoundedRectangle(cornerRadius: 10, style: .continuous)
                                    .stroke(isCurrent ? tier.color.opacity(0.45) : BenchTheme.slateBorder, lineWidth: 0.7)
                            )
                        }
                    }
                }
                .padding(16)
            }
            .benchBackdrop()
            .navigationTitle("Model Verification")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") { dismiss() }
                        .fontWeight(.semibold)
                        .foregroundStyle(BenchTheme.brassBright)
                }
            }
        }
    }
}

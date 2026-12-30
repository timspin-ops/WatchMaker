import SwiftUI

struct SettingsView: View {
    @Environment(\.dismiss) private var dismiss
    @AppStorage("wb_hide_safety_banner") private var hideSafetyBanner = false

    private var versionString: String {
        let ver = Bundle.main.infoDictionary?["CFBundleShortVersionString"] as? String ?? "1.0.0"
        let build = Bundle.main.infoDictionary?["CFBundleVersion"] as? String ?? "1"
        return "\(ver) (\(build))"
    }

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 14) {
                    // Header Card
                    VStack(alignment: .leading, spacing: 6) {
                        HStack(spacing: 12) {
                            Image("PartBalance")
                                .resizable()
                                .scaledToFill()
                                .frame(width: 54, height: 54)
                                .clipShape(Circle())
                                .overlay(Circle().stroke(BenchTheme.brassGradient, lineWidth: 1.4))

                            VStack(alignment: .leading, spacing: 2) {
                                Text("WatchBench")
                                    .font(BenchTheme.displayTitle(24, weight: .semibold))
                                    .foregroundStyle(BenchTheme.pearl)
                                Text("Version \(versionString) · Offline Horology Reference")
                                    .font(BenchTheme.monoSpec(10.0))
                                    .foregroundStyle(BenchTheme.brass)
                            }
                        }

                        Text("An offline 3D movement visualization and assembly reference built for horology enthusiasts and students.")
                            .font(.subheadline)
                            .foregroundStyle(BenchTheme.pewter)
                            .padding(.top, 4)
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding(16)
                    .benchCard(cornerRadius: 12, border: BenchTheme.brass.opacity(0.40))

                    // Important Legal & Safety Disclaimer
                    sectionHeader("DISCLAIMER & BENCH SAFETY")

                    VStack(alignment: .leading, spacing: 12) {
                        disclaimerItem(
                            icon: "exclamationmark.triangle.fill",
                            color: BenchTheme.amberWarn,
                            title: "Reference & Education Only",
                            body: "WatchBench is an informational and 3D visualization reference — not professional repair advice or certification. Mechanical watches contain delicate springs under tension, shellac-set jewels, and micro-fasteners that can be damaged or cause minor injury if mishandled."
                        )

                        Divider().overlay(BenchTheme.slateBorder)

                        disclaimerItem(
                            icon: "shield.lefthalf.filled",
                            color: BenchTheme.ruby,
                            title: "Proceed at Your Own Risk",
                            body: "If you choose to open or work on a watch, you assume full responsibility for the outcome. Always cross-check against official manufacturer service sheets and use properly sized tools. WatchBench is not liable for damaged movements, lost components, or personal injury."
                        )

                        Divider().overlay(BenchTheme.slateBorder)

                        disclaimerItem(
                            icon: "cube.transparent",
                            color: BenchTheme.bluedSteel,
                            title: "3D Model Accuracy",
                            body: "35 calibers are mapped onto 14 offline 3D CAD family models. Nine families (Valjoux 7750, ETA 2824-2/SW200, 2892-A2, 6497-1, 6498-1, 7001, TMI NH35A, Miyota 8215, and Miyota 9015) are traced from official technical drawings and macro photos; the other five are spec-based parametric models and shared bases. Always verify exact bridge, jewel, and screw specs on your physical movement."
                        )

                        Divider().overlay(BenchTheme.slateBorder)

                        disclaimerItem(
                            icon: "doc.plaintext",
                            color: BenchTheme.pewter,
                            title: "Independent & Non-Affiliated",
                            body: "Caliber names and trademarks (ETA, Valjoux, Unitas, Sellita, Seiko, TMI, Miyota, Orient, Omega, Vostok, Sea-Gull, Ronda, Soprod, Landeron, AS) belong to their respective owners and are used strictly for identification."
                        )
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding(16)
                    .benchCard(cornerRadius: 12)

                    // Bench Preferences
                    sectionHeader("PREFERENCES")

                    VStack(alignment: .leading, spacing: 10) {
                        Toggle(isOn: Binding(
                            get: { !hideSafetyBanner },
                            set: { hideSafetyBanner = !$0 }
                        )) {
                            VStack(alignment: .leading, spacing: 2) {
                                Text("Show Bench Reference Notice")
                                    .font(.subheadline.weight(.medium))
                                    .foregroundStyle(BenchTheme.pearl)
                                Text("Displays a quiet one-line reminder at the top of Tear Down and Build Up.")
                                    .font(.caption)
                                    .foregroundStyle(BenchTheme.pewter)
                            }
                        }
                        .tint(BenchTheme.brass)
                    }
                    .padding(16)
                    .benchCard(cornerRadius: 12)

                    // Privacy & Early Release Note
                    sectionHeader("PRIVACY & ACCESS")

                    VStack(alignment: .leading, spacing: 10) {
                        disclaimerItem(
                            icon: "lock.shield.fill",
                            color: BenchTheme.emerald,
                            title: "100% Offline & Private",
                            body: "No accounts, no cloud sync, and no analytics. Macro photos, screw pin maps, and notes stay strictly on your iPhone."
                        )

                        Divider().overlay(BenchTheme.slateBorder)

                        disclaimerItem(
                            icon: "sparkles",
                            color: BenchTheme.brassBright,
                            title: "Early Access",
                            body: "All movements and tools are 100% free in this initial release. Thank you for testing WatchBench and sending feedback."
                        )
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding(16)
                    .benchCard(cornerRadius: 12)
                }
                .padding(16)
            }
            .benchBackdrop()
            .navigationTitle("Settings & About")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") { dismiss() }
                        .foregroundStyle(BenchTheme.brassBright)
                }
            }
        }
    }

    private func sectionHeader(_ title: String) -> some View {
        Text(title)
            .font(BenchTheme.monoSpec(9.5, weight: .semibold))
            .foregroundStyle(BenchTheme.brass)
            .tracking(1.4)
            .padding(.horizontal, 4)
            .padding(.top, 2)
    }

    private func disclaimerItem(icon: String, color: Color, title: String, body: String) -> some View {
        HStack(alignment: .top, spacing: 11) {
            Image(systemName: icon)
                .font(.subheadline)
                .foregroundStyle(color)
                .frame(width: 20)
                .padding(.top, 2)
            VStack(alignment: .leading, spacing: 3) {
                Text(title)
                    .font(.subheadline.weight(.semibold))
                    .foregroundStyle(BenchTheme.pearl)
                Text(body)
                    .font(.caption)
                    .foregroundStyle(BenchTheme.pewter)
                    .fixedSize(horizontal: false, vertical: true)
            }
        }
    }
}

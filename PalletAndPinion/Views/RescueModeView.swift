import SwiftUI

struct RescueModeView: View {
    @EnvironmentObject private var store: BenchStore
    @Environment(\.dismiss) private var dismiss

    var preselectedCaliber: Caliber? = nil

    @State private var stage: Int = 1
    @State private var selectedCaliber: Caliber?
    @State private var looseParts: Set<SubAssemblyID> = []
    @State private var checkedRecoverySteps: Set<String> = []
    @State private var mainspringStillWound: Bool = true

    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                // Stage progress dots
                HStack(spacing: 8) {
                    ForEach(1...4, id: \.self) { idx in
                        Capsule()
                            .fill(idx <= stage ? BenchTheme.ruby : BenchTheme.slateSurface)
                            .frame(height: 5)
                    }
                }
                .padding(.horizontal, 20)
                .padding(.top, 10)

                ScrollView {
                    VStack(alignment: .leading, spacing: 18) {
                        switch stage {
                        case 1: stagePickMovement
                        case 2: stageChecklist
                        case 3: stageSafetyTriage
                        default: stageRecoveryPlan
                        }
                    }
                    .padding(20)
                }

                // Navigation Footer
                HStack(spacing: 12) {
                    if stage > 1 {
                        Button("Back") {
                            HapticsManager.shared.detent(intensity: 0.35)
                            stage -= 1
                        }
                        .font(.headline)
                        .foregroundStyle(BenchTheme.pearl)
                        .frame(width: 90, height: 48)
                        .background(BenchTheme.slateSurface, in: RoundedRectangle(cornerRadius: 14))
                    }

                    Button {
                        HapticsManager.shared.detent(intensity: 0.6)
                        if stage < 4 {
                            stage += 1
                        } else {
                            dismiss()
                        }
                    } label: {
                        Text(stage < 4 ? "Continue" : "Done — Back to Bench")
                            .font(.headline)
                            .foregroundStyle(BenchTheme.obsidian)
                            .frame(maxWidth: .infinity)
                            .frame(height: 48)
                            .background(stage == 4 ? BenchTheme.emerald : BenchTheme.ruby, in: RoundedRectangle(cornerRadius: 14))
                    }
                    .disabled(stage == 1 && selectedCaliber == nil)
                    .opacity((stage == 1 && selectedCaliber == nil) ? 0.45 : 1.0)
                }
                .padding(16)
                .background(BenchTheme.obsidian.opacity(0.95))
            }
            .benchBackdrop()
            .navigationTitle("HELP Rescue Mode")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Close") { dismiss() }
                        .foregroundStyle(BenchTheme.brass)
                }
            }
            .onAppear {
                if let pre = preselectedCaliber, selectedCaliber == nil {
                    selectedCaliber = pre
                    stage = 2
                }
            }
        }
    }

    private var stagePickMovement: some View {
        VStack(alignment: .leading, spacing: 14) {
            Text("STEP 1 · IDENTIFY MOVEMENT")
                .font(BenchTheme.monoSpec(11, weight: .bold))
                .foregroundStyle(BenchTheme.ruby)

            Text("Take a breath—every watchmaker has been here.")
                .font(BenchTheme.displayTitle(26))
                .foregroundStyle(BenchTheme.pearl)

            Text("Select the caliber on your bench (or match by diameter, rotor, and date/day/GMT complications).")
                .font(.subheadline)
                .foregroundStyle(BenchTheme.pewter)

            ForEach(store.calibers) { cal in
                let active = selectedCaliber?.id == cal.id
                Button {
                    HapticsManager.shared.detent(intensity: 0.45)
                    selectedCaliber = cal
                } label: {
                    HStack {
                        VStack(alignment: .leading, spacing: 3) {
                            Text(cal.name)
                                .font(.headline)
                                .foregroundStyle(BenchTheme.pearl)
                            Text("\(cal.specs.diameterMM) · \(cal.windingType.rawValue) · \(cal.complications.joined(separator: ", "))")
                                .font(.caption)
                                .foregroundStyle(BenchTheme.pewter)
                        }
                        Spacer()
                        Image(systemName: active ? "checkmark.circle.fill" : "circle")
                            .font(.title3)
                            .foregroundStyle(active ? BenchTheme.ruby : BenchTheme.pewter.opacity(0.5))
                    }
                    .padding(14)
                    .benchCard(cornerRadius: 16, border: active ? BenchTheme.ruby : BenchTheme.slateBorder)
                }
                .buttonStyle(.plain)
            }
        }
    }

    private var stageChecklist: some View {
        VStack(alignment: .leading, spacing: 14) {
            Text("STEP 2 · WHAT'S LOOSE ON THE BENCH?")
                .font(BenchTheme.monoSpec(11, weight: .bold))
                .foregroundStyle(BenchTheme.ruby)

            Text("Tap every part currently removed")
                .font(BenchTheme.displayTitle(26))
                .foregroundStyle(BenchTheme.pearl)

            LazyVGrid(columns: [GridItem(.flexible()), GridItem(.flexible())], spacing: 12) {
                ForEach(SubAssemblyID.allCases) { sub in
                    let show = selectedCaliber.map { cal in cal.parts.contains(where: { $0.subAssembly == sub }) } ?? true
                    if show {
                        let picked = looseParts.contains(sub)
                        Button {
                            HapticsManager.shared.detent(intensity: 0.4)
                            if picked { looseParts.remove(sub) } else { looseParts.insert(sub) }
                        } label: {
                            VStack(spacing: 8) {
                                Image(sub.imageName)
                                    .resizable()
                                    .scaledToFill()
                                    .frame(height: 92)
                                    .frame(maxWidth: .infinity)
                                    .clipShape(RoundedRectangle(cornerRadius: 12, style: .continuous))
                                Text(sub.shortName)
                                    .font(.caption.weight(.semibold))
                                    .foregroundStyle(picked ? BenchTheme.ruby : BenchTheme.pearl)
                            }
                            .padding(8)
                            .benchCard(cornerRadius: 16, border: picked ? BenchTheme.ruby : BenchTheme.slateBorder)
                            .overlay(alignment: .topTrailing) {
                                if picked {
                                    Image(systemName: "checkmark.circle.fill")
                                        .foregroundStyle(BenchTheme.ruby)
                                        .padding(14)
                                }
                            }
                        }
                        .buttonStyle(.plain)
                    }
                }
            }
        }
    }

    private var stageSafetyTriage: some View {
        VStack(alignment: .leading, spacing: 14) {
            Text("STEP 3 · SAFETY TRIAGE")
                .font(BenchTheme.monoSpec(11, weight: .bold))
                .foregroundStyle(BenchTheme.amberWarn)

            Text("Check these critical hazards first")
                .font(BenchTheme.displayTitle(26))
                .foregroundStyle(BenchTheme.pearl)

            Toggle(isOn: $mainspringStillWound) {
                VStack(alignment: .leading, spacing: 3) {
                    Text("Is the mainspring still wound / tense?")
                        .font(.headline)
                        .foregroundStyle(BenchTheme.pearl)
                    Text("If unsure, assume YES and let down power before seating bridges.")
                        .font(.caption)
                        .foregroundStyle(BenchTheme.pewter)
                }
            }
            .tint(BenchTheme.ruby)
            .padding(14)
            .benchCard(border: mainspringStillWound ? BenchTheme.ruby.opacity(0.6) : BenchTheme.slateBorder)

            hazardCard("Hairspring Care", "Never use magnetized steel tweezers near the balance assembly. Rest it hairspring-up inside a covered pocket.")
            hazardCard("Pallet Fork Shellac", "Do NOT drop the pallet fork in ultrasonic fluid or alcohol—its ruby stones are glued with shellac.")
            hazardCard("Printed Date / Day Rings", "Hand-clean gently with Rodico or dry blower only. Harsh solvents erase printed numerals.")
        }
    }

    private var stageRecoveryPlan: some View {
        let cal = selectedCaliber ?? store.calibers.first!
        let targetSubs = looseParts.isEmpty ? Set(SubAssemblyID.allCases) : looseParts
        let recoverySteps = cal.steps.reversed().filter { targetSubs.contains($0.subAssembly) }

        return VStack(alignment: .leading, spacing: 16) {
            Text("STEP 4 · CUSTOM RESCUE PLAN")
                .font(BenchTheme.monoSpec(11, weight: .bold))
                .foregroundStyle(BenchTheme.emerald)

            Text("Rebuild order for \(cal.name)")
                .font(BenchTheme.displayTitle(26))
                .foregroundStyle(BenchTheme.pearl)

            if mainspringStillWound {
                hazardCard("First Action: Release Tension", "Let the mainspring down completely using pegwood on the click before attempting to reinstall any wheel or bridge.")
            }

            ForEach(Array(recoverySteps.enumerated()), id: \.element.id) { idx, st in
                let done = checkedRecoverySteps.contains(st.id)
                Button {
                    HapticsManager.shared.detent(intensity: 0.4)
                    if done { checkedRecoverySteps.remove(st.id) } else { checkedRecoverySteps.insert(st.id) }
                } label: {
                    HStack(alignment: .top, spacing: 12) {
                        Image(systemName: done ? "checkmark.circle.fill" : "circle")
                            .font(.title3)
                            .foregroundStyle(done ? BenchTheme.emerald : BenchTheme.brass)
                        VStack(alignment: .leading, spacing: 4) {
                            Text("\(idx + 1). Reinstall \(st.subAssembly.shortName)")
                                .font(.headline)
                                .foregroundStyle(done ? BenchTheme.pewter : BenchTheme.pearl)
                            Text(st.rebuildOilCue)
                                .font(.caption)
                                .foregroundStyle(BenchTheme.brassBright)
                            Text("Check: \(st.rebuildCheck)")
                                .font(.caption)
                                .foregroundStyle(BenchTheme.pewter)
                        }
                        Spacer()
                    }
                    .padding(14)
                    .benchCard(border: done ? BenchTheme.emerald.opacity(0.45) : BenchTheme.slateBorder)
                }
                .buttonStyle(.plain)
            }

            Text("TROUBLESHOOTING STUCK POINTS")
                .font(BenchTheme.monoSpec(11, weight: .bold))
                .foregroundStyle(BenchTheme.brass)
                .padding(.top, 6)

            ForEach(cal.troubleshooting) { item in
                VStack(alignment: .leading, spacing: 4) {
                    Text(item.symptom)
                        .font(.subheadline.weight(.semibold))
                        .foregroundStyle(BenchTheme.pearl)
                    Text(item.causeAndFix)
                        .font(.caption)
                        .foregroundStyle(BenchTheme.pewter)
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding(12)
                .benchCard(cornerRadius: 14)
            }
        }
    }

    private func hazardCard(_ title: String, _ detail: String) -> some View {
        HStack(alignment: .top, spacing: 10) {
            Image(systemName: "shield.lefthalf.filled.badge.checkmark")
                .foregroundStyle(BenchTheme.amberWarn)
                .padding(.top, 2)
            VStack(alignment: .leading, spacing: 2) {
                Text(title)
                    .font(.subheadline.weight(.semibold))
                    .foregroundStyle(BenchTheme.pearl)
                Text(detail)
                    .font(.caption)
                    .foregroundStyle(BenchTheme.pewter)
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(14)
        .benchCard(border: BenchTheme.amberWarn.opacity(0.35))
    }
}

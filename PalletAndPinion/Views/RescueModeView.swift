import SwiftUI

struct RescueModeView: View {
    @EnvironmentObject private var store: BenchStore
    @Environment(\.dismiss) private var dismiss

    var preselectedCaliber: Caliber? = nil

    enum StuckKind: String, CaseIterable, Identifiable {
        case rebuild = "Stuck Building Back"
        case teardown = "Stuck Taking Apart"
        case loose = "Already in Pieces"
        var id: String { rawValue }
    }

    @State private var stage: Int = 1
    @State private var stuckKind: StuckKind = .rebuild
    @State private var selectedCaliber: Caliber?
    @State private var looseParts: Set<SubAssemblyID> = []
    @State private var checkedRecoverySteps: Set<String> = []
    @State private var mainspringStillWound: Bool = true

    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                HStack(spacing: 6) {
                    ForEach(1...4, id: \.self) { idx in
                        Rectangle()
                            .fill(idx <= stage ? BenchTheme.ruby : BenchTheme.slateSurface)
                            .frame(height: 3.5)
                    }
                }
                .padding(.horizontal, 18)
                .padding(.top, 10)

                ScrollView {
                    VStack(alignment: .leading, spacing: 16) {
                        switch stage {
                        case 1: stagePickMovementAndMode
                        case 2: stageChecklist
                        case 3: stageSafetyTriage
                        default: stageRecoveryPlan
                        }
                    }
                    .padding(18)
                }

                HStack(spacing: 10) {
                    if stage > 1 {
                        Button("Back") {
                            HapticsManager.shared.detent(intensity: 0.35)
                            stage -= 1
                        }
                        .font(.subheadline.weight(.semibold))
                        .foregroundStyle(BenchTheme.pearl)
                        .frame(width: 82, height: 44)
                        .background(BenchTheme.slateSurface, in: RoundedRectangle(cornerRadius: 7))
                    }

                    Button {
                        HapticsManager.shared.detent(intensity: 0.55)
                        if stage < 4 {
                            stage += 1
                        } else {
                            dismiss()
                        }
                    } label: {
                        Text(stage < 4 ? "Continue" : "Done — Back to Bench")
                            .font(.subheadline.weight(.bold))
                            .foregroundStyle(BenchTheme.onAccent)
                            .frame(maxWidth: .infinity)
                            .frame(height: 44)
                            .background(stage == 4 ? BenchTheme.emerald : BenchTheme.ruby, in: RoundedRectangle(cornerRadius: 7))
                    }
                    .disabled(stage == 1 && selectedCaliber == nil)
                    .opacity((stage == 1 && selectedCaliber == nil) ? 0.45 : 1.0)
                }
                .padding(14)
                .background(BenchTheme.slateDeep)
                .overlay(alignment: .top) { Divider().overlay(BenchTheme.slateBorder) }
            }
            .benchBackdrop()
            .navigationTitle("Bench Rescue")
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
                }
            }
        }
    }

    private var stagePickMovementAndMode: some View {
        VStack(alignment: .leading, spacing: 14) {
            Text("STEP 1 · WHERE ARE YOU STUCK?")
                .font(BenchTheme.monoSpec(10, weight: .bold))
                .foregroundStyle(BenchTheme.ruby)

            Text("Let’s get this back together cleanly.")
                .font(BenchTheme.displayTitle(24))
                .foregroundStyle(BenchTheme.pearl)

            VStack(spacing: 8) {
                ForEach(StuckKind.allCases) { kind in
                    let active = stuckKind == kind
                    Button {
                        HapticsManager.shared.detent(intensity: 0.35)
                        stuckKind = kind
                    } label: {
                        HStack(spacing: 10) {
                            Image(systemName: kind == .rebuild ? "arrow.up.square.fill" : (kind == .teardown ? "arrow.down.square.fill" : "tray.fill"))
                                .font(.title3)
                                .foregroundStyle(active ? BenchTheme.ruby : BenchTheme.pewter)
                            VStack(alignment: .leading, spacing: 2) {
                                Text(kind.rawValue)
                                    .font(.subheadline.weight(.bold))
                                    .foregroundStyle(BenchTheme.pearl)
                                Text(kind == .rebuild
                                     ? "Bridge won't sit flat, pivots won't drop in, or something binds."
                                     : (kind == .teardown
                                        ? "Stem, screw, clip, or hand won't release cleanly."
                                        : "Parts are off the plate and you need the exact rebuild order."))
                                    .font(.caption)
                                    .foregroundStyle(BenchTheme.pewter)
                            }
                            Spacer()
                            Image(systemName: active ? "checkmark.circle.fill" : "circle")
                                .foregroundStyle(active ? BenchTheme.ruby : BenchTheme.pewter.opacity(0.5))
                        }
                        .padding(12)
                        .benchCard(cornerRadius: 8, border: active ? BenchTheme.ruby : BenchTheme.slateBorder)
                    }
                    .buttonStyle(.plain)
                }
            }

            Text("PICK THE MOVEMENT")
                .font(BenchTheme.monoSpec(10, weight: .bold))
                .foregroundStyle(BenchTheme.brass)
                .padding(.top, 4)

            ForEach(store.calibers) { cal in
                let active = selectedCaliber?.id == cal.id
                Button {
                    HapticsManager.shared.detent(intensity: 0.4)
                    selectedCaliber = cal
                } label: {
                    HStack {
                        VStack(alignment: .leading, spacing: 2) {
                            Text(cal.name)
                                .font(.subheadline.weight(.semibold))
                                .foregroundStyle(BenchTheme.pearl)
                            Text("\(cal.specs.diameterMM) · \(cal.windingType.rawValue)")
                                .font(.caption2)
                                .foregroundStyle(BenchTheme.pewter)
                        }
                        Spacer()
                        Image(systemName: active ? "checkmark.circle.fill" : "circle")
                            .font(.body)
                            .foregroundStyle(active ? BenchTheme.ruby : BenchTheme.pewter.opacity(0.45))
                    }
                    .padding(11)
                    .benchCard(cornerRadius: 8, border: active ? BenchTheme.ruby : BenchTheme.slateBorder)
                }
                .buttonStyle(.plain)
            }
        }
    }

    private var stageChecklist: some View {
        VStack(alignment: .leading, spacing: 14) {
            Text(stuckKind == .teardown ? "STEP 2 · WHAT IS STILL STUCK?" : "STEP 2 · WHAT IS CURRENTLY OFF THE WATCH?")
                .font(BenchTheme.monoSpec(10, weight: .bold))
                .foregroundStyle(BenchTheme.ruby)

            Text(stuckKind == .teardown ? "Tap the area you're stuck on" : "Tap every part currently removed")
                .font(BenchTheme.displayTitle(24))
                .foregroundStyle(BenchTheme.pearl)

            LazyVGrid(columns: [GridItem(.flexible()), GridItem(.flexible())], spacing: 10) {
                ForEach(SubAssemblyID.allCases) { sub in
                    let show = selectedCaliber.map { cal in cal.parts.contains(where: { $0.subAssembly == sub }) } ?? true
                    if show {
                        let picked = looseParts.contains(sub)
                        Button {
                            HapticsManager.shared.detent(intensity: 0.35)
                            if picked { looseParts.remove(sub) } else { looseParts.insert(sub) }
                        } label: {
                            VStack(spacing: 6) {
                                Image(sub.imageName)
                                    .resizable()
                                    .scaledToFill()
                                    .frame(height: 86)
                                    .frame(maxWidth: .infinity)
                                    .clipShape(RoundedRectangle(cornerRadius: 6, style: .continuous))
                                Text(sub.shortName)
                                    .font(.caption.weight(.semibold))
                                    .foregroundStyle(picked ? BenchTheme.ruby : BenchTheme.pearl)
                            }
                            .padding(7)
                            .benchCard(cornerRadius: 8, border: picked ? BenchTheme.ruby : BenchTheme.slateBorder)
                            .overlay(alignment: .topTrailing) {
                                if picked {
                                    Image(systemName: "checkmark.circle.fill")
                                        .foregroundStyle(BenchTheme.ruby)
                                        .padding(12)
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
        VStack(alignment: .leading, spacing: 12) {
            Text("STEP 3 · QUICK SAFETY CHECK")
                .font(BenchTheme.monoSpec(10, weight: .bold))
                .foregroundStyle(BenchTheme.amberWarn)

            Text("Stop before forcing anything.")
                .font(BenchTheme.displayTitle(24))
                .foregroundStyle(BenchTheme.pearl)

            Toggle(isOn: $mainspringStillWound) {
                VStack(alignment: .leading, spacing: 3) {
                    Text("Is the mainspring still wound / tense?")
                        .font(.subheadline.weight(.bold))
                        .foregroundStyle(BenchTheme.pearl)
                    Text("If unsure, assume yes and let power down before tightening any bridge screw.")
                        .font(.caption)
                        .foregroundStyle(BenchTheme.pewter)
                }
            }
            .tint(BenchTheme.ruby)
            .padding(13)
            .benchCard(cornerRadius: 8, border: mainspringStillWound ? BenchTheme.ruby.opacity(0.6) : BenchTheme.slateBorder)

            if stuckKind == .rebuild {
                hazardCard("Never Force a Bridge Down", "If a bridge stops even 0.2 mm high, a pivot is out of its jewel hole. Tighten zero screws — lift gently and align pivots with pegwood.")
            }
            if stuckKind == .teardown {
                hazardCard("Don't Unscrew Stem Screws All the Way", "Setting-lever screws (#5443) only back out 1–1.5 turns CCW. Removing them completely unhooks the keyless works underneath.")
            }
            hazardCard("Hairspring Care", "Never use magnetized steel tweezers near the balance. Rest it hairspring-up in a covered pocket.")
            hazardCard("Pallet Fork & Date Rings", "Do not drop pallet forks (shellac) or printed date/day discs in ultrasonic cleaner.")
        }
    }

    private var stageRecoveryPlan: some View {
        let cal = selectedCaliber ?? store.calibers.first!
        let targetSubs = looseParts.isEmpty ? Set(SubAssemblyID.allCases) : looseParts
        let recoverySteps: [ServiceStep] = stuckKind == .teardown
            ? cal.steps.filter { targetSubs.contains($0.subAssembly) }
            : cal.steps.reversed().filter { targetSubs.contains($0.subAssembly) }

        return VStack(alignment: .leading, spacing: 14) {
            Text("STEP 4 · \(stuckKind == .teardown ? "SAFE TEARDOWN ORDER" : "REBUILD CHECKLIST")")
                .font(BenchTheme.monoSpec(10, weight: .bold))
                .foregroundStyle(BenchTheme.emerald)

            Text("\(cal.name)")
                .font(BenchTheme.displayTitle(24))
                .foregroundStyle(BenchTheme.pearl)

            if mainspringStillWound {
                hazardCard("First: Let Down Power", "Control the crown between thumb and finger, nudge the click back with pegwood, and let the mainspring unwind gently.")
            }

            ForEach(Array(recoverySteps.enumerated()), id: \.element.id) { idx, st in
                let done = checkedRecoverySteps.contains(st.id)
                Button {
                    HapticsManager.shared.detent(intensity: 0.35)
                    if done { checkedRecoverySteps.remove(st.id) } else { checkedRecoverySteps.insert(st.id) }
                } label: {
                    HStack(alignment: .top, spacing: 10) {
                        Image(systemName: done ? "checkmark.circle.fill" : "circle")
                            .font(.body)
                            .foregroundStyle(done ? BenchTheme.emerald : BenchTheme.brass)
                            .padding(.top, 2)
                        VStack(alignment: .leading, spacing: 3) {
                            Text("\(idx + 1). \(stuckKind == .teardown ? "Remove" : "Reinstall") \(st.subAssembly.shortName)")
                                .font(.subheadline.weight(.bold))
                                .foregroundStyle(done ? BenchTheme.pewter : BenchTheme.pearl)
                            Text(stuckKind == .teardown ? st.instruction : st.rebuildOilCue)
                                .font(.caption)
                                .foregroundStyle(BenchTheme.brass)
                            Text("Check: \(st.rebuildCheck)")
                                .font(.caption)
                                .foregroundStyle(BenchTheme.pewter)
                        }
                        Spacer()
                    }
                    .padding(12)
                    .benchCard(cornerRadius: 8, border: done ? BenchTheme.emerald.opacity(0.45) : BenchTheme.slateBorder)
                }
                .buttonStyle(.plain)
            }
        }
    }

    private func hazardCard(_ title: String, _ text: String) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Label(title, systemImage: "exclamationmark.triangle.fill")
                .font(.caption.weight(.bold))
                .foregroundStyle(BenchTheme.amberWarn)
            Text(text)
                .font(.caption)
                .foregroundStyle(BenchTheme.pearl)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(12)
        .benchCard(cornerRadius: 8, border: BenchTheme.amberWarn.opacity(0.45))
    }
}

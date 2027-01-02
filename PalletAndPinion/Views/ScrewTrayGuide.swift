import SwiftUI

struct ScrewSpec: Codable, Identifiable, Equatable {
    let id: String
    let label: String
    let ref: String
    let pieceKey: String
    let diameterMM: Double?
    let heightMM: Double?
    let finish: String
    let leftHand: Bool

    var isBlued: Bool { finish == "blued" }
    var hasDimensions: Bool { diameterMM != nil && heightMM != nil }
    var diaLabel: String { diameterMM.map { String(format: "Ø%.2f", $0) } ?? "Ø?" }
    var heightLabel: String { heightMM.map { String(format: "%.2f mm H", $0) } ?? "unverified" }
    var dimsSummary: String {
        if let d = diameterMM, let h = heightMM {
            return String(format: "Ø%.2f mm × %.2f mm", d, h)
        }
        if let d = diameterMM {
            return String(format: "Ø%.2f mm × unverified H", d)
        }
        return "dims unverified"
    }

    var shortLabel: String {
        var s = label
            .replacingOccurrences(of: "Screw ", with: "")
            .replacingOccurrences(of: "Rotor Center ", with: "Rotor ")
        if !ref.isEmpty {
            s = s.replacingOccurrences(of: "\(ref) ", with: "")
        }
        return s.trimmingCharacters(in: .whitespacesAndNewlines)
    }

    var finishText: String {
        if leftHand { return "Steel · LH" }
        return isBlued ? "Blued steel" : "Steel"
    }

    func matchesPiece(_ piece: MovementPieceID) -> Bool {
        switch piece {
        case .rotorScrew:
            return pieceKey == "rotorScrew"
        case .autoBridgeScrew1:
            return pieceKey == "autoBridgeScrew1" || pieceKey == "autoBridgeScrew"
        case .autoBridgeScrew2:
            return pieceKey == "autoBridgeScrew2" || pieceKey == "autoBridgeScrew"
        case .chronoShoulderScrews:
            return pieceKey == "chronoShoulderScrews"
        case .balanceCockScrew:
            return pieceKey == "balanceCockScrew"
        case .palletBridgeScrew1:
            return pieceKey == "palletBridgeScrew1" || pieceKey == "palletBridgeScrew"
        case .palletBridgeScrew2:
            return pieceKey == "palletBridgeScrew2" || pieceKey == "palletBridgeScrew"
        case .trainBridgeScrew1:
            return pieceKey == "trainBridgeScrew1" || pieceKey == "trainBridgeScrew"
        case .trainBridgeScrew2:
            return pieceKey == "trainBridgeScrew2" || pieceKey == "trainBridgeScrew"
        case .trainBridgeScrew3:
            return pieceKey == "trainBridgeScrew3" || pieceKey == "trainBridgeScrew"
        case .barrelBridgeScrew1:
            return pieceKey == "barrelBridgeScrew1" || pieceKey == "barrelBridgeScrew"
        case .barrelBridgeScrew2:
            return pieceKey == "barrelBridgeScrew2" || pieceKey == "barrelBridgeScrew"
        case .ratchetScrew:
            return pieceKey == "ratchetScrew"
        case .crownScrew:
            return pieceKey == "crownScrew"
        case .clickScrew:
            return pieceKey == "clickScrew"
        default:
            return false
        }
    }
}

struct ScrewGroup: Identifiable, Equatable {
    let id: String
    let representative: ScrewSpec
    let diameterMM: Double?
    let heightMM: Double?
    let finish: String
    let leftHand: Bool
    let count: Int

    var isBlued: Bool { finish == "blued" }
    var diaLabel: String { diameterMM.map { String(format: "Ø%.2f", $0) } ?? "Ø?" }
    var heightLabel: String { heightMM.map { String(format: "%.2f mm H", $0) } ?? "unverified" }
    let matches: [ScrewSpec]
}

enum ScrewTrayCatalog {
    private static let cache: [String: [ScrewSpec]] = {
        guard let url = Bundle.main.url(forResource: "screw_catalog", withExtension: "json"),
              let data = try? Data(contentsOf: url),
              let decoded = try? JSONDecoder().decode([String: [ScrewSpec]].self, from: data) else {
            return [:]
        }
        return decoded
    }()

    static func allScrews(for caliberID: String) -> [ScrewSpec] {
        let base = WatchGLBViewer.baseFamilyID(for: caliberID)
        return cache[base] ?? []
    }

    /// Returns all screws in the tray that have NOT yet been installed (`removed` holds uninstalled pieces).
    static func remainingScrews(for caliber: Caliber, removed: Set<MovementPieceID>) -> [ScrewSpec] {
        let all = allScrews(for: caliber.id)
        let uninstalledScrewPieces = removed.filter { $0.isScrew && !$0.isPushDetent(for: caliber) }
        guard !uninstalledScrewPieces.isEmpty else { return [] }
        return all.filter { spec in
            uninstalledScrewPieces.contains(where: { spec.matchesPiece($0) })
        }.sorted { a, b in
            let ad = a.diameterMM ?? .infinity
            let bd = b.diameterMM ?? .infinity
            if ad != bd { return ad < bd }
            let ah = a.heightMM ?? .infinity
            let bh = b.heightMM ?? .infinity
            if ah != bh { return ah < bh }
            return a.label < b.label
        }
    }

    /// Groups screws in the tray by unique physical size (head Ø × height × finish × LH),
    /// sorted strictly smallest → biggest with live `count`!
    /// - During Teardown, `removed` grows so counts INCREASE as screws come off the watch.
    /// - During Build Up, `removed` shrinks so counts DECREASE as screws go back on the watch.
    static func groupedRemainingScrews(for caliber: Caliber, removed: Set<MovementPieceID>) -> [ScrewGroup] {
        let remaining = remainingScrews(for: caliber, removed: removed)
        guard !remaining.isEmpty else { return [] }
        var buckets: [String: [ScrewSpec]] = [:]
        var order: [String] = []
        for s in remaining {
            let dk = s.diameterMM.map { String(format: "%.2f", $0) } ?? "na"
            let hk = s.heightMM.map { String(format: "%.2f", $0) } ?? "na"
            let key = "\(dk)_\(hk)_\(s.finish)_\(s.leftHand ? 1 : 0)"
            if buckets[key] == nil {
                buckets[key] = []
                order.append(key)
            }
            buckets[key]?.append(s)
        }
        return order.compactMap { key -> ScrewGroup? in
            guard let list = buckets[key], let first = list.first else { return nil }
            return ScrewGroup(
                id: key,
                representative: first,
                diameterMM: first.diameterMM,
                heightMM: first.heightMM,
                finish: first.finish,
                leftHand: first.leftHand,
                count: list.count,
                matches: list
            )
        }.sorted { a, b in
            let ad = a.diameterMM ?? .infinity
            let bd = b.diameterMM ?? .infinity
            if ad != bd { return ad < bd }
            let ah = a.heightMM ?? .infinity
            let bh = b.heightMM ?? .infinity
            if ah != bh { return ah < bh }
            return a.id < b.id
        }
    }

    /// Matches the exact representative screw for the current build-up step.
    static func targetScrew(for piece: MovementPieceID, in remaining: [ScrewSpec], caliberID: String) -> ScrewSpec? {
        if let hit = remaining.first(where: { $0.matchesPiece(piece) }) { return hit }
        return allScrews(for: caliberID).first(where: { $0.matchesPiece(piece) })
    }

    static func relativeSizeCue(target: ScrewSpec, in sortedRemaining: [ScrewSpec]) -> String {
        guard let td = target.diameterMM, let th = target.heightMM else {
            return "\(target.dimsSummary) · \(target.finishText) · measure with micrometer before sorting"
        }
        guard let idx = sortedRemaining.firstIndex(of: target) else {
            return String(format: "Ø%.2f mm head · %.2f mm height · %@", td, th, target.finishText)
        }
        let rank = idx + 1
        let total = sortedRemaining.count
        var parts: [String] = ["#\(rank) of \(total) left (smallest → largest)"]
        if idx > 0, let smd = sortedRemaining[idx - 1].diameterMM {
            let sm = sortedRemaining[idx - 1]
            let cmp = td > smd ? "wider than" : "same Ø as"
            parts.append(String(format: "%@ %@ (Ø%.2f)", cmp, sm.shortLabel, smd))
        } else if idx == 0 {
            parts.append("smallest screw left")
        }
        if idx + 1 < total, let lgd = sortedRemaining[idx + 1].diameterMM {
            let lg = sortedRemaining[idx + 1]
            let cmp = td < lgd ? "narrower than" : "same Ø as"
            parts.append(String(format: "%@ %@ (Ø%.2f)", cmp, lg.shortLabel, lgd))
        } else if total > 1 && idx + 1 == total {
            parts.append("largest screw left")
        }
        return parts.joined(separator: " · ")
    }
}

/// Compact side-by-side screw comparison glyph (overhead slotted head + side profile)
/// scaled proportionally against `maxDiaMM` / `maxHeightMM` so real size differences jump right out!
struct ScrewSilhouetteGlyph: View {
    let spec: ScrewSpec
    let maxDiaMM: Double
    let maxHeightMM: Double
    let isTarget: Bool

    var body: some View {
        let diaRatio = spec.diameterMM.map { max(0.28, min(1.0, $0 / max(maxDiaMM, 0.5))) } ?? 0.56
        let htRatio = spec.heightMM.map { max(0.32, min(1.0, $0 / max(maxHeightMM, 0.5))) } ?? 0.56
        let headSize = CGFloat(diaRatio) * 32.0
        let shankH = CGFloat(htRatio) * 20.0
        let shankW = max(CGFloat(diaRatio) * 11.0, 4.0)
        let fillColors: [Color] = spec.isBlued
            ? [Color(red: 0.30, green: 0.52, blue: 0.94), Color(red: 0.08, green: 0.22, blue: 0.62)]
            : [Color(red: 0.92, green: 0.94, blue: 0.97), Color(red: 0.56, green: 0.60, blue: 0.67)]

        VStack(spacing: 6) {
            // Overhead slotted screw head
            ZStack {
                Circle()
                    .fill(LinearGradient(colors: fillColors, startPoint: .topLeading, endPoint: .bottomTrailing))
                    .frame(width: headSize, height: headSize)
                    .overlay(Circle().stroke(isTarget ? BenchTheme.brassBright : Color.black.opacity(0.45), lineWidth: isTarget ? 1.5 : 0.7))
                Rectangle()
                    .fill(Color.black.opacity(0.75))
                    .frame(width: headSize * 0.92, height: max(1.8, headSize * 0.14))
                    .rotationEffect(.degrees(-22))
            }
            .frame(width: 38, height: 38)

            // Side profile (head cap + threaded shank)
            VStack(spacing: 0) {
                RoundedRectangle(cornerRadius: 1.5)
                    .fill(LinearGradient(colors: fillColors, startPoint: .leading, endPoint: .trailing))
                    .frame(width: headSize * 0.85, height: max(4.5, shankH * 0.36))
                Rectangle()
                    .fill(LinearGradient(colors: fillColors, startPoint: .leading, endPoint: .trailing))
                    .frame(width: shankW, height: max(6.0, shankH * 0.64))
                    .overlay(
                        VStack(spacing: 2.2) {
                            ForEach(0..<3, id: \.self) { _ in
                                Rectangle().fill(Color.black.opacity(0.45)).frame(height: 0.7)
                            }
                        }
                    )
            }
            .frame(height: 24, alignment: .top)
        }
    }
}

/// Horizontal scrollable lineup of ALL screws currently in the tray,
/// ordered strictly SMALLEST → BIGGEST with proportional silhouettes,
/// exact dimensions (Øhead × height), and live count (`×N`) underneath each screw!
/// Works in both Teardown (counts go UP as removed) and Build Up (counts go DOWN as installed).
struct ScrewLineupStrip: View {
    let caliber: Caliber
    let targetPiece: MovementPieceID?
    let removed: Set<MovementPieceID>
    let modeLabel: String
    let onOpenFullTray: () -> Void

    var body: some View {
        let groups = ScrewTrayCatalog.groupedRemainingScrews(for: caliber, removed: removed)
        let totalCount = groups.reduce(0) { $0 + $1.count }
        let maxD = groups.compactMap(\.diameterMM).max() ?? 2.4
        let maxH = groups.compactMap(\.heightMM).max() ?? 1.8

        if !groups.isEmpty {
            VStack(alignment: .leading, spacing: 8) {
                HStack(spacing: 8) {
                    Label("SCREW LINEUP · SMALL → BIG (\(totalCount))", systemImage: "ruler")
                        .font(BenchTheme.monoSpec(9.0, weight: .bold))
                        .foregroundStyle(BenchTheme.brassBright)
                    Spacer()
                    Button(action: onOpenFullTray) {
                        Text("Full Tray →")
                            .font(BenchTheme.monoSpec(8.8, weight: .semibold))
                            .foregroundStyle(BenchTheme.onAccent)
                            .padding(.horizontal, 9)
                            .padding(.vertical, 4)
                            .background(BenchTheme.brassGradient, in: Capsule())
                    }
                    .buttonStyle(.plain)
                }

                ScrollView(.horizontal, showsIndicators: false) {
                    HStack(alignment: .bottom, spacing: 8) {
                        ForEach(groups) { grp in
                            let isTarget = targetPiece.map { tp in grp.matches.contains(where: { $0.matchesPiece(tp) }) } ?? false
                            VStack(spacing: 4) {
                                ScrewSilhouetteGlyph(spec: grp.representative, maxDiaMM: maxD, maxHeightMM: maxH, isTarget: isTarget)
                                Text(grp.diaLabel)
                                    .font(BenchTheme.monoSpec(9.0, weight: .bold))
                                    .foregroundStyle(isTarget ? BenchTheme.brassBright : BenchTheme.pearl)
                                Text(grp.heightLabel)
                                    .font(BenchTheme.monoSpec(7.8))
                                    .foregroundStyle(BenchTheme.pewter)
                                HStack(spacing: 3) {
                                    Text("×\(grp.count)")
                                        .font(BenchTheme.monoSpec(9.2, weight: .bold))
                                        .foregroundStyle(isTarget ? BenchTheme.onAccent : BenchTheme.emerald)
                                        .padding(.horizontal, 6)
                                        .padding(.vertical, 2)
                                        .background(isTarget ? BenchTheme.brassBright : BenchTheme.emerald.opacity(0.18), in: Capsule())
                                    if grp.leftHand {
                                        Text("LH")
                                            .font(BenchTheme.monoSpec(7.2, weight: .bold))
                                            .foregroundStyle(BenchTheme.onAccent)
                                            .padding(.horizontal, 4)
                                            .padding(.vertical, 2)
                                            .background(BenchTheme.ruby, in: Capsule())
                                    }
                                }
                            }
                            .frame(width: 68)
                            .padding(.vertical, 8)
                            .padding(.horizontal, 4)
                            .background(isTarget ? BenchTheme.brass.opacity(0.16) : Color.black.opacity(0.24), in: RoundedRectangle(cornerRadius: 10))
                            .overlay(RoundedRectangle(cornerRadius: 10).stroke(isTarget ? BenchTheme.brassBright : BenchTheme.slateBorder, lineWidth: isTarget ? 1.3 : 0.7))
                        }
                    }
                    .padding(.vertical, 2)
                }

                Text(modeLabel)
                    .font(BenchTheme.monoSpec(8.0))
                    .foregroundStyle(BenchTheme.pewter.opacity(0.88))
            }
            .padding(10)
            .benchCard(cornerRadius: 12, border: BenchTheme.brass.opacity(0.42))
        }
    }
}

/// Inline relative-size helper shown directly inside Build Up whenever a screw is next!
struct ScrewInlineStrip: View {
    let caliber: Caliber
    let targetPiece: MovementPieceID
    let removed: Set<MovementPieceID>
    let onOpenFullTray: () -> Void

    var body: some View {
        let remaining = ScrewTrayCatalog.remainingScrews(for: caliber, removed: removed)
        if let target = ScrewTrayCatalog.targetScrew(for: targetPiece, in: remaining, caliberID: caliber.id),
           !remaining.isEmpty {
            let maxD = remaining.compactMap(\.diameterMM).max() ?? 2.4
            let maxH = remaining.compactMap(\.heightMM).max() ?? 1.8
            let idx = remaining.firstIndex(of: target) ?? 0
            let neighbors: [ScrewSpec] = {
                var arr: [ScrewSpec] = []
                if idx > 0 { arr.append(remaining[idx - 1]) }
                arr.append(target)
                if idx + 1 < remaining.count { arr.append(remaining[idx + 1]) }
                return arr
            }()

            VStack(alignment: .leading, spacing: 8) {
                HStack {
                    Label("WHICH SCREW? (\(remaining.count) LEFT)", systemImage: "scope")
                        .font(BenchTheme.monoSpec(9.5, weight: .bold))
                        .foregroundStyle(BenchTheme.brassBright)
                    Spacer()
                    Button(action: onOpenFullTray) {
                        Text("Compare all →")
                            .font(BenchTheme.monoSpec(9.2, weight: .semibold))
                            .foregroundStyle(BenchTheme.onAccent)
                            .padding(.horizontal, 9)
                            .padding(.vertical, 4)
                            .background(BenchTheme.brassGradient, in: Capsule())
                    }
                    .buttonStyle(.plain)
                }

                HStack(spacing: 10) {
                    ForEach(neighbors) { spec in
                        let isSel = (spec == target)
                        VStack(spacing: 3) {
                            ScrewSilhouetteGlyph(spec: spec, maxDiaMM: maxD, maxHeightMM: maxH, isTarget: isSel)
                            Text(spec.diaLabel)
                                .font(BenchTheme.monoSpec(9.5, weight: isSel ? .bold : .regular))
                                .foregroundStyle(isSel ? BenchTheme.brassBright : BenchTheme.pewter)
                            Text(isSel ? "USE THIS" : (remaining.firstIndex(of: spec) ?? 0) < idx ? "Smaller" : "Larger")
                                .font(BenchTheme.monoSpec(7.8, weight: isSel ? .bold : .medium))
                                .foregroundStyle(isSel ? BenchTheme.emerald : BenchTheme.pewter.opacity(0.85))
                        }
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 8)
                        .padding(.horizontal, 4)
                        .background(isSel ? BenchTheme.brass.opacity(0.14) : Color.black.opacity(0.22), in: RoundedRectangle(cornerRadius: 8))
                        .overlay(RoundedRectangle(cornerRadius: 8).stroke(isSel ? BenchTheme.brassBright : BenchTheme.slateBorder, lineWidth: isSel ? 1.2 : 0.6))
                    }
                }

                Text(ScrewTrayCatalog.relativeSizeCue(target: target, in: remaining))
                    .font(.caption2)
                    .foregroundStyle(BenchTheme.pearl.opacity(0.88))
                    .fixedSize(horizontal: false, vertical: true)
            }
            .padding(12)
            .benchCard(cornerRadius: 12, border: BenchTheme.brass.opacity(0.45))
        }
    }
}

/// Full visual Screw Tray Sheet showing ALL screws remaining on the bench sorted Smallest → Largest!
struct ScrewCompareSheet: View {
    let caliber: Caliber
    let targetPiece: MovementPieceID?
    let removed: Set<MovementPieceID>
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        let remaining = ScrewTrayCatalog.remainingScrews(for: caliber, removed: removed)
        let targetSpec = targetPiece.flatMap { ScrewTrayCatalog.targetScrew(for: $0, in: remaining, caliberID: caliber.id) }
        let maxD = remaining.compactMap(\.diameterMM).max() ?? 2.4
        let maxH = remaining.compactMap(\.heightMM).max() ?? 1.8

        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 14) {
                    VStack(alignment: .leading, spacing: 4) {
                        Text("REMAINING SCREWS · SMALLEST → LARGEST")
                            .font(BenchTheme.monoSpec(9.5, weight: .bold))
                            .foregroundStyle(BenchTheme.brass)
                            .tracking(1.1)
                        Text("Silhouettes are scaled proportionally to real CAD head diameters & heights so you can eyeball your tray side-by-side.")
                            .font(.caption)
                            .foregroundStyle(BenchTheme.pewter)
                    }
                    .padding(.horizontal, 2)

                    if let target = targetSpec {
                        HStack(spacing: 12) {
                            ScrewSilhouetteGlyph(spec: target, maxDiaMM: maxD, maxHeightMM: maxH, isTarget: true)
                                .frame(width: 56)
                            VStack(alignment: .leading, spacing: 3) {
                                Text("PICK THIS SCREW NEXT")
                                    .font(BenchTheme.monoSpec(8.8, weight: .bold))
                                    .foregroundStyle(BenchTheme.emerald)
                                Text(target.shortLabel + (target.ref.isEmpty ? "" : " (#\(target.ref))"))
                                    .font(BenchTheme.displayTitle(17))
                                    .foregroundStyle(BenchTheme.pearl)
                                Text("\(target.dimsSummary) · \(target.finishText)")
                                    .font(BenchTheme.monoSpec(9.5))
                                    .foregroundStyle(BenchTheme.brassBright)
                                Text(ScrewTrayCatalog.relativeSizeCue(target: target, in: remaining))
                                    .font(.caption2)
                                    .foregroundStyle(BenchTheme.pearl.opacity(0.88))
                            }
                            Spacer()
                        }
                        .padding(12)
                        .benchCard(cornerRadius: 12, border: BenchTheme.brassBright.opacity(0.75))
                    }

                    if remaining.isEmpty {
                        Text("All screws are installed!")
                            .font(.subheadline)
                            .foregroundStyle(BenchTheme.emerald)
                            .frame(maxWidth: .infinity)
                            .padding(24)
                            .benchCard()
                    } else {
                        LazyVStack(spacing: 8) {
                            ForEach(Array(remaining.enumerated()), id: \.element.id) { idx, spec in
                                let isSel = (spec == targetSpec)
                                HStack(spacing: 12) {
                                    Text("#\(idx + 1)")
                                        .font(BenchTheme.monoSpec(10.5, weight: .bold))
                                        .foregroundStyle(isSel ? BenchTheme.onAccent : BenchTheme.pewter)
                                        .frame(width: 28, height: 28)
                                        .background(isSel ? BenchTheme.brassBright : Color.black.opacity(0.28), in: Circle())

                                    ScrewSilhouetteGlyph(spec: spec, maxDiaMM: maxD, maxHeightMM: maxH, isTarget: isSel)
                                        .frame(width: 48)

                                    VStack(alignment: .leading, spacing: 2) {
                                        HStack(spacing: 6) {
                                            Text(spec.shortLabel)
                                                .font(.subheadline.weight(.semibold))
                                                .foregroundStyle(BenchTheme.pearl)
                                            if spec.leftHand {
                                                Text("LH!")
                                                    .font(BenchTheme.monoSpec(8.0, weight: .bold))
                                                    .foregroundStyle(BenchTheme.onAccent)
                                                    .padding(.horizontal, 5)
                                                    .padding(.vertical, 1.5)
                                                    .background(BenchTheme.ruby, in: Capsule())
                                            }
                                            if isSel {
                                                Text("NEXT")
                                                    .font(BenchTheme.monoSpec(8.0, weight: .bold))
                                                    .foregroundStyle(BenchTheme.onAccent)
                                                    .padding(.horizontal, 5)
                                                    .padding(.vertical, 1.5)
                                                    .background(BenchTheme.emerald, in: Capsule())
                                            }
                                        }
                                        Text("\(spec.dimsSummary) · \(spec.finishText)\(spec.ref.isEmpty ? "" : " · #\(spec.ref)")")
                                            .font(BenchTheme.monoSpec(9.2))
                                            .foregroundStyle(isSel ? BenchTheme.brassBright : BenchTheme.pewter)
                                    }
                                    Spacer()
                                }
                                .padding(10)
                                .background(isSel ? BenchTheme.brass.opacity(0.14) : Color.black.opacity(0.22), in: RoundedRectangle(cornerRadius: 10))
                                .overlay(RoundedRectangle(cornerRadius: 10).stroke(isSel ? BenchTheme.brassBright : BenchTheme.slateBorder, lineWidth: isSel ? 1.2 : 0.7))
                            }
                        }
                    }

                    Text("Dimensions are derived from the bundled 1:1 mm 3D CAD reference model — always verify exact thread pitch and left-hand direction before tightening.")
                        .font(.caption2)
                        .foregroundStyle(BenchTheme.pewter.opacity(0.85))
                        .padding(.top, 4)
                }
                .padding(16)
            }
            .benchBackdrop()
            .navigationTitle("Screw Size Tray")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") { dismiss() }
                        .foregroundStyle(BenchTheme.brassBright)
                }
            }
        }
    }
}

import SwiftUI

struct PartDetailSheet: View {
    let part: PartItem
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 18) {
                    // LIVE Interactive 360° 3D Part / Screw Inspector!
                    ZStack(alignment: .topLeading) {
                        IndividualPart3DView(part: part, interactive: true)
                            .frame(maxWidth: .infinity)
                            .frame(height: 255)
                            .clipShape(RoundedRectangle(cornerRadius: 20, style: .continuous))
                            .overlay(
                                RoundedRectangle(cornerRadius: 20, style: .continuous)
                                    .stroke(BenchTheme.brass.opacity(0.32), lineWidth: 1)
                            )

                        Text("DRAG TO INSPECT 3D · PINCH TO ZOOM")
                            .font(BenchTheme.monoSpec(9.5, weight: .semibold))
                            .foregroundStyle(BenchTheme.pearl.opacity(0.9))
                            .padding(.horizontal, 10)
                            .padding(.vertical, 5)
                            .background(.ultraThinMaterial, in: Capsule())
                            .padding(10)
                    }

                    VStack(alignment: .leading, spacing: 6) {
                        Text(part.subAssembly.displayName.uppercased())
                            .font(BenchTheme.monoSpec(11, weight: .semibold))
                            .foregroundStyle(BenchTheme.brass)
                            .tracking(1.1)

                        Text(part.name)
                            .font(BenchTheme.displayTitle(26))
                            .foregroundStyle(BenchTheme.pearl)

                        HStack(spacing: 12) {
                            Label("Qty \(part.quantity)", systemImage: "number.circle.fill")
                                .font(BenchTheme.monoSpec(12))
                                .foregroundStyle(BenchTheme.pewter)
                            Text("·")
                                .foregroundStyle(BenchTheme.pewter.opacity(0.5))
                            Text(part.referenceCode)
                                .font(BenchTheme.monoSpec(12))
                                .foregroundStyle(BenchTheme.pewter)
                        }
                    }

                    if let dims = part.dimensions, !dims.isEmpty {
                        HStack(spacing: 12) {
                            Image(systemName: "ruler.fill")
                                .font(.title3)
                                .foregroundStyle(BenchTheme.bluedSteel)
                            VStack(alignment: .leading, spacing: 2) {
                                Text("DIMENSIONS & DRIVER SPEC")
                                    .font(BenchTheme.monoSpec(10, weight: .semibold))
                                    .foregroundStyle(BenchTheme.pewter)
                                Text(dims)
                                    .font(BenchTheme.monoSpec(13, weight: .semibold))
                                    .foregroundStyle(BenchTheme.pearl)
                            }
                            Spacer()
                        }
                        .padding(14)
                        .benchCard(border: BenchTheme.bluedSteel.opacity(0.42))
                    }

                    // Cleaning Rule Badge Card
                    HStack(spacing: 12) {
                        Image(systemName: part.cleaningRule.icon)
                            .font(.title2)
                            .foregroundStyle(part.cleaningRule.color)
                        VStack(alignment: .leading, spacing: 2) {
                            Text("CLEANING RULE")
                                .font(BenchTheme.monoSpec(10, weight: .semibold))
                                .foregroundStyle(BenchTheme.pewter)
                            Text(part.cleaningRule.rawValue)
                                .font(.subheadline.weight(.semibold))
                                .foregroundStyle(part.cleaningRule.color)
                        }
                        Spacer()
                    }
                    .padding(14)
                    .benchCard(border: part.cleaningRule.color.opacity(0.45))

                    // Lubrication / Oil Type
                    VStack(alignment: .leading, spacing: 6) {
                        Label("LUBRICATION / OIL SPEC", systemImage: "drop.fill")
                            .font(BenchTheme.monoSpec(11, weight: .semibold))
                            .foregroundStyle(BenchTheme.brass)
                        Text(part.oilType)
                            .font(.body)
                            .foregroundStyle(BenchTheme.pearl)
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding(14)
                    .benchCard()

                    // Bench Tip
                    VStack(alignment: .leading, spacing: 6) {
                        Label("WATCHMAKER BENCH TIP", systemImage: "lightbulb.fill")
                            .font(BenchTheme.monoSpec(11, weight: .semibold))
                            .foregroundStyle(BenchTheme.brassBright)
                        Text(part.benchTip)
                            .font(.body)
                            .foregroundStyle(BenchTheme.pearl.opacity(0.92))
                            .fixedSize(horizontal: false, vertical: true)
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding(14)
                    .benchCard()
                }
                .padding(20)
            }
            .benchBackdrop()
            .navigationTitle("Part Card")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") { dismiss() }
                        .foregroundStyle(BenchTheme.brass)
                }
            }
        }
    }
}

struct PartsListView: View {
    let caliber: Caliber
    @State private var searchText = ""
    @State private var selectedFilter: SubAssemblyID?
    @State private var screwsOnly = false
    @State private var activePart: PartItem?

    private var totalPieces: Int {
        caliber.parts.reduce(0) { $0 + $1.quantity }
    }

    private var totalScrews: Int {
        caliber.parts.filter { $0.name.localizedCaseInsensitiveContains("screw") }.reduce(0) { $0 + $1.quantity }
    }

    private var filteredParts: [PartItem] {
        caliber.parts.filter { p in
            let matchesGroup = selectedFilter == nil || p.subAssembly == selectedFilter
            let matchesScrew = !screwsOnly || p.name.localizedCaseInsensitiveContains("screw")
            let q = searchText.trimmingCharacters(in: .whitespacesAndNewlines)
            let matchesQuery = q.isEmpty
                || p.name.localizedCaseInsensitiveContains(q)
                || p.oilType.localizedCaseInsensitiveContains(q)
                || p.referenceCode.localizedCaseInsensitiveContains(q)
            return matchesGroup && matchesScrew && matchesQuery
        }
    }

    private var groupedParts: [(SubAssemblyID, [PartItem])] {
        let grouped = Dictionary(grouping: filteredParts, by: \.subAssembly)
        return SubAssemblyID.allCases.compactMap { sub in
            guard let items = grouped[sub], !items.isEmpty else { return nil }
            return (sub, items)
        }
    }

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 14) {
                // Exact Unbundled Part & Screw Totals Banner
                HStack(spacing: 10) {
                    countBadge("TOTAL PARTS", "\(totalPieces)", BenchTheme.pearl)
                    countBadge("UNIQUE ITEMS", "\(caliber.parts.count)", BenchTheme.brass)
                    countBadge("SCREWS", "\(totalScrews)", BenchTheme.bluedSteel)
                }
                .padding(.horizontal, 16)

                ScrollView(.horizontal, showsIndicators: false) {
                    HStack(spacing: 8) {
                        filterChip(title: "All", isSelected: selectedFilter == nil && !screwsOnly) {
                            selectedFilter = nil
                            screwsOnly = false
                        }
                        filterChip(title: "Screws Only (\(totalScrews))", isSelected: screwsOnly) {
                            screwsOnly.toggle()
                        }
                        ForEach(SubAssemblyID.allCases) { sub in
                            if caliber.parts.contains(where: { $0.subAssembly == sub }) {
                                filterChip(title: sub.shortName, isSelected: selectedFilter == sub) {
                                    selectedFilter = (selectedFilter == sub) ? nil : sub
                                }
                            }
                        }
                    }
                    .padding(.horizontal, 16)
                }

                ForEach(groupedParts, id: \.0) { sub, items in
                    VStack(alignment: .leading, spacing: 8) {
                        Text(sub.displayName.uppercased())
                            .font(BenchTheme.monoSpec(11, weight: .semibold))
                            .foregroundStyle(BenchTheme.brass)
                            .tracking(1.0)
                            .padding(.horizontal, 16)
                            .padding(.top, 6)

                        ForEach(items) { item in
                            Button {
                                HapticsManager.shared.detent(intensity: 0.45)
                                activePart = item
                            } label: {
                                HStack(spacing: 12) {
                                    // Unique component-specific icon badge (ZERO duplicate static thumbnails!)
                                    partTypeBadge(for: item)

                                    VStack(alignment: .leading, spacing: 4) {
                                        Text(item.name)
                                            .font(.subheadline.weight(.semibold))
                                            .foregroundStyle(BenchTheme.pearl)
                                            .multilineTextAlignment(.leading)

                                        Text("REF: \(item.referenceCode)")
                                            .font(BenchTheme.monoSpec(10, weight: .bold))
                                            .foregroundStyle(BenchTheme.brassBright)
                                            .lineLimit(1)

                                        Text("Oil: \(item.oilType)")
                                            .font(.caption)
                                            .foregroundStyle(BenchTheme.pewter)
                                            .lineLimit(1)

                                        if let dims = item.dimensions, !dims.isEmpty {
                                            Text(dims)
                                                .font(BenchTheme.monoSpec(9.5, weight: .medium))
                                                .foregroundStyle(BenchTheme.bluedSteel)
                                                .lineLimit(1)
                                        }

                                        HStack(spacing: 6) {
                                            Text(item.cleaningRule.shortLabel)
                                                .font(BenchTheme.monoSpec(10, weight: .semibold))
                                                .foregroundStyle(item.cleaningRule.color)
                                                .padding(.horizontal, 7)
                                                .padding(.vertical, 3)
                                                .background(item.cleaningRule.color.opacity(0.14), in: Capsule())

                                            Text("×\(item.quantity)")
                                                .font(BenchTheme.monoSpec(10))
                                                .foregroundStyle(BenchTheme.pewter)
                                        }
                                    }
                                    Spacer(minLength: 0)
                                    Image(systemName: "chevron.right")
                                        .font(.caption.weight(.semibold))
                                        .foregroundStyle(BenchTheme.pewter.opacity(0.6))
                                }
                                .padding(12)
                                .benchCard(cornerRadius: 16)
                                .padding(.horizontal, 16)
                            }
                            .buttonStyle(.plain)
                        }
                    }
                }
            }
            .padding(.vertical, 12)
        }
        .searchable(text: $searchText, prompt: "Search parts, oil types, codes")
        .benchBackdrop()
        .sheet(item: $activePart) { part in
            PartDetailSheet(part: part)
        }
    }

    private func partTypeBadge(for part: PartItem) -> some View {
        let n = part.name.lowercased()
        let (icon, color): (String, Color) = {
            if n.contains("screw") {
                return ("minus.circle.fill", (n.contains("balance") || n.contains("pallet") || n.contains("ratchet") || n.contains("crown") || n.contains("train") || n.contains("rotor")) ? BenchTheme.bluedSteel : BenchTheme.pearl)
            }
            if n.contains("jewel") || n.contains("endstone") || n.contains("shock") {
                return ("diamond.fill", BenchTheme.ruby)
            }
            if n.contains("hairspring") || n.contains("spring") || n.contains("clip") {
                return ("aqi.medium", BenchTheme.bluedSteel)
            }
            if n.contains("wheel") || n.contains("pinion") || n.contains("clutch") || n.contains("cam") {
                return ("gearshape.fill", n.contains("fourth") ? BenchTheme.amberWarn : BenchTheme.brass)
            }
            if n.contains("barrel") {
                return ("cylinder.fill", BenchTheme.amberWarn)
            }
            if n.contains("stem") {
                return ("key.horizontal.fill", BenchTheme.pearl)
            }
            if n.contains("rotor") {
                return ("circle.bottomhalf.filled", BenchTheme.brassBright)
            }
            if n.contains("pallet fork") {
                return ("arrow.left.arrow.right.circle.fill", BenchTheme.ruby)
            }
            if n.contains("date") || n.contains("day") {
                return ("calendar.circle.fill", BenchTheme.pewter)
            }
            return ("rectangle.roundedtop.fill", BenchTheme.brass.opacity(0.85))
        }()

        return ZStack {
            RoundedRectangle(cornerRadius: 12, style: .continuous)
                .fill(color.opacity(0.14))
                .frame(width: 52, height: 52)
            Image(systemName: icon)
                .font(.title3)
                .foregroundStyle(color)
        }
        .overlay(
            RoundedRectangle(cornerRadius: 12, style: .continuous)
                .stroke(color.opacity(0.35), lineWidth: 0.9)
        )
    }

    private func countBadge(_ label: String, _ value: String, _ color: Color) -> some View {
        VStack(spacing: 2) {
            Text(label)
                .font(BenchTheme.monoSpec(9, weight: .semibold))
                .foregroundStyle(BenchTheme.pewter)
            Text(value)
                .font(BenchTheme.monoSpec(16, weight: .bold))
                .foregroundStyle(color)
        }
        .frame(maxWidth: .infinity)
        .padding(.vertical, 10)
        .benchCard(cornerRadius: 14)
    }

    private func filterChip(title: String, isSelected: Bool, action: @escaping () -> Void) -> some View {
        Button {
            HapticsManager.shared.detent(intensity: 0.35)
            action()
        } label: {
            Text(title)
                .font(.caption.weight(.semibold))
                .foregroundStyle(isSelected ? BenchTheme.obsidian : BenchTheme.pearl)
                .padding(.horizontal, 12)
                .padding(.vertical, 7)
                .background(
                    Capsule().fill(isSelected ? BenchTheme.brass : BenchTheme.slateSurface.opacity(0.85))
                )
                .overlay(
                    Capsule().stroke(isSelected ? BenchTheme.brassBright : BenchTheme.slateBorder, lineWidth: 0.8)
                )
        }
        .buttonStyle(.plain)
    }
}

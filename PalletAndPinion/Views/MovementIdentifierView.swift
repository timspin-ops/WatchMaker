import SwiftUI

/// Offline-first "What's Inside My Watch?" Movement Identifier:
/// 1) Watch Makes & Models Lookup (common real-world examples — verify under caseback!)
/// 2) Maker's Marks & Bridge Stamping Clues (where stamps live, what to look for)
/// 3) Same-Architecture Cross-Reference (Swiss / Japanese / Chinese clones & subtle diffs)
/// 4) Visual Quick-ID Specs (winding, complication, stem release, center vs small seconds)
struct MovementIdentifierView: View {
    @EnvironmentObject private var store: BenchStore
    @Environment(\.dismiss) private var dismiss

    enum IDTab: String, CaseIterable, Identifiable {
        case watches = "Watches"
        case marks = "Maker Marks"
        case clones = "Clones / Equiv."
        var id: String { rawValue }
    }

    @State private var selectedTab: IDTab = .watches
    @State private var searchText = ""

    private struct WatchExample: Identifiable {
        let id = UUID()
        let make: String
        let model: String
        let caliberID: String
        let caliberLabel: String
        let note: String
    }

    private struct MakerMarkClue: Identifiable {
        let id = UUID()
        let caliberID: String
        let title: String
        let stampLocation: String
        let visualClues: String
        let stemRelease: String
    }

    private struct CloneFamily: Identifiable {
        let id = UUID()
        let familyTitle: String
        let caliberID: String
        let equivalents: [String]
        let keyDifferences: String
    }

    private let watchExamples: [WatchExample] = [
        WatchExample(make: "Seiko", model: "SKX007 / SKX009 / SNK809", caliberID: "seiko-7s26", caliberLabel: "Seiko 7S26", note: "Automatic-only (no hacking, no hand-winding)."),
        WatchExample(make: "Seiko", model: "5 Sports SRPD / SRPE", caliberID: "seiko-4r36", caliberLabel: "Seiko 4R36", note: "Branded sibling to TMI NH36A (hacking + hand-wind)."),
        WatchExample(make: "Seiko / Microbrands", model: "SRPB / Many Dive & Field Microbrands", caliberID: "tmi-nh35a", caliberLabel: "TMI NH35A", note: "Date-only sibling to 4R35; common in Invicta Pro Diver, San Martin, Pagani Design."),
        WatchExample(make: "Microbrands / Mods", model: "Custom Day-Date Builds & Field Watches", caliberID: "tmi-nh36a", caliberLabel: "TMI NH36A", note: "Day-date workhorse; check dial crown position (3h vs 3.8h vs 4h)."),
        WatchExample(make: "Seiko / Microbrands", model: "SSK001 / SSK003 & NH34 GMT Homages", caliberID: "tmi-nh34a", caliberLabel: "TMI NH34A", note: "Caller GMT (24h hand). Seiko-branded equivalent is 4R34."),
        WatchExample(make: "Citizen / Microbrands", model: "Tsuyosa / Classic Affordable Autos", caliberID: "miyota-8215", caliberLabel: "Miyota 8215", note: "Unidirectional CCW rotor; indirect sweep seconds. Citizen 8210 is close sibling."),
        WatchExample(make: "Baltic / Lorier / Microbrands", model: "Slim Hi-Beat 28,800 vph Dress & Divers", caliberID: "miyota-9015", caliberLabel: "Miyota 9015", note: "3.90 mm slim; hacking + hand-wind; 3-screw rotor. No-date version is 9039."),
        WatchExample(make: "Tissot / Hamilton / Oris / Tudor (older)", model: "Classic Swiss 3-Hand Autos", caliberID: "eta-2824-sw200", caliberLabel: "ETA 2824-2 / SW200-1", note: "Always check stamp under balance cock (25J = 2824-2, 26J = SW200-1)."),
        WatchExample(make: "Panerai (base) / Pilot Watches", model: "Large 36.6 mm Manual-Wind Pilots & Pocket Watches", caliberID: "eta-6497-1", caliberLabel: "ETA / Unitas 6497-1", note: "Small seconds at 9 o'clock (6498-1 puts small seconds at 6 o'clock)."),
        WatchExample(make: "Tissot / Hamilton / Sinn / Fortis", model: "Classic Automatic Chronographs (3-Register)", caliberID: "valjoux-7750", caliberLabel: "Valjoux / ETA 7750", note: "12h/6h/9h subdials + day-date at 3h; distinctive unidirectional rotor wobble."),
    ]

    private let makerMarks: [MakerMarkClue] = [
        MakerMarkClue(
            caliberID: "eta-6497-1",
            title: "Unitas / ETA 6497-1",
            stampLocation: "Engraved beside/under the balance cock or mainplate recess",
            visualClues: "Large 36.6 mm pocket-watch layout, manual wind (no rotor), big exposed ratchet & crown wheels, small seconds at 9h.",
            stemRelease: "Threaded setting lever screw (#5443) — pull to Pos. 2, turn 1–1.5 turns CCW ONLY."
        ),
        MakerMarkClue(
            caliberID: "eta-2824-sw200",
            title: "ETA 2824-2 / Sellita SW200-1",
            stampLocation: "Mainplate directly beneath the balance wheel",
            visualClues: "ETA shield + '2824-2' (25J) or Sellita 'SW200-1' (26J). Twin copper/gilt reversing wheels visible under auto bridge.",
            stemRelease: "Push-button detent — pull crown to Pos. 2 (time-setting), press gently."
        ),
        MakerMarkClue(
            caliberID: "tmi-nh35a",
            title: "TMI NH35A",
            stampLocation: "Stamped on the automatic rotor blade ('SII' / 'TMI' / 'NH35A')",
            visualClues: "Unadorned brushed steel rotor, Magic Lever pawl arm visible when rotor turns, grey plastic spacer ring, 24 jewels.",
            stemRelease: "Push-button dimple — crown PUSHED ALL THE WAY IN (Pos. 0)."
        ),
        MakerMarkClue(
            caliberID: "tmi-nh36a",
            title: "TMI NH36A",
            stampLocation: "Stamped on the rotor ('NH36A' / '24 JEWELS')",
            visualClues: "Identical back-side layout to NH35A; dial side adds a bilingual day disc + retaining C-clip.",
            stemRelease: "Push-button dimple — crown PUSHED ALL THE WAY IN (Pos. 0)."
        ),
        MakerMarkClue(
            caliberID: "tmi-nh34a",
            title: "TMI NH34A",
            stampLocation: "Stamped on the rotor ('NH34A' / '24 JEWELS')",
            visualClues: "Same base plate as NH35A; dial side has taller GMT post + 24h wheel under a curved foil dial washer.",
            stemRelease: "Push-button dimple — crown PUSHED ALL THE WAY IN (Pos. 0)."
        ),
        MakerMarkClue(
            caliberID: "seiko-7s26",
            title: "Seiko 7S26 (A / B / C)",
            stampLocation: "Stamped on rotor ('7S26A', '7S26B', or '7S26C')",
            visualClues: "21 jewels, Magic Lever, NO manual winding gear on barrel side, NO hacking lever. 7S26B/C show slotted Etachron-style stud.",
            stemRelease: "Push-button dimple — crown PUSHED ALL THE WAY IN (Pos. 0)."
        ),
        MakerMarkClue(
            caliberID: "seiko-4r36",
            title: "Seiko 4R36",
            stampLocation: "Stamped on rotor ('SEIKO' / '4R36A' / '4R36B')",
            visualClues: "Seiko-branded sibling of NH36A; 24 jewels, gold/silver rotor variations, day-date + hacking + hand-wind.",
            stemRelease: "Push-button dimple — crown PUSHED ALL THE WAY IN (Pos. 0)."
        ),
        MakerMarkClue(
            caliberID: "miyota-8215",
            title: "Miyota 8215",
            stampLocation: "Stamped on mainplate/bridge & rotor ('MIYOTA' / '8215' / '21 JEWELS')",
            visualClues: "Gold-brass or nickel plates, distinct raised small center-seconds bridge/wheel, single central rotor screw, Parashock circular spring.",
            stemRelease: "Push-button dimple — crown PUSHED ALL THE WAY IN (Pos. 0)."
        ),
        MakerMarkClue(
            caliberID: "miyota-9015",
            title: "Miyota 9015",
            stampLocation: "Engraved on rotor & slim auto bridge ('MIYOTA 9015' / '24 JEWELS')",
            visualClues: "Very slim (3.90 mm), Geneva-striped auto bridge, 3 small rotor screws around ball bearing, direct-drive center seconds.",
            stemRelease: "Push-button dimple — crown PUSHED ALL THE WAY IN (Pos. 0)."
        ),
        MakerMarkClue(
            caliberID: "valjoux-7750",
            title: "Valjoux / ETA 7750",
            stampLocation: "Stamped under the balance cock ('7750' / ETA shield) & rotor",
            visualClues: "Thick 7.90 mm profile, stacked steel chronograph levers/hammers/cam visible on top plate, 25 jewels, 2 pushers (2h & 4h).",
            stemRelease: "Push-button dimple — crown PUSHED ALL THE WAY IN (Pos. 0)."
        ),
    ]

    private let cloneFamilies: [CloneFamily] = [
        CloneFamily(
            familyTitle: "2824-2 Architecture (Swiss & Clones)",
            caliberID: "eta-2824-sw200",
            equivalents: ["ETA 2824-2 (25J)", "Sellita SW200-1 (26J)", "HKPT PT5000 (25J)", "Seagull ST2130 (26J/28J)"],
            keyDifferences: "Drop-in external dimensions (25.6 × 4.6 mm). SW200-1 adds 1 extra jewel under the ratchet wheel. Chinese clones (PT5000/ST2130) often show slightly rougher bevels, different regulator stamps, and occasionally tighter keyless tolerances — inspect screw threads carefully."
        ),
        CloneFamily(
            familyTitle: "6497-1 Architecture (Manual Pilot / Pocket)",
            caliberID: "eta-6497-1",
            equivalents: ["Unitas 6497 (vintage)", "ETA 6497-1 (18,000 vph)", "Seagull ST3600 (clone)", "Hangzhou 9000 series"],
            keyDifferences: "External dimensions match (36.6 × 4.5 mm). Clones like ST3600 frequently have swan-neck regulators, blued screws, or extra engraving; internal screw pitches and jewel depths may differ slightly from genuine ETA parts."
        ),
        CloneFamily(
            familyTitle: "Seiko 4R3x / TMI NH3x Siblings",
            caliberID: "tmi-nh35a",
            equivalents: ["Seiko 4R35 = TMI NH35A (date)", "Seiko 4R36 = TMI NH36A (day-date)", "Seiko 4R34 = TMI NH34A (GMT)", "Seiko 4R38 (open-heart)"],
            keyDifferences: "Same core architecture built by Seiko Instruments / TMI. Differences are mainly rotor branding, plastic spacer ring color (grey vs black), and minor A/B revision codes. Most internal wheels, bridges, and gaskets interchange directly."
        ),
        CloneFamily(
            familyTitle: "Valjoux 7750 Chronograph Family",
            caliberID: "valjoux-7750",
            equivalents: ["Valjoux / ETA 7750 (25J)", "Sellita SW500 (25J)", "La Joux-Perret L100", "Asian / Shanghai 7750 clones (25J/27J)"],
            keyDifferences: "SW500 is largely interchangeable in casing and layout. Asian 7750 clones vary in cam geometry, polymer vs steel blocking levers, and dial-side date mechanisms — NEVER assume a genuine ETA screw or lever fits a clone without measuring first."
        ),
        CloneFamily(
            familyTitle: "Miyota 8-Series Family",
            caliberID: "miyota-8215",
            equivalents: ["Miyota 8215 (date)", "Miyota 8205 (day-date)", "Miyota 821A (open/skeleton)", "Miyota 8315 (60h upgrade)"],
            keyDifferences: "Same 26 mm diameter footprint. Older 8215s do NOT hack; newer batches (2019+) often include hacking. Verify whether your rotor bridge/balance shows a hacking stop lever before assuming."
        ),
    ]

    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                Picker("Section", selection: $selectedTab) {
                    ForEach(IDTab.allCases) { tab in
                        Text(tab.rawValue).tag(tab)
                    }
                }
                .pickerStyle(.segmented)
                .padding(.horizontal, 16)
                .padding(.vertical, 10)

                ScrollView {
                    VStack(alignment: .leading, spacing: 12) {
                        Text("NOTE: Brands occasionally swap movements mid-production. Always verify the actual stamp under the caseback before ordering parts or starting teardown.")
                            .font(.caption)
                            .foregroundStyle(BenchTheme.amberWarn)
                            .padding(12)
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .benchCard(cornerRadius: 12, border: BenchTheme.amberWarn.opacity(0.4))

                        switch selectedTab {
                        case .watches:
                            let items = watchExamples.filter {
                                searchText.isEmpty ||
                                $0.make.localizedCaseInsensitiveContains(searchText) ||
                                $0.model.localizedCaseInsensitiveContains(searchText) ||
                                $0.caliberLabel.localizedCaseInsensitiveContains(searchText)
                            }
                            ForEach(items) { ex in
                                caliberLinkCard(caliberID: ex.caliberID) {
                                    VStack(alignment: .leading, spacing: 4) {
                                        Text("\(ex.make) · \(ex.model)")
                                            .font(.subheadline.weight(.bold))
                                            .foregroundStyle(BenchTheme.pearl)
                                        Text("Likely: \(ex.caliberLabel)")
                                            .font(BenchTheme.monoSpec(10.5, weight: .bold))
                                            .foregroundStyle(BenchTheme.brass)
                                        Text(ex.note)
                                            .font(.caption)
                                            .foregroundStyle(BenchTheme.pewter)
                                    }
                                }
                            }

                        case .marks:
                            let items = makerMarks.filter {
                                searchText.isEmpty ||
                                $0.title.localizedCaseInsensitiveContains(searchText) ||
                                $0.stampLocation.localizedCaseInsensitiveContains(searchText) ||
                                $0.visualClues.localizedCaseInsensitiveContains(searchText)
                            }
                            ForEach(items) { m in
                                caliberLinkCard(caliberID: m.caliberID) {
                                    VStack(alignment: .leading, spacing: 5) {
                                        Text(m.title)
                                            .font(.subheadline.weight(.bold))
                                            .foregroundStyle(BenchTheme.pearl)
                                        Text("STAMP: \(m.stampLocation)")
                                            .font(.caption2.weight(.bold))
                                            .foregroundStyle(BenchTheme.brass)
                                        Text(m.visualClues)
                                            .font(.caption)
                                            .foregroundStyle(BenchTheme.pewter)
                                        Text("STEM: \(m.stemRelease)")
                                            .font(.caption2.weight(.semibold))
                                            .foregroundStyle(BenchTheme.emerald)
                                    }
                                }
                            }

                        case .clones:
                            let items = cloneFamilies.filter {
                                searchText.isEmpty ||
                                $0.familyTitle.localizedCaseInsensitiveContains(searchText) ||
                                $0.equivalents.joined(separator: " ").localizedCaseInsensitiveContains(searchText)
                            }
                            ForEach(items) { fam in
                                caliberLinkCard(caliberID: fam.caliberID) {
                                    VStack(alignment: .leading, spacing: 6) {
                                        Text(fam.familyTitle)
                                            .font(.subheadline.weight(.bold))
                                            .foregroundStyle(BenchTheme.pearl)
                                        Text(fam.equivalents.joined(separator: "  ·  "))
                                            .font(BenchTheme.monoSpec(10, weight: .semibold))
                                            .foregroundStyle(BenchTheme.brass)
                                        Text(fam.keyDifferences)
                                            .font(.caption)
                                            .foregroundStyle(BenchTheme.pewter)
                                    }
                                }
                            }
                        }
                    }
                    .padding(16)
                }
            }
            .searchable(text: $searchText, prompt: "Search make, model, stamp, or clone...")
            .benchBackdrop()
            .navigationTitle("ID My Movement")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") { dismiss() }
                        .foregroundStyle(BenchTheme.brass)
                }
            }
        }
    }

    @ViewBuilder
    private func caliberLinkCard<Content: View>(caliberID: String, @ViewBuilder content: () -> Content) -> some View {
        if let cal = store.calibers.first(where: { $0.id == caliberID }) {
            NavigationLink {
                CaliberDetailView(caliber: cal)
            } label: {
                HStack(spacing: 12) {
                    content()
                        .frame(maxWidth: .infinity, alignment: .leading)
                    Image(systemName: "chevron.right")
                        .font(.caption.weight(.bold))
                        .foregroundStyle(BenchTheme.brass)
                }
                .padding(14)
                .benchCard(cornerRadius: 16, border: BenchTheme.brass.opacity(0.28))
            }
            .buttonStyle(.plain)
        } else {
            content()
                .padding(14)
                .benchCard(cornerRadius: 16)
        }
    }
}

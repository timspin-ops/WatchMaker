import SwiftUI

/// Simple, plain-English Movement Identifier:
/// Default = 3-question step-by-step field guide (ONE simple question at a time!).
/// Quiet secondary toggle gives full lookup lists for Watch Brands, Maker Marks & Clones.
struct MovementIdentifierView: View {
    @EnvironmentObject private var store: BenchStore
    @Environment(\.dismiss) private var dismiss
    var onSelectCaliber: ((Caliber) -> Void)? = nil

    enum IDSection: String, CaseIterable, Identifiable {
        case guide = "Step-by-Step"
        case watches = "Watches"
        case marks = "Stamps"
        case clones = "Clones"
        var id: String { rawValue }
    }

    @State private var section: IDSection = .guide
    @State private var searchText = ""

    // Dead-simple 3-step guide state (one question on screen at a time!)
    @State private var step: Int = 1 // 1=winding, 2=dial, 3=size, 4=results
    @State private var pickWinding: String? = nil
    @State private var pickDial: String? = nil
    @State private var pickSize: String? = nil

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
        WatchExample(make: "Seiko", model: "SKX007 / SKX009 / SNK809", caliberID: "seiko-7s26", caliberLabel: "Seiko 7S26", note: "Auto-only (no hacking, no hand-wind)."),
        WatchExample(make: "Seiko", model: "Seiko 5 SNZF17 / SNZH55", caliberID: "seiko-7s36", caliberLabel: "Seiko 7S36", note: "23J sibling to 7S26."),
        WatchExample(make: "Seiko", model: "5 Sports SRPD / SRPE / Samurai", caliberID: "seiko-4r36", caliberLabel: "Seiko 4R36", note: "Branded twin of TMI NH36A."),
        WatchExample(make: "Seiko", model: "SARB033 / Alpinist / SPB143", caliberID: "seiko-6r15", caliberLabel: "Seiko 6R15 / 6R35", note: "Spron 510 upgrade (50–70h reserve)."),
        WatchExample(make: "Seiko (Vintage)", model: "6309-7040 Turtle", caliberID: "seiko-6309", caliberLabel: "Seiko 6309A", note: "17J vintage diver auto-only."),
        WatchExample(make: "Microbrands", model: "Invicta Pro Diver / San Martin", caliberID: "tmi-nh35a", caliberLabel: "TMI NH35A", note: "Date-only workhorse."),
        WatchExample(make: "Microbrands", model: "Day-Date Mods & Field Watches", caliberID: "tmi-nh36a", caliberLabel: "TMI NH36A", note: "Check crown position (3h/3.8h/4h)."),
        WatchExample(make: "Seiko / Microbrands", model: "SSK001 / NH34 GMT", caliberID: "tmi-nh34a", caliberLabel: "TMI NH34A", note: "Caller GMT (24h hand)."),
        WatchExample(make: "Orient", model: "Kamasu / Ray II / Bambino", caliberID: "orient-f6922", caliberLabel: "Orient F6922", note: "22J hacking/hand-wind (OEM: YN56A)."),
        WatchExample(make: "Citizen / Microbrands", model: "Tsuyosa / 3-Hand Autos", caliberID: "miyota-8215", caliberLabel: "Miyota 8215", note: "CCW rotor, indirect seconds."),
        WatchExample(make: "Citizen / Timex", model: "Budget Day-Date Autos", caliberID: "miyota-8205", caliberLabel: "Miyota 8205", note: "Day-date sibling to 8215."),
        WatchExample(make: "Citizen / Bulova", model: "60h Dress Autos", caliberID: "miyota-8315", caliberLabel: "Miyota 8315", note: "60h reserve + hacking."),
        WatchExample(make: "Baltic / Lorier / Traska", model: "Slim Hi-Beat Date Autos", caliberID: "miyota-9015", caliberLabel: "Miyota 9015", note: "3.90 mm slim, 3-screw rotor."),
        WatchExample(make: "Baltic / Lorier", model: "Slim No-Date Autos", caliberID: "miyota-9039", caliberLabel: "Miyota 9039", note: "No phantom date position."),
        WatchExample(make: "Lorier / Traska", model: "Flyer / True GMT", caliberID: "miyota-9075", caliberLabel: "Miyota 9075", note: "Jumping local hour hand."),
        WatchExample(make: "Tissot / Hamilton / Oris", model: "Classic Swiss 3-Hand Autos", caliberID: "eta-2824-sw200", caliberLabel: "ETA 2824-2 / SW200-1", note: "25J = 2824-2, 26J = SW200-1."),
        WatchExample(make: "Mido / Tissot / Oris", model: "Swiss Day-Date Autos", caliberID: "eta-2836-2", caliberLabel: "ETA 2836-2 / SW220-1", note: "+0.45 mm thicker for day disc."),
        WatchExample(make: "Longines / IWC / Tudor", model: "Slim Luxury Date Autos", caliberID: "eta-2892-a2", caliberLabel: "ETA 2892-A2 / SW300-1", note: "3.60 mm slim, 3-screw rotor."),
        WatchExample(make: "Tudor / Christopher Ward", model: "Swiss Caller GMT", caliberID: "eta-2893-2", caliberLabel: "ETA 2893-2 / SW330-2", note: "Quick-set 24h hand."),
        WatchExample(make: "Microbrands", model: "2824-2 Drop-In Autos", caliberID: "pt5000", caliberLabel: "HKPT PT5000", note: "25J Chinese 2824-2 clone."),
        WatchExample(make: "Bauhaus Indies", model: "Ronda Mecano Autos", caliberID: "ronda-r150", caliberLabel: "Ronda R150", note: "4.40 mm Swiss auto."),
        WatchExample(make: "Sinn / Baltic / Serica", model: "Slim Swiss A10 / M100", caliberID: "soprod-m100", caliberLabel: "Soprod M100", note: "3.60 mm slim auto."),
        WatchExample(make: "Panerai / Pilot", model: "36.6 mm Manual (9h Sec)", caliberID: "eta-6497-1", caliberLabel: "ETA / Unitas 6497-1", note: "Small seconds at 9 o'clock."),
        WatchExample(make: "Stowa / Pilot", model: "36.6 mm Manual (6h Sec)", caliberID: "eta-6498-1", caliberLabel: "ETA / Unitas 6498-1", note: "Small seconds at 6 o'clock."),
        WatchExample(make: "Steinhart / Practice Kits", model: "6497-Style Manual Pilots", caliberID: "seagull-st3600", caliberLabel: "Seagull ST3600", note: "Usually 21,600 vph."),
        WatchExample(make: "Nomos / Junghans / Stowa", model: "Ultra-Thin Dress Manuals", caliberID: "eta-7001", caliberLabel: "ETA / Peseux 7001", note: "2.50 mm tall, 6h seconds."),
        WatchExample(make: "Vintage Military", model: "1950s–70s Wehrmachtswerk", caliberID: "as-1130", caliberLabel: "A. Schild AS 1130", note: "17J 13''' manual."),
        WatchExample(make: "Omega Vintage", model: "Seamaster / Genève / De Ville", caliberID: "omega-565", caliberLabel: "Omega Cal. 565", note: "Rose-copper 24J auto."),
        WatchExample(make: "Vostok", model: "Amphibia / Komandirskie", caliberID: "vostok-2416b", caliberLabel: "Vostok 2416B", note: "Bayonet ring caseback, 31J."),
        WatchExample(make: "Tissot / Hamilton / Sinn", model: "3-Register Auto Chronos", caliberID: "valjoux-7750", caliberLabel: "Valjoux / ETA 7750", note: "12/6/9 subdials + day-date."),
        WatchExample(make: "Oris / Sinn / Damasko", model: "Modern Swiss Chronos", caliberID: "sellita-sw500", caliberLabel: "Sellita SW500 / SW510", note: "7750 architecture, 56–62h."),
        WatchExample(make: "Tudor / Speedmaster Reduced", model: "Modular Auto Chronos", caliberID: "eta-2894-2", caliberLabel: "ETA 2894-2", note: "2892 base + #8510 chrono module."),
        WatchExample(make: "Seagull 1963 / Baltic", model: "Column-Wheel Chronos", caliberID: "seagull-st1901", caliberLabel: "Seagull ST1901", note: "Manual, 2h/4h pushers."),
        WatchExample(make: "Vintage 1940s–60s", model: "2-Register Cam Chronos", caliberID: "landeron-48", caliberLabel: "Landeron 48 / 248", note: "2h=Start, 4h=Stop & Reset."),
        WatchExample(make: "Vintage Daytona / Heuer", model: "3-Register Column-Wheel", caliberID: "valjoux-72", caliberLabel: "Valjoux 72", note: "17J manual, 9-pillar wheel."),
    ]

    private let makerMarks: [MakerMarkClue] = [
        MakerMarkClue(caliberID: "eta-6497-1", title: "Unitas / ETA 6497-1", stampLocation: "Beside/under balance cock", visualClues: "36.6 mm manual, small sec 9h, straight layout.", stemRelease: "Screw #5443 — Pos. 2, 1–1.5 turns CCW only."),
        MakerMarkClue(caliberID: "eta-6498-1", title: "Unitas / ETA 6498-1", stampLocation: "Beside/under balance cock", visualClues: "36.6 mm manual, small sec 6h, L-shaped layout.", stemRelease: "Screw #5443 — Pos. 2, 1–1.5 turns CCW only."),
        MakerMarkClue(caliberID: "eta-7001", title: "ETA / Peseux 7001", stampLocation: "Mainplate under balance", visualClues: "23.3 × 2.5 mm ultra-thin manual, 6h sec.", stemRelease: "Screw #5443 — Pos. 2, 1–1.5 turns CCW only."),
        MakerMarkClue(caliberID: "as-1130", title: "A. Schild AS 1130", stampLocation: "Under balance ('AS 1130')", visualClues: "29.0 mm manual, small sec 6h.", stemRelease: "Screw #5443 — Pos. 0, 1–1.5 turns CCW only."),
        MakerMarkClue(caliberID: "tmi-nh35a", title: "TMI NH35A", stampLocation: "Rotor blade ('TMI / NH35A')", visualClues: "24J, Magic Lever, date only.", stemRelease: "Push-detent dimple — Pos. 0."),
        MakerMarkClue(caliberID: "tmi-nh36a", title: "TMI NH36A", stampLocation: "Rotor blade ('NH36A')", visualClues: "24J, day-date + C-clip.", stemRelease: "Push-detent dimple — Pos. 0."),
        MakerMarkClue(caliberID: "miyota-8215", title: "Miyota 8215", stampLocation: "Rotor ('MIYOTA 8215')", visualClues: "21J, single rotor screw, indirect seconds.", stemRelease: "Push-detent dimple — Pos. 0."),
        MakerMarkClue(caliberID: "miyota-9015", title: "Miyota 9015", stampLocation: "Rotor ('MIYOTA 9015')", visualClues: "24J, 3.9 mm slim, 3-screw rotor.", stemRelease: "Push-detent dimple — Pos. 0."),
        MakerMarkClue(caliberID: "eta-2824-sw200", title: "ETA 2824-2 / SW200-1", stampLocation: "Under balance wheel", visualClues: "25J (ETA) / 26J (SW200), red reversers.", stemRelease: "Push-detent — Pos. 2."),
        MakerMarkClue(caliberID: "eta-2892-a2", title: "ETA 2892-A2 / SW300-1", stampLocation: "Under balance wheel", visualClues: "3.6 mm slim, 3-screw rotor hub.", stemRelease: "Push-detent — Pos. 2."),
        MakerMarkClue(caliberID: "omega-565", title: "Omega Cal. 565", stampLocation: "Rose-copper bridge", visualClues: "Copper plated 24J auto, swan-neck.", stemRelease: "Push-detent — Pos. 0."),
        MakerMarkClue(caliberID: "valjoux-7750", title: "Valjoux / ETA 7750", stampLocation: "Under balance & rotor", visualClues: "7.9 mm thick, stacked steel cam levers.", stemRelease: "Push-detent — Pos. 0."),
        MakerMarkClue(caliberID: "seagull-st1901", title: "Seagull ST1901", stampLocation: "Column wheel bridge", visualClues: "7-pillar column wheel, manual chrono.", stemRelease: "Push-detent — Pos. 0."),
        MakerMarkClue(caliberID: "valjoux-72", title: "Valjoux 72", stampLocation: "Under balance ('72')", visualClues: "9-pillar column wheel, 3 registers.", stemRelease: "Screw #5443 — Pos. 2."),
    ]

    private let cloneFamilies: [CloneFamily] = [
        CloneFamily(familyTitle: "2824-2 Family", caliberID: "eta-2824-sw200", equivalents: ["ETA 2824-2 (25J)", "Sellita SW200-1 (26J)", "PT5000 (25J)", "ST2130"], keyDifferences: "Same 25.6 × 4.6 mm footprint. SW200-1 adds 1 jewel under the ratchet wheel."),
        CloneFamily(familyTitle: "2892-A2 Slim Family", caliberID: "eta-2892-a2", equivalents: ["ETA 2892-A2 (21J)", "Sellita SW300-1 (25J)", "ETA 2893-2 GMT"], keyDifferences: "3.6 mm slim 3-screw rotor hub. Soprod M100 shares casing only."),
        CloneFamily(familyTitle: "6497 / 6498 & ST3600", caliberID: "eta-6497-1", equivalents: ["Unitas 6497-1 (9h sec)", "Unitas 6498-1 (6h sec)", "Seagull ST3600"], keyDifferences: "36.6 mm manual. ST3600 runs at 21,600 vph instead of 18,000."),
        CloneFamily(familyTitle: "Seiko 4R / NH3x / 6R15", caliberID: "tmi-nh35a", equivalents: ["4R35 = NH35A", "4R36 = NH36A", "4R34 = NH34A", "6R15"], keyDifferences: "Same Magic Lever core. 7S26/7S36 drop hacking & hand-winding."),
        CloneFamily(familyTitle: "Valjoux 7750 / SW500", caliberID: "valjoux-7750", equivalents: ["Valjoux 7750", "Sellita SW500", "SW510"], keyDifferences: "Close drop-in layout; SW500 gives longer 56–62h power reserve."),
    ]

    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                Picker("View", selection: $section) {
                    ForEach(IDSection.allCases) { s in
                        Text(s.rawValue).tag(s)
                    }
                }
                .pickerStyle(.segmented)
                .padding(.horizontal, 16)
                .padding(.vertical, 10)

                ScrollView {
                    VStack(alignment: .leading, spacing: 12) {
                        switch section {
                        case .guide: simpleGuideView
                        case .watches: watchesList
                        case .marks: marksList
                        case .clones: clonesList
                        }
                    }
                    .padding(16)
                }
            }
            .benchBackdrop()
            .navigationTitle("Identify Movement")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") { dismiss() }
                        .foregroundStyle(BenchTheme.brass)
                }
            }
        }
    }

    // MARK: - Dead-Simple 3-Step Visual Field Guide

    private var guideMatches: [Caliber] {
        store.calibers.filter { cal in
            if let w = pickWinding, cal.windingType.rawValue != w { return false }
            let hay = (cal.complications.joined(separator: " ") + " " + cal.summary + " " + cal.name).lowercased()
            if let d = pickDial {
                switch d {
                case "Time / Date":
                    if cal.layer3D.hasDayWheel || hay.contains("gmt") || cal.layer3D.hasChronograph { return false }
                    if ["eta-6497-1", "eta-6498-1", "eta-7001", "as-1130", "seagull-st3600"].contains(cal.id) { return false }
                case "Day + Date":
                    if !cal.layer3D.hasDayWheel && !hay.contains("day") { return false }
                case "GMT (24h hand)":
                    if !hay.contains("gmt") && !hay.contains("24h") { return false }
                case "Small Seconds":
                    if !["eta-6497-1", "eta-6498-1", "eta-7001", "as-1130", "seagull-st3600"].contains(cal.id) { return false }
                case "Sub-dials":
                    if !cal.layer3D.hasChronograph && cal.windingType != .chronograph { return false }
                default: break
                }
            }
            if let sz = pickSize {
                let mm = Double(cal.specs.diameterMM.filter { ("0"..."9").contains($0) || $0 == "." }) ?? 26.0
                if sz == "Small" && mm > 26.2 { return false }
                if sz == "Standard" && (mm < 25.6 || mm > 30.2) { return false }
                if sz == "Large" && mm < 30.0 { return false }
            }
            return true
        }
    }

    private var simpleGuideView: some View {
        VStack(alignment: .leading, spacing: 14) {
            // Simple progress bar + Start Over
            HStack {
                Text(step <= 3 ? "STEP \(step) OF 3" : "POSSIBLE MATCHES (\(guideMatches.count))")
                    .font(BenchTheme.monoSpec(10, weight: .bold))
                    .foregroundStyle(BenchTheme.emerald)
                Spacer()
                if step > 1 || pickWinding != nil {
                    Button("Start Over") {
                        step = 1; pickWinding = nil; pickDial = nil; pickSize = nil
                    }
                    .font(.caption.weight(.bold))
                    .foregroundStyle(BenchTheme.brass)
                }
            }

            HStack(spacing: 5) {
                ForEach(1...3, id: \.self) { i in
                    Rectangle()
                        .fill(i <= min(step, 3) ? BenchTheme.emerald : BenchTheme.slateSurface)
                        .frame(height: 3.5)
                }
            }

            if step == 1 {
                Text("Look at the back of the watch.\nDoes it have a spinning weight?")
                    .font(BenchTheme.displayTitle(23))
                    .foregroundStyle(BenchTheme.pearl)
                choiceCard("Yes — Spinning Weight (Automatic)", "Winds itself from wrist motion. Most modern Seiko, Miyota, and ETA autos.", "arrow.triangle.2.circlepath") {
                    pickWinding = "Automatic"; step = 2
                }
                choiceCard("No — Hand-Wound Only", "Flat bridges with exposed gears and no rotor. Unitas 6497/6498, Peseux 7001, AS 1130.", "hand.tap") {
                    pickWinding = "Manual"; step = 2
                }
                choiceCard("Has Two Side Pushers (Chronograph)", "Stopwatch buttons at 2 and 4 o'clock. Valjoux 7750, ST1901, Valjoux 72.", "stopwatch") {
                    pickWinding = "Chronograph"; step = 2
                }
                choiceCard("Not Sure — Skip This Step", "Keep all movement types.", "forward") {
                    pickWinding = nil; step = 2
                }
            } else if step == 2 {
                Text("Look at the dial.\nWhat hands or windows do you see?")
                    .font(BenchTheme.displayTitle(23))
                    .foregroundStyle(BenchTheme.pearl)
                choiceCard("Simple 3-Hand or Date Only", "Center seconds hand, optional single date window.", "calendar") {
                    pickDial = "Time / Date"; step = 3
                }
                choiceCard("Day + Date Windows", "Shows both MON–SUN and 1–31.", "calendar.day.timeline.left") {
                    pickDial = "Day + Date"; step = 3
                }
                choiceCard("Extra 24-Hour GMT Hand", "Fourth central hand for a second time zone.", "globe") {
                    pickDial = "GMT (24h hand)"; step = 3
                }
                choiceCard("Small Seconds Sub-dial (6:00 or 9:00)", "Little seconds dial instead of a big sweep hand.", "clock") {
                    pickDial = "Small Seconds"; step = 3
                }
                choiceCard("Multiple Stopwatch Sub-dials", "2 or 3 small registers for elapsed minutes/hours.", "timer") {
                    pickDial = "Sub-dials"; step = 3
                }
                backButton
            } else if step == 3 {
                Text("Roughly how wide is the movement?")
                    .font(BenchTheme.displayTitle(23))
                    .foregroundStyle(BenchTheme.pearl)
                Text("Measure across the brass/silver plate (not the outer case).")
                    .font(.caption)
                    .foregroundStyle(BenchTheme.pewter)
                choiceCard("Small / Dress (23–26 mm)", "Smaller vintage or thin dress watches (ETA 2824/2892, 7001, Vostok).", "ruler") {
                    pickSize = "Small"; step = 4
                }
                choiceCard("Standard (26–30 mm)", "Most everyday dive, field, and dress watches (NH35, Miyota, 7750, AS 1130).", "ruler") {
                    pickSize = "Standard"; step = 4
                }
                choiceCard("Large / Pilot (30 mm+)", "Big pilot or vintage pocket-watch sizes (Unitas 6497/6498, ST1901).", "ruler") {
                    pickSize = "Large"; step = 4
                }
                choiceCard("Skip Size — Show All \(guideMatches.count) Matches", "See every movement matching your first two answers.", "list.bullet") {
                    pickSize = nil; step = 4
                }
                backButton
            } else {
                Text("Double-check the tiny stamp under the balance wheel or on the rotor.")
                    .font(.caption)
                    .foregroundStyle(BenchTheme.amberWarn)
                    .padding(10)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .benchCard(cornerRadius: 7, border: BenchTheme.amberWarn.opacity(0.45))

                if guideMatches.isEmpty {
                    Text("No exact match. Tap Back to broaden one answer.")
                        .font(.subheadline)
                        .foregroundStyle(BenchTheme.pewter)
                        .padding(14)
                        .benchCard(cornerRadius: 8)
                } else {
                    ForEach(guideMatches) { cal in
                        VStack(alignment: .leading, spacing: 8) {
                            HStack(spacing: 10) {
                                Image(CaliberHeroArt.imageName(for: cal))
                                    .resizable()
                                    .scaledToFill()
                                    .frame(width: 46, height: 46)
                                    .clipShape(RoundedRectangle(cornerRadius: 6))
                                VStack(alignment: .leading, spacing: 2) {
                                    Text(cal.name)
                                        .font(BenchTheme.displayTitle(17))
                                        .foregroundStyle(BenchTheme.pearl)
                                    Text("\(cal.specs.diameterMM) · \(cal.specs.jewels)J · \(cal.specs.vph) vph")
                                        .font(BenchTheme.monoSpec(9.5))
                                        .foregroundStyle(BenchTheme.brass)
                                }
                                Spacer()
                            }
                            HStack(spacing: 8) {
                                if let onSelectCaliber {
                                    Button {
                                        onSelectCaliber(cal)
                                        dismiss()
                                    } label: {
                                        Text("Open on Bench")
                                            .font(BenchTheme.monoSpec(10, weight: .bold))
                                            .foregroundStyle(BenchTheme.onAccent)
                                            .padding(.horizontal, 12)
                                            .padding(.vertical, 7)
                                            .background(BenchTheme.emerald, in: RoundedRectangle(cornerRadius: 6))
                                    }
                                    .buttonStyle(.plain)
                                }
                                NavigationLink {
                                    PieceByPieceBenchView(caliber: cal, initialMode: .teardown)
                                } label: {
                                    Text("Tear Down ↓")
                                        .font(BenchTheme.monoSpec(10, weight: .bold))
                                        .foregroundStyle(BenchTheme.onAccent)
                                        .padding(.horizontal, 12)
                                        .padding(.vertical, 7)
                                        .background(BenchTheme.brass, in: RoundedRectangle(cornerRadius: 6))
                                }
                                .buttonStyle(.plain)
                                NavigationLink {
                                    CaliberDetailView(caliber: cal)
                                } label: {
                                    Text("Specs")
                                        .font(BenchTheme.monoSpec(10, weight: .semibold))
                                        .foregroundStyle(BenchTheme.pearl)
                                        .padding(.horizontal, 10)
                                        .padding(.vertical, 7)
                                        .background(BenchTheme.slateSurface, in: RoundedRectangle(cornerRadius: 6))
                                }
                                .buttonStyle(.plain)
                            }
                        }
                        .padding(12)
                        .benchCard(cornerRadius: 9, border: BenchTheme.brass.opacity(0.32))
                    }
                }
                backButton
            }
        }
    }

    private func choiceCard(_ title: String, _ subtitle: String, _ icon: String, action: @escaping () -> Void) -> some View {
        Button {
            HapticsManager.shared.detent(intensity: 0.35)
            withAnimation(.easeInOut(duration: 0.18)) { action() }
        } label: {
            HStack(spacing: 12) {
                Image(systemName: icon)
                    .font(.title3)
                    .foregroundStyle(BenchTheme.brass)
                    .frame(width: 28)
                VStack(alignment: .leading, spacing: 2) {
                    Text(title)
                        .font(.subheadline.weight(.bold))
                        .foregroundStyle(BenchTheme.pearl)
                    Text(subtitle)
                        .font(.caption)
                        .foregroundStyle(BenchTheme.pewter)
                }
                Spacer()
                Image(systemName: "chevron.right")
                    .font(.caption.weight(.bold))
                    .foregroundStyle(BenchTheme.pewter)
            }
            .padding(13)
            .benchCard(cornerRadius: 8, border: BenchTheme.brass.opacity(0.28))
        }
        .buttonStyle(.plain)
    }

    private var backButton: some View {
        Button {
            step = max(1, step - 1)
        } label: {
            Label("Back", systemImage: "chevron.left")
                .font(.caption.weight(.bold))
                .foregroundStyle(BenchTheme.pewter)
                .padding(.vertical, 6)
        }
        .buttonStyle(.plain)
    }

    // MARK: - Reference Lookup Lists

    private var watchesList: some View {
        VStack(alignment: .leading, spacing: 10) {
            searchBar
            ForEach(watchExamples.filter {
                searchText.isEmpty ||
                $0.make.localizedCaseInsensitiveContains(searchText) ||
                $0.model.localizedCaseInsensitiveContains(searchText) ||
                $0.caliberLabel.localizedCaseInsensitiveContains(searchText)
            }) { ex in
                refRow(caliberID: ex.caliberID, title: "\(ex.make) · \(ex.model)", accent: ex.caliberLabel, body: ex.note)
            }
        }
    }

    private var marksList: some View {
        VStack(alignment: .leading, spacing: 10) {
            searchBar
            ForEach(makerMarks.filter {
                searchText.isEmpty ||
                $0.title.localizedCaseInsensitiveContains(searchText) ||
                $0.visualClues.localizedCaseInsensitiveContains(searchText)
            }) { m in
                refRow(caliberID: m.caliberID, title: m.title, accent: "Stamp: \(m.stampLocation)", body: "\(m.visualClues) Stem: \(m.stemRelease)")
            }
        }
    }

    private var clonesList: some View {
        VStack(alignment: .leading, spacing: 10) {
            searchBar
            ForEach(cloneFamilies.filter {
                searchText.isEmpty ||
                $0.familyTitle.localizedCaseInsensitiveContains(searchText) ||
                $0.equivalents.joined(separator: " ").localizedCaseInsensitiveContains(searchText)
            }) { fam in
                refRow(caliberID: fam.caliberID, title: fam.familyTitle, accent: fam.equivalents.joined(separator: " · "), body: fam.keyDifferences)
            }
        }
    }

    private var searchBar: some View {
        HStack(spacing: 8) {
            Image(systemName: "magnifyingglass").foregroundStyle(BenchTheme.brass)
            TextField("Filter list…", text: $searchText)
                .font(.subheadline)
                .foregroundStyle(BenchTheme.pearl)
        }
        .padding(.horizontal, 10)
        .padding(.vertical, 8)
        .background(BenchTheme.slateDeep, in: RoundedRectangle(cornerRadius: 7))
        .overlay(RoundedRectangle(cornerRadius: 7).stroke(BenchTheme.slateBorder, lineWidth: 0.9))
    }

    @ViewBuilder
    private func refRow(caliberID: String, title: String, accent: String, body: String) -> some View {
        if let cal = store.calibers.first(where: { $0.id == caliberID }) {
            HStack(spacing: 10) {
                NavigationLink {
                    CaliberDetailView(caliber: cal)
                } label: {
                    VStack(alignment: .leading, spacing: 3) {
                        Text(title).font(.subheadline.weight(.bold)).foregroundStyle(BenchTheme.pearl)
                        Text(accent).font(BenchTheme.monoSpec(9.5, weight: .bold)).foregroundStyle(BenchTheme.brass)
                        Text(body).font(.caption).foregroundStyle(BenchTheme.pewter)
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                }
                .buttonStyle(.plain)
                if let onSelectCaliber {
                    Button {
                        onSelectCaliber(cal)
                        dismiss()
                    } label: {
                        Text("Load")
                            .font(BenchTheme.monoSpec(9.0, weight: .bold))
                            .foregroundStyle(BenchTheme.onAccent)
                            .padding(.horizontal, 9)
                            .padding(.vertical, 6)
                            .background(BenchTheme.emerald, in: RoundedRectangle(cornerRadius: 5))
                    }
                    .buttonStyle(.plain)
                }
            }
            .padding(12)
            .benchCard(cornerRadius: 8)
        }
    }
}

import SwiftUI

/// Offline-first "What's Inside My Watch?" Movement Identifier — covers ALL 35 audited calibers:
/// 1) Watch Makes & Models Lookup (common real-world examples — verify under caseback!)
/// 2) Maker's Marks & Bridge Stamping Clues (where stamps live, jewel counts, stem-release method & crown pos.)
/// 3) Same-Architecture Cross-Reference (Swiss / Japanese / Chinese clones & subtle differences)
struct MovementIdentifierView: View {
    @EnvironmentObject private var store: BenchStore
    @Environment(\.dismiss) private var dismiss
    var onSelectCaliber: ((Caliber) -> Void)? = nil

    enum IDTab: String, CaseIterable, Identifiable {
        case wizard = "Wizard"
        case watches = "Watches"
        case marks = "Maker Marks"
        case clones = "Clones / Equiv."
        var id: String { rawValue }
    }

    @State private var selectedTab: IDTab = .wizard
    @State private var searchText = ""
    @State private var wizType: String = "Any"
    @State private var wizComplication: String = "Any"
    @State private var wizSeconds: String = "Any"
    @State private var wizSize: String = "Any"
    @State private var wizClue: String = "Any"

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
        // Seiko / TMI / Orient
        WatchExample(make: "Seiko", model: "SKX007 / SKX009 / SNK809", caliberID: "seiko-7s26", caliberLabel: "Seiko 7S26", note: "Auto-only (no hacking, no hand-winding)."),
        WatchExample(make: "Seiko", model: "Seiko 5 SNZF17 / SNZH55", caliberID: "seiko-7s36", caliberLabel: "Seiko 7S36", note: "23J sibling to 7S26 with lower 3rd-wheel bridge."),
        WatchExample(make: "Seiko", model: "5 Sports SRPD / SRPE / Samurai", caliberID: "seiko-4r36", caliberLabel: "Seiko 4R36", note: "Branded sibling to TMI NH36A (hacking + hand-wind)."),
        WatchExample(make: "Seiko", model: "SARB033 / SARB017 / Sumo / SPB143", caliberID: "seiko-6r15", caliberLabel: "Seiko 6R15 / 6R35", note: "Spron 510 upgrade (23J 50h; 6R35 = 24J 70h)."),
        WatchExample(make: "Seiko (Vintage)", model: "6309-7040 'Turtle' / 6309-7290", caliberID: "seiko-6309", caliberLabel: "Seiko 6309A", note: "17J vintage diver auto-only; side dial screws."),
        WatchExample(make: "Seiko / Microbrands", model: "Invicta Pro Diver / San Martin / Pagani", caliberID: "tmi-nh35a", caliberLabel: "TMI NH35A", note: "Date-only sibling to 4R35; ubiquitous microbrand workhorse."),
        WatchExample(make: "Microbrands / Mods", model: "Custom Day-Date Builds & Field Watches", caliberID: "tmi-nh36a", caliberLabel: "TMI NH36A", note: "Check crown position (3h vs 3.8h vs 4h day disc)."),
        WatchExample(make: "Seiko / Microbrands", model: "SSK001 / SSK003 & NH34 GMT Watches", caliberID: "tmi-nh34a", caliberLabel: "TMI NH34A", note: "Caller GMT (24h hand). Seiko sibling is 4R34."),
        WatchExample(make: "Orient", model: "Kamasu / Ray II / Mako II / Bambino", caliberID: "orient-f6922", caliberLabel: "Orient F6922", note: "In-house 22J hacking/hand-wind (OEM twin: YN56A)."),

        // Citizen / Miyota
        WatchExample(make: "Citizen / Microbrands", model: "Tsuyosa / Affordable 3-Hand Autos", caliberID: "miyota-8215", caliberLabel: "Miyota 8215", note: "Unidirectional CCW rotor; indirect sweep seconds."),
        WatchExample(make: "Citizen / Timex / Microbrands", model: "Budget Day-Date Autos", caliberID: "miyota-8205", caliberLabel: "Miyota 8205", note: "Day-date sibling to 8215 (same 5.67 mm height)."),
        WatchExample(make: "Citizen / Bulova / Microbrands", model: "Upgraded 60h Reserve Dress Autos", caliberID: "miyota-8315", caliberLabel: "Miyota 8315", note: "60h mainspring + hacking + blued screws."),
        WatchExample(make: "Baltic / Lorier / Traska / Halios", model: "Slim Hi-Beat 28,800 vph Date Autos", caliberID: "miyota-9015", caliberLabel: "Miyota 9015", note: "3.90 mm slim; 3-screw rotor; direct-drive seconds."),
        WatchExample(make: "Baltic / Lorier / Microbrands", model: "Slim No-Date Hi-Beat Autos", caliberID: "miyota-9039", caliberLabel: "Miyota 9039", note: "No phantom date position; shorter hand stack than 9015."),
        WatchExample(make: "Lorier Hydra / Traska Venturer / Jack Mason", model: "Accessible True / Flyer GMTs", caliberID: "miyota-9075", caliberLabel: "Miyota 9075", note: "Independent jumping local hour hand; 4.92 mm height."),

        // Swiss Modern 3-Hand & GMT
        WatchExample(make: "Tissot / Hamilton / Oris / Tudor (older)", model: "Classic Swiss 3-Hand Autos", caliberID: "eta-2824-sw200", caliberLabel: "ETA 2824-2 / SW200-1", note: "Check stamp under balance (25J = 2824-2, 26J = SW200-1)."),
        WatchExample(make: "Mido / Tissot / Hamilton / Oris", model: "Swiss Day-Date Autos", caliberID: "eta-2836-2", caliberLabel: "ETA 2836-2 / SW220-1", note: "+0.45 mm thicker than 2824-2 for day disc stack."),
        WatchExample(make: "Longines / Omega (older) / IWC / Tudor", model: "Slim Luxury Swiss Date Autos", caliberID: "eta-2892-a2", caliberLabel: "ETA 2892-A2 / SW300-1", note: "3.60 mm slim; 3-screw rotor hub; 21J ETA / 25J SW300."),
        WatchExample(make: "Tudor / Longines / Christopher Ward", model: "Swiss Caller / Office GMT Autos", caliberID: "eta-2893-2", caliberLabel: "ETA 2893-2 / SW330-2", note: "Independent quick-set 24h hand; 4.10 mm height."),
        WatchExample(make: "Microbrands / Field & Dive Homages", model: "Value 2824-2 Drop-In Autos", caliberID: "pt5000", caliberLabel: "HKPT PT5000", note: "25J 2824-2 clone; check reversing wheels for hand-wind stiffness."),
        WatchExample(make: "Bauhaus / Modern Swiss Indies", model: "Ronda Mecano Auto Watches", caliberID: "ronda-r150", caliberLabel: "Ronda R150", note: "4.40 mm Swiss alternative (NOT internal drop-in for 2824)."),
        WatchExample(make: "Sinn / Baltic / Christopher Ward / Serica", model: "Slim Swiss M100 / A10 Autos", caliberID: "soprod-m100", caliberLabel: "Soprod M100", note: "3.60 mm 2892-footprint alternative (Seiko 4L25 lineage)."),

        // Manual Wind & Vintage
        WatchExample(make: "Panerai (base) / Pilot Watches", model: "36.6 mm Manual-Wind Pilots (9h Sec)", caliberID: "eta-6497-1", caliberLabel: "ETA / Unitas 6497-1", note: "Small seconds at 9 o'clock (Lépine straight layout)."),
        WatchExample(make: "Nomos (early) / Stowa / Pilot Watches", model: "36.6 mm Hunter Manual Pilots (6h Sec)", caliberID: "eta-6498-1", caliberLabel: "ETA / Unitas 6498-1", note: "Small seconds at 6 o'clock (Hunter L-shaped layout)."),
        WatchExample(make: "Steinhart / Parnis / Practice Kits", model: "Affordable 6497-Style Manual Pilots", caliberID: "seagull-st3600", caliberLabel: "Seagull ST3600", note: "Usually 21,600 vph (vs 18,000 vph on ETA 6497-1)."),
        WatchExample(make: "Nomos / Stowa Antea / Junghans / Blancpain", model: "Ultra-Thin Dress Manuals (6h Sec)", caliberID: "eta-7001", caliberLabel: "ETA / Peseux 7001", note: "2.50 mm tall, 23.3 mm Ø; classic thin dress watch movement."),
        WatchExample(make: "Vintage Military / German & Swiss Dress", model: "1950s–70s 'Wehrmachtswerk' Manuals", caliberID: "as-1130", caliberLabel: "A. Schild AS 1130", note: "17J 13''' manual; solid or split-bridge versions."),
        WatchExample(make: "Omega (Vintage 1966–72)", model: "Seamaster / Genève / De Ville Date", caliberID: "omega-565", caliberLabel: "Omega Cal. 565", note: "Rose-copper plated 24J auto; pull-crown pump quick-set."),
        WatchExample(make: "Vostok", model: "Amphibia / Komandirskie Auto", caliberID: "vostok-2416b", caliberLabel: "Vostok 2416B", note: "31J 19,800 vph; bayonet ring caseback & wobbly crown."),

        // Chronographs
        WatchExample(make: "Tissot / Hamilton / Sinn / Fortis / IWC", model: "Classic 3-Register Auto Chronos", caliberID: "valjoux-7750", caliberLabel: "Valjoux / ETA 7750", note: "12h/6h/9h subdials + day-date; unidirectional rotor wobble."),
        WatchExample(make: "Oris / Sinn / Damasko / Bell & Ross", model: "Modern Swiss 7750-Family Chronos", caliberID: "sellita-sw500", caliberLabel: "Sellita SW500 / SW510", note: "SW500 = 25J 6-9-12; SW510 = 27J 3-6-9 / bi-compax."),
        WatchExample(make: "Tudor Heritage / Omega Speedmaster Reduced", model: "Thin Modular Auto Chronographs", caliberID: "eta-2894-2", caliberLabel: "ETA 2894-2", note: "37J: 2892-A2 base + ETA #8510 dial-side chrono module."),
        WatchExample(make: "Seagull 1963 / Baltic / Lorier / Studio Underd0g", model: "Column-Wheel Manual Chronos", caliberID: "seagull-st1901", caliberLabel: "Seagull ST1901", note: "Venus 175 lineage; 7-pillar column wheel; 2h/4h pushers."),
        WatchExample(make: "Vintage 1940s–60s Dress Chronos", model: "Two-Register Cam Chronographs", caliberID: "landeron-48", caliberLabel: "Landeron 48 / 248", note: "Unique pushers: 2h = Start ONLY; 4h = Stop & Reset."),
        WatchExample(make: "Rolex Daytona (vintage) / Heuer / UG", model: "Iconic 3-Register Vintage Chronos", caliberID: "valjoux-72", caliberLabel: "Valjoux 72", note: "17J 9-pillar column wheel + dial-side 12h recorder."),
    ]

    private let makerMarks: [MakerMarkClue] = [
        MakerMarkClue(caliberID: "eta-6497-1", title: "Unitas / ETA 6497-1", stampLocation: "Engraved beside/under balance cock", visualClues: "36.6 mm manual, small sec 9h, straight-line layout, 17J.", stemRelease: "Screw #5443 — Pos. 2, turn 1–1.5 turns CCW only."),
        MakerMarkClue(caliberID: "eta-6498-1", title: "Unitas / ETA 6498-1", stampLocation: "Engraved beside/under balance cock", visualClues: "36.6 mm manual, small sec 6h, L-shaped hunter layout, 17J.", stemRelease: "Screw #5443 — Pos. 2, turn 1–1.5 turns CCW only."),
        MakerMarkClue(caliberID: "eta-7001", title: "ETA / Peseux 7001", stampLocation: "Mainplate under balance / barrel bridge", visualClues: "23.3 mm × 2.50 mm ultra-thin manual, small sec 6h, 17J.", stemRelease: "Screw #5443 — Pos. 2, turn 1–1.5 turns CCW only."),
        MakerMarkClue(caliberID: "as-1130", title: "A. Schild AS 1130", stampLocation: "Under balance wheel ('AS 1130')", visualClues: "29.0 mm manual, small sec 6h, solid or split bridges, 17J.", stemRelease: "Screw #5443 — Pos. 0, turn 1–1.5 turns CCW only."),
        MakerMarkClue(caliberID: "seagull-st3600", title: "Seagull ST3600 / TY3600", stampLocation: "Engraved or plain bridge (6497 clone)", visualClues: "36.6 mm, 21,600 vph, optional swan-neck regulator, 17J.", stemRelease: "Screw #5443 — Pos. 0, turn 1–1.5 turns CCW only."),
        MakerMarkClue(caliberID: "tmi-nh35a", title: "TMI NH35A", stampLocation: "Rotor blade ('TMI' / 'NH35A')", visualClues: "24J, Magic Lever, grey spacer, date only.", stemRelease: "Push-detent dimple — Pos. 0 (pushed IN)."),
        MakerMarkClue(caliberID: "tmi-nh36a", title: "TMI NH36A", stampLocation: "Rotor blade ('NH36A' / '24 JEWELS')", visualClues: "24J, Magic Lever, day-date + C-clip.", stemRelease: "Push-detent dimple — Pos. 0 (pushed IN)."),
        MakerMarkClue(caliberID: "tmi-nh34a", title: "TMI NH34A", stampLocation: "Rotor blade ('NH34A' / '24 JEWELS')", visualClues: "24J, tall GMT post + curved foil dial washer.", stemRelease: "Push-detent dimple — Pos. 0 (pushed IN)."),
        MakerMarkClue(caliberID: "seiko-7s26", title: "Seiko 7S26 (A/B/C)", stampLocation: "Rotor blade ('7S26A/B/C')", visualClues: "21J, NO hand-wind, NO hacking, Magic Lever.", stemRelease: "Push-detent dimple — Pos. 0 (pushed IN)."),
        MakerMarkClue(caliberID: "seiko-7s36", title: "Seiko 7S36 (A/B/C)", stampLocation: "Rotor blade ('7S36A/B/C')", visualClues: "23J, extra lower 3rd-wheel bridge, auto-only.", stemRelease: "Push-detent dimple — Pos. 0 (pushed IN)."),
        MakerMarkClue(caliberID: "seiko-4r36", title: "Seiko 4R36", stampLocation: "Rotor blade ('SEIKO 4R36A/B')", visualClues: "24J, hacking + hand-wind, day-date.", stemRelease: "Push-detent dimple — Pos. 0 (pushed IN)."),
        MakerMarkClue(caliberID: "seiko-6r15", title: "Seiko 6R15 / NE15 / 6R35", stampLocation: "Rotor blade ('6R15C/D' / 'NE15')", visualClues: "23J (6R35: 24J), Etachron regulator, Spron 510.", stemRelease: "Push-detent dimple — Pos. 0 (pushed IN)."),
        MakerMarkClue(caliberID: "seiko-6309", title: "Seiko 6309A", stampLocation: "Rotor blade ('SEIKO 6309A')", visualClues: "17J vintage auto-only, 2 side dial screws.", stemRelease: "Push-detent dimple — Pos. 0 (pushed IN)."),
        MakerMarkClue(caliberID: "orient-f6922", title: "Orient F6922 (YN56A)", stampLocation: "Rotor ('ORIENT F6922')", visualClues: "22J, Magic Lever, LH ratchet screw, hacking.", stemRelease: "Push-detent dimple — Pos. 0 (pushed IN)."),
        MakerMarkClue(caliberID: "miyota-8215", title: "Miyota 8215", stampLocation: "Bridge/rotor ('MIYOTA 8215')", visualClues: "21J, single rotor screw, indirect seconds, Parashock.", stemRelease: "Push-detent dimple — Pos. 0 (pushed IN)."),
        MakerMarkClue(caliberID: "miyota-8205", title: "Miyota 8205", stampLocation: "Bridge/rotor ('MIYOTA 8205')", visualClues: "21J day-date sibling of 8215, 5.67 mm tall.", stemRelease: "Push-detent dimple — Pos. 0 (pushed IN)."),
        MakerMarkClue(caliberID: "miyota-8315", title: "Miyota 8315", stampLocation: "Bridge/rotor ('MIYOTA 8315')", visualClues: "21J, 60h reserve, hacking, blued screws.", stemRelease: "Push-detent dimple — Pos. 0 (pushed IN)."),
        MakerMarkClue(caliberID: "miyota-9015", title: "Miyota 9015", stampLocation: "Rotor & bridge ('MIYOTA 9015')", visualClues: "24J, 3.90 mm slim, 3-screw rotor, Geneva stripes.", stemRelease: "Push-detent dimple — Pos. 0 (pushed IN)."),
        MakerMarkClue(caliberID: "miyota-9039", title: "Miyota 9039", stampLocation: "Rotor & bridge ('MIYOTA 9039')", visualClues: "24J no-date twin of 9015, shorter hand stack.", stemRelease: "Push-detent dimple — Pos. 0 (pushed IN)."),
        MakerMarkClue(caliberID: "miyota-9075", title: "Miyota 9075", stampLocation: "Rotor & bridge ('MIYOTA 9075')", visualClues: "24J true/flyer GMT, 4.92 mm, 3-screw rotor.", stemRelease: "Push-detent dimple — Pos. 0 (pushed IN)."),
        MakerMarkClue(caliberID: "eta-2824-sw200", title: "ETA 2824-2 / Sellita SW200-1", stampLocation: "Mainplate under balance wheel", visualClues: "25J (ETA) / 26J (SW200-1), twin reversing wheels.", stemRelease: "Push-detent — Pos. 2 (time-setting)."),
        MakerMarkClue(caliberID: "eta-2836-2", title: "ETA 2836-2 / Sellita SW220-1", stampLocation: "Mainplate under balance wheel", visualClues: "25J/26J day-date, 5.05 mm height.", stemRelease: "Push-detent — Pos. 2 (time-setting)."),
        MakerMarkClue(caliberID: "eta-2892-a2", title: "ETA 2892-A2 / Sellita SW300-1", stampLocation: "Mainplate under balance wheel", visualClues: "3.60 mm slim, 3-screw rotor hub, 21J/25J.", stemRelease: "Push-detent — Pos. 2 (time-setting)."),
        MakerMarkClue(caliberID: "eta-2893-2", title: "ETA 2893-2 / Sellita SW330-2", stampLocation: "Mainplate under balance wheel", visualClues: "4.10 mm caller GMT, 21J/25J, 3-screw rotor hub.", stemRelease: "Push-detent — Pos. 2 (time-setting)."),
        MakerMarkClue(caliberID: "pt5000", title: "HKPT PT5000", stampLocation: "Under balance ('PT5000' / '25 JEWELS')", visualClues: "2824-2 clone, Novodiac-style shock clip.", stemRelease: "Push-detent — Pos. 2 (light pressure!)."),
        MakerMarkClue(caliberID: "ronda-r150", title: "Ronda R150", stampLocation: "Bridge/rotor ('RONDA R150' / '25 JEWELS')", visualClues: "4.40 mm Swiss auto, Incabloc, proprietary dial feet.", stemRelease: "Push-detent — Pos. 0/I (pushed IN)."),
        MakerMarkClue(caliberID: "soprod-m100", title: "Soprod M100 (A10)", stampLocation: "Rotor/bridge ('SOPROD M100')", visualClues: "3.60 mm slim, 25J, 3-screw rotor hub, Incabloc.", stemRelease: "Push-detent — Pos. 0/I (pushed IN)."),
        MakerMarkClue(caliberID: "omega-565", title: "Omega Cal. 565", stampLocation: "Rose-copper bridge ('OMEGA 565')", visualClues: "24J, 19,800 vph, swan-neck regulator, indirect sec.", stemRelease: "Push-detent pin — Pos. 0 (pushed IN)."),
        MakerMarkClue(caliberID: "vostok-2416b", title: "Vostok 2416B", stampLocation: "Rotor/bridge ('2416B' / '31 JEWELS')", visualClues: "Bayonet ring caseback, 10 ruby reverser rollers.", stemRelease: "Push-detent — Pos. 3 (time-setting)."),
        MakerMarkClue(caliberID: "valjoux-7750", title: "Valjoux / ETA 7750", stampLocation: "Under balance cock ('7750') & rotor", visualClues: "7.90 mm thick, stacked steel cam levers, 25J.", stemRelease: "Push-detent — Pos. 0 (pushed IN)."),
        MakerMarkClue(caliberID: "sellita-sw500", title: "Sellita SW500 / SW510", stampLocation: "Under balance / rotor ('SW500')", visualClues: "25J (SW510: 27J), 50° lift angle, 56–62h reserve.", stemRelease: "Push-detent — Pos. 0 (pushed IN)."),
        MakerMarkClue(caliberID: "eta-2894-2", title: "ETA 2894-2", stampLocation: "Under balance ('2894-2') on 2892 base", visualClues: "37J, 6.10 mm, dial-side #8510 module, 3h small sec.", stemRelease: "Push-detent — Pos. 2 (time-setting)."),
        MakerMarkClue(caliberID: "seagull-st1901", title: "Seagull ST1901", stampLocation: "Visible 7-pillar column wheel & bridge", visualClues: "21J manual chrono, dual-arm Y-hammer, 21,600 vph.", stemRelease: "Push-detent — Pos. 0 (pushed IN)."),
        MakerMarkClue(caliberID: "landeron-48", title: "Landeron 48 / 248", stampLocation: "Under balance ('48' / '248')", visualClues: "17J cam chrono, 2h=Start ONLY, 4h=Stop & Reset.", stemRelease: "Screw #5443 — Pos. 0, turn 1–1.5 turns CCW only."),
        MakerMarkClue(caliberID: "valjoux-72", title: "Valjoux 72", stampLocation: "Under balance ('72' / 'R' stamp)", visualClues: "17J, 9-pillar column wheel, 3 registers + dial 12h.", stemRelease: "Screw #5443 — Pos. 2, turn 1–1.5 turns CCW only."),
    ]

    private let cloneFamilies: [CloneFamily] = [
        CloneFamily(familyTitle: "2824-2 Architecture (Swiss & Clones)", caliberID: "eta-2824-sw200", equivalents: ["ETA 2824-2 (25J)", "Sellita SW200-1 (26J)", "HKPT PT5000 (25J)", "Seagull ST2130 (26J/28J)"], keyDifferences: "Drop-in 25.6 × 4.6 mm footprint. SW200-1 adds 1 jewel under the ratchet wheel. Clones often have Novodiac-style shocks and tighter hand-winding reversers — check factory lubrication."),
        CloneFamily(familyTitle: "2892-A2 Slim Family (Swiss & Clones)", caliberID: "eta-2892-a2", equivalents: ["ETA 2892-A2 (21J)", "Sellita SW300-1 (25J)", "ETA 2893-2 GMT", "Soprod M100 (same casing only)"], keyDifferences: "3.60 mm slim 3-screw rotor hub. SW300-1 uses 25J / ~56h reserve. Soprod M100 (Seiko 4L25 lineage) shares casing/hands ONLY — internal parts do NOT interchange."),
        CloneFamily(familyTitle: "6497-1 / 6498-1 & ST3600", caliberID: "eta-6497-1", equivalents: ["Unitas 6497-1 (18k vph, 9h sec)", "Unitas 6498-1 (6h sec)", "Seagull ST3600 (21.6k vph)"], keyDifferences: "Same 36.6 × 4.5 mm envelope. 6498-1 rotates train/4th wheel to 6 o'clock. ST3600 usually beats at 21,600 vph with softer screw steel & optional swan-neck."),
        CloneFamily(familyTitle: "Seiko 4R3x / TMI NH3x / 6R15", caliberID: "tmi-nh35a", equivalents: ["Seiko 4R35 = NH35A", "Seiko 4R36 = NH36A", "Seiko 4R34 = NH34A", "Seiko 6R15 / NE15 / 6R35"], keyDifferences: "Same Magic Lever core. 6R15/6R35 upgrades to Spron 510 mainspring (50h/70h) and Etachron regulator. 7S26 (21J) / 7S36 (23J) drop hacking & manual winding."),
        CloneFamily(familyTitle: "Valjoux 7750 / Sellita SW500", caliberID: "valjoux-7750", equivalents: ["Valjoux / ETA 7750 (25J, 49°)", "Sellita SW500 (25J, 50°)", "SW510 (27J)", "Asian 7750 clones"], keyDifferences: "SW500 matches layout & casing closely with upgraded 56–62h reserve. Asian 7750 clones vary in cam tolerances and blocking lever material — always measure before swapping."),
        CloneFamily(familyTitle: "Miyota 8-Series Family", caliberID: "miyota-8215", equivalents: ["Miyota 8215 (date)", "Miyota 8205 (day-date)", "Miyota 8315 (60h, hacking)", "Miyota 821A"], keyDifferences: "All share 26.0 × 5.67 mm indirect sweep-seconds layout & CCW pawl winding. 8315 adds 60h mainspring and two-part hacking linkage (`269-408` / `273-201`)."),
        CloneFamily(familyTitle: "Miyota 9-Series Hi-Beat Family", caliberID: "miyota-9015", equivalents: ["Miyota 9015 (date, 3.9 mm)", "Miyota 9039 (no-date, 3.9 mm)", "Miyota 9075 (flyer GMT, 4.92 mm)"], keyDifferences: "All use 3-screw CW ball-bearing rotor & 28,800 vph direct-drive seconds. 9039 drops phantom date position; 9075 adds jumping local hour wheel."),
        CloneFamily(familyTitle: "Orient F6922 / Epson YN56A", caliberID: "orient-f6922", equivalents: ["Orient F6922 (day-date)", "Seiko Epson YN56A (OEM)", "Orient F6722 (date)", "Legacy Orient 46943"], keyDifferences: "F6922 & YN56A are identical OEM siblings. Older 46943 drops hacking/hand-wind and uses a dedicated 2 o'clock day pusher."),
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
                        Text("Covers all 35 audited calibers. Brands occasionally swap movements mid-production — always verify the stamp under the caseback before starting teardown.")
                            .font(.caption)
                            .foregroundStyle(BenchTheme.amberWarn)
                            .padding(12)
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .benchCard(cornerRadius: 12, border: BenchTheme.amberWarn.opacity(0.4))

                        switch selectedTab {
                        case .wizard:
                            wizardSection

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
            .navigationTitle("ID My Movement (35)")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") { dismiss() }
                        .foregroundStyle(BenchTheme.brass)
                }
            }
        }
    }

    private var wizardMatches: [Caliber] {
        store.calibers.filter { cal in
            if wizType != "Any" && cal.windingType.rawValue != wizType { return false }

            let comps = cal.complications.joined(separator: " ").lowercased()
            let sum = cal.summary.lowercased()
            let hay = comps + " " + sum + " " + cal.name.lowercased()

            if wizComplication == "No Date" {
                if cal.layer3D.hasCalendar || comps.contains("date") || comps.contains("day") { return false }
            } else if wizComplication == "Date" {
                if !cal.layer3D.hasCalendar && !comps.contains("date") { return false }
                if cal.layer3D.hasDayWheel || comps.contains("day") { return false }
            } else if wizComplication == "Day-Date" {
                if !cal.layer3D.hasDayWheel && !comps.contains("day") { return false }
            } else if wizComplication == "GMT" {
                if !hay.contains("gmt") && !hay.contains("24h") { return false }
            }

            if wizSeconds == "6:00" {
                let ids6: Set<String> = ["eta-6498-1", "eta-7001", "as-1130"]
                if !ids6.contains(cal.id) && !hay.contains("6 o") && !hay.contains("6h") { return false }
            } else if wizSeconds == "9:00" {
                let ids9: Set<String> = ["eta-6497-1", "seagull-st3600"]
                if !ids9.contains(cal.id) && !hay.contains("9 o") && !hay.contains("9h") { return false }
            } else if wizSeconds == "Sub-dials" {
                if !cal.layer3D.hasChronograph && cal.windingType != .chronograph { return false }
            } else if wizSeconds == "Center" {
                let smallSecIDs: Set<String> = ["eta-6497-1", "eta-6498-1", "eta-7001", "as-1130", "seagull-st3600"]
                if smallSecIDs.contains(cal.id) || cal.layer3D.hasChronograph { return false }
            }

            let d = Self.parseDiameterMM(cal.specs.diameterMM)
            if wizSize == "≤26 mm" && d > 26.2 { return false }
            if wizSize == "26–30 mm" && (d < 25.8 || d > 30.2) { return false }
            if wizSize == ">30 mm" && d < 30.0 { return false }

            let screwIDs: Set<String> = ["eta-6497-1", "eta-6498-1", "eta-7001", "seagull-st3600", "as-1130", "landeron-48", "valjoux-72"]
            if wizClue == "Push-Detent" && screwIDs.contains(cal.id) { return false }
            if wizClue == "Screw #5443" && !screwIDs.contains(cal.id) { return false }
            if wizClue == "Rose Copper" && cal.id != "omega-565" { return false }
            if wizClue == "Column Wheel" && !["seagull-st1901", "valjoux-72"].contains(cal.id) { return false }

            if !searchText.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
                let q = searchText.lowercased()
                if !hay.contains(q) && !cal.id.lowercased().contains(q) { return false }
            }
            return true
        }
    }

    private static func parseDiameterMM(_ raw: String) -> Double {
        let filtered = raw.filter { ("0"..."9").contains($0) || $0 == "." }
        return Double(filtered) ?? 26.0
    }

    private var wizardSection: some View {
        VStack(alignment: .leading, spacing: 12) {
            VStack(alignment: .leading, spacing: 10) {
                HStack {
                    Label("GUIDED MOVEMENT ID WIZARD", systemImage: "wand.and.stars")
                        .font(BenchTheme.monoSpec(10.0, weight: .bold))
                        .foregroundStyle(BenchTheme.emerald)
                    Spacer()
                    Button("Reset") {
                        wizType = "Any"
                        wizComplication = "Any"
                        wizSeconds = "Any"
                        wizSize = "Any"
                        wizClue = "Any"
                        searchText = ""
                    }
                    .font(.caption2.weight(.bold))
                    .foregroundStyle(BenchTheme.brass)
                }

                wizardRow("1. Winding Type", ["Any", "Automatic", "Manual", "Chronograph"], selection: $wizType)
                wizardRow("2. Calendar / Complication", ["Any", "No Date", "Date", "Day-Date", "GMT"], selection: $wizComplication)
                wizardRow("3. Seconds / Sub-dial", ["Any", "Center", "6:00", "9:00", "Sub-dials"], selection: $wizSeconds)
                wizardRow("4. Approx. Diameter", ["Any", "≤26 mm", "26–30 mm", ">30 mm"], selection: $wizSize)
                wizardRow("5. Visual Clue / Stem", ["Any", "Push-Detent", "Screw #5443", "Rose Copper", "Column Wheel"], selection: $wizClue)
            }
            .padding(14)
            .benchCard(cornerRadius: 16, border: BenchTheme.emerald.opacity(0.4))

            HStack {
                Text("MATCHING MOVEMENTS (\(wizardMatches.count) / \(store.calibers.count))")
                    .font(BenchTheme.monoSpec(10.0, weight: .bold))
                    .foregroundStyle(BenchTheme.brass)
                Spacer()
            }

            if wizardMatches.isEmpty {
                Text("No exact match for that combination. Try switching one filter back to Any, or check Maker Marks.")
                    .font(.caption)
                    .foregroundStyle(BenchTheme.pewter)
                    .padding(14)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .benchCard(cornerRadius: 14)
            } else {
                ForEach(wizardMatches) { cal in
                    VStack(alignment: .leading, spacing: 8) {
                        HStack {
                            VStack(alignment: .leading, spacing: 2) {
                                Text(cal.name)
                                    .font(BenchTheme.displayTitle(18))
                                    .foregroundStyle(BenchTheme.pearl)
                                Text("\(cal.windingType.rawValue) · \(cal.specs.diameterMM) · \(cal.specs.jewels)J · \(cal.specs.vph) vph")
                                    .font(BenchTheme.monoSpec(9.5))
                                    .foregroundStyle(BenchTheme.brass)
                            }
                            Spacer()
                            Text(cal.difficulty.rawValue.uppercased())
                                .font(BenchTheme.monoSpec(8.5, weight: .bold))
                                .foregroundStyle(cal.difficulty.color)
                        }
                        HStack(spacing: 8) {
                            if let onSelectCaliber {
                                Button {
                                    onSelectCaliber(cal)
                                    dismiss()
                                } label: {
                                    Label("Show on Hero", systemImage: "cube.transparent.fill")
                                        .font(.caption.weight(.bold))
                                        .foregroundStyle(BenchTheme.obsidian)
                                        .padding(.horizontal, 12)
                                        .padding(.vertical, 7)
                                        .background(BenchTheme.emerald, in: Capsule())
                                }
                                .buttonStyle(.plain)
                            }

                            NavigationLink {
                                PieceByPieceBenchView(caliber: cal, initialMode: .teardown)
                            } label: {
                                Label("Tear Down", systemImage: "arrow.up.circle.fill")
                                    .font(.caption.weight(.bold))
                                    .foregroundStyle(BenchTheme.obsidian)
                                    .padding(.horizontal, 12)
                                    .padding(.vertical, 7)
                                    .background(BenchTheme.brassBright, in: Capsule())
                            }
                            .buttonStyle(.plain)

                            NavigationLink {
                                CaliberDetailView(caliber: cal)
                            } label: {
                                Text("Specs")
                                    .font(.caption.weight(.bold))
                                    .foregroundStyle(BenchTheme.pearl)
                                    .padding(.horizontal, 12)
                                    .padding(.vertical, 7)
                                    .background(BenchTheme.slateSurface, in: Capsule())
                            }
                            .buttonStyle(.plain)
                        }
                    }
                    .padding(14)
                    .benchCard(cornerRadius: 16, border: BenchTheme.brass.opacity(0.32))
                }
            }
        }
    }

    private func wizardRow(_ title: String, _ options: [String], selection: Binding<String>) -> some View {
        VStack(alignment: .leading, spacing: 5) {
            Text(title)
                .font(.caption.weight(.semibold))
                .foregroundStyle(BenchTheme.pearl.opacity(0.92))
            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: 6) {
                    ForEach(options, id: \.self) { opt in
                        let active = selection.wrappedValue == opt
                        Button {
                            HapticsManager.shared.detent(intensity: 0.3)
                            selection.wrappedValue = opt
                        } label: {
                            Text(opt)
                                .font(BenchTheme.monoSpec(9.5, weight: active ? .bold : .medium))
                                .foregroundStyle(active ? BenchTheme.obsidian : BenchTheme.pearl)
                                .padding(.horizontal, 11)
                                .padding(.vertical, 6)
                                .background(active ? BenchTheme.emerald : BenchTheme.slateSurface, in: Capsule())
                        }
                        .buttonStyle(.plain)
                    }
                }
            }
        }
    }

    @ViewBuilder
    private func caliberLinkCard<Content: View>(caliberID: String, @ViewBuilder content: () -> Content) -> some View {
        if let cal = store.calibers.first(where: { $0.id == caliberID }) {
            HStack(spacing: 10) {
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
                }
                .buttonStyle(.plain)

                if let onSelectCaliber {
                    Button {
                        onSelectCaliber(cal)
                        dismiss()
                    } label: {
                        Image(systemName: "arrow.up.forward.app.fill")
                            .font(.title3)
                            .foregroundStyle(BenchTheme.emerald)
                    }
                    .buttonStyle(.plain)
                    .accessibilityLabel("Show \(cal.name) on home hero")
                }
            }
            .padding(14)
            .benchCard(cornerRadius: 16, border: BenchTheme.brass.opacity(0.28))
        } else {
            content()
                .padding(14)
                .benchCard(cornerRadius: 16)
        }
    }
}

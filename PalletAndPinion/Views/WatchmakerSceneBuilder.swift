import UIKit
import SceneKit

// MARK: - Piece-by-Piece Dependency Graph Node IDs (Screw-by-Screw & Part-by-Part!)

enum MovementPieceID: String, CaseIterable, Identifiable {
    // 1. CASEBACK, GASKET, PUSHERS, STEM RELEASE & UNCASING (Real Watchmaker Order!)
    case caseBackPlate = "caseBackPlate"
    case casebackGasket = "casebackGasket"
    case settingLeverScrew = "settingLeverScrew"
    case windingStem = "windingStem"
    case chronoPushers = "chronoPushers"
    case pusherSpringsAndClips = "pusherSpringsAndClips"
    case movementHolderRing = "movementHolderRing"
    case frontCrystal = "frontCrystal"

    // 2. DIAL SIDE FIRST (Hands → Dial Foot Screws → Dial → Washer → Cannon/Minute → Date Cover → Date Ring → Day Clip → Keyless!)
    case handsStack = "handsStack"
    case dialFootScrews = "dialFootScrews"
    case watchDial = "watchDial"
    case dialWasher = "dialWasher"
    case cannonPinionAndMinute = "cannonPinionAndMinute"
    case dateCoverScrews = "dateCoverScrews"
    case dateCoverPlate = "dateCoverPlate"
    case dateRing = "dateRing"
    case dayWheelCClip = "dayWheelCClip"
    case yokeAndYokeSpring = "yokeAndYokeSpring"

    // 3. AUTOMATIC / CHRONOGRAPH MODULE
    case rotorScrew = "rotorScrew"
    case rotor = "rotor"
    case autoBridgeScrew1 = "autoBridgeScrew1"
    case autoBridgeScrew2 = "autoBridgeScrew2"
    case autoBridge = "autoBridge"
    case autoWindingWheels = "autoWindingWheels"
    case chronoShoulderScrews = "chronoShoulderScrews"
    case chronoBridge = "chronoBridge"
    case chronoBrakeAndJumper = "chronoBrakeAndJumper"
    case chronoCamAndClutch = "chronoCamAndClutch"
    case chronoRunners = "chronoRunners"

    // 4. BALANCE & SHOCK (Lyre Spring Hinge -> Endstone -> Cock Screw -> Balance!)
    case shockLyreSpring = "shockLyreSpring"
    case capJewelEndstone = "capJewelEndstone"
    case balanceCockScrew = "balanceCockScrew"
    case balanceComplete = "balanceComplete"

    // 5. ESCAPEMENT
    case palletBridgeScrew1 = "palletBridgeScrew1"
    case palletBridgeScrew2 = "palletBridgeScrew2"
    case palletBridge = "palletBridge"
    case palletFork = "palletFork"

    // 6. GEAR TRAIN
    case trainBridgeScrew1 = "trainBridgeScrew1"
    case trainBridgeScrew2 = "trainBridgeScrew2"
    case trainBridgeScrew3 = "trainBridgeScrew3"
    case trainBridge = "trainBridge"
    case escapeWheel = "escapeWheel"
    case fourthWheel = "fourthWheel"
    case thirdWheel = "thirdWheel"
    case centerWheel = "centerWheel"

    // 7. WINDING WHEELS, CLICK SPRING & BARREL MAINSPRING
    case ratchetScrew = "ratchetScrew"
    case ratchetWheel = "ratchetWheel"
    case crownScrew = "crownScrew"
    case crownWheel = "crownWheel"
    case clickScrew = "clickScrew"
    case clickPawl = "clickPawl"
    case clickReturnSpring = "clickReturnSpring"
    case barrelBridgeScrew1 = "barrelBridgeScrew1"
    case barrelBridgeScrew2 = "barrelBridgeScrew2"
    case barrelBridge = "barrelBridge"
    case mainspringBarrel = "mainspringBarrel"
    case barrelLidAndMainspring = "barrelLidAndMainspring"

    // 8. CHASSIS
    case mainplate = "mainplate"

    var id: String { rawValue }

    func isPushDetent(for caliber: Caliber) -> Bool {
        // Verified by all 35 caliber audits: manual vintage/Unitas/Peseux/ST3600/AS1130/Landeron48/Valjoux72 use threaded setting lever screw (#5443).
        // All others use push-button stem release detents!
        let threadedScrewIDs: Set<String> = [
            "eta-6497-1", "eta-6498-1", "eta-7001", "seagull-st3600",
            "as-1130", "landeron-48", "valjoux-72",
            "bulova-10ak", "omega-601", "omega-265", "longines-30l"
        ]
        if self == .settingLeverScrew && caliber.id == "hamilton-992b" { return false }
        return self == .settingLeverScrew && !threadedScrewIDs.contains(caliber.id)
    }

    /// Per-caliber stem release label & tool cue (push-detent button vs. threaded setting lever screw!)
    func displayName(for caliber: Caliber) -> String {
        if self == .settingLeverScrew {
            if caliber.id == "hamilton-992b" { return "Lever-Set Pull-Out Setting Lever" }
            if ["hermle-130", "regula-34", "westclox-big-ben", "seth-thomas-89"].contains(caliber.id) {
                return "Rack, Snail & Warning Lever"
            }
            return isPushDetent(for: caliber) ? "Stem Release Push-Detent Button" : "Setting Lever Screw"
        }
        if self == .dayWheelCClip {
            return caliber.layer3D.hasDayWheel ? "Day-of-Week Disc (SUN–SAT)" : "Day Wheel Retaining C-Clip"
        }
        if self == .chronoCamAndClutch {
            let isColumnWheel = ["seagull-st1901", "valjoux-72", "eta-2894-2"].contains(caliber.id)
            return isColumnWheel ? "Column Wheel, Clutch & Blocking Levers" : "Chrono Shuttle Cam, Clutch & Blocking Levers"
        }
        if self == .trainBridge && ["valjoux-7750", "sellita-sw500", "tmi-nh35a", "tmi-nh36a", "tmi-nh34a", "seiko-4r36", "seiko-6r15", "seiko-7s26", "seiko-7s36", "seiko-6309", "orient-f6922", "miyota-9015", "miyota-9039", "miyota-9075", "omega-565", "seagull-st1901", "valjoux-72", "landeron-48"].contains(caliber.id) {
            return "Barrel & Gear Train Bridge"
        }
        return displayName
    }

    func toolSpec(for caliber: Caliber) -> String {
        if self == .settingLeverScrew {
            if caliber.id == "eta-6497-1" || caliber.id == "eta-6498-1" || caliber.id == "eta-7001" || caliber.id == "valjoux-72" {
                return "1.00 mm flat blade · Pull crown to Position 2, loosen #5443 screw 1–1.5 turns CCW ONLY (never remove fully!)"
            }
            if caliber.id == "hamilton-992b" {
                return "Unscrew front bezel · Pull out lever-set tab near 1:00–2:00 to set time (NOT crown-set!)"
            }
            if ["bulova-10ak", "omega-601", "omega-265", "longines-30l"].contains(caliber.id) {
                return "0.80–1.00 mm flat blade · Loosen setting lever screw ~1–2 turns CCW ONLY (never remove fully!)"
            }
            if ["hermle-130", "regula-34", "westclox-big-ben", "seth-thomas-89"].contains(caliber.id) {
                return "No wristwatch stem — let down mainsprings or unhook weights FIRST before servicing rack & levers!"
            }
            if caliber.id == "seagull-st3600" || caliber.id == "as-1130" || caliber.id == "landeron-48" {
                return "1.00 mm flat blade · Start in Position 0, loosen #5443 screw 1–1.5 turns CCW ONLY (never remove fully!)"
            }
            if caliber.id == "eta-2824-sw200" || caliber.id == "eta-2892-a2" || caliber.id == "eta-2836-2" || caliber.id == "eta-2893-2" || caliber.id == "eta-2894-2" || caliber.id == "pt5000" {
                return "0.80–1.00 mm blade / pegwood · Pull crown to Position 2 (time-setting), press recessed push-detent very lightly!"
            }
            if caliber.id == "vostok-2416b" {
                return "Pegwood / #3 tweezers · Pull crown to Position 3 (time-setting), press recessed push-detent gently!"
            }
            return "Pegwood / #3 tweezers · Crown PUSHED IN (Position 0), press recessed push-detent gently (do NOT unscrew!)"
        }
        return toolSpec
    }

    var displayName: String {
        switch self {
        case .caseBackPlate: return "Screw-Down Caseback Plate"
        case .casebackGasket: return "Caseback O-Ring Gasket"
        case .chronoPushers: return "Chronograph Pushers (2 & 4 o’clock)"
        case .pusherSpringsAndClips: return "Pusher Micro-Springs & C-Clips"
        case .movementHolderRing: return "Case Clamps (×2) & Movement Ring"
        case .frontCrystal: return "Watch Case Body & Sapphire Crystal"
        case .rotorScrew: return "Rotor Retaining Screw"
        case .rotor: return "Automatic Crescent Rotor"
        case .chronoShoulderScrews: return "Chrono Bridge & Lever Shoulder Screws"
        case .chronoBridge: return "Chronograph Top Bridge"
        case .chronoBrakeAndJumper: return "Chrono Operating Lever, Hammer & Jumpers"
        case .chronoCamAndClutch: return "Chrono Cam / Column Wheel & Clutch"
        case .chronoRunners: return "Chrono Runners, Counter Wheels & Heart Cams"
        case .autoBridgeScrew1: return "Auto Bridge Screw #1"
        case .autoBridgeScrew2: return "Auto Bridge Screw #2"
        case .autoBridge: return "Automatic Winding Bridge"
        case .autoWindingWheels: return "Auto Reduction & Reversing Wheels"
        case .shockLyreSpring: return "Shock Lyre Spring (Bench Service — Off Watch)"
        case .capJewelEndstone: return "Balance Cap Jewel / Endstone (Bench Service — Off Watch)"
        case .balanceCockScrew: return "Balance Cock Screw"
        case .balanceComplete: return "Balance Complete (Lift as 1 Unit)"
        case .palletBridgeScrew1: return "Pallet Bridge Screw #1"
        case .palletBridgeScrew2: return "Pallet Bridge Screw #2"
        case .palletBridge: return "Pallet Fork Bridge"
        case .palletFork: return "Swiss Lever Pallet Fork"
        case .trainBridgeScrew1: return "Train Bridge Screw #1"
        case .trainBridgeScrew2: return "Train Bridge Screw #2"
        case .trainBridgeScrew3: return "Train Bridge Screw #3"
        case .trainBridge: return "Gear Train Bridge"
        case .escapeWheel: return "Escape Wheel & Pinion"
        case .fourthWheel: return "Fourth (Seconds) Wheel"
        case .thirdWheel: return "Third Wheel & Pinion"
        case .centerWheel: return "Center Wheel & Pinion"
        case .ratchetScrew: return "Ratchet Wheel Screw"
        case .ratchetWheel: return "Ratchet Wheel"
        case .crownScrew: return "Crown Wheel Screw (Check LH!)"
        case .crownWheel: return "Crown Winding Wheel"
        case .clickScrew: return "Click Screw"
        case .clickPawl: return "Click Pawl"
        case .clickReturnSpring: return "Click Return Spring"
        case .barrelBridgeScrew1: return "Barrel Bridge Screw #1"
        case .barrelBridgeScrew2: return "Barrel Bridge Screw #2"
        case .barrelBridge: return "Barrel Bridge"
        case .mainspringBarrel: return "Closed Mainspring Barrel Drum (Lift as 1 Unit)"
        case .barrelLidAndMainspring: return "Open Barrel & Rewind Mainspring (Bench Service — Winder)"
        case .handsStack: return "Hour / Minute / Seconds Hands"
        case .dialFootScrews: return "Dial Foot Screws / Tabs (×2)"
        case .watchDial: return "Watch Dial Face"
        case .dialWasher: return "Dial Washer (Curved Foil)"
        case .cannonPinionAndMinute: return "Cannon Pinion & Minute Wheel"
        case .dateCoverScrews: return "Date Cover Micro-Screws (×3)"
        case .dateCoverPlate: return "Date Retaining Cover Plate"
        case .dateRing: return "Date Indicator Ring (1–31)"
        case .dayWheelCClip: return "Day Wheel Retaining C-Clip"
        case .yokeAndYokeSpring: return "Yoke & Tension Yoke Spring"
        case .settingLeverScrew: return "Setting Lever Screw"
        case .windingStem: return "Winding Stem & Crown"
        case .mainplate: return "Mainplate Chassis"
        }
    }

    var isScrew: Bool {
        displayName.localizedCaseInsensitiveContains("screw")
    }

    /// Plain-English warning whenever multiple coupled pieces are lifted or installed together as ONE unit.
    var unitNote: String? {
        switch self {
        case .balanceComplete:
            return "COMPLETE SECTION — Lift the Balance Wheel + Hairspring + Stud + Shock Jewel + Balance Cock/Bridge together as ONE unit. Service the shock jewel off-watch."
        case .mainspringBarrel:
            return "COMPLETE SECTION — Lift the closed Barrel Drum + Arbor + Coiled Mainspring + Lid together as ONE unit. Only open off-watch using a mainspring winder."
        case .handsStack:
            return "COMPLETE SECTION — Remove Hour, Minute & Seconds hands together straight up using hand levers over a dial protector film."
        case .cannonPinionAndMinute:
            return "COMPLETE SECTION — Pull the friction-fit Cannon Pinion + Minute Wheel (and 12h recorder wheel on chronographs) straight up over a protective film."
        case .movementHolderRing:
            return "COMPLETE SECTION — Release both opposing case clamps & screws together, then lift the Movement Spacer Ring."
        case .yokeAndYokeSpring:
            return "COMPLETE SECTION — Keep pegwood/Rodico over the tensioned Yoke Spring while lifting the Yoke + Spring together so nothing launches."
        case .chronoBrakeAndJumper:
            return "Lift the chronograph operating lever, return springs, reset hammer & jumpers carefully after removing the top chronograph bridge."
        case .chronoCamAndClutch:
            return "Verify cam / column-wheel orientation and lever clearances before lifting the clutch & blocking levers."
        case .chronoRunners:
            return "Lift vertical chrono seconds & minute counter runners straight up—never bend their long fine pivots."
        case .autoWindingWheels:
            return "Reduction & reversing wheels sit beneath the automatic bridge—handle unidirectional reversers gently (NO harsh ultrasonic on sealed units)."
        case .shockLyreSpring, .capJewelEndstone:
            return "OFF-WATCH BENCH SERVICE — Leave installed while removing Balance Complete. Service shock jewel off the watch under 15x–20x magnification."
        case .barrelLidAndMainspring:
            return "OFF-WATCH BENCH SERVICE — Only open after fully unwinding power & removing the closed Barrel Drum."
        default:
            return nil
        }
    }

    var basket: CleaningBasket {
        switch self {
        case .balanceComplete, .palletFork, .dateRing, .watchDial, .handsStack, .shockLyreSpring, .capJewelEndstone, .dialWasher, .dayWheelCClip, .yokeAndYokeSpring, .clickReturnSpring, .pusherSpringsAndClips:
            return .handCleanOnly
        case .escapeWheel, .fourthWheel, .thirdWheel, .centerWheel, .mainspringBarrel, .barrelLidAndMainspring, .ratchetWheel, .crownWheel, .clickPawl, .windingStem, .cannonPinionAndMinute, .chronoBrakeAndJumper, .chronoCamAndClutch, .chronoRunners, .autoWindingWheels:
            return .wheelsPinions
        case .rotor, .frontCrystal, .casebackGasket, .chronoPushers:
            return .caseRotor
        default:
            return .platesBridges
        }
    }

    var toolSpec: String {
        switch self {
        case .caseBackPlate: return "Caseback opener / rubber ball (CCW to unscrew)"
        case .casebackGasket: return "Plastic/brass tweezers — inspect for cracks, silicone grease on rebuild"
        case .chronoPushers: return "Release inner C-clips before withdrawing Start/Stop (2h) & Reset (4h) pushers"
        case .pusherSpringsAndClips: return "Film shield + Rodico — inner pusher micro-springs & C-clips launch fast!"
        case .movementHolderRing: return "1.00 mm blade + brass tweezers — loosen 2 case clamp screws, slide clips free & lift ring"
        case .frontCrystal: return "Cushion pad — lift movement cleanly out of the watch case & crystal (keep hands clear!)"
        case .dialFootScrews: return "0.80 mm flat blade · Turn half-turn CCW to unlock dial feet (M0.60 × 1.10 mm)"
        case .dialWasher: return "Brass tweezers — lift ultra-thin curved foil washer cleanly"
        case .cannonPinionAndMinute: return "Cannon pinion puller + film guard — pull strictly vertically"
        case .dateCoverScrews: return "0.80 mm flat blade · M0.60 × 1.05 mm (3× micro screws)"
        case .dateCoverPlate: return "Pegwood holding jumper spring while lifting plate evenly"
        case .dayWheelCClip: return "Clear film shield + Rodico — pop C-clip gently without scratching print!"
        case .yokeAndYokeSpring: return "Cup spring with Rodico/pegwood — NEVER unhook uncovered!"
        case .chronoShoulderScrews: return "1.00 mm flat blade · Step-shoulder & bridge screws — macro-photo every length!"
        case .chronoBridge: return "Brass #3 tweezers — lift chronograph top bridge straight up off locating pins"
        case .chronoBrakeAndJumper: return "Brass #3 tweezers + Rodico shield — unhook return springs before lifting levers & hammer"
        case .chronoCamAndClutch: return "Brass #3 tweezers — lift cam/column wheel & blocking/clutch levers without forcing"
        case .chronoRunners: return "Anti-magnetic #5 tweezers — lift vertical chrono runners strictly straight up"
        case .autoWindingWheels: return "Brass #3 tweezers — lift reversing & reduction wheels cleanly off bridge posts"
        case .shockLyreSpring: return "15x–20x loupe + pegwood — unlatch BOTH lyre ends & hinge open gently"
        case .capJewelEndstone: return "Rodico + pithwood — lift flat endstone; NEVER touch clean face with fingers!"
        case .clickReturnSpring: return "Clear film shield + pegwood — control tension before lifting"
        case .barrelLidAndMainspring: return "Finger cots + mainspring winder — ONLY open when fully unwound!"
        case .rotorScrew: return "1.60 mm flat blade (dressed) · M1.20 × 2.10 mm"
        case .autoBridgeScrew1, .autoBridgeScrew2: return "1.20 mm flat blade · M0.90 × 1.85 mm"
        case .balanceCockScrew: return "1.00 mm flat blade · M0.80 × 1.60 mm"
        case .palletBridgeScrew1, .palletBridgeScrew2: return "0.80 mm flat blade · M0.60 × 1.15 mm"
        case .trainBridgeScrew1, .trainBridgeScrew2, .trainBridgeScrew3: return "1.00 mm flat blade · M0.75 × 1.55 mm"
        case .ratchetScrew: return "1.40 mm flat blade · M1.00 × 1.80 mm"
        case .crownScrew: return "1.20 mm flat blade · CHECK REVERSE THREAD (CW loosens)"
        case .clickScrew: return "1.00 mm flat blade · M0.85 × 1.60 mm"
        case .barrelBridgeScrew1, .barrelBridgeScrew2: return "1.20 mm flat blade · M0.85 × 1.75 mm"
        case .settingLeverScrew: return "1.00 mm flat blade · Loosen 1–1.5 turns only"
        case .balanceComplete, .palletFork: return "Anti-magnetic #5 tweezers (NEVER magnetized steel!)"
        case .handsStack: return "Hand levers + protective dial film"
        case .watchDial: return "Dry Rodico / air bulb only (NEVER touch with fingers!)"
        case .dateRing: return "Pegwood + Rodico (NO ultrasonic!)"
        case .windingStem: return "Pull gently after releasing detent"
        default: return "Brass #3 tweezers + sharpened pegwood"
        }
    }

    var torqueCue: String {
        switch self {
        case .caseBackPlate: return "Hand-snug + 1/4 turn with case wrench; silicone gasket lightly lubricated."
        case .rotorScrew: return "Firm snug (~1.0 N·cm) — rotor must spin silently with zero wobble."
        case .ratchetScrew, .crownScrew: return "Snug + 1/8 turn (~0.8 N·cm) — verify wheel turns freely without binding."
        case .palletBridgeScrew1, .palletBridgeScrew2: return "VERY LIGHT (~0.3 N·cm) — finger-tip twist only; tiny M0.60 threads strip easily!"
        case .balanceCockScrew: return "Snug (~0.6 N·cm) — stop immediately at contact; check lively balance oscillation."
        case .trainBridgeScrew1, .trainBridgeScrew2, .trainBridgeScrew3: return "Alternating half-turns (~0.5 N·cm) until seated flat; verify free gear spin!"
        case .barrelBridgeScrew1, .barrelBridgeScrew2: return "Alternating snug (~0.7 N·cm) — confirm flat bridge seating before ratchet."
        case .settingLeverScrew: return "Snug (~0.5 N·cm) — test winding, quick-set, and time-set clicks."
        case .autoBridgeScrew1, .autoBridgeScrew2: return "Alternating snug (~0.6 N·cm) — check free rotor glide."
        case .clickScrew: return "Snug (~0.5 N·cm) — verify crisp click spring snap-back."
        case .dialFootScrews: return "Half-turn CCW to unlock; half-turn CW snug only (~0.25 N·cm) to clamp dial feet."
        case .dateCoverScrews: return "VERY LIGHT (~0.25 N·cm) — tiny M0.60 micro-threads strip easily!"
        case .chronoShoulderScrews: return "Snug (~0.6 N·cm) — lever must pivot smoothly underneath shoulder height."
        case .shockLyreSpring: return "Zero forcing — hinge lyre closed until BOTH legs click smoothly under the bezel."
        case .capJewelEndstone: return "Seat dead flat over the ruby hole jewel; confirm centered Moebius 9010 oil ring."
        case .barrelLidAndMainspring: return "Snap barrel lid evenly flush all 360° with zero pinched spring edge."
        case .pusherSpringsAndClips: return "Confirm inner C-clip seats 360° in the pusher groove; test crisp spring return."
        default: return "Seat squarely on locating pins; zero forcing."
        }
    }

    var oilCue: String {
        switch self {
        case .balanceComplete: return "Cap jewels: micro-dot Moebius 9010. Hairspring: DRY."
        case .palletFork: return "Entry & exit ruby stones ONLY: trace Moebius 9415."
        case .escapeWheel, .fourthWheel, .thirdWheel: return "Pivots only: Moebius 9010 after bridge is seated."
        case .centerWheel: return "Center post friction: Moebius HP-1300."
        case .mainspringBarrel: return "Spring: Moebius 8200. Auto barrel wall: 8217 grease."
        case .windingStem, .crownWheel, .ratchetWheel: return "Winding square & core: light Moebius 9504 / HP-1300."
        case .clickPawl: return "Dry or faint trace HP-1300 on pivot."
        case .dateRing: return "Jumper tip only: trace 9010. Printed face: DRY."
        default: return "Keep screw threads & bridges completely dry."
        }
    }

    /// Physical blocking pieces — TRUE top-down watchmaker order matching actual 3D CAD Y-heights:
    /// Caseback -> Gasket -> Stem -> Pushers -> Uncase -> Hands -> Dial Foot Screws -> Dial -> Washer -> Cannon/Minute -> Date Cover -> Date -> Day Disc -> Yoke ->
    /// Rotor -> Auto Bridge -> Auto Wheels -> Chrono Bridge -> Chrono Levers/Hammers -> Chrono Cam/Clutch -> Chrono Runners ->
    /// Balance Complete (with shock spring/endstone) -> Pallet -> Ratchet -> Crown -> Click -> Train/Barrel Bridges -> Going Train -> Closed Barrel (with lid/spring) -> Bare Mainplate!
    func blockers(hasRotor: Bool, hasCalendar: Bool, hasDayWheel: Bool = false, hasChronograph: Bool = false) -> [MovementPieceID] {
        switch self {
        case .caseBackPlate: return []
        case .casebackGasket: return [.caseBackPlate]
        case .settingLeverScrew: return [.casebackGasket]
        case .windingStem: return [.settingLeverScrew]
        case .chronoPushers: return hasChronograph ? [.windingStem] : []
        case .pusherSpringsAndClips: return hasChronograph ? [.chronoPushers] : []
        case .movementHolderRing: return hasChronograph ? [.windingStem, .chronoPushers] : [.windingStem]
        case .frontCrystal: return [.movementHolderRing]

        case .handsStack: return [.frontCrystal]
        case .dialFootScrews: return [.handsStack]
        case .watchDial: return [.dialFootScrews]
        case .dialWasher: return [.watchDial]
        case .cannonPinionAndMinute: return [.dialWasher]
        case .dateCoverScrews: return hasCalendar ? [.cannonPinionAndMinute] : []
        case .dateCoverPlate: return hasCalendar ? [.dateCoverScrews] : []
        case .dateRing: return hasCalendar ? [.dateCoverPlate] : []
        case .dayWheelCClip: return hasDayWheel ? [.dateRing] : []
        case .yokeAndYokeSpring:
            if hasDayWheel { return [.dayWheelCClip] }
            return hasCalendar ? [.dateRing] : [.cannonPinionAndMinute]

        // Automatic module (ALWAYS comes off AFTER the entire dial side finishes, and BEFORE chrono module underneath!)
        case .rotorScrew:
            if !hasRotor { return [] }
            return [.yokeAndYokeSpring]
        case .rotor: return hasRotor ? [.rotorScrew] : []
        case .autoBridgeScrew1, .autoBridgeScrew2: return hasRotor ? [.rotor] : []
        case .autoBridge: return hasRotor ? [.autoBridgeScrew1, .autoBridgeScrew2] : []
        case .autoWindingWheels: return hasRotor ? [.autoBridge] : []

        // Chronograph module (unbundled top-down matching actual 3D CAD Y-heights:
        // screws -> levers/hammers -> cam/column-wheel/clutch -> chrono top bridge -> vertical runners!)
        case .chronoShoulderScrews:
            if !hasChronograph { return [] }
            return hasRotor ? [.autoWindingWheels] : [.yokeAndYokeSpring]
        case .chronoBrakeAndJumper: return hasChronograph ? [.chronoShoulderScrews] : []
        case .chronoCamAndClutch: return hasChronograph ? [.chronoBrakeAndJumper] : []
        case .chronoBridge: return hasChronograph ? [.chronoCamAndClutch] : []
        case .chronoRunners: return hasChronograph ? [.chronoBridge] : []

        // Escapement & Balance
        case .balanceCockScrew:
            if hasChronograph { return [.chronoRunners] }
            if hasRotor { return [.autoWindingWheels] }
            return [.yokeAndYokeSpring]
        case .balanceComplete: return [.balanceCockScrew]
        case .palletBridgeScrew1, .palletBridgeScrew2: return [.balanceComplete]
        case .palletBridge: return [.palletBridgeScrew1, .palletBridgeScrew2]
        case .palletFork: return [.palletBridge]

        // Winding wheels & click sit ON TOP of barrel/train bridge — ALWAYS remove BEFORE lifting bridges!
        case .ratchetScrew: return [.palletFork]
        case .ratchetWheel: return [.ratchetScrew]
        case .crownScrew: return [.ratchetWheel]
        case .crownWheel: return [.crownScrew]
        case .clickScrew: return [.ratchetWheel]
        case .clickPawl: return [.clickScrew]
        case .clickReturnSpring: return [.clickPawl]

        // Barrel & Train bridges lift ONLY AFTER ratchet, crown wheel, and click are off!
        case .trainBridgeScrew1, .trainBridgeScrew2, .trainBridgeScrew3:
            return [.ratchetWheel, .crownWheel, .clickReturnSpring]
        case .trainBridge:
            return [.trainBridgeScrew1, .trainBridgeScrew2, .trainBridgeScrew3]
        case .barrelBridgeScrew1, .barrelBridgeScrew2:
            return [.ratchetWheel, .crownWheel, .clickReturnSpring]
        case .barrelBridge:
            return [.barrelBridgeScrew1, .barrelBridgeScrew2]
        case .escapeWheel, .fourthWheel, .thirdWheel, .centerWheel:
            return [.trainBridge, .barrelBridge]
        case .mainspringBarrel:
            return [.barrelBridge, .trainBridge]

        case .mainplate:
            return [.mainspringBarrel, .escapeWheel, .fourthWheel, .thirdWheel, .centerWheel]

        // OFF-WATCH BENCH SUB-ASSEMBLY SERVICING (attached to parent units during teardown!):
        case .shockLyreSpring: return [.mainplate]
        case .capJewelEndstone: return [.shockLyreSpring]
        case .barrelLidAndMainspring: return [.mainplate]
        }
    }
}

// MARK: - Zero-Float Watchmaker-Grade Scene Builder (True Two-Plate Sandwich + Central Hole + Hands + Shock Jewel!)

enum WatchmakerSceneBuilder {
    struct BuiltWatch {
        let scene: SCNScene
        let pieceNodes: [MovementPieceID: SCNNode]
        let baseY: [MovementPieceID: Float]
        let nodePieceMap: [ObjectIdentifier: MovementPieceID]
        let orderedPieces: [MovementPieceID]
    }

    /// Exact shared physical Y elevations so NOTHING EVER floats in mid-air!
    private enum Elevation {
        static let plateHalfH: Float = 0.11       // Mainplate spans [-0.11, +0.11]
        static let dialBase: Float = -0.11        // Bottom face of mainplate
        static let wheelsCenter: Float = 0.185    // Wheels sit flush inside [0.11, 0.26]
        static let bridgeBottom: Float = 0.26     // Bridges rest solidly on pillars at Y=0.26
        static let bridgeH: Float = 0.085         // Bridge top = 0.345
        static let bridgeTop: Float = 0.345
        static let windingTop: Float = 0.40       // Ratchet / crown sit cleanly on barrel bridge
        static let palletBridgeTop: Float = 0.42
        static let balanceCockTop: Float = 0.48
        static let autoBridgeTop: Float = 0.56
        static let rotorY: Float = 0.64
    }

    static func build(for caliber: Caliber, animated: Bool = true) -> BuiltWatch {
        let scene = SCNScene()
        addHorologyStudioLights(to: scene)

        let cam = SCNNode()
        cam.camera = SCNCamera()
        cam.camera?.fieldOfView = 40
        cam.camera?.zNear = 0.05
        cam.camera?.zFar = 100
        cam.position = SCNVector3(0.18, 9.6, 0.01)
        cam.look(at: SCNVector3(0.18, 0.15, 0))
        scene.rootNode.addChildNode(cam)

        var pieceNodes: [MovementPieceID: SCNNode] = [:]
        var baseY: [MovementPieceID: Float] = [:]
        var nodePieceMap: [ObjectIdentifier: MovementPieceID] = [:]
        var orderedPieces: [MovementPieceID] = []

        let rf = caliber.layer3D.radiusScale
        let rScale = CGFloat(rf)

        let plateMat: SCNMaterial = {
            switch caliber.layer3D.finish {
            case "brass": return HorologyMaterials.brassPerlage
            case "slate": return HorologyMaterials.slatePerlage
            default: return HorologyMaterials.nickelPerlage
            }
        }()

        let root = SCNNode()
        scene.rootNode.addChildNode(root)

        func tag(_ node: SCNNode, _ id: MovementPieceID) {
            nodePieceMap[ObjectIdentifier(node)] = id
            for c in node.childNodes { tag(c, id) }
        }

        func register(_ id: MovementPieceID, _ node: SCNNode, y: Float) {
            node.position.y = y
            pieceNodes[id] = node
            baseY[id] = y
            orderedPieces.append(id)
            tag(node, id)
            root.addChildNode(node)
        }

        // Helper for pillar posts connecting mainplate (+0.11) firmly to bridge undersides!
        func addPillar(to node: SCNNode, x: Float, z: Float, height: CGFloat, mat: SCNMaterial = HorologyMaterials.goldWheel) {
            let post = SCNNode(geometry: SCNCylinder(radius: 0.075, height: height))
            post.geometry?.materials = [mat]
            post.position = SCNVector3(x, Float(-height / 2), z)
            node.addChildNode(post)
        }

        // ------------------------------------------------------------------
        // MAINPLATE (TRUE SCNTube with CENTRAL HOLE for the hands arbor!)
        // ------------------------------------------------------------------
        let mainplate = SCNNode()
        let plateTube = SCNNode(geometry: SCNTube(innerRadius: 0.14 * rScale, outerRadius: 1.94 * rScale, height: CGFloat(Elevation.plateHalfH * 2)))
        plateTube.geometry?.materials = [plateMat]
        mainplate.addChildNode(plateTube)

        // Outer beveled gold case-fit ring (both top & bottom edges!)
        let topRim = SCNNode(geometry: SCNTorus(ringRadius: 1.92 * rScale, pipeRadius: 0.038))
        topRim.geometry?.materials = [HorologyMaterials.goldWheel]
        topRim.position = SCNVector3(0, Elevation.plateHalfH - 0.015, 0)
        mainplate.addChildNode(topRim)
        let botRim = topRim.clone()
        botRim.position = SCNVector3(0, -Elevation.plateHalfH + 0.015, 0)
        mainplate.addChildNode(botRim)

        // Machined TOP-SIDE (train side) indentations / wheel wells (so beginners see exactly where each part seats!)
        func addPocket(x: Float, z: Float, radius: CGFloat, topY: Float, isBottom: Bool = false) {
            let depth: CGFloat = 0.018
            let floor = SCNNode(geometry: SCNCylinder(radius: radius, height: depth))
            floor.geometry?.materials = [HorologyMaterials.gunmetal]
            floor.position = SCNVector3(x, isBottom ? topY + Float(depth / 2) - 0.002 : topY - Float(depth / 2) + 0.002, z)
            mainplate.addChildNode(floor)
            let lip = SCNNode(geometry: SCNTorus(ringRadius: radius, pipeRadius: 0.012))
            lip.geometry?.materials = [HorologyMaterials.brassPerlage]
            lip.position = SCNVector3(x, isBottom ? topY - 0.001 : topY + 0.001, z)
            mainplate.addChildNode(lip)
        }
        // Train-side machined pockets (barrel, center, third, fourth, escape, pallet channel, balance well)
        addPocket(x: -0.82 * rf, z: -0.46 * rf, radius: 0.72 * rScale, topY: Elevation.plateHalfH)
        addPocket(x: 0.0, z: 0.0, radius: 0.50 * rScale, topY: Elevation.plateHalfH)
        addPocket(x: 0.56 * rf, z: 0.42 * rf, radius: 0.38 * rScale, topY: Elevation.plateHalfH)
        addPocket(x: -0.08 * rf, z: 0.84 * rf, radius: 0.32 * rScale, topY: Elevation.plateHalfH)
        addPocket(x: 0.46 * rf, z: -0.62 * rf, radius: 0.27 * rScale, topY: Elevation.plateHalfH)
        addPocket(x: 0.84 * rf, z: 0.18 * rf, radius: 0.65 * rScale, topY: Elevation.plateHalfH)

        // Dial-side (BOTTOM) machined indentations: keyless works bay + date ring groove!
        if caliber.layer3D.hasCalendar {
            let groove = SCNNode(geometry: SCNTube(innerRadius: 1.43 * rScale, outerRadius: 1.87 * rScale, height: 0.02))
            groove.geometry?.materials = [HorologyMaterials.gunmetal]
            groove.position = SCNVector3(0, -Elevation.plateHalfH + 0.004, 0)
            mainplate.addChildNode(groove)
        }
        let keylessBay = SCNNode(geometry: SCNBox(width: 0.92 * rScale, height: 0.02, length: 0.76 * rScale, chamferRadius: 0.08))
        keylessBay.geometry?.materials = [HorologyMaterials.gunmetal]
        keylessBay.position = SCNVector3(1.10 * rf, -Elevation.plateHalfH + 0.004, 0.05 * rf)
        mainplate.addChildNode(keylessBay)

        // Countersunk locating steady-pin dimples around the plate
        for (px, pz) in [(-1.38, -0.20), (-0.20, -0.72), (-0.32, 0.62), (0.64, 0.14), (0.28, 0.74), (1.40, 0.18)] {
            let pinHole = SCNNode(geometry: SCNCylinder(radius: 0.055, height: 0.025))
            pinHole.geometry?.materials = [HorologyMaterials.gunmetal]
            pinHole.position = SCNVector3(Float(px) * rf, Elevation.plateHalfH - 0.006, Float(pz) * rf)
            mainplate.addChildNode(pinHole)
        }

        // Embedded lower ruby jewel bearings seated right inside the mainplate!
        let jewelCoords: [(Float, Float, CGFloat)] = [
            (0.0, 0.0, 0.12),
            (0.56 * rf, 0.42 * rf, 0.09),
            (-0.08 * rf, 0.84 * rf, 0.09),
            (0.46 * rf, -0.62 * rf, 0.085),
            (0.84 * rf, 0.18 * rf, 0.125),
            (0.68 * rf, -0.28 * rf, 0.075)
        ]
        for (jx, jz, jr) in jewelCoords {
            let j = HorologyShapes.makeJewel(radius: jr, rubyMat: HorologyMaterials.ruby, chatonMat: HorologyMaterials.goldWheel)
            j.position = SCNVector3(jx, Elevation.plateHalfH - 0.01, jz)
            mainplate.addChildNode(j)
        }
        register(.mainplate, mainplate, y: 0.0)

        // ------------------------------------------------------------------
        // DIAL SIDE: REAL CENTRAL ARBOR, HOUR/MINUTE/SECONDS HANDS & DATE RING
        // ------------------------------------------------------------------
        let handsNode = SCNNode()
        let centerPost = SCNNode(geometry: SCNCylinder(radius: 0.065, height: 0.42))
        centerPost.geometry?.materials = [HorologyMaterials.polishedSteel]
        centerPost.position = SCNVector3(0, 0.04, 0)
        handsNode.addChildNode(centerPost)

        let hourHand = SCNNode(geometry: SCNBox(width: 0.09, height: 0.025, length: 0.92 * rScale, chamferRadius: 0.01))
        hourHand.geometry?.materials = [HorologyMaterials.goldWheel]
        hourHand.pivot = SCNMatrix4MakeTranslation(0, 0, -0.36 * rf)
        hourHand.position = SCNVector3(0, -0.10, 0)
        hourHand.eulerAngles = SCNVector3(0, -0.95, 0)
        handsNode.addChildNode(hourHand)

        let minuteHand = SCNNode(geometry: SCNBox(width: 0.065, height: 0.022, length: 1.44 * rScale, chamferRadius: 0.01))
        minuteHand.geometry?.materials = [HorologyMaterials.polishedSteel]
        minuteHand.pivot = SCNMatrix4MakeTranslation(0, 0, -0.60 * rf)
        minuteHand.position = SCNVector3(0, -0.145, 0)
        minuteHand.eulerAngles = SCNVector3(0, 0.65, 0)
        handsNode.addChildNode(minuteHand)

        let secHand = SCNNode(geometry: SCNBox(width: 0.028, height: 0.018, length: 1.62 * rScale, chamferRadius: 0.006))
        secHand.geometry?.materials = [HorologyMaterials.ruby]
        secHand.pivot = SCNMatrix4MakeTranslation(0, 0, -0.68 * rf)
        secHand.position = SCNVector3(0, -0.185, 0)
        handsNode.addChildNode(secHand)
        if animated {
            secHand.runAction(.repeatForever(.rotateBy(x: 0, y: -CGFloat.pi * 2, z: 0, duration: 12)))
        }
        register(.handsStack, handsNode, y: Elevation.dialBase - 0.01)

        if caliber.layer3D.hasCalendar {
            let dRing = SCNNode(geometry: SCNTube(innerRadius: 1.46 * rScale, outerRadius: 1.84 * rScale, height: 0.055))
            dRing.geometry?.materials = [HorologyMaterials.dateRing]
            register(.dateRing, dRing, y: Elevation.dialBase - 0.04)
        }

        // Winding stem & fluted crown passing through the mainplate edge!
        let stemNode = SCNNode()
        let shaft = SCNNode(geometry: SCNCylinder(radius: 0.052, height: 1.55 * rScale))
        shaft.geometry?.materials = [HorologyMaterials.polishedSteel]
        shaft.eulerAngles = SCNVector3(0, 0, Float.pi / 2)
        shaft.position = SCNVector3(1.56 * rf, 0, 0)
        stemNode.addChildNode(shaft)
        let crown = HorologyShapes.makeFlutedCrown(radius: 0.24, height: 0.22, mat: HorologyMaterials.goldWheel)
        crown.position = SCNVector3(2.34 * rf, 0, 0)
        stemNode.addChildNode(crown)
        register(.windingStem, stemNode, y: -0.02)

        let slScrew = HorologyShapes.makeSlottedScrew(radius: 0.068, shaftLen: 0.14, mat: HorologyMaterials.bluedSteel)
        slScrew.position = SCNVector3(1.26 * rf, 0, 0.30 * rf)
        register(.settingLeverScrew, slScrew, y: Elevation.dialBase - 0.03)

        // ------------------------------------------------------------------
        // GEAR TRAIN & BARREL (Seated FLUSH on mainplate Y=+0.11..+0.26!)
        // ------------------------------------------------------------------
        let barrelX: Float = -0.82 * rf
        let barrelZ: Float = -0.46 * rf
        let barrel = SCNNode(geometry: SCNCylinder(radius: 0.68 * rScale, height: 0.15))
        barrel.geometry?.materials = [HorologyMaterials.roseCopper]
        barrel.position = SCNVector3(barrelX, 0, barrelZ)
        register(.mainspringBarrel, barrel, y: Elevation.wheelsCenter)

        let centerWheel = HorologyShapes.makeWheelWithPinion(radius: 0.48 * rf, thickness: 0.055, teeth: 32, spokes: 5, rimMat: HorologyMaterials.goldWheel, pinionRadius: 0.13 * rf, pinionTeeth: 10)
        centerWheel.position = SCNVector3(0, 0, 0)
        if animated { centerWheel.runAction(.repeatForever(.rotateBy(x: 0, y: CGFloat.pi * 2, z: 0, duration: 24))) }
        register(.centerWheel, centerWheel, y: Elevation.wheelsCenter)

        let thirdWheel = HorologyShapes.makeWheelWithPinion(radius: 0.36 * rf, thickness: 0.05, teeth: 24, spokes: 4, rimMat: HorologyMaterials.goldWheel, pinionRadius: 0.11 * rf, pinionTeeth: 8)
        thirdWheel.position = SCNVector3(0.56 * rf, 0, 0.42 * rf)
        if animated { thirdWheel.runAction(.repeatForever(.rotateBy(x: 0, y: -CGFloat.pi * 2, z: 0, duration: 15))) }
        register(.thirdWheel, thirdWheel, y: Elevation.wheelsCenter)

        let fourthWheel = HorologyShapes.makeWheelWithPinion(radius: 0.30 * rf, thickness: 0.05, teeth: 20, spokes: 4, rimMat: HorologyMaterials.roseCopper, pinionRadius: 0.095 * rf, pinionTeeth: 8)
        fourthWheel.position = SCNVector3(-0.08 * rf, 0, 0.84 * rf)
        if animated { fourthWheel.runAction(.repeatForever(.rotateBy(x: 0, y: CGFloat.pi * 2, z: 0, duration: 10))) }
        register(.fourthWheel, fourthWheel, y: Elevation.wheelsCenter)

        let escapeWheel = HorologyShapes.makeWheelWithPinion(radius: 0.25 * rf, thickness: 0.045, teeth: 15, spokes: 3, rimMat: HorologyMaterials.polishedSteel, pinionRadius: 0.08 * rf, pinionTeeth: 7)
        escapeWheel.position = SCNVector3(0.46 * rf, 0, -0.62 * rf)
        if animated { escapeWheel.runAction(.repeatForever(.rotateBy(x: 0, y: -CGFloat.pi * 2, z: 0, duration: 5.5))) }
        register(.escapeWheel, escapeWheel, y: Elevation.wheelsCenter)

        // ------------------------------------------------------------------
        // BARREL BRIDGE (True upper sandwich plate with pillars + screws!)
        // ------------------------------------------------------------------
        let barrelBridge = SCNNode()
        let bbShape = HorologyShapes.makeCurvedBridge(length: 1.56 * rScale, width: 1.05 * rScale, thickness: CGFloat(Elevation.bridgeH), mat: HorologyMaterials.rhodiumGeneva)
        bbShape.position = SCNVector3(barrelX + 0.12 * rf, 0, barrelZ)
        barrelBridge.addChildNode(bbShape)
        addPillar(to: barrelBridge, x: barrelX - 0.56 * rf, z: barrelZ + 0.26 * rf, height: 0.16)
        addPillar(to: barrelBridge, x: barrelX + 0.62 * rf, z: barrelZ - 0.26 * rf, height: 0.16)
        let bbJewel = HorologyShapes.makeJewel(radius: 0.10, rubyMat: HorologyMaterials.ruby, chatonMat: HorologyMaterials.goldWheel)
        bbJewel.position = SCNVector3(barrelX, Elevation.bridgeH - 0.005, barrelZ)
        barrelBridge.addChildNode(bbJewel)
        register(.barrelBridge, barrelBridge, y: Elevation.bridgeBottom)

        // Barrel Bridge Screws (seated FLUSH on top surface of bridge!)
        let bbs1 = HorologyShapes.makeSlottedScrew(radius: 0.072, shaftLen: 0.18, mat: HorologyMaterials.bluedSteel)
        bbs1.position = SCNVector3(barrelX - 0.56 * rf, 0, barrelZ + 0.26 * rf)
        register(.barrelBridgeScrew1, bbs1, y: Elevation.bridgeTop + 0.015)

        let bbs2 = HorologyShapes.makeSlottedScrew(radius: 0.072, shaftLen: 0.18, mat: HorologyMaterials.bluedSteel)
        bbs2.position = SCNVector3(barrelX + 0.62 * rf, 0, barrelZ - 0.26 * rf)
        register(.barrelBridgeScrew2, bbs2, y: Elevation.bridgeTop + 0.015)

        // Winding Wheels & Click mounted SOLIDLY on top of the Barrel Bridge!
        let ratchet = HorologyShapes.makeWheelWithPinion(radius: 0.52 * rf, thickness: 0.055, teeth: 28, spokes: 0, rimMat: HorologyMaterials.polishedSteel)
        ratchet.position = SCNVector3(barrelX, 0, barrelZ)
        register(.ratchetWheel, ratchet, y: Elevation.windingTop - 0.02)

        let rScrew = HorologyShapes.makeSlottedScrew(radius: 0.095, shaftLen: 0.18, mat: HorologyMaterials.bluedSteel)
        rScrew.position = SCNVector3(barrelX, 0, barrelZ)
        register(.ratchetScrew, rScrew, y: Elevation.windingTop + 0.03)

        let crownWheel = HorologyShapes.makeWheelWithPinion(radius: 0.34 * rf, thickness: 0.055, teeth: 20, spokes: 0, rimMat: HorologyMaterials.polishedSteel)
        crownWheel.position = SCNVector3(barrelX + 0.68 * rf, 0, barrelZ - 0.44 * rf)
        register(.crownWheel, crownWheel, y: Elevation.windingTop - 0.02)

        let cScrew = HorologyShapes.makeSlottedScrew(radius: 0.082, shaftLen: 0.16, mat: HorologyMaterials.bluedSteel)
        cScrew.position = SCNVector3(barrelX + 0.68 * rf, 0, barrelZ - 0.44 * rf)
        register(.crownScrew, cScrew, y: Elevation.windingTop + 0.03)

        let click = HorologyShapes.makeCurvedBridge(length: 0.34, width: 0.14, thickness: 0.045, mat: HorologyMaterials.gunmetal)
        click.position = SCNVector3(barrelX - 0.52 * rf, 0, barrelZ - 0.36 * rf)
        register(.clickPawl, click, y: Elevation.windingTop - 0.02)

        let clScrew = HorologyShapes.makeSlottedScrew(radius: 0.064, shaftLen: 0.14, mat: HorologyMaterials.polishedSteel)
        clScrew.position = SCNVector3(barrelX - 0.52 * rf, 0, barrelZ - 0.36 * rf)
        register(.clickScrew, clScrew, y: Elevation.windingTop + 0.025)

        // ------------------------------------------------------------------
        // GEAR TRAIN BRIDGE (Seated FLUSH over Center, Third, Fourth, Escape!)
        // ------------------------------------------------------------------
        let trainBridge = SCNNode()
        let tbShape = HorologyShapes.makeCurvedBridge(length: 1.56 * rScale, width: 0.72 * rScale, thickness: CGFloat(Elevation.bridgeH), mat: HorologyMaterials.rhodiumGeneva)
        tbShape.position = SCNVector3(0.18 * rf, 0, 0.32 * rf)
        tbShape.eulerAngles = SCNVector3(-Float.pi / 2, 0.54, 0)
        trainBridge.addChildNode(tbShape)
        for (px, pz) in [(-0.32, 0.62), (0.64, 0.14), (0.28, 0.74)] {
            addPillar(to: trainBridge, x: Float(px) * rf, z: Float(pz) * rf, height: 0.16)
        }
        // Upper jewel bearings in gold chatons!
        for (jx, jz) in [(0.0, 0.0), (0.56 * rf, 0.42 * rf), (-0.08 * rf, 0.84 * rf)] {
            let j = HorologyShapes.makeJewel(radius: 0.088, rubyMat: HorologyMaterials.ruby, chatonMat: HorologyMaterials.goldWheel)
            j.position = SCNVector3(jx, Elevation.bridgeH - 0.005, jz)
            trainBridge.addChildNode(j)
        }
        register(.trainBridge, trainBridge, y: Elevation.bridgeBottom)

        for (id, sx, sz) in [
            (MovementPieceID.trainBridgeScrew1, -0.32 * rf, 0.62 * rf),
            (MovementPieceID.trainBridgeScrew2, 0.64 * rf, 0.14 * rf),
            (MovementPieceID.trainBridgeScrew3, 0.28 * rf, 0.74 * rf)
        ] {
            let sc = HorologyShapes.makeSlottedScrew(radius: 0.068, shaftLen: 0.18, mat: HorologyMaterials.bluedSteel)
            sc.position = SCNVector3(sx, 0, sz)
            register(id, sc, y: Elevation.bridgeTop + 0.015)
        }

        // ------------------------------------------------------------------
        // SWISS LEVER ESCAPEMENT (Fork + Horns + Guard Pin + 2 Ruby Stones + Bridge!)
        // ------------------------------------------------------------------
        let palletFork = SCNNode()
        let pfBody = HorologyShapes.makeCurvedBridge(length: 0.62, width: 0.14, thickness: 0.05, mat: HorologyMaterials.polishedSteel)
        pfBody.position = SCNVector3(0.68 * rf, 0, -0.28 * rf)
        pfBody.eulerAngles = SCNVector3(-Float.pi / 2, 0.65, 0)
        palletFork.addChildNode(pfBody)
        let entryStone = SCNNode(geometry: SCNBox(width: 0.095, height: 0.06, length: 0.042, chamferRadius: 0.006))
        entryStone.geometry?.materials = [HorologyMaterials.ruby]
        entryStone.position = SCNVector3(0.49 * rf, 0.02, -0.46 * rf)
        palletFork.addChildNode(entryStone)
        let exitStone = entryStone.clone()
        exitStone.position = SCNVector3(0.66 * rf, 0.02, -0.42 * rf)
        palletFork.addChildNode(exitStone)
        // Guard pin facing balance impulse roller!
        let guardPin = SCNNode(geometry: SCNCylinder(radius: 0.018, height: 0.14))
        guardPin.geometry?.materials = [HorologyMaterials.goldWheel]
        guardPin.eulerAngles = SCNVector3(Float.pi / 2, 0.65, 0)
        guardPin.position = SCNVector3(0.78 * rf, 0.02, -0.06 * rf)
        palletFork.addChildNode(guardPin)
        register(.palletFork, palletFork, y: Elevation.wheelsCenter + 0.02)

        let pBridge = SCNNode()
        let pbShape = HorologyShapes.makeCurvedBridge(length: 0.72, width: 0.30, thickness: 0.075, mat: HorologyMaterials.gunmetal)
        pbShape.position = SCNVector3(0.68 * rf, 0, -0.28 * rf)
        pbShape.eulerAngles = SCNVector3(-Float.pi / 2, 0.65, 0)
        pBridge.addChildNode(pbShape)
        let pbJewel = HorologyShapes.makeJewel(radius: 0.072, rubyMat: HorologyMaterials.ruby, chatonMat: HorologyMaterials.goldWheel)
        pbJewel.position = SCNVector3(0.68 * rf, 0.07, -0.28 * rf)
        pBridge.addChildNode(pbJewel)
        addPillar(to: pBridge, x: 0.48 * rf, z: -0.40 * rf, height: 0.18)
        addPillar(to: pBridge, x: 0.88 * rf, z: -0.16 * rf, height: 0.18)
        register(.palletBridge, pBridge, y: Elevation.palletBridgeTop - 0.08)

        let pbs1 = HorologyShapes.makeSlottedScrew(radius: 0.056, shaftLen: 0.16, mat: HorologyMaterials.bluedSteel)
        pbs1.position = SCNVector3(0.48 * rf, 0, -0.40 * rf)
        register(.palletBridgeScrew1, pbs1, y: Elevation.palletBridgeTop + 0.01)

        let pbs2 = HorologyShapes.makeSlottedScrew(radius: 0.056, shaftLen: 0.16, mat: HorologyMaterials.bluedSteel)
        pbs2.position = SCNVector3(0.88 * rf, 0, -0.16 * rf)
        register(.palletBridgeScrew2, pbs2, y: Elevation.palletBridgeTop + 0.01)

        // ------------------------------------------------------------------
        // BALANCE COMPLETE (Gold wheel + Poise Weights + Hairspring + Incabloc Shock + Lyre Spring!)
        // ------------------------------------------------------------------
        let balNode = SCNNode()
        let bx: Float = 0.84 * rf
        let bz: Float = 0.18 * rf
        let wheelGrp = SCNNode()
        wheelGrp.position = SCNVector3(bx, -0.06, bz)
        let rim = SCNNode(geometry: SCNTorus(ringRadius: 0.62 * rScale, pipeRadius: 0.048))
        rim.geometry?.materials = [HorologyMaterials.goldWheel]
        wheelGrp.addChildNode(rim)
        for i in 0..<3 {
            let sp = SCNNode(geometry: SCNBox(width: 1.20 * rScale, height: 0.025, length: 0.048, chamferRadius: 0.008))
            sp.geometry?.materials = [HorologyMaterials.goldWheel]
            sp.eulerAngles = SCNVector3(0, Float(i) * Float.pi / 3, 0)
            wheelGrp.addChildNode(sp)
        }
        let spiral = HorologyShapes.makeSpiralHairspring(turns: 4.5, startR: 0.075 * rf, endR: 0.40 * rf, mat: HorologyMaterials.bluedSteel)
        spiral.position = SCNVector3(0, 0.048, 0)
        wheelGrp.addChildNode(spiral)
        if animated {
            let swL = SCNAction.rotateBy(x: 0, y: 1.35, z: 0, duration: 0.25); swL.timingMode = .easeInEaseOut
            let swR = SCNAction.rotateBy(x: 0, y: -1.35, z: 0, duration: 0.25); swR.timingMode = .easeInEaseOut
            wheelGrp.runAction(.repeatForever(.sequence([swL, swR])))
        }
        balNode.addChildNode(wheelGrp)

        let cock = HorologyShapes.makeCurvedBridge(length: 1.02 * rScale, width: 0.34 * rScale, thickness: 0.09, mat: HorologyMaterials.rhodiumGeneva)
        cock.position = SCNVector3(bx + 0.20 * rf, 0.06, bz)
        balNode.addChildNode(cock)
        addPillar(to: balNode, x: bx + 0.56 * rf, z: bz, height: 0.32)

        // Visible Incabloc/Diashock Ruby Chaton + Lyre Shock Spring!
        let shockJewel = HorologyShapes.makeJewel(radius: 0.135, rubyMat: HorologyMaterials.ruby, chatonMat: HorologyMaterials.goldWheel)
        shockJewel.position = SCNVector3(bx, 0.14, bz)
        balNode.addChildNode(shockJewel)
        let lyreSpring = SCNNode(geometry: SCNTorus(ringRadius: 0.11, pipeRadius: 0.015))
        lyreSpring.geometry?.materials = [HorologyMaterials.polishedSteel]
        lyreSpring.position = SCNVector3(bx, 0.175, bz)
        balNode.addChildNode(lyreSpring)
        register(.balanceComplete, balNode, y: Elevation.balanceCockTop - 0.09)

        let bcs = HorologyShapes.makeSlottedScrew(radius: 0.078, shaftLen: 0.22, mat: HorologyMaterials.bluedSteel)
        bcs.position = SCNVector3(bx + 0.56 * rf, 0, bz)
        register(.balanceCockScrew, bcs, y: Elevation.balanceCockTop + 0.075)

        // ------------------------------------------------------------------
        // AUTOMATIC WINDING BRIDGE & CURVED CRESCENT ROTOR
        // ------------------------------------------------------------------
        if caliber.layer3D.hasRotor {
            let autoBridge = SCNNode()
            let abShape = HorologyShapes.makeCurvedBridge(length: 1.62 * rScale, width: 0.72 * rScale, thickness: 0.075, mat: HorologyMaterials.rhodiumGeneva)
            abShape.position = SCNVector3(0, 0, 0.12 * rf)
            autoBridge.addChildNode(abShape)
            addPillar(to: autoBridge, x: -0.62 * rf, z: 0.12 * rf, height: 0.42)
            addPillar(to: autoBridge, x: 0.62 * rf, z: 0.12 * rf, height: 0.42)
            register(.autoBridge, autoBridge, y: Elevation.autoBridgeTop - 0.07)

            let abs1 = HorologyShapes.makeSlottedScrew(radius: 0.068, shaftLen: 0.18, mat: HorologyMaterials.bluedSteel)
            abs1.position = SCNVector3(-0.62 * rf, 0, 0.12 * rf)
            register(.autoBridgeScrew1, abs1, y: Elevation.autoBridgeTop + 0.02)

            let abs2 = HorologyShapes.makeSlottedScrew(radius: 0.068, shaftLen: 0.18, mat: HorologyMaterials.bluedSteel)
            abs2.position = SCNVector3(0.62 * rf, 0, 0.12 * rf)
            register(.autoBridgeScrew2, abs2, y: Elevation.autoBridgeTop + 0.02)

            let rotor = HorologyShapes.makeRealisticRotor(
                outerRadius: 1.88 * rScale,
                hubMat: HorologyMaterials.goldWheel,
                bladeMat: HorologyMaterials.rhodiumGeneva,
                rimMat: HorologyMaterials.gunmetal,
                steelMat: HorologyMaterials.polishedSteel,
                screwMat: HorologyMaterials.bluedSteel
            )
            if animated {
                let sA = SCNAction.rotateBy(x: 0, y: 1.0, z: 0, duration: 3.8); sA.timingMode = .easeInEaseOut
                let sB = SCNAction.rotateBy(x: 0, y: -1.0, z: 0, duration: 3.8); sB.timingMode = .easeInEaseOut
                rotor.runAction(.repeatForever(.sequence([sA, sB])))
            }
            register(.rotor, rotor, y: Elevation.rotorY)

            let rotorScrew = HorologyShapes.makeSlottedScrew(radius: 0.095, shaftLen: 0.22, mat: HorologyMaterials.bluedSteel)
            rotorScrew.position = SCNVector3(0, 0, 0)
            register(.rotorScrew, rotorScrew, y: Elevation.rotorY + 0.085)
        }

        return BuiltWatch(scene: scene, pieceNodes: pieceNodes, baseY: baseY, nodePieceMap: nodePieceMap, orderedPieces: orderedPieces)
    }
}

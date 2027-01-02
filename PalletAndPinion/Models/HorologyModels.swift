import Foundation
import SwiftUI

enum WindingType: String, Codable, CaseIterable, Identifiable {
    case automatic = "Automatic"
    case manual = "Manual"
    case chronograph = "Chronograph"

    var id: String { rawValue }
}

enum DifficultyLevel: String, Codable, CaseIterable, Identifiable {
    case beginner = "Beginner"
    case intermediate = "Intermediate"
    case advanced = "Advanced"

    var id: String { rawValue }

    var color: Color {
        switch self {
        case .beginner: return BenchTheme.emerald
        case .intermediate: return BenchTheme.brass
        case .advanced: return BenchTheme.ruby
        }
    }
}

enum CleaningRule: String, Codable, CaseIterable {
    case ultrasonicSafe = "Ultrasonic Safe"
    case fineMeshBasket = "Fine Mesh Basket"
    case handCleanOnly = "Hand Clean Only — No Ultrasonic!"

    var shortLabel: String {
        switch self {
        case .ultrasonicSafe: return "Ultrasonic Safe"
        case .fineMeshBasket: return "Fine Mesh Basket"
        case .handCleanOnly: return "Hand Clean Only"
        }
    }

    var color: Color {
        switch self {
        case .ultrasonicSafe: return BenchTheme.emerald
        case .fineMeshBasket: return BenchTheme.amberWarn
        case .handCleanOnly: return BenchTheme.ruby
        }
    }

    var icon: String {
        switch self {
        case .ultrasonicSafe: return "drop.circle.fill"
        case .fineMeshBasket: return "square.grid.3x3.fill"
        case .handCleanOnly: return "hand.raised.fill"
        }
    }
}

enum CleaningBasket: String, Codable, CaseIterable, Identifiable {
    case caseRotor = "Case / Rotor"
    case platesBridges = "Plates & Bridges"
    case wheelsPinions = "Wheels & Pinions"
    case handCleanOnly = "Hand-Clean Only"

    var id: String { rawValue }

    var color: Color {
        switch self {
        case .caseRotor: return BenchTheme.bluedSteel
        case .platesBridges: return BenchTheme.brass
        case .wheelsPinions: return BenchTheme.emerald
        case .handCleanOnly: return BenchTheme.ruby
        }
    }
}

enum SubAssemblyID: String, Codable, CaseIterable, Identifiable {
    case rotor = "rotor"
    case balance = "balance"
    case pallet = "pallet"
    case geartrain = "geartrain"
    case mainplate = "mainplate"
    case keylessCalendar = "keylessCalendar"
    case chronograph = "chronograph"

    var id: String { rawValue }

    var displayName: String {
        switch self {
        case .rotor: return "Automatic Rotor & Winding Bridge"
        case .balance: return "Balance Cock & Balance Wheel"
        case .pallet: return "Pallet Fork & Bridge"
        case .geartrain: return "Barrel & Gear Train"
        case .mainplate: return "Mainplate"
        case .keylessCalendar: return "Keyless & Dial-Side Calendar"
        case .chronograph: return "Chronograph Module"
        }
    }

    var shortName: String {
        switch self {
        case .rotor: return "Rotor & Auto"
        case .balance: return "Balance"
        case .pallet: return "Pallet Fork"
        case .geartrain: return "Barrel & Train"
        case .mainplate: return "Mainplate"
        case .keylessCalendar: return "Keyless / Date"
        case .chronograph: return "Chrono Module"
        }
    }

    var imageName: String {
        switch self {
        case .rotor: return "PartRotor"
        case .balance: return "PartBalance"
        case .pallet: return "PartPallet"
        case .geartrain: return "PartGearTrain"
        case .mainplate: return "PartMainplate"
        case .keylessCalendar: return "PartCalendar"
        case .chronograph: return "PartChronograph"
        }
    }

    var defaultOrderIndex: Int {
        switch self {
        case .chronograph: return 0
        case .rotor: return 1
        case .balance: return 2
        case .pallet: return 3
        case .geartrain: return 4
        case .mainplate: return 5
        case .keylessCalendar: return 6
        }
    }
}

struct CaliberSpecs: Codable, Hashable {
    let diameterMM: String
    let heightMM: String
    let jewels: Int
    let vph: Int
    let frequencyHz: String
    let powerReserveHours: String
    let liftAngleDeg: Int
    let stemTap: String
    let screwCountApprox: Int
    let hacking: Bool
    let handWinding: Bool
}

struct Layer3DConfig: Codable, Hashable {
    let hasRotor: Bool
    let hasChronograph: Bool
    let hasCalendar: Bool
    let hasDayWheel: Bool
    let hasGMTHand: Bool
    let radiusScale: Float
    let thicknessScale: Float
    let finish: String
}

struct PartItem: Codable, Identifiable, Hashable {
    let id: String
    let name: String
    let subAssembly: SubAssemblyID
    let quantity: Int
    let referenceCode: String
    let dimensions: String?
    let imageName: String
    let cleaningRule: CleaningRule
    let oilType: String
    let benchTip: String
}

struct TimegrapherSnapshot: Codable, Identifiable, Hashable {
    let id: UUID
    let caliberID: String
    let label: String // "Before Service" | "After Service"
    let recordedAt: Date
    let rateSecPerDay: Double
    let beatErrorMS: Double
    let estimatedVPH: Int
}

struct ServiceStep: Codable, Identifiable, Hashable {
    let id: String
    let order: Int
    let title: String
    let subAssembly: SubAssemblyID
    let instruction: String
    let hints: [String]
    let caution: String?
    let tools: [String]
    let recommendedTray: String
    let recommendedBasket: CleaningBasket
    let rebuildOilCue: String
    let rebuildCheck: String
}

struct TroubleshootTip: Codable, Identifiable, Hashable {
    let id: String
    let symptom: String
    let causeAndFix: String
    let relatedSubAssembly: SubAssemblyID
}

enum VerificationTier: String, Codable, CaseIterable, Identifiable {
    case illustrativeCAD = "illustrativeCAD"
    case techSheetChecked = "techSheetChecked"
    case caliperVerified = "caliperVerified"
    case watchmakerReviewed = "watchmakerReviewed"

    var id: String { rawValue }

    init(from decoder: Decoder) throws {
        let container = try decoder.singleValueContainer()
        let raw = (try? container.decode(String.self)) ?? ""
        self = VerificationTier(rawValue: raw) ?? .illustrativeCAD
    }

    var label: String {
        switch self {
        case .illustrativeCAD: return "Illustrative CAD"
        case .techSheetChecked: return "Tech-Sheet Checked"
        case .caliperVerified: return "Caliper-Verified"
        case .watchmakerReviewed: return "Watchmaker Reviewed"
        }
    }

    var shortLabel: String {
        switch self {
        case .illustrativeCAD: return "Illustrative"
        case .techSheetChecked: return "Tech-Sheet"
        case .caliperVerified: return "Caliper"
        case .watchmakerReviewed: return "Reviewed"
        }
    }

    var color: Color {
        switch self {
        case .illustrativeCAD: return BenchTheme.amberWarn
        case .techSheetChecked: return BenchTheme.bluedSteel
        case .caliperVerified: return .teal
        case .watchmakerReviewed: return BenchTheme.emerald
        }
    }

    var icon: String {
        switch self {
        case .illustrativeCAD: return "cube.transparent"
        case .techSheetChecked: return "doc.text.magnifyingglass"
        case .caliperVerified: return "ruler"
        case .watchmakerReviewed: return "checkmark.seal.fill"
        }
    }

    var honestSummary: String {
        switch self {
        case .illustrativeCAD:
            return "3D geometry is a parametric approximation built for visual orientation and service sequencing—not an OEM STEP file or manufacturing blueprint."
        case .techSheetChecked:
            return "Key dimensions, bridge layout, and teardown sequence have been cross-checked against published 2D technical documents and service sheets."
        case .caliperVerified:
            return "Primary geometry, clearances, and screw counts have been directly measured with calipers against a physical donor movement."
        case .watchmakerReviewed:
            return "Geometry, disassembly order, lubrication notes, and cautions have been reviewed and signed off by a practicing watchmaker."
        }
    }
}

struct Caliber: Codable, Identifiable, Hashable {
    let id: String
    let name: String
    let compatibilityNote: String
    let summary: String
    let windingType: WindingType
    let complications: [String]
    let difficulty: DifficultyLevel
    let specs: CaliberSpecs
    let layer3D: Layer3DConfig
    let parts: [PartItem]
    let steps: [ServiceStep]
    let troubleshooting: [TroubleshootTip]
    /// Optional verification status decoded from JSON; defaults to `.illustrativeCAD` when omitted.
    let verificationTier: VerificationTier?

    var effectiveVerificationTier: VerificationTier {
        verificationTier ?? .illustrativeCAD
    }
}

// MARK: - On-Device Project / Bench Session State

struct PhotoPin: Codable, Identifiable, Hashable {
    let id: UUID
    let number: Int
    let normalizedX: Double
    let normalizedY: Double
    let note: String
}

struct StepProgressRecord: Codable, Hashable {
    var teardownCompleted: Bool = false
    var rebuildCompleted: Bool = false
    var trayPocket: String = ""
    var basket: CleaningBasket?
    var macroPhotoFilename: String?
    var pins: [PhotoPin] = []
    var userNote: String = ""
}

struct BenchSession: Codable, Identifiable, Hashable {
    let id: UUID
    let caliberID: String
    var createdAt: Date
    var lastUpdated: Date
    var currentMode: String // "teardown" | "rebuild"
    var steps: [String: StepProgressRecord] = [:]
}

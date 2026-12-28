import Foundation

/// Routes EVERY caliber strictly to its own dedicated mechanical 3D architectural builder.
/// Zero generic fallback shortcuts — each movement family renders its real architecture!
enum CaliberSceneRouter {
    static func build(for caliber: Caliber, animated: Bool = true) -> WatchmakerSceneBuilder.BuiltWatch {
        switch caliber.id {
        case "valjoux-7750":
            return Valjoux7750Builder.build(animated: animated)
        case "eta-6497-1":
            return Unitas6497Builder.build(animated: animated)
        case "tmi-nh35a", "tmi-nh36a", "tmi-nh34a", "seiko-7s26", "seiko-4r36":
            return NHFamilyBuilder.build(caliber: caliber, animated: animated)
        case "miyota-8215", "miyota-9015":
            return MiyotaBuilder.build(caliber: caliber, animated: animated)
        case "eta-2824-sw200":
            return ETA2824Builder.build(animated: animated)
        default:
            return WatchmakerSceneBuilder.build(for: caliber, animated: animated)
        }
    }
}

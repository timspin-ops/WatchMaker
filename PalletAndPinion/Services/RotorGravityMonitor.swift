import Foundation
import CoreMotion
import SwiftUI

/// Drives realistic pendulum-damped automatic rotor swing from iPhone gravity vector
/// (CoreMotion requires zero permission prompts on iOS; gracefully idles on Simulator).
@MainActor
final class RotorGravityMonitor: ObservableObject {
    @Published private(set) var angleRadians: Double = 0.0
    @Published var isEnabled: Bool = true

    private let motion = CMMotionManager()
    private var velocity: Double = 0.0
    private var isRunning = false

    func start() {
        guard isEnabled, !isRunning, motion.isDeviceMotionAvailable else { return }
        isRunning = true
        motion.deviceMotionUpdateInterval = 1.0 / 30.0
        motion.startDeviceMotionUpdates(to: .main) { [weak self] data, _ in
            guard let self, self.isEnabled, let g = data?.gravity else { return }
            // Ignore updates when the phone lies nearly dead flat on a bench
            let horiz = hypot(g.x, g.y)
            guard horiz > 0.16 else { return }
            // Upright portrait iPhone has g=(0,-1) -> target=0.0 (heavy weight hangs at 6:00 bottom!).
            // Tilt right (g.x>0) -> +angle swings weight right (3:00); tilt left (g.x<0) -> -angle (9:00).
            // Matches Three.js rotorPivot.rotation.y around +Y: (x', z') = (R sin a, R cos a).
            let target = atan2(g.x, -g.y)
            var delta = target - self.angleRadians
            while delta > .pi { delta -= 2.0 * .pi }
            while delta < -.pi { delta += 2.0 * .pi }
            // Smooth horological ball-bearing pendulum feel (gentle spring + light bearing damping)
            self.velocity = (self.velocity + delta * 0.16) * 0.78
            self.angleRadians += self.velocity
        }
    }

    func stop() {
        guard isRunning else { return }
        motion.stopDeviceMotionUpdates()
        isRunning = false
    }

    func setEnabled(_ enabled: Bool) {
        isEnabled = enabled
        if enabled { start() } else { stop() }
    }
}

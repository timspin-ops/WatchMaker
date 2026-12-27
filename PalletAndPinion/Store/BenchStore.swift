import Foundation
import SwiftUI
import UIKit

@MainActor
final class BenchStore: ObservableObject {
    @Published private(set) var calibers: [Caliber] = []
    @Published private(set) var sessions: [BenchSession] = []
    @Published var loadError: String?

    private let sessionsKey = "pallet_and_pinion_sessions_v1"
    private let fm = FileManager.default

    private var photosDirectory: URL {
        let docs = fm.urls(for: .documentDirectory, in: .userDomainMask).first!
        let dir = docs.appendingPathComponent("MacroPhotos", isDirectory: true)
        if !fm.fileExists(atPath: dir.path) {
            try? fm.createDirectory(at: dir, withIntermediateDirectories: true)
        }
        return dir
    }

    init() {
        loadCalibers()
        loadSessions()
    }

    private func loadCalibers() {
        guard let url = Bundle.main.url(forResource: "calibers", withExtension: "json") else {
            loadError = "calibers.json could not be found in the app bundle."
            return
        }
        do {
            let data = try Data(contentsOf: url)
            let decoder = JSONDecoder()
            self.calibers = try decoder.decode([Caliber].self, from: data)
        } catch {
            loadError = "Failed to decode calibers.json: \(error.localizedDescription)"
        }
    }

    private func loadSessions() {
        guard let data = UserDefaults.standard.data(forKey: sessionsKey) else { return }
        let decoder = JSONDecoder()
        decoder.dateDecodingStrategy = .iso8601
        if let decoded = try? decoder.decode([BenchSession].self, from: data) {
            self.sessions = decoded
        }
    }

    private func persistSessions() {
        let encoder = JSONEncoder()
        encoder.dateEncodingStrategy = .iso8601
        if let data = try? encoder.encode(sessions) {
            UserDefaults.standard.set(data, forKey: sessionsKey)
        }
    }

    func caliber(for id: String) -> Caliber? {
        calibers.first { $0.id == id }
    }

    func activeSession(for caliberID: String) -> BenchSession {
        if let existing = sessions.first(where: { $0.caliberID == caliberID }) {
            return existing
        }
        let created = BenchSession(
            id: UUID(),
            caliberID: caliberID,
            createdAt: Date(),
            lastUpdated: Date(),
            currentMode: "teardown",
            steps: [:]
        )
        sessions.append(created)
        persistSessions()
        return created
    }

    func updateStep(
        caliberID: String,
        stepID: String,
        mutate: (inout StepProgressRecord) -> Void
    ) {
        if let idx = sessions.firstIndex(where: { $0.caliberID == caliberID }) {
            var record = sessions[idx].steps[stepID] ?? StepProgressRecord()
            mutate(&record)
            sessions[idx].steps[stepID] = record
            sessions[idx].lastUpdated = Date()
        } else {
            var session = BenchSession(
                id: UUID(),
                caliberID: caliberID,
                createdAt: Date(),
                lastUpdated: Date(),
                currentMode: "teardown",
                steps: [:]
            )
            var record = StepProgressRecord()
            mutate(&record)
            session.steps[stepID] = record
            sessions.append(session)
        }
        persistSessions()
    }

    func resetSession(caliberID: String) {
        if let session = sessions.first(where: { $0.caliberID == caliberID }) {
            for record in session.steps.values {
                if let fname = record.macroPhotoFilename {
                    try? fm.removeItem(at: photosDirectory.appendingPathComponent(fname))
                }
            }
        }
        sessions.removeAll { $0.caliberID == caliberID }
        persistSessions()
    }

    func completedTeardownCount(for caliber: Caliber) -> Int {
        guard let session = sessions.first(where: { $0.caliberID == caliber.id }) else { return 0 }
        return caliber.steps.filter { session.steps[$0.id]?.teardownCompleted == true }.count
    }

    func completedRebuildCount(for caliber: Caliber) -> Int {
        guard let session = sessions.first(where: { $0.caliberID == caliber.id }) else { return 0 }
        return caliber.steps.filter { session.steps[$0.id]?.rebuildCompleted == true }.count
    }

    // MARK: - On-Device Macro Photos

    func saveMacroPhoto(_ image: UIImage, caliberID: String, stepID: String) -> String? {
        let filename = "\(caliberID)_\(stepID)_\(UUID().uuidString.prefix(8)).jpg"
        let url = photosDirectory.appendingPathComponent(filename)
        guard let data = image.jpegData(compressionQuality: 0.82) else { return nil }
        do {
            try data.write(to: url, options: .atomic)
            updateStep(caliberID: caliberID, stepID: stepID) { record in
                if let old = record.macroPhotoFilename {
                    try? fm.removeItem(at: photosDirectory.appendingPathComponent(old))
                }
                record.macroPhotoFilename = filename
            }
            return filename
        } catch {
            return nil
        }
    }

    func loadMacroPhoto(filename: String?) -> UIImage? {
        guard let filename, !filename.isEmpty else { return nil }
        let url = photosDirectory.appendingPathComponent(filename)
        guard fm.fileExists(atPath: url.path) else { return nil }
        return UIImage(contentsOfFile: url.path)
    }

    func deleteMacroPhoto(caliberID: String, stepID: String) {
        updateStep(caliberID: caliberID, stepID: stepID) { record in
            if let old = record.macroPhotoFilename {
                try? fm.removeItem(at: photosDirectory.appendingPathComponent(old))
            }
            record.macroPhotoFilename = nil
            record.pins = []
        }
    }

    func recentActiveSessions() -> [BenchSession] {
        sessions
            .filter { !$0.steps.isEmpty }
            .sorted { $0.lastUpdated > $1.lastUpdated }
    }
}

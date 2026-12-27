import SwiftUI
import AVFoundation

struct TimegrapherView: View {
    let caliber: Caliber
    @EnvironmentObject private var store: BenchStore

    @StateObject private var engine = AcousticBeatEngine()
    @State private var beforeSnapshot: TimegrapherSnapshot?
    @State private var afterSnapshot: TimegrapherSnapshot?
    @State private var selectedTab = 0 // 0 = Mic Meter, 1 = Tuning & Hairspring Guide

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                Picker("View", selection: $selectedTab) {
                    Text("Mic Timegrapher").tag(0)
                    Text("Tuning & Repairs").tag(1)
                }
                .pickerStyle(.segmented)

                if selectedTab == 0 {
                    meterSection
                } else {
                    tuningGuideSection
                }
            }
            .padding(16)
        }
        .benchBackdrop()
        .navigationTitle("Timegrapher & Tuning")
        .navigationBarTitleDisplayMode(.inline)
        .onAppear { loadSnapshots() }
        .onDisappear { engine.stop() }
    }

    private var meterSection: some View {
        VStack(alignment: .leading, spacing: 16) {
            VStack(alignment: .leading, spacing: 4) {
                Text("ACOUSTIC BEAT ANALYZER")
                    .font(BenchTheme.monoSpec(10.5, weight: .bold))
                    .foregroundStyle(BenchTheme.brass)
                    .tracking(1.2)
                Text("Target: \(caliber.specs.vph) vph (\(caliber.specs.frequencyHz)) · Lift \(caliber.specs.liftAngleDeg)°")
                    .font(.caption)
                    .foregroundStyle(BenchTheme.pewter)
            }

            // Live Big Readouts
            HStack(spacing: 10) {
                readoutCard("RATE", String(format: "%+.1f s/d", engine.rateSecPerDay), rateColor(engine.rateSecPerDay))
                readoutCard("BEAT ERROR", String(format: "%.2f ms", engine.beatErrorMS), engine.beatErrorMS <= 0.8 ? BenchTheme.emerald : BenchTheme.amberWarn)
                readoutCard("TICKS", "\(engine.tickCount)", BenchTheme.pearl)
            }

            // Live Beat Strip Trace
            VStack(alignment: .leading, spacing: 8) {
                HStack {
                    Text("LIVE BEAT TRACE")
                        .font(BenchTheme.monoSpec(10, weight: .semibold))
                        .foregroundStyle(BenchTheme.brass)
                    Spacer()
                    Text(engine.isListening ? "LISTENING — HOLD NEAR CROWN" : "IDLE")
                        .font(BenchTheme.monoSpec(9.5, weight: .semibold))
                        .foregroundStyle(engine.isListening ? BenchTheme.emerald : BenchTheme.pewter)
                }

                GeometryReader { geo in
                    ZStack {
                        RoundedRectangle(cornerRadius: 12)
                            .fill(BenchTheme.obsidian.opacity(0.9))
                        // Center reference line
                        Path { p in
                            p.move(to: CGPoint(x: 0, y: geo.size.height / 2))
                            p.addLine(to: CGPoint(x: geo.size.width, y: geo.size.height / 2))
                        }
                        .stroke(BenchTheme.brass.opacity(0.25), style: StrokeStyle(lineWidth: 1, dash: [4, 4]))

                        // Plotted tick offsets
                        ForEach(Array(engine.recentOffsetsMS.enumerated()), id: \.offset) { idx, offset in
                            let x = (CGFloat(idx) / CGFloat(max(engine.recentOffsetsMS.count - 1, 1))) * (geo.size.width - 16) + 8
                            let clamped = min(max(offset, -4.0), 4.0)
                            let y = geo.size.height / 2 - CGFloat(clamped / 4.0) * (geo.size.height * 0.40)
                            Circle()
                                .fill(idx % 2 == 0 ? BenchTheme.brassBright : BenchTheme.emerald)
                                .frame(width: 5, height: 5)
                                .position(x: x, y: y)
                        }
                    }
                }
                .frame(height: 120)
                .overlay(RoundedRectangle(cornerRadius: 12).stroke(BenchTheme.slateBorder, lineWidth: 0.9))
            }
            .padding(14)
            .benchCard()

            // Start / Stop Button
            Button {
                HapticsManager.shared.detent(intensity: 0.6)
                if engine.isListening {
                    engine.stop()
                } else {
                    engine.start(targetVPH: caliber.specs.vph)
                }
            } label: {
                Label(engine.isListening ? "Stop Microphone" : "Start Listening", systemImage: engine.isListening ? "stop.circle.fill" : "waveform.circle.fill")
                    .font(.headline)
                    .foregroundStyle(BenchTheme.obsidian)
                    .frame(maxWidth: .infinity)
                    .frame(height: 50)
                    .background(engine.isListening ? BenchTheme.ruby : BenchTheme.brass, in: RoundedRectangle(cornerRadius: 14))
            }

            if let err = engine.errorMessage {
                Text(err)
                    .font(.caption)
                    .foregroundStyle(BenchTheme.ruby)
            }

            // Before / After Comparison Snapshots
            HStack(spacing: 10) {
                Button {
                    saveSnapshot(label: "Before Service")
                } label: {
                    Label("Save Before", systemImage: "bookmark")
                        .font(.subheadline.weight(.semibold))
                        .foregroundStyle(BenchTheme.pearl)
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 10)
                        .background(BenchTheme.slateSurface, in: RoundedRectangle(cornerRadius: 12))
                }

                Button {
                    saveSnapshot(label: "After Service")
                } label: {
                    Label("Save After", systemImage: "checkmark.seal")
                        .font(.subheadline.weight(.semibold))
                        .foregroundStyle(BenchTheme.obsidian)
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 10)
                        .background(BenchTheme.emerald, in: RoundedRectangle(cornerRadius: 12))
                }
            }

            if beforeSnapshot != nil || afterSnapshot != nil {
                VStack(alignment: .leading, spacing: 8) {
                    Text("BEFORE vs AFTER SERVICE")
                        .font(BenchTheme.monoSpec(10.5, weight: .bold))
                        .foregroundStyle(BenchTheme.brass)
                    if let b = beforeSnapshot {
                        snapshotRow(b, accent: BenchTheme.amberWarn)
                    }
                    if let a = afterSnapshot {
                        snapshotRow(a, accent: BenchTheme.emerald)
                    }
                }
                .padding(14)
                .benchCard()
            }

            Text("Bench Tip: Place your iPhone microphone lightly against the case side/crown in a quiet room. Acoustic detection estimates rate & beat error relative to \(caliber.specs.vph) vph.")
                .font(.caption)
                .foregroundStyle(BenchTheme.pewter)
        }
    }

    private var tuningGuideSection: some View {
        VStack(alignment: .leading, spacing: 14) {
            guideBlock(
                title: "1. Regulation for \(caliber.name)",
                color: BenchTheme.brass,
                bullets: [
                    "Lift angle reference: \(caliber.specs.liftAngleDeg)° · Target rate: \(caliber.specs.vph) vph (\(caliber.specs.frequencyHz)).",
                    "Identify the two arms on the balance cock: the regulator lever (changes + / − rate) and the beat-error stud carrier (balances tick vs tock).",
                    "Make microscopic nudges with sharpened pegwood—never steel tweezers—and re-measure for 30 seconds after every move."
                ]
            )
            guideBlock(
                title: "2. Dialing Beat Error Below 0.5 ms",
                color: BenchTheme.emerald,
                bullets: [
                    "If the trace splits into two wide parallel bands, adjust the stud carrier slightly to bring both lines together.",
                    "Check beat error in dial-up and crown-down positions before finalizing rate."
                ]
            )
            guideBlock(
                title: "3. Straightening a Bent Balance Hairspring",
                color: BenchTheme.ruby,
                bullets: [
                    "Remove the balance cock and lay it flat over a clean white pith or mirror stage under 15x–20x loupe magnification.",
                    "First flatten out-of-plane bends (flatness) before correcting radial centering (concentricity).",
                    "Work strictly with two ultra-fine non-magnetic #5 tweezers; make tiny counter-kinks only at the exact bend apex—never yank outward."
                ]
            )
            guideBlock(
                title: "4. Replacing a Winding Stem (\(caliber.specs.stemTap))",
                color: BenchTheme.bluedSteel,
                bullets: [
                    "Pull crown to setting position (or press detent lightly) to release old stem cleanly without displacing the yoke.",
                    "Unscrew crown from old stem using a pin vise on the flat/shaft (wrap shaft in brass/paper so jaws don't mar threads).",
                    "Cut the new \(caliber.specs.stemTap) stem gradually with end-nippers, deburr threads with a diamond file, test-fit inside case, and secure with a microscopic dot of removable threadlocker (e.g., Loctite 222)."
                ]
            )
        }
    }

    private func guideBlock(title: String, color: Color, bullets: [String]) -> some View {
        VStack(alignment: .leading, spacing: 8) {
            Text(title)
                .font(.headline)
                .foregroundStyle(color)
            ForEach(bullets, id: \.self) { b in
                HStack(alignment: .top, spacing: 8) {
                    Text("•").foregroundStyle(color)
                    Text(b)
                        .font(.subheadline)
                        .foregroundStyle(BenchTheme.pearl.opacity(0.92))
                }
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(14)
        .benchCard(border: color.opacity(0.35))
    }

    private func readoutCard(_ label: String, _ value: String, _ color: Color) -> some View {
        VStack(spacing: 3) {
            Text(label)
                .font(BenchTheme.monoSpec(9, weight: .semibold))
                .foregroundStyle(BenchTheme.pewter)
            Text(value)
                .font(BenchTheme.monoSpec(14, weight: .bold))
                .foregroundStyle(color)
        }
        .frame(maxWidth: .infinity)
        .padding(.vertical, 12)
        .benchCard(cornerRadius: 14)
    }

    private func snapshotRow(_ s: TimegrapherSnapshot, accent: Color) -> some View {
        HStack {
            Text(s.label)
                .font(.subheadline.weight(.semibold))
                .foregroundStyle(accent)
            Spacer()
            Text(String(format: "%+.1f s/d · %.2f ms", s.rateSecPerDay, s.beatErrorMS))
                .font(BenchTheme.monoSpec(12, weight: .semibold))
                .foregroundStyle(BenchTheme.pearl)
        }
    }

    private func rateColor(_ r: Double) -> Color {
        if abs(r) <= 10 { return BenchTheme.emerald }
        if abs(r) <= 25 { return BenchTheme.brassBright }
        return BenchTheme.amberWarn
    }

    private func saveSnapshot(label: String) {
        HapticsManager.shared.doubleClick()
        let snap = TimegrapherSnapshot(
            id: UUID(),
            caliberID: caliber.id,
            label: label,
            recordedAt: Date(),
            rateSecPerDay: engine.rateSecPerDay,
            beatErrorMS: engine.beatErrorMS,
            estimatedVPH: caliber.specs.vph
        )
        if let data = try? JSONEncoder().encode(snap) {
            UserDefaults.standard.set(data, forKey: "tg_\(caliber.id)_\(label)")
        }
        if label == "Before Service" { beforeSnapshot = snap } else { afterSnapshot = snap }
    }

    private func loadSnapshots() {
        if let d = UserDefaults.standard.data(forKey: "tg_\(caliber.id)_Before Service"),
           let s = try? JSONDecoder().decode(TimegrapherSnapshot.self, from: d) {
            beforeSnapshot = s
        }
        if let d = UserDefaults.standard.data(forKey: "tg_\(caliber.id)_After Service"),
           let s = try? JSONDecoder().decode(TimegrapherSnapshot.self, from: d) {
            afterSnapshot = s
        }
    }
}

// MARK: - Lightweight On-Device AVAudioEngine Beat Detector

final class AcousticBeatEngine: ObservableObject {
    @Published var isListening = false
    @Published var rateSecPerDay: Double = 0
    @Published var beatErrorMS: Double = 0
    @Published var tickCount: Int = 0
    @Published var recentOffsetsMS: [Double] = []
    @Published var errorMessage: String?

    private var audioEngine: AVAudioEngine?
    private var lastTickTime: Double = 0
    private var intervals: [Double] = []
    private var targetInterval: Double = 1.0 / 6.0

    func start(targetVPH: Int) {
        stop()
        errorMessage = nil
        targetInterval = 3600.0 / Double(max(targetVPH, 14400))
        intervals.removeAll()
        recentOffsetsMS.removeAll()
        tickCount = 0
        lastTickTime = 0

        let session = AVAudioSession.sharedInstance()
        session.requestRecordPermission { [weak self] granted in
            DispatchQueue.main.async {
                guard let self else { return }
                guard granted else {
                    self.errorMessage = "Microphone access denied. Enable in Settings → Privacy → Microphone."
                    return
                }
                do {
                    try session.setCategory(.record, mode: .measurement, options: [])
                    try session.setActive(true)
                    let eng = AVAudioEngine()
                    let input = eng.inputNode
                    let fmt = input.outputFormat(forBus: 0)
                    input.installTap(onBus: 0, bufferSize: 1024, format: fmt) { [weak self] buffer, _ in
                        self?.processBuffer(buffer, sampleRate: fmt.sampleRate)
                    }
                    try eng.start()
                    self.audioEngine = eng
                    self.isListening = true
                } catch {
                    self.errorMessage = "Audio error: \(error.localizedDescription)"
                }
            }
        }
    }

    func stop() {
        audioEngine?.inputNode.removeTap(onBus: 0)
        audioEngine?.stop()
        audioEngine = nil
        isListening = false
    }

    private func processBuffer(_ buffer: AVAudioPCMBuffer, sampleRate: Double) {
        guard let ch = buffer.floatChannelData?[0] else { return }
        let frameCount = Int(buffer.frameLength)
        var peak: Float = 0
        for i in 0..<frameCount {
            let v = abs(ch[i])
            if v > peak { peak = v }
        }
        guard peak > 0.08 else { return }

        let now = CFAbsoluteTimeGetCurrent()
        let minGap = targetInterval * 0.65
        if lastTickTime > 0 {
            let dt = now - lastTickTime
            guard dt >= minGap else { return }
            if dt <= targetInterval * 1.45 {
                intervals.append(dt)
                if intervals.count > 40 { intervals.removeFirst() }
                let offsetMS = (dt - targetInterval) * 1000.0
                DispatchQueue.main.async {
                    self.tickCount += 1
                    self.recentOffsetsMS.append(offsetMS)
                    if self.recentOffsetsMS.count > 36 { self.recentOffsetsMS.removeFirst() }
                    self.recomputeMetrics()
                }
            }
        }
        lastTickTime = now
    }

    private func recomputeMetrics() {
        guard intervals.count >= 6 else { return }
        let avg = intervals.reduce(0, +) / Double(intervals.count)
        let driftRatio = (targetInterval - avg) / targetInterval
        rateSecPerDay = max(min(driftRatio * 86400.0, 300), -300)

        var evens: [Double] = []
        var odds: [Double] = []
        for (i, v) in intervals.enumerated() {
            if i % 2 == 0 { evens.append(v) } else { odds.append(v) }
        }
        if !evens.isEmpty && !odds.isEmpty {
            let eAvg = evens.reduce(0, +) / Double(evens.count)
            let oAvg = odds.reduce(0, +) / Double(odds.count)
            beatErrorMS = abs(eAvg - oAvg) * 1000.0
        }
    }
}

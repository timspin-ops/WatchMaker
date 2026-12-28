import SwiftUI
import AVFoundation

struct TimegrapherView: View {
    let caliber: Caliber
    @EnvironmentObject private var store: BenchStore

    @StateObject private var engine = AcousticBeatEngine()
    @State private var beforeSnapshot: TimegrapherSnapshot?
    @State private var afterSnapshot: TimegrapherSnapshot?
    @State private var selectedTab = 0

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
                Text("PRO DSP ACOUSTIC TIMEGRAPHER")
                    .font(BenchTheme.monoSpec(10.5, weight: .bold))
                    .foregroundStyle(BenchTheme.brass)
                    .tracking(1.2)
                Text("3.2–14 kHz band-pass · Median outlier filter · Lift \(caliber.specs.liftAngleDeg)° · Target \(caliber.specs.vph) vph")
                    .font(.caption)
                    .foregroundStyle(BenchTheme.pewter)
            }

            // Room Noise Calibration Card
            HStack(spacing: 12) {
                VStack(alignment: .leading, spacing: 2) {
                    Text(engine.isCalibrating ? "CALIBRATING ROOM NOISE…" : (engine.noiseCalibrated ? "ROOM CALIBRATED" : "STEP 1: CALIBRATE MIC"))
                        .font(BenchTheme.monoSpec(10, weight: .bold))
                        .foregroundStyle(engine.noiseCalibrated ? BenchTheme.emerald : BenchTheme.brass)
                    Text(engine.noiseCalibrated
                         ? String(format: "Noise floor: %.4f · Gate ×4.5 · SNR %+.0f dB", engine.noiseFloorRMS, engine.signalSNRdB)
                         : "Keep the watch away for 2.5 s to profile room hum & hiss.")
                        .font(.caption2)
                        .foregroundStyle(BenchTheme.pewter)
                }
                Spacer()
                Button {
                    HapticsManager.shared.detent(intensity: 0.5)
                    engine.calibrateRoomNoise()
                } label: {
                    Text(engine.isCalibrating ? "\(Int(engine.calibrationProgress * 100))%" : (engine.noiseCalibrated ? "Re-Cal" : "Calibrate"))
                        .font(BenchTheme.monoSpec(11, weight: .bold))
                        .foregroundStyle(BenchTheme.obsidian)
                        .padding(.horizontal, 12)
                        .padding(.vertical, 8)
                        .background(engine.noiseCalibrated ? BenchTheme.emerald : BenchTheme.brass, in: Capsule())
                }
                .disabled(engine.isCalibrating)
            }
            .padding(12)
            .benchCard(cornerRadius: 14, border: (engine.noiseCalibrated ? BenchTheme.emerald : BenchTheme.brass).opacity(0.4))

            // Live Big Readouts
            HStack(spacing: 10) {
                readoutCard("RATE", String(format: "%+.1f s/d", engine.rateSecPerDay), rateColor(engine.rateSecPerDay))
                readoutCard("BEAT ERROR", String(format: "%.2f ms", engine.beatErrorMS), engine.beatErrorMS <= 0.8 ? BenchTheme.emerald : BenchTheme.amberWarn)
                readoutCard("SNR / TICKS", String(format: "%+.0fdB · %d", engine.signalSNRdB, engine.tickCount), engine.signalSNRdB >= 10 ? BenchTheme.emerald : BenchTheme.pearl)
            }

            // Live Beat Strip Trace
            VStack(alignment: .leading, spacing: 8) {
                HStack {
                    Text("LIVE BEAT TRACE (±4 ms)")
                        .font(BenchTheme.monoSpec(10, weight: .semibold))
                        .foregroundStyle(BenchTheme.brass)
                    Spacer()
                    Text(engine.isListening ? (engine.signalSNRdB >= 10 ? "LOCKED — STRONG TICK" : "HOLD CLOSER TO CROWN") : "IDLE")
                        .font(BenchTheme.monoSpec(9.5, weight: .semibold))
                        .foregroundStyle(engine.isListening ? (engine.signalSNRdB >= 10 ? BenchTheme.emerald : BenchTheme.amberWarn) : BenchTheme.pewter)
                }

                GeometryReader { geo in
                    ZStack {
                        RoundedRectangle(cornerRadius: 12)
                            .fill(BenchTheme.obsidian.opacity(0.92))
                        Path { p in
                            p.move(to: CGPoint(x: 0, y: geo.size.height / 2))
                            p.addLine(to: CGPoint(x: geo.size.width, y: geo.size.height / 2))
                        }
                        .stroke(BenchTheme.brass.opacity(0.28), style: StrokeStyle(lineWidth: 1, dash: [4, 4]))

                        ForEach(Array(engine.recentOffsetsMS.enumerated()), id: \.offset) { idx, offset in
                            let x = (CGFloat(idx) / CGFloat(max(engine.recentOffsetsMS.count - 1, 1))) * (geo.size.width - 16) + 8
                            let clamped = min(max(offset, -4.0), 4.0)
                            let y = geo.size.height / 2 - CGFloat(clamped / 4.0) * (geo.size.height * 0.40)
                            Circle()
                                .fill(idx % 2 == 0 ? BenchTheme.brassBright : BenchTheme.emerald)
                                .frame(width: 5.5, height: 5.5)
                                .position(x: x, y: y)
                        }
                    }
                }
                .frame(height: 124)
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
                Button { saveSnapshot(label: "Before Service") } label: {
                    Label("Save Before", systemImage: "bookmark")
                        .font(.subheadline.weight(.semibold))
                        .foregroundStyle(BenchTheme.pearl)
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 10)
                        .background(BenchTheme.slateSurface, in: RoundedRectangle(cornerRadius: 12))
                }
                Button { saveSnapshot(label: "After Service") } label: {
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
                    if let b = beforeSnapshot { snapshotRow(b, accent: BenchTheme.amberWarn) }
                    if let a = afterSnapshot { snapshotRow(a, accent: BenchTheme.emerald) }
                }
                .padding(14)
                .benchCard()
            }

            Text("DSP Note: High-pass 3.2 kHz filtering strips room rumble, speech, and fan hum while preserving metallic escapement transients. Hold your iPhone mic lightly against the watch crown.")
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
            Text(title).font(.headline).foregroundStyle(color)
            ForEach(bullets, id: \.self) { b in
                HStack(alignment: .top, spacing: 8) {
                    Text("•").foregroundStyle(color)
                    Text(b).font(.subheadline).foregroundStyle(BenchTheme.pearl.opacity(0.92))
                }
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(14)
        .benchCard(border: color.opacity(0.35))
    }

    private func readoutCard(_ label: String, _ value: String, _ color: Color) -> some View {
        VStack(spacing: 3) {
            Text(label).font(BenchTheme.monoSpec(9, weight: .semibold)).foregroundStyle(BenchTheme.pewter)
            Text(value).font(BenchTheme.monoSpec(13, weight: .bold)).foregroundStyle(color).lineLimit(1).minimumScaleFactor(0.8)
        }
        .frame(maxWidth: .infinity)
        .padding(.vertical, 12)
        .benchCard(cornerRadius: 14)
    }

    private func snapshotRow(_ s: TimegrapherSnapshot, accent: Color) -> some View {
        HStack {
            Text(s.label).font(.subheadline.weight(.semibold)).foregroundStyle(accent)
            Spacer()
            Text(String(format: "%+.1f s/d · %.2f ms", s.rateSecPerDay, s.beatErrorMS))
                .font(BenchTheme.monoSpec(12, weight: .semibold)).foregroundStyle(BenchTheme.pearl)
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
           let s = try? JSONDecoder().decode(TimegrapherSnapshot.self, from: d) { beforeSnapshot = s }
        if let d = UserDefaults.standard.data(forKey: "tg_\(caliber.id)_After Service"),
           let s = try? JSONDecoder().decode(TimegrapherSnapshot.self, from: d) { afterSnapshot = s }
    }
}

// MARK: - Pro DSP Engine (Room Noise Calibration + 3.2 kHz–14 kHz Band-Pass + Sample-Clock Precision + Median Filter!)

final class AcousticBeatEngine: ObservableObject {
    @Published var isListening = false
    @Published var isCalibrating = false
    @Published var noiseCalibrated = false
    @Published var calibrationProgress: Double = 0
    @Published var noiseFloorRMS: Float = 0.015
    @Published var signalSNRdB: Double = 0
    @Published var rateSecPerDay: Double = 0
    @Published var beatErrorMS: Double = 0
    @Published var tickCount: Int = 0
    @Published var recentOffsetsMS: [Double] = []
    @Published var errorMessage: String?

    private var audioEngine: AVAudioEngine?
    private var lastTickSample: Int64 = 0
    private var processedSamples: Int64 = 0
    private var currentSampleRate: Double = 48000
    private var intervals: [Double] = []
    private var targetInterval: Double = 1.0 / 6.0

    // Simple 1-pole high-pass (~3.2 kHz) + low-pass (~14 kHz) state
    private var hpPrevX: Float = 0
    private var hpPrevY: Float = 0
    private var lpPrevY: Float = 0

    // Room calibration accumulation
    private var calSamplesCount: Int = 0
    private var calTargetSamples: Int = 0
    private var calEnergySum: Double = 0

    func calibrateRoomNoise() {
        stop()
        errorMessage = nil
        isCalibrating = true
        calibrationProgress = 0
        calSamplesCount = 0
        calEnergySum = 0

        startAudioSession { [weak self] fmt in
            guard let self else { return }
            self.currentSampleRate = fmt.sampleRate
            self.calTargetSamples = Int(fmt.sampleRate * 2.5)
            self.isListening = false
        }
    }

    func start(targetVPH: Int) {
        stop()
        errorMessage = nil
        targetInterval = 3600.0 / Double(max(targetVPH, 14400))
        intervals.removeAll()
        recentOffsetsMS.removeAll()
        tickCount = 0
        lastTickSample = 0
        processedSamples = 0
        hpPrevX = 0; hpPrevY = 0; lpPrevY = 0
        isCalibrating = false

        startAudioSession { [weak self] fmt in
            self?.currentSampleRate = fmt.sampleRate
            self?.isListening = true
        }
    }

    func stop() {
        audioEngine?.inputNode.removeTap(onBus: 0)
        audioEngine?.stop()
        audioEngine = nil
        isListening = false
        isCalibrating = false
    }

    private func startAudioSession(onReady: @escaping (AVAudioFormat) -> Void) {
        let session = AVAudioSession.sharedInstance()
        session.requestRecordPermission { [weak self] granted in
            DispatchQueue.main.async {
                guard let self else { return }
                guard granted else {
                    self.isCalibrating = false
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
                    onReady(fmt)
                } catch {
                    self.isCalibrating = false
                    self.errorMessage = "Audio error: \(error.localizedDescription)"
                }
            }
        }
    }

    private func bandPassSample(_ x: Float, sampleRate: Double) -> Float {
        // High-pass ~3.2 kHz strips AC hum, speech, traffic & table rumble
        let rcHP = 1.0 / (2.0 * Double.pi * 3200.0)
        let dt = 1.0 / sampleRate
        let aHP = Float(rcHP / (rcHP + dt))
        let hp = aHP * (hpPrevY + x - hpPrevX)
        hpPrevX = x
        hpPrevY = hp

        // Low-pass ~14 kHz strips ultra-high hiss
        let rcLP = 1.0 / (2.0 * Double.pi * 14000.0)
        let aLP = Float(dt / (rcLP + dt))
        lpPrevY += aLP * (hp - lpPrevY)
        return lpPrevY
    }

    private func processBuffer(_ buffer: AVAudioPCMBuffer, sampleRate: Double) {
        guard let ch = buffer.floatChannelData?[0] else { return }
        let n = Int(buffer.frameLength)
        let gateThreshold = max(noiseFloorRMS * 4.5, 0.025)
        let minGapSamples = Int64(targetInterval * 0.68 * sampleRate)

        var peakInBuf: Float = 0
        var sumSq: Double = 0
        var bestPeakIdx = -1

        for i in 0..<n {
            let y = abs(bandPassSample(ch[i], sampleRate: sampleRate))
            sumSq += Double(y * y)
            if y > peakInBuf {
                peakInBuf = y
                bestPeakIdx = i
            }
        }

        if isCalibrating {
            calEnergySum += sumSq
            calSamplesCount += n
            let prog = min(Double(calSamplesCount) / Double(max(calTargetSamples, 1)), 1.0)
            DispatchQueue.main.async { self.calibrationProgress = prog }
            if calSamplesCount >= calTargetSamples {
                let rms = Float(sqrt(calEnergySum / Double(max(calSamplesCount, 1))))
                DispatchQueue.main.async {
                    self.noiseFloorRMS = max(rms, 0.004)
                    self.noiseCalibrated = true
                    self.stop()
                    HapticsManager.shared.doubleClick()
                }
            }
            return
        }

        let bufRMS = max(Float(sqrt(sumSq / Double(max(n, 1)))), 0.0001)
        let snr = 20.0 * log10(Double(max(peakInBuf, 0.0001) / max(noiseFloorRMS, 0.002)))
        DispatchQueue.main.async { self.signalSNRdB = max(min(snr, 45), -10) }

        if peakInBuf > gateThreshold && bestPeakIdx >= 0 {
            let sampleStamp = processedSamples + Int64(bestPeakIdx)
            if lastTickSample > 0 {
                let deltaSamples = sampleStamp - lastTickSample
                if deltaSamples >= minGapSamples {
                    let dt = Double(deltaSamples) / sampleRate
                    // Accept within ±22% of expected beat period (rejects stray bumps!)
                    if dt >= targetInterval * 0.78 && dt <= targetInterval * 1.22 {
                        intervals.append(dt)
                        if intervals.count > 48 { intervals.removeFirst() }
                        let offsetMS = (dt - targetInterval) * 1000.0
                        DispatchQueue.main.async {
                            self.tickCount += 1
                            self.recentOffsetsMS.append(offsetMS)
                            if self.recentOffsetsMS.count > 36 { self.recentOffsetsMS.removeFirst() }
                            self.recomputeMetrics()
                        }
                    }
                    lastTickSample = sampleStamp
                }
            } else {
                lastTickSample = sampleStamp
            }
        }
        processedSamples += Int64(n)
    }

    private func recomputeMetrics() {
        guard intervals.count >= 8 else { return }
        // Median-trimmed average eliminates random room clinks
        let sorted = intervals.sorted()
        let trim = max(sorted.count / 6, 1)
        let core = Array(sorted[trim..<(sorted.count - trim)])
        guard !core.isEmpty else { return }
        let avg = core.reduce(0, +) / Double(core.count)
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

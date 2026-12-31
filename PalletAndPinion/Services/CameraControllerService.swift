import Foundation
import UIKit
import AVFoundation
import MultipeerConnectivity
import Combine

enum BenchDeviceKind: String {
    case ipad
    case iphone

    static var current: BenchDeviceKind {
        UIDevice.current.userInterfaceIdiom == .pad ? .ipad : .iphone
    }

    var peerTarget: BenchDeviceKind {
        self == .ipad ? .iphone : .ipad
    }

    var label: String {
        self == .ipad ? "iPad" : "iPhone"
    }
}

enum BenchCameraRole: String, CaseIterable, Identifiable {
    case controller = "Guide / Monitor"
    case camera = "Overhead Camera"
    var id: String { rawValue }
}

enum BenchCameraConnectionState: Equatable {
    case idle
    case searching
    case connecting(String)
    case connected(String)
    case demo
    case error(String)
}

struct DiscoveredBenchPeer: Identifiable, Equatable {
    let id: String
    let peerID: MCPeerID
    let deviceKind: String
    let role: String

    var displayName: String { peerID.displayName }
}

private struct BenchCameraCommand: Codable {
    enum Kind: String, Codable {
        case snapPhoto
        case toggleTorch
        case setZoom
        case startCameraStream
        case stopCameraStream
        case syncCaliber
    }
    let kind: Kind
    let value: Float?
    let text: String?
}

/// 100% offline peer-to-peer MultipeerConnectivity pairing strictly between iPad ↔ iPhone
/// (never iPhone ↔ iPhone).
///
/// Key reliability fixes:
/// - Both iPad and iPhone BOTH advertise & browse simultaneously, filtering strictly to the
///   opposite device class (`ipad` ↔ `iphone`), so whichever side taps Search first always finds the other.
/// - Shows a live list of discovered opposite-type devices with explicit Connect (and deterministic
///   single-initiator invite handling to eliminate dual-invite session drops).
/// - Surfaces `didNotStartAdvertisingPeer` / `didNotStartBrowsingForPeers` / permission denials
///   directly in `statusNote` and `state` instead of hanging silently forever.
/// - Reuses one single GPU-backed `CIContext`, recreates `MCSession` cleanly on each `start()`,
///   selects a macro-capable rear lens, and normalizes video frame orientation.
final class CameraControllerService: NSObject, ObservableObject {
    static let serviceType = "watchbench-cam"

    let myDevice: BenchDeviceKind = .current
    @Published var role: BenchCameraRole = BenchDeviceKind.current == .ipad ? .controller : .camera
    @Published var state: BenchCameraConnectionState = .idle
    @Published var discoveredPeers: [DiscoveredBenchPeer] = []
    @Published var latestFrame: UIImage?
    @Published var lastSnapshot: UIImage?
    @Published var torchOn = false
    @Published var zoomFactor: CGFloat = 1.0
    @Published var isCameraStreaming = false
    @Published var syncedCaliberID: String?
    @Published var cameraError: String?
    @Published var statusNote: String = {
        let target = BenchDeviceKind.current.peerTarget.label
        return "Ready to connect to a nearby \(target) on the same Wi-Fi or Bluetooth."
    }()

    private let peerID: MCPeerID = {
        let suffix = String(UUID().uuidString.prefix(4))
        return MCPeerID(displayName: "\(UIDevice.current.name) · \(suffix)")
    }()
    private var session: MCSession?
    private var advertiser: MCNearbyServiceAdvertiser?
    private var browser: MCNearbyServiceBrowser?
    private var activeSessionID = UUID()

    // Camera capture (reuses ONE CIContext — never allocate per frame!)
    private let captureSession = AVCaptureSession()
    private let videoOutput = AVCaptureVideoDataOutput()
    private let captureQueue = DispatchQueue(label: "watchbench.camera.queue")
    private let ciContext = CIContext(options: [.useSoftwareRenderer: false])
    private var videoDevice: AVCaptureDevice?
    private var lastFrameSentAt: TimeInterval = 0
    private var isCameraRunning = false
    private var isConfigured = false

    func startDiscovery(role overrideRole: BenchCameraRole? = nil) {
        stop()
        if let overrideRole { role = overrideRole }
        let sid = UUID()
        activeSessionID = sid
        discoveredPeers = []
        cameraError = nil

        let newSession = MCSession(peer: peerID, securityIdentity: nil, encryptionPreference: .none)
        newSession.delegate = self
        session = newSession

        state = .searching
        statusNote = "Searching for a nearby \(myDevice.peerTarget.label) with WatchBench open..."

        // BOTH devices advertise AND browse so either side can initiate discovery!
        let info: [String: String] = [
            "device": myDevice.rawValue,
            "role": role.rawValue
        ]
        let adv = MCNearbyServiceAdvertiser(peer: peerID, discoveryInfo: info, serviceType: Self.serviceType)
        adv.delegate = self
        adv.startAdvertisingPeer()
        advertiser = adv

        let brw = MCNearbyServiceBrowser(peer: peerID, serviceType: Self.serviceType)
        brw.delegate = self
        brw.startBrowsingForPeers()
        browser = brw

        // Start local rear macro camera immediately when this iPhone is set to Camera role
        if role == .camera && myDevice == .iphone {
            startLocalCapture()
        }
    }

    func connect(to peer: DiscoveredBenchPeer) {
        guard let browser, let session else {
            statusNote = "Restart discovery first."
            return
        }
        guard peer.deviceKind == myDevice.peerTarget.rawValue else {
            statusNote = "Only iPad ↔ iPhone pairing is supported."
            return
        }
        state = .connecting(peer.displayName)
        statusNote = "Connecting to \(peer.displayName)..."
        browser.invitePeer(peer.peerID, to: session, withContext: nil, timeout: 20)
    }

    func startDemoMode() {
        stop()
        role = .controller
        state = .demo
        statusNote = "Demo Preview active — test split resize & alignment overlay without a 2nd device."
    }

    func stop() {
        activeSessionID = UUID()
        advertiser?.stopAdvertisingPeer()
        advertiser = nil
        browser?.stopBrowsingForPeers()
        browser = nil
        session?.disconnect()
        session?.delegate = nil
        session = nil
        discoveredPeers = []
        stopLocalCapture()
        if state != .demo {
            state = .idle
            statusNote = "Stopped. Tap Search for \(myDevice.peerTarget.label) to connect again."
        }
    }

    func requestRemoteCameraStream(_ enable: Bool) {
        if role == .camera {
            if enable { startLocalCapture() } else { stopLocalCapture() }
            return
        }
        send(BenchCameraCommand(kind: enable ? .startCameraStream : .stopCameraStream, value: nil, text: nil))
    }

    func sendSyncCaliber(_ caliberID: String) {
        send(BenchCameraCommand(kind: .syncCaliber, value: nil, text: caliberID))
    }

    func sendSnapPhoto() {
        if state == .demo {
            HapticsManager.shared.doubleClick()
            lastSnapshot = latestFrame
            statusNote = "Demo snapshot captured."
            return
        }
        if let img = latestFrame {
            HapticsManager.shared.doubleClick()
            lastSnapshot = img
            statusNote = "Snapshot saved in memory."
        }
        send(BenchCameraCommand(kind: .snapPhoto, value: nil, text: nil))
    }

    func sendToggleTorch() {
        torchOn.toggle()
        if state == .demo {
            statusNote = torchOn ? "Demo torch ON." : "Demo torch OFF."
            return
        }
        if role == .camera {
            applyTorch(torchOn)
        } else {
            send(BenchCameraCommand(kind: .toggleTorch, value: torchOn ? 1 : 0, text: nil))
        }
    }

    func sendZoom(_ z: CGFloat) {
        zoomFactor = z
        if state == .demo { return }
        if role == .camera {
            applyZoom(z)
        } else {
            send(BenchCameraCommand(kind: .setZoom, value: Float(z), text: nil))
        }
    }

    private func send(_ cmd: BenchCameraCommand) {
        guard let session, !session.connectedPeers.isEmpty,
              let data = try? JSONEncoder().encode(cmd) else { return }
        try? session.send(data, toPeers: session.connectedPeers, with: .reliable)
    }

    // MARK: - Local Camera Capture (iPhone Overhead Macro Camera)
    func startLocalCapture() {
        guard !isCameraRunning else { return }
        #if targetEnvironment(simulator)
        DispatchQueue.main.async {
            self.cameraError = "Simulator has no physical rear camera. Use a real iPhone for overhead video."
            self.statusNote = "No rear camera in Simulator."
        }
        return
        #else
        switch AVCaptureDevice.authorizationStatus(for: .video) {
        case .authorized:
            captureQueue.async { [weak self] in self?.configureAndStartCapture() }
        case .notDetermined:
            AVCaptureDevice.requestAccess(for: .video) { [weak self] granted in
                guard let self else { return }
                if granted {
                    self.captureQueue.async { self.configureAndStartCapture() }
                } else {
                    DispatchQueue.main.async {
                        self.cameraError = "Camera permission denied. Enable Camera for WatchBench in Settings."
                        self.statusNote = "Camera permission needed."
                    }
                }
            }
        default:
            DispatchQueue.main.async {
                self.cameraError = "Camera permission denied. Enable Camera for WatchBench in Settings."
                self.statusNote = "Camera permission needed."
            }
        }
        #endif
    }

    private func bestMacroRearDevice() -> AVCaptureDevice? {
        // Prefer macro-capable triple/dual-wide/ultra-wide camera for close-up watch movements!
        let types: [AVCaptureDevice.DeviceType] = [
            .builtInTripleCamera,
            .builtInDualWideCamera,
            .builtInUltraWideCamera,
            .builtInWideAngleCamera,
        ]
        for t in types {
            if let dev = AVCaptureDevice.default(t, for: .video, position: .back) {
                return dev
            }
        }
        return AVCaptureDevice.default(for: .video)
    }

    private func configureAndStartCapture() {
        if !isConfigured {
            captureSession.beginConfiguration()
            captureSession.sessionPreset = .hd1280x720
            guard let device = bestMacroRearDevice(),
                  let input = try? AVCaptureDeviceInput(device: device),
                  captureSession.canAddInput(input) else {
                captureSession.commitConfiguration()
                DispatchQueue.main.async {
                    self.cameraError = "Could not open rear camera."
                    self.statusNote = "Rear camera unavailable."
                }
                return
            }
            videoDevice = device
            captureSession.addInput(input)

            videoOutput.videoSettings = [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA]
            videoOutput.alwaysDiscardsLateVideoFrames = true
            videoOutput.setSampleBufferDelegate(self, queue: captureQueue)
            if captureSession.canAddOutput(videoOutput) {
                captureSession.addOutput(videoOutput)
            }
            if let conn = videoOutput.connection(with: .video) {
                if #available(iOS 17.0, *) {
                    if conn.isVideoRotationAngleSupported(90) {
                        conn.videoRotationAngle = 90
                    }
                } else if conn.isVideoOrientationSupported {
                    conn.videoOrientation = .portrait
                }
            }
            captureSession.commitConfiguration()
            isConfigured = true
        }

        if !captureSession.isRunning {
            captureSession.startRunning()
        }
        isCameraRunning = true
        DispatchQueue.main.async {
            self.isCameraStreaming = true
            self.cameraError = nil
        }
    }

    func stopLocalCapture() {
        guard isCameraRunning else { return }
        captureQueue.async { [weak self] in
            guard let self else { return }
            if self.captureSession.isRunning {
                self.captureSession.stopRunning()
            }
            self.isCameraRunning = false
            DispatchQueue.main.async {
                self.isCameraStreaming = false
            }
        }
    }

    private func applyTorch(_ on: Bool) {
        guard let dev = videoDevice, dev.hasTorch else { return }
        try? dev.lockForConfiguration()
        dev.torchMode = on ? .on : .off
        dev.unlockForConfiguration()
    }

    private func applyZoom(_ factor: CGFloat) {
        guard let dev = videoDevice else { return }
        let clamped = max(1.0, min(factor, min(dev.activeFormat.videoMaxZoomFactor, 5.0)))
        try? dev.lockForConfiguration()
        dev.videoZoomFactor = clamped
        dev.unlockForConfiguration()
    }

    deinit {
        stop()
    }
}

extension CameraControllerService: MCSessionDelegate {
    func session(_ session: MCSession, peer peerID: MCPeerID, didChange state: MCSessionState) {
        guard session === self.session else { return }
        DispatchQueue.main.async {
            switch state {
            case .connected:
                self.state = .connected(peerID.displayName)
                self.statusNote = "Connected to \(peerID.displayName)"
                HapticsManager.shared.doubleClick()
                // When iPad connects to iPhone, request the iPhone to start its rear camera automatically!
                if self.myDevice == .ipad {
                    self.requestRemoteCameraStream(true)
                }
            case .connecting:
                self.state = .connecting(peerID.displayName)
                self.statusNote = "Connecting to \(peerID.displayName)..."
            case .notConnected:
                if self.state != .demo {
                    self.state = .searching
                    self.statusNote = "Disconnected — searching for \(self.myDevice.peerTarget.label)..."
                }
            @unknown default:
                break
            }
        }
    }

    func session(_ session: MCSession, didReceive data: Data, fromPeer peerID: MCPeerID) {
        guard session === self.session else { return }
        if let cmd = try? JSONDecoder().decode(BenchCameraCommand.self, from: data) {
            DispatchQueue.main.async {
                switch cmd.kind {
                case .snapPhoto:
                    HapticsManager.shared.doubleClick()
                    if let img = self.latestFrame { self.lastSnapshot = img }
                case .toggleTorch:
                    let on = (cmd.value ?? 0) > 0.5
                    self.torchOn = on
                    self.applyTorch(on)
                case .setZoom:
                    let z = CGFloat(cmd.value ?? 1.0)
                    self.zoomFactor = z
                    self.applyZoom(z)
                case .startCameraStream:
                    if self.myDevice == .iphone {
                        self.role = .camera
                        self.startLocalCapture()
                    }
                case .stopCameraStream:
                    self.stopLocalCapture()
                case .syncCaliber:
                    if let cid = cmd.text, !cid.isEmpty {
                        self.syncedCaliberID = cid
                    }
                }
            }
            return
        }
        if let image = UIImage(data: data) {
            DispatchQueue.main.async {
                self.latestFrame = image
            }
        }
    }

    func session(_ session: MCSession, didReceive stream: InputStream, withName streamName: String, fromPeer peerID: MCPeerID) {}
    func session(_ session: MCSession, didStartReceivingResourceWithName resourceName: String, fromPeer peerID: MCPeerID, with progress: Progress) {}
    func session(_ session: MCSession, didFinishReceivingResourceWithName resourceName: String, fromPeer peerID: MCPeerID, at localURL: URL?, withError error: Error?) {}
}

extension CameraControllerService: MCNearbyServiceAdvertiserDelegate {
    func advertiser(_ advertiser: MCNearbyServiceAdvertiser, didReceiveInvitationFromPeer peerID: MCPeerID, withContext context: Data?, invitationHandler: @escaping (Bool, MCSession?) -> Void) {
        guard let session = self.session else {
            invitationHandler(false, nil)
            return
        }
        // Only accept if not already connected to avoid dual-invite race drops
        invitationHandler(session.connectedPeers.isEmpty, session)
    }

    func advertiser(_ advertiser: MCNearbyServiceAdvertiser, didNotStartAdvertisingPeer error: Error) {
        DispatchQueue.main.async {
            self.state = .error("Local Network error")
            self.statusNote = "Could not advertise on Local Network: \(error.localizedDescription). Check iOS Settings → Privacy → Local Network → WatchBench."
        }
    }
}

extension CameraControllerService: MCNearbyServiceBrowserDelegate {
    func browser(_ browser: MCNearbyServiceBrowser, foundPeer peerID: MCPeerID, withDiscoveryInfo info: [String: String]?) {
        let devKind = (info?["device"] ?? "").lowercased()
        // STRICT RULE: iPad ↔ iPhone ONLY (never show or connect iPhone ↔ iPhone or iPad ↔ iPad!)
        guard devKind == myDevice.peerTarget.rawValue else { return }
        let peerRole = info?["role"] ?? "companion"
        let item = DiscoveredBenchPeer(id: peerID.displayName, peerID: peerID, deviceKind: devKind, role: peerRole)
        DispatchQueue.main.async {
            if !self.discoveredPeers.contains(where: { $0.id == item.id }) {
                self.discoveredPeers.append(item)
            }
            self.statusNote = "Found \(self.discoveredPeers.count) \(self.myDevice.peerTarget.label)\(self.discoveredPeers.count == 1 ? "" : "s") — tap to connect!"
        }
    }

    func browser(_ browser: MCNearbyServiceBrowser, lostPeer peerID: MCPeerID) {
        DispatchQueue.main.async {
            self.discoveredPeers.removeAll { $0.id == peerID.displayName }
        }
    }

    func browser(_ browser: MCNearbyServiceBrowser, didNotStartBrowsingForPeers error: Error) {
        DispatchQueue.main.async {
            self.state = .error("Search error")
            self.statusNote = "Could not search Local Network: \(error.localizedDescription). Check iOS Settings → Privacy → Local Network → WatchBench."
        }
    }
}

extension CameraControllerService: AVCaptureVideoDataOutputSampleBufferDelegate {
    func captureOutput(_ output: AVCaptureOutput, didOutput sampleBuffer: CMSampleBuffer, from connection: AVCaptureConnection) {
        let now = Date().timeIntervalSince1970
        guard now - lastFrameSentAt >= 0.09 else { return } // ~11 fps smooth & cool
        lastFrameSentAt = now

        guard let pb = CMSampleBufferGetImageBuffer(sampleBuffer) else { return }
        let ci = CIImage(cvPixelBuffer: pb)
        guard let cg = ciContext.createCGImage(ci, from: ci.extent) else { return }
        let ui = UIImage(cgImage: cg)

        DispatchQueue.main.async {
            self.latestFrame = ui
        }
        if let session, !session.connectedPeers.isEmpty,
           let jpg = ui.jpegData(compressionQuality: 0.48) {
            try? session.send(jpg, toPeers: session.connectedPeers, with: .unreliable)
        }
    }
}

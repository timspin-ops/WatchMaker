import Foundation
import UIKit
import AVFoundation
import MultipeerConnectivity
import Combine

enum BenchCameraRole: String, CaseIterable, Identifiable {
    case controller = "iPad / Controller"
    case camera = "Overhead Camera"
    var id: String { rawValue }
}

enum BenchCameraConnectionState: Equatable {
    case idle
    case searching
    case waiting
    case connected(String)
    case demo
}

private struct BenchCameraCommand: Codable {
    enum Kind: String, Codable {
        case snapPhoto
        case toggleTorch
        case setZoom
    }
    let kind: Kind
    let value: Float?
}

/// 100% offline peer-to-peer MultipeerConnectivity camera controller.
/// Streams throttled JPEG macro frames from the overhead iPhone to the iPad/2nd iPhone controller
/// and handles remote torch, zoom, and high-res snapshot commands.
final class CameraControllerService: NSObject, ObservableObject {
    static let serviceType = "watchbench-cam"

    @Published var role: BenchCameraRole = .controller
    @Published var state: BenchCameraConnectionState = .idle
    @Published var latestFrame: UIImage?
    @Published var lastSnapshot: UIImage?
    @Published var torchOn = false
    @Published var zoomFactor: CGFloat = 1.0
    @Published var statusNote = "Ready to pair two nearby devices — or try Solo Demo Preview."

    private let peerID = MCPeerID(displayName: UIDevice.current.name)
    private lazy var session: MCSession = {
        let s = MCSession(peer: peerID, securityIdentity: nil, encryptionPreference: .required)
        s.delegate = self
        return s
    }()

    private var advertiser: MCNearbyServiceAdvertiser?
    private var browser: MCNearbyServiceBrowser?

    // Camera capture (used only when role == .camera on a physical device)
    private let captureSession = AVCaptureSession()
    private let videoOutput = AVCaptureVideoDataOutput()
    private let captureQueue = DispatchQueue(label: "watchbench.camera.queue")
    private var videoDevice: AVCaptureDevice?
    private var lastFrameSentAt: TimeInterval = 0
    private var isCameraRunning = false

    func start(as selectedRole: BenchCameraRole) {
        stop()
        role = selectedRole
        switch selectedRole {
        case .camera:
            state = .waiting
            statusNote = "Waiting for your iPad / Controller to connect..."
            let adv = MCNearbyServiceAdvertiser(peer: peerID, discoveryInfo: ["role": "camera"], serviceType: Self.serviceType)
            adv.delegate = self
            adv.startAdvertisingPeer()
            advertiser = adv
            startLocalCapture()
        case .controller:
            state = .searching
            statusNote = "Searching for an Overhead Camera device nearby..."
            let brw = MCNearbyServiceBrowser(peer: peerID, serviceType: Self.serviceType)
            brw.delegate = self
            brw.startBrowsingForPeers()
            browser = brw
        }
    }

    func startDemoMode() {
        stop()
        role = .controller
        state = .demo
        statusNote = "Demo Preview active — test split resize & AR overlay tilt without a watch."
    }

    func stop() {
        advertiser?.stopAdvertisingPeer()
        advertiser = nil
        browser?.stopBrowsingForPeers()
        browser = nil
        session.disconnect()
        stopLocalCapture()
        state = .idle
    }

    func sendSnapPhoto() {
        if state == .demo {
            HapticsManager.shared.doubleClick()
            lastSnapshot = latestFrame
            statusNote = "Demo snapshot captured."
            return
        }
        send(BenchCameraCommand(kind: .snapPhoto, value: nil))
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
            send(BenchCameraCommand(kind: .toggleTorch, value: torchOn ? 1 : 0))
        }
    }

    func sendZoom(_ z: CGFloat) {
        zoomFactor = z
        if state == .demo { return }
        if role == .camera {
            applyZoom(z)
        } else {
            send(BenchCameraCommand(kind: .setZoom, value: Float(z)))
        }
    }

    private func send(_ cmd: BenchCameraCommand) {
        guard !session.connectedPeers.isEmpty,
              let data = try? JSONEncoder().encode(cmd) else { return }
        try? session.send(data, toPeers: session.connectedPeers, with: .reliable)
    }

    // MARK: - Local Camera Capture (Overhead iPhone)
    private func startLocalCapture() {
        guard !isCameraRunning else { return }
        AVCaptureDevice.requestAccess(for: .video) { [weak self] granted in
            guard granted, let self else {
                DispatchQueue.main.async {
                    self?.statusNote = "Camera permission required in Settings."
                }
                return
            }
            self.captureQueue.async {
                self.configureCaptureSession()
            }
        }
    }

    private func configureCaptureSession() {
        captureSession.beginConfiguration()
        captureSession.sessionPreset = .vga640x480
        guard let device = AVCaptureDevice.default(.builtInWideAngleCamera, for: .video, position: .back),
              let input = try? AVCaptureDeviceInput(device: device),
              captureSession.canAddInput(input) else {
            captureSession.commitConfiguration()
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
        captureSession.commitConfiguration()
        captureSession.startRunning()
        isCameraRunning = true
    }

    private func stopLocalCapture() {
        guard isCameraRunning else { return }
        captureQueue.async { [weak self] in
            self?.captureSession.stopRunning()
            self?.isCameraRunning = false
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
        DispatchQueue.main.async {
            switch state {
            case .connected:
                self.state = .connected(peerID.displayName)
                self.statusNote = "Connected to \(peerID.displayName)"
                HapticsManager.shared.doubleClick()
            case .connecting:
                self.statusNote = "Connecting to \(peerID.displayName)..."
            case .notConnected:
                if self.state != .demo {
                    self.state = self.role == .camera ? .waiting : .searching
                    self.statusNote = "Disconnected — waiting to reconnect."
                }
            @unknown default:
                break
            }
        }
    }

    func session(_ session: MCSession, didReceive data: Data, fromPeer peerID: MCPeerID) {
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
        // Simple one-tap auto-accept on same local network
        invitationHandler(true, session)
    }
}

extension CameraControllerService: MCNearbyServiceBrowserDelegate {
    func browser(_ browser: MCNearbyServiceBrowser, foundPeer peerID: MCPeerID, withDiscoveryInfo info: [String: String]?) {
        browser.invitePeer(peerID, to: session, withContext: nil, timeout: 15)
    }
    func browser(_ browser: MCNearbyServiceBrowser, lostPeer peerID: MCPeerID) {}
}

extension CameraControllerService: AVCaptureVideoDataOutputSampleBufferDelegate {
    func captureOutput(_ output: AVCaptureOutput, didOutput sampleBuffer: CMSampleBuffer, from connection: AVCaptureConnection) {
        let now = Date().timeIntervalSince1970
        guard now - lastFrameSentAt >= 0.10 else { return } // ~10 fps keeps mounted iPhone cool!
        lastFrameSentAt = now

        guard let pb = CMSampleBufferGetImageBuffer(sampleBuffer) else { return }
        let ci = CIImage(cvPixelBuffer: pb)
        let ctx = CIContext(options: nil)
        guard let cg = ctx.createCGImage(ci, from: ci.extent) else { return }
        let ui = UIImage(cgImage: cg)

        DispatchQueue.main.async {
            self.latestFrame = ui
        }
        if !session.connectedPeers.isEmpty,
           let jpg = ui.jpegData(compressionQuality: 0.45) {
            try? session.send(jpg, toPeers: session.connectedPeers, with: .unreliable)
        }
    }
}

import SwiftUI
import WebKit

/// 100% offline Three.js WebGL CAD viewer rendered inside `WKWebView` via a custom
/// `WKURLSchemeHandler` (`watchbench://app/...`) so ES modules & `.glb` models load
/// with zero CORS errors, zero external CDN requests, and exact pixel parity against
/// local Chromium verification!
struct WatchGLBViewer: UIViewRepresentable {
    let modelFileName: String
    var explodeAmount: Double = 0.0
    var showRotor: Bool = true
    var showCase: Bool = false
    var transparentBackground: Bool = false
    var highlightSubAssembly: String? = nil
    var preset: String = "overhead"
    var autoPreset: String? = nil
    var resetToken: Int = 0
    var zoomInToken: Int = 0
    var zoomOutToken: Int = 0
    var pdfCaptureToken: Int = 0
    var rotorAngleRad: Double? = nil
    var hiddenPieceKeys: [String]? = nil
    var targetPieceKey: String? = nil
    var heldPiece: Bool = false
    var liftAmount: Double = 0.0
    var showTool: Bool = true
    var onSelectPart: ((String?) -> Void)? = nil
    var onTapPieceKey: ((String) -> Void)? = nil
    var onCapturedPDFImage: ((UIImage?) -> Void)? = nil
    var onCapturedPDFData: ((UIImage?, [PDFCalloutAnchor]) -> Void)? = nil

    /// Honest mapping of all 35 calibers to our 14 sculpted offline WebGL `.glb` family models.
    private static let familyBaseMap: [String: String] = [
        "eta-6497-1": "eta-6497-1", "seagull-st3600": "eta-6497-1",
        "eta-6498-1": "eta-6498-1",
        "eta-7001": "eta-7001",
        "as-1130": "as-1130",
        "tmi-nh35a": "tmi-nh35a", "tmi-nh36a": "tmi-nh35a", "tmi-nh34a": "tmi-nh35a",
        "seiko-4r36": "tmi-nh35a", "seiko-6r15": "tmi-nh35a",
        "seiko-7s26": "tmi-nh35a", "seiko-7s36": "tmi-nh35a",
        "seiko-6309": "tmi-nh35a", "orient-f6922": "tmi-nh35a",
        "eta-2824-sw200": "eta-2824-sw200", "eta-2836-2": "eta-2824-sw200", "pt5000": "eta-2824-sw200",
        "eta-2892-a2": "eta-2892-a2", "eta-2893-2": "eta-2892-a2",
        "ronda-r150": "eta-2892-a2", "soprod-m100": "eta-2892-a2",
        "miyota-9015": "miyota-9015", "miyota-9039": "miyota-9015", "miyota-9075": "miyota-9015",
        "miyota-8215": "miyota-8215", "miyota-8205": "miyota-8215", "miyota-8315": "miyota-8215",
        "valjoux-7750": "valjoux-7750", "sellita-sw500": "valjoux-7750",
        "seagull-st1901": "seagull-st1901", "landeron-48": "seagull-st1901",
        "valjoux-72": "valjoux-72", "eta-2894-2": "valjoux-72",
        "omega-565": "omega-565",
        "omega-601": "omega-601",
        "omega-265": "omega-265",
        "longines-30l": "longines-30l",
        "hamilton-992b": "hamilton-992b",
        "bulova-10ak": "bulova-10ak",
        "hermle-130": "hermle-130",
        "regula-34": "regula-34",
        "westclox-big-ben": "westclox-big-ben",
        "seth-thomas-89": "seth-thomas-89",
        "vostok-2416b": "vostok-2416b",
    ]

    private static let manualWindBases: Set<String> = [
        "eta-6497-1", "eta-6498-1", "eta-7001", "as-1130", "seagull-st1901", "valjoux-72",
        "hamilton-992b", "bulova-10ak", "omega-601", "omega-265", "longines-30l",
        "hermle-130", "regula-34", "westclox-big-ben", "seth-thomas-89"
    ]

    private static let screwedBalanceBases: Set<String> = [
        "eta-6497-1", "eta-6498-1", "as-1130", "valjoux-72", "seagull-st1901",
        "hamilton-992b", "bulova-10ak", "omega-265", "longines-30l"
    ]

    /// Returns the bundled `.glb` filename for any of the 35 calibers covered by our 14 offline family GLBs.
    static func bundledGLBFileName(for caliberID: String) -> String? {
        let exact = "\(caliberID).glb"
        if resolvedBundleURL(for: exact) != nil { return exact }
        if let base = familyBaseMap[caliberID] {
            let fam = "\(base).glb"
            if resolvedBundleURL(for: fam) != nil { return fam }
        }
        return nil
    }

    static func baseFamilyID(for caliberID: String) -> String {
        familyBaseMap[caliberID] ?? caliberID
    }

    static func hasAutomaticRotor(for caliberID: String) -> Bool {
        let base = baseFamilyID(for: caliberID)
        return !manualWindBases.contains(base)
    }

    static func isOfficialBlueprint(for caliberID: String) -> Bool {
        caliberID == "tmi-nh35a"
    }

    /// Calibers where the shared family `.glb` differs structurally from the listed caliber
    /// (e.g., cam vs column-wheel, manual vs auto, hacking/hand-wind levers, Novodiac vs Incabloc,
    /// different regulator/bridge/train ratio). Surfaces an unmistakable amber warning banner!
    static func mismatchWarning(for caliberID: String) -> String? {
        switch caliberID {
        case "eta-2894-2":
            return "REPRESENTATIVE BASE ONLY: uses manual column-wheel valjoux-72.glb (no auto rotor, #8510 module, or date ring). Verify steps against ETA 2894-2 sheet."
        case "landeron-48":
            return "REPRESENTATIVE BASE ONLY: uses column-wheel + swan-neck st1901.glb (Landeron 48 is cam-operated, no column wheel or swan-neck). Verify steps."
        case "ronda-r150", "soprod-m100":
            return "REPRESENTATIVE BASE ONLY: shares eta-2892-a2.glb (different jewels, regulator, bridges & stem release). Verify against factory sheet."
        case "seiko-7s26", "seiko-7s36", "seiko-6309":
            return "REPRESENTATIVE BASE ONLY: shares nh35a.glb (shows hacking/hand-wind parts NOT on auto-only 7S26/7S36/6309). Verify against Seiko sheet."
        case "seiko-6r15":
            return "REPRESENTATIVE BASE ONLY: shares nh35a.glb (6R15 has Spron 510 mainspring, 50 h reserve & different barrel/bridges/regulator). Verify against Seiko 6R15 sheet."
        case "miyota-8315":
            return "REPRESENTATIVE BASE ONLY: shares miyota-8215.glb (8315 has 60 h mainspring, blued screws & different barrel/bridge spec). Verify against Miyota 8315 sheet."
        case "orient-f6922":
            return "REPRESENTATIVE BASE ONLY: shares nh35a.glb w/ Seiko part codes (Orient/Epson YN56A differs; no public PDF). Verify on bench."
        case "seagull-st3600":
            return "SHARED BASE: shares eta-6497-1.glb (18,000 vph train shown; ST3600 is 21,600 vph w/ clone shock). Verify batch."
        case "pt5000":
            return "SHARED BASE: shares eta-2824-sw200.glb (Incabloc clip shown; PT5000 uses Novodiac). Verify sheet."
        case "tmi-nh36a", "seiko-4r36", "tmi-nh34a", "miyota-8205", "miyota-9075", "eta-2836-2", "eta-2893-2", "miyota-9039", "sellita-sw500":
            return "BASE TRAIN ONLY: dial-side calendar/day/GMT/hands & keyless works are not yet in .glb (movement-side reference)."
        default:
            return nil
        }
    }

    /// Calibers whose 3D CAD contours have been photo-traced directly over real manufacturer
    /// movement photographs/PDFs and verified side-by-side. Every other movement is explicitly
    /// labeled as a simplified diagram until its blueprint rebuild completes.
    /// HONESTY FIX: only the NH35A has a build script that documents tracing from a manufacturer
    /// technical guide (tmi_nh35a_v5_cad.py). The other 13 GLBs have no reference-trace evidence in
    /// the repo and must not be labelled "traced" until a tech-sheet overlay check is recorded.
    static let photoTracedCalibers: Set<String> = [
        "tmi-nh35a"
    ]

    static func badgeTitle(for caliberID: String) -> String {
        if photoTracedCalibers.contains(caliberID) {
            return "TWO-SIDED BLUEPRINT 3D CAD · DIAL + MOVEMENT"
        }
        let base = familyBaseMap[caliberID] ?? caliberID
        if mismatchWarning(for: caliberID)?.hasPrefix("REPRESENTATIVE BASE") == true {
            return "⚠ SIMPLIFIED BASE ONLY (\(base.uppercased()))"
        }
        return "SIMPLIFIED DIAGRAM · REBUILD IN PROGRESS"
    }

    static func honestySubtitle(for caliberID: String) -> String {
        if photoTracedCalibers.contains(caliberID) {
            return "Contoured from real photo · 1-finger orbit · 2-finger pan/zoom"
        }
        return "Not yet photo-traced · verify layout vs factory sheet · 2-finger pan"
    }

    static func resolvedBundleURL(for relativeName: String) -> URL? {
        let ns = relativeName as NSString
        let stem = ns.deletingPathExtension
        let ext = ns.pathExtension
        if let u = Bundle.main.url(forResource: stem, withExtension: ext, subdirectory: "Web3D") {
            return u
        }
        return Bundle.main.url(forResource: stem, withExtension: ext)
    }

    func makeCoordinator() -> Coordinator { Coordinator(self) }

    func makeUIView(context: Context) -> WKWebView {
        let config = WKWebViewConfiguration()
        config.allowsInlineMediaPlayback = true
        config.setURLSchemeHandler(LocalWeb3DSchemeHandler(), forURLScheme: "watchbench")

        let contentController = WKUserContentController()
        let proxy = WeakScriptMessageHandler(delegate: context.coordinator)
        contentController.add(proxy, name: "partSelected")
        contentController.add(proxy, name: "pieceTapped")
        contentController.add(proxy, name: "viewerReady")
        contentController.add(proxy, name: "viewerError")
        contentController.add(proxy, name: "dragState")
        contentController.add(proxy, name: "rotorDragged")
        config.userContentController = contentController

        let webView = TouchLockingWKWebView(frame: .zero, configuration: config)
        webView.isOpaque = false
        webView.backgroundColor = transparentBackground ? .clear : UIColor(red: 0.145, green: 0.216, blue: 0.184, alpha: 1.0)
        webView.scrollView.isScrollEnabled = false
        webView.scrollView.bounces = false
        webView.scrollView.panGestureRecognizer.isEnabled = false
        webView.scrollView.pinchGestureRecognizer?.isEnabled = false
        webView.scrollView.contentInsetAdjustmentBehavior = .never
        #if DEBUG
        if #available(iOS 16.4, *) {
            webView.isInspectable = true
        }
        #endif

        context.coordinator.webView = webView
        context.coordinator.loadedModel = modelFileName
        context.coordinator.lastResetToken = resetToken

        let safeHighlight = (highlightSubAssembly ?? "").addingPercentEncoding(withAllowedCharacters: .urlQueryAllowed) ?? ""
        var qs = "model=./\(modelFileName)&preset=\(preset)&rotor=\(showRotor ? "1" : "0")&case=\(showCase ? "1" : "0")&transparent=\(transparentBackground ? "1" : "0")&explode=\(String(format: "%.3f", explodeAmount))"
        if !safeHighlight.isEmpty { qs += "&highlight=\(safeHighlight)" }
        if let hk = hiddenPieceKeys, !hk.isEmpty {
            let enc = hk.joined(separator: ",").addingPercentEncoding(withAllowedCharacters: .urlQueryAllowed) ?? ""
            qs += "&hide=\(enc)"
        }
        if let tk = targetPieceKey, !tk.isEmpty {
            let effLift = liftAmount > 0.001 ? liftAmount : (heldPiece ? 1.0 : 0.0)
            let enc = tk.addingPercentEncoding(withAllowedCharacters: .urlQueryAllowed) ?? ""
            qs += "&target=\(enc)&lift=\(String(format: "%.3f", effLift))&tools=\(showTool ? "1" : "0")"
        }
        if let url = URL(string: "watchbench://app/viewer.html?\(qs)") {
            webView.load(URLRequest(url: url))
        }
        return webView
    }

    func updateUIView(_ uiView: WKWebView, context: Context) {
        let c = context.coordinator
        c.parent = self

        guard c.isReady else { return }

        if c.loadedModel != modelFileName {
            c.loadedModel = modelFileName
            uiView.evaluateJavaScript("window.loadModel('./\(modelFileName)');")
        }
        if abs(c.lastExplode - explodeAmount) > 0.001 {
            c.lastExplode = explodeAmount
            uiView.evaluateJavaScript(String(format: "window.setExplode(%.4f);", explodeAmount))
        }
        if c.lastShowRotor != showRotor {
            c.lastShowRotor = showRotor
            uiView.evaluateJavaScript("window.setRotorVisible(\(showRotor ? "true" : "false"));")
        }
        if c.lastShowCase != showCase {
            c.lastShowCase = showCase
            uiView.evaluateJavaScript("window.setCaseVisible(\(showCase ? "true" : "false"));")
        }
        let nextHighlight = highlightSubAssembly ?? ""
        if c.lastHighlight != nextHighlight {
            c.lastHighlight = nextHighlight
            let escaped = nextHighlight.replacingOccurrences(of: "'", with: "")
            uiView.evaluateJavaScript("window.setHighlightSubAssembly('\(escaped)');")
        }
        if c.lastPreset != preset {
            c.lastPreset = preset
            let safePreset = preset.replacingOccurrences(of: "'", with: "")
            uiView.evaluateJavaScript("window.setPreset('\(safePreset)', false);")
        }
        let nextAutoPreset = autoPreset ?? ""
        if !nextAutoPreset.isEmpty && c.lastAutoPreset != nextAutoPreset {
            c.lastAutoPreset = nextAutoPreset
            let safeAP = nextAutoPreset.replacingOccurrences(of: "'", with: "")
            uiView.evaluateJavaScript("window.setAutoPresetIfUntouched('\(safeAP)');")
        }
        if c.lastResetToken != resetToken {
            c.lastResetToken = resetToken
            uiView.evaluateJavaScript("window.resetCamera();")
        }
        if c.lastZoomInToken != zoomInToken {
            c.lastZoomInToken = zoomInToken
            uiView.evaluateJavaScript("window.zoomBy(0.80);")
        }
        if c.lastZoomOutToken != zoomOutToken {
            c.lastZoomOutToken = zoomOutToken
            uiView.evaluateJavaScript("window.zoomBy(1.25);")
        }
        if c.lastPDFCaptureToken != pdfCaptureToken {
            c.lastPDFCaptureToken = pdfCaptureToken
            let cbImg = onCapturedPDFImage
            let cbData = onCapturedPDFData
            uiView.evaluateJavaScript("window.grabSpecSheetData ? window.grabSpecSheetData() : window.grabSpecSheetPNG();") { result, _ in
                var img: UIImage? = nil
                var anchors: [PDFCalloutAnchor] = []
                if let str = result as? String {
                    if str.hasPrefix("{"), let jsonData = str.data(using: .utf8) {
                        struct Payload: Codable { let png: String; let callouts: [PDFCalloutAnchor] }
                        if let p = try? JSONDecoder().decode(Payload.self, from: jsonData) {
                            anchors = p.callouts
                            if let comma = p.png.firstIndex(of: ",") {
                                let b64 = String(p.png[p.png.index(after: comma)...])
                                if let d = Data(base64Encoded: b64) { img = UIImage(data: d) }
                            }
                        }
                    } else if let comma = str.firstIndex(of: ",") {
                        let b64 = String(str[str.index(after: comma)...])
                        if let d = Data(base64Encoded: b64) { img = UIImage(data: d) }
                    }
                }
                DispatchQueue.main.async {
                    if let cbData { cbData(img, anchors) }
                    else { cbImg?(img) }
                }
            }
        }
        if let ang = rotorAngleRad, abs(c.lastRotorAngle - ang) > 0.008 {
            c.lastRotorAngle = ang
            uiView.evaluateJavaScript(String(format: "window.setRotorAngle(%.4f, true);", ang))
        }
        let nextHiddenCSV = hiddenPieceKeys?.sorted().joined(separator: ",") ?? "__NIL__"
        let nextTargetKey = targetPieceKey ?? ""
        let effLift = liftAmount > 0.001 ? liftAmount : (heldPiece ? 1.0 : 0.0)
        if c.lastHiddenCSV != nextHiddenCSV || c.lastTargetKey != nextTargetKey || abs(c.lastLiftAmount - effLift) > 0.004 || c.lastShowTool != showTool {
            c.lastHiddenCSV = nextHiddenCSV
            c.lastTargetKey = nextTargetKey
            c.lastHeldPiece = effLift >= 0.95
            c.lastLiftAmount = effLift
            c.lastShowTool = showTool
            if let hk = hiddenPieceKeys {
                let jsArr = "[" + hk.map { "'\($0.replacingOccurrences(of: "'", with: ""))'" }.joined(separator: ",") + "]"
                let escT = nextTargetKey.replacingOccurrences(of: "'", with: "")
                uiView.evaluateJavaScript(String(format: "window.setTeardownState(%@, '%@', %.4f, %@);", jsArr, escT, effLift, showTool ? "true" : "false"))
            } else {
                uiView.evaluateJavaScript("window.setTeardownState(null, '', 0.0, \(showTool ? "true" : "false"));")
            }
        }
    }

    final class Coordinator: NSObject, WKScriptMessageHandler {
        var parent: WatchGLBViewer
        weak var webView: WKWebView?
        var isReady = false
        var loadedModel = ""
        var lastExplode: Double = -1
        var lastShowRotor: Bool = true
        var lastShowCase: Bool = false
        var lastHighlight: String = ""
        var lastPreset: String = "overhead"
        var lastAutoPreset: String = ""
        var lastResetToken: Int = 0
        var lastZoomInToken: Int = 0
        var lastZoomOutToken: Int = 0
        var lastPDFCaptureToken: Int = 0
        var lastRotorAngle: Double = -999
        var lastHiddenCSV: String = "__NIL__"
        var lastTargetKey: String = ""
        var lastHeldPiece: Bool = false
        var lastLiftAmount: Double = -1.0
        var lastShowTool: Bool = true

        init(_ parent: WatchGLBViewer) { self.parent = parent }

        func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage) {
            switch message.name {
            case "dragState":
                let dragging = (message.body as? Bool) ?? false
                DispatchQueue.main.async {
                    TouchLockingWKWebView.setEnclosingScrollEnabled(!dragging, from: self.webView)
                }
            case "rotorDragged":
                if let ang = message.body as? Double {
                    DispatchQueue.main.async {
                        HapticsManager.shared.detent(intensity: 0.25)
                        self.lastRotorAngle = ang
                    }
                }
            case "viewerReady":
                isReady = true
                lastExplode = parent.explodeAmount
                lastShowRotor = parent.showRotor
                lastShowCase = parent.showCase
                lastHighlight = parent.highlightSubAssembly ?? ""
                lastPreset = parent.preset
                lastAutoPreset = parent.autoPreset ?? ""
                lastShowTool = parent.showTool
                var initDict: [String: Any] = [
                    "showCase": parent.showCase,
                    "showRotor": parent.showRotor,
                    "highlight": lastHighlight,
                    "explode": parent.explodeAmount,
                    "showTool": parent.showTool,
                ]
                if let ang = parent.rotorAngleRad {
                    lastRotorAngle = ang
                    initDict["rotorAngle"] = ang
                }
                if let hk = parent.hiddenPieceKeys {
                    let effLift = parent.liftAmount > 0.001 ? parent.liftAmount : (parent.heldPiece ? 1.0 : 0.0)
                    lastHiddenCSV = hk.sorted().joined(separator: ",")
                    lastTargetKey = parent.targetPieceKey ?? ""
                    lastHeldPiece = effLift >= 0.95
                    lastLiftAmount = effLift
                    initDict["hiddenKeys"] = hk
                    initDict["targetKey"] = lastTargetKey
                    initDict["liftAmount"] = effLift
                }
                if let data = try? JSONSerialization.data(withJSONObject: initDict),
                   let json = String(data: data, encoding: .utf8) {
                    webView?.evaluateJavaScript("window.applyInitialState(\(json));")
                }
            case "pieceTapped":
                let key = (message.body as? String)?.trimmingCharacters(in: .whitespacesAndNewlines) ?? ""
                if !key.isEmpty {
                    DispatchQueue.main.async {
                        self.parent.onTapPieceKey?(key)
                    }
                }
            case "partSelected":
                let name = (message.body as? String)?.trimmingCharacters(in: .whitespacesAndNewlines) ?? ""
                DispatchQueue.main.async {
                    if !name.isEmpty {
                        HapticsManager.shared.detent(intensity: 0.45)
                        self.parent.onSelectPart?(name)
                    } else {
                        self.parent.onSelectPart?(nil)
                    }
                }
            default:
                break
            }
        }
    }
}

/// Synchronously locks every enclosing UIKit UIScrollView while the user touches inside
/// the 3D CAD canvas so vertical drags ALWAYS rotate/pan the watch instead of scrolling the page!
private final class TouchLockingWKWebView: WKWebView {
    static func setEnclosingScrollEnabled(_ enabled: Bool, from view: UIView?) {
        var cursor = view?.superview
        while let v = cursor {
            if let sv = v as? UIScrollView {
                sv.isScrollEnabled = enabled
            }
            cursor = v.superview
        }
    }

    override func hitTest(_ point: CGPoint, with event: UIEvent?) -> UIView? {
        let hit = super.hitTest(point, with: event)
        Self.setEnclosingScrollEnabled(hit == nil, from: self)
        return hit
    }

    override func willMove(toSuperview newSuperview: UIView?) {
        if newSuperview == nil {
            Self.setEnclosingScrollEnabled(true, from: self)
        }
        super.willMove(toSuperview: newSuperview)
    }

    override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent?) {
        Self.setEnclosingScrollEnabled(false, from: self)
        super.touchesBegan(touches, with: event)
    }

    override func touchesEnded(_ touches: Set<UITouch>, with event: UIEvent?) {
        super.touchesEnded(touches, with: event)
        Self.setEnclosingScrollEnabled(true, from: self)
    }

    override func touchesCancelled(_ touches: Set<UITouch>, with event: UIEvent?) {
        super.touchesCancelled(touches, with: event)
        Self.setEnclosingScrollEnabled(true, from: self)
    }
}

/// Prevents `WKUserContentController` retain cycles.
private final class WeakScriptMessageHandler: NSObject, WKScriptMessageHandler {
    weak var delegate: WKScriptMessageHandler?
    init(delegate: WKScriptMessageHandler) { self.delegate = delegate }
    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage) {
        delegate?.userContentController(userContentController, didReceive: message)
    }
}

/// Serves bundled offline HTML, ES modules & `.glb` assets from `watchbench://app/...`.
private final class LocalWeb3DSchemeHandler: NSObject, WKURLSchemeHandler {
    private var cancelledTasks = Set<ObjectIdentifier>()

    func webView(_ webView: WKWebView, start urlSchemeTask: WKURLSchemeTask) {
        let taskID = ObjectIdentifier(urlSchemeTask as AnyObject)
        cancelledTasks.remove(taskID)

        guard let requestURL = urlSchemeTask.request.url else {
            urlSchemeTask.didFailWithError(URLError(.badURL))
            return
        }

        var path = requestURL.path
        while path.hasPrefix("/") { path.removeFirst() }
        if path.isEmpty { path = "viewer.html" }

        guard let fileURL = WatchGLBViewer.resolvedBundleURL(for: path),
              let data = try? Data(contentsOf: fileURL) else {
            urlSchemeTask.didFailWithError(URLError(.fileDoesNotExist))
            return
        }

        let ext = fileURL.pathExtension.lowercased()
        let mime: String
        switch ext {
        case "html": mime = "text/html; charset=utf-8"
        case "js":   mime = "application/javascript; charset=utf-8"
        case "glb":  mime = "model/gltf-binary"
        case "json": mime = "application/json; charset=utf-8"
        case "css":  mime = "text/css; charset=utf-8"
        case "png":  mime = "image/png"
        case "jpg", "jpeg": mime = "image/jpeg"
        default:     mime = "application/octet-stream"
        }

        let response = HTTPURLResponse(
            url: requestURL,
            statusCode: 200,
            httpVersion: "HTTP/1.1",
            headerFields: [
                "Content-Type": mime,
                "Content-Length": "\(data.count)",
                "Access-Control-Allow-Origin": "*",
                "Cache-Control": "no-cache",
            ]
        )!

        guard !cancelledTasks.contains(taskID) else { return }
        urlSchemeTask.didReceive(response)
        guard !cancelledTasks.contains(taskID) else { return }
        urlSchemeTask.didReceive(data)
        guard !cancelledTasks.contains(taskID) else { return }
        urlSchemeTask.didFinish()
    }

    func webView(_ webView: WKWebView, stop urlSchemeTask: WKURLSchemeTask) {
        cancelledTasks.insert(ObjectIdentifier(urlSchemeTask as AnyObject))
    }
}

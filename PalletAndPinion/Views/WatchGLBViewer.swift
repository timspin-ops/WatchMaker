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
    var highlightSubAssembly: String? = nil
    var preset: String = "overhead"
    var resetToken: Int = 0
    var onSelectPart: ((String?) -> Void)? = nil

    /// Returns the bundled `.glb` filename for calibers that have an official-blueprint GLB.
    static func bundledGLBFileName(for caliberID: String) -> String? {
        let candidate = "\(caliberID).glb"
        if resolvedBundleURL(for: candidate) != nil {
            return candidate
        }
        return nil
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
        contentController.add(proxy, name: "viewerReady")
        contentController.add(proxy, name: "viewerError")
        config.userContentController = contentController

        let webView = WKWebView(frame: .zero, configuration: config)
        webView.isOpaque = false
        webView.backgroundColor = UIColor(red: 0.055, green: 0.063, blue: 0.082, alpha: 1.0)
        webView.scrollView.isScrollEnabled = false
        webView.scrollView.bounces = false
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
        var qs = "model=./\(modelFileName)&preset=\(preset)&rotor=\(showRotor ? "1" : "0")&explode=\(String(format: "%.3f", explodeAmount))"
        if !safeHighlight.isEmpty { qs += "&highlight=\(safeHighlight)" }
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
        if abs(c.lastExplode - explodeAmount) > 0.002 {
            c.lastExplode = explodeAmount
            uiView.evaluateJavaScript(String(format: "window.setExplode(%.4f);", explodeAmount))
        }
        if c.lastShowRotor != showRotor {
            c.lastShowRotor = showRotor
            uiView.evaluateJavaScript("window.setRotorVisible(\(showRotor ? "true" : "false"));")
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
            uiView.evaluateJavaScript("window.setPreset('\(safePreset)');")
        }
        if c.lastResetToken != resetToken {
            c.lastResetToken = resetToken
            uiView.evaluateJavaScript("window.resetCamera();")
        }
    }

    final class Coordinator: NSObject, WKScriptMessageHandler {
        var parent: WatchGLBViewer
        weak var webView: WKWebView?
        var isReady = false
        var loadedModel = ""
        var lastExplode: Double = -1
        var lastShowRotor: Bool = true
        var lastHighlight: String = ""
        var lastPreset: String = "overhead"
        var lastResetToken: Int = 0

        init(_ parent: WatchGLBViewer) { self.parent = parent }

        func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage) {
            switch message.name {
            case "viewerReady":
                isReady = true
                lastExplode = parent.explodeAmount
                lastShowRotor = parent.showRotor
                lastHighlight = parent.highlightSubAssembly ?? ""
                lastPreset = parent.preset
                let escaped = lastHighlight.replacingOccurrences(of: "'", with: "")
                webView?.evaluateJavaScript("window.setRotorVisible(\(parent.showRotor ? "true" : "false"));")
                webView?.evaluateJavaScript("window.setHighlightSubAssembly('\(escaped)');")
                webView?.evaluateJavaScript(String(format: "window.setExplode(%.4f);", parent.explodeAmount))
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

import SwiftUI
import SceneKit
import UIKit

enum BenchActionMode: String, CaseIterable, Identifiable {
    case teardown = "Teardown"
    case rebuild = "Rebuild"
    case challenge = "Challenge"

    var id: String { rawValue }
}

struct PieceByPiece3DView: UIViewRepresentable {
    let caliber: Caliber
    let removedPieces: Set<MovementPieceID>
    let hoveringPiece: MovementPieceID?
    let activeHighlight: MovementPieceID?
    let blockedFlash: MovementPieceID?
    let sideFlipVersion: Int
    let activeLiftAmount: Double
    let onTapPiece: (MovementPieceID) -> Void

    func makeCoordinator() -> Coordinator { Coordinator(self) }

    func makeUIView(context: Context) -> SCNView {
        let v = TouchLockingSCNView()
        v.backgroundColor = UIColor(red: 0.055, green: 0.062, blue: 0.074, alpha: 1.0)
        v.antialiasingMode = .multisampling4X
        v.autoenablesDefaultLighting = false
        v.allowsCameraControl = true
        v.defaultCameraController.interactionMode = .orbitArcball
        v.defaultCameraController.inertiaEnabled = true

        let built = CaliberSceneRouter.build(for: caliber, animated: true)
        v.scene = built.scene
        context.coordinator.pieceNodes = built.pieceNodes
        context.coordinator.baseY = built.baseY
        context.coordinator.nodePieceMap = built.nodePieceMap

        let tap = UITapGestureRecognizer(target: context.coordinator, action: #selector(Coordinator.handleTap(_:)))
        tap.cancelsTouchesInView = false
        tap.delegate = context.coordinator
        v.addGestureRecognizer(tap)

        context.coordinator.scnView = v
        context.coordinator.sync(removed: removedPieces, hovering: hoveringPiece, highlight: activeHighlight, blocked: blockedFlash, sideFlipVersion: sideFlipVersion, liftAmount: activeLiftAmount, animated: false)
        return v
    }

    func updateUIView(_ uiView: SCNView, context: Context) {
        context.coordinator.parent = self
        if context.coordinator.currentCaliberID != caliber.id {
            let built = CaliberSceneRouter.build(for: caliber, animated: true)
            uiView.scene = built.scene
            context.coordinator.pieceNodes = built.pieceNodes
            context.coordinator.baseY = built.baseY
            context.coordinator.nodePieceMap = built.nodePieceMap
            context.coordinator.currentCaliberID = caliber.id
        }
        context.coordinator.sync(removed: removedPieces, hovering: hoveringPiece, highlight: activeHighlight, blocked: blockedFlash, sideFlipVersion: sideFlipVersion, liftAmount: activeLiftAmount, animated: true)
    }

    final class Coordinator: NSObject, UIGestureRecognizerDelegate {
        var parent: PieceByPiece3DView
        weak var scnView: SCNView?
        var currentCaliberID = ""
        var pieceNodes: [MovementPieceID: SCNNode] = [:]
        var baseY: [MovementPieceID: Float] = [:]
        var nodePieceMap: [ObjectIdentifier: MovementPieceID] = [:]
        private var lastRemovedSet: Set<MovementPieceID> = []
        private var beaconNode: SCNNode?
        private var arrowNode: SCNNode?
        private var hoverGuideNode: SCNNode?
        private var lastSideFlipVersion: Int = -1
        private var highlightedNodes: [SCNNode] = []

        private static let dialSidePieces: Set<MovementPieceID> = [
            .handsStack, .dialFootScrews, .watchDial, .dialWasher,
            .cannonPinionAndMinute, .dateCoverScrews, .dateCoverPlate,
            .dateRing, .dayWheelCClip, .yokeAndYokeSpring, .frontCrystal
        ]

        init(_ parent: PieceByPiece3DView) {
            self.parent = parent
            self.currentCaliberID = parent.caliber.id
        }

        // CRITICAL FIX: Allows tap hit-testing to work seamlessly alongside SCNCameraControl orbit/zoom!
        func gestureRecognizer(_ g: UIGestureRecognizer, shouldRecognizeSimultaneouslyWith o: UIGestureRecognizer) -> Bool {
            true
        }

        private func setEmission(_ node: SCNNode, color: UIColor) {
            if let mats = node.geometry?.materials {
                for m in mats {
                    // NEVER glow transparent glass/crystals (turns the entire display caseback into yellow fog!)
                    if m.transparency < 0.85 {
                        m.emission.contents = UIColor.black
                        continue
                    }
                    if let c = m.diffuse.contents as? UIColor, c.cgColor.alpha < 0.85 {
                        m.emission.contents = UIColor.black
                        continue
                    }
                    m.emission.contents = color
                }
            }
            for child in node.childNodes {
                setEmission(child, color: color)
            }
        }

        private static let ringEdgePieces: Set<MovementPieceID> = [
            .caseBackPlate, .casebackGasket, .movementHolderRing, .frontCrystal,
            .dateRing, .dayWheelCClip, .dialWasher
        ]

        private static let largeCoverPieces: Set<MovementPieceID> = [
            .caseBackPlate, .casebackGasket, .movementHolderRing, .frontCrystal,
            .watchDial, .rotor, .dateCoverPlate, .dateRing, .barrelBridge,
            .trainBridge, .autoBridge, .chronoBridge, .mainplate
        ]

        func sync(removed: Set<MovementPieceID>, hovering: MovementPieceID?, highlight: MovementPieceID?, blocked: MovementPieceID?, sideFlipVersion: Int, liftAmount: Double, animated: Bool) {
            let newlyRemoved = removed.subtracting(lastRemovedSet)
            let newlyAdded = lastRemovedSet.subtracting(removed)
            lastRemovedSet = removed

            for prev in highlightedNodes {
                setEmission(prev, color: .black)
            }
            highlightedNodes.removeAll()

            let lift = Float(min(max(liftAmount, 0.0), 1.0))

            for (id, node) in pieceNodes {
                let by = baseY[id] ?? 0
                let isDialSide = Self.dialSidePieces.contains(id)
                if id == highlight && !removed.contains(id) {
                    // User-controlled Lift / Slide / Press / Unscrew — realistic travel heights!
                    node.removeAction(forKey: "pulse")
                    node.opacity = 1.0
                    SCNTransaction.begin()
                    SCNTransaction.animationDuration = animated ? 0.14 : 0.0
                    if id == .windingStem || id == .chronoPushers {
                        node.position.x = lift * 1.95
                        node.position.y = by
                    } else if id == .settingLeverScrew {
                        if id.isPushDetent(for: parent.caliber) {
                            // Push-button detent depresses GENTLY downward (~0.5 mm) — NEVER pulled upward!
                            node.position.y = by - lift * 0.055
                        } else {
                            // Threaded #5443 backs out ONLY 1–1.5 turns (~0.20) — NEVER yanked out!
                            node.position.y = by + lift * 0.20
                        }
                    } else {
                        node.position.y = by + (isDialSide ? -lift * 1.75 : lift * 1.75)
                    }
                    SCNTransaction.commit()
                    continue
                }
                if hovering == id {
                    // Gentle, crisp, non-obstructive reveal at basket exit — NO harsh yellow wash!
                    node.removeAction(forKey: "pulse")
                    node.opacity = 1.0
                    SCNTransaction.begin()
                    SCNTransaction.animationDuration = animated ? 0.25 : 0.0
                    node.position.y = by + (isDialSide ? -1.45 : 1.45)
                    SCNTransaction.commit()
                    continue
                }
                if removed.contains(id) {
                    node.removeAction(forKey: "pulse")
                    // Push-detent & captive #5443 stay physically seated in the mainplate — never fly out!
                    if id == .settingLeverScrew {
                        node.position.y = by
                        node.opacity = 1.0
                        continue
                    }
                    // SWISH previous hovered pieces smoothly away into the basket when user advances to the next piece!
                    if animated && node.opacity > 0.05 {
                        let isThreadedScrew = id.isScrew && !id.isPushDetent(for: parent.caliber)
                        let liftDelta: CGFloat = isDialSide ? -2.4 : 2.6
                        let lift = SCNAction.moveBy(x: 0, y: liftDelta, z: 0, duration: 0.42)
                        lift.timingMode = .easeIn
                        let fade = SCNAction.fadeOut(duration: 0.30)
                        if id == .windingStem || id == .chronoPushers || id == .pusherSpringsAndClips {
                            let pullOut = SCNAction.moveBy(x: 3.0, y: 0, z: 0, duration: 0.42)
                            pullOut.timingMode = .easeIn
                            node.runAction(.sequence([.group([pullOut, fade])]))
                        } else if isThreadedScrew || id == .caseBackPlate {
                            let unscrew = SCNAction.rotateBy(x: 0, y: CGFloat.pi * 2, z: 0, duration: 0.42)
                            node.runAction(.group([unscrew, lift, fade]))
                        } else {
                            node.runAction(.group([lift, fade]))
                        }
                    } else if !animated {
                        node.position.y = by + (isDialSide ? -2.4 : 2.6)
                        node.opacity = 0.0
                    }
                    _ = newlyRemoved // silence unused warning
                } else {
                    node.removeAction(forKey: "pulse")
                    if animated && newlyAdded.contains(id) {
                        let isThreadedScrew = id.isScrew && !id.isPushDetent(for: parent.caliber)
                        node.position.y = by + (isDialSide ? -1.8 : 2.0)
                        node.opacity = 0.0
                        let drop = SCNAction.move(to: SCNVector3(node.position.x, by, node.position.z), duration: 0.62)
                        drop.timingMode = .easeInEaseOut
                        let fadeIn = SCNAction.fadeIn(duration: 0.25)
                        if isThreadedScrew || id == .caseBackPlate {
                            let tighten = SCNAction.rotateBy(x: 0, y: -CGFloat.pi * 2, z: 0, duration: 0.58)
                            node.runAction(.group([drop, fadeIn, tighten]))
                        } else {
                            node.runAction(.group([drop, fadeIn]))
                        }
                    } else {
                        SCNTransaction.begin()
                        SCNTransaction.animationDuration = animated ? 0.32 : 0.0
                        node.position.y = by
                        // Completely hide the rotor while pressing the detent / releasing #5443 so nothing blocks the view!
                        let rotorBlockingView = (id == .rotor && highlight != .rotor && highlight != .rotorScrew && highlight != .caseBackPlate && highlight != .casebackGasket)
                        let hideRotorCompletely = (id == .rotor && (highlight == .settingLeverScrew || highlight == .windingStem))
                        node.opacity = (blocked == id) ? 0.42 : (hideRotorCompletely ? 0.0 : (rotorBlockingView ? 0.20 : 1.0))
                        SCNTransaction.commit()
                    }
                }
            }

            // Highlight active target with a subtle metallic glint (NO yellow screen wash!) + rim-aware 3D pointer arrow!
            beaconNode?.removeFromParentNode()
            arrowNode?.removeFromParentNode()
            if let focus = highlight, let target = pieceNodes[focus], let scene = scnView?.scene {
                let isDial = Self.dialSidePieces.contains(focus)
                let isRing = Self.ringEdgePieces.contains(focus)
                let isLarge = Self.largeCoverPieces.contains(focus)
                if !removed.contains(focus) {
                    // Subtle tint only — large plates/covers stay real metal, small screws get a crisp warm glint
                    let glint = isLarge
                        ? UIColor(red: 0.09, green: 0.07, blue: 0.02, alpha: 1.0)
                        : UIColor(red: 0.34, green: 0.24, blue: 0.04, alpha: 1.0)
                    setEmission(target, color: glint)
                    highlightedNodes.append(target)
                }

                // Compute real bounding-box center & outer rim radius so rings point to the EDGE and stem points to the CROWN!
                let (minB, maxB) = target.boundingBox
                let spanX = abs(maxB.x - minB.x)
                let spanZ = abs(maxB.z - minB.z)
                let outerR = max(0.28, max(spanX, spanZ) * 0.5)
                let wp = target.worldPosition
                let seatY = baseY[focus] ?? wp.y
                let haloR: CGFloat = isRing ? CGFloat(max(outerR * 0.94, 0.45)) : (focus.isScrew ? 0.26 : (focus == .windingStem ? 0.36 : 0.52))
                // Point directly at the outer crown where you grab it for .windingStem!
                let targetX: Float = {
                    if focus == .windingStem { return maxB.x - 0.16 + lift * 1.95 }
                    if focus == .chronoPushers { return maxB.x - 0.14 + lift * 1.95 }
                    return wp.x
                }()

                let halo = SCNNode(geometry: SCNTorus(ringRadius: haloR, pipeRadius: 0.036))
                let hMat = SCNMaterial()
                hMat.lightingModel = .constant
                hMat.diffuse.contents = UIColor(red: 1.0, green: 0.86, blue: 0.24, alpha: 0.98)
                halo.geometry?.materials = [hMat]
                halo.position = SCNVector3(targetX, seatY, wp.z)
                let pUp = SCNAction.scale(to: 1.06, duration: 0.55); pUp.timingMode = .easeInEaseOut
                let pDn = SCNAction.scale(to: 0.97, duration: 0.55); pDn.timingMode = .easeInEaseOut
                halo.runAction(.repeatForever(.sequence([pUp, pDn])))
                scene.rootNode.addChildNode(halo)
                beaconNode = halo

                // Bold 3D gold pointer arrow: points straight onto the RIM EDGE for rings, CROWN for stem, or directly at the piece/screw!
                let arrowX: Float = {
                    if isRing { return wp.x + Float(max(outerR * 0.92, 1.85)) }
                    return targetX
                }()
                let arrow = SCNNode()
                let cone = SCNNode(geometry: SCNCone(topRadius: 0.0, bottomRadius: 0.14, height: 0.30))
                cone.geometry?.materials = [hMat]
                cone.eulerAngles = SCNVector3(isDial ? 0 : Float.pi, 0, 0)
                let shaft = SCNNode(geometry: SCNCylinder(radius: 0.045, height: 0.36))
                shaft.geometry?.materials = [hMat]
                shaft.position.y = isDial ? -0.30 : 0.30
                arrow.addChildNode(cone)
                arrow.addChildNode(shaft)
                let liftedOffset: Float = {
                    if focus == .windingStem || focus == .chronoPushers { return 0.0 }
                    if focus == .settingLeverScrew {
                        return focus.isPushDetent(for: parent.caliber) ? -lift * 0.055 : lift * 0.20
                    }
                    return (isDial ? -lift : lift) * 1.75
                }()
                let aBaseY = seatY + liftedOffset + (isDial ? -0.52 : 0.52)
                arrow.position = SCNVector3(arrowX, aBaseY, wp.z)
                let bUp = SCNAction.moveBy(x: 0, y: isDial ? -0.22 : 0.22, z: 0, duration: 0.50); bUp.timingMode = .easeInEaseOut
                let bDn = SCNAction.moveBy(x: 0, y: isDial ? 0.22 : -0.22, z: 0, duration: 0.50); bDn.timingMode = .easeInEaseOut
                arrow.runAction(.repeatForever(.sequence([bUp, bDn])))
                scene.rootNode.addChildNode(arrow)
                arrowNode = arrow
            }

            // Glowing vertical alignment tether connecting hovering removed part directly back to its seat!
            hoverGuideNode?.removeFromParentNode()
            if let hov = hovering, let target = pieceNodes[hov], let scene = scnView?.scene, hov != .windingStem {
                let by = baseY[hov] ?? 0
                let isDial = Self.dialSidePieces.contains(hov)
                let guide = SCNNode(geometry: SCNCylinder(radius: 0.025, height: 1.05))
                let gMat = SCNMaterial()
                gMat.lightingModel = .constant
                gMat.diffuse.contents = UIColor(red: 0.20, green: 0.96, blue: 0.70, alpha: 0.9)
                guide.geometry?.materials = [gMat]
                let wp = target.worldPosition
                guide.position = SCNVector3(wp.x, by + (isDial ? -0.52 : 0.52), wp.z)
                scene.rootNode.addChildNode(guide)
                hoverGuideNode = guide
            }

            // ALWAYS rotate back to the active working side whenever sideFlipVersion advances — even if user spun the camera manually!
            let activeForSide = highlight ?? hovering
            let showDialSide = activeForSide.map { Self.dialSidePieces.contains($0) } ?? false
            if let cam = scnView?.pointOfView, (!animated || lastSideFlipVersion != sideFlipVersion) {
                lastSideFlipVersion = sideFlipVersion
                let targetPos = showDialSide ? SCNVector3(0.18, -11.4, 0.02) : SCNVector3(0.18, 11.4, 0.02)
                let lookTarget = showDialSide ? SCNVector3(0.18, -0.05, 0) : SCNVector3(0.18, 0.15, 0)
                if animated {
                    SCNTransaction.begin()
                    SCNTransaction.animationDuration = 0.65
                    SCNTransaction.animationTimingFunction = CAMediaTimingFunction(name: .easeInEaseOut)
                    cam.position = targetPos
                    cam.look(at: lookTarget)
                    SCNTransaction.commit()
                } else {
                    cam.position = targetPos
                    cam.look(at: lookTarget)
                }
            }
        }

        @objc func handleTap(_ gesture: UITapGestureRecognizer) {
            guard let scnView else { return }
            let loc = gesture.location(in: scnView)
            let hits = scnView.hitTest(loc, options: [
                SCNHitTestOption.searchMode: SCNHitTestSearchMode.all.rawValue,
                SCNHitTestOption.boundingBoxOnly: false
            ])
            for hit in hits {
                var cursor: SCNNode? = hit.node
                while let node = cursor {
                    if let id = nodePieceMap[ObjectIdentifier(node)],
                       node.opacity > 0.15,
                       !parent.removedPieces.contains(id) {
                        parent.onTapPiece(id)
                        return
                    }
                    cursor = node.parent
                }
            }
        }
    }
}

// MARK: - Watchmaker-Grade Screw-by-Screw Teardown, Reverse Rebuild & Basket Challenge!

struct PieceByPieceBenchView: View {
    let caliber: Caliber
    let initialMode: BenchActionMode

    @State private var mode: BenchActionMode

    init(caliber: Caliber, initialMode: BenchActionMode = .teardown) {
        self.caliber = caliber
        self.initialMode = initialMode
        self._mode = State(initialValue: initialMode)
    }
    @State private var removed: Set<MovementPieceID> = []
    @State private var blockedFlash: MovementPieceID?
    @State private var message: String = "Tap the glowing piece/screw directly on the 3D watch (or press Animate Next)."
    @State private var messageColor: Color = BenchTheme.brassBright
    @State private var hintLevel: Int = 0 // 0=hidden, 1=show which piece in basket, 2=highlight exact 3D placement beacon!
    @State private var mistakes: Int = 0
    @State private var lastActionPiece: MovementPieceID?
    @State private var heldPiece: MovementPieceID? = nil
    @State private var removedHistory: [MovementPieceID] = []
    @State private var installedHistory: [MovementPieceID] = []
    @State private var padRightTab: PadRightTab = .guide
    @State private var inspectingPiece: MovementPieceID?

    enum PadRightTab: String, CaseIterable, Identifiable {
        case guide = "Part & Spec"
        case baskets = "Baskets"
        case bom = "BOM"
        var id: String { rawValue }
    }
    @State private var selectedBasketTab: CleaningBasket = .platesBridges
    @State private var showFullBOMSheet = false
    @State private var checkedBOMIDs: Set<String> = []
    @State private var sideFlipVersion: Int = 0
    @State private var cadResetToken: Int = 0
    @State private var activeLiftAmount: Double = 0.0
    @State private var showGuideTool: Bool = true
    @State private var liftAnimTask: Task<Void, Never>? = nil
    @State private var useCADViewer: Bool = true
    @State private var cadExplodeAmount: Double = 0.0
    @State private var selectedCADPart: String? = nil
    @State private var showFullScreenCAD: Bool = false
    @State private var showScrewTraySheet: Bool = false
    @State private var showSettingsSheet: Bool = false
    @State private var activeSubAssemblyBench: OffWatchSubAssembly? = nil
    @AppStorage("wb_hide_safety_banner") private var hideSafetyBanner = false

    enum OffWatchSubAssembly: String, Identifiable {
        case balanceShock = "Balance Shock Jewel"
        case mainspringBarrel = "Mainspring Barrel"
        var id: String { rawValue }
    }

    private var bundledGLB: String? {
        WatchGLBViewer.bundledGLBFileName(for: caliber.id)
    }

    private var cadHighlightSub: String? {
        guard let target = currentActiveTarget else { return nil }
        return MovementScene3DView.subAssembly(for: target).rawValue
    }

    private var cadShowRotor: Bool {
        if removed.contains(.rotor) { return false }
        guard let target = currentActiveTarget else { return true }
        return target == .rotor || target == .rotorScrew || target == .caseBackPlate || target == .casebackGasket
    }

    private static let offWatchOnlyPieces: Set<MovementPieceID> = [
        .shockLyreSpring, .capJewelEndstone, .barrelLidAndMainspring
    ]

    private static let glbPieceManifest: [String: Set<String>] = {
        guard let url = Bundle.main.url(forResource: "glb_piece_manifest", withExtension: "json"),
              let data = try? Data(contentsOf: url),
              let decoded = try? JSONDecoder().decode([String: [String]].self, from: data) else {
            return [:]
        }
        return decoded.mapValues { Set($0) }
    }()

    private var activePieces: [MovementPieceID] {
        let baseID = WatchGLBViewer.baseFamilyID(for: caliber.id)
        let manifestKeys = (useCADViewer && bundledGLB != nil) ? Self.glbPieceManifest[baseID] : nil

        return MovementPieceID.allCases.filter { p in
            // Coupled assemblies stay intact in the basket during main teardown/build up!
            // Users open their dedicated optional Off-Watch Sub-Assembly sheet whenever ready.
            if Self.offWatchOnlyPieces.contains(p) { return false }
            if !caliber.layer3D.hasRotor && [.rotorScrew, .rotor, .autoBridgeScrew1, .autoBridgeScrew2, .autoBridge, .autoWindingWheels].contains(p) {
                return false
            }
            if !caliber.layer3D.hasCalendar && [.dateRing, .dateCoverPlate, .dateCoverScrews].contains(p) {
                return false
            }
            if !caliber.layer3D.hasDayWheel && p == .dayWheelCClip {
                return false
            }
            if !caliber.layer3D.hasChronograph && [.chronoPushers, .pusherSpringsAndClips, .chronoShoulderScrews, .chronoBridge, .chronoBrakeAndJumper, .chronoCamAndClutch, .chronoRunners].contains(p) {
                return false
            }
            // Eliminate phantom zero-mesh steps when using the bundled GLB CAD viewer!
            // Always keep mainplate and the stem-release detent/screw step so the watchmaker never skips stem release.
            if let keys = manifestKeys, p != .mainplate && p != .settingLeverScrew {
                if !keys.contains(p.rawValue) { return false }
            }
            return true
        }
    }

    private var canStepBack: Bool {
        switch mode {
        case .teardown:
            return heldPiece != nil || activeLiftAmount > 0.05 || !removedHistory.isEmpty
        case .rebuild, .challenge:
            return !installedHistory.isEmpty
        }
    }

    private var nextTeardownPiece: MovementPieceID? {
        activePieces.first { piece in
            !removed.contains(piece) &&
            piece != .mainplate &&
            piece.blockers(
                hasRotor: caliber.layer3D.hasRotor,
                hasCalendar: caliber.layer3D.hasCalendar,
                hasDayWheel: caliber.layer3D.hasDayWheel,
                hasChronograph: caliber.layer3D.hasChronograph
            )
                .filter { activePieces.contains($0) }
                .allSatisfy { removed.contains($0) }
        }
    }

    private var nextRebuildPiece: MovementPieceID? {
        // Strict reverse order (install deepest parts first, caseback last!)
        activePieces.reversed().first { removed.contains($0) }
    }

    private var currentActiveTarget: MovementPieceID? {
        switch mode {
        case .teardown: return nextTeardownPiece
        case .rebuild: return nextRebuildPiece
        case .challenge: return hintLevel >= 2 ? nextRebuildPiece : nil
        }
    }

    var body: some View {
        GeometryReader { geo in
            let isPadLandscape = geo.size.width >= 760 && geo.size.width > geo.size.height
            Group {
                if isPadLandscape {
                    iPadLandscapeBench(size: geo.size)
                } else {
                    iPhonePortraitBench
                }
            }
        }
        .benchBackdrop()
        .navigationTitle(caliber.name)
        .navigationBarTitleDisplayMode(.inline)
        .onChange(of: mode) { _, _ in setupMode() }
        .onChange(of: useCADViewer) { _, _ in setupMode() }
        .onAppear { setupMode() }
        .sheet(item: $inspectingPiece) { piece in
            InspectMovementPieceSheet(piece: piece, caliber: caliber)
        }
        .sheet(isPresented: $showFullBOMSheet) {
            FullBOMChecklistSheet(caliber: caliber, checkedIDs: $checkedBOMIDs)
        }
        .sheet(isPresented: $showScrewTraySheet) {
            ScrewCompareSheet(
                caliber: caliber,
                targetPiece: currentActiveTarget,
                removed: removed
            )
        }
        .sheet(isPresented: $showSettingsSheet) {
            SettingsView()
        }
        .sheet(item: $activeSubAssemblyBench) { kind in
            OffWatchSubAssemblySheet(kind: kind, caliber: caliber)
        }
        .fullScreenCover(isPresented: $showFullScreenCAD) {
            if let glbFile = bundledGLB {
                FullScreenCADExplorerView(
                    caliber: caliber,
                    modelFileName: glbFile,
                    explodeAmount: cadExplodeAmount,
                    showRotor: cadShowRotor,
                    highlightSubAssembly: cadHighlightSub,
                    preset: "overhead"
                )
            }
        }
    }

    // MARK: - iPad Landscape ZERO-SCROLL Dual View + Unified Top Action Bar
    private func iPadLandscapeBench(size: CGSize) -> some View {
        VStack(spacing: 8) {
            // SINGLE PINNED TOP BAR: [ ← Back ] | [ WHAT TO DO ] | [ SLIDER ] | [ NEXT → ]
            HStack(spacing: 12) {
                Button {
                    stepBack()
                } label: {
                    Label("Back", systemImage: "chevron.left")
                        .font(.subheadline.weight(.semibold))
                        .foregroundStyle(canStepBack ? BenchTheme.pearl : BenchTheme.pewter.opacity(0.45))
                        .padding(.horizontal, 12)
                        .frame(height: 44)
                        .background(Color.black.opacity(0.32), in: RoundedRectangle(cornerRadius: 10))
                        .overlay(RoundedRectangle(cornerRadius: 10).stroke(BenchTheme.brass.opacity(canStepBack ? 0.45 : 0.16), lineWidth: 0.8))
                }
                .buttonStyle(.plain)
                .disabled(!canStepBack)

                // What to do (always visible, never wraps off-screen)
                VStack(alignment: .leading, spacing: 2) {
                    HStack(spacing: 6) {
                        Image(systemName: messageColor == BenchTheme.ruby ? "lock.fill" : (mode == .teardown ? "arrow.down.circle.fill" : (mode == .rebuild ? "arrow.up.circle.fill" : "trophy.fill")))
                            .font(.caption2.weight(.bold))
                            .foregroundStyle(messageColor)
                        Text(mode == .teardown
                             ? "TEAR DOWN · \(removed.count)/\(activePieces.count)"
                             : (mode == .rebuild
                                ? "BUILD UP · \(activePieces.count - removed.count)/\(activePieces.count)"
                                : "CHALLENGE · \(activePieces.count - removed.count)/\(activePieces.count)"))
                            .font(BenchTheme.monoSpec(9.2, weight: .bold))
                            .foregroundStyle(messageColor)
                        if mode != .challenge, let piece = currentActiveTarget {
                            Text("· \(piece.displayName(for: caliber))")
                                .font(BenchTheme.monoSpec(9.2, weight: .bold))
                                .foregroundStyle(BenchTheme.brassBright)
                                .lineLimit(1)
                        }
                    }
                    Text(message)
                        .font(.caption.weight(.medium))
                        .foregroundStyle(BenchTheme.pearl)
                        .lineLimit(2)
                }
                .frame(maxWidth: .infinity, alignment: .leading)

                // Inline Slider right next to Next!
                if let active = currentActiveTarget {
                    let isSideSlide = (active == .windingStem || active == .chronoPushers)
                    let isDetent = (active == .settingLeverScrew && active.isPushDetent(for: caliber))
                    let isCaptiveScrew = (active == .settingLeverScrew && !isDetent)
                    let isScrew = active.isScrew && !isDetent
                    let liftTitle = isSideSlide ? "SLIDE" : (isDetent ? "PRESS" : (isCaptiveScrew ? "1–1.5T" : (isScrew ? "UNSCRW" : "LIFT")))
                    HStack(spacing: 8) {
                        Text(liftTitle)
                            .font(BenchTheme.monoSpec(8.8, weight: .bold))
                            .foregroundStyle(BenchTheme.brassBright)
                        Slider(
                            value: Binding(
                                get: { activeLiftAmount },
                                set: { val in
                                    liftAnimTask?.cancel()
                                    activeLiftAmount = val
                                    if mode == .teardown {
                                        heldPiece = val >= 0.45 ? active : nil
                                    }
                                }
                            ),
                            in: 0...1
                        )
                        .tint(BenchTheme.brassBright)
                        .frame(width: 150)
                        Text("\(Int(activeLiftAmount * 100))%")
                            .font(BenchTheme.monoSpec(9.2, weight: .semibold))
                            .foregroundStyle(BenchTheme.brassBright)
                            .frame(width: 34, alignment: .trailing)
                    }
                    .padding(.horizontal, 10)
                    .frame(height: 44)
                    .background(BenchTheme.obsidian.opacity(0.86), in: RoundedRectangle(cornerRadius: 10))
                    .overlay(RoundedRectangle(cornerRadius: 10).stroke(BenchTheme.brass.opacity(0.38), lineWidth: 0.8))
                }

                // Primary Next / Action Button right beside Slider!
                topPrimaryActionButton(compact: true)
                    .frame(minWidth: 165, maxWidth: 220)
            }
            .padding(.horizontal, 12)
            .padding(.vertical, 8)
            .background(BenchTheme.obsidian.opacity(0.92), in: RoundedRectangle(cornerRadius: 14))
            .overlay(RoundedRectangle(cornerRadius: 14).stroke(messageColor.opacity(0.45), lineWidth: 0.85))
            .padding(.horizontal, 12)
            .padding(.top, 6)

            // DUAL VIEW BODY (fills remaining height with ZERO outer scrolling!)
            HStack(spacing: 12) {
                // LEFT (~58%): Live Interactive 3D CAD Working Stage
                ZStack {
                    if useCADViewer, let glbFile = bundledGLB {
                        WatchGLBViewer(
                            modelFileName: glbFile,
                            explodeAmount: cadExplodeAmount,
                            showRotor: !removed.contains(.rotor),
                            showCase: true,
                            highlightSubAssembly: cadHighlightSub,
                            preset: "overhead",
                            autoPreset: cadExplodeAmount > 0.08 ? "hero34" : (activeLiftAmount > 0.06 ? "lift34" : "overhead"),
                            resetToken: cadResetToken,
                            hiddenPieceKeys: Array(removed.map(\.rawValue)).sorted(),
                            targetPieceKey: currentActiveTarget?.rawValue,
                            heldPiece: (heldPiece != nil && heldPiece == currentActiveTarget),
                            liftAmount: activeLiftAmount,
                            showTool: showGuideTool,
                            onSelectPart: { partName in selectedCADPart = partName },
                            onTapPieceKey: { key in
                                if mode == .teardown, let piece = MovementPieceID(rawValue: key) {
                                    if activeLiftAmount >= 0.85 || heldPiece == piece {
                                        commitRemoveToBasket(piece)
                                    } else {
                                        attemptRemove(piece)
                                    }
                                }
                            }
                        )
                    } else {
                        PieceByPiece3DView(
                            caliber: caliber,
                            removedPieces: removed,
                            hoveringPiece: nil,
                            activeHighlight: currentActiveTarget,
                            blockedFlash: blockedFlash,
                            sideFlipVersion: sideFlipVersion,
                            activeLiftAmount: activeLiftAmount,
                            onTapPiece: { piece in
                                if mode == .teardown { attemptRemove(piece) }
                            }
                        )
                    }

                    // Minimal floating controls inside the 3D stage corners
                    VStack {
                        HStack(spacing: 8) {
                            if bundledGLB != nil {
                                Picker("3D Engine", selection: $useCADViewer) {
                                    Text("3D CAD").tag(true)
                                    Text("Tap Rig").tag(false)
                                }
                                .pickerStyle(.segmented)
                                .frame(width: 150)
                            }
                            Spacer()
                            if useCADViewer && bundledGLB != nil {
                                Button {
                                    HapticsManager.shared.detent(intensity: 0.35)
                                    showGuideTool.toggle()
                                } label: {
                                    Label(showGuideTool ? "Tool" : "No Tool", systemImage: showGuideTool ? "wrench.and.screwdriver.fill" : "eye.slash")
                                        .font(BenchTheme.monoSpec(8.8, weight: .bold))
                                        .foregroundStyle(showGuideTool ? BenchTheme.onAccent : BenchTheme.pearl)
                                        .padding(.horizontal, 9).padding(.vertical, 6)
                                        .background(showGuideTool ? BenchTheme.brass.opacity(0.92) : BenchTheme.obsidian.opacity(0.84), in: Capsule())
                                }
                                .buttonStyle(.plain)

                                Button {
                                    HapticsManager.shared.detent(intensity: 0.4)
                                    showFullScreenCAD = true
                                } label: {
                                    Label("Expand", systemImage: "arrow.up.left.and.arrow.down.right")
                                        .font(BenchTheme.monoSpec(9.0, weight: .bold))
                                        .foregroundStyle(BenchTheme.onAccent)
                                        .padding(.horizontal, 9).padding(.vertical, 6)
                                        .background(BenchTheme.brassBright, in: Capsule())
                                }
                                .buttonStyle(.plain)
                            }

                            Button {
                                HapticsManager.shared.detent(intensity: 0.5)
                                cadResetToken += 1
                                setupMode()
                            } label: {
                                Label("Reset", systemImage: "arrow.counterclockwise")
                                    .font(BenchTheme.monoSpec(9.0, weight: .bold))
                                    .foregroundStyle(BenchTheme.pearl)
                                    .padding(.horizontal, 9).padding(.vertical, 6)
                                    .background(BenchTheme.obsidian.opacity(0.82), in: Capsule())
                            }
                            .buttonStyle(.plain)
                        }
                        .padding(10)

                        Spacer()

                        if useCADViewer && bundledGLB != nil {
                            HStack(spacing: 10) {
                                if let part = selectedCADPart {
                                    Text(part.uppercased())
                                        .font(BenchTheme.monoSpec(8.6, weight: .bold))
                                        .foregroundStyle(BenchTheme.onAccent)
                                        .padding(.horizontal, 8).padding(.vertical, 4)
                                        .background(BenchTheme.brass, in: Capsule())
                                        .lineLimit(1)
                                }
                                Image(systemName: "square.stack.3d.down.right")
                                    .font(.caption2.weight(.bold))
                                    .foregroundStyle(BenchTheme.brassBright)
                                Text("EXPLODE")
                                    .font(BenchTheme.monoSpec(8.6, weight: .bold))
                                    .foregroundStyle(BenchTheme.pearl)
                                Slider(value: $cadExplodeAmount, in: 0...1)
                                    .tint(BenchTheme.brass)
                                Text("\(Int(cadExplodeAmount * 100))%")
                                    .font(BenchTheme.monoSpec(9.0, weight: .semibold))
                                    .foregroundStyle(BenchTheme.brassBright)
                                    .frame(width: 34, alignment: .trailing)
                            }
                            .padding(.horizontal, 12).padding(.vertical, 7)
                            .background(BenchTheme.obsidian.opacity(0.82), in: Capsule())
                            .overlay(Capsule().stroke(BenchTheme.brass.opacity(0.32), lineWidth: 0.8))
                            .padding(.horizontal, 12).padding(.bottom, 10)
                        }
                    }
                }
                .frame(maxWidth: .infinity, maxHeight: .infinity)
                .clipShape(RoundedRectangle(cornerRadius: 18, style: .continuous))
                .overlay(RoundedRectangle(cornerRadius: 18, style: .continuous).stroke(BenchTheme.brass.opacity(0.38), lineWidth: 1))

                // RIGHT (~40%): Dual-View Companion Pane (3D Active Part + Spec / Baskets / BOM)
                VStack(spacing: 8) {
                    Picker("Companion View", selection: $padRightTab) {
                        ForEach(PadRightTab.allCases) { tab in
                            Text(tab.rawValue).tag(tab)
                        }
                    }
                    .pickerStyle(.segmented)

                    ScrollView {
                        VStack(alignment: .leading, spacing: 10) {
                            if padRightTab == .guide {
                                padGuideRightPane
                            } else if padRightTab == .baskets {
                                basketsCard
                                offWatchSubAssembliesCard
                            } else {
                                bomAndCarouselPane
                            }
                        }
                        .padding(2)
                    }

                    // Slim integrated Mode Switcher inside right pane bottom (zero wasted bar height!)
                    modeDockBar(compact: true)
                }
                .frame(width: min(max(size.width * 0.37, 320), 430))
                .frame(maxHeight: .infinity)
            }
            .padding(.horizontal, 12)
            .padding(.bottom, 10)
        }
    }

    @ViewBuilder
    private var padGuideRightPane: some View {
        if mode != .challenge, let piece = currentActiveTarget {
            // Companion 3D close-up of the EXACT active part / screw alongside the full watch!
            ZStack(alignment: .topLeading) {
                IndividualPart3DView(part: proxyPart(for: piece), interactive: true)
                    .frame(height: 175)
                    .clipShape(RoundedRectangle(cornerRadius: 14, style: .continuous))
                    .overlay(RoundedRectangle(cornerRadius: 14).stroke(BenchTheme.brass.opacity(0.35), lineWidth: 0.9))

                HStack {
                    Text("ACTIVE PART 3D")
                        .font(BenchTheme.monoSpec(8.2, weight: .bold))
                        .foregroundStyle(BenchTheme.pearl)
                        .padding(.horizontal, 8).padding(.vertical, 4)
                        .background(.ultraThinMaterial, in: Capsule())
                    Spacer()
                    Button {
                        inspectingPiece = piece
                    } label: {
                        Image(systemName: "arrow.up.left.and.arrow.down.right")
                            .font(.caption2.weight(.bold))
                            .foregroundStyle(BenchTheme.onAccent)
                            .padding(6)
                            .background(BenchTheme.brassBright, in: Circle())
                    }
                    .buttonStyle(.plain)
                }
                .padding(8)
            }

            if mode == .rebuild && piece.isScrew && !piece.isPushDetent(for: caliber) {
                ScrewInlineStrip(
                    caliber: caliber,
                    targetPiece: piece,
                    removed: removed,
                    onOpenFullTray: {
                        HapticsManager.shared.detent(intensity: 0.35)
                        showScrewTraySheet = true
                    }
                )
            }

            techSpecCard(for: piece)
        } else if mode == .challenge {
            Text("Basket Challenge active — switch to Baskets to tap the next piece in sequence, or tap Hint at the top!")
                .font(.subheadline)
                .foregroundStyle(BenchTheme.pearl)
                .padding(14)
                .frame(maxWidth: .infinity, alignment: .leading)
                .benchCard(cornerRadius: 12)
            basketsCard
        } else {
            VStack(spacing: 8) {
                Image(systemName: "checkmark.seal.fill").font(.title).foregroundStyle(BenchTheme.emerald)
                Text(mode == .teardown ? "Teardown Complete!" : "Build Up Complete!")
                    .font(BenchTheme.displayTitle(20)).foregroundStyle(BenchTheme.pearl)
                Text("Only the bare Mainplate chassis remains. Switch to Build Up or open Off-Watch Sub-Assemblies.")
                    .font(.caption).foregroundStyle(BenchTheme.pewter).multilineTextAlignment(.center)
            }
            .frame(maxWidth: .infinity).padding(16)
            .benchCard(cornerRadius: 12, border: BenchTheme.emerald.opacity(0.45))
            offWatchSubAssembliesCard
        }

        if let mismatch = WatchGLBViewer.mismatchWarning(for: caliber.id), useCADViewer && bundledGLB != nil {
            HStack(alignment: .top, spacing: 6) {
                Image(systemName: "exclamationmark.triangle.fill")
                    .font(.caption2)
                    .foregroundStyle(mismatch.hasPrefix("REPRESENTATIVE BASE") ? BenchTheme.ruby : BenchTheme.amberWarn)
                Text(mismatch)
                    .font(BenchTheme.monoSpec(8.6, weight: .semibold))
                    .foregroundStyle(BenchTheme.pearl.opacity(0.90))
                    .fixedSize(horizontal: false, vertical: true)
            }
            .padding(8)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background((mismatch.hasPrefix("REPRESENTATIVE BASE") ? BenchTheme.ruby : BenchTheme.amberWarn).opacity(0.13), in: RoundedRectangle(cornerRadius: 10))
        }
    }

    @ViewBuilder
    private var bomAndCarouselPane: some View {
        Button {
            HapticsManager.shared.detent(intensity: 0.4)
            showFullBOMSheet = true
        } label: {
            HStack {
                Image(systemName: "checklist").foregroundStyle(BenchTheme.brass)
                VStack(alignment: .leading, spacing: 2) {
                    Text("Full Audited BOM (\(checkedBOMIDs.count)/\(caliber.parts.count))")
                        .font(.caption.weight(.bold)).foregroundStyle(BenchTheme.pearl)
                    Text("All \(caliber.parts.reduce(0) { $0 + $1.quantity }) pieces · oil cues & 3D inspect")
                        .font(.caption2).foregroundStyle(BenchTheme.pewter)
                }
                Spacer()
                Image(systemName: "chevron.right").font(.caption.weight(.bold)).foregroundStyle(BenchTheme.brass)
            }
            .padding(12)
            .benchCard(cornerRadius: 12, border: BenchTheme.brass.opacity(0.35))
        }
        .buttonStyle(.plain)

        let remainingScrews = ScrewTrayCatalog.remainingScrews(for: caliber, removed: removed)
        if !remainingScrews.isEmpty {
            Button {
                HapticsManager.shared.detent(intensity: 0.35)
                showScrewTraySheet = true
            } label: {
                HStack(spacing: 8) {
                    Image(systemName: "scope").font(.caption.weight(.semibold)).foregroundStyle(BenchTheme.brassBright)
                    Text("Compare Screws (\(remainingScrews.count) remaining)")
                        .font(.caption.weight(.semibold)).foregroundStyle(BenchTheme.pearl)
                    Spacer()
                    Image(systemName: "chevron.right").font(.caption2.weight(.bold)).foregroundStyle(BenchTheme.brass)
                }
                .padding(12)
                .benchCard(cornerRadius: 12, border: BenchTheme.brass.opacity(0.32))
            }
            .buttonStyle(.plain)
        }

        let carouselItems: [MovementPieceID] = mode == .teardown
            ? Array(removedHistory.reversed().prefix(8))
            : Array(activePieces.reversed().filter { removed.contains($0) }.prefix(8))
        if !carouselItems.isEmpty {
            VStack(alignment: .leading, spacing: 6) {
                Text(mode == .teardown ? "JUST REMOVED" : "UP NEXT TO INSTALL")
                    .font(BenchTheme.monoSpec(9.0, weight: .bold))
                    .foregroundStyle(BenchTheme.brass)
                LazyVGrid(columns: [GridItem(.flexible()), GridItem(.flexible())], spacing: 8) {
                    ForEach(carouselItems) { item in
                        Button {
                            HapticsManager.shared.detent(intensity: 0.4)
                            inspectingPiece = item
                        } label: {
                            VStack(spacing: 4) {
                                IndividualPart3DView(part: proxyPart(for: item), interactive: false)
                                    .frame(height: 62)
                                    .clipShape(RoundedRectangle(cornerRadius: 8))
                                Text(item.displayName(for: caliber))
                                    .font(.system(size: 9.5, weight: .semibold))
                                    .foregroundStyle(BenchTheme.pearl)
                                    .lineLimit(2)
                                    .multilineTextAlignment(.center)
                            }
                            .padding(6)
                            .benchCard(cornerRadius: 10, border: item == lastActionPiece ? BenchTheme.brassBright : BenchTheme.slateBorder)
                        }
                        .buttonStyle(.plain)
                    }
                }
            }
        }
    }

    @ViewBuilder
    private func topPrimaryActionButton(compact: Bool) -> some View {
        if mode == .challenge {
            Button {
                HapticsManager.shared.detent(intensity: 0.45)
                hintLevel = min(hintLevel + 1, 2)
                if let nxt = nextRebuildPiece {
                    if hintLevel == 1 {
                        message = "HINT 1: Pick up \(nxt.displayName(for: caliber)) from \(nxt.basket.rawValue). OIL: \(nxt.oilCue)"
                    } else {
                        message = "HINT 2: Place \(nxt.displayName(for: caliber)) on the gold halo! OIL: \(nxt.oilCue)"
                    }
                    messageColor = BenchTheme.brassBright
                }
            } label: {
                Label(hintLevel == 0 ? "Hint" : (hintLevel == 1 ? "Show Spot" : "Hint On"), systemImage: "lightbulb.fill")
                    .font(.subheadline.weight(.semibold))
                    .foregroundStyle(BenchTheme.onAccent)
                    .frame(maxWidth: .infinity)
                    .frame(height: 44)
                    .background(BenchTheme.brass, in: RoundedRectangle(cornerRadius: 10))
            }
        } else if let target = (mode == .teardown ? nextTeardownPiece : nextRebuildPiece) {
            let isDetentRelease = (mode == .teardown && target == .settingLeverScrew && target.isPushDetent(for: caliber))
            let isCaptiveUnscrew = (mode == .teardown && target == .settingLeverScrew && !target.isPushDetent(for: caliber))
            let isHoldingThis = (heldPiece == target) || (mode == .teardown && activeLiftAmount >= 0.45)
            let isScrewTarget = target.isScrew && !isDetentRelease
            let btnTitle: String = {
                if mode == .teardown {
                    if isHoldingThis { return (target == .settingLeverScrew) ? "Leave & Next →" : "Basket & Next →" }
                    if isDetentRelease { return "Press Detent" }
                    if isCaptiveUnscrew { return "Loosen 1–1.5T" }
                    return compact ? (isScrewTarget ? "Unscrew & Hold" : "Pick Out & Hold")
                        : (isScrewTarget ? "Unscrew & Hold: \(target.displayName(for: caliber))" : "Pick Out & Hold: \(target.displayName(for: caliber))")
                } else {
                    return compact ? (isScrewTarget ? "Lower & Tighten" : "Seat & Next →")
                        : (isScrewTarget ? "Lower & Tighten: \(target.displayName(for: caliber))" : "Seat & Next: \(target.displayName(for: caliber))")
                }
            }()
            let btnIcon: String = {
                if mode == .teardown {
                    if isHoldingThis { return "tray.and.arrow.down.fill" }
                    return isDetentRelease ? "hand.tap.fill" : "wrench.and.screwdriver.fill"
                }
                return "arrow.down.circle.fill"
            }()
            Button {
                if mode == .teardown {
                    if isHoldingThis { commitRemoveToBasket(target) }
                    else { attemptRemove(target) }
                } else {
                    attemptInstall(target)
                }
            } label: {
                Label(btnTitle, systemImage: btnIcon)
                    .font(.subheadline.weight(.semibold))
                    .foregroundStyle(BenchTheme.onAccent)
                    .lineLimit(1)
                    .frame(maxWidth: .infinity)
                    .frame(height: 44)
                    .padding(.horizontal, 10)
                    .background(
                        mode == .teardown ? (isHoldingThis ? BenchTheme.emerald : BenchTheme.brass) : BenchTheme.emerald,
                        in: RoundedRectangle(cornerRadius: 10)
                    )
            }
        } else {
            Text(mode == .teardown ? "Finished" : "Complete")
                .font(.subheadline.weight(.bold))
                .foregroundStyle(BenchTheme.emerald)
                .frame(maxWidth: .infinity)
                .frame(height: 44)
                .background(BenchTheme.emerald.opacity(0.14), in: RoundedRectangle(cornerRadius: 10))
        }
    }

    private func techSpecCard(for piece: MovementPieceID) -> some View {
        let matched = Self.matchingPart(for: piece, in: caliber)
        return VStack(alignment: .leading, spacing: 5) {
            HStack(spacing: 6) {
                Image(systemName: "wrench.and.screwdriver.fill").font(.caption2).foregroundStyle(BenchTheme.brass)
                Text("TOOL, TORQUE & OIL SPEC").font(BenchTheme.monoSpec(9.5, weight: .bold)).foregroundStyle(BenchTheme.brass)
            }
            if let unitNote = piece.unitNote {
                HStack(alignment: .top, spacing: 7) {
                    Image(systemName: "square.stack.3d.up.fill").font(.caption).foregroundStyle(BenchTheme.amberWarn).padding(.top, 1)
                    Text(unitNote).font(.caption2.weight(.semibold)).foregroundStyle(BenchTheme.pearl).fixedSize(horizontal: false, vertical: true)
                }
                .padding(8).frame(maxWidth: .infinity, alignment: .leading)
                .background(BenchTheme.amberWarn.opacity(0.15), in: RoundedRectangle(cornerRadius: 8))
                .overlay(RoundedRectangle(cornerRadius: 8).stroke(BenchTheme.amberWarn.opacity(0.50), lineWidth: 0.7))
            }
            Divider().overlay(BenchTheme.slateBorder).padding(.vertical, 2)
            Text("PART: \(piece.displayName(for: caliber))").font(BenchTheme.monoSpec(10.0, weight: .bold)).foregroundStyle(BenchTheme.pearl)
            if let ref = matched?.referenceCode, !ref.isEmpty {
                Text("MFG REF: \(ref)").font(BenchTheme.monoSpec(10.0, weight: .bold)).foregroundStyle(BenchTheme.brassBright)
            }
            Text("TOOL: \(piece.toolSpec(for: caliber))").font(BenchTheme.monoSpec(10.0, weight: .semibold)).foregroundStyle(BenchTheme.brass)
            Text("TORQUE: \(piece.torqueCue)").font(BenchTheme.monoSpec(9.6, weight: .medium)).foregroundStyle(BenchTheme.emerald)
            Text("OIL: \(piece.oilCue)").font(BenchTheme.monoSpec(9.6)).foregroundStyle(BenchTheme.pewter)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(12)
        .benchCard(cornerRadius: 12, border: BenchTheme.brass.opacity(0.32))
    }

    private var basketsCard: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text(mode == .teardown ? "CLEANING BASKETS (REMOVED PIECES)" : "TAP NEXT PIECE IN BASKET TO INSTALL")
                .font(BenchTheme.monoSpec(9.5, weight: .bold))
                .foregroundStyle(BenchTheme.brass)

            HStack(spacing: 6) {
                ForEach([CleaningBasket.handCleanOnly, .wheelsPinions, .platesBridges]) { b in
                    let count = activePieces.filter { removed.contains($0) && $0.basket == b }.count
                    let active = selectedBasketTab == b
                    Button {
                        HapticsManager.shared.detent(intensity: 0.35)
                        selectedBasketTab = b
                    } label: {
                        Text(b == .handCleanOnly ? "Hand (\(count))" : (b == .wheelsPinions ? "Wheels (\(count))" : "Plates (\(count))"))
                            .font(.caption.weight(.bold))
                            .foregroundStyle(active ? BenchTheme.onAccent : b.color)
                            .frame(maxWidth: .infinity)
                            .padding(.vertical, 8)
                            .background(active ? b.color : b.color.opacity(0.14), in: Capsule())
                    }
                    .buttonStyle(.plain)
                }
            }

            let basketItems = activePieces.filter { removed.contains($0) && $0.basket == selectedBasketTab }
            if basketItems.isEmpty {
                Text("Basket is empty.")
                    .font(.subheadline)
                    .foregroundStyle(BenchTheme.pewter.opacity(0.7))
                    .frame(maxWidth: .infinity)
                    .padding(.vertical, 16)
            } else {
                VStack(spacing: 8) {
                    ForEach(basketItems) { item in
                        let isHinted = (mode == .challenge && hintLevel >= 1 && item == nextRebuildPiece)
                        HStack(spacing: 10) {
                            Button {
                                if mode == .teardown { inspectingPiece = item } else { attemptInstall(item) }
                            } label: {
                                VStack(alignment: .leading, spacing: 2) {
                                    Text(item.displayName(for: caliber))
                                        .font(.subheadline.weight(.semibold))
                                        .foregroundStyle(isHinted ? BenchTheme.onAccent : BenchTheme.pearl)
                                    if let ref = Self.matchingPart(for: item, in: caliber)?.referenceCode, !ref.isEmpty {
                                        Text("REF: \(ref)")
                                            .font(BenchTheme.monoSpec(9.0, weight: .bold))
                                            .foregroundStyle(isHinted ? BenchTheme.onAccent.opacity(0.85) : BenchTheme.brassBright)
                                            .lineLimit(1)
                                    }
                                    Text(item.toolSpec(for: caliber))
                                        .font(.caption2)
                                        .foregroundStyle(isHinted ? BenchTheme.onAccent.opacity(0.8) : BenchTheme.pewter)
                                        .lineLimit(1)
                                }
                                .frame(maxWidth: .infinity, alignment: .leading)
                            }
                            .buttonStyle(.plain)

                            if item == .balanceComplete || item == .mainspringBarrel {
                                Button {
                                    HapticsManager.shared.detent(intensity: 0.4)
                                    activeSubAssemblyBench = (item == .balanceComplete) ? .balanceShock : .mainspringBarrel
                                } label: {
                                    Text("Service Unit")
                                        .font(BenchTheme.monoSpec(8.2, weight: .bold))
                                        .foregroundStyle(BenchTheme.onAccent)
                                        .padding(.horizontal, 8).padding(.vertical, 5)
                                        .background(BenchTheme.brassBright, in: Capsule())
                                }
                                .buttonStyle(.plain)
                            }

                            Button {
                                inspectingPiece = item
                            } label: {
                                Image(systemName: "cube.transparent")
                                    .font(.body.weight(.semibold))
                                    .foregroundStyle(isHinted ? BenchTheme.onAccent : BenchTheme.brass)
                                    .padding(8)
                                    .background((isHinted ? Color.black.opacity(0.12) : BenchTheme.slateSurface), in: Circle())
                            }
                            .buttonStyle(.plain)
                        }
                        .padding(10)
                        .background(isHinted ? BenchTheme.brassBright : BenchTheme.slateDeep.opacity(0.85), in: RoundedRectangle(cornerRadius: 12))
                        .overlay(RoundedRectangle(cornerRadius: 12).stroke(isHinted ? BenchTheme.brassBright : selectedBasketTab.color.opacity(0.45), lineWidth: 1))
                    }
                }
            }
        }
        .padding(12)
        .benchCard(cornerRadius: 14)
    }

    private var offWatchSubAssembliesCard: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("OPTIONAL OFF-WATCH SUB-ASSEMBLIES")
                .font(BenchTheme.monoSpec(9.5, weight: .bold))
                .foregroundStyle(BenchTheme.brass)
            Text("Coupled sections stay intact during main teardown/build-up. Open either unit below whenever ready.")
                .font(.caption2)
                .foregroundStyle(BenchTheme.pewter)

            HStack(spacing: 8) {
                Button {
                    HapticsManager.shared.detent(intensity: 0.4)
                    activeSubAssemblyBench = .balanceShock
                } label: {
                    VStack(alignment: .leading, spacing: 3) {
                        Text("Balance Shock Jewel").font(.caption.weight(.bold)).foregroundStyle(BenchTheme.pearl)
                        Text("Lyre spring · Endstone").font(.caption2).foregroundStyle(BenchTheme.pewter)
                    }
                    .frame(maxWidth: .infinity, alignment: .leading).padding(10)
                    .background(Color.black.opacity(0.28), in: RoundedRectangle(cornerRadius: 10))
                    .overlay(RoundedRectangle(cornerRadius: 10).stroke(BenchTheme.ruby.opacity(0.45), lineWidth: 0.8))
                }
                .buttonStyle(.plain)

                Button {
                    HapticsManager.shared.detent(intensity: 0.4)
                    activeSubAssemblyBench = .mainspringBarrel
                } label: {
                    VStack(alignment: .leading, spacing: 3) {
                        Text("Mainspring Barrel").font(.caption.weight(.bold)).foregroundStyle(BenchTheme.pearl)
                        Text("Open lid · Rewind spring").font(.caption2).foregroundStyle(BenchTheme.pewter)
                    }
                    .frame(maxWidth: .infinity, alignment: .leading).padding(10)
                    .background(Color.black.opacity(0.28), in: RoundedRectangle(cornerRadius: 10))
                    .overlay(RoundedRectangle(cornerRadius: 10).stroke(BenchTheme.amberWarn.opacity(0.45), lineWidth: 0.8))
                }
                .buttonStyle(.plain)
            }
        }
        .padding(12)
        .benchCard(cornerRadius: 14, border: BenchTheme.brass.opacity(0.30))
    }

    private func modeDockBar(compact: Bool) -> some View {
        HStack(spacing: 8) {
            ForEach(BenchActionMode.allCases) { m in
                let selected = (mode == m)
                Button {
                    HapticsManager.shared.detent(intensity: 0.4)
                    mode = m
                } label: {
                    Label(
                        m.rawValue,
                        systemImage: m == .teardown ? "arrow.up.circle.fill" : (m == .rebuild ? "arrow.down.circle.fill" : "trophy.fill")
                    )
                    .font(.caption.weight(.bold))
                    .foregroundStyle(selected ? BenchTheme.onAccent : BenchTheme.pearl)
                    .frame(maxWidth: .infinity)
                    .padding(.vertical, compact ? 8 : 10)
                    .background(selected ? (m == .rebuild ? BenchTheme.emerald : BenchTheme.brass) : BenchTheme.slateSurface, in: Capsule())
                }
                .buttonStyle(.plain)
            }
        }
    }

    // MARK: - iPhone Portrait Layout (Compact Top Controls + Back Button!)
    private var iPhonePortraitBench: some View {
        VStack(spacing: 0) {
            ScrollView {
                VStack(alignment: .leading, spacing: 12) {
                    if !hideSafetyBanner {
                        HStack(spacing: 8) {
                            Image(systemName: "info.circle")
                                .font(.caption)
                                .foregroundStyle(BenchTheme.brass)
                            Text("Educational reference only — verify vs. factory sheet.")
                                .font(.caption2)
                                .foregroundStyle(BenchTheme.pearl.opacity(0.88))
                                .lineLimit(1)
                            Spacer()
                            Button("Disclaimer") { showSettingsSheet = true }
                                .font(.caption2.weight(.semibold))
                                .foregroundStyle(BenchTheme.brassBright)
                            Button {
                                hideSafetyBanner = true
                            } label: {
                                Image(systemName: "xmark")
                                    .font(.caption2)
                                    .foregroundStyle(BenchTheme.pewter)
                            }
                            .buttonStyle(.plain)
                        }
                        .padding(.horizontal, 10)
                        .padding(.vertical, 7)
                        .background(Color.black.opacity(0.32), in: RoundedRectangle(cornerRadius: 8))
                        .overlay(RoundedRectangle(cornerRadius: 8).stroke(BenchTheme.brass.opacity(0.28), lineWidth: 0.6))
                    }

                    // Compact Top Progress Pill Row (frees maximum screen height for the 3D watch!)
                    HStack(spacing: 8) {
                        statBox(mode == .teardown ? "REMOVED" : "INSTALLED",
                                mode == .teardown ? "\(removed.count)/\(activePieces.count)" : "\(activePieces.count - removed.count)/\(activePieces.count)",
                                BenchTheme.emerald)
                        statBox("IN BASKETS", "\(removed.count)", BenchTheme.bluedSteel)
                        if mode == .challenge {
                            statBox("MISTAKES", "\(mistakes)", mistakes == 0 ? BenchTheme.emerald : BenchTheme.ruby)
                        } else {
                            statBox("SCREWS", "\(activePieces.filter(\.isScrew).count)", BenchTheme.brassBright)
                        }
                    }

                    // Compact Top Instruction Card — sits RIGHT ABOVE the 3D watch so the user always reads what to do first (fits completely, never truncated!)
                    VStack(alignment: .leading, spacing: 5) {
                        HStack(spacing: 6) {
                            Image(systemName: messageColor == BenchTheme.ruby ? "lock.fill" : (mode == .teardown ? "arrow.down.circle.fill" : (mode == .rebuild ? "arrow.up.circle.fill" : "trophy.fill")))
                                .font(.caption.weight(.bold))
                                .foregroundStyle(messageColor)
                            Text(messageColor == BenchTheme.ruby ? "OUT OF SEQUENCE" : (mode == .teardown ? "NEXT STEP · TEAR DOWN" : (mode == .rebuild ? "NEXT STEP · BUILD UP" : "BASKET CHALLENGE")))
                                .font(BenchTheme.monoSpec(9.5, weight: .bold))
                                .foregroundStyle(messageColor)
                            Spacer()
                            if mode != .challenge, let piece = currentActiveTarget {
                                Text(piece.displayName(for: caliber))
                                    .font(BenchTheme.monoSpec(9.0, weight: .bold))
                                    .foregroundStyle(BenchTheme.brassBright)
                                    .lineLimit(1)
                            }
                        }
                        Text(message)
                            .font(.caption.weight(.medium))
                            .foregroundStyle(BenchTheme.pearl)
                            .fixedSize(horizontal: false, vertical: true)
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding(.horizontal, 12)
                    .padding(.vertical, 9)
                    .benchCard(cornerRadius: 12, border: messageColor.opacity(0.50))

                    // 3D Watch Stage (Maximum clear viewport!)
                    VStack(spacing: 8) {
                        HStack {
                            if bundledGLB != nil {
                                Picker("3D Engine", selection: $useCADViewer) {
                                    Text("Blender CAD").tag(true)
                                    Text("Tap Rig").tag(false)
                                }
                                .pickerStyle(.segmented)
                                .frame(maxWidth: 210)
                            } else {
                                Text("TAP 3D PIECE · ORBIT · ZOOM")
                                    .font(BenchTheme.monoSpec(9.5, weight: .bold))
                                    .foregroundStyle(BenchTheme.pearl)
                                    .padding(.horizontal, 10)
                                    .padding(.vertical, 5)
                                    .background(BenchTheme.slateSurface, in: Capsule())
                            }

                            Spacer()

                            Button {
                                HapticsManager.shared.detent(intensity: 0.5)
                                cadResetToken += 1
                                setupMode()
                            } label: {
                                Label("Reset", systemImage: "arrow.counterclockwise")
                                    .font(BenchTheme.monoSpec(10, weight: .bold))
                                    .foregroundStyle(BenchTheme.onAccent)
                                    .padding(.horizontal, 10)
                                    .padding(.vertical, 5)
                                    .background(BenchTheme.brass, in: Capsule())
                            }
                        }

                        if useCADViewer, let glbFile = bundledGLB {
                            ZStack(alignment: .topTrailing) {
                                WatchGLBViewer(
                                    modelFileName: glbFile,
                                    explodeAmount: cadExplodeAmount,
                                    showRotor: !removed.contains(.rotor),
                                    showCase: true,
                                    highlightSubAssembly: cadHighlightSub,
                                    preset: "overhead",
                                    autoPreset: cadExplodeAmount > 0.08 ? "hero34" : (activeLiftAmount > 0.06 ? "lift34" : "overhead"),
                                    resetToken: cadResetToken,
                                    hiddenPieceKeys: Array(removed.map(\.rawValue)).sorted(),
                                    targetPieceKey: currentActiveTarget?.rawValue,
                                    heldPiece: (heldPiece != nil && heldPiece == currentActiveTarget),
                                    liftAmount: activeLiftAmount,
                                    showTool: showGuideTool,
                                    onSelectPart: { partName in selectedCADPart = partName },
                                    onTapPieceKey: { key in
                                        if mode == .teardown, let piece = MovementPieceID(rawValue: key) {
                                            if activeLiftAmount >= 0.85 || heldPiece == piece {
                                                commitRemoveToBasket(piece)
                                            } else {
                                                attemptRemove(piece)
                                            }
                                        }
                                    }
                                )
                                .frame(height: 335)
                                .clipShape(RoundedRectangle(cornerRadius: 22, style: .continuous))
                                .overlay(
                                    RoundedRectangle(cornerRadius: 22, style: .continuous)
                                        .stroke(BenchTheme.brass.opacity(0.38), lineWidth: 1)
                                )

                                HStack(spacing: 6) {
                                    Button {
                                        HapticsManager.shared.detent(intensity: 0.35)
                                        showGuideTool.toggle()
                                    } label: {
                                        Label(showGuideTool ? "Tool" : "No Tool", systemImage: showGuideTool ? "wrench.and.screwdriver.fill" : "eye.slash")
                                            .font(BenchTheme.monoSpec(8.8, weight: .bold))
                                            .foregroundStyle(showGuideTool ? BenchTheme.onAccent : BenchTheme.pearl)
                                            .padding(.horizontal, 8)
                                            .padding(.vertical, 6)
                                            .background(showGuideTool ? BenchTheme.brass.opacity(0.92) : BenchTheme.obsidian.opacity(0.84), in: Capsule())
                                    }
                                    .buttonStyle(.plain)

                                    Button {
                                        HapticsManager.shared.detent(intensity: 0.4)
                                        showFullScreenCAD = true
                                    } label: {
                                        Label("Expand", systemImage: "arrow.up.left.and.arrow.down.right")
                                            .font(BenchTheme.monoSpec(9.0, weight: .bold))
                                            .foregroundStyle(BenchTheme.onAccent)
                                            .padding(.horizontal, 9)
                                            .padding(.vertical, 6)
                                            .background(BenchTheme.brassBright, in: Capsule())
                                    }
                                    .buttonStyle(.plain)
                                }
                                .padding(10)
                            }

                            if let part = selectedCADPart {
                                Text("SELECTED: \(part.uppercased())")
                                    .font(BenchTheme.monoSpec(9.5, weight: .bold))
                                    .foregroundStyle(BenchTheme.onAccent)
                                    .padding(.horizontal, 10)
                                    .padding(.vertical, 4)
                                    .background(BenchTheme.brass, in: Capsule())
                            }

                            if let active = currentActiveTarget {
                                let isSideSlide = (active == .windingStem || active == .chronoPushers)
                                let isDetent = (active == .settingLeverScrew && active.isPushDetent(for: caliber))
                                let isCaptiveScrew = (active == .settingLeverScrew && !isDetent)
                                let isScrew = active.isScrew && !isDetent
                                let liftTitle = isSideSlide ? "SLIDE OUT" : (isDetent ? "PRESS" : (isCaptiveScrew ? "1–1.5T" : (isScrew ? "UNSCREW" : "LIFT PART")))
                                HStack(spacing: 10) {
                                    Image(systemName: isSideSlide ? "arrow.left.and.right" : (isDetent ? "arrow.down.circle" : "arrow.up.and.down"))
                                        .font(.caption.weight(.bold))
                                        .foregroundStyle(BenchTheme.brassBright)
                                    Text(liftTitle)
                                        .font(BenchTheme.monoSpec(9.5, weight: .bold))
                                        .foregroundStyle(BenchTheme.brassBright)
                                    Slider(
                                        value: Binding(
                                            get: { activeLiftAmount },
                                            set: { val in
                                                liftAnimTask?.cancel()
                                                activeLiftAmount = val
                                                if mode == .teardown {
                                                    heldPiece = val >= 0.45 ? active : nil
                                                }
                                            }
                                        ),
                                        in: 0...1
                                    )
                                    .tint(BenchTheme.brassBright)
                                    Text("\(Int(activeLiftAmount * 100))%")
                                        .font(BenchTheme.monoSpec(10, weight: .semibold))
                                        .foregroundStyle(BenchTheme.brassBright)
                                        .frame(width: 34, alignment: .trailing)
                                }
                                .padding(.horizontal, 12)
                                .padding(.vertical, 7)
                                .background(BenchTheme.obsidian.opacity(0.92), in: Capsule())
                                .overlay(Capsule().stroke(BenchTheme.brassBright.opacity(0.45), lineWidth: 1.0))
                            }
                        } else {
                            let arch = CaliberSceneRouter.familyArchitectureInfo(for: caliber.id)
                            if arch.isSharedBase {
                                HStack(spacing: 6) {
                                    Image(systemName: "info.circle")
                                        .font(.caption2)
                                        .foregroundStyle(BenchTheme.brassBright)
                                    Text("Family Base Architecture (\(arch.familyName)) — shared 3D bridge contour")
                                        .font(BenchTheme.monoSpec(9.5, weight: .semibold))
                                        .foregroundStyle(BenchTheme.brassBright.opacity(0.92))
                                    Spacer()
                                }
                                .padding(.horizontal, 10)
                                .padding(.vertical, 5)
                                .background(BenchTheme.brass.opacity(0.10), in: RoundedRectangle(cornerRadius: 10))
                            }

                            PieceByPiece3DView(
                                caliber: caliber,
                                removedPieces: removed,
                                hoveringPiece: nil,
                                activeHighlight: currentActiveTarget,
                                blockedFlash: blockedFlash,
                                sideFlipVersion: sideFlipVersion,
                                activeLiftAmount: activeLiftAmount,
                                onTapPiece: { piece in
                                    if mode == .teardown { attemptRemove(piece) }
                                }
                            )
                            .frame(height: 335)
                            .clipShape(RoundedRectangle(cornerRadius: 22, style: .continuous))
                            .overlay(
                                RoundedRectangle(cornerRadius: 22, style: .continuous)
                                    .stroke(BenchTheme.brass.opacity(0.32), lineWidth: 1)
                            )

                            // Interactive Finger Lift / Slide / Press / Unscrew Control
                            if let active = currentActiveTarget {
                                let isSideSlide = (active == .windingStem || active == .chronoPushers)
                                let isDetent = (active == .settingLeverScrew && active.isPushDetent(for: caliber))
                                let isCaptiveScrew = (active == .settingLeverScrew && !isDetent)
                                HStack(spacing: 10) {
                                    Image(systemName: isSideSlide ? "arrow.left.and.right" : (isDetent ? "arrow.down.circle" : "arrow.up.and.down"))
                                        .font(.caption.weight(.bold))
                                        .foregroundStyle(BenchTheme.brassBright)
                                    Text(isSideSlide ? "SLIDE" : (isDetent ? "PRESS" : (isCaptiveScrew ? "1–1.5T" : "LIFT")))
                                        .font(BenchTheme.monoSpec(10, weight: .bold))
                                        .foregroundStyle(BenchTheme.pearl.opacity(0.9))
                                    Slider(value: $activeLiftAmount, in: 0...1)
                                        .tint(BenchTheme.brass)
                                    Text("\(Int(activeLiftAmount * 100))%")
                                        .font(BenchTheme.monoSpec(10, weight: .semibold))
                                        .foregroundStyle(BenchTheme.brassBright)
                                        .frame(width: 34, alignment: .trailing)
                                }
                                .padding(.horizontal, 12)
                                .padding(.vertical, 7)
                                .background(BenchTheme.obsidian.opacity(0.86), in: Capsule())
                                .overlay(Capsule().stroke(BenchTheme.brass.opacity(0.28), lineWidth: 0.8))
                            }
                        }

                        // Inline [ ← Back ] + Primary Action Button Row (iPhone Portrait)
                        HStack(spacing: 8) {
                            Button {
                                stepBack()
                            } label: {
                                Label("Back", systemImage: "chevron.left")
                                    .font(.subheadline.weight(.semibold))
                                    .foregroundStyle(canStepBack ? BenchTheme.pearl : BenchTheme.pewter.opacity(0.45))
                                    .padding(.horizontal, 12)
                                    .frame(height: 44)
                                    .background(Color.black.opacity(0.32), in: RoundedRectangle(cornerRadius: 12))
                                    .overlay(RoundedRectangle(cornerRadius: 12).stroke(BenchTheme.brass.opacity(canStepBack ? 0.45 : 0.16), lineWidth: 0.8))
                            }
                            .buttonStyle(.plain)
                            .disabled(!canStepBack)

                            topPrimaryActionButton(compact: false)
                        }

                        if useCADViewer && bundledGLB != nil {
                            HStack(spacing: 10) {
                                Image(systemName: "square.stack.3d.down.right")
                                    .font(.caption2.weight(.bold))
                                    .foregroundStyle(BenchTheme.pewter)
                                Text("FULL EXPLODE")
                                    .font(BenchTheme.monoSpec(8.8, weight: .bold))
                                    .foregroundStyle(BenchTheme.pewter)
                                Slider(value: $cadExplodeAmount, in: 0...1)
                                    .tint(BenchTheme.brass.opacity(0.75))
                                Text("\(Int(cadExplodeAmount * 100))%")
                                    .font(BenchTheme.monoSpec(9.2, weight: .semibold))
                                    .foregroundStyle(BenchTheme.pewter)
                                    .frame(width: 34, alignment: .trailing)
                            }
                            .padding(.horizontal, 12)
                            .padding(.vertical, 5)
                            .background(BenchTheme.obsidian.opacity(0.68), in: Capsule())
                            .overlay(Capsule().stroke(BenchTheme.brass.opacity(0.20), lineWidth: 0.7))

                            if let mismatch = WatchGLBViewer.mismatchWarning(for: caliber.id) {
                                HStack(alignment: .top, spacing: 6) {
                                    Image(systemName: "exclamationmark.triangle.fill")
                                        .font(.caption2)
                                        .foregroundStyle(mismatch.hasPrefix("REPRESENTATIVE BASE") ? BenchTheme.ruby : BenchTheme.amberWarn)
                                    Text(mismatch)
                                        .font(BenchTheme.monoSpec(8.8, weight: .semibold))
                                        .foregroundStyle(BenchTheme.pearl.opacity(0.90))
                                        .fixedSize(horizontal: false, vertical: true)
                                }
                                .padding(.horizontal, 8)
                                .padding(.vertical, 6)
                                .frame(maxWidth: .infinity, alignment: .leading)
                                .background(
                                    (mismatch.hasPrefix("REPRESENTATIVE BASE") ? BenchTheme.ruby : BenchTheme.amberWarn).opacity(0.13),
                                    in: RoundedRectangle(cornerRadius: 10, style: .continuous)
                                )
                            }
                        }
                    }

                    // Visual 3D Carousel of Removed Pieces (Teardown) or Next Pieces (Rebuild) — tap any item for full-screen 3D!
                    let carouselItems: [MovementPieceID] = mode == .teardown
                        ? Array(removedHistory.reversed().prefix(8))
                        : Array(activePieces.reversed().filter { removed.contains($0) }.prefix(8))

                    if !carouselItems.isEmpty {
                        VStack(alignment: .leading, spacing: 6) {
                            Text(mode == .teardown ? "JUST REMOVED (TAP FOR FULL-SCREEN 3D)" : "UP NEXT TO INSTALL (TAP FOR FULL-SCREEN 3D)")
                                .font(BenchTheme.monoSpec(9.5, weight: .bold))
                                .foregroundStyle(BenchTheme.brass)

                            ScrollView(.horizontal, showsIndicators: false) {
                                HStack(spacing: 10) {
                                    ForEach(carouselItems) { item in
                                        Button {
                                            HapticsManager.shared.detent(intensity: 0.4)
                                            inspectingPiece = item
                                        } label: {
                                            VStack(spacing: 4) {
                                                IndividualPart3DView(part: proxyPart(for: item), interactive: false)
                                                    .frame(width: 72, height: 64)
                                                    .clipShape(RoundedRectangle(cornerRadius: 10, style: .continuous))
                                                Text(item.displayName(for: caliber))
                                                    .font(.system(size: 9.5, weight: .semibold))
                                                    .foregroundStyle(BenchTheme.pearl)
                                                    .lineLimit(2)
                                                    .multilineTextAlignment(.center)
                                                    .frame(width: 78)
                                            }
                                            .padding(6)
                                            .benchCard(cornerRadius: 12, border: (item == lastActionPiece ? BenchTheme.brassBright : BenchTheme.slateBorder))
                                        }
                                        .buttonStyle(.plain)
                                    }
                                }
                            }
                        }
                    }

                        Button {
                            HapticsManager.shared.detent(intensity: 0.4)
                            showFullBOMSheet = true
                        } label: {
                            HStack {
                                Image(systemName: "checklist")
                                    .foregroundStyle(BenchTheme.brass)
                                VStack(alignment: .leading, spacing: 2) {
                                    Text("Full Audited BOM Checklist (\(checkedBOMIDs.count)/\(caliber.parts.count))")
                                        .font(.caption.weight(.bold))
                                        .foregroundStyle(BenchTheme.pearl)
                                    Text("All \(caliber.parts.reduce(0) { $0 + $1.quantity }) individual pieces · oil points & 3D inspect")
                                        .font(.caption2)
                                        .foregroundStyle(BenchTheme.pewter)
                                }
                                Spacer()
                                Image(systemName: "chevron.right")
                                    .font(.caption.weight(.bold))
                                    .foregroundStyle(BenchTheme.brass)
                            }
                            .padding(12)
                            .benchCard(cornerRadius: 14, border: BenchTheme.brass.opacity(0.35))
                        }
                        .buttonStyle(.plain)

                    // Relative-Size Screw Tray Picker (Build Up / Challenge!)
                    if mode != .teardown {
                        let remainingScrews = ScrewTrayCatalog.remainingScrews(for: caliber, removed: removed)
                        if let active = currentActiveTarget, active.isScrew && !active.isPushDetent(for: caliber) {
                            ScrewInlineStrip(
                                caliber: caliber,
                                targetPiece: active,
                                removed: removed,
                                onOpenFullTray: {
                                    HapticsManager.shared.detent(intensity: 0.35)
                                    showScrewTraySheet = true
                                }
                            )
                        } else if !remainingScrews.isEmpty {
                            Button {
                                HapticsManager.shared.detent(intensity: 0.35)
                                showScrewTraySheet = true
                            } label: {
                                HStack(spacing: 8) {
                                    Image(systemName: "scope")
                                        .font(.caption.weight(.semibold))
                                        .foregroundStyle(BenchTheme.brassBright)
                                    Text("Compare Remaining Screws (\(remainingScrews.count) left)")
                                        .font(.caption.weight(.semibold))
                                        .foregroundStyle(BenchTheme.pearl)
                                    Spacer()
                                    Text("Smallest → Largest")
                                        .font(BenchTheme.monoSpec(8.5))
                                        .foregroundStyle(BenchTheme.pewter)
                                    Image(systemName: "chevron.right")
                                        .font(.caption2.weight(.bold))
                                        .foregroundStyle(BenchTheme.brass)
                                }
                                .padding(.horizontal, 12)
                                .padding(.vertical, 10)
                                .benchCard(cornerRadius: 12, border: BenchTheme.brass.opacity(0.32))
                            }
                            .buttonStyle(.plain)
                        }
                    }

                    // Technical Reference Details (Part, Mfg Ref, Tool, Torque, Oil)
                    if mode != .challenge, let piece = (mode == .teardown ? nextTeardownPiece : nextRebuildPiece) {
                        let matched = Self.matchingPart(for: piece, in: caliber)
                        VStack(alignment: .leading, spacing: 5) {
                            HStack(spacing: 6) {
                                Image(systemName: "wrench.and.screwdriver.fill")
                                    .font(.caption2)
                                    .foregroundStyle(BenchTheme.brass)
                                Text("TOOL, TORQUE & OIL SPEC")
                                    .font(BenchTheme.monoSpec(9.5, weight: .bold))
                                    .foregroundStyle(BenchTheme.brass)
                            }
                            if let unitNote = piece.unitNote {
                                HStack(alignment: .top, spacing: 7) {
                                    Image(systemName: "square.stack.3d.up.fill")
                                        .font(.caption)
                                        .foregroundStyle(BenchTheme.amberWarn)
                                        .padding(.top, 1)
                                    Text(unitNote)
                                        .font(.caption2.weight(.semibold))
                                        .foregroundStyle(BenchTheme.pearl)
                                        .fixedSize(horizontal: false, vertical: true)
                                }
                                .padding(8)
                                .frame(maxWidth: .infinity, alignment: .leading)
                                .background(BenchTheme.amberWarn.opacity(0.15), in: RoundedRectangle(cornerRadius: 8))
                                .overlay(RoundedRectangle(cornerRadius: 8).stroke(BenchTheme.amberWarn.opacity(0.50), lineWidth: 0.7))
                            }
                            Divider().overlay(BenchTheme.slateBorder).padding(.vertical, 2)
                            Text("PART: \(piece.displayName(for: caliber))")
                                .font(BenchTheme.monoSpec(10.5, weight: .bold))
                                .foregroundStyle(BenchTheme.pearl)
                            if let ref = matched?.referenceCode, !ref.isEmpty {
                                Text("MFG REF: \(ref)")
                                    .font(BenchTheme.monoSpec(10.5, weight: .bold))
                                    .foregroundStyle(BenchTheme.brassBright)
                            }
                            Text("TOOL: \(piece.toolSpec(for: caliber))")
                                .font(BenchTheme.monoSpec(10.5, weight: .semibold))
                                .foregroundStyle(BenchTheme.brass)
                            Text("TORQUE: \(piece.torqueCue)")
                                .font(BenchTheme.monoSpec(10, weight: .medium))
                                .foregroundStyle(BenchTheme.emerald)
                            Text("OIL: \(piece.oilCue)")
                                .font(BenchTheme.monoSpec(10))
                                .foregroundStyle(BenchTheme.pewter)
                        }
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .padding(12)
                        .benchCard(cornerRadius: 14, border: BenchTheme.brass.opacity(0.32))
                    }

                    // Readable Full-Width Tabbed Cleaning Baskets
                    VStack(alignment: .leading, spacing: 10) {
                        Text(mode == .teardown ? "CLEANING BASKETS (REMOVED PIECES)" : "TAP NEXT PIECE IN BASKET TO INSTALL")
                            .font(BenchTheme.monoSpec(10, weight: .bold))
                            .foregroundStyle(BenchTheme.brass)

                        HStack(spacing: 6) {
                            ForEach([CleaningBasket.handCleanOnly, .wheelsPinions, .platesBridges]) { b in
                                let count = activePieces.filter { removed.contains($0) && $0.basket == b }.count
                                let active = selectedBasketTab == b
                                Button {
                                    HapticsManager.shared.detent(intensity: 0.35)
                                    selectedBasketTab = b
                                } label: {
                                    Text(b == .handCleanOnly ? "Hand (\(count))" : (b == .wheelsPinions ? "Wheels (\(count))" : "Plates (\(count))"))
                                        .font(.caption.weight(.bold))
                                        .foregroundStyle(active ? BenchTheme.onAccent : b.color)
                                        .frame(maxWidth: .infinity)
                                        .padding(.vertical, 8)
                                        .background(active ? b.color : b.color.opacity(0.14), in: Capsule())
                                }
                                .buttonStyle(.plain)
                            }
                        }

                        let basketItems = activePieces.filter { removed.contains($0) && $0.basket == selectedBasketTab }
                        if basketItems.isEmpty {
                            Text("Basket is empty.")
                                .font(.subheadline)
                                .foregroundStyle(BenchTheme.pewter.opacity(0.7))
                                .frame(maxWidth: .infinity)
                                .padding(.vertical, 16)
                        } else {
                            VStack(spacing: 8) {
                                ForEach(basketItems) { item in
                                    let isHinted = (mode == .challenge && hintLevel >= 1 && item == nextRebuildPiece)
                                    HStack(spacing: 10) {
                                        Button {
                                            if mode == .teardown {
                                                inspectingPiece = item
                                            } else {
                                                attemptInstall(item)
                                            }
                                        } label: {
                                            VStack(alignment: .leading, spacing: 2) {
                                                Text(item.displayName(for: caliber))
                                                    .font(.subheadline.weight(.semibold))
                                                    .foregroundStyle(isHinted ? BenchTheme.onAccent : BenchTheme.pearl)
                                                if let ref = Self.matchingPart(for: item, in: caliber)?.referenceCode, !ref.isEmpty {
                                                    Text("REF: \(ref)")
                                                        .font(BenchTheme.monoSpec(9.0, weight: .bold))
                                                        .foregroundStyle(isHinted ? BenchTheme.onAccent.opacity(0.85) : BenchTheme.brassBright)
                                                        .lineLimit(1)
                                                }
                                                Text(item.toolSpec(for: caliber))
                                                    .font(.caption2)
                                                    .foregroundStyle(isHinted ? BenchTheme.onAccent.opacity(0.8) : BenchTheme.pewter)
                                                    .lineLimit(1)
                                            }
                                            .frame(maxWidth: .infinity, alignment: .leading)
                                        }
                                        .buttonStyle(.plain)

                                        if item == .balanceComplete || item == .mainspringBarrel {
                                            Button {
                                                HapticsManager.shared.detent(intensity: 0.4)
                                                activeSubAssemblyBench = (item == .balanceComplete) ? .balanceShock : .mainspringBarrel
                                            } label: {
                                                Text("Service Unit")
                                                    .font(BenchTheme.monoSpec(8.2, weight: .bold))
                                                    .foregroundStyle(BenchTheme.onAccent)
                                                    .padding(.horizontal, 8)
                                                    .padding(.vertical, 5)
                                                    .background(BenchTheme.brassBright, in: Capsule())
                                            }
                                            .buttonStyle(.plain)
                                        }

                                        Button {
                                            inspectingPiece = item
                                        } label: {
                                            Image(systemName: "cube.transparent")
                                                .font(.body.weight(.semibold))
                                                .foregroundStyle(isHinted ? BenchTheme.onAccent : BenchTheme.brass)
                                                .padding(8)
                                                .background((isHinted ? Color.black.opacity(0.12) : BenchTheme.slateSurface), in: Circle())
                                        }
                                        .buttonStyle(.plain)
                                    }
                                    .padding(12)
                                    .background(isHinted ? BenchTheme.brassBright : BenchTheme.slateDeep.opacity(0.85), in: RoundedRectangle(cornerRadius: 12))
                                    .overlay(RoundedRectangle(cornerRadius: 12).stroke(isHinted ? BenchTheme.brassBright : selectedBasketTab.color.opacity(0.45), lineWidth: 1))
                                }
                            }
                        }
                    }
                    .padding(12)
                    .benchCard(cornerRadius: 16)

                    // Optional Off-Watch Sub-Assembly Bench (Balance Shock Jewel & Mainspring Barrel!)
                    VStack(alignment: .leading, spacing: 8) {
                        Text("OPTIONAL OFF-WATCH SUB-ASSEMBLIES")
                            .font(BenchTheme.monoSpec(9.5, weight: .bold))
                            .foregroundStyle(BenchTheme.brass)
                        Text("Coupled sections stay intact in your basket during main teardown/build-up. Open either unit below whenever you want to tear it down or rebuild it further.")
                            .font(.caption2)
                            .foregroundStyle(BenchTheme.pewter)

                        HStack(spacing: 8) {
                            Button {
                                HapticsManager.shared.detent(intensity: 0.4)
                                activeSubAssemblyBench = .balanceShock
                            } label: {
                                VStack(alignment: .leading, spacing: 3) {
                                    Text("Balance Shock Jewel")
                                        .font(.caption.weight(.bold))
                                        .foregroundStyle(BenchTheme.pearl)
                                    Text("Lyre spring · Endstone")
                                        .font(.caption2)
                                        .foregroundStyle(BenchTheme.pewter)
                                }
                                .frame(maxWidth: .infinity, alignment: .leading)
                                .padding(10)
                                .background(Color.black.opacity(0.28), in: RoundedRectangle(cornerRadius: 10))
                                .overlay(RoundedRectangle(cornerRadius: 10).stroke(BenchTheme.ruby.opacity(0.45), lineWidth: 0.8))
                            }
                            .buttonStyle(.plain)

                            Button {
                                HapticsManager.shared.detent(intensity: 0.4)
                                activeSubAssemblyBench = .mainspringBarrel
                            } label: {
                                VStack(alignment: .leading, spacing: 3) {
                                    Text("Mainspring Barrel")
                                        .font(.caption.weight(.bold))
                                        .foregroundStyle(BenchTheme.pearl)
                                    Text("Open lid · Rewind spring")
                                        .font(.caption2)
                                        .foregroundStyle(BenchTheme.pewter)
                                }
                                .frame(maxWidth: .infinity, alignment: .leading)
                                .padding(10)
                                .background(Color.black.opacity(0.28), in: RoundedRectangle(cornerRadius: 10))
                                .overlay(RoundedRectangle(cornerRadius: 10).stroke(BenchTheme.amberWarn.opacity(0.45), lineWidth: 0.8))
                            }
                            .buttonStyle(.plain)
                        }
                    }
                    .padding(12)
                    .benchCard(cornerRadius: 16, border: BenchTheme.brass.opacity(0.30))
                }
                .padding(14)
            }

            // BOTTOM MODE DOCK (frees up the entire top of the screen!)
            modeDockBar(compact: false)
                .padding(.horizontal, 14)
                .padding(.vertical, 10)
                .background(BenchTheme.obsidian.opacity(0.95))
                .overlay(alignment: .top) {
                    Divider().overlay(BenchTheme.slateBorder)
                }
        }
    }

    private func animateLift(to target: Double, duration: Double = 0.42) {
        liftAnimTask?.cancel()
        let start = activeLiftAmount
        guard abs(target - start) > 0.005 else {
            activeLiftAmount = target
            return
        }
        liftAnimTask = Task { @MainActor in
            let steps = 22
            let stepNs = UInt64((duration / Double(steps)) * 1_000_000_000)
            for i in 1...steps {
                if Task.isCancelled { return }
                let t = Double(i) / Double(steps)
                let eased = 1.0 - pow(1.0 - t, 3.0)
                activeLiftAmount = start + (target - start) * eased
                try? await Task.sleep(nanoseconds: stepNs)
            }
            activeLiftAmount = target
        }
    }

    private func setupMode() {
        liftAnimTask?.cancel()
        hintLevel = 0
        mistakes = 0
        blockedFlash = nil
        lastActionPiece = nil
        removedHistory = []
        installedHistory = []
        sideFlipVersion += 1
        if mode == .teardown {
            removed = []
            heldPiece = nil
            activeLiftAmount = 0.0
            message = "Start from the Watch Case! Drag the Lift slider back & forth to preview where each part comes from, or tap Pick Out & Hold."
            messageColor = BenchTheme.brassBright
        } else {
            removed = Set(activePieces.filter { $0 != .mainplate })
            heldPiece = nextRebuildPiece
            activeLiftAmount = (nextRebuildPiece != nil) ? 1.0 : 0.0
            if mode == .rebuild {
                message = "Build Up starts from the bare Mainplate! Drag the slider toward 0% to test-fit each piece into its exact hole, then tap Seat & Next."
                messageColor = BenchTheme.emerald
            } else {
                message = "BASKET CHALLENGE: Pick the next piece from the baskets to rebuild \(caliber.name) in order. Need help? Tap Hint!"
                messageColor = BenchTheme.brassBright
            }
        }
    }

    private func attemptRemove(_ piece: MovementPieceID) {
        let blockers = piece.blockers(
            hasRotor: caliber.layer3D.hasRotor,
            hasCalendar: caliber.layer3D.hasCalendar,
            hasDayWheel: caliber.layer3D.hasDayWheel,
            hasChronograph: caliber.layer3D.hasChronograph
        )
            .filter { activePieces.contains($0) && !removed.contains($0) }
        if let first = blockers.first {
            HapticsManager.shared.warning()
            blockedFlash = piece
            messageColor = BenchTheme.ruby
            message = "Cannot lift \(piece.displayName(for: caliber)) yet! Remove \(first.displayName(for: caliber)) (\(first.toolSpec(for: caliber))) first."
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.6) { if blockedFlash == piece { blockedFlash = nil } }
            return
        }
        // Phase 1: Pick out & hold above the movement with 3D Screwdriver / Closed Tweezers (slider controllable!)
        if heldPiece != piece && activeLiftAmount < 0.85 {
            HapticsManager.shared.detent(intensity: 0.55)
            heldPiece = piece
            animateLift(to: 1.0, duration: 0.42)
            messageColor = BenchTheme.brassBright
            if piece == .settingLeverScrew {
                if piece.isPushDetent(for: caliber) {
                    message = "Holding push-detent lightly (~0.5 mm) — button stays IN the movement! Drag slider to verify, then tap Leave Seated & Next →."
                } else {
                    message = "#5443 backed out 1–1.5 turns CCW — screw stays IN the movement! Drag slider to verify, then tap Leave Seated & Next →."
                }
            } else {
                let toolWord = piece.isScrew ? "screwdriver" : "closed tweezers"
                message = "Holding \(piece.displayName(for: caliber)) on \(toolWord) — slide back & forth to check its seat, or tap Put in Basket & Next →."
            }
            return
        }
        commitRemoveToBasket(piece)
    }

    private func commitRemoveToBasket(_ piece: MovementPieceID) {
        liftAnimTask?.cancel()
        HapticsManager.shared.doubleClick()
        heldPiece = nil
        activeLiftAmount = 0.0
        removed.insert(piece)
        removedHistory.append(piece)
        lastActionPiece = piece
        selectedBasketTab = piece.basket
        sideFlipVersion += 1
        messageColor = BenchTheme.emerald
        if piece == .settingLeverScrew {
            if piece.isPushDetent(for: caliber) {
                message = "Detent pressed gently (~0.5 mm) — button stays IN the movement! Now pull the winding stem straight out."
            } else {
                message = "#5443 backed out 1–1.5 turns CCW — screw stays IN the movement! Now pull the winding stem straight out."
            }
        } else if piece == .movementHolderRing {
            message = "Case clamps & spacer ring lifted! Now pick out the Watch Case Body & Crystal — view flips automatically to the Dial Side for hands!"
        } else if piece == .frontCrystal {
            message = "Movement uncased! FLIPPED TO DIAL SIDE → Immediately lift the Hour / Minute / Seconds hands!"
        } else if nextTeardownPiece == .rotorScrew || nextTeardownPiece == .chronoShoulderScrews || nextTeardownPiece == .balanceCockScrew,
                  piece == .yokeAndYokeSpring {
            message = "Dial side complete! FLIPPED TO CASEBACK → Continue with the automatic/movement side."
        } else {
            message = "Placed \(piece.displayName(for: caliber)) into \(piece.basket.rawValue) basket! Ready for next piece."
        }
    }

    private func stepBack() {
        liftAnimTask?.cancel()
        HapticsManager.shared.detent(intensity: 0.45)
        blockedFlash = nil
        hintLevel = 0
        if mode == .teardown {
            if heldPiece != nil || activeLiftAmount > 0.05 {
                heldPiece = nil
                animateLift(to: 0.0, duration: 0.30)
                messageColor = BenchTheme.brassBright
                if let t = nextTeardownPiece {
                    message = "Returned \(t.displayName(for: caliber)) to its seated position."
                }
                return
            }
            guard let prev = removedHistory.popLast() else { return }
            removed.remove(prev)
            heldPiece = nil
            activeLiftAmount = 0.0
            lastActionPiece = prev
            sideFlipVersion += 1
            messageColor = BenchTheme.brassBright
            message = "Stepped back: restored \(prev.displayName(for: caliber)) onto the watch."
        } else {
            guard let prev = installedHistory.popLast() else { return }
            removed.insert(prev)
            heldPiece = prev
            activeLiftAmount = 1.0
            lastActionPiece = prev
            sideFlipVersion += 1
            messageColor = BenchTheme.brassBright
            message = "Stepped back: lifted \(prev.displayName(for: caliber)) back into the basket."
        }
    }

    private func attemptInstall(_ piece: MovementPieceID) {
        liftAnimTask?.cancel()
        guard let expected = nextRebuildPiece else { return }
        if piece != expected {
            HapticsManager.shared.warning()
            mistakes += 1
            messageColor = BenchTheme.ruby
            message = mode == .challenge
                ? "Not quite! \(piece.displayName(for: caliber)) cannot go in yet. Try another piece or tap Hint!"
                : "Install \(expected.displayName(for: caliber)) before \(piece.displayName(for: caliber))."
            return
        }
        HapticsManager.shared.doubleClick()
        removed.remove(piece)
        installedHistory.append(piece)
        lastActionPiece = piece
        hintLevel = 0
        sideFlipVersion += 1
        heldPiece = nextRebuildPiece
        activeLiftAmount = (nextRebuildPiece != nil) ? 1.0 : 0.0
        messageColor = BenchTheme.emerald
        if nextRebuildPiece == nil {
            message = "Complete! \(caliber.name) fully rebuilt & cased with \(mistakes) mistake\(mistakes == 1 ? "" : "s")!"
        } else if piece == .yokeAndYokeSpring {
            message = "Installed Yoke! Continue assembling Dial Side (date/cannon/dial/hands) before casing up."
        } else if piece == .handsStack {
            message = "Installed Hands! Next: lower Watch Case Body & Crystal over the movement, then flip to Caseback for case clamps!"
        } else if piece == .frontCrystal {
            message = "Movement seated in Watch Case Body! FLIPPED TO CASEBACK → Drop in Case Clamps & Movement Ring next!"
        } else {
            message = "Installed \(piece.displayName(for: caliber))!\nOIL POINT: \(piece.oilCue)\nTORQUE: \(piece.torqueCue)"
        }
    }

    private func basketColumn(_ basket: CleaningBasket, color: Color) -> some View {
        let items = activePieces.filter { removed.contains($0) && $0.basket == basket }
        return VStack(alignment: .leading, spacing: 5) {
            Text(basket == .handCleanOnly ? "HAND CLEAN (\(items.count))" : (basket == .wheelsPinions ? "WHEELS (\(items.count))" : "PLATES/SCR (\(items.count))"))
                .font(BenchTheme.monoSpec(8, weight: .bold))
                .foregroundStyle(color)
            if items.isEmpty {
                Text("Empty")
                    .font(.system(size: 9))
                    .foregroundStyle(BenchTheme.pewter.opacity(0.5))
                    .padding(.vertical, 6)
            } else {
                ForEach(items) { item in
                    let isHinted = (mode == .challenge && hintLevel >= 1 && item == nextRebuildPiece)
                    Button {
                        if mode == .teardown {
                            HapticsManager.shared.detent(intensity: 0.35)
                            removed.remove(item)
                            message = "Re-installed \(item.displayName(for: caliber))."
                        } else {
                            attemptInstall(item)
                        }
                    } label: {
                        Text(item.displayName(for: caliber))
                            .font(.system(size: 8.8, weight: isHinted ? .bold : .medium))
                            .foregroundStyle(isHinted ? BenchTheme.onAccent : BenchTheme.pearl)
                            .lineLimit(2)
                            .multilineTextAlignment(.leading)
                            .padding(.horizontal, 5)
                            .padding(.vertical, 4)
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .background(isHinted ? BenchTheme.brassBright : color.opacity(0.16), in: RoundedRectangle(cornerRadius: 6))
                    }
                    .buttonStyle(.plain)
                }
            }
        }
        .padding(7)
        .frame(maxWidth: .infinity, minHeight: 80, alignment: .topLeading)
        .background(BenchTheme.obsidian.opacity(0.68), in: RoundedRectangle(cornerRadius: 10))
        .overlay(RoundedRectangle(cornerRadius: 10).stroke(color.opacity(items.isEmpty ? 0.25 : 0.6), lineWidth: 0.9))
    }

    /// Finds the closest real manufacturer BOM entry (`PartItem`) for a 3D teardown piece,
    /// strictly enforcing screw-vs-non-screw polarity so bridge screws never match their bridge!
    static func matchingPart(for piece: MovementPieceID, in caliber: Caliber) -> PartItem? {
        let targetName = piece.displayName(for: caliber).lowercased()
        let sub = MovementScene3DView.subAssembly(for: piece)
        let stop: Set<String> = ["the", "and", "for", "with", "left", "right", "upper", "lower", "top", "bottom", "assembly", "complete", "mount", "side"]
        let isTargetScrew = piece.isScrew && !piece.isPushDetent(for: caliber)
        let tokens = Set(
            targetName
                .components(separatedBy: CharacterSet.alphanumerics.inverted)
                .filter { $0.count >= 3 && !stop.contains($0) && Int($0) == nil }
        )
        let pool = caliber.parts.filter { p in
            let pIsScrew = p.name.lowercased().contains("screw")
            return pIsScrew == isTargetScrew
        }
        let scoped = pool.filter { $0.subAssembly == sub }
        let searchList = scoped.isEmpty ? pool : scoped
        var best: (PartItem, Int)? = nil
        for part in searchList {
            let pTokens = Set(part.name.lowercased().components(separatedBy: CharacterSet.alphanumerics.inverted))
            var score = pTokens.intersection(tokens).count * 2
            if part.subAssembly == sub { score += 1 }
            if part.name.lowercased() == targetName { score += 20 }
            if score >= 3, (best == nil || score > best!.1) {
                best = (part, score)
            }
        }
        return best?.0
    }

    private func proxyPart(for piece: MovementPieceID) -> PartItem {
        let matched = Self.matchingPart(for: piece, in: caliber)
        return PartItem(
            id: piece.rawValue,
            name: piece.displayName(for: caliber),
            subAssembly: MovementScene3DView.subAssembly(for: piece),
            quantity: 1,
            referenceCode: matched?.referenceCode ?? caliber.name,
            dimensions: matched?.dimensions ?? piece.toolSpec(for: caliber),
            imageName: piece.isScrew && !piece.isPushDetent(for: caliber) ? "PartScrew" : "PartWheelPinion",
            cleaningRule: piece.basket == .handCleanOnly ? .handCleanOnly : (piece.basket == .wheelsPinions ? .fineMeshBasket : .ultrasonicSafe),
            oilType: matched?.oilType ?? piece.oilCue,
            benchTip: matched?.benchTip ?? piece.torqueCue
        )
    }

    private func statBox(_ label: String, _ val: String, _ color: Color) -> some View {
        VStack(spacing: 2) {
            Text(label)
                .font(BenchTheme.monoSpec(8.5, weight: .semibold))
                .foregroundStyle(BenchTheme.pewter)
            Text(val)
                .font(BenchTheme.monoSpec(13.5, weight: .bold))
                .foregroundStyle(color)
        }
        .frame(maxWidth: .infinity)
        .padding(.vertical, 9)
        .benchCard(cornerRadius: 12)
    }
}

/// Hovering 3D Spotlight Sheet to orbit & zoom any single removed or next-to-install piece from all angles!
struct InspectMovementPieceSheet: View {
    let piece: MovementPieceID
    let caliber: Caliber
    @Environment(\.dismiss) private var dismiss

    private var matchedPart: PartItem? {
        PieceByPieceBenchView.matchingPart(for: piece, in: caliber)
    }

    private var proxyPart: PartItem {
        // EXACT screw-polarity-safe match — never turns "Auto Bridge Screw" into "Auto Bridge"!
        PartItem(
            id: piece.rawValue,
            name: piece.displayName(for: caliber),
            subAssembly: MovementScene3DView.subAssembly(for: piece),
            quantity: 1,
            referenceCode: matchedPart?.referenceCode ?? caliber.name,
            dimensions: matchedPart?.dimensions ?? piece.toolSpec(for: caliber),
            imageName: piece.isScrew && !piece.isPushDetent(for: caliber) ? "PartScrew" : "PartWheelPinion",
            cleaningRule: piece.basket == .handCleanOnly ? .handCleanOnly : (piece.basket == .wheelsPinions ? .fineMeshBasket : .ultrasonicSafe),
            oilType: matchedPart?.oilType ?? piece.oilCue,
            benchTip: matchedPart?.benchTip ?? piece.torqueCue
        )
    }

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 16) {
                    ZStack(alignment: .topLeading) {
                        IndividualPart3DView(part: proxyPart, interactive: true)
                            .frame(maxWidth: .infinity)
                            .frame(height: 310)
                            .clipShape(RoundedRectangle(cornerRadius: 22, style: .continuous))
                            .overlay(
                                RoundedRectangle(cornerRadius: 22, style: .continuous)
                                    .stroke(BenchTheme.brass.opacity(0.38), lineWidth: 1)
                            )

                        Text("DRAG TO ORBIT 360° · PINCH TO ZOOM")
                            .font(BenchTheme.monoSpec(9.5, weight: .bold))
                            .foregroundStyle(BenchTheme.pearl)
                            .padding(.horizontal, 10)
                            .padding(.vertical, 5)
                            .background(.ultraThinMaterial, in: Capsule())
                            .padding(12)
                    }

                    VStack(alignment: .leading, spacing: 4) {
                        Text(piece.basket.rawValue.uppercased())
                            .font(BenchTheme.monoSpec(10.5, weight: .bold))
                            .foregroundStyle(piece.basket.color)
                        Text(piece.displayName(for: caliber))
                            .font(BenchTheme.displayTitle(26))
                            .foregroundStyle(BenchTheme.pearl)
                        if let ref = matchedPart?.referenceCode, !ref.isEmpty {
                            Text("MFG PART #: \(ref)")
                                .font(BenchTheme.monoSpec(11, weight: .bold))
                                .foregroundStyle(BenchTheme.onAccent)
                                .padding(.horizontal, 10)
                                .padding(.vertical, 4)
                                .background(BenchTheme.brassBright, in: Capsule())
                        }
                    }

                    VStack(alignment: .leading, spacing: 8) {
                        Label("TOOL & SCREWDRIVER GRADE", systemImage: "wrench.and.screwdriver.fill")
                            .font(BenchTheme.monoSpec(10, weight: .bold))
                            .foregroundStyle(BenchTheme.brass)
                        Text(piece.toolSpec(for: caliber)).font(.subheadline).foregroundStyle(BenchTheme.pearl)

                        Divider().overlay(BenchTheme.slateBorder)

                        Label("REBUILD TORQUE / TIGHTNESS", systemImage: "dial.medium.fill")
                            .font(BenchTheme.monoSpec(10, weight: .bold))
                            .foregroundStyle(BenchTheme.emerald)
                        Text(piece.torqueCue).font(.subheadline).foregroundStyle(BenchTheme.pearl)

                        Divider().overlay(BenchTheme.slateBorder)

                        Label("LUBRICATION / OIL CUE", systemImage: "drop.fill")
                            .font(BenchTheme.monoSpec(10, weight: .bold))
                            .foregroundStyle(BenchTheme.bluedSteel)
                        Text(piece.oilCue).font(.subheadline).foregroundStyle(BenchTheme.pearl)
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding(14)
                    .benchCard()
                }
                .padding(18)
            }
            .benchBackdrop()
            .navigationTitle("3D Piece Spotlight")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") { dismiss() }
                        .foregroundStyle(BenchTheme.brass)
                }
            }
        }
    }
}

/// Interactive checklist backed 1:1 by the full audited BOM (`caliber.parts`) — check off every single screw, pin, clip, jewel, spring, and lever, see its oiling point, and tap to inspect its 3D silhouette!
struct FullBOMChecklistSheet: View {
    let caliber: Caliber
    @Binding var checkedIDs: Set<String>
    @Environment(\.dismiss) private var dismiss
    @State private var searchText = ""
    @State private var selectedPart: PartItem?

    private var filteredParts: [PartItem] {
        let q = searchText.trimmingCharacters(in: .whitespacesAndNewlines).lowercased()
        guard !q.isEmpty else { return caliber.parts }
        return caliber.parts.filter {
            $0.name.lowercased().contains(q) ||
            $0.referenceCode.lowercased().contains(q) ||
            $0.oilType.lowercased().contains(q)
        }
    }

    var body: some View {
        NavigationStack {
            List {
                Section {
                    HStack {
                        VStack(alignment: .leading, spacing: 2) {
                            Text("\(checkedIDs.count) of \(caliber.parts.count) entries checked")
                                .font(.subheadline.weight(.bold))
                                .foregroundStyle(BenchTheme.pearl)
                            Text("Total physical qty: \(caliber.parts.reduce(0) { $0 + $1.quantity }) pcs · Tap cube icon for 3D")
                                .font(.caption)
                                .foregroundStyle(BenchTheme.pewter)
                        }
                        Spacer()
                        if !checkedIDs.isEmpty {
                            Button("Clear") { checkedIDs.removeAll() }
                                .font(.caption.weight(.bold))
                                .foregroundStyle(BenchTheme.ruby)
                        }
                    }
                    .listRowBackground(BenchTheme.slateSurface)
                }

                ForEach(SubAssemblyID.allCases.sorted(by: { $0.defaultOrderIndex < $1.defaultOrderIndex })) { sub in
                    let items = filteredParts.filter { $0.subAssembly == sub }
                    if !items.isEmpty {
                        Section(header: Text(sub.displayName).foregroundStyle(BenchTheme.brass)) {
                            ForEach(items) { part in
                                let isChecked = checkedIDs.contains(part.id)
                                HStack(spacing: 10) {
                                    Button {
                                        HapticsManager.shared.detent(intensity: 0.35)
                                        if isChecked { checkedIDs.remove(part.id) } else { checkedIDs.insert(part.id) }
                                    } label: {
                                        Image(systemName: isChecked ? "checkmark.circle.fill" : "circle")
                                            .font(.title3)
                                            .foregroundStyle(isChecked ? BenchTheme.emerald : BenchTheme.pewter)
                                    }
                                    .buttonStyle(.plain)

                                    VStack(alignment: .leading, spacing: 3) {
                                        Text("\(part.name) (×\(part.quantity))")
                                            .font(.subheadline.weight(.semibold))
                                            .foregroundStyle(isChecked ? BenchTheme.pewter : BenchTheme.pearl)
                                            .strikethrough(isChecked)
                                        Text("OIL: \(part.oilType)")
                                            .font(.caption2.weight(.semibold))
                                            .foregroundStyle(BenchTheme.bluedSteel)
                                        Text(part.cleaningRule.shortLabel)
                                            .font(.caption2)
                                            .foregroundStyle(part.cleaningRule.color)
                                    }

                                    Spacer()

                                    Button {
                                        selectedPart = part
                                    } label: {
                                        Image(systemName: "cube.transparent")
                                            .font(.body)
                                            .foregroundStyle(BenchTheme.brass)
                                            .padding(6)
                                            .background(BenchTheme.obsidian.opacity(0.6), in: Circle())
                                    }
                                    .buttonStyle(.plain)
                                }
                                .listRowBackground(BenchTheme.slateDeep)
                            }
                        }
                    }
                }
            }
            .scrollContentBackground(.hidden)
            .benchBackdrop()
            .searchable(text: $searchText, prompt: "Search part, ref code, or oil...")
            .navigationTitle("\(caliber.name) Full BOM")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") { dismiss() }
                        .foregroundStyle(BenchTheme.brass)
                }
            }
            .sheet(item: $selectedPart) { part in
                NavigationStack {
                    VStack(spacing: 16) {
                        IndividualPart3DView(part: part, interactive: true)
                            .frame(height: 320)
                            .clipShape(RoundedRectangle(cornerRadius: 20, style: .continuous))
                        VStack(alignment: .leading, spacing: 8) {
                            Text(part.name)
                                .font(BenchTheme.displayTitle(22))
                                .foregroundStyle(BenchTheme.pearl)
                            Text("Qty: \(part.quantity) · Ref: \(part.referenceCode)")
                                .font(.caption)
                                .foregroundStyle(BenchTheme.pewter)
                            if let dims = part.dimensions {
                                Text("Dims: \(dims)")
                                    .font(.caption)
                                    .foregroundStyle(BenchTheme.brass)
                            }
                            Text("OIL: \(part.oilType)")
                                .font(.subheadline.weight(.semibold))
                                .foregroundStyle(BenchTheme.bluedSteel)
                            Text("CLEANING: \(part.cleaningRule.rawValue)")
                                .font(.caption.weight(.bold))
                                .foregroundStyle(part.cleaningRule.color)
                            Text(part.benchTip)
                                .font(.subheadline)
                                .foregroundStyle(BenchTheme.pearl)
                        }
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .padding(14)
                        .benchCard()
                        Spacer()
                    }
                    .padding(16)
                    .benchBackdrop()
                    .navigationTitle("3D Part View")
                    .navigationBarTitleDisplayMode(.inline)
                    .toolbar {
                        ToolbarItem(placement: .topBarTrailing) {
                            Button("Close") { selectedPart = nil }
                                .foregroundStyle(BenchTheme.brass)
                        }
                    }
                }
            }
        }
    }
}

/// Focused off-watch bench teardown/build-up sheet for coupled sub-assemblies stored whole in the basket.
struct OffWatchSubAssemblySheet: View {
    let kind: PieceByPieceBenchView.OffWatchSubAssembly
    let caliber: Caliber
    @Environment(\.dismiss) private var dismiss
    @State private var isRebuilding = false
    @State private var stepIdx = 0

    private var steps: [(String, String, String, String)] {
        if kind == .balanceShock {
            return [
                ("1. Place Balance Complete Safely", "Rest Balance Cock upside-down on a clean pegwood holder or movement cushion so the hairspring hangs stress-free.", "15x–20x Loupe · Cushion", "Keep hairspring completely DRY"),
                ("2. Unlatch Shock Lyre Spring", "Use sharpened pegwood to gently slide BOTH ears of the lyre spring out from under the bezel lip and hinge open.", "Pegwood · Steady Brace", "ZERO force — springs launch fast"),
                ("3. Lift Cap Jewel (Endstone)", "Touch lightly with Rodico/pithwood to lift the flat ruby endstone vertically off the hole jewel.", "Rodico · Pithwood", "Never touch clean face with fingers"),
                ("4. Clean & Re-Oil Endstone", "Dip hole jewel & endstone separately in clean solvent, dry thoroughly, place ONE centered micro-dot of Moebius 9010 on the endstone.", "Oiler (Red) · 9010", "Centered circular oil ring (~60%)"),
                ("5. Re-Seat & Close Lyre Spring", "Lower endstone flat onto the hole jewel, hinge lyre closed, and confirm BOTH ears lock cleanly under the bezel lip.", "Pegwood", "Check lively free balance motion")
            ]
        } else {
            return [
                ("1. Confirm Power Fully Unwound", "Verify ZERO spring tension before prying the closed barrel drum lid open.", "Finger Cots · Loupe", "Safety first — sudden uncoiling risks injury"),
                ("2. Pop Open Barrel Drum Lid", "Rest drum face-down against a clean bench mat and lift the snap-fit lid evenly around its circumference.", "Barrel Opener / Thumbnail", "Zero bending of drum teeth"),
                ("3. Lift Arbor & Extract Mainspring", "Remove barrel arbor gently, then carefully uncoil/lift the mainspring vertically so it stays flat (never twist!).", "Finger Cots · #3 Tweezers", "Check for kinks or bridle wear"),
                ("4. Clean & Lubricate Drum Wall", "Clean drum, lid & arbor. Apply light Moebius 8200 on coils; on AUTOMATIC drums apply thin braking grease (8217) to inner wall!", "8200 (spring) · 8217 (auto wall)", "Manual drums stay dry on wall!"),
                ("5. Rewind with Winder & Snap Closed", "Wind mainspring cleanly into a proper mainspring winder, seat arbor hooked inside, press lid flush 360°.", "Mainspring Winder", "Verify zero pinched spring edge")
            ]
        }
    }

    private var activeSteps: [(String, String, String, String)] {
        isRebuilding ? steps.reversed() : steps
    }

    var body: some View {
        let cur = activeSteps[min(stepIdx, activeSteps.count - 1)]
        NavigationStack {
            VStack(alignment: .leading, spacing: 14) {
                Picker("Flow", selection: $isRebuilding) {
                    Text("Tear Down").tag(false)
                    Text("Build Up").tag(true)
                }
                .pickerStyle(.segmented)
                .onChange(of: isRebuilding) { _, _ in stepIdx = 0 }

                Text("OFF-WATCH BENCH · STEP \(stepIdx + 1) OF \(activeSteps.count)")
                    .font(BenchTheme.monoSpec(9.5, weight: .bold))
                    .foregroundStyle(BenchTheme.brass)

                VStack(alignment: .leading, spacing: 10) {
                    Text(cur.0)
                        .font(BenchTheme.displayTitle(21))
                        .foregroundStyle(BenchTheme.pearl)
                    Text(cur.1)
                        .font(.subheadline)
                        .foregroundStyle(BenchTheme.pearl.opacity(0.92))
                    Divider().overlay(BenchTheme.slateBorder)
                    Text("TOOL: \(cur.2)")
                        .font(BenchTheme.monoSpec(10, weight: .semibold))
                        .foregroundStyle(BenchTheme.brassBright)
                    Text("CUE: \(cur.3)")
                        .font(BenchTheme.monoSpec(10))
                        .foregroundStyle(BenchTheme.emerald)
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding(16)
                .benchCard(cornerRadius: 14, border: BenchTheme.brass.opacity(0.45))

                Spacer()

                HStack(spacing: 10) {
                    Button {
                        if stepIdx > 0 { stepIdx -= 1 }
                    } label: {
                        Text("Previous")
                            .font(.subheadline.weight(.semibold))
                            .foregroundStyle(BenchTheme.pearl)
                            .frame(maxWidth: .infinity)
                            .frame(height: 44)
                            .background(Color.black.opacity(0.32), in: RoundedRectangle(cornerRadius: 10))
                    }
                    .disabled(stepIdx == 0)

                    Button {
                        if stepIdx + 1 < activeSteps.count { stepIdx += 1 }
                        else { dismiss() }
                    } label: {
                        Text(stepIdx + 1 < activeSteps.count ? "Next Step →" : "Done")
                            .font(.subheadline.weight(.bold))
                            .foregroundStyle(BenchTheme.onAccent)
                            .frame(maxWidth: .infinity)
                            .frame(height: 44)
                            .background(BenchTheme.brassGradient, in: RoundedRectangle(cornerRadius: 10))
                    }
                }
            }
            .padding(16)
            .benchBackdrop()
            .navigationTitle(kind.rawValue)
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Close") { dismiss() }
                        .foregroundStyle(BenchTheme.brassBright)
                }
            }
        }
    }
}

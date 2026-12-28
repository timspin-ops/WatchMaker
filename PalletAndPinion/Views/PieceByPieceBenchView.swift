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
    let onTapPiece: (MovementPieceID) -> Void

    func makeCoordinator() -> Coordinator { Coordinator(self) }

    func makeUIView(context: Context) -> SCNView {
        let v = SCNView()
        v.backgroundColor = UIColor(red: 0.055, green: 0.062, blue: 0.074, alpha: 1.0)
        v.antialiasingMode = .multisampling4X
        v.autoenablesDefaultLighting = false
        v.allowsCameraControl = true
        v.defaultCameraController.interactionMode = .orbitTurntable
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
        context.coordinator.sync(removed: removedPieces, hovering: hoveringPiece, highlight: activeHighlight, blocked: blockedFlash, animated: false)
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
        context.coordinator.sync(removed: removedPieces, hovering: hoveringPiece, highlight: activeHighlight, blocked: blockedFlash, animated: true)
    }

    final class Coordinator: NSObject, UIGestureRecognizerDelegate {
        var parent: PieceByPiece3DView
        weak var scnView: SCNView?
        var currentCaliberID = ""
        var pieceNodes: [MovementPieceID: SCNNode] = [:]
        var baseY: [MovementPieceID: Float] = [:]
        var nodePieceMap: [ObjectIdentifier: MovementPieceID] = [:]
        private var lastRemovedSet: Set<MovementPieceID> = []
        private var lastFocusedPiece: MovementPieceID?
        private var beaconNode: SCNNode?

        init(_ parent: PieceByPiece3DView) {
            self.parent = parent
            self.currentCaliberID = parent.caliber.id
        }

        // CRITICAL FIX: Allows tap hit-testing to work seamlessly alongside SCNCameraControl orbit/zoom!
        func gestureRecognizer(_ g: UIGestureRecognizer, shouldRecognizeSimultaneouslyWith o: UIGestureRecognizer) -> Bool {
            true
        }

        func sync(removed: Set<MovementPieceID>, hovering: MovementPieceID?, highlight: MovementPieceID?, blocked: MovementPieceID?, animated: Bool) {
            let newlyRemoved = removed.subtracting(lastRemovedSet)
            let newlyAdded = lastRemovedSet.subtracting(removed)
            lastRemovedSet = removed

            for (id, node) in pieceNodes {
                let by = baseY[id] ?? 0
                if hovering == id {
                    // HOLD IN 3D SPACE right between the watch & basket so user can orbit/zoom/inspect as long as they want!
                    node.removeAction(forKey: "pulse")
                    let isDialSide = (id == .handsStack || id == .watchDial || id == .dateRing || id == .frontCrystal)
                    let hoverY = by + (isDialSide ? -1.45 : 1.55)
                    SCNTransaction.begin()
                    SCNTransaction.animationDuration = 0.55
                    SCNTransaction.animationTimingFunction = CAMediaTimingFunction(name: .easeInEaseOut)
                    node.position.y = hoverY
                    node.opacity = 1.0
                    SCNTransaction.commit()
                    continue
                }
                if removed.contains(id) {
                    if animated && newlyRemoved.contains(id) {
                        node.removeAction(forKey: "pulse")
                        let isDialSide = (id == .handsStack || id == .watchDial || id == .dateRing)
                        let liftDelta: CGFloat = isDialSide ? -2.2 : 2.5
                        let lift = SCNAction.moveBy(x: 0, y: liftDelta, z: 0, duration: 0.65)
                        lift.timingMode = .easeInEaseOut
                        let fade = SCNAction.fadeOut(duration: 0.35)
                        if id.isScrew || id == .caseBackPlate {
                            let unscrew = SCNAction.rotateBy(x: 0, y: CGFloat.pi * 2, z: 0, duration: 0.55)
                            unscrew.timingMode = .easeInEaseOut
                            node.runAction(.sequence([.group([unscrew, lift]), fade]))
                        } else {
                            node.runAction(.sequence([lift, fade]))
                        }
                    } else if !animated {
                        node.position.y = by + (id == .handsStack || id == .watchDial || id == .dateRing ? -2.2 : 2.5)
                        node.opacity = 0.0
                    }
                } else {
                    node.removeAction(forKey: "pulse")
                    if animated && newlyAdded.contains(id) {
                        // Animate piece dropping back in (CW tighten for screws/caseback!)
                        let isDialSide = (id == .handsStack || id == .watchDial || id == .dateRing)
                        node.position.y = by + (isDialSide ? -1.8 : 2.0)
                        node.opacity = 0.0
                        let drop = SCNAction.move(to: SCNVector3(node.position.x, by, node.position.z), duration: 0.62)
                        drop.timingMode = .easeInEaseOut
                        let fadeIn = SCNAction.fadeIn(duration: 0.25)
                        if id.isScrew || id == .caseBackPlate {
                            let tighten = SCNAction.rotateBy(x: 0, y: -CGFloat.pi * 2, z: 0, duration: 0.58)
                            node.runAction(.group([drop, fadeIn, tighten]))
                        } else {
                            node.runAction(.group([drop, fadeIn]))
                        }
                    } else {
                        SCNTransaction.begin()
                        SCNTransaction.animationDuration = animated ? 0.32 : 0.0
                        node.position.y = by
                        node.opacity = (blocked == id) ? 0.42 : 1.0
                        SCNTransaction.commit()
                    }
                }
            }

            // UNMISTAKABLE glowing champagne-gold halo beacon ring around the next active piece / target seat!
            beaconNode?.removeFromParentNode()
            if let focus = highlight, let target = pieceNodes[focus], let scene = scnView?.scene {
                let halo = SCNNode(geometry: SCNTorus(ringRadius: focus.isScrew ? 0.20 : 0.52, pipeRadius: 0.025))
                let hMat = SCNMaterial()
                hMat.lightingModel = .constant
                hMat.diffuse.contents = UIColor(red: 1.0, green: 0.84, blue: 0.34, alpha: 0.95)
                halo.geometry?.materials = [hMat]
                let wp = target.worldPosition
                halo.position = SCNVector3(wp.x, baseY[focus] ?? wp.y, wp.z)
                let pUp = SCNAction.scale(to: 1.24, duration: 0.52); pUp.timingMode = .easeInEaseOut
                let pDn = SCNAction.scale(to: 0.90, duration: 0.52); pDn.timingMode = .easeInEaseOut
                halo.runAction(.repeatForever(.sequence([pUp, pDn])))
                scene.rootNode.addChildNode(halo)
                beaconNode = halo
            }

            // Auto-orbit camera to best view angle when step changes
            if animated, let focus = highlight, focus != lastFocusedPiece, let cam = scnView?.pointOfView {
                lastFocusedPiece = focus
                let targetPos: SCNVector3 = {
                    if focus == .handsStack || focus == .watchDial || focus == .dateRing || focus == .settingLeverScrew {
                        return SCNVector3(0, -4.4, 5.4)
                    }
                    if focus == .windingStem {
                        return SCNVector3(5.6, 1.4, 2.2)
                    }
                    return SCNVector3(0, 4.3, 6.2)
                }()
                SCNTransaction.begin()
                SCNTransaction.animationDuration = 0.60
                SCNTransaction.animationTimingFunction = CAMediaTimingFunction(name: .easeInEaseOut)
                cam.position = targetPos
                cam.look(at: SCNVector3(0, 0.15, 0))
                SCNTransaction.commit()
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

    @State private var mode: BenchActionMode = .teardown
    @State private var removed: Set<MovementPieceID> = []
    @State private var blockedFlash: MovementPieceID?
    @State private var message: String = "Tap the glowing piece/screw directly on the 3D watch (or press Animate Next)."
    @State private var messageColor: Color = BenchTheme.brassBright
    @State private var hintLevel: Int = 0 // 0=hidden, 1=show which piece in basket, 2=highlight exact 3D placement beacon!
    @State private var mistakes: Int = 0
    @State private var lastActionPiece: MovementPieceID?
    @State private var hoveringPiece: MovementPieceID?
    @State private var inspectingPiece: MovementPieceID?
    @State private var includeCrystal: Bool = false
    @State private var selectedBasketTab: CleaningBasket = .platesBridges

    private var activePieces: [MovementPieceID] {
        MovementPieceID.allCases.filter { p in
            if !caliber.layer3D.hasRotor && [.rotorScrew, .rotor, .autoBridgeScrew1, .autoBridgeScrew2, .autoBridge].contains(p) {
                return false
            }
            if !caliber.layer3D.hasCalendar && p == .dateRing {
                return false
            }
            if !includeCrystal && p == .frontCrystal {
                return false
            }
            return true
        }
    }

    private var nextTeardownPiece: MovementPieceID? {
        activePieces.first { piece in
            !removed.contains(piece) &&
            piece != .mainplate &&
            piece.blockers(hasRotor: caliber.layer3D.hasRotor, hasCalendar: caliber.layer3D.hasCalendar)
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
        ScrollView {
            VStack(alignment: .leading, spacing: 14) {
                // Mode Selector: Teardown | Rebuild (Tear Up) | Basket Challenge
                Picker("Mode", selection: $mode) {
                    ForEach(BenchActionMode.allCases) { m in
                        Text(m.rawValue).tag(m)
                    }
                }
                .pickerStyle(.segmented)
                .onChange(of: mode) { _, _ in setupMode() }

                Toggle(isOn: $includeCrystal) {
                    Text("Include Front Sapphire Crystal (optional)")
                        .font(.caption.weight(.semibold))
                        .foregroundStyle(BenchTheme.pewter)
                }
                .tint(BenchTheme.brass)
                .onChange(of: includeCrystal) { _, _ in setupMode() }

                // Live Progress
                HStack(spacing: 10) {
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

                // 3D Stage + Controls
                VStack(spacing: 8) {
                    HStack {
                        Text("TAP 3D PIECE · ORBIT · PINCH TO ZOOM")
                            .font(BenchTheme.monoSpec(9.5, weight: .bold))
                            .foregroundStyle(BenchTheme.pearl)
                            .padding(.horizontal, 10)
                            .padding(.vertical, 5)
                            .background(BenchTheme.slateSurface, in: Capsule())

                        Spacer()

                        Button {
                            HapticsManager.shared.detent(intensity: 0.5)
                            setupMode()
                        } label: {
                            Label("Reset", systemImage: "arrow.counterclockwise")
                                .font(BenchTheme.monoSpec(10, weight: .bold))
                                .foregroundStyle(BenchTheme.obsidian)
                                .padding(.horizontal, 10)
                                .padding(.vertical, 5)
                                .background(BenchTheme.brass, in: Capsule())
                        }
                    }

                    PieceByPiece3DView(
                        caliber: caliber,
                        removedPieces: removed,
                        hoveringPiece: hoveringPiece,
                        activeHighlight: hoveringPiece ?? currentActiveTarget,
                        blockedFlash: blockedFlash,
                        onTapPiece: { piece in
                            if mode == .teardown { attemptRemove(piece) }
                        }
                    )
                    .frame(height: 330)
                    .clipShape(RoundedRectangle(cornerRadius: 22, style: .continuous))
                    .overlay(
                        RoundedRectangle(cornerRadius: 22, style: .continuous)
                            .stroke(BenchTheme.brass.opacity(0.32), lineWidth: 1)
                    )

                    HStack(spacing: 10) {
                        if let hovered = hoveringPiece {
                            Button {
                                HapticsManager.shared.doubleClick()
                                removed.insert(hovered)
                                lastActionPiece = hovered
                                hoveringPiece = nil
                                messageColor = BenchTheme.emerald
                                message = "Dropped \(hovered.displayName) into \(hovered.basket.rawValue) basket."
                            } label: {
                                Label("Drop into Basket", systemImage: "tray.and.arrow.down.fill")
                                    .font(.subheadline.weight(.semibold))
                                    .foregroundStyle(BenchTheme.obsidian)
                                    .frame(maxWidth: .infinity)
                                    .frame(height: 44)
                                    .background(BenchTheme.emerald, in: RoundedRectangle(cornerRadius: 12))
                            }
                            Button {
                                inspectingPiece = hovered
                            } label: {
                                Label("3D Inspect", systemImage: "cube.transparent")
                                    .font(.subheadline.weight(.semibold))
                                    .foregroundStyle(BenchTheme.pearl)
                                    .frame(width: 118, height: 44)
                                    .background(BenchTheme.slateSurface, in: RoundedRectangle(cornerRadius: 12))
                            }
                        } else if mode == .challenge {
                            Button {
                                HapticsManager.shared.detent(intensity: 0.45)
                                hintLevel = min(hintLevel + 1, 2)
                                if let nxt = nextRebuildPiece {
                                    if hintLevel == 1 {
                                        message = "HINT 1: Pick up **\(nxt.displayName)** from the \(nxt.basket.rawValue) basket."
                                    } else {
                                        message = "HINT 2: Look at the pulsing gold ring on the 3D watch — place **\(nxt.displayName)** right there!"
                                    }
                                    messageColor = BenchTheme.brassBright
                                }
                            } label: {
                                Label(hintLevel == 0 ? "Hint: Which Piece?" : (hintLevel == 1 ? "Hint: Where On Watch?" : "Hint Active"), systemImage: "lightbulb.fill")
                                    .font(.subheadline.weight(.semibold))
                                    .foregroundStyle(BenchTheme.obsidian)
                                    .frame(maxWidth: .infinity)
                                    .frame(height: 44)
                                    .background(BenchTheme.brass, in: RoundedRectangle(cornerRadius: 12))
                            }
                        } else if let target = (mode == .teardown ? nextTeardownPiece : nextRebuildPiece) {
                            Button {
                                if mode == .teardown { attemptRemove(target) } else { attemptInstall(target) }
                            } label: {
                                Label(mode == .teardown ? "Animate Next: Remove \(target.displayName)" : "Animate Next: Install \(target.displayName)", systemImage: "play.fill")
                                    .font(.subheadline.weight(.semibold))
                                    .foregroundStyle(BenchTheme.obsidian)
                                    .lineLimit(1)
                                    .frame(maxWidth: .infinity)
                                    .frame(height: 44)
                                    .padding(.horizontal, 10)
                                    .background(mode == .teardown ? BenchTheme.brass : BenchTheme.emerald, in: RoundedRectangle(cornerRadius: 12))
                            }
                        }
                    }
                }

                // Bench Cue HUD (Exact Blade Grade, Torque & Oil!)
                VStack(alignment: .leading, spacing: 6) {
                    HStack {
                        Image(systemName: messageColor == BenchTheme.ruby ? "lock.fill" : "wrench.and.screwdriver.fill")
                            .foregroundStyle(messageColor)
                        Text(messageColor == BenchTheme.ruby ? "OUT OF SEQUENCE" : "WATCHMAKER BENCH CUE")
                            .font(BenchTheme.monoSpec(10, weight: .bold))
                            .foregroundStyle(messageColor)
                    }
                    Text(message)
                        .font(.subheadline)
                        .foregroundStyle(BenchTheme.pearl)

                    if let spotlight = (lastActionPiece ?? (mode != .challenge ? (mode == .teardown ? nextTeardownPiece : nextRebuildPiece) : nil)) {
                        Button {
                            HapticsManager.shared.detent(intensity: 0.45)
                            inspectingPiece = spotlight
                        } label: {
                            HStack(spacing: 12) {
                                // LIVE hovering 3D mini-preview — never vanishes off screen!
                                IndividualPart3DView(part: proxyPart(for: spotlight), interactive: false)
                                    .frame(width: 74, height: 74)
                                    .clipShape(RoundedRectangle(cornerRadius: 12, style: .continuous))
                                    .overlay(RoundedRectangle(cornerRadius: 12, style: .continuous).stroke(BenchTheme.brass.opacity(0.45), lineWidth: 0.9))

                                VStack(alignment: .leading, spacing: 3) {
                                    Text(lastActionPiece == spotlight ? "JUST REMOVED · IN 3D" : "NEXT PIECE · PREVIEW")
                                        .font(BenchTheme.monoSpec(9.5, weight: .bold))
                                        .foregroundStyle(BenchTheme.brass)
                                    Text(spotlight.displayName)
                                        .font(.subheadline.weight(.semibold))
                                        .foregroundStyle(BenchTheme.pearl)
                                        .multilineTextAlignment(.leading)
                                    Text("Tap to spin 360° & zoom")
                                        .font(.caption2)
                                        .foregroundStyle(BenchTheme.pewter)
                                }
                                Spacer()
                                Image(systemName: "arrow.up.left.and.arrow.down.right")
                                    .font(.caption)
                                    .foregroundStyle(BenchTheme.brass)
                            }
                            .padding(10)
                            .benchCard(cornerRadius: 14, border: BenchTheme.brass.opacity(0.45))
                        }
                        .buttonStyle(.plain)
                    }

                    if mode != .challenge, let piece = (mode == .teardown ? nextTeardownPiece : nextRebuildPiece) {
                        Divider().overlay(BenchTheme.slateBorder).padding(.vertical, 2)
                        Text("TOOL: \(piece.toolSpec)")
                            .font(BenchTheme.monoSpec(10.5, weight: .semibold))
                            .foregroundStyle(BenchTheme.brass)
                        Text("TORQUE: \(piece.torqueCue)")
                            .font(BenchTheme.monoSpec(10, weight: .medium))
                            .foregroundStyle(BenchTheme.emerald)
                        Text("OIL: \(piece.oilCue)")
                            .font(BenchTheme.monoSpec(10))
                            .foregroundStyle(BenchTheme.pewter)
                    }
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding(14)
                .benchCard(cornerRadius: 16, border: messageColor.opacity(0.45))

                // Readable Full-Width Tabbed Cleaning Baskets (zero tiny cramped text!)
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
                                    .foregroundStyle(active ? BenchTheme.obsidian : b.color)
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
                                            Text(item.displayName)
                                                .font(.subheadline.weight(.semibold))
                                                .foregroundStyle(isHinted ? BenchTheme.obsidian : BenchTheme.pearl)
                                            Text(item.toolSpec)
                                                .font(.caption2)
                                                .foregroundStyle(isHinted ? BenchTheme.obsidian.opacity(0.8) : BenchTheme.pewter)
                                                .lineLimit(1)
                                        }
                                        .frame(maxWidth: .infinity, alignment: .leading)
                                    }
                                    .buttonStyle(.plain)

                                    Button {
                                        inspectingPiece = item
                                    } label: {
                                        Image(systemName: "cube.transparent")
                                            .font(.body.weight(.semibold))
                                            .foregroundStyle(isHinted ? BenchTheme.obsidian : BenchTheme.brass)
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
            }
            .padding(16)
        }
        .benchBackdrop()
        .navigationTitle("Screw-by-Screw Bench")
        .navigationBarTitleDisplayMode(.inline)
        .onAppear { setupMode() }
        .sheet(item: $inspectingPiece) { piece in
            InspectMovementPieceSheet(piece: piece, caliber: caliber)
        }
    }

    private func setupMode() {
        hintLevel = 0
        mistakes = 0
        blockedFlash = nil
        hoveringPiece = nil
        if mode == .teardown {
            removed = []
            message = "Tap the glowing piece/screw directly on the 3D watch (or press Animate Next)."
            messageColor = BenchTheme.brassBright
        } else {
            // Start bare with all non-mainplate pieces neatly in the baskets!
            removed = Set(activePieces.filter { $0 != .mainplate })
            if mode == .rebuild {
                message = "Reverse Rebuild ready! Follow the pulsing gold ring and tap Animate Next (or pick from baskets)."
                messageColor = BenchTheme.emerald
            } else {
                message = "BASKET CHALLENGE: Pick the next piece from the baskets to rebuild \(caliber.name) in order. Need help? Tap Hint!"
                messageColor = BenchTheme.brassBright
            }
        }
    }

    private func attemptRemove(_ piece: MovementPieceID) {
        let blockers = piece.blockers(hasRotor: caliber.layer3D.hasRotor, hasCalendar: caliber.layer3D.hasCalendar)
            .filter { activePieces.contains($0) && !removed.contains($0) }
        if let first = blockers.first {
            HapticsManager.shared.warning()
            blockedFlash = piece
            messageColor = BenchTheme.ruby
            message = "Cannot lift \(piece.displayName) yet! Remove \(first.displayName) (\(first.toolSpec)) first."
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.6) { if blockedFlash == piece { blockedFlash = nil } }
            return
        }
        HapticsManager.shared.doubleClick()
        // HOLD piece hovering in 3D space between movement & basket until user taps "Drop into Basket"!
        hoveringPiece = piece
        lastActionPiece = piece
        messageColor = BenchTheme.brassBright
        message = "Holding \(piece.displayName) in space! Orbit & inspect it, then tap Drop into Basket when ready."
    }

    private func attemptInstall(_ piece: MovementPieceID) {
        guard let expected = nextRebuildPiece else { return }
        if piece != expected {
            HapticsManager.shared.warning()
            mistakes += 1
            messageColor = BenchTheme.ruby
            message = mode == .challenge
                ? "Not quite! \(piece.displayName) cannot go in yet. Try another piece or tap Hint!"
                : "Install \(expected.displayName) before \(piece.displayName)."
            return
        }
        HapticsManager.shared.doubleClick()
        removed.remove(piece)
        lastActionPiece = piece
        hintLevel = 0
        messageColor = BenchTheme.emerald
        if nextRebuildPiece == nil {
            message = "Complete! \(caliber.name) fully rebuilt with \(mistakes) mistake\(mistakes == 1 ? "" : "s")!"
        } else {
            message = "Installed \(piece.displayName)! Torque: \(piece.torqueCue)"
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
                            message = "Re-installed \(item.displayName)."
                        } else {
                            attemptInstall(item)
                        }
                    } label: {
                        Text(item.displayName)
                            .font(.system(size: 8.8, weight: isHinted ? .bold : .medium))
                            .foregroundStyle(isHinted ? BenchTheme.obsidian : BenchTheme.pearl)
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

    private func proxyPart(for piece: MovementPieceID) -> PartItem {
        PartItem(
            id: piece.rawValue,
            name: piece.displayName,
            subAssembly: MovementScene3DView.subAssembly(for: piece),
            quantity: 1,
            referenceCode: caliber.name,
            dimensions: piece.toolSpec,
            imageName: "PartScrew",
            cleaningRule: piece.basket == .handCleanOnly ? .handCleanOnly : (piece.basket == .wheelsPinions ? .fineMeshBasket : .ultrasonicSafe),
            oilType: piece.oilCue,
            benchTip: piece.torqueCue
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

    private var proxyPart: PartItem {
        if let exact = caliber.parts.first(where: { $0.name.localizedCaseInsensitiveContains(piece.displayName.components(separatedBy: " ").first ?? "") }) {
            return exact
        }
        return PartItem(
            id: piece.rawValue,
            name: piece.displayName,
            subAssembly: MovementScene3DView.subAssembly(for: piece),
            quantity: 1,
            referenceCode: caliber.name,
            dimensions: piece.toolSpec,
            imageName: "PartScrew",
            cleaningRule: piece.basket == .handCleanOnly ? .handCleanOnly : (piece.basket == .wheelsPinions ? .fineMeshBasket : .ultrasonicSafe),
            oilType: piece.oilCue,
            benchTip: piece.torqueCue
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
                        Text(piece.displayName)
                            .font(BenchTheme.displayTitle(26))
                            .foregroundStyle(BenchTheme.pearl)
                    }

                    VStack(alignment: .leading, spacing: 8) {
                        Label("TOOL & SCREWDRIVER GRADE", systemImage: "wrench.and.screwdriver.fill")
                            .font(BenchTheme.monoSpec(10, weight: .bold))
                            .foregroundStyle(BenchTheme.brass)
                        Text(piece.toolSpec).font(.subheadline).foregroundStyle(BenchTheme.pearl)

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

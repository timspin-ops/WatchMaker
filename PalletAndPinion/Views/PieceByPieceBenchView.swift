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
        private var beaconNode: SCNNode?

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

        func sync(removed: Set<MovementPieceID>, hovering: MovementPieceID?, highlight: MovementPieceID?, blocked: MovementPieceID?, animated: Bool) {
            let newlyRemoved = removed.subtracting(lastRemovedSet)
            let newlyAdded = lastRemovedSet.subtracting(removed)
            lastRemovedSet = removed

            for (id, node) in pieceNodes {
                let by = baseY[id] ?? 0
                if hovering == id {
                    // HOLD STEADILY in 3D space right above its seat (zero zooming off screen!) until next piece is removed or dropped!
                    node.removeAction(forKey: "pulse")
                    let isDialSide = Self.dialSidePieces.contains(id)
                    let hoverY = by + (isDialSide ? -0.95 : 1.05)
                    SCNTransaction.begin()
                    SCNTransaction.animationDuration = 0.45
                    SCNTransaction.animationTimingFunction = CAMediaTimingFunction(name: .easeInEaseOut)
                    node.position.y = hoverY
                    node.opacity = 1.0
                    SCNTransaction.commit()
                    continue
                }
                if removed.contains(id) {
                    let isDialSide = Self.dialSidePieces.contains(id)
                    let isThreadedScrew = id.isScrew && !id.isPushDetent(for: parent.caliber)
                    if animated && newlyRemoved.contains(id) {
                        node.removeAction(forKey: "pulse")
                        let liftDelta: CGFloat = isDialSide ? -2.2 : 2.5
                        let lift = SCNAction.moveBy(x: 0, y: liftDelta, z: 0, duration: 0.65)
                        lift.timingMode = .easeInEaseOut
                        let fade = SCNAction.fadeOut(duration: 0.35)
                        if id == .windingStem {
                            // Winding stem pulls straight OUT sideways (+X) from the case flank — NOT up!
                            let pullOut = SCNAction.moveBy(x: 2.8, y: 0, z: 0, duration: 0.65)
                            pullOut.timingMode = .easeInEaseOut
                            node.runAction(.sequence([pullOut, fade]))
                        } else if isThreadedScrew || id == .caseBackPlate {
                            let unscrew = SCNAction.rotateBy(x: 0, y: CGFloat.pi * 2, z: 0, duration: 0.55)
                            unscrew.timingMode = .easeInEaseOut
                            node.runAction(.sequence([.group([unscrew, lift]), fade]))
                        } else {
                            node.runAction(.sequence([lift, fade]))
                        }
                    } else if !animated {
                        node.position.y = by + (isDialSide ? -2.2 : 2.5)
                        node.opacity = 0.0
                    }
                } else {
                    node.removeAction(forKey: "pulse")
                    if animated && newlyAdded.contains(id) {
                        // Animate piece dropping back in (CW tighten for threaded screws/caseback!)
                        let isDialSide = Self.dialSidePieces.contains(id)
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

            // Calm, steady overhead watchmaker bench view — ZERO jarring camera jumps when removing pieces!
            if !animated, let cam = scnView?.pointOfView {
                cam.position = SCNVector3(0, 5.4, 1.45)
                cam.look(at: SCNVector3(0, 0.15, 0))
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
    @State private var removedHistory: [MovementPieceID] = []
    @State private var inspectingPiece: MovementPieceID?
    @State private var selectedBasketTab: CleaningBasket = .platesBridges

    private var activePieces: [MovementPieceID] {
        MovementPieceID.allCases.filter { p in
            if !caliber.layer3D.hasRotor && [.rotorScrew, .rotor, .autoBridgeScrew1, .autoBridgeScrew2, .autoBridge].contains(p) {
                return false
            }
            if !caliber.layer3D.hasCalendar && [.dateRing, .dateCoverPlate, .dateCoverScrews].contains(p) {
                return false
            }
            if !caliber.layer3D.hasDayWheel && p == .dayWheelCClip {
                return false
            }
            if !caliber.layer3D.hasChronograph && [.chronoPushers, .pusherSpringsAndClips, .chronoShoulderScrews, .chronoBrakeAndJumper].contains(p) {
                return false
            }
            return true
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
        VStack(spacing: 0) {
            ScrollView {
                VStack(alignment: .leading, spacing: 12) {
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

                    // 3D Watch Stage (Maximum clear viewport!)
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
                            hoveringPiece: nil,
                            activeHighlight: currentActiveTarget,
                            blockedFlash: blockedFlash,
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

                        // ONE-TAP Primary Action Button
                        if mode == .challenge {
                            Button {
                                HapticsManager.shared.detent(intensity: 0.45)
                                hintLevel = min(hintLevel + 1, 2)
                                if let nxt = nextRebuildPiece {
                                    if hintLevel == 1 {
                                        message = "HINT 1: Pick up \(nxt.displayName(for: caliber)) from the \(nxt.basket.rawValue) basket."
                                    } else {
                                        message = "HINT 2: Look at the pulsing gold ring on the 3D watch — place \(nxt.displayName(for: caliber)) right there!"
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
                                Label(mode == .teardown ? "Remove Next: \(target.displayName(for: caliber))" : "Install Next: \(target.displayName(for: caliber))", systemImage: mode == .teardown ? "arrow.up.circle.fill" : "arrow.down.circle.fill")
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

                    // Bench Cue HUD (Exact Tool, Blade Grade, Torque & Oil!)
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

                        if mode != .challenge, let piece = (mode == .teardown ? nextTeardownPiece : nextRebuildPiece) {
                            Divider().overlay(BenchTheme.slateBorder).padding(.vertical, 2)
                            Text("PART: \(piece.displayName(for: caliber))")
                                .font(BenchTheme.monoSpec(10.5, weight: .bold))
                                .foregroundStyle(BenchTheme.pearl)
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
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding(14)
                    .benchCard(cornerRadius: 16, border: messageColor.opacity(0.45))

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
                                                Text(item.displayName(for: caliber))
                                                    .font(.subheadline.weight(.semibold))
                                                    .foregroundStyle(isHinted ? BenchTheme.obsidian : BenchTheme.pearl)
                                                Text(item.toolSpec(for: caliber))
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
                .padding(14)
            }

            // BOTTOM MODE DOCK (frees up the entire top of the screen!)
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
                        .foregroundStyle(selected ? BenchTheme.obsidian : BenchTheme.pearl)
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 10)
                        .background(selected ? (m == .rebuild ? BenchTheme.emerald : BenchTheme.brass) : BenchTheme.slateSurface, in: Capsule())
                    }
                    .buttonStyle(.plain)
                }
            }
            .padding(.horizontal, 14)
            .padding(.vertical, 10)
            .background(BenchTheme.obsidian.opacity(0.95))
            .overlay(alignment: .top) {
                Divider().overlay(BenchTheme.slateBorder)
            }
        }
        .benchBackdrop()
        .navigationTitle(caliber.name)
        .navigationBarTitleDisplayMode(.inline)
        .onChange(of: mode) { _, _ in setupMode() }
        .onAppear { setupMode() }
        .sheet(item: $inspectingPiece) { piece in
            InspectMovementPieceSheet(piece: piece, caliber: caliber)
        }
    }

    private func setupMode() {
        hintLevel = 0
        mistakes = 0
        blockedFlash = nil
        lastActionPiece = nil
        removedHistory = []
        if mode == .teardown {
            removed = []
            message = "Tap the glowing piece/screw directly on the 3D watch (or press Remove Next) — one tap moves it right into your basket & carousel!"
            messageColor = BenchTheme.brassBright
        } else {
            removed = Set(activePieces.filter { $0 != .mainplate })
            if mode == .rebuild {
                message = "Reverse Rebuild ready! Tap Install Next (or pick directly from baskets)."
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
        HapticsManager.shared.doubleClick()
        // ONE-TAP removal: cleanly places piece into its basket AND keeps it in the 3D visual carousel!
        removed.insert(piece)
        removedHistory.append(piece)
        lastActionPiece = piece
        selectedBasketTab = piece.basket
        messageColor = BenchTheme.emerald
        message = "Removed \(piece.displayName(for: caliber)) → tap it in the carousel below anytime for full-screen 3D!"
    }

    private func attemptInstall(_ piece: MovementPieceID) {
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
        lastActionPiece = piece
        hintLevel = 0
        messageColor = BenchTheme.emerald
        if nextRebuildPiece == nil {
            message = "Complete! \(caliber.name) fully rebuilt with \(mistakes) mistake\(mistakes == 1 ? "" : "s")!"
        } else {
            message = "Installed \(piece.displayName(for: caliber))! Torque: \(piece.torqueCue)"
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
            name: piece.displayName(for: caliber),
            subAssembly: MovementScene3DView.subAssembly(for: piece),
            quantity: 1,
            referenceCode: caliber.name,
            dimensions: piece.toolSpec(for: caliber),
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
        // EXACT name match — never fuzzy-match first word (which turned "Auto Bridge Screw" into "Auto Bridge"!)
        PartItem(
            id: piece.rawValue,
            name: piece.displayName(for: caliber),
            subAssembly: MovementScene3DView.subAssembly(for: piece),
            quantity: 1,
            referenceCode: caliber.name,
            dimensions: piece.toolSpec(for: caliber),
            imageName: piece.isScrew && !piece.isPushDetent(for: caliber) ? "PartScrew" : "PartWheelPinion",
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
                        Text(piece.displayName(for: caliber))
                            .font(BenchTheme.displayTitle(26))
                            .foregroundStyle(BenchTheme.pearl)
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

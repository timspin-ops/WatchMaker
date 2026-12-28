import SwiftUI
import SceneKit
import UIKit

struct PieceByPiece3DView: UIViewRepresentable {
    let caliber: Caliber
    let removedPieces: Set<MovementPieceID>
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
        v.addGestureRecognizer(tap)
        context.coordinator.scnView = v
        context.coordinator.sync(removed: removedPieces, highlight: activeHighlight, blocked: blockedFlash, animated: false)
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
        context.coordinator.sync(removed: removedPieces, highlight: activeHighlight, blocked: blockedFlash, animated: true)
    }

    final class Coordinator: NSObject {
        var parent: PieceByPiece3DView
        weak var scnView: SCNView?
        var currentCaliberID = ""
        var pieceNodes: [MovementPieceID: SCNNode] = [:]
        var baseY: [MovementPieceID: Float] = [:]
        var nodePieceMap: [ObjectIdentifier: MovementPieceID] = [:]
        private var lastRemovedSet: Set<MovementPieceID> = []
        private var lastFocusedPiece: MovementPieceID?

        init(_ parent: PieceByPiece3DView) {
            self.parent = parent
            self.currentCaliberID = parent.caliber.id
        }

        func sync(removed: Set<MovementPieceID>, highlight: MovementPieceID?, blocked: MovementPieceID?, animated: Bool) {
            let newlyRemoved = removed.subtracting(lastRemovedSet)
            lastRemovedSet = removed

            for (id, node) in pieceNodes {
                let by = baseY[id] ?? 0
                if removed.contains(id) {
                    if animated && newlyRemoved.contains(id) {
                        // REAL watchmaker action animation!
                        // Screws & screw-down caseback spin 360° CCW as they lift off!
                        node.removeAction(forKey: "pulse")
                        let isDialSide = (id == .handsStack || id == .watchDial || id == .dateRing)
                        let liftDelta: CGFloat = isDialSide ? -2.2 : 2.5
                        let lift = SCNAction.moveBy(x: 0, y: liftDelta, z: 0, duration: 0.72)
                        lift.timingMode = .easeInEaseOut
                        let fade = SCNAction.fadeOut(duration: 0.42)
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
                    SCNTransaction.begin()
                    SCNTransaction.animationDuration = animated ? 0.35 : 0.0
                    node.position.y = by
                    node.eulerAngles.y = 0
                    node.opacity = (blocked == id) ? 0.45 : 1.0
                    SCNTransaction.commit()

                    // Gentle brass pulsing highlight on the NEXT piece to remove!
                    if highlight == id {
                        let up = SCNAction.fadeOpacity(to: 0.62, duration: 0.55)
                        let dn = SCNAction.fadeOpacity(to: 1.0, duration: 0.55)
                        node.runAction(.repeatForever(.sequence([up, dn])), forKey: "pulse")
                    }
                }
            }

            // Smoothly auto-orbit camera for the best view of the active piece!
            if animated, let focus = highlight, focus != lastFocusedPiece, let cam = scnView?.pointOfView {
                lastFocusedPiece = focus
                let targetPos: SCNVector3 = {
                    if focus == .handsStack || focus == .watchDial || focus == .dateRing || focus == .settingLeverScrew {
                        return SCNVector3(0, -4.4, 5.4) // Flip cleanly to Dial Side!
                    }
                    if focus == .windingStem {
                        return SCNVector3(5.6, 1.4, 2.2) // Side angle on crown/stem!
                    }
                    return SCNVector3(0, 4.3, 6.2) // Crisp top watchmaker bench view!
                }()
                SCNTransaction.begin()
                SCNTransaction.animationDuration = 0.65
                SCNTransaction.animationTimingFunction = CAMediaTimingFunction(name: .easeInEaseOut)
                cam.position = targetPos
                cam.look(at: SCNVector3(0, 0.15, 0))
                SCNTransaction.commit()
            }
        }

        @objc func handleTap(_ gesture: UITapGestureRecognizer) {
            guard let scnView else { return }
            let loc = gesture.location(in: scnView)
            let hits = scnView.hitTest(loc, options: [SCNHitTestOption.searchMode: SCNHitTestSearchMode.closest.rawValue])
            guard let first = hits.first else { return }
            var cursor: SCNNode? = first.node
            while let node = cursor {
                if let id = nodePieceMap[ObjectIdentifier(node)], !parent.removedPieces.contains(id) {
                    parent.onTapPiece(id)
                    return
                }
                cursor = node.parent
            }
        }
    }
}

// MARK: - Watchmaker-Grade Screw-by-Screw Guided Virtual Teardown

struct PieceByPieceBenchView: View {
    let caliber: Caliber

    @State private var removed: Set<MovementPieceID> = []
    @State private var blockedFlash: MovementPieceID?
    @State private var message: String = "Tap the Rotor Retaining Screw (1.60 mm blade) to begin — bridges stay locked until every screw is out."
    @State private var messageColor: Color = BenchTheme.brassBright
    @State private var lastRemoved: MovementPieceID?

    private var activePieces: [MovementPieceID] {
        MovementPieceID.allCases.filter { p in
            if !caliber.layer3D.hasRotor && [.rotorScrew, .rotor, .autoBridgeScrew1, .autoBridgeScrew2, .autoBridge].contains(p) {
                return false
            }
            if !caliber.layer3D.hasCalendar && p == .dateRing {
                return false
            }
            return true
        }
    }

    private var nextUnlockable: [MovementPieceID] {
        activePieces.filter { piece in
            !removed.contains(piece) &&
            piece != .mainplate &&
            piece.blockers(hasRotor: caliber.layer3D.hasRotor, hasCalendar: caliber.layer3D.hasCalendar)
                .filter { activePieces.contains($0) }
                .allSatisfy { removed.contains($0) }
        }
    }

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 14) {
                // Live Progress & Screw Counter
                HStack(spacing: 10) {
                    statBox("REMOVED", "\(removed.count) / \(activePieces.count)", BenchTheme.emerald)
                    statBox("SCREWS OUT", "\(removed.filter(\.isScrew).count) / \(activePieces.filter(\.isScrew).count)", BenchTheme.bluedSteel)
                    statBox("UNLOCKED", "\(nextUnlockable.count)", BenchTheme.brassBright)
                }

                // Interactive Full Sandwiched 3D Movement
                VStack(spacing: 8) {
                    HStack {
                        Text("ORBIT 360° · FLIP FOR HANDS & DIAL SIDE")
                            .font(BenchTheme.monoSpec(9.5, weight: .bold))
                            .foregroundStyle(BenchTheme.pearl)
                            .padding(.horizontal, 10)
                            .padding(.vertical, 5)
                            .background(BenchTheme.slateSurface, in: Capsule())

                        Spacer()

                        Button {
                            HapticsManager.shared.detent(intensity: 0.5)
                            removed.removeAll()
                            lastRemoved = nil
                            message = "Reassembled cleanly! Tap the first unlocked screw to start again."
                            messageColor = BenchTheme.brassBright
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
                        activeHighlight: nextUnlockable.first,
                        blockedFlash: blockedFlash,
                        onTapPiece: attemptRemove
                    )
                    .frame(height: 340)
                    .clipShape(RoundedRectangle(cornerRadius: 22, style: .continuous))
                    .overlay(
                        RoundedRectangle(cornerRadius: 22, style: .continuous)
                            .stroke(BenchTheme.brass.opacity(0.32), lineWidth: 1)
                    )

                    if let nextPiece = nextUnlockable.first {
                        Button {
                            attemptRemove(nextPiece)
                        } label: {
                            Label("Animate Next: \(nextPiece.displayName)", systemImage: "play.fill")
                                .font(.subheadline.weight(.semibold))
                                .foregroundStyle(BenchTheme.obsidian)
                                .frame(maxWidth: .infinity)
                                .frame(height: 44)
                                .background(BenchTheme.brass, in: RoundedRectangle(cornerRadius: 12))
                        }
                    }
                }

                // Coaching / Dependency-Block HUD (Exact Screwdriver Grade & Oil Cue!)
                VStack(alignment: .leading, spacing: 6) {
                    HStack {
                        Image(systemName: messageColor == BenchTheme.ruby ? "lock.fill" : "wrench.and.screwdriver.fill")
                            .foregroundStyle(messageColor)
                        Text(messageColor == BenchTheme.ruby ? "BLOCKED — REMOVE FASTENERS FIRST" : "WATCHMAKER BENCH CUE")
                            .font(BenchTheme.monoSpec(10, weight: .bold))
                            .foregroundStyle(messageColor)
                    }
                    Text(message)
                        .font(.subheadline)
                        .foregroundStyle(BenchTheme.pearl)

                    if let piece = nextUnlockable.first {
                        Divider().overlay(BenchTheme.slateBorder).padding(.vertical, 2)
                        Text("NEXT TOOL: \(piece.toolSpec)")
                            .font(BenchTheme.monoSpec(10.5, weight: .semibold))
                            .foregroundStyle(BenchTheme.brass)
                        Text("REBUILD TORQUE: \(piece.torqueCue)")
                            .font(BenchTheme.monoSpec(10, weight: .medium))
                            .foregroundStyle(BenchTheme.emerald)
                        Text("REBUILD OIL: \(piece.oilCue)")
                            .font(BenchTheme.monoSpec(10))
                            .foregroundStyle(BenchTheme.pewter)
                    }
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding(14)
                .benchCard(cornerRadius: 16, border: messageColor.opacity(0.45))

                // Virtual Cleaning Baskets (shows every individual screw & part dropped!)
                VStack(alignment: .leading, spacing: 8) {
                    Text("CLEANING BASKETS (INDIVIDUAL PIECES & SCREWS)")
                        .font(BenchTheme.monoSpec(10, weight: .bold))
                        .foregroundStyle(BenchTheme.brass)
                    HStack(spacing: 8) {
                        basketColumn(.handCleanOnly, color: BenchTheme.ruby)
                        basketColumn(.wheelsPinions, color: BenchTheme.emerald)
                        basketColumn(.platesBridges, color: BenchTheme.bluedSteel)
                    }
                }
                .padding(12)
                .benchCard(cornerRadius: 16)

                // Exact Unlockable Next Pieces List (tap here OR directly on 3D!)
                VStack(alignment: .leading, spacing: 8) {
                    Text("ALL PIECES & SCREWS (UNLOCKED FIRST)")
                        .font(BenchTheme.monoSpec(10, weight: .bold))
                        .foregroundStyle(BenchTheme.brass)

                    ForEach(activePieces) { piece in
                        let isOut = removed.contains(piece)
                        let blockers = piece.blockers(hasRotor: caliber.layer3D.hasRotor, hasCalendar: caliber.layer3D.hasCalendar)
                            .filter { activePieces.contains($0) && !removed.contains($0) }
                        let unlocked = !isOut && blockers.isEmpty

                        Button {
                            if isOut {
                                HapticsManager.shared.detent(intensity: 0.35)
                                removed.remove(piece)
                                message = "Re-installed \(piece.displayName)."
                                messageColor = BenchTheme.emerald
                            } else {
                                attemptRemove(piece)
                            }
                        } label: {
                            HStack(spacing: 10) {
                                Image(systemName: isOut ? "checkmark.circle.fill" : (unlocked ? "circle.dotted" : "lock.fill"))
                                    .font(.headline)
                                    .foregroundStyle(isOut ? BenchTheme.emerald : (unlocked ? BenchTheme.brassBright : BenchTheme.pewter.opacity(0.45)))

                                VStack(alignment: .leading, spacing: 2) {
                                    Text(piece.displayName)
                                        .font(.subheadline.weight(.semibold))
                                        .foregroundStyle(isOut ? BenchTheme.pewter : BenchTheme.pearl)
                                    Text(isOut ? "In \(piece.basket.rawValue) basket" : piece.toolSpec)
                                        .font(BenchTheme.monoSpec(9.5))
                                        .foregroundStyle(unlocked ? BenchTheme.brass : BenchTheme.pewter.opacity(0.7))
                                        .lineLimit(1)
                                }
                                Spacer()
                                if !blockers.isEmpty && !isOut {
                                    Text("Locked (\(blockers.count))")
                                        .font(BenchTheme.monoSpec(9.5, weight: .bold))
                                        .foregroundStyle(BenchTheme.ruby)
                                }
                            }
                            .padding(11)
                            .benchCard(cornerRadius: 12, border: unlocked ? BenchTheme.brass.opacity(0.45) : BenchTheme.slateBorder)
                        }
                        .buttonStyle(.plain)
                    }
                }
            }
            .padding(16)
        }
        .benchBackdrop()
        .navigationTitle("Screw-by-Screw Teardown")
        .navigationBarTitleDisplayMode(.inline)
    }

    private func attemptRemove(_ piece: MovementPieceID) {
        let blockers = piece.blockers(hasRotor: caliber.layer3D.hasRotor, hasCalendar: caliber.layer3D.hasCalendar)
            .filter { activePieces.contains($0) && !removed.contains($0) }

        if let firstBlocker = blockers.first {
            HapticsManager.shared.warning()
            blockedFlash = piece
            messageColor = BenchTheme.ruby
            message = "Cannot lift \(piece.displayName) yet! Remove \(firstBlocker.displayName) (\(firstBlocker.toolSpec)) first."
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.6) {
                if blockedFlash == piece { blockedFlash = nil }
            }
            return
        }

        HapticsManager.shared.doubleClick()
        removed.insert(piece)
        lastRemoved = piece
        messageColor = BenchTheme.emerald
        message = "Removed \(piece.displayName) → placed in \(piece.basket.rawValue) basket."
    }

    private func basketColumn(_ basket: CleaningBasket, color: Color) -> some View {
        let items = activePieces.filter { removed.contains($0) && $0.basket == basket }
        return VStack(alignment: .leading, spacing: 4) {
            Text(basket == .handCleanOnly ? "HAND CLEAN" : (basket == .wheelsPinions ? "WHEELS" : "PLATES/SCREWS"))
                .font(BenchTheme.monoSpec(8, weight: .bold))
                .foregroundStyle(color)
            Text("\(items.count)")
                .font(BenchTheme.monoSpec(16, weight: .bold))
                .foregroundStyle(color)
            if let last = items.last {
                Text(last.displayName)
                    .font(.system(size: 8.5))
                    .foregroundStyle(BenchTheme.pearl.opacity(0.85))
                    .lineLimit(2)
            } else {
                Text("Empty")
                    .font(.system(size: 8.5))
                    .foregroundStyle(BenchTheme.pewter.opacity(0.5))
            }
        }
        .padding(8)
        .frame(maxWidth: .infinity, minHeight: 74, alignment: .topLeading)
        .background(BenchTheme.obsidian.opacity(0.68), in: RoundedRectangle(cornerRadius: 10))
        .overlay(RoundedRectangle(cornerRadius: 10).stroke(color.opacity(items.isEmpty ? 0.25 : 0.6), lineWidth: 0.9))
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

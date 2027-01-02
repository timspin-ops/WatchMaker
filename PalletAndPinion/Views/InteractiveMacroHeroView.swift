import SwiftUI

/// Selects the closest verified Nano Banana photorealistic studio macro hero image for any of the 35 calibers.
/// Now 11 distinct studio macro PNGs (6 family + 5 architecture-matched hero renders).
enum CaliberHeroArt {
    static func imageName(for caliber: Caliber) -> String {
        switch caliber.id {
        case "tmi-nh35a", "tmi-nh36a", "seiko-4r36", "seiko-6r15", "seiko-7s26", "seiko-7s36", "seiko-6309", "orient-f6922":
            return "HeroTmiNh35a"
        case "miyota-8215", "miyota-8205", "miyota-8315":
            return "HeroMiyota8215"
        case "miyota-9015", "miyota-9039":
            return "HeroMiyota9015"
        case "valjoux-7750", "sellita-sw500":
            return "HeroValjoux7750"
        case "seagull-st1901", "valjoux-72":
            return "HeroSeagullSt1901"
        default:
            break
        }
        if caliber.layer3D.hasChronograph { return "HeroChronograph" }
        if caliber.layer3D.hasGMTHand { return "HeroGMT" }
        if caliber.id == "omega-565" || caliber.id == "omega-601" || caliber.id == "omega-265" { return "HeroVintageCopper" }
        if !caliber.layer3D.hasRotor { return "HeroManualDress" }
        if caliber.id.hasPrefix("tmi-") || caliber.id.hasPrefix("seiko-") || caliber.id.hasPrefix("orient-") {
            return "HeroAutoJapanese"
        }
        return "HeroAutoSwiss"
    }
}

/// Interactive Studio Macro Hero Viewer with clickable glowing gold callout pins!
/// Displays photorealistic Nano Banana artwork with pinch-to-zoom and lets users tap
/// numbered pins to inspect each sub-assembly's cleaning rule, oil cue, and bench tip.
struct InteractiveMacroHeroView: View {
    let caliber: Caliber
    let onSelectSubAssembly: (SubAssemblyID) -> Void

    @State private var selectedPin: PinSpec?
    @State private var zoomScale: CGFloat = 1.0
    @GestureState private var activeZoom: CGFloat = 1.0

    struct PinSpec: Identifiable, Equatable {
        let id: Int
        let subAssembly: SubAssemblyID
        let label: String
        let x: CGFloat // 0...1 relative
        let y: CGFloat // 0...1 relative
    }

    private var pins: [PinSpec] {
        var list: [PinSpec] = []
        var n = 1
        if caliber.layer3D.hasChronograph {
            list.append(PinSpec(id: n, subAssembly: .chronograph, label: "Chrono Mechanism", x: 0.48, y: 0.30)); n += 1
        }
        if caliber.layer3D.hasRotor {
            list.append(PinSpec(id: n, subAssembly: .rotor, label: "Rotor & Auto Winding", x: 0.30, y: 0.34)); n += 1
        }
        list.append(PinSpec(id: n, subAssembly: .balance, label: "Balance & Shock", x: 0.68, y: 0.64)); n += 1
        list.append(PinSpec(id: n, subAssembly: .pallet, label: "Pallet Fork & Escapement", x: 0.56, y: 0.52)); n += 1
        list.append(PinSpec(id: n, subAssembly: .geartrain, label: "Barrel & Gear Train", x: 0.36, y: 0.62)); n += 1
        list.append(PinSpec(id: n, subAssembly: .mainplate, label: "Mainplate & Jewels", x: 0.72, y: 0.34)); n += 1
        list.append(PinSpec(id: n, subAssembly: .keylessCalendar, label: caliber.layer3D.hasCalendar ? "Keyless & Calendar" : "Keyless Works", x: 0.50, y: 0.78))
        return list
    }

    var body: some View {
        ZStack(alignment: .bottom) {
            GeometryReader { geo in
                let scale = min(max(zoomScale * activeZoom, 1.0), 3.0)
                ZStack {
                    Color(red: 0.055, green: 0.062, blue: 0.078)

                    Image(CaliberHeroArt.imageName(for: caliber))
                        .resizable()
                        .scaledToFill()
                        .frame(width: geo.size.width, height: geo.size.height)
                        .clipped()

                    // Soft radial bottom vignette so callout cards read crisply
                    LinearGradient(
                        colors: [.clear, .clear, BenchTheme.obsidian.opacity(0.82)],
                        startPoint: .top,
                        endPoint: .bottom
                    )

                    // Interactive glowing champagne-gold callout pins
                    ForEach(pins) { pin in
                        let isSelected = (selectedPin?.id == pin.id)
                        Button {
                            HapticsManager.shared.detent(intensity: 0.55)
                            withAnimation(.spring(response: 0.28, dampingFraction: 0.75)) {
                                selectedPin = (selectedPin?.id == pin.id) ? nil : pin
                            }
                        } label: {
                            ZStack {
                                Circle()
                                    .fill(isSelected ? BenchTheme.brassBright : BenchTheme.obsidian.opacity(0.82))
                                    .frame(width: isSelected ? 34 : 28, height: isSelected ? 34 : 28)
                                    .overlay(
                                        Circle()
                                            .stroke(BenchTheme.brassBright, lineWidth: isSelected ? 2.5 : 1.5)
                                    )
                                    .shadow(color: BenchTheme.brass.opacity(0.65), radius: isSelected ? 10 : 5)
                                Text("\(pin.id)")
                                    .font(BenchTheme.monoSpec(12, weight: .bold))
                                    .foregroundStyle(isSelected ? BenchTheme.obsidian : BenchTheme.brassBright)
                            }
                        }
                        .buttonStyle(.plain)
                        .position(x: geo.size.width * pin.x, y: geo.size.height * pin.y)
                    }
                }
                .scaleEffect(scale)
                .gesture(
                    MagnificationGesture()
                        .updating($activeZoom) { val, state, _ in state = val }
                        .onEnded { val in zoomScale = min(max(zoomScale * val, 1.0), 3.0) }
                )
                .onTapGesture(count: 2) {
                    withAnimation { zoomScale = zoomScale > 1.2 ? 1.0 : 1.9 }
                }
            }

            // Selected Pin Quick-Inspector Popup Card
            if let pin = selectedPin {
                let samplePart = caliber.parts.first(where: { $0.subAssembly == pin.subAssembly })
                VStack(alignment: .leading, spacing: 6) {
                    HStack {
                        Text("\(pin.id). \(pin.label.uppercased())")
                            .font(BenchTheme.monoSpec(10.5, weight: .bold))
                            .foregroundStyle(BenchTheme.brassBright)
                        Spacer()
                        Button {
                            withAnimation { selectedPin = nil }
                        } label: {
                            Image(systemName: "xmark.circle.fill")
                                .foregroundStyle(BenchTheme.pewter)
                        }
                    }

                    if let part = samplePart {
                        Text("OIL: \(part.oilType)")
                            .font(.caption2.weight(.semibold))
                            .foregroundStyle(BenchTheme.bluedSteel)
                        Text(part.benchTip)
                            .font(.caption)
                            .foregroundStyle(BenchTheme.pearl)
                            .lineLimit(2)
                    }

                    Button {
                        HapticsManager.shared.detent(intensity: 0.45)
                        onSelectSubAssembly(pin.subAssembly)
                    } label: {
                        Label("Inspect \(pin.subAssembly.shortName) Parts", systemImage: "arrow.right.circle.fill")
                            .font(.caption.weight(.bold))
                            .foregroundStyle(BenchTheme.onAccent)
                            .padding(.horizontal, 12)
                            .padding(.vertical, 6)
                            .background(BenchTheme.brass, in: Capsule())
                    }
                    .padding(.top, 2)
                }
                .padding(12)
                .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
                .overlay(RoundedRectangle(cornerRadius: 16).stroke(BenchTheme.brass.opacity(0.45), lineWidth: 1))
                .padding(12)
                .transition(.move(edge: .bottom).combined(with: .opacity))
            } else {
                Text("TAP PINS TO INSPECT · PINCH OR DOUBLE-TAP TO ZOOM")
                    .font(BenchTheme.monoSpec(9.5, weight: .bold))
                    .foregroundStyle(BenchTheme.pearl.opacity(0.9))
                    .padding(.horizontal, 12)
                    .padding(.vertical, 6)
                    .background(.ultraThinMaterial, in: Capsule())
                    .padding(.bottom, 12)
            }
        }
    }
}

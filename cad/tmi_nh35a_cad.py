import math
from build123d import *

# Parametric TMI NH35A / 4R36 Family Base (Ø27.40 mm x 5.32 mm H, 21,600 vph / 3 Hz, 24 jewels)
# Rear-view layout grounded in public horological architecture (crown at 3 o'clock / +X):
#   - 7 to 9 o'clock: Balance cock & oscillating wheel + circular Diashock spring
#   - 10 to 12 o'clock: Automatic train bridge & Magic Lever reduction wheel
#   - 1 to 3 o'clock: Barrel & train bridge, ratchet wheel & winding stem
#   - Top: Semi-circular oscillating weight (rotor) rotated cleanly toward upper-right so internals show!
#
# Tooth count honesty note:
#   - Escape wheel = 15 teeth (standard Swiss/Japanese lever escapement fact).
#   - Barrel, center, third, fourth, reduction, and ratchet tooth counts below are VISUAL
#     APPROXIMATIONS matched to the wheel diameter — TMI/Seiko does not publish complete
#     tooth-count tables publicly.
R_PLATE = 13.70
H_PLATE = 1.65

def make_gear(outer_r, root_r, thickness, n_teeth, bore_r=0.65, spokes=0, rim_w=0.45, hub_r=1.05):
    pts = []
    step = 2.0 * math.pi / n_teeth
    for i in range(n_teeth):
        a0 = i * step
        pts.append((root_r * math.cos(a0), root_r * math.sin(a0)))
        pts.append((root_r * math.cos(a0 + step * 0.22), root_r * math.sin(a0 + step * 0.22)))
        pts.append((outer_r * math.cos(a0 + step * 0.34), outer_r * math.sin(a0 + step * 0.34)))
        pts.append((outer_r * math.cos(a0 + step * 0.56), outer_r * math.sin(a0 + step * 0.56)))
        pts.append((root_r * math.cos(a0 + step * 0.68), root_r * math.sin(a0 + step * 0.68)))
    with BuildPart() as gp:
        with BuildSketch(Plane.XY):
            Polygon(*pts, align=None)
            if bore_r > 0.05:
                Circle(bore_r, mode=Mode.SUBTRACT)
            if spokes > 0 and (root_r - rim_w) > (hub_r + 0.35):
                inner_sp = hub_r
                outer_sp = root_r - rim_w
                for s in range(spokes):
                    sa = s * (2.0 * math.pi / spokes)
                    half_ang = (math.pi / spokes) * 0.72
                    sp_pts = []
                    for k in range(6):
                        ang = sa - half_ang + (2 * half_ang) * (k / 5.0)
                        sp_pts.append((outer_sp * math.cos(ang), outer_sp * math.sin(ang)))
                    for k in range(6):
                        ang = sa + half_ang - (2 * half_ang) * (k / 5.0)
                        sp_pts.append((inner_sp * math.cos(ang), inner_sp * math.sin(ang)))
                    Polygon(*sp_pts, align=None, mode=Mode.SUBTRACT)
        extrude(amount=thickness)
    return gp.part

def make_screw(x, y, z_top, name, head_r=0.80, head_h=0.45, slot_w=0.18, color=(0.76, 0.79, 0.84)):
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top - head_h)):
            Circle(head_r)
        extrude(amount=head_h)
        with BuildSketch(Plane.XY.offset(z_top - 0.22)):
            Rectangle(head_r * 2.2, slot_w)
        extrude(amount=0.30, mode=Mode.SUBTRACT)
    p = sp.part.moved(Location((x, y, 0)))
    p.label = name
    p.color = Color(*color)
    return p

def make_jewel(x, y, z, name, outer_r=0.72, bore_r=0.22, h=0.36):
    with BuildPart() as jp:
        with BuildSketch(Plane.XY.offset(z)):
            Circle(outer_r)
            Circle(bore_r, mode=Mode.SUBTRACT)
        extrude(amount=h)
    j = jp.part.moved(Location((x, y, 0)))
    j.label = name
    j.color = Color(0.86, 0.08, 0.26)
    return j

solids = []

# 1. MAINPLATE (Ø27.40 mm brushed nickel-silver with machined barrel, train & balance wells)
with BuildPart() as mp:
    with BuildSketch(Plane.XY):
        Circle(R_PLATE)
        Circle(0.85, mode=Mode.SUBTRACT)
    extrude(amount=H_PLATE)
    for (wx, wy, wr, d) in [(5.2, 4.4, 6.2, 0.50), (0.0, 0.0, 4.2, 0.34), (-6.8, -5.0, 5.2, 0.36), (-5.2, 5.2, 4.0, 0.34)]:
        with BuildSketch(Plane.XY.offset(H_PLATE - d)):
            with Locations((wx, wy)):
                Circle(wr)
        extrude(amount=d + 0.2, mode=Mode.SUBTRACT)
mainplate = mp.part
mainplate.label = "Mainplate"
mainplate.color = Color(0.73, 0.74, 0.76)
solids.append(mainplate)

# 2. MAINSPRING BARREL (1–3 o'clock, visual approx tooth count = 78)
barrel = make_gear(5.95, 5.62, 1.15, n_teeth=78, bore_r=1.20).moved(Location((5.2, 4.4, H_PLATE - 0.45)))
barrel.label = "Mainspring_Barrel_Approx"
barrel.color = Color(0.82, 0.55, 0.28)
solids.append(barrel)

# 3. GOING TRAIN WHEELS (Center/Third/Fourth = visual approx; Escape = exact 15T)
center_w = make_gear(3.85, 3.60, 0.34, n_teeth=64, bore_r=0.72, spokes=5, rim_w=0.38, hub_r=1.05).moved(Location((0.0, 0.0, H_PLATE - 0.12)))
center_w.label = "Center_Wheel_Approx"
center_w.color = Color(0.90, 0.73, 0.30)
solids.append(center_w)

third_w = make_gear(2.75, 2.55, 0.30, n_teeth=52, bore_r=0.48, spokes=4, rim_w=0.30, hub_r=0.75).moved(Location((-3.2, 1.8, H_PLATE - 0.10)))
third_w.label = "Third_Wheel_Approx"
third_w.color = Color(0.90, 0.73, 0.30)
solids.append(third_w)

escape_w = make_gear(2.15, 1.78, 0.26, n_teeth=15, bore_r=0.36, spokes=3, rim_w=0.32, hub_r=0.60).moved(Location((-3.8, -3.2, H_PLATE - 0.06)))
escape_w.label = "Escape_Wheel_15T"
escape_w.color = Color(0.92, 0.76, 0.34)
solids.append(escape_w)

# 4. BARREL & TRAIN WHEEL BRIDGE (1–3 o'clock sweeping industrial Japanese satin bridge)
with BuildPart() as btb:
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.35)):
        with Locations((3.5, 2.8)):
            SlotOverall(14.5, 9.8, rotation=32)
    extrude(amount=0.88)
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.30)):
        with Locations((5.2, 4.4)):
            Circle(1.35)
        with Locations((0.0, 0.0)):
            Circle(0.95)
    extrude(amount=1.20, mode=Mode.SUBTRACT)
barrel_bridge = btb.part
barrel_bridge.label = "Barrel_Train_Bridge"
barrel_bridge.color = Color(0.79, 0.81, 0.85)
solids.append(barrel_bridge)

# Ratchet Wheel exposed on top of barrel bridge (1–3 o'clock, visual approx 58T)
ratchet = make_gear(4.10, 3.72, 0.42, n_teeth=58, bore_r=0.88, spokes=0).moved(Location((5.2, 4.4, H_PLATE + 1.24)))
ratchet.label = "Ratchet_Wheel_Approx"
ratchet.color = Color(0.84, 0.86, 0.90)
solids.append(ratchet)
solids.append(make_screw(5.2, 4.4, H_PLATE + 1.88, "Ratchet_Screw", head_r=0.95, color=(0.78, 0.81, 0.86)))

# 5. AUTOMATIC TRAIN BRIDGE & REDUCTION WHEEL (10–12 o'clock Magic Lever area)
with BuildPart() as atb:
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.45)):
        with Locations((-4.4, 5.4)):
            SlotOverall(10.8, 6.2, rotation=-28)
    extrude(amount=0.82)
auto_bridge = atb.part
auto_bridge.label = "Automatic_Train_Bridge"
auto_bridge.color = Color(0.76, 0.79, 0.83)
solids.append(auto_bridge)

reduction_w = make_gear(2.55, 2.34, 0.34, n_teeth=44, bore_r=0.48, spokes=0).moved(Location((-5.2, 5.2, H_PLATE + 1.28)))
reduction_w.label = "Reduction_Wheel_Approx"
reduction_w.color = Color(0.84, 0.87, 0.90)
solids.append(reduction_w)

# Magic Lever Pawl Fork (iconic Seiko bi-directional winding fork)
with BuildPart() as ml:
    with BuildSketch(Plane.XY.offset(H_PLATE + 1.26)):
        with Locations((-3.1, 6.6)):
            Rectangle(3.6, 0.65, rotation=-35)
        with Locations((-2.0, 5.6)):
            Rectangle(2.4, 0.42, rotation=20)
    extrude(amount=0.22)
magic_lever = ml.part
magic_lever.label = "Magic_Lever_Pawl"
magic_lever.color = Color(0.88, 0.90, 0.94)
solids.append(magic_lever)

# 6. BALANCE WHEEL, HAIRSPRING, BALANCE COCK & DIASHOCK (7–9 o'clock!)
BX, BY = -6.8, -5.0
with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.12)):
        with Locations((BX, BY)):
            Circle(4.45)
            Circle(3.85, mode=Mode.SUBTRACT)
            for s in range(3):
                ang = s * 120.0 + 18.0
                Rectangle(7.8, 0.38, rotation=ang)
    extrude(amount=0.38)
bal_wheel = bw.part
bal_wheel.label = "Balance_Wheel"
bal_wheel.color = Color(0.95, 0.74, 0.22)
solids.append(bal_wheel)

# Coiled hairspring rings
with BuildPart() as hs:
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.50)):
        with Locations((BX, BY)):
            for r in [1.15, 1.55, 1.95, 2.35]:
                Circle(r + 0.06)
                Circle(r, mode=Mode.SUBTRACT)
    extrude(amount=0.14)
hairspring = hs.part
hairspring.label = "Hairspring"
hairspring.color = Color(0.08, 0.24, 0.85)
solids.append(hairspring)

# Single-arm Balance Cock stretching to outer 7-8 o'clock rim
with BuildPart() as bc:
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.72)):
        with Locations((BX - 2.3, BY - 1.5)):
            SlotOverall(7.6, 2.45, rotation=32)
        with Locations((BX, BY)):
            Circle(1.85)
    extrude(amount=0.62)
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.65)):
        with Locations((BX, BY)):
            Circle(0.88)
    extrude(amount=0.90, mode=Mode.SUBTRACT)
bal_cock = bc.part
bal_cock.label = "Balance_Cock"
bal_cock.color = Color(0.80, 0.82, 0.86)
solids.append(bal_cock)

# Diashock circular ruby jewel + spring
solids.append(make_jewel(BX, BY, H_PLATE + 0.96, "Diashock_Jewel", outer_r=0.82, bore_r=0.22, h=0.40))
solids.append(make_screw(BX - 4.4, BY - 2.9, H_PLATE + 1.56, "Balance_Cock_Screw", head_r=0.85, color=(0.80, 0.83, 0.88)))

# 7. Winding Stem & Crown protruding at 3 o'clock (+X)
with BuildPart() as st:
    with BuildSketch(Plane.YZ.offset(R_PLATE - 2.8)):
        Circle(0.52)
    extrude(amount=4.2)
    with BuildSketch(Plane.YZ.offset(R_PLATE + 1.4)):
        Circle(2.15)
    extrude(amount=2.2)
stem = st.part
stem.label = "Winding_Stem_Crown"
stem.color = Color(0.84, 0.86, 0.90)
solids.append(stem)

# 8. Bridge Screws & Rubies
for (sx, sy, nm) in [(8.8, 6.2, "Barrel_Bridge_Screw_1"), (0.5, 5.2, "Barrel_Bridge_Screw_2"),
                     (-7.8, 6.9, "Auto_Bridge_Screw_1"), (-1.4, 3.8, "Auto_Bridge_Screw_2")]:
    solids.append(make_screw(sx, sy, H_PLATE + 1.48, nm))
for (jx, jy, nm) in [(0.0, 0.0, "Center_Jewel"), (-3.2, 1.8, "Third_Jewel"), (-3.8, -3.2, "Escape_Jewel")]:
    solids.append(make_jewel(jx, jy, H_PLATE + 0.92, nm))

# 9. SEMI-CIRCULAR OSCILLATING WEIGHT (ROTOR) — pivoted at center, parked in upper-right arc
# so balance wheel (7-9h) and Magic Lever (10-12h) stay clearly visible!
with BuildPart() as rot:
    with BuildSketch(Plane.XY.offset(H_PLATE + 2.05)):
        # Outer bearing hub
        Circle(2.65)
        Circle(1.05, mode=Mode.SUBTRACT)
    extrude(amount=0.72)
    # Semicircular outer rim mass (180-degree arc rotated to 20°..200°)
    with BuildSketch(Plane.XY.offset(H_PLATE + 2.22)):
        with BuildLine():
            a_start, a_end = math.radians(15), math.radians(165)
            p1 = (R_PLATE * 0.96 * math.cos(a_start), R_PLATE * 0.96 * math.sin(a_start))
            p2 = (R_PLATE * 0.96 * math.cos(a_end), R_PLATE * 0.96 * math.sin(a_end))
            p3 = (4.2 * math.cos(a_end), 4.2 * math.sin(a_end))
            p4 = (4.2 * math.cos(a_start), 4.2 * math.sin(a_start))
            CenterArc((0, 0), R_PLATE * 0.96, 15, 150)
            Line(p2, p3)
            CenterArc((0, 0), 4.2, 165, -150)
            Line(p4, p1)
        make_face()
        # Cutout window in rotor plate to show industrial skeleton weight
        with BuildLine():
            q1 = (9.6 * math.cos(math.radians(32)), 9.6 * math.sin(math.radians(32)))
            q2 = (9.6 * math.cos(math.radians(148)), 9.6 * math.sin(math.radians(148)))
            q3 = (5.4 * math.cos(math.radians(148)), 5.4 * math.sin(math.radians(148)))
            q4 = (5.4 * math.cos(math.radians(32)), 5.4 * math.sin(math.radians(32)))
            CenterArc((0, 0), 9.6, 32, 116)
            Line(q2, q3)
            CenterArc((0, 0), 5.4, 148, -116)
            Line(q4, q1)
        make_face(mode=Mode.SUBTRACT)
    extrude(amount=0.58)
    # Thick outer tungsten-style rim lip
    with BuildSketch(Plane.XY.offset(H_PLATE + 2.05)):
        with BuildLine():
            r1 = (R_PLATE * 0.97 * math.cos(math.radians(15)), R_PLATE * 0.97 * math.sin(math.radians(15)))
            r2 = (R_PLATE * 0.97 * math.cos(math.radians(165)), R_PLATE * 0.97 * math.sin(math.radians(165)))
            r3 = (10.8 * math.cos(math.radians(165)), 10.8 * math.sin(math.radians(165)))
            r4 = (10.8 * math.cos(math.radians(15)), 10.8 * math.sin(math.radians(15)))
            CenterArc((0, 0), R_PLATE * 0.97, 15, 150)
            Line(r2, r3)
            CenterArc((0, 0), 10.8, 165, -150)
            Line(r4, r1)
        make_face()
    extrude(amount=1.02)
rotor = rot.part
rotor.label = "Automatic_Rotor_Semicircle"
rotor.color = Color(0.75, 0.77, 0.82)
solids.append(rotor)

# Central ball-bearing rotor screw (large flat slotted)
solids.append(make_screw(0.0, 0.0, H_PLATE + 3.00, "Rotor_Center_Screw", head_r=1.25, color=(0.82, 0.84, 0.88)))

# Export STEP compound
part = Compound(children=solids)
export_step(part, r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\cad\tmi_nh35a.step")
print(f"Exported TMI NH35A CAD with {len(solids)} solids.")

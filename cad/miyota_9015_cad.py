import math
from build123d import *

# Parametric Miyota 9015 Family Base (Ø26.00 mm x 3.90 mm H, 28,800 vph / 4 Hz, 24 jewels)
# Rear-view layout grounded in public horological architecture (crown at 3 o'clock / +X):
#   - 10 to 12 o'clock: Slim balance bridge + golden wheel + Parashock spring
#   - Center to upper-right: Sweeping brushed-rhodium barrel & train wheel bridge
#   - 3 o'clock edge: Exposed brushed-steel ratchet wheel near winding stem
#   - Bottom-left arc: Skeletonized semi-circular brushed-steel oscillating weight (rotor)
#
# Tooth count honesty note:
#   - Escape wheel = 15T (standard 4 Hz lever escapement fact).
#   - Other gear tooth counts are VISUAL APPROXIMATIONS (Miyota does not publish full tooth tables).
R_PLATE = 13.00
H_PLATE = 1.25

def make_gear(outer_r, root_r, thickness, n_teeth, bore_r=0.55, spokes=0, rim_w=0.40, hub_r=0.90):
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
            if spokes > 0 and (root_r - rim_w) > (hub_r + 0.30):
                for s in range(spokes):
                    sa = s * (2.0 * math.pi / spokes)
                    half_ang = (math.pi / spokes) * 0.72
                    sp_pts = []
                    for k in range(6):
                        ang = sa - half_ang + (2 * half_ang) * (k / 5.0)
                        sp_pts.append(((root_r - rim_w) * math.cos(ang), (root_r - rim_w) * math.sin(ang)))
                    for k in range(6):
                        ang = sa + half_ang - (2 * half_ang) * (k / 5.0)
                        sp_pts.append((hub_r * math.cos(ang), hub_r * math.sin(ang)))
                    Polygon(*sp_pts, align=None, mode=Mode.SUBTRACT)
        extrude(amount=thickness)
    return gp.part

def make_screw(x, y, z_top, name, head_r=0.72, head_h=0.38, slot_w=0.16, color=(0.80, 0.83, 0.88)):
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top - head_h)):
            Circle(head_r)
        extrude(amount=head_h)
        with BuildSketch(Plane.XY.offset(z_top - 0.18)):
            Rectangle(head_r * 2.2, slot_w)
        extrude(amount=0.25, mode=Mode.SUBTRACT)
    p = sp.part.moved(Location((x, y, 0)))
    p.label = name
    p.color = Color(*color)
    return p

def make_jewel(x, y, z, name, outer_r=0.66, bore_r=0.19, h=0.30):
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

# 1. Slim Mainplate (Ø26.00 mm)
with BuildPart() as mp:
    with BuildSketch(Plane.XY):
        Circle(R_PLATE)
        Circle(0.76, mode=Mode.SUBTRACT)
    extrude(amount=H_PLATE)
    for (wx, wy, wr, d) in [(5.8, -1.6, 5.0, 0.36), (-4.4, 5.8, 4.9, 0.30), (0.0, 0.0, 3.4, 0.26)]:
        with BuildSketch(Plane.XY.offset(H_PLATE - d)):
            with Locations((wx, wy)):
                Circle(wr)
        extrude(amount=d + 0.16, mode=Mode.SUBTRACT)
mainplate = mp.part
mainplate.label = "Mainplate"
mainplate.color = Color(0.76, 0.78, 0.82)
solids.append(mainplate)

# 2. Barrel & Ratchet at 3 o'clock edge (approx teeth)
barrel = make_gear(4.95, 4.65, 0.90, n_teeth=76, bore_r=1.0).moved(Location((5.8, -1.6, H_PLATE - 0.30)))
barrel.label = "Mainspring_Barrel_Approx"
barrel.color = Color(0.84, 0.56, 0.28)
solids.append(barrel)

# 3. Train Wheels (Escape = exact 15T)
center_w = make_gear(3.35, 3.12, 0.26, n_teeth=62, bore_r=0.60, spokes=5, rim_w=0.32, hub_r=0.90).moved(Location((0.0, 0.0, H_PLATE - 0.08)))
center_w.label = "Center_Wheel_Approx"
center_w.color = Color(0.92, 0.74, 0.28)
solids.append(center_w)

escape_w = make_gear(1.98, 1.64, 0.22, n_teeth=15, bore_r=0.34, spokes=3, rim_w=0.28, hub_r=0.55).moved(Location((-1.8, 2.4, H_PLATE - 0.05)))
escape_w.label = "Escape_Wheel_15T"
escape_w.color = Color(0.94, 0.78, 0.32)
solids.append(escape_w)

# 4. Sweeping Barrel & Train Wheel Bridge (right to upper-center)
with BuildPart() as btb:
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.30)):
        with Locations((3.2, 2.2)):
            SlotOverall(14.8, 8.6, rotation=42)
    extrude(amount=0.72)
barrel_bridge = btb.part
barrel_bridge.label = "Barrel_Train_Bridge"
barrel_bridge.color = Color(0.80, 0.82, 0.86)
solids.append(barrel_bridge)

ratchet = make_gear(3.65, 3.32, 0.34, n_teeth=56, bore_r=0.76).moved(Location((5.8, -1.6, H_PLATE + 1.04)))
ratchet.label = "Ratchet_Wheel_Approx"
ratchet.color = Color(0.86, 0.88, 0.92)
solids.append(ratchet)
solids.append(make_screw(5.8, -1.6, H_PLATE + 1.54, "Ratchet_Screw", head_r=0.86))

# 5. Balance Wheel, Hairspring & Slim Balance Bridge (10 to 12 o'clock!)
BX, BY = -4.4, 5.8
with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.12)):
        with Locations((BX, BY)):
            Circle(4.20)
            Circle(3.66, mode=Mode.SUBTRACT)
            for s in range(3):
                Rectangle(7.4, 0.32, rotation=s * 120.0 + 25.0)
    extrude(amount=0.32)
bal_wheel = bw.part
bal_wheel.label = "Balance_Wheel"
bal_wheel.color = Color(0.95, 0.74, 0.22)
solids.append(bal_wheel)

with BuildPart() as hs:
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.44)):
        with Locations((BX, BY)):
            for r in [1.05, 1.42, 1.80, 2.16]:
                Circle(r + 0.055)
                Circle(r, mode=Mode.SUBTRACT)
    extrude(amount=0.12)
hairspring = hs.part
hairspring.label = "Hairspring"
hairspring.color = Color(0.08, 0.24, 0.85)
solids.append(hairspring)

with BuildPart() as bc:
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.62)):
        with Locations((BX + 1.6, BY + 2.1)):
            SlotOverall(7.6, 2.25, rotation=52)
        with Locations((BX, BY)):
            Circle(1.70)
    extrude(amount=0.50)
bal_cock = bc.part
bal_cock.label = "Balance_Bridge_Parashock"
bal_cock.color = Color(0.81, 0.83, 0.87)
solids.append(bal_cock)

solids.append(make_jewel(BX, BY, H_PLATE + 0.86, "Parashock_Jewel", outer_r=0.76, bore_r=0.20, h=0.34))
solids.append(make_screw(BX + 2.8, BY + 3.9, H_PLATE + 1.28, "Balance_Bridge_Screw", head_r=0.76))

# 6. Winding Stem & Crown at 3 o'clock (+X)
with BuildPart() as st:
    with BuildSketch(Plane.YZ.offset(R_PLATE - 2.4)):
        Circle(0.46)
    extrude(amount=3.8)
    with BuildSketch(Plane.YZ.offset(R_PLATE + 1.4)):
        Circle(1.95)
    extrude(amount=1.9)
stem = st.part
stem.label = "Winding_Stem_Crown"
stem.color = Color(0.84, 0.86, 0.90)
solids.append(stem)

# 7. Bridge Screws & Rubies
for (sx, sy, nm) in [(1.4, 5.2, "Train_Bridge_Screw_1"), (6.8, 3.8, "Train_Bridge_Screw_2"), (4.6, 6.2, "Train_Bridge_Screw_3")]:
    solids.append(make_screw(sx, sy, H_PLATE + 1.18, nm))
for (jx, jy, nm) in [(0.0, 0.0, "Center_Jewel"), (2.6, 2.0, "Barrel_Jewel"), (-1.8, 2.4, "Escape_Jewel")]:
    solids.append(make_jewel(jx, jy, H_PLATE + 0.82, nm))

# 8. Slim Skeletonized Semi-Circular Rotor (parked bottom-left arc 185°..345°)
with BuildPart() as rot:
    with BuildSketch(Plane.XY.offset(H_PLATE + 1.50)):
        Circle(2.45)
        Circle(0.95, mode=Mode.SUBTRACT)
    extrude(amount=0.56)
    with BuildSketch(Plane.XY.offset(H_PLATE + 1.62)):
        with BuildLine():
            a0, a1 = math.radians(188), math.radians(338)
            p1 = (R_PLATE * 0.96 * math.cos(a0), R_PLATE * 0.96 * math.sin(a0))
            p2 = (R_PLATE * 0.96 * math.cos(a1), R_PLATE * 0.96 * math.sin(a1))
            p3 = (3.8 * math.cos(a1), 3.8 * math.sin(a1))
            p4 = (3.8 * math.cos(a0), 3.8 * math.sin(a0))
            CenterArc((0, 0), R_PLATE * 0.96, 188, 150)
            Line(p2, p3)
            CenterArc((0, 0), 3.8, 338, -150)
            Line(p4, p1)
        make_face()
        with BuildLine():
            q1 = (9.4 * math.cos(math.radians(205)), 9.4 * math.sin(math.radians(205)))
            q2 = (9.4 * math.cos(math.radians(321)), 9.4 * math.sin(math.radians(321)))
            q3 = (5.0 * math.cos(math.radians(321)), 5.0 * math.sin(math.radians(321)))
            q4 = (5.0 * math.cos(math.radians(205)), 5.0 * math.sin(math.radians(205)))
            CenterArc((0, 0), 9.4, 205, 116)
            Line(q2, q3)
            CenterArc((0, 0), 5.0, 321, -116)
            Line(q4, q1)
        make_face(mode=Mode.SUBTRACT)
    extrude(amount=0.44)
    with BuildSketch(Plane.XY.offset(H_PLATE + 1.48)):
        with BuildLine():
            r1 = (R_PLATE * 0.97 * math.cos(math.radians(188)), R_PLATE * 0.97 * math.sin(math.radians(188)))
            r2 = (R_PLATE * 0.97 * math.cos(math.radians(338)), R_PLATE * 0.97 * math.sin(math.radians(338)))
            r3 = (10.3 * math.cos(math.radians(338)), 10.3 * math.sin(math.radians(338)))
            r4 = (10.3 * math.cos(math.radians(188)), 10.3 * math.sin(math.radians(188)))
            CenterArc((0, 0), R_PLATE * 0.97, 188, 150)
            Line(r2, r3)
            CenterArc((0, 0), 10.3, 338, -150)
            Line(r4, r1)
        make_face()
    extrude(amount=0.78)
rotor = rot.part
rotor.label = "Automatic_Rotor_Skeleton"
rotor.color = Color(0.76, 0.78, 0.83)
solids.append(rotor)

part = Compound(children=solids)
export_step(part, r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\cad\miyota_9015.step")
print(f"Exported Miyota 9015 CAD with {len(solids)} solids.")

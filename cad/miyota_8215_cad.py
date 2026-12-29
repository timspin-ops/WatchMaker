import math
from build123d import *

# Parametric Miyota 8215 Family Base (Ø26.00 mm x 5.67 mm H, 21,600 vph / 3 Hz, 21 jewels)
# Rear-view layout grounded in public horological architecture (crown at 3 o'clock / +X):
#   - Upper-right (1 to 3 o'clock): Balance cock + Parashock + golden balance wheel
#   - Upper-left to center: Industrial brushed nickel-silver bridge over warm brass mainplate
#     with exposed ratchet wheel, crown wheel & reduction gear
#   - Lower half: Semi-circular brushed metal rotor with cutout held by 1 large central screw
#
# Tooth count honesty note:
#   - Escape wheel = 15T (standard 3 Hz lever escapement fact).
#   - Other gear tooth counts are VISUAL APPROXIMATIONS (Miyota does not publish full tooth tables).
R_PLATE = 13.00
H_PLATE = 1.75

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

def make_screw(x, y, z_top, name, head_r=0.78, head_h=0.44, slot_w=0.18, color=(0.78, 0.80, 0.84)):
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

def make_jewel(x, y, z, name, outer_r=0.68, bore_r=0.20, h=0.34):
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

# 1. Industrial Warm Brass Mainplate (Ø26.00 mm)
with BuildPart() as mp:
    with BuildSketch(Plane.XY):
        Circle(R_PLATE)
        Circle(0.80, mode=Mode.SUBTRACT)
    extrude(amount=H_PLATE)
    for (wx, wy, wr, d) in [(-4.2, 4.6, 5.4, 0.45), (5.6, 3.8, 4.8, 0.34)]:
        with BuildSketch(Plane.XY.offset(H_PLATE - d)):
            with Locations((wx, wy)):
                Circle(wr)
        extrude(amount=d + 0.18, mode=Mode.SUBTRACT)
mainplate = mp.part
mainplate.label = "Mainplate_Brass"
mainplate.color = Color(0.82, 0.68, 0.38)
solids.append(mainplate)

# 2. Barrel & Ratchet / Crown / Reduction (upper-left)
barrel = make_gear(5.15, 4.82, 1.15, n_teeth=78, bore_r=1.08).moved(Location((-4.2, 4.6, H_PLATE - 0.40)))
barrel.label = "Mainspring_Barrel_Approx"
barrel.color = Color(0.82, 0.56, 0.28)
solids.append(barrel)

with BuildPart() as btb:
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.40)):
        with Locations((-2.6, 3.6)):
            SlotOverall(13.2, 8.8, rotation=-18)
    extrude(amount=0.86)
bridge = btb.part
bridge.label = "Barrel_Train_Bridge"
bridge.color = Color(0.76, 0.78, 0.80)
solids.append(bridge)

ratchet = make_gear(3.85, 3.50, 0.40, n_teeth=56, bore_r=0.80).moved(Location((-4.2, 4.6, H_PLATE + 1.28)))
ratchet.label = "Ratchet_Wheel_Approx"
ratchet.color = Color(0.84, 0.86, 0.90)
solids.append(ratchet)
solids.append(make_screw(-4.2, 4.6, H_PLATE + 1.88, "Ratchet_Screw", head_r=0.88))

reduction_w = make_gear(2.20, 2.02, 0.36, n_teeth=38, bore_r=0.45).moved(Location((-6.4, 0.4, H_PLATE + 1.28)))
reduction_w.label = "Reduction_Wheel_Approx"
reduction_w.color = Color(0.82, 0.85, 0.88)
solids.append(reduction_w)

escape_w = make_gear(2.00, 1.66, 0.24, n_teeth=15, bore_r=0.34, spokes=3, rim_w=0.28, hub_r=0.55).moved(Location((2.2, 2.2, H_PLATE - 0.04)))
escape_w.label = "Escape_Wheel_15T"
escape_w.color = Color(0.92, 0.76, 0.34)
solids.append(escape_w)

# 3. Balance Wheel, Hairspring & Balance Cock (1 to 3 o'clock — upper right!)
BX, BY = 5.6, 3.8
with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.14)):
        with Locations((BX, BY)):
            Circle(4.15)
            Circle(3.60, mode=Mode.SUBTRACT)
            for s in range(3):
                Rectangle(7.2, 0.34, rotation=s * 120.0 + 18.0)
    extrude(amount=0.36)
bal_wheel = bw.part
bal_wheel.label = "Balance_Wheel"
bal_wheel.color = Color(0.94, 0.74, 0.22)
solids.append(bal_wheel)

with BuildPart() as hs:
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.50)):
        with Locations((BX, BY)):
            for r in [1.02, 1.38, 1.74, 2.10]:
                Circle(r + 0.055)
                Circle(r, mode=Mode.SUBTRACT)
    extrude(amount=0.12)
hairspring = hs.part
hairspring.label = "Hairspring"
hairspring.color = Color(0.08, 0.24, 0.85)
solids.append(hairspring)

with BuildPart() as bc:
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.72)):
        with Locations((BX - 1.4, BY + 2.2)):
            SlotOverall(7.4, 2.45, rotation=-56)
        with Locations((BX, BY)):
            Circle(1.75)
    extrude(amount=0.60)
bal_cock = bc.part
bal_cock.label = "Balance_Cock_Parashock"
bal_cock.color = Color(0.79, 0.81, 0.84)
solids.append(bal_cock)

solids.append(make_jewel(BX, BY, H_PLATE + 0.98, "Parashock_Jewel", outer_r=0.78, bore_r=0.22, h=0.36))
solids.append(make_screw(BX - 2.6, BY + 4.1, H_PLATE + 1.50, "Balance_Cock_Screw", head_r=0.80))

# 4. Winding Stem & Crown at 3 o'clock (+X)
with BuildPart() as st:
    with BuildSketch(Plane.YZ.offset(R_PLATE - 2.4)):
        Circle(0.50)
    extrude(amount=4.0)
    with BuildSketch(Plane.YZ.offset(R_PLATE + 1.6)):
        Circle(2.05)
    extrude(amount=2.1)
stem = st.part
stem.label = "Winding_Stem_Crown"
stem.color = Color(0.84, 0.86, 0.90)
solids.append(stem)

# 5. Bridge Screws & Rubies
for (sx, sy, nm) in [(-0.8, 6.4, "Bridge_Screw_1"), (0.4, 1.4, "Bridge_Screw_2")]:
    solids.append(make_screw(sx, sy, H_PLATE + 1.44, nm))
for (jx, jy, nm) in [(-0.8, 3.8, "Train_Jewel_1"), (1.2, 4.6, "Train_Jewel_2"), (2.2, 2.2, "Escape_Jewel")]:
    solids.append(make_jewel(jx, jy, H_PLATE + 0.96, nm))

# 6. Semi-Circular Brushed Rotor (lower half 190°..350°) + 1 prominent central slotted screw!
with BuildPart() as rot:
    with BuildSketch(Plane.XY.offset(H_PLATE + 2.08)):
        Circle(2.55)
        Circle(1.00, mode=Mode.SUBTRACT)
    extrude(amount=0.72)
    with BuildSketch(Plane.XY.offset(H_PLATE + 2.24)):
        with BuildLine():
            a0, a1 = math.radians(190), math.radians(350)
            p1 = (R_PLATE * 0.96 * math.cos(a0), R_PLATE * 0.96 * math.sin(a0))
            p2 = (R_PLATE * 0.96 * math.cos(a1), R_PLATE * 0.96 * math.sin(a1))
            p3 = (4.0 * math.cos(a1), 4.0 * math.sin(a1))
            p4 = (4.0 * math.cos(a0), 4.0 * math.sin(a0))
            CenterArc((0, 0), R_PLATE * 0.96, 190, 160)
            Line(p2, p3)
            CenterArc((0, 0), 4.0, 350, -160)
            Line(p4, p1)
        make_face()
        # Iconic Miyota dual arc cutout feel (simplified clean slot)
        with Locations((0.0, -6.2)):
            SlotOverall(7.6, 1.55)
    extrude(amount=0.62)
    with BuildSketch(Plane.XY.offset(H_PLATE + 2.08)):
        with BuildLine():
            r1 = (R_PLATE * 0.97 * math.cos(math.radians(190)), R_PLATE * 0.97 * math.sin(math.radians(190)))
            r2 = (R_PLATE * 0.97 * math.cos(math.radians(350)), R_PLATE * 0.97 * math.sin(math.radians(350)))
            r3 = (10.2 * math.cos(math.radians(350)), 10.2 * math.sin(math.radians(350)))
            r4 = (10.2 * math.cos(math.radians(190)), 10.2 * math.sin(math.radians(190)))
            CenterArc((0, 0), R_PLATE * 0.97, 190, 160)
            Line(r2, r3)
            CenterArc((0, 0), 10.2, 350, -160)
            Line(r4, r1)
        make_face()
    extrude(amount=1.08)
rotor = rot.part
rotor.label = "Automatic_Rotor_Semicircle"
rotor.color = Color(0.75, 0.77, 0.80)
solids.append(rotor)
solids.append(make_screw(0.0, 0.0, H_PLATE + 3.04, "Rotor_Center_Screw", head_r=1.30))

part = Compound(children=solids)
export_step(part, r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\cad\miyota_8215.step")
print(f"Exported Miyota 8215 CAD with {len(solids)} solids.")

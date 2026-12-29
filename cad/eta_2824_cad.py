import math
from build123d import *

# Parametric ETA 2824-2 / Sellita SW200-1 / PT5000 Family Base (Ø25.60 mm x 4.60 mm H, 28,800 vph / 4 Hz, 25/26 jewels)
# Rear-view layout grounded in public horological architecture (crown at 3 o'clock / +X):
#   - Upper half: Semi-circular rhodium ball-bearing oscillating weight (parked cleanly upward)
#   - Bottom/lower-right edge: Slender balance cock with Incabloc lyre spring, Etachron regulator & golden balance wheel
#   - Center/left: Stepped rhodium mainplate with circular perlage, brass train wheels & blued/steel screws
#   - Upper-right: Automatic winding module bridge with dual reversing wheels
#
# Tooth count honesty note:
#   - Escape wheel = 15 teeth (standard 4 Hz Swiss lever escapement fact).
#   - Barrel, center, third, fourth, reversing, and ratchet wheel tooth counts are VISUAL
#     APPROXIMATIONS matched to wheel diameters — ETA does not publish full tooth-count tables.
R_PLATE = 12.80
H_PLATE = 1.48

def make_gear(outer_r, root_r, thickness, n_teeth, bore_r=0.60, spokes=0, rim_w=0.42, hub_r=0.95):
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
            if spokes > 0 and (root_r - rim_w) > (hub_r + 0.32):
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

def make_screw(x, y, z_top, name, head_r=0.76, head_h=0.42, slot_w=0.17, color=(0.10, 0.24, 0.72)):
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top - head_h)):
            Circle(head_r)
        extrude(amount=head_h)
        with BuildSketch(Plane.XY.offset(z_top - 0.20)):
            Rectangle(head_r * 2.2, slot_w)
        extrude(amount=0.28, mode=Mode.SUBTRACT)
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

# 1. MAINPLATE (Ø25.60 mm stepped rhodium plate)
with BuildPart() as mp:
    with BuildSketch(Plane.XY):
        Circle(R_PLATE)
        Circle(0.80, mode=Mode.SUBTRACT)
    extrude(amount=H_PLATE)
    for (wx, wy, wr, d) in [(-4.8, 3.6, 5.4, 0.45), (0.0, 0.0, 3.6, 0.30), (3.8, -6.0, 4.9, 0.34)]:
        with BuildSketch(Plane.XY.offset(H_PLATE - d)):
            with Locations((wx, wy)):
                Circle(wr)
        extrude(amount=d + 0.18, mode=Mode.SUBTRACT)
mainplate = mp.part
mainplate.label = "Mainplate"
mainplate.color = Color(0.75, 0.77, 0.80)
solids.append(mainplate)

# 2. MAINSPRING BARREL (approx 80T standard architecture)
barrel = make_gear(5.25, 4.95, 1.05, n_teeth=80, bore_r=1.08).moved(Location((-4.8, 3.6, H_PLATE - 0.40)))
barrel.label = "Mainspring_Barrel_Approx"
barrel.color = Color(0.84, 0.56, 0.28)
solids.append(barrel)

# 3. GOING TRAIN WHEELS (Center/Third = visual approx; Escape = exact 15T)
fourth_w = make_gear(3.45, 3.22, 0.32, n_teeth=64, bore_r=0.65, spokes=5, rim_w=0.35, hub_r=0.92).moved(Location((0.0, 0.0, H_PLATE - 0.10)))
fourth_w.label = "Sweep_Fourth_Wheel_Approx"
fourth_w.color = Color(0.90, 0.73, 0.30)
solids.append(fourth_w)

third_w = make_gear(2.55, 2.36, 0.28, n_teeth=52, bore_r=0.45, spokes=4, rim_w=0.28, hub_r=0.72).moved(Location((-2.8, -2.4, H_PLATE - 0.08)))
third_w.label = "Third_Wheel_Approx"
third_w.color = Color(0.90, 0.73, 0.30)
solids.append(third_w)

escape_w = make_gear(2.05, 1.68, 0.24, n_teeth=15, bore_r=0.34, spokes=3, rim_w=0.30, hub_r=0.58).moved(Location((1.8, -3.8, H_PLATE - 0.06)))
escape_w.label = "Escape_Wheel_15T"
escape_w.color = Color(0.92, 0.76, 0.34)
solids.append(escape_w)

# 4. AUTOMATIC WINDING MODULE & DUAL REVERSING WHEELS (upper right)
with BuildPart() as awb:
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.38)):
        with Locations((3.2, 3.8)):
            SlotOverall(11.4, 7.6, rotation=-24)
    extrude(amount=0.80)
auto_mod = awb.part
auto_mod.label = "Auto_Winding_Bridge"
auto_mod.color = Color(0.80, 0.82, 0.86)
solids.append(auto_mod)

rev1 = make_gear(2.15, 1.98, 0.36, n_teeth=42, bore_r=0.42).moved(Location((2.2, 4.4, H_PLATE + 1.18)))
rev1.label = "Reversing_Wheel_1_Approx"
rev1.color = Color(0.92, 0.44, 0.32)
solids.append(rev1)

rev2 = make_gear(1.95, 1.79, 0.36, n_teeth=38, bore_r=0.42).moved(Location((5.2, 2.2, H_PLATE + 1.18)))
rev2.label = "Reversing_Wheel_2_Approx"
rev2.color = Color(0.92, 0.44, 0.32)
solids.append(rev2)

# 5. BARREL BRIDGE (left)
with BuildPart() as bb:
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.35)):
        with Locations((-4.8, 3.6)):
            Circle(5.95)
    extrude(amount=0.72)
barrel_bridge = bb.part
barrel_bridge.label = "Barrel_Bridge"
barrel_bridge.color = Color(0.78, 0.80, 0.84)
solids.append(barrel_bridge)

ratchet = make_gear(3.65, 3.30, 0.38, n_teeth=56, bore_r=0.78).moved(Location((-4.8, 3.6, H_PLATE + 1.08)))
ratchet.label = "Ratchet_Wheel_Approx"
ratchet.color = Color(0.86, 0.88, 0.92)
solids.append(ratchet)
solids.append(make_screw(-4.8, 3.6, H_PLATE + 1.66, "Ratchet_Screw", head_r=0.88))

# 6. BALANCE WHEEL, HAIRSPRING, BALANCE COCK & ETACHRON / INCABLOC (bottom / lower-right)
BX, BY = 3.8, -6.0
with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.10)):
        with Locations((BX, BY)):
            Circle(4.15)
            Circle(3.58, mode=Mode.SUBTRACT)
            for s in range(3):
                ang = s * 120.0 + 12.0
                Rectangle(7.2, 0.34, rotation=ang)
    extrude(amount=0.36)
bal_wheel = bw.part
bal_wheel.label = "Balance_Wheel"
bal_wheel.color = Color(0.95, 0.74, 0.22)
solids.append(bal_wheel)

with BuildPart() as hs:
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.46)):
        with Locations((BX, BY)):
            for r in [1.05, 1.42, 1.80, 2.18]:
                Circle(r + 0.055)
                Circle(r, mode=Mode.SUBTRACT)
    extrude(amount=0.14)
hairspring = hs.part
hairspring.label = "Hairspring"
hairspring.color = Color(0.08, 0.24, 0.85)
solids.append(hairspring)

with BuildPart() as bc:
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.68)):
        with Locations((BX + 2.4, BY - 1.2)):
            SlotOverall(7.2, 2.30, rotation=-26)
        with Locations((BX, BY)):
            Circle(1.75)
    extrude(amount=0.58)
bal_cock = bc.part
bal_cock.label = "Balance_Cock_Etachron"
bal_cock.color = Color(0.81, 0.83, 0.87)
solids.append(bal_cock)

solids.append(make_jewel(BX, BY, H_PLATE + 0.92, "Incabloc_Cap_Jewel", outer_r=0.78, bore_r=0.22, h=0.38))
solids.append(make_screw(BX + 4.5, BY - 2.1, H_PLATE + 1.48, "Balance_Cock_Screw", head_r=0.80))

# 7. Winding Stem & Crown at 3 o'clock (+X)
with BuildPart() as st:
    with BuildSketch(Plane.YZ.offset(R_PLATE - 2.6)):
        Circle(0.50)
    extrude(amount=4.0)
    with BuildSketch(Plane.YZ.offset(R_PLATE + 1.4)):
        Circle(2.05)
    extrude(amount=2.1)
stem = st.part
stem.label = "Winding_Stem_Crown"
stem.color = Color(0.84, 0.86, 0.90)
solids.append(stem)

# 8. Screws & Jewels
for (sx, sy, nm) in [(0.4, 5.2, "Auto_Screw_1"), (6.8, 3.2, "Auto_Screw_2"), (-8.2, 5.4, "Barrel_Screw_1")]:
    solids.append(make_screw(sx, sy, H_PLATE + 1.40, nm))
for (jx, jy, nm) in [(0.0, 0.0, "Center_Jewel"), (-2.8, -2.4, "Third_Jewel"), (1.8, -3.8, "Escape_Jewel")]:
    solids.append(make_jewel(jx, jy, H_PLATE + 0.86, nm))

# 9. SEMI-CIRCULAR BALL-BEARING OSCILLATING WEIGHT (parked upper arc)
with BuildPart() as rot:
    with BuildSketch(Plane.XY.offset(H_PLATE + 1.85)):
        Circle(2.55)
        Circle(1.00, mode=Mode.SUBTRACT)
    extrude(amount=0.66)
    with BuildSketch(Plane.XY.offset(H_PLATE + 1.98)):
        with BuildLine():
            a0, a1 = math.radians(12), math.radians(168)
            p1 = (R_PLATE * 0.96 * math.cos(a0), R_PLATE * 0.96 * math.sin(a0))
            p2 = (R_PLATE * 0.96 * math.cos(a1), R_PLATE * 0.96 * math.sin(a1))
            p3 = (4.0 * math.cos(a1), 4.0 * math.sin(a1))
            p4 = (4.0 * math.cos(a0), 4.0 * math.sin(a0))
            CenterArc((0, 0), R_PLATE * 0.96, 12, 156)
            Line(p2, p3)
            CenterArc((0, 0), 4.0, 168, -156)
            Line(p4, p1)
        make_face()
    extrude(amount=0.52)
    with BuildSketch(Plane.XY.offset(H_PLATE + 1.82)):
        with BuildLine():
            r1 = (R_PLATE * 0.97 * math.cos(math.radians(12)), R_PLATE * 0.97 * math.sin(math.radians(12)))
            r2 = (R_PLATE * 0.97 * math.cos(math.radians(168)), R_PLATE * 0.97 * math.sin(math.radians(168)))
            r3 = (9.9 * math.cos(math.radians(168)), 9.9 * math.sin(math.radians(168)))
            r4 = (9.9 * math.cos(math.radians(12)), 9.9 * math.sin(math.radians(12)))
            CenterArc((0, 0), R_PLATE * 0.97, 12, 156)
            Line(r2, r3)
            CenterArc((0, 0), 9.9, 168, -156)
            Line(r4, r1)
        make_face()
    extrude(amount=0.95)
rotor = rot.part
rotor.label = "Automatic_Rotor_Semicircle"
rotor.color = Color(0.76, 0.78, 0.83)
solids.append(rotor)

# Ball bearings visible around center hub
for i in range(5):
    ang = i * (2.0 * math.pi / 5.0)
    with BuildPart() as ball:
        with Locations((1.65 * math.cos(ang), 1.65 * math.sin(ang), H_PLATE + 2.28)):
            Sphere(0.32)
    b = ball.part
    b.label = f"Bearing_Ball_{i+1}"
    b.color = Color(0.92, 0.94, 0.98)
    solids.append(b)

part = Compound(children=solids)
export_step(part, r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\cad\eta_2824_sw200.step")
print(f"Exported ETA 2824-2 CAD with {len(solids)} solids.")

import math
from build123d import *

# Parametric Valjoux / ETA 7750 / Sellita SW500 Family Base (Ø30.00 mm x 7.90 mm H, 28,800 vph / 4 Hz, 25 jewels)
# Rear-view layout grounded in public horological architecture (crown at 3h, pushers at 2h & 4h):
#   - Upper-center: Stamped multi-tiered star-shaped steel CHRONOGRAPH CAM (NOT a column wheel!)
#   - Center: Layered operating levers, blocking lever, reset hammer & oscillating pinion bridge
#   - Lower-left (7 to 8 o'clock): Balance cock + Incabloc lyre + golden balance wheel
#   - Bottom arc: Semi-circular rhodium oscillating weight (parked low to expose the chrono cam!)
#
# Tooth count honesty note:
#   - Escape wheel = 15T (standard 4 Hz Swiss lever escapement fact).
#   - All other gear/cam counts are VISUAL APPROXIMATIONS (ETA does not publish full tooth tables).
R_PLATE = 15.00
H_PLATE = 2.05

def make_gear(outer_r, root_r, thickness, n_teeth, bore_r=0.58, spokes=0, rim_w=0.40, hub_r=0.92):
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

def make_screw(x, y, z_top, name, head_r=0.80, head_h=0.46, slot_w=0.18, color=(0.80, 0.83, 0.88)):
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

def make_jewel(x, y, z, name, outer_r=0.72, bore_r=0.21, h=0.36):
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

# 1. Thick Mainplate (Ø30.00 mm)
with BuildPart() as mp:
    with BuildSketch(Plane.XY):
        Circle(R_PLATE)
        Circle(0.85, mode=Mode.SUBTRACT)
    extrude(amount=H_PLATE)
    for (wx, wy, wr, d) in [(6.2, 4.8, 5.8, 0.50), (-6.8, -5.8, 5.4, 0.40)]:
        with BuildSketch(Plane.XY.offset(H_PLATE - d)):
            with Locations((wx, wy)):
                Circle(wr)
        extrude(amount=d + 0.20, mode=Mode.SUBTRACT)
mainplate = mp.part
mainplate.label = "Mainplate"
mainplate.color = Color(0.75, 0.77, 0.80)
solids.append(mainplate)

# 2. Barrel & Chronograph Runner Wheels
barrel = make_gear(5.65, 5.30, 1.30, n_teeth=82, bore_r=1.15).moved(Location((6.2, 4.8, H_PLATE - 0.45)))
barrel.label = "Mainspring_Barrel_Approx"
barrel.color = Color(0.84, 0.56, 0.28)
solids.append(barrel)

runner = make_gear(3.65, 3.40, 0.36, n_teeth=60, bore_r=0.65, spokes=5, rim_w=0.34, hub_r=0.95).moved(Location((1.8, 4.2, H_PLATE + 0.42)))
runner.label = "Chrono_Runner_Approx"
runner.color = Color(0.92, 0.75, 0.28)
solids.append(runner)

escape_w = make_gear(2.15, 1.78, 0.26, n_teeth=15, bore_r=0.36, spokes=3, rim_w=0.30, hub_r=0.58).moved(Location((-2.8, -4.4, H_PLATE - 0.05)))
escape_w.label = "Escape_Wheel_15T"
escape_w.color = Color(0.92, 0.76, 0.34)
solids.append(escape_w)

# 3. Upper Chronograph Bridge Plate
with BuildPart() as cb:
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.78)):
        with Locations((0.0, 3.6)):
            SlotOverall(21.5, 11.4, rotation=0)
    extrude(amount=0.88)
chrono_bridge = cb.part
chrono_bridge.label = "Chronograph_Bridge"
chrono_bridge.color = Color(0.79, 0.81, 0.85)
solids.append(chrono_bridge)

# 4. SIGNATURE VALJOUX 7750 MULTI-TIERED STAR-SHAPED CHRONOGRAPH CAM (upper-center!)
cam_base = make_gear(3.45, 2.75, 0.55, n_teeth=9, bore_r=0.72).moved(Location((-1.8, 6.2, H_PLATE + 1.68)))
cam_base.label = "Chrono_Shuttle_Cam_Lower"
cam_base.color = Color(0.86, 0.88, 0.92)
solids.append(cam_base)

cam_top = make_gear(2.65, 2.15, 0.42, n_teeth=6, bore_r=0.72).moved(Location((-1.8, 6.2, H_PLATE + 2.22)))
cam_top.label = "Chrono_Shuttle_Cam_Upper"
cam_top.color = Color(0.90, 0.92, 0.96)
solids.append(cam_top)
solids.append(make_screw(-1.8, 6.2, H_PLATE + 2.86, "Cam_Pivot_Screw", head_r=0.82))

# 5. Layered Operating Lever, Blocking Lever & Reset Hammer!
with BuildPart() as op:
    with BuildSketch(Plane.XY.offset(H_PLATE + 1.68)):
        with Locations((4.8, 6.4)):
            SlotOverall(10.8, 1.85, rotation=-18)
    extrude(amount=0.45)
op_lever = op.part
op_lever.label = "Operating_Lever"
op_lever.color = Color(0.86, 0.88, 0.91)
solids.append(op_lever)

with BuildPart() as hm:
    with BuildSketch(Plane.XY.offset(H_PLATE + 1.78)):
        with Locations((0.6, 2.6)):
            SlotOverall(9.8, 2.25, rotation=24)
        with Locations((-5.4, 4.4)):
            SlotOverall(6.4, 1.65, rotation=-36)
    extrude(amount=0.48)
reset_hammer = hm.part
reset_hammer.label = "Reset_Hammer"
reset_hammer.color = Color(0.88, 0.90, 0.94)
solids.append(reset_hammer)

# 6. Balance Wheel, Hairspring, Balance Cock & Incabloc (7 to 8 o'clock — lower left!)
BX, BY = -6.8, -5.8
with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.16)):
        with Locations((BX, BY)):
            Circle(4.45)
            Circle(3.86, mode=Mode.SUBTRACT)
            for s in range(3):
                Rectangle(7.8, 0.36, rotation=s * 120.0 + 16.0)
    extrude(amount=0.40)
bal_wheel = bw.part
bal_wheel.label = "Balance_Wheel"
bal_wheel.color = Color(0.95, 0.74, 0.22)
solids.append(bal_wheel)

with BuildPart() as hs:
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.56)):
        with Locations((BX, BY)):
            for r in [1.10, 1.50, 1.90, 2.30]:
                Circle(r + 0.06)
                Circle(r, mode=Mode.SUBTRACT)
    extrude(amount=0.14)
hairspring = hs.part
hairspring.label = "Hairspring"
hairspring.color = Color(0.08, 0.24, 0.85)
solids.append(hairspring)

with BuildPart() as bc:
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.78)):
        with Locations((BX - 2.1, BY - 1.6)):
            SlotOverall(7.6, 2.50, rotation=36)
        with Locations((BX, BY)):
            Circle(1.85)
    extrude(amount=0.66)
bal_cock = bc.part
bal_cock.label = "Balance_Cock_Incabloc"
bal_cock.color = Color(0.81, 0.83, 0.87)
solids.append(bal_cock)

solids.append(make_jewel(BX, BY, H_PLATE + 1.06, "Incabloc_Jewel", outer_r=0.84, bore_r=0.22, h=0.40))
solids.append(make_screw(BX - 4.2, BY - 3.2, H_PLATE + 1.64, "Balance_Cock_Screw", head_r=0.84))

# 7. Winding Stem & Crown at 3 o'clock + Chronograph Pushers at 2 o'clock & 4 o'clock!
with BuildPart() as st:
    with BuildSketch(Plane.YZ.offset(R_PLATE - 2.6)):
        Circle(0.55)
    extrude(amount=4.4)
    with BuildSketch(Plane.YZ.offset(R_PLATE + 1.8)):
        Circle(2.25)
    extrude(amount=2.3)
stem = st.part
stem.label = "Winding_Stem_Crown"
stem.color = Color(0.84, 0.86, 0.90)
solids.append(stem)

for idx, deg in enumerate([30.0, -30.0]):
    rad = math.radians(deg)
    with BuildPart() as pu:
        with BuildSketch(Plane.YZ.offset(R_PLATE - 1.2)):
            Circle(0.75)
        extrude(amount=3.0)
        with BuildSketch(Plane.YZ.offset(R_PLATE + 1.8)):
            Circle(1.65)
        extrude(amount=2.0)
    pusher = pu.part.rotate(Axis.Z, deg)
    pusher.label = f"Chrono_Pusher_{'2h' if idx == 0 else '4h'}"
    pusher.color = Color(0.88, 0.90, 0.94)
    solids.append(pusher)

# 8. Screws & Jewels
for (sx, sy, nm) in [(8.8, 5.2, "Chrono_Screw_1"), (-8.6, 5.0, "Chrono_Screw_2"), (4.6, 1.8, "Chrono_Screw_3"), (-4.2, 1.4, "Hammer_Screw")]:
    solids.append(make_screw(sx, sy, H_PLATE + 2.08, nm))
for (jx, jy, nm) in [(0.0, 0.0, "Center_Jewel"), (1.8, 4.2, "Runner_Jewel"), (-2.8, -4.4, "Escape_Jewel")]:
    solids.append(make_jewel(jx, jy, H_PLATE + 1.50, nm))

# 9. Semi-Circular Ball-Bearing Oscillating Weight (parked at bottom arc 195°..345°!)
with BuildPart() as rot:
    with BuildSketch(Plane.XY.offset(H_PLATE + 3.05)):
        Circle(2.85)
        Circle(1.10, mode=Mode.SUBTRACT)
    extrude(amount=0.80)
    with BuildSketch(Plane.XY.offset(H_PLATE + 3.18)):
        with BuildLine():
            a0, a1 = math.radians(200), math.radians(340)
            p1 = (R_PLATE * 0.96 * math.cos(a0), R_PLATE * 0.96 * math.sin(a0))
            p2 = (R_PLATE * 0.96 * math.cos(a1), R_PLATE * 0.96 * math.sin(a1))
            p3 = (4.4 * math.cos(a1), 4.4 * math.sin(a1))
            p4 = (4.4 * math.cos(a0), 4.4 * math.sin(a0))
            CenterArc((0, 0), R_PLATE * 0.96, 200, 140)
            Line(p2, p3)
            CenterArc((0, 0), 4.4, 340, -140)
            Line(p4, p1)
        make_face()
    extrude(amount=0.66)
    with BuildSketch(Plane.XY.offset(H_PLATE + 3.02)):
        with BuildLine():
            r1 = (R_PLATE * 0.97 * math.cos(math.radians(200)), R_PLATE * 0.97 * math.sin(math.radians(200)))
            r2 = (R_PLATE * 0.97 * math.cos(math.radians(340)), R_PLATE * 0.97 * math.sin(math.radians(340)))
            r3 = (11.6 * math.cos(math.radians(340)), 11.6 * math.sin(math.radians(340)))
            r4 = (11.6 * math.cos(math.radians(200)), 11.6 * math.sin(math.radians(200)))
            CenterArc((0, 0), R_PLATE * 0.97, 200, 140)
            Line(r2, r3)
            CenterArc((0, 0), 11.6, 340, -140)
            Line(r4, r1)
        make_face()
    extrude(amount=1.22)
rotor = rot.part
rotor.label = "Automatic_Rotor_Semicircle"
rotor.color = Color(0.76, 0.78, 0.83)
solids.append(rotor)

part = Compound(children=solids)
export_step(part, r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\cad\valjoux_7750.step")
print(f"Exported Valjoux 7750 CAD with {len(solids)} solids.")

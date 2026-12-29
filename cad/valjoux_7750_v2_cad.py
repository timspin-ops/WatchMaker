import math
from build123d import *

# Valjoux / ETA 7750 / Sellita SW500 v2 — FULL-COVERAGE SCULPTED CHRONOGRAPH PLATE (Ø30.00 mm x 7.90 mm H)
# Signature stamped multi-tiered star-shaped steel CAM (NOT a column wheel!) seated in its machined upper recess,
# layered operating levers & reset hammer, balance well at 7–8 o'clock, pushers at 2h & 4h!
R_CASE = 15.80
R_PLATE = 15.00
H_MAIN = 2.05
Z_B = H_MAIN + 0.22
H_B = 1.24
Z_BT = Z_B + H_B
BX, BY = -6.4, -5.6
CX, CY = -1.6, 6.2

def make_gear(outer_r, root_r, thickness, n_teeth, bore_r=0.58, spokes=0, rim_w=0.40, hub_r=0.92):
    pts = []
    step = 2.0 * math.pi / n_teeth
    for i in range(n_teeth):
        a0 = i * step
        pts.extend([
            (root_r * math.cos(a0), root_r * math.sin(a0)),
            (root_r * math.cos(a0 + step * 0.22), root_r * math.sin(a0 + step * 0.22)),
            (outer_r * math.cos(a0 + step * 0.34), outer_r * math.sin(a0 + step * 0.34)),
            (outer_r * math.cos(a0 + step * 0.56), outer_r * math.sin(a0 + step * 0.56)),
            (root_r * math.cos(a0 + step * 0.68), root_r * math.sin(a0 + step * 0.68)),
        ])
    with BuildPart() as gp:
        with BuildSketch(Plane.XY):
            Polygon(*pts, align=None)
            if bore_r > 0.05: Circle(bore_r, mode=Mode.SUBTRACT)
            if spokes > 0 and (root_r - rim_w) > (hub_r + 0.30):
                for s in range(spokes):
                    sa = s * (2.0 * math.pi / spokes); ha = (math.pi / spokes) * 0.72
                    sp_pts = [((root_r - rim_w) * math.cos(sa - ha + 2 * ha * k / 5.0),
                               (root_r - rim_w) * math.sin(sa - ha + 2 * ha * k / 5.0)) for k in range(6)]
                    sp_pts += [(hub_r * math.cos(sa + ha - 2 * ha * k / 5.0),
                                hub_r * math.sin(sa + ha - 2 * ha * k / 5.0)) for k in range(6)]
                    Polygon(*sp_pts, align=None, mode=Mode.SUBTRACT)
        extrude(amount=thickness)
    return gp.part

def make_screw_flush(x, y, z_top, name, head_r=0.84, head_h=0.44, slot_w=0.18, color=(0.80, 0.83, 0.88)):
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top - head_h)): Circle(head_r)
        extrude(amount=head_h)
        with BuildSketch(Plane.XY.offset(z_top - 0.22)): Rectangle(head_r * 2.2, slot_w)
        extrude(amount=0.30, mode=Mode.SUBTRACT)
    p = sp.part.moved(Location((x, y, 0))); p.label = name; p.color = Color(*color); return p

def make_jewel(x, y, z_top, name, outer_r=0.72, bore_r=0.22, h=0.36):
    with BuildPart() as jp:
        with BuildSketch(Plane.XY.offset(z_top - h)):
            Circle(outer_r); Circle(bore_r, mode=Mode.SUBTRACT)
        extrude(amount=h)
    j = jp.part.moved(Location((x, y, 0))); j.label = name; j.color = Color(0.86, 0.08, 0.28); return j

solids = []

with BuildPart() as spc:
    with BuildSketch(Plane.XY):
        Circle(R_CASE); Circle(R_PLATE - 0.10, mode=Mode.SUBTRACT)
    extrude(amount=Z_BT + 0.18)
s = spc.part; s.label = "V7750_Spacer_Ring"; s.color = Color(0.26, 0.28, 0.32); solids.append(s)

with BuildPart() as mp:
    with BuildSketch(Plane.XY):
        Circle(R_PLATE); Circle(0.85, mode=Mode.SUBTRACT)
    extrude(amount=H_MAIN)
    with BuildSketch(Plane.XY.offset(H_MAIN - 0.45)):
        with Locations((BX, BY)): Circle(5.2)
    extrude(amount=0.65, mode=Mode.SUBTRACT)
m = mp.part; m.label = "Mainplate"; m.color = Color(0.70, 0.72, 0.76); solids.append(m)

barrel = make_gear(5.6, 5.25, 1.25, 82, bore_r=1.1).moved(Location((6.0, 4.4, H_MAIN - 0.42)))
barrel.label = "Mainspring_Barrel_Approx"; barrel.color = Color(0.82, 0.56, 0.28); solids.append(barrel)
ew = make_gear(2.15, 1.78, 0.26, 15, bore_r=0.36, spokes=3).moved(Location((-2.2, -4.4, H_MAIN - 0.10)))
ew.label = "Escape_Wheel_15T"; ew.color = Color(0.92, 0.76, 0.34); solids.append(ew)

screw_pts = [(9.4, 5.4, "CS1"), (10.2, -2.2, "CS2"), (4.4, -9.8, "CS3"), (-9.6, 4.8, "CS4"), (2.8, 10.2, "CS5")]
jewel_pts = [(4.2, -2.4, "CJ1"), (1.8, -5.8, "CJ2"), (6.8, 0.8, "CJ3")]

with BuildPart() as btp:
    with BuildSketch(Plane.XY.offset(Z_B)):
        Circle(R_PLATE - 0.72)
        with Locations((BX, BY)): Circle(5.25, mode=Mode.SUBTRACT)
        with Locations((CX, CY)): Circle(4.05, mode=Mode.SUBTRACT)
    extrude(amount=H_B)
    for (sx, sy, _) in screw_pts:
        with BuildSketch(Plane.XY.offset(Z_BT - 0.38)):
            with Locations((sx, sy)): Circle(1.10)
        extrude(amount=0.50, mode=Mode.SUBTRACT)
    for (jx, jy, _) in jewel_pts:
        with BuildSketch(Plane.XY.offset(Z_BT - 0.30)):
            with Locations((jx, jy)): Circle(0.86)
        extrude(amount=0.44, mode=Mode.SUBTRACT)
fb = btp.part; fb.label = "Sculpted_Full_Chrono_Bridge"; fb.color = Color(0.79, 0.81, 0.85); solids.append(fb)

for (sx, sy, nm) in screw_pts: solids.append(make_screw_flush(sx, sy, Z_BT - 0.02, nm))
for (jx, jy, nm) in jewel_pts: solids.append(make_jewel(jx, jy, Z_BT - 0.02, nm))

# Signature Valjoux 7750 Multi-Tiered Star-Shaped Chronograph CAM seated inside upper recess!
cam1 = make_gear(3.65, 2.90, 0.56, 9, bore_r=0.72).moved(Location((CX, CY, Z_BT - 0.68)))
cam1.label = "Chrono_Shuttle_Cam_Lower"; cam1.color = Color(0.86, 0.88, 0.92); solids.append(cam1)
cam2 = make_gear(2.75, 2.22, 0.42, 6, bore_r=0.72).moved(Location((CX, CY, Z_BT - 0.14)))
cam2.label = "Chrono_Shuttle_Cam_Upper"; cam2.color = Color(0.91, 0.93, 0.96); solids.append(cam2)
solids.append(make_screw_flush(CX, CY, Z_BT + 0.30, "Cam_Pivot_Screw", head_r=0.88))

# Operating lever & Reset Hammer sweeping across the top of the full bridge plate!
with BuildPart() as op:
    with BuildSketch(Plane.XY.offset(Z_BT + 0.02)):
        with Locations((4.8, 5.8)): SlotOverall(10.6, 1.95, rotation=-20)
    extrude(amount=0.42)
ol = op.part; ol.label = "Operating_Lever"; ol.color = Color(0.87, 0.89, 0.92); solids.append(ol)
with BuildPart() as hm:
    with BuildSketch(Plane.XY.offset(Z_BT + 0.04)):
        with Locations((0.8, 2.4)): SlotOverall(9.6, 2.30, rotation=24)
        with Locations((-5.6, 4.2)): SlotOverall(6.4, 1.65, rotation=-36)
    extrude(amount=0.44)
rh = hm.part; rh.label = "Reset_Hammer"; rh.color = Color(0.89, 0.91, 0.94); solids.append(rh)

# Balance Wheel, Hairspring & Sculpted Cock (7–8h well)
with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_MAIN - 0.04)):
        with Locations((BX, BY)):
            Circle(4.48); Circle(3.86, mode=Mode.SUBTRACT)
            for s in range(3): Rectangle(7.8, 0.36, rotation=s * 120.0 + 16.0)
    extrude(amount=0.42)
b = bw.part; b.label = "Balance_Wheel"; b.color = Color(0.95, 0.74, 0.22); solids.append(b)
with BuildPart() as hs:
    with BuildSketch(Plane.XY.offset(H_MAIN + 0.38)):
        with Locations((BX, BY)):
            for r in [1.10, 1.50, 1.90, 2.30]: Circle(r + 0.06); Circle(r, mode=Mode.SUBTRACT)
    extrude(amount=0.14)
h = hs.part; h.label = "Hairspring"; h.color = Color(0.08, 0.24, 0.85); solids.append(h)
with BuildPart() as bc:
    with BuildSketch(Plane.XY.offset(Z_B + 0.30)):
        with Locations((BX - 2.6, BY - 2.0)): SlotOverall(8.8, 3.65, rotation=36)
        with Locations((BX, BY)): Circle(2.0)
    extrude(amount=0.92)
c = bc.part; c.label = "Balance_Cock_Incabloc"; c.color = Color(0.82, 0.84, 0.88); solids.append(c)
solids.append(make_jewel(BX, BY, Z_BT + 0.05, "Incabloc_Jewel", outer_r=0.88, h=0.40))
solids.append(make_screw_flush(BX - 4.7, BY - 3.6, Z_BT - 0.02, "Balance_Cock_Screw", head_r=0.88))

with BuildPart() as hub:
    with BuildSketch(Plane.XY.offset(Z_BT - 0.02)):
        Circle(3.35); Circle(1.20, mode=Mode.SUBTRACT)
    extrude(amount=0.72)
bh = hub.part; bh.label = "Rotor_Ball_Bearing_Hub"; bh.color = Color(0.84, 0.86, 0.90); solids.append(bh)

with BuildPart() as st:
    with BuildSketch(Plane.YZ.offset(R_PLATE - 2.6)): Circle(0.55)
    extrude(amount=5.4)
    with BuildSketch(Plane.YZ.offset(R_CASE + 1.8)): Circle(2.25)
    extrude(amount=2.3)
stm = st.part; stm.label = "Winding_Stem_Crown"; stm.color = Color(0.86, 0.88, 0.92); solids.append(stm)
for idx, deg in enumerate([30.0, -30.0]):
    with BuildPart() as pu:
        with BuildSketch(Plane.YZ.offset(R_PLATE - 1.2)): Circle(0.76)
        extrude(amount=3.8)
        with BuildSketch(Plane.YZ.offset(R_CASE + 1.8)): Circle(1.65)
        extrude(amount=2.0)
    p = pu.part.rotate(Axis.Z, deg); p.label = f"Chrono_Pusher_{'2h' if idx == 0 else '4h'}"; p.color = Color(0.88, 0.90, 0.94); solids.append(p)

part = Compound(children=solids)
export_step(part, r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\cad\valjoux_7750_v2.step")
print(f"Exported Valjoux 7750 v2 with {len(solids)} solids.")

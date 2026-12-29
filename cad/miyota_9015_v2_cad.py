import math
from build123d import *

# Miyota 9015 v2 — FULL-COVERAGE SCULPTED SLIM PLATE (Ø26.00 mm x 3.90 mm H, 28,800 vph)
# Balance well at upper-left (10–12h), exposed ratchet well at 3h edge!
R_CASE = 13.75
R_PLATE = 13.00
H_MAIN = 1.25
Z_B = H_MAIN + 0.12
H_B = 0.86
Z_BT = Z_B + H_B
BX, BY = -4.6, 5.2
RX, RY = 5.6, -1.6

def make_gear(outer_r, root_r, thickness, n_teeth, bore_r=0.55, spokes=0, rim_w=0.38, hub_r=0.88):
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
            if spokes > 0 and (root_r - rim_w) > (hub_r + 0.28):
                for s in range(spokes):
                    sa = s * (2.0 * math.pi / spokes); ha = (math.pi / spokes) * 0.72
                    sp_pts = [((root_r - rim_w) * math.cos(sa - ha + 2 * ha * k / 5.0),
                               (root_r - rim_w) * math.sin(sa - ha + 2 * ha * k / 5.0)) for k in range(6)]
                    sp_pts += [(hub_r * math.cos(sa + ha - 2 * ha * k / 5.0),
                                hub_r * math.sin(sa + ha - 2 * ha * k / 5.0)) for k in range(6)]
                    Polygon(*sp_pts, align=None, mode=Mode.SUBTRACT)
        extrude(amount=thickness)
    return gp.part

def make_screw_flush(x, y, z_top, name, head_r=0.72, head_h=0.34, slot_w=0.16, color=(0.80, 0.83, 0.88)):
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top - head_h)): Circle(head_r)
        extrude(amount=head_h)
        with BuildSketch(Plane.XY.offset(z_top - 0.18)): Rectangle(head_r * 2.2, slot_w)
        extrude(amount=0.25, mode=Mode.SUBTRACT)
    p = sp.part.moved(Location((x, y, 0))); p.label = name; p.color = Color(*color); return p

def make_jewel(x, y, z_top, name, outer_r=0.64, bore_r=0.19, h=0.28):
    with BuildPart() as jp:
        with BuildSketch(Plane.XY.offset(z_top - h)):
            Circle(outer_r); Circle(bore_r, mode=Mode.SUBTRACT)
        extrude(amount=h)
    j = jp.part.moved(Location((x, y, 0))); j.label = name; j.color = Color(0.86, 0.08, 0.28); return j

solids = []

with BuildPart() as spc:
    with BuildSketch(Plane.XY): Circle(R_CASE); Circle(R_PLATE - 0.08, mode=Mode.SUBTRACT)
    extrude(amount=Z_BT + 0.12)
s = spc.part; s.label = "M9015_Spacer_Ring"; s.color = Color(0.26, 0.28, 0.32); solids.append(s)

with BuildPart() as mp:
    with BuildSketch(Plane.XY): Circle(R_PLATE); Circle(0.76, mode=Mode.SUBTRACT)
    extrude(amount=H_MAIN)
    for (wx, wy, wr, d) in [(BX, BY, 4.4, 0.36), (RX, RY, 4.6, 0.36)]:
        with BuildSketch(Plane.XY.offset(H_MAIN - d)):
            with Locations((wx, wy)): Circle(wr)
        extrude(amount=d + 0.16, mode=Mode.SUBTRACT)
m = mp.part; m.label = "Mainplate"; m.color = Color(0.74, 0.76, 0.80); solids.append(m)

barrel = make_gear(4.5, 4.22, 0.84, 76, bore_r=0.95).moved(Location((RX, RY, H_MAIN - 0.30)))
barrel.label = "Mainspring_Barrel_Approx"; barrel.color = Color(0.82, 0.56, 0.28); solids.append(barrel)
ew = make_gear(1.95, 1.62, 0.22, 15, bore_r=0.34, spokes=3).moved(Location((-1.8, 2.2, H_MAIN - 0.08)))
ew.label = "Escape_Wheel_15T"; ew.color = Color(0.92, 0.76, 0.34); solids.append(ew)

screw_pts = [(3.4, 8.2, "MS1"), (8.4, 4.4, "MS2"), (3.2, -8.8, "MS3"), (-5.2, -7.8, "MS4"), (-9.6, -2.2, "MS5")]
jewel_pts = [(2.2, 4.2, "MJ1"), (3.6, 2.4, "MJ2"), (-2.2, -3.2, "MJ3")]

with BuildPart() as btp:
    with BuildSketch(Plane.XY.offset(Z_B)):
        Circle(R_PLATE - 0.60)
        with Locations((BX, BY)): Circle(4.48, mode=Mode.SUBTRACT)
        with Locations((RX, RY)): Circle(4.48, mode=Mode.SUBTRACT)
    extrude(amount=H_B)
    for (sx, sy, _) in screw_pts:
        with BuildSketch(Plane.XY.offset(Z_BT - 0.30)):
            with Locations((sx, sy)): Circle(0.96)
        extrude(amount=0.42, mode=Mode.SUBTRACT)
    for (jx, jy, _) in jewel_pts:
        with BuildSketch(Plane.XY.offset(Z_BT - 0.26)):
            with Locations((jx, jy)): Circle(0.78)
        extrude(amount=0.38, mode=Mode.SUBTRACT)
fb = btp.part; fb.label = "Sculpted_Full_Bridge_Plate"; fb.color = Color(0.81, 0.83, 0.87); solids.append(fb)

for (sx, sy, nm) in screw_pts: solids.append(make_screw_flush(sx, sy, Z_BT - 0.02, nm))
for (jx, jy, nm) in jewel_pts: solids.append(make_jewel(jx, jy, Z_BT - 0.02, nm))

ratchet = make_gear(4.15, 3.80, 0.44, 56, bore_r=0.78).moved(Location((RX, RY, Z_BT - 0.56)))
ratchet.label = "Ratchet_Wheel_Approx"; ratchet.color = Color(0.86, 0.88, 0.92); solids.append(ratchet)
solids.append(make_screw_flush(RX, RY, Z_BT - 0.05, "Ratchet_Screw", head_r=1.02))

with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_MAIN - 0.05)):
        with Locations((BX, BY)):
            Circle(4.02); Circle(3.48, mode=Mode.SUBTRACT)
            for s in range(3): Rectangle(7.0, 0.32, rotation=s * 120.0 + 25.0)
    extrude(amount=0.32)
b = bw.part; b.label = "Balance_Wheel"; b.color = Color(0.95, 0.74, 0.22); solids.append(b)
with BuildPart() as hs:
    with BuildSketch(Plane.XY.offset(H_MAIN + 0.27)):
        with Locations((BX, BY)):
            for r in [1.0, 1.36, 1.72, 2.08]: Circle(r + 0.05); Circle(r, mode=Mode.SUBTRACT)
    extrude(amount=0.11)
h = hs.part; h.label = "Hairspring"; h.color = Color(0.08, 0.24, 0.85); solids.append(h)
with BuildPart() as bc:
    with BuildSketch(Plane.XY.offset(Z_B + 0.22)):
        with Locations((BX + 1.8, BY + 2.4)): SlotOverall(7.8, 3.20, rotation=52)
        with Locations((BX, BY)): Circle(1.75)
    extrude(amount=0.64)
c = bc.part; c.label = "Balance_Bridge_Parashock"; c.color = Color(0.82, 0.84, 0.88); solids.append(c)
solids.append(make_jewel(BX, BY, Z_BT + 0.04, "Parashock_Jewel", outer_r=0.78, h=0.32))
solids.append(make_screw_flush(BX + 3.1, BY + 4.2, Z_BT - 0.02, "Balance_Bridge_Screw"))

with BuildPart() as hub:
    with BuildSketch(Plane.XY.offset(Z_BT - 0.03)):
        Circle(2.85); Circle(1.02, mode=Mode.SUBTRACT)
    extrude(amount=0.52)
bh = hub.part; bh.label = "Rotor_Hub"; bh.color = Color(0.84, 0.86, 0.90); solids.append(bh)

with BuildPart() as st:
    with BuildSketch(Plane.YZ.offset(R_PLATE - 2.4)): Circle(0.46)
    extrude(amount=5.0)
    with BuildSketch(Plane.YZ.offset(R_CASE + 1.6)): Circle(1.98)
    extrude(amount=2.0)
stm = st.part; stm.label = "Winding_Stem_Crown"; stm.color = Color(0.86, 0.88, 0.92); solids.append(stm)

part = Compound(children=solids)
export_step(part, r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\cad\miyota_9015_v2.step")
print(f"Exported Miyota 9015 v2 with {len(solids)} solids.")

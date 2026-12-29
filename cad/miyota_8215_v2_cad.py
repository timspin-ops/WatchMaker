import math
from build123d import *

# Miyota 8215 v2 — FULL-COVERAGE SCULPTED INDUSTRIAL PLATE over Warm Brass Mainplate (Ø26.00 mm x 5.67 mm H)
# Balance well upper-right (1–3h), exposed ratchet & reduction well upper-left (10–11h)!
R_CASE = 13.75
R_PLATE = 13.00
H_MAIN = 1.75
Z_B = H_MAIN + 0.16
H_B = 1.08
Z_BT = Z_B + H_B
BX, BY = 5.4, 3.8
RX, RY = -4.2, 4.4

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

def make_screw_flush(x, y, z_top, name, head_r=0.78, head_h=0.40, slot_w=0.18, color=(0.78, 0.80, 0.84)):
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top - head_h)): Circle(head_r)
        extrude(amount=head_h)
        with BuildSketch(Plane.XY.offset(z_top - 0.20)): Rectangle(head_r * 2.2, slot_w)
        extrude(amount=0.28, mode=Mode.SUBTRACT)
    p = sp.part.moved(Location((x, y, 0))); p.label = name; p.color = Color(*color); return p

def make_jewel(x, y, z_top, name, outer_r=0.68, bore_r=0.20, h=0.34):
    with BuildPart() as jp:
        with BuildSketch(Plane.XY.offset(z_top - h)):
            Circle(outer_r); Circle(bore_r, mode=Mode.SUBTRACT)
        extrude(amount=h)
    j = jp.part.moved(Location((x, y, 0))); j.label = name; j.color = Color(0.86, 0.08, 0.28); return j

solids = []

with BuildPart() as spc:
    with BuildSketch(Plane.XY): Circle(R_CASE); Circle(R_PLATE - 0.08, mode=Mode.SUBTRACT)
    extrude(amount=Z_BT + 0.14)
s = spc.part; s.label = "M8215_Spacer_Ring"; s.color = Color(0.26, 0.28, 0.32); solids.append(s)

with BuildPart() as mp:
    with BuildSketch(Plane.XY): Circle(R_PLATE); Circle(0.80, mode=Mode.SUBTRACT)
    extrude(amount=H_MAIN)
    for (wx, wy, wr, d) in [(BX, BY, 4.6, 0.40), (RX, RY, 4.9, 0.42)]:
        with BuildSketch(Plane.XY.offset(H_MAIN - d)):
            with Locations((wx, wy)): Circle(wr)
        extrude(amount=d + 0.18, mode=Mode.SUBTRACT)
m = mp.part; m.label = "Mainplate_Warm_Brass"; m.color = Color(0.82, 0.68, 0.38); solids.append(m)

barrel = make_gear(4.8, 4.48, 1.10, 78, bore_r=1.0).moved(Location((RX, RY, H_MAIN - 0.38)))
barrel.label = "Mainspring_Barrel_Approx"; barrel.color = Color(0.82, 0.56, 0.28); solids.append(barrel)
ew = make_gear(1.98, 1.64, 0.24, 15, bore_r=0.34, spokes=3).moved(Location((1.8, 2.0, H_MAIN - 0.08)))
ew.label = "Escape_Wheel_15T"; ew.color = Color(0.92, 0.76, 0.34); solids.append(ew)

screw_pts = [(-8.6, -2.2, "KS1"), (-4.2, -8.4, "KS2"), (3.8, -8.2, "KS3"), (8.8, -2.8, "KS4"), (-0.2, 9.6, "KS5")]
jewel_pts = [(-1.8, -3.6, "KJ1"), (2.8, -3.8, "KJ2"), (-0.6, 4.2, "KJ3")]

with BuildPart() as btp:
    with BuildSketch(Plane.XY.offset(Z_B)):
        Circle(R_PLATE - 0.68)
        with Locations((BX, BY)): Circle(4.62, mode=Mode.SUBTRACT)
        with Locations((RX, RY)): Circle(4.68, mode=Mode.SUBTRACT)
    extrude(amount=H_B)
    for (sx, sy, _) in screw_pts:
        with BuildSketch(Plane.XY.offset(Z_BT - 0.34)):
            with Locations((sx, sy)): Circle(1.02)
        extrude(amount=0.45, mode=Mode.SUBTRACT)
    for (jx, jy, _) in jewel_pts:
        with BuildSketch(Plane.XY.offset(Z_BT - 0.28)):
            with Locations((jx, jy)): Circle(0.82)
        extrude(amount=0.40, mode=Mode.SUBTRACT)
fb = btp.part; fb.label = "Sculpted_Full_Bridge_Plate"; fb.color = Color(0.77, 0.79, 0.82); solids.append(fb)

for (sx, sy, nm) in screw_pts: solids.append(make_screw_flush(sx, sy, Z_BT - 0.02, nm))
for (jx, jy, nm) in jewel_pts: solids.append(make_jewel(jx, jy, Z_BT - 0.02, nm))

ratchet = make_gear(4.32, 3.96, 0.48, 56, bore_r=0.80).moved(Location((RX, RY, Z_BT - 0.64)))
ratchet.label = "Ratchet_Wheel_Approx"; ratchet.color = Color(0.85, 0.87, 0.90); solids.append(ratchet)
solids.append(make_screw_flush(RX, RY, Z_BT - 0.05, "Ratchet_Screw", head_r=1.08))

with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_MAIN - 0.06)):
        with Locations((BX, BY)):
            Circle(4.15); Circle(3.58, mode=Mode.SUBTRACT)
            for s in range(3): Rectangle(7.2, 0.34, rotation=s * 120.0 + 18.0)
    extrude(amount=0.36)
b = bw.part; b.label = "Balance_Wheel"; b.color = Color(0.95, 0.74, 0.22); solids.append(b)
with BuildPart() as hs:
    with BuildSketch(Plane.XY.offset(H_MAIN + 0.30)):
        with Locations((BX, BY)):
            for r in [1.02, 1.38, 1.74, 2.10]: Circle(r + 0.055); Circle(r, mode=Mode.SUBTRACT)
    extrude(amount=0.12)
h = hs.part; h.label = "Hairspring"; h.color = Color(0.08, 0.24, 0.85); solids.append(h)
with BuildPart() as bc:
    with BuildSketch(Plane.XY.offset(Z_B + 0.28)):
        with Locations((BX - 1.6, BY + 2.6)): SlotOverall(8.0, 3.45, rotation=-56)
        with Locations((BX, BY)): Circle(1.80)
    extrude(amount=0.80)
c = bc.part; c.label = "Balance_Cock_Parashock"; c.color = Color(0.80, 0.82, 0.85); solids.append(c)
solids.append(make_jewel(BX, BY, Z_BT + 0.04, "Parashock_Jewel", outer_r=0.82, h=0.36))
solids.append(make_screw_flush(BX - 2.8, BY + 4.4, Z_BT - 0.02, "Balance_Cock_Screw"))

with BuildPart() as hub:
    with BuildSketch(Plane.XY.offset(Z_BT - 0.03)):
        Circle(2.95); Circle(1.06, mode=Mode.SUBTRACT)
    extrude(amount=0.60)
bh = hub.part; bh.label = "Rotor_Hub"; bh.color = Color(0.82, 0.84, 0.88); solids.append(bh)

with BuildPart() as st:
    with BuildSketch(Plane.YZ.offset(R_PLATE - 2.4)): Circle(0.50)
    extrude(amount=5.0)
    with BuildSketch(Plane.YZ.offset(R_CASE + 1.6)): Circle(2.05)
    extrude(amount=2.1)
stm = st.part; stm.label = "Winding_Stem_Crown"; stm.color = Color(0.86, 0.88, 0.92); solids.append(stm)

part = Compound(children=solids)
export_step(part, r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\cad\miyota_8215_v2.step")
print(f"Exported Miyota 8215 v2 with {len(solids)} solids.")

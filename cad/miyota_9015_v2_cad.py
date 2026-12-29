import math
from build123d import *

# Miyota 9015 v3 — HIGH-CONTRAST SLIM SCULPTED PLATES, ZERO Z-FIGHTING
# (Ø26.00 mm x 3.90 mm H, 28,800 vph)
R_CASE = 13.75
R_PLATE = 13.00
H_MAIN = 1.25
Z_B = H_MAIN + 0.12
H_B = 0.86
Z_BT = Z_B + H_B          # 2.23
Z_COCK_BOT = Z_BT + 0.08  # 2.31 (strictly ABOVE bridge -> zero Z-fighting!)
H_COCK = 0.36
Z_COCK_TOP = Z_COCK_BOT + H_COCK  # 2.67
BX, BY = -4.6, 5.2
RX, RY = 5.6, -1.6

def make_gear(outer_r, root_r, thickness, n_teeth, bore_r=0.55, spokes=0, rim_w=0.38, hub_r=0.88):
    pts, step = [], 2.0 * math.pi / n_teeth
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

def make_screw_with_slot(x, y, z_top, name, head_r=0.72, head_h=0.34, slot_w=0.19, slot_rot=0.0, color=(0.68, 0.71, 0.76)):
    parts = []
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top - head_h)): Circle(head_r)
        extrude(amount=head_h)
        with BuildSketch(Plane.XY.offset(z_top - 0.15)): Rectangle(head_r * 2.15, slot_w, rotation=slot_rot)
        extrude(amount=0.22, mode=Mode.SUBTRACT)
    head = sp.part.moved(Location((x, y, 0))); head.label = name; head.color = Color(*color); parts.append(head)
    with BuildPart() as sl:
        with BuildSketch(Plane.XY.offset(z_top - 0.13)): Rectangle(head_r * 1.92, slot_w * 0.88, rotation=slot_rot)
        extrude(amount=0.13)
    inlay = sl.part.moved(Location((x, y, 0))); inlay.label = f"{name}_Slot_Dark"; inlay.color = Color(0.08, 0.09, 0.11); parts.append(inlay)
    return parts

def make_jewel_chaton(x, y, z_top, name, outer_r=0.64, bore_r=0.19, h=0.28, chaton_color=(0.46, 0.48, 0.52)):
    parts = []
    with BuildPart() as ring:
        with BuildSketch(Plane.XY.offset(z_top - h)): Circle(outer_r + 0.15); Circle(outer_r - 0.02, mode=Mode.SUBTRACT)
        extrude(amount=h + 0.03)
    ch = ring.part.moved(Location((x, y, 0))); ch.label = f"{name}_Chaton"; ch.color = Color(*chaton_color); parts.append(ch)
    with BuildPart() as jp:
        with BuildSketch(Plane.XY.offset(z_top - h + 0.02)): Circle(outer_r); Circle(bore_r, mode=Mode.SUBTRACT)
        extrude(amount=h - 0.02)
    j = jp.part.moved(Location((x, y, 0))); j.label = name; j.color = Color(0.76, 0.04, 0.22); parts.append(j)
    return parts

solids = []
with BuildPart() as spc:
    with BuildSketch(Plane.XY): Circle(R_CASE); Circle(R_PLATE - 0.08, mode=Mode.SUBTRACT)
    extrude(amount=Z_BT + 0.18)
s = spc.part; s.label = "M9015_Spacer_Ring"; s.color = Color(0.20, 0.22, 0.25); solids.append(s)

with BuildPart() as mp:
    with BuildSketch(Plane.XY): Circle(R_PLATE); Circle(0.76, mode=Mode.SUBTRACT)
    extrude(amount=H_MAIN)
    for (wx, wy, wr, d) in [(BX, BY, 4.4, 0.36), (RX, RY, 4.6, 0.36)]:
        with BuildSketch(Plane.XY.offset(H_MAIN - d)):
            with Locations((wx, wy)): Circle(wr)
        extrude(amount=d + 0.16, mode=Mode.SUBTRACT)
m = mp.part; m.label = "Mainplate"; m.color = Color(0.52, 0.54, 0.58); solids.append(m)

barrel = make_gear(4.5, 4.22, 0.84, 76, bore_r=0.95).moved(Location((RX, RY, H_MAIN - 0.30)))
barrel.label = "Mainspring_Barrel_Approx"; barrel.color = Color(0.76, 0.50, 0.22); solids.append(barrel)
ew = make_gear(1.95, 1.62, 0.22, 15, bore_r=0.34, spokes=3).moved(Location((-1.8, 2.2, H_MAIN - 0.08)))
ew.label = "Escape_Wheel_15T"; ew.color = Color(0.90, 0.72, 0.26); solids.append(ew)

screw_pts = [(3.4, 8.2, 22.0, "MS1"), (8.4, 4.4, -36.0, "MS2"), (3.2, -8.8, 52.0, "MS3"), (-5.2, -7.8, -18.0, "MS4"), (-9.6, -2.2, 14.0, "MS5")]
jewel_pts = [(2.2, 4.2, "MJ1"), (3.6, 2.4, "MJ2"), (-2.2, -3.2, "MJ3")]

with BuildPart() as btp:
    with BuildSketch(Plane.XY.offset(Z_B)):
        Circle(R_PLATE - 0.60)
        with Locations((BX, BY)): Circle(4.48, mode=Mode.SUBTRACT)
        with Locations((RX, RY)): Circle(4.48, mode=Mode.SUBTRACT)
    extrude(amount=H_B)
    for (sx, sy, _, _) in screw_pts:
        with BuildSketch(Plane.XY.offset(Z_BT - 0.30)):
            with Locations((sx, sy)): Circle(0.96)
        extrude(amount=0.42, mode=Mode.SUBTRACT)
    for (jx, jy, _) in jewel_pts:
        with BuildSketch(Plane.XY.offset(Z_BT - 0.26)):
            with Locations((jx, jy)): Circle(0.84)
        extrude(amount=0.38, mode=Mode.SUBTRACT)
fb = btp.part; fb.label = "Sculpted_Full_Bridge_Plate"; fb.color = Color(0.71, 0.73, 0.77); solids.append(fb)

for (sx, sy, rot, nm) in screw_pts: solids.extend(make_screw_with_slot(sx, sy, Z_BT + 0.03, nm, slot_rot=rot))
for (jx, jy, nm) in jewel_pts: solids.extend(make_jewel_chaton(jx, jy, Z_BT + 0.02, nm))

ratchet = make_gear(4.15, 3.80, 0.52, 56, bore_r=0.78).moved(Location((RX, RY, Z_BT - 0.46)))
ratchet.label = "Ratchet_Wheel_Approx"; ratchet.color = Color(0.76, 0.78, 0.82); solids.append(ratchet)
with BuildPart() as rg:
    with BuildSketch(Plane.XY.offset(Z_BT + 0.04)):
        with Locations((RX, RY)): Circle(2.85); Circle(2.65, mode=Mode.SUBTRACT)
    extrude(amount=0.05)
rgr = rg.part; rgr.label = "Ratchet_Recess_Groove"; rgr.color = Color(0.24, 0.26, 0.30); solids.append(rgr)
solids.extend(make_screw_with_slot(RX, RY, Z_BT + 0.14, "Ratchet_Screw", head_r=1.06, slot_w=0.24, slot_rot=35.0))

with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_MAIN - 0.05)):
        with Locations((BX, BY)):
            Circle(4.02); Circle(3.48, mode=Mode.SUBTRACT)
            for s in range(3): Rectangle(7.0, 0.32, rotation=s * 120.0 + 25.0)
    extrude(amount=0.32)
b = bw.part; b.label = "Balance_Wheel"; b.color = Color(0.88, 0.67, 0.18); solids.append(b)
with BuildPart() as hs:
    with BuildSketch(Plane.XY.offset(H_MAIN + 0.27)):
        with Locations((BX, BY)):
            for r in [1.0, 1.36, 1.72, 2.08]: Circle(r + 0.05); Circle(r, mode=Mode.SUBTRACT)
    extrude(amount=0.11)
h = hs.part; h.label = "Hairspring"; h.color = Color(0.06, 0.20, 0.78); solids.append(h)

with BuildPart() as bc:
    with BuildSketch(Plane.XY.offset(Z_COCK_BOT)):
        with Locations((BX + 1.8, BY + 2.4)): SlotOverall(7.8, 3.20, rotation=52)
        with Locations((BX, BY)): Circle(1.75)
    extrude(amount=H_COCK)
    with BuildSketch(Plane.XY.offset(Z_COCK_TOP - 0.22)):
        with Locations((BX + 3.1, BY + 4.2)): Circle(0.92)
    extrude(amount=0.32, mode=Mode.SUBTRACT)
c = bc.part; c.label = "Balance_Bridge_Parashock"; c.color = Color(0.75, 0.77, 0.81); solids.append(c)

with BuildPart() as reg:
    with BuildSketch(Plane.XY.offset(Z_COCK_TOP)):
        with Locations((BX - 1.1, BY - 1.1)): SlotOverall(2.7, 0.52, rotation=45)
        with Locations((BX + 0.3, BY - 1.6)): SlotOverall(2.3, 0.48, rotation=-75)
    extrude(amount=0.12)
reg_arms = reg.part; reg_arms.label = "Balance_Regulator_Arms"; reg_arms.color = Color(0.62, 0.65, 0.70); solids.append(reg_arms)

solids.extend(make_jewel_chaton(BX, BY, Z_COCK_TOP + 0.12, "Parashock_Jewel", outer_r=0.76, bore_r=0.22, h=0.28))
solids.extend(make_screw_with_slot(BX + 3.1, BY + 4.2, Z_COCK_TOP + 0.04, "Balance_Bridge_Screw", slot_rot=-25.0))

with BuildPart() as hub:
    with BuildSketch(Plane.XY.offset(Z_BT + 0.02)): Circle(2.85); Circle(1.02, mode=Mode.SUBTRACT)
    extrude(amount=0.52)
    with BuildSketch(Plane.XY.offset(Z_BT + 0.34)): Circle(2.08); Circle(1.02, mode=Mode.SUBTRACT)
    extrude(amount=0.26, mode=Mode.SUBTRACT)
bh = hub.part; bh.label = "Rotor_Hub"; bh.color = Color(0.74, 0.76, 0.80); solids.append(bh)
with BuildPart() as race:
    with BuildSketch(Plane.XY.offset(Z_BT + 0.34)): Circle(2.04); Circle(1.52, mode=Mode.SUBTRACT)
    extrude(amount=0.14)
br = race.part; br.label = "Bearing_Race_Dark"; br.color = Color(0.14, 0.16, 0.19); solids.append(br)

with BuildPart() as st:
    with BuildSketch(Plane.YZ.offset(R_PLATE - 2.4)): Circle(0.46)
    extrude(amount=5.2)
stm = st.part; stm.label = "Winding_Stem"; stm.color = Color(0.72, 0.75, 0.80); solids.append(stm)
crown = make_gear(2.12, 1.90, 2.05, n_teeth=18, bore_r=0.36).moved(Location((R_CASE + 1.65, 0, 0), (0, 90, 0)))
crown.label = "Winding_Crown_Fluted"; crown.color = Color(0.78, 0.80, 0.84); solids.append(crown)

part = Compound(children=solids)
export_step(part, r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\cad\miyota_9015_v2.step")
print(f"Exported Miyota 9015 v3 HIGH-CONTRAST with {len(solids)} solids.")

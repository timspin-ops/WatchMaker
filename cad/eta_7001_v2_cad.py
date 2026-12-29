import math
from build123d import *

# ETA / Peseux 7001 Ultra-Thin Dress Manual v3 — HIGH-CONTRAST SCULPTED PLATES, ZERO Z-FIGHTING
# (Ø23.30 mm x 2.50 mm H, 21,600 vph)
R_CASE, R_PLATE, H_MAIN = 12.35, 11.65, 0.90
Z_B, H_B = 1.00, 0.70
Z_BT = Z_B + H_B          # 1.70
Z_COCK_BOT = Z_BT + 0.08  # 1.78 (strictly ABOVE bridge -> zero Z-fighting!)
H_COCK = 0.34
Z_COCK_TOP = Z_COCK_BOT + H_COCK  # 2.12
BX, BY = 4.2, -5.0
RX, RY = -3.4, 4.4

def make_gear(outer_r, root_r, thickness, n_teeth, bore_r=0.50, spokes=0, rim_w=0.32, hub_r=0.75):
    pts, step = [], 2.0 * math.pi / n_teeth
    for i in range(n_teeth):
        a0 = i * step
        pts.extend([(root_r*math.cos(a0), root_r*math.sin(a0)),
                    (root_r*math.cos(a0+step*0.22), root_r*math.sin(a0+step*0.22)),
                    (outer_r*math.cos(a0+step*0.34), outer_r*math.sin(a0+step*0.34)),
                    (outer_r*math.cos(a0+step*0.56), outer_r*math.sin(a0+step*0.56)),
                    (root_r*math.cos(a0+step*0.68), root_r*math.sin(a0+step*0.68))])
    with BuildPart() as gp:
        with BuildSketch(Plane.XY):
            Polygon(*pts, align=None)
            if bore_r > 0.05: Circle(bore_r, mode=Mode.SUBTRACT)
            if spokes > 0 and (root_r - rim_w) > (hub_r + 0.25):
                for s in range(spokes):
                    sa, ha = s*(2*math.pi/spokes), (math.pi/spokes)*0.72
                    sp = [((root_r-rim_w)*math.cos(sa-ha+2*ha*k/5), (root_r-rim_w)*math.sin(sa-ha+2*ha*k/5)) for k in range(6)]
                    sp += [(hub_r*math.cos(sa+ha-2*ha*k/5), hub_r*math.sin(sa+ha-2*ha*k/5)) for k in range(6)]
                    Polygon(*sp, align=None, mode=Mode.SUBTRACT)
        extrude(amount=thickness)
    return gp.part

def make_screw_with_slot(x, y, z_top, name, head_r=0.68, head_h=0.32, slot_w=0.18, slot_rot=0.0, color=(0.10, 0.24, 0.74)):
    parts = []
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top - head_h)): Circle(head_r)
        extrude(amount=head_h)
        with BuildSketch(Plane.XY.offset(z_top - 0.14)): Rectangle(head_r * 2.15, slot_w, rotation=slot_rot)
        extrude(amount=0.22, mode=Mode.SUBTRACT)
    head = sp.part.moved(Location((x, y, 0))); head.label = name; head.color = Color(*color); parts.append(head)
    with BuildPart() as sl:
        with BuildSketch(Plane.XY.offset(z_top - 0.12)): Rectangle(head_r * 1.92, slot_w * 0.88, rotation=slot_rot)
        extrude(amount=0.12)
    inlay = sl.part.moved(Location((x, y, 0))); inlay.label = f"{name}_Slot_Dark"; inlay.color = Color(0.08, 0.09, 0.11); parts.append(inlay)
    return parts

def make_jewel_chaton(x, y, z_top, name, outer_r=0.60, bore_r=0.18, h=0.26, chaton_color=(0.46, 0.48, 0.52)):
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

def make_recess_groove(x, y, z_top, r_outer, name):
    with BuildPart() as rg:
        with BuildSketch(Plane.XY.offset(z_top)):
            with Locations((x, y)): Circle(r_outer); Circle(r_outer - 0.18, mode=Mode.SUBTRACT)
        extrude(amount=0.04)
    g = rg.part; g.label = name; g.color = Color(0.24, 0.26, 0.30); return g

solids = []
with BuildPart() as spc:
    with BuildSketch(Plane.XY): Circle(R_CASE); Circle(R_PLATE - 0.08, mode=Mode.SUBTRACT)
    extrude(amount=Z_BT + 0.16)
s = spc.part; s.label = "ETA7001_Spacer_Ring"; s.color = Color(0.20, 0.22, 0.25); solids.append(s)

with BuildPart() as mp:
    with BuildSketch(Plane.XY): Circle(R_PLATE); Circle(0.70, mode=Mode.SUBTRACT)
    extrude(amount=H_MAIN)
    for (wx, wy, wr, d) in [(BX, BY, 4.1, 0.28), (RX, RY, 4.5, 0.28)]:
        with BuildSketch(Plane.XY.offset(H_MAIN - d)):
            with Locations((wx, wy)): Circle(wr)
        extrude(amount=d + 0.14, mode=Mode.SUBTRACT)
m = mp.part; m.label = "Mainplate"; m.color = Color(0.56, 0.54, 0.50); solids.append(m)

barrel = make_gear(4.35, 4.08, 0.66, 76, bore_r=0.9).moved(Location((RX, RY, H_MAIN - 0.24)))
barrel.label = "Mainspring_Barrel_Approx"; barrel.color = Color(0.76, 0.50, 0.22); solids.append(barrel)
ew = make_gear(1.80, 1.48, 0.18, 15, bore_r=0.30, spokes=3).moved(Location((0.8, -2.4, H_MAIN - 0.06)))
ew.label = "Escape_Wheel_15T"; ew.color = Color(0.90, 0.72, 0.26); solids.append(ew)

screw_pts = [(-8.2, 2.8, 22.0, "S1"), (-7.6, -3.8, -32.0, "S2"), (-1.4, -8.2, 48.0, "S3"), (7.6, 3.2, -16.0, "S4")]
jewel_pts = [(0.0, 0.0, "CJ"), (-2.6, -3.6, "TJ"), (0.8, -2.4, "EJ")]
with BuildPart() as btp:
    with BuildSketch(Plane.XY.offset(Z_B)):
        Circle(R_PLATE - 0.55)
        with Locations((BX, BY)): Circle(4.15, mode=Mode.SUBTRACT)
        with Locations((RX, RY)): Circle(4.35, mode=Mode.SUBTRACT)
        with Locations((3.2, 5.6)): Circle(3.05, mode=Mode.SUBTRACT)
    extrude(amount=H_B)
    for (sx, sy, _, _) in screw_pts:
        with BuildSketch(Plane.XY.offset(Z_BT - 0.26)):
            with Locations((sx, sy)): Circle(0.92)
        extrude(amount=0.38, mode=Mode.SUBTRACT)
    for (jx, jy, _) in jewel_pts:
        with BuildSketch(Plane.XY.offset(Z_BT - 0.22)):
            with Locations((jx, jy)): Circle(0.80)
        extrude(amount=0.34, mode=Mode.SUBTRACT)
fb = btp.part; fb.label = "Sculpted_Full_Bridge_Plate"; fb.color = Color(0.71, 0.73, 0.77); solids.append(fb)
for (sx, sy, rot, nm) in screw_pts: solids.extend(make_screw_with_slot(sx, sy, Z_BT + 0.03, nm, slot_rot=rot))
for (jx, jy, nm) in jewel_pts: solids.extend(make_jewel_chaton(jx, jy, Z_BT + 0.02, nm))

rat = make_gear(4.02, 3.68, 0.44, 54, bore_r=0.72).moved(Location((RX, RY, Z_BT - 0.38)))
rat.label = "Ratchet_Wheel_Approx"; rat.color = Color(0.76, 0.78, 0.82); solids.append(rat)
solids.append(make_recess_groove(RX, RY, Z_BT + 0.04, 2.75, "Ratchet_Recess_Groove"))
solids.extend(make_screw_with_slot(RX, RY, Z_BT + 0.12, "Ratchet_Screw", head_r=0.98, slot_w=0.22, slot_rot=35.0))

crw = make_gear(2.75, 2.48, 0.42, 42, bore_r=0.60).moved(Location((3.2, 5.6, Z_BT - 0.44)))
crw.label = "Crown_Wheel_Approx"; crw.color = Color(0.76, 0.78, 0.82); solids.append(crw)
solids.append(make_recess_groove(3.2, 5.6, Z_BT - 0.03, 1.88, "Crown_Recess_Groove"))
solids.extend(make_screw_with_slot(3.2, 5.6, Z_BT + 0.06, "Crown_Screw", head_r=0.84, slot_w=0.20, slot_rot=-28.0))

with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_MAIN - 0.04)):
        with Locations((BX, BY)):
            Circle(3.75); Circle(3.25, mode=Mode.SUBTRACT)
            for s in range(3): Rectangle(6.5, 0.30, rotation=s*120.0+18.0)
    extrude(amount=0.26)
b = bw.part; b.label = "Balance_Wheel"; b.color = Color(0.88, 0.67, 0.18); solids.append(b)
with BuildPart() as hs:
    with BuildSketch(Plane.XY.offset(H_MAIN + 0.22)):
        with Locations((BX, BY)):
            for r in [0.95, 1.30, 1.65, 2.0]: Circle(r+0.05); Circle(r, mode=Mode.SUBTRACT)
    extrude(amount=0.09)
h = hs.part; h.label = "Hairspring"; h.color = Color(0.06, 0.20, 0.78); solids.append(h)

with BuildPart() as bc:
    with BuildSketch(Plane.XY.offset(Z_COCK_BOT)):
        with Locations((BX + 2.2, BY - 1.2)): SlotOverall(6.8, 2.85, rotation=-28)
        with Locations((BX, BY)): Circle(1.62)
    extrude(amount=H_COCK)
    with BuildSketch(Plane.XY.offset(Z_COCK_TOP - 0.20)):
        with Locations((BX + 4.0, BY - 2.1)): Circle(0.88)
    extrude(amount=0.30, mode=Mode.SUBTRACT)
c = bc.part; c.label = "Balance_Cock_Incabloc"; c.color = Color(0.75, 0.77, 0.81); solids.append(c)

with BuildPart() as reg:
    with BuildSketch(Plane.XY.offset(Z_COCK_TOP)):
        with Locations((BX - 1.1, BY + 1.0)): SlotOverall(2.5, 0.50, rotation=-40)
        with Locations((BX + 0.3, BY + 1.5)): SlotOverall(2.1, 0.46, rotation=75)
    extrude(amount=0.12)
reg_arms = reg.part; reg_arms.label = "Balance_Regulator_Arms"; reg_arms.color = Color(0.62, 0.65, 0.70); solids.append(reg_arms)

solids.extend(make_jewel_chaton(BX, BY, Z_COCK_TOP + 0.12, "Incabloc_Jewel", outer_r=0.72, bore_r=0.20, h=0.28))
solids.extend(make_screw_with_slot(BX + 4.0, BY - 2.1, Z_COCK_TOP + 0.04, "Balance_Cock_Screw", slot_rot=-25.0))

with BuildPart() as st:
    with BuildSketch(Plane.YZ.offset(R_PLATE - 2.2)): Circle(0.42)
    extrude(amount=5.0)
stm = st.part; stm.label = "Winding_Stem"; stm.color = Color(0.72, 0.75, 0.80); solids.append(stm)
crown = make_gear(1.98, 1.77, 1.95, n_teeth=18, bore_r=0.34).moved(Location((R_CASE + 1.55, 0, 0), (0, 90, 0)))
crown.label = "Winding_Crown_Fluted"; crown.color = Color(0.78, 0.80, 0.84); solids.append(crown)

part = Compound(children=solids)
export_step(part, r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\cad\eta_7001_v2.step")
print(f"Exported ETA 7001 v3 HIGH-CONTRAST with {len(solids)} solids.")

import math
from build123d import *

# ETA / Unitas 6497-1 v4 (v3 high-contrast standard) — ZERO Z-FIGHTING, SCULPTED 3/4-STYLE POCKET BRIDGE PLATES
# (Ø36.60 mm x 4.50 mm H, 18,000 vph: Barrel 80T / Center 80T / Third 75T / Fourth 80T / Escape 15T)
R_CASE = 19.15
R_PLATE = 18.30
H_MAIN = 1.55
Z_B = H_MAIN + 0.16
H_B = 1.16
Z_BT = Z_B + H_B          # 2.87
Z_COCK_BOT = Z_BT + 0.08  # 2.95 (strictly ABOVE bridge -> zero Z-fighting!)
H_COCK = 0.46
Z_COCK_TOP = Z_COCK_BOT + H_COCK  # 3.41
BX, BY = 8.4, -7.2
RX, RY = -3.8, 8.2

def make_gear(outer_r, root_r, thickness, n_teeth, bore_r=0.70, spokes=0, rim_w=0.45, hub_r=1.05):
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
            if spokes > 0 and (root_r - rim_w) > (hub_r + 0.35):
                for s in range(spokes):
                    sa = s * (2.0 * math.pi / spokes); ha = (math.pi / spokes) * 0.72
                    sp_pts = [((root_r - rim_w) * math.cos(sa - ha + 2 * ha * k / 5.0),
                               (root_r - rim_w) * math.sin(sa - ha + 2 * ha * k / 5.0)) for k in range(6)]
                    sp_pts += [(hub_r * math.cos(sa + ha - 2 * ha * k / 5.0),
                                hub_r * math.sin(sa + ha - 2 * ha * k / 5.0)) for k in range(6)]
                    Polygon(*sp_pts, align=None, mode=Mode.SUBTRACT)
        extrude(amount=thickness)
    return gp.part

def make_screw_with_slot(x, y, z_top, name, head_r=1.06, head_h=0.48, slot_w=0.26, slot_rot=0.0, color=(0.10, 0.24, 0.74)):
    parts = []
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top - head_h)): Circle(head_r)
        extrude(amount=head_h)
        with BuildSketch(Plane.XY.offset(z_top - 0.20)): Rectangle(head_r * 2.15, slot_w, rotation=slot_rot)
        extrude(amount=0.28, mode=Mode.SUBTRACT)
    head = sp.part.moved(Location((x, y, 0))); head.label = name; head.color = Color(*color); parts.append(head)
    with BuildPart() as sl:
        with BuildSketch(Plane.XY.offset(z_top - 0.18)): Rectangle(head_r * 1.92, slot_w * 0.88, rotation=slot_rot)
        extrude(amount=0.18)
    inlay = sl.part.moved(Location((x, y, 0))); inlay.label = f"{name}_Slot_Dark"; inlay.color = Color(0.08, 0.09, 0.11); parts.append(inlay)
    return parts

def make_jewel_chaton(x, y, z_top, name, outer_r=0.92, bore_r=0.26, h=0.40, chaton_color=(0.82, 0.64, 0.22)):
    parts = []
    with BuildPart() as ring:
        with BuildSketch(Plane.XY.offset(z_top - h)): Circle(outer_r + 0.30); Circle(outer_r - 0.02, mode=Mode.SUBTRACT)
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
            with Locations((x, y)): Circle(r_outer); Circle(r_outer - 0.24, mode=Mode.SUBTRACT)
        extrude(amount=0.06)
    g = rg.part; g.label = name; g.color = Color(0.24, 0.26, 0.30); return g

solids = []
with BuildPart() as spc:
    with BuildSketch(Plane.XY): Circle(R_CASE); Circle(R_PLATE - 0.12, mode=Mode.SUBTRACT)
    extrude(amount=Z_BT + 0.24)
s = spc.part; s.label = "ETA6497_Spacer_Ring"; s.color = Color(0.20, 0.22, 0.25); solids.append(s)

with BuildPart() as mp:
    with BuildSketch(Plane.XY): Circle(R_PLATE); Circle(1.05, mode=Mode.SUBTRACT)
    extrude(amount=H_MAIN)
    for (wx, wy, wr, d) in [(BX, BY, 6.4, 0.45), (RX, RY, 7.6, 0.50)]:
        with BuildSketch(Plane.XY.offset(H_MAIN - d)):
            with Locations((wx, wy)): Circle(wr)
        extrude(amount=d + 0.2, mode=Mode.SUBTRACT)
m = mp.part; m.label = "Mainplate"; m.color = Color(0.56, 0.54, 0.49); solids.append(m)

barrel = make_gear(7.1, 6.72, 1.24, 80, bore_r=1.4).moved(Location((RX, RY, H_MAIN - 0.42)))
barrel.label = "Mainspring_Barrel_80T"; barrel.color = Color(0.76, 0.50, 0.22); solids.append(barrel)
cw = make_gear(4.85, 4.56, 0.40, 80, bore_r=0.85, spokes=5).moved(Location((0, 0, H_MAIN - 0.14)))
cw.label = "Center_Wheel_80T"; cw.color = Color(0.86, 0.68, 0.22); solids.append(cw)
tw = make_gear(3.40, 3.16, 0.36, 75, bore_r=0.58, spokes=5).moved(Location((-4.0, -5.6, H_MAIN - 0.12)))
tw.label = "Third_Wheel_75T"; tw.color = Color(0.86, 0.68, 0.22); solids.append(tw)
fw = make_gear(3.90, 3.65, 0.38, 80, bore_r=0.62, spokes=5).moved(Location((-9.2, 0, H_MAIN - 0.10)))
fw.label = "Fourth_Wheel_80T_9h"; fw.color = Color(0.82, 0.58, 0.26); solids.append(fw)
ew = make_gear(2.75, 2.30, 0.30, 15, bore_r=0.45, spokes=3).moved(Location((4.8, -4.6, H_MAIN - 0.08)))
ew.label = "Escape_Wheel_15T"; ew.color = Color(0.90, 0.72, 0.26); solids.append(ew)

screw_pts = [(-13.6, 5.2, 24.0, "BS1"), (-12.8, -6.2, -32.0, "BS2"), (-1.4, -12.6, 54.0, "BS3"), (9.8, 8.6, -18.0, "BS4"), (12.8, 2.4, 15.0, "BS5")]
jewel_pts = [(0.0, 0.0, "CJ"), (-4.0, -5.6, "TJ"), (-9.2, 0.0, "FJ")]

with BuildPart() as btp:
    with BuildSketch(Plane.XY.offset(Z_B)):
        Circle(R_PLATE - 0.85)
        with Locations((BX, BY)): Circle(6.55, mode=Mode.SUBTRACT)
        with Locations((RX, RY)): Circle(6.85, mode=Mode.SUBTRACT)
        with Locations((3.8, 9.6)): Circle(4.65, mode=Mode.SUBTRACT)
    extrude(amount=H_B)
    for (sx, sy, _, _) in screw_pts:
        with BuildSketch(Plane.XY.offset(Z_BT - 0.42)):
            with Locations((sx, sy)): Circle(1.36)
        extrude(amount=0.55, mode=Mode.SUBTRACT)
    for (jx, jy, _) in jewel_pts:
        with BuildSketch(Plane.XY.offset(Z_BT - 0.36)):
            with Locations((jx, jy)): Circle(1.32)
        extrude(amount=0.50, mode=Mode.SUBTRACT)
fb = btp.part; fb.label = "Sculpted_Full_Bridge_Plate"; fb.color = Color(0.71, 0.73, 0.77); solids.append(fb)

for (sx, sy, rot, nm) in screw_pts: solids.extend(make_screw_with_slot(sx, sy, Z_BT + 0.04, nm, slot_rot=rot))
for (jx, jy, nm) in jewel_pts: solids.extend(make_jewel_chaton(jx, jy, Z_BT + 0.03, nm))

ratchet = make_gear(6.45, 5.98, 0.72, 62, bore_r=1.1).moved(Location((RX, RY, Z_BT - 0.66)))
ratchet.label = "Ratchet_Wheel_Approx"; ratchet.color = Color(0.76, 0.78, 0.82); solids.append(ratchet)
solids.append(make_recess_groove(RX, RY, Z_BT + 0.06, 4.45, "Ratchet_Recess_Groove"))
solids.extend(make_screw_with_slot(RX, RY, Z_BT + 0.16, "Ratchet_Screw", head_r=1.50, head_h=0.52, slot_w=0.32, slot_rot=35.0))

crown_w = make_gear(4.30, 3.92, 0.66, 48, bore_r=0.95).moved(Location((3.8, 9.6, Z_BT - 0.68)))
crown_w.label = "Crown_Wheel_Approx"; crown_w.color = Color(0.76, 0.78, 0.82); solids.append(crown_w)
solids.append(make_recess_groove(3.8, 9.6, Z_BT - 0.03, 2.95, "Crown_Recess_Groove"))
solids.extend(make_screw_with_slot(3.8, 9.6, Z_BT + 0.06, "Crown_Screw", head_r=1.26, head_h=0.50, slot_w=0.28, slot_rot=-28.0))

with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_MAIN - 0.06)):
        with Locations((BX, BY)):
            Circle(5.75); Circle(5.05, mode=Mode.SUBTRACT)
            for s in range(3): Rectangle(10.2, 0.48, rotation=s * 120.0 + 18.0)
    extrude(amount=0.46)
b = bw.part; b.label = "Balance_Wheel"; b.color = Color(0.88, 0.67, 0.18); solids.append(b)
with BuildPart() as hs:
    with BuildSketch(Plane.XY.offset(H_MAIN + 0.40)):
        with Locations((BX, BY)):
            for r in [1.35, 1.85, 2.35, 2.85]: Circle(r + 0.075); Circle(r, mode=Mode.SUBTRACT)
    extrude(amount=0.16)
h = hs.part; h.label = "Hairspring"; h.color = Color(0.06, 0.20, 0.78); solids.append(h)

with BuildPart() as bc:
    with BuildSketch(Plane.XY.offset(Z_COCK_BOT)):
        with Locations((BX + 3.2, BY - 2.6)): SlotOverall(10.4, 4.35, rotation=-38)
        with Locations((BX, BY)): Circle(2.45)
    extrude(amount=H_COCK)
    with BuildSketch(Plane.XY.offset(Z_COCK_TOP - 0.28)):
        with Locations((BX + 5.8, BY - 4.7)): Circle(1.30)
    extrude(amount=0.38, mode=Mode.SUBTRACT)
c = bc.part; c.label = "Balance_Cock_Incabloc"; c.color = Color(0.75, 0.77, 0.81); solids.append(c)

with BuildPart() as reg:
    with BuildSketch(Plane.XY.offset(Z_COCK_TOP)):
        with Locations((BX - 1.8, BY + 1.8)): SlotOverall(3.9, 0.76, rotation=-45)
        with Locations((BX + 0.4, BY + 2.8)): SlotOverall(3.3, 0.68, rotation=80)
    extrude(amount=0.16)
reg_arms = reg.part; reg_arms.label = "Balance_Regulator_Arms"; reg_arms.color = Color(0.62, 0.65, 0.70); solids.append(reg_arms)

solids.extend(make_jewel_chaton(BX, BY, Z_COCK_TOP + 0.16, "Incabloc_Jewel", outer_r=1.05, bore_r=0.28, h=0.40, chaton_color=(0.46, 0.48, 0.52)))
solids.extend(make_screw_with_slot(BX + 5.8, BY - 4.7, Z_COCK_TOP + 0.04, "Balance_Cock_Screw", head_r=1.10, slot_rot=-25.0))

with BuildPart() as st:
    with BuildSketch(Plane.YZ.offset(R_PLATE - 3.2)): Circle(0.65)
    extrude(amount=6.4)
stm = st.part; stm.label = "Winding_Stem"; stm.color = Color(0.72, 0.75, 0.80); solids.append(stm)
crown = make_gear(3.05, 2.73, 2.90, n_teeth=18, bore_r=0.48).moved(Location((R_CASE + 2.05, 0, 0), (0, 90, 0)))
crown.label = "Winding_Crown_Fluted"; crown.color = Color(0.78, 0.80, 0.84); solids.append(crown)

part = Compound(children=solids)
export_step(part, r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\cad\eta_6497_1_v3.step")
print(f"Exported ETA 6497-1 v4 HIGH-CONTRAST with {len(solids)} solids.")

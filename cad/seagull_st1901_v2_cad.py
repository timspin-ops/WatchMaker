import math
from build123d import *

# Seagull ST1901 / Venus 175 Manual 7-Pillar Column-Wheel Chronograph v3 — HIGH-CONTRAST, ZERO Z-FIGHTING
# (Ø31.30 mm x 6.25 mm H)
R_CASE, R_PLATE, H_MAIN = 16.40, 15.65, 1.75
Z_B, H_B = 1.92, 1.12
Z_BT = Z_B + H_B          # 3.04
Z_COCK_BOT = Z_BT + 0.08  # 3.12 (strictly ABOVE bridge -> zero Z-fighting!)
H_COCK = 0.44
Z_COCK_TOP = Z_COCK_BOT + H_COCK  # 3.56
BX, BY = -6.2, -6.2
CWX, CWY = -1.8, 6.4

def make_gear(outer_r, root_r, thickness, n_teeth, bore_r=0.58, spokes=0, rim_w=0.40, hub_r=0.90):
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
            if spokes > 0 and (root_r - rim_w) > (hub_r + 0.30):
                for s in range(spokes):
                    sa, ha = s*(2*math.pi/spokes), (math.pi/spokes)*0.72
                    sp = [((root_r-rim_w)*math.cos(sa-ha+2*ha*k/5), (root_r-rim_w)*math.sin(sa-ha+2*ha*k/5)) for k in range(6)]
                    sp += [(hub_r*math.cos(sa+ha-2*ha*k/5), hub_r*math.sin(sa+ha-2*ha*k/5)) for k in range(6)]
                    Polygon(*sp, align=None, mode=Mode.SUBTRACT)
        extrude(amount=thickness)
    return gp.part

def make_screw_with_slot(x, y, z_top, name, head_r=0.84, head_h=0.42, slot_w=0.22, slot_rot=0.0, color=(0.10, 0.24, 0.74)):
    parts = []
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top - head_h)): Circle(head_r)
        extrude(amount=head_h)
        with BuildSketch(Plane.XY.offset(z_top - 0.17)): Rectangle(head_r * 2.15, slot_w, rotation=slot_rot)
        extrude(amount=0.25, mode=Mode.SUBTRACT)
    head = sp.part.moved(Location((x, y, 0))); head.label = name; head.color = Color(*color); parts.append(head)
    with BuildPart() as sl:
        with BuildSketch(Plane.XY.offset(z_top - 0.15)): Rectangle(head_r * 1.92, slot_w * 0.88, rotation=slot_rot)
        extrude(amount=0.15)
    inlay = sl.part.moved(Location((x, y, 0))); inlay.label = f"{name}_Slot_Dark"; inlay.color = Color(0.08, 0.09, 0.11); parts.append(inlay)
    return parts

def make_jewel_chaton(x, y, z_top, name, outer_r=0.72, bore_r=0.22, h=0.34, chaton_color=(0.46, 0.48, 0.52)):
    parts = []
    with BuildPart() as ring:
        with BuildSketch(Plane.XY.offset(z_top - h)): Circle(outer_r + 0.18); Circle(outer_r - 0.02, mode=Mode.SUBTRACT)
        extrude(amount=h + 0.03)
    ch = ring.part.moved(Location((x, y, 0))); ch.label = f"{name}_Chaton"; ch.color = Color(*chaton_color); parts.append(ch)
    with BuildPart() as jp:
        with BuildSketch(Plane.XY.offset(z_top - h + 0.02)): Circle(outer_r); Circle(bore_r, mode=Mode.SUBTRACT)
        extrude(amount=h - 0.02)
    j = jp.part.moved(Location((x, y, 0))); j.label = name; j.color = Color(0.76, 0.04, 0.22); parts.append(j)
    return parts

solids = []
with BuildPart() as spc:
    with BuildSketch(Plane.XY): Circle(R_CASE); Circle(R_PLATE - 0.10, mode=Mode.SUBTRACT)
    extrude(amount=Z_BT + 0.22)
s = spc.part; s.label = "ST1901_Spacer_Ring"; s.color = Color(0.20, 0.22, 0.25); solids.append(s)

with BuildPart() as mp:
    with BuildSketch(Plane.XY): Circle(R_PLATE); Circle(0.85, mode=Mode.SUBTRACT)
    extrude(amount=H_MAIN)
    with BuildSketch(Plane.XY.offset(H_MAIN - 0.42)):
        with Locations((BX, BY)): Circle(5.1)
    extrude(amount=0.60, mode=Mode.SUBTRACT)
m = mp.part; m.label = "Mainplate"; m.color = Color(0.52, 0.54, 0.58); solids.append(m)

barrel = make_gear(5.6, 5.25, 1.15, 80, bore_r=1.1).moved(Location((6.2, 4.4, H_MAIN - 0.38)))
barrel.label = "Mainspring_Barrel_Approx"; barrel.color = Color(0.76, 0.50, 0.22); solids.append(barrel)
ew = make_gear(2.15, 1.78, 0.24, 15, bore_r=0.36, spokes=3).moved(Location((-2.0, -4.4, H_MAIN - 0.08)))
ew.label = "Escape_Wheel_15T"; ew.color = Color(0.90, 0.72, 0.26); solids.append(ew)

screw_pts = [(9.6, 5.8, 24.0, "CS1"), (10.6, -2.2, -32.0, "CS2"), (4.8, -10.2, 50.0, "CS3"), (-10.2, 4.4, -18.0, "CS4"), (3.4, 10.6, 12.0, "CS5")]
jewel_pts = [(0.0, 0.0, "CJ"), (4.4, -2.6, "TJ"), (1.8, -6.0, "EJ")]
with BuildPart() as btp:
    with BuildSketch(Plane.XY.offset(Z_B)):
        Circle(R_PLATE - 0.75)
        with Locations((BX, BY)): Circle(5.18, mode=Mode.SUBTRACT)
        with Locations((CWX, CWY)): Circle(3.45, mode=Mode.SUBTRACT)
    extrude(amount=H_B)
    for (sx, sy, _, _) in screw_pts:
        with BuildSketch(Plane.XY.offset(Z_BT - 0.36)):
            with Locations((sx, sy)): Circle(1.10)
        extrude(amount=0.48, mode=Mode.SUBTRACT)
    for (jx, jy, _) in jewel_pts:
        with BuildSketch(Plane.XY.offset(Z_BT - 0.28)):
            with Locations((jx, jy)): Circle(0.94)
        extrude(amount=0.42, mode=Mode.SUBTRACT)
fb = btp.part; fb.label = "Sculpted_Full_Chrono_Bridge"; fb.color = Color(0.71, 0.73, 0.77); solids.append(fb)
for (sx, sy, rot, nm) in screw_pts: solids.extend(make_screw_with_slot(sx, sy, Z_BT + 0.03, nm, slot_rot=rot))
for (jx, jy, nm) in jewel_pts: solids.extend(make_jewel_chaton(jx, jy, Z_BT + 0.02, nm))

# Signature 7-Pillar Vertical Column Wheel (strictly stepped!)
cw_base = make_gear(2.85, 2.55, 0.44, 14, bore_r=0.72).moved(Location((CWX, CWY, Z_BT - 0.56)))
cw_base.label = "Column_Wheel_7Pillar_Base"; cw_base.color = Color(0.68, 0.70, 0.74); solids.append(cw_base)
for k in range(7):
    ang = k * (2.0 * math.pi / 7.0)
    with BuildPart() as pil:
        with BuildSketch(Plane.XY.offset(Z_BT - 0.12)):
            with Locations((CWX + 2.0*math.cos(ang), CWY + 2.0*math.sin(ang))):
                Circle(0.42)
        extrude(amount=0.95)
    pp = pil.part; pp.label = f"Column_Pillar_{k+1}"; pp.color = Color(0.78, 0.80, 0.85); solids.append(pp)
solids.extend(make_screw_with_slot(CWX, CWY, Z_BT + 0.38, "Column_Wheel_Screw", head_r=0.90, slot_rot=28.0))

# Lateral clutch lever & reset hammer strictly stepped (zero Z-fighting!)
with BuildPart() as cl:
    with BuildSketch(Plane.XY.offset(Z_BT + 0.06)):
        with Locations((3.8, 3.6)): SlotOverall(9.6, 1.85, rotation=-28)
    extrude(amount=0.38)
cll = cl.part; cll.label = "Lateral_Clutch_Lever"; cll.color = Color(0.76, 0.78, 0.82); solids.append(cll)
with BuildPart() as hm:
    with BuildSketch(Plane.XY.offset(Z_BT + 0.48)):
        with Locations((-0.4, 1.2)): SlotOverall(8.8, 2.10, rotation=24)
    extrude(amount=0.38)
rh = hm.part; rh.label = "Reset_Hammer"; rh.color = Color(0.82, 0.84, 0.88); solids.append(rh)

with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_MAIN - 0.04)):
        with Locations((BX, BY)):
            Circle(4.42); Circle(3.82, mode=Mode.SUBTRACT)
            for s in range(3): Rectangle(7.6, 0.36, rotation=s*120.0+16.0)
    extrude(amount=0.40)
b = bw.part; b.label = "Balance_Wheel"; b.color = Color(0.88, 0.67, 0.18); solids.append(b)
with BuildPart() as hs:
    with BuildSketch(Plane.XY.offset(H_MAIN + 0.36)):
        with Locations((BX, BY)):
            for r in [1.10, 1.48, 1.86, 2.24]: Circle(r+0.06); Circle(r, mode=Mode.SUBTRACT)
    extrude(amount=0.12)
h = hs.part; h.label = "Hairspring"; h.color = Color(0.06, 0.20, 0.78); solids.append(h)

with BuildPart() as bc:
    with BuildSketch(Plane.XY.offset(Z_COCK_BOT)):
        with Locations((BX - 2.6, BY - 2.0)): SlotOverall(8.6, 3.60, rotation=36)
        with Locations((BX, BY)): Circle(1.98)
    extrude(amount=H_COCK)
    with BuildSketch(Plane.XY.offset(Z_COCK_TOP - 0.26)):
        with Locations((BX - 4.6, BY - 3.5)): Circle(1.04)
    extrude(amount=0.36, mode=Mode.SUBTRACT)
c = bc.part; c.label = "Balance_Cock_SwanNeck"; c.color = Color(0.75, 0.77, 0.81); solids.append(c)

with BuildPart() as reg:
    with BuildSketch(Plane.XY.offset(Z_COCK_TOP)):
        with Locations((BX + 1.4, BY + 1.4)): SlotOverall(3.2, 0.62, rotation=45)
        with Locations((BX - 0.3, BY + 2.1)): SlotOverall(2.7, 0.56, rotation=100)
    extrude(amount=0.14)
reg_arms = reg.part; reg_arms.label = "Balance_Regulator_Arms"; reg_arms.color = Color(0.62, 0.65, 0.70); solids.append(reg_arms)

solids.extend(make_jewel_chaton(BX, BY, Z_COCK_TOP + 0.14, "Shock_Jewel", outer_r=0.86, bore_r=0.24, h=0.34))
solids.extend(make_screw_with_slot(BX - 4.6, BY - 3.5, Z_COCK_TOP + 0.04, "Balance_Cock_Screw", head_r=0.86, slot_rot=25.0))

with BuildPart() as st:
    with BuildSketch(Plane.YZ.offset(R_PLATE - 2.6)): Circle(0.55)
    extrude(amount=5.6)
stm = st.part; stm.label = "Winding_Stem"; stm.color = Color(0.72, 0.75, 0.80); solids.append(stm)
crown = make_gear(2.45, 2.19, 2.40, n_teeth=18, bore_r=0.40).moved(Location((R_CASE + 1.85, 0, 0), (0, 90, 0)))
crown.label = "Winding_Crown_Fluted"; crown.color = Color(0.78, 0.80, 0.84); solids.append(crown)

for idx, deg in enumerate([30.0, -30.0]):
    with BuildPart() as pu:
        with BuildSketch(Plane.YZ.offset(R_PLATE - 1.2)): Circle(0.76)
        extrude(amount=3.8)
        with BuildSketch(Plane.YZ.offset(R_CASE + 1.8)): Circle(1.65)
        extrude(amount=2.0)
    p = pu.part.rotate(Axis.Z, deg); p.label = f"Chrono_Pusher_{'2h' if idx == 0 else '4h'}"; p.color = Color(0.78, 0.80, 0.84); solids.append(p)

part = Compound(children=solids)
export_step(part, r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\cad\seagull_st1901_v2.step")
print(f"Exported Seagull ST1901 v3 HIGH-CONTRAST with {len(solids)} solids.")

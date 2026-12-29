import math
from build123d import *

# ETA 2892-A2 Family Base — FULL-COVERAGE SLIM SCULPTED PLATE (Ø25.60 mm x 3.60 mm H, 28,800 vph)
R_CASE, R_PLATE, H_MAIN = 13.55, 12.80, 1.18
Z_B, H_B = 1.30, 0.80
Z_BT = Z_B + H_B
BX, BY = 3.4, -5.6
RX, RY = -4.8, 3.6

def make_gear(outer_r, root_r, thickness, n_teeth, bore_r=0.55, spokes=0, rim_w=0.36, hub_r=0.84):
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
            if spokes > 0 and (root_r - rim_w) > (hub_r + 0.28):
                for s in range(spokes):
                    sa, ha = s*(2*math.pi/spokes), (math.pi/spokes)*0.72
                    sp = [((root_r-rim_w)*math.cos(sa-ha+2*ha*k/5), (root_r-rim_w)*math.sin(sa-ha+2*ha*k/5)) for k in range(6)]
                    sp += [(hub_r*math.cos(sa+ha-2*ha*k/5), hub_r*math.sin(sa+ha-2*ha*k/5)) for k in range(6)]
                    Polygon(*sp, align=None, mode=Mode.SUBTRACT)
        extrude(amount=thickness)
    return gp.part

def make_screw_flush(x, y, z_top, name, head_r=0.72, head_h=0.34, slot_w=0.16, color=(0.10, 0.24, 0.72)):
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top-head_h)): Circle(head_r)
        extrude(amount=head_h)
        with BuildSketch(Plane.XY.offset(z_top-0.18)): Rectangle(head_r*2.2, slot_w)
        extrude(amount=0.26, mode=Mode.SUBTRACT)
    p = sp.part.moved(Location((x, y, 0))); p.label = name; p.color = Color(*color); return p

def make_jewel(x, y, z_top, name, outer_r=0.64, bore_r=0.19, h=0.28):
    with BuildPart() as jp:
        with BuildSketch(Plane.XY.offset(z_top-h)): Circle(outer_r); Circle(bore_r, mode=Mode.SUBTRACT)
        extrude(amount=h)
    j = jp.part.moved(Location((x, y, 0))); j.label = name; j.color = Color(0.86, 0.08, 0.28); return j

solids = []
with BuildPart() as spc:
    with BuildSketch(Plane.XY): Circle(R_CASE); Circle(R_PLATE-0.08, mode=Mode.SUBTRACT)
    extrude(amount=Z_BT+0.12)
s = spc.part; s.label = "ETA2892_Spacer_Ring"; s.color = Color(0.26,0.28,0.32); solids.append(s)

with BuildPart() as mp:
    with BuildSketch(Plane.XY): Circle(R_PLATE); Circle(0.76, mode=Mode.SUBTRACT)
    extrude(amount=H_MAIN)
    for (wx, wy, wr, d) in [(BX,BY,4.4,0.34),(RX,RY,4.8,0.34)]:
        with BuildSketch(Plane.XY.offset(H_MAIN-d)):
            with Locations((wx, wy)): Circle(wr)
        extrude(amount=d+0.16, mode=Mode.SUBTRACT)
m = mp.part; m.label = "Mainplate"; m.color = Color(0.74,0.76,0.80); solids.append(m)

b_drum = make_gear(4.65, 4.35, 0.80, 78, bore_r=0.95).moved(Location((RX,RY,H_MAIN-0.28)))
b_drum.label = "Mainspring_Barrel_Approx"; b_drum.color = Color(0.82,0.56,0.28); solids.append(b_drum)
ew = make_gear(1.95, 1.62, 0.20, 15, bore_r=0.34, spokes=3).moved(Location((0.6,-3.0,H_MAIN-0.08)))
ew.label = "Escape_Wheel_15T"; ew.color = Color(0.92,0.76,0.34); solids.append(ew)

screw_pts = [(-8.6,5.2,"S1"),(-8.4,-1.8,"S2"),(-2.6,-8.6,"S3"),(8.6,2.0,"S4"),(2.8,9.2,"S5")]
jewel_pts = [(-2.2,-3.4,"J1"),(-0.6,-5.6,"J2"),(1.4,4.2,"J3")]
with BuildPart() as btp:
    with BuildSketch(Plane.XY.offset(Z_B)):
        Circle(R_PLATE-0.60)
        with Locations((BX,BY)): Circle(4.48, mode=Mode.SUBTRACT)
        with Locations((RX,RY)): Circle(4.60, mode=Mode.SUBTRACT)
    extrude(amount=H_B)
    for (sx,sy,_) in screw_pts:
        with BuildSketch(Plane.XY.offset(Z_BT-0.28)):
            with Locations((sx,sy)): Circle(0.96)
        extrude(amount=0.40, mode=Mode.SUBTRACT)
    for (jx,jy,_) in jewel_pts:
        with BuildSketch(Plane.XY.offset(Z_BT-0.24)):
            with Locations((jx,jy)): Circle(0.76)
        extrude(amount=0.36, mode=Mode.SUBTRACT)
fb = btp.part; fb.label = "Sculpted_Full_Bridge_Plate"; fb.color = Color(0.81,0.83,0.87); solids.append(fb)
for (sx,sy,nm) in screw_pts: solids.append(make_screw_flush(sx,sy,Z_BT-0.02,nm))
for (jx,jy,nm) in jewel_pts: solids.append(make_jewel(jx,jy,Z_BT-0.02,nm))

rat = make_gear(4.25, 3.90, 0.42, 56, bore_r=0.78).moved(Location((RX,RY,Z_BT-0.54)))
rat.label = "Ratchet_Wheel_Approx"; rat.color = Color(0.86,0.88,0.92); solids.append(rat)
solids.append(make_screw_flush(RX,RY,Z_BT-0.04,"Ratchet_Screw",head_r=1.02))

with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_MAIN-0.05)):
        with Locations((BX,BY)):
            Circle(4.0); Circle(3.46, mode=Mode.SUBTRACT)
            for s in range(3): Rectangle(6.9, 0.32, rotation=s*120.0+12.0)
    extrude(amount=0.30)
b = bw.part; b.label = "Balance_Wheel"; b.color = Color(0.95,0.74,0.22); solids.append(b)
with BuildPart() as hs:
    with BuildSketch(Plane.XY.offset(H_MAIN+0.25)):
        with Locations((BX,BY)):
            for r in [1.0,1.36,1.72,2.08]: Circle(r+0.05); Circle(r, mode=Mode.SUBTRACT)
    extrude(amount=0.10)
h = hs.part; h.label = "Hairspring"; h.color = Color(0.08,0.24,0.85); solids.append(h)
with BuildPart() as bc:
    with BuildSketch(Plane.XY.offset(Z_B+0.20)):
        with Locations((BX+2.6,BY-1.1)): SlotOverall(7.6, 3.15, rotation=-24)
        with Locations((BX,BY)): Circle(1.75)
    extrude(amount=0.60)
c = bc.part; c.label = "Balance_Cock_Etachron"; c.color = Color(0.83,0.85,0.89); solids.append(c)
solids.append(make_jewel(BX,BY,Z_BT+0.03,"Incabloc_Jewel",outer_r=0.78,h=0.32))
solids.append(make_screw_flush(BX+4.8,BY-2.0,Z_BT-0.02,"Balance_Cock_Screw"))

with BuildPart() as hub:
    with BuildSketch(Plane.XY.offset(Z_BT-0.03)): Circle(3.20); Circle(1.15, mode=Mode.SUBTRACT)
    extrude(amount=0.48)
bh = hub.part; bh.label = "Oversize_Ball_Bearing_Hub"; bh.color = Color(0.85,0.87,0.91); solids.append(bh)

with BuildPart() as st:
    with BuildSketch(Plane.YZ.offset(R_PLATE-2.4)): Circle(0.46)
    extrude(amount=5.0)
    with BuildSketch(Plane.YZ.offset(R_CASE+1.6)): Circle(1.98)
    extrude(amount=2.0)
stm = st.part; stm.label = "Winding_Stem_Crown"; stm.color = Color(0.86,0.88,0.92); solids.append(stm)

part = Compound(children=solids)
export_step(part, r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\cad\eta_2892_a2_v2.step")
print(f"Exported ETA 2892-A2 v2 with {len(solids)} solids.")

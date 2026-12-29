import math
from build123d import *

# ETA / Peseux 7001 Ultra-Thin Dress Manual (Ø23.30 mm x 2.50 mm H, 21,600 vph)
R_CASE, R_PLATE, H_MAIN = 12.35, 11.65, 0.90
Z_B, H_B = 1.00, 0.70
Z_BT = Z_B + H_B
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

def make_screw_flush(x, y, z_top, name, head_r=0.68, head_h=0.32, slot_w=0.15, color=(0.10, 0.24, 0.74)):
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top-head_h)): Circle(head_r)
        extrude(amount=head_h)
        with BuildSketch(Plane.XY.offset(z_top-0.17)): Rectangle(head_r*2.2, slot_w)
        extrude(amount=0.24, mode=Mode.SUBTRACT)
    p = sp.part.moved(Location((x, y, 0))); p.label = name; p.color = Color(*color); return p

def make_jewel(x, y, z_top, name, outer_r=0.60, bore_r=0.18, h=0.26):
    with BuildPart() as jp:
        with BuildSketch(Plane.XY.offset(z_top-h)): Circle(outer_r); Circle(bore_r, mode=Mode.SUBTRACT)
        extrude(amount=h)
    j = jp.part.moved(Location((x, y, 0))); j.label = name; j.color = Color(0.86, 0.08, 0.28); return j

solids = []
with BuildPart() as spc:
    with BuildSketch(Plane.XY): Circle(R_CASE); Circle(R_PLATE-0.08, mode=Mode.SUBTRACT)
    extrude(amount=Z_BT+0.10)
s = spc.part; s.label = "ETA7001_Spacer_Ring"; s.color = Color(0.28,0.30,0.34); solids.append(s)

with BuildPart() as mp:
    with BuildSketch(Plane.XY): Circle(R_PLATE); Circle(0.70, mode=Mode.SUBTRACT)
    extrude(amount=H_MAIN)
    for (wx, wy, wr, d) in [(BX,BY,4.1,0.28),(RX,RY,4.5,0.28)]:
        with BuildSketch(Plane.XY.offset(H_MAIN-d)):
            with Locations((wx, wy)): Circle(wr)
        extrude(amount=d+0.14, mode=Mode.SUBTRACT)
m = mp.part; m.label = "Mainplate"; m.color = Color(0.76,0.75,0.71); solids.append(m)

barrel = make_gear(4.35, 4.08, 0.66, 76, bore_r=0.9).moved(Location((RX,RY,H_MAIN-0.24)))
barrel.label = "Mainspring_Barrel_Approx"; barrel.color = Color(0.84,0.56,0.28); solids.append(barrel)
ew = make_gear(1.80, 1.48, 0.18, 15, bore_r=0.30, spokes=3).moved(Location((0.8,-2.4,H_MAIN-0.06)))
ew.label = "Escape_Wheel_15T"; ew.color = Color(0.92,0.76,0.34); solids.append(ew)

screw_pts = [(-8.2,2.8,"S1"),(-7.6,-3.8,"S2"),(-1.4,-8.2,"S3"),(7.6,3.2,"S4")]
jewel_pts = [(0.0,0.0,"CJ"),(-2.6,-3.6,"TJ"),(0.8,-2.4,"EJ")]
with BuildPart() as btp:
    with BuildSketch(Plane.XY.offset(Z_B)):
        Circle(R_PLATE-0.55)
        with Locations((BX,BY)): Circle(4.15, mode=Mode.SUBTRACT)
        with Locations((RX,RY)): Circle(4.35, mode=Mode.SUBTRACT)
        with Locations((3.2,5.6)): Circle(3.05, mode=Mode.SUBTRACT)
    extrude(amount=H_B)
    for (sx,sy,_) in screw_pts:
        with BuildSketch(Plane.XY.offset(Z_BT-0.26)):
            with Locations((sx,sy)): Circle(0.92)
        extrude(amount=0.38, mode=Mode.SUBTRACT)
    for (jx,jy,_) in jewel_pts:
        with BuildSketch(Plane.XY.offset(Z_BT-0.22)):
            with Locations((jx,jy)): Circle(0.74)
        extrude(amount=0.34, mode=Mode.SUBTRACT)
fb = btp.part; fb.label = "Sculpted_Full_Bridge_Plate"; fb.color = Color(0.82,0.84,0.88); solids.append(fb)
for (sx,sy,nm) in screw_pts: solids.append(make_screw_flush(sx,sy,Z_BT-0.02,nm))
for (jx,jy,nm) in jewel_pts: solids.append(make_jewel(jx,jy,Z_BT-0.02,nm))

rat = make_gear(4.02, 3.68, 0.36, 54, bore_r=0.72).moved(Location((RX,RY,Z_BT-0.48)))
rat.label = "Ratchet_Wheel_Approx"; rat.color = Color(0.86,0.88,0.92); solids.append(rat)
solids.append(make_screw_flush(RX,RY,Z_BT-0.04,"Ratchet_Screw",head_r=0.95))
crw = make_gear(2.75, 2.48, 0.34, 42, bore_r=0.60).moved(Location((3.2,5.6,Z_BT-0.46)))
crw.label = "Crown_Wheel_Approx"; crw.color = Color(0.84,0.87,0.91); solids.append(crw)
solids.append(make_screw_flush(3.2,5.6,Z_BT-0.04,"Crown_Screw",head_r=0.82))

with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_MAIN-0.04)):
        with Locations((BX,BY)):
            Circle(3.75); Circle(3.25, mode=Mode.SUBTRACT)
            for s in range(3): Rectangle(6.5, 0.30, rotation=s*120.0+18.0)
    extrude(amount=0.26)
b = bw.part; b.label = "Balance_Wheel"; b.color = Color(0.95,0.74,0.22); solids.append(b)
with BuildPart() as hs:
    with BuildSketch(Plane.XY.offset(H_MAIN+0.22)):
        with Locations((BX,BY)):
            for r in [0.95,1.30,1.65,2.0]: Circle(r+0.05); Circle(r, mode=Mode.SUBTRACT)
    extrude(amount=0.09)
h = hs.part; h.label = "Hairspring"; h.color = Color(0.08,0.24,0.85); solids.append(h)
with BuildPart() as bc:
    with BuildSketch(Plane.XY.offset(Z_B+0.18)):
        with Locations((BX+2.2,BY-1.2)): SlotOverall(6.8, 2.85, rotation=-28)
        with Locations((BX,BY)): Circle(1.62)
    extrude(amount=0.52)
c = bc.part; c.label = "Balance_Cock_Incabloc"; c.color = Color(0.83,0.85,0.89); solids.append(c)
solids.append(make_jewel(BX,BY,Z_BT+0.02,"Incabloc_Jewel",outer_r=0.72,h=0.28))
solids.append(make_screw_flush(BX+4.0,BY-2.1,Z_BT-0.02,"Balance_Cock_Screw"))

with BuildPart() as st:
    with BuildSketch(Plane.YZ.offset(R_PLATE-2.2)): Circle(0.42)
    extrude(amount=4.8)
    with BuildSketch(Plane.YZ.offset(R_CASE+1.5)): Circle(1.85)
    extrude(amount=1.9)
stm = st.part; stm.label = "Winding_Stem_Crown"; stm.color = Color(0.86,0.88,0.92); solids.append(stm)

part = Compound(children=solids)
export_step(part, r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\cad\eta_7001_v2.step")
print(f"Exported ETA 7001 v2 with {len(solids)} solids.")

import math
from build123d import *

# A. Schild AS 1130 "Wehrmachtswerk" (Ø29.00 mm x 3.80 mm H, 18,000 vph) — Iconic Broad Vintage Sweeping Bridges!
R_CASE, R_PLATE, H_MAIN = 15.25, 14.50, 1.25
Z_B, H_B = 1.40, 0.96
Z_BT = Z_B + H_B
BX, BY = 6.2, -5.8
RX, RY = -3.8, 6.2

def make_gear(outer_r, root_r, thickness, n_teeth, bore_r=0.60, spokes=0, rim_w=0.40, hub_r=0.92):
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

def make_screw_flush(x, y, z_top, name, head_r=0.88, head_h=0.40, slot_w=0.19, color=(0.76, 0.79, 0.84)):
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top-head_h)): Circle(head_r)
        extrude(amount=head_h)
        with BuildSketch(Plane.XY.offset(z_top-0.20)): Rectangle(head_r*2.2, slot_w)
        extrude(amount=0.28, mode=Mode.SUBTRACT)
    p = sp.part.moved(Location((x, y, 0))); p.label = name; p.color = Color(*color); return p

def make_jewel(x, y, z_top, name, outer_r=0.74, bore_r=0.22, h=0.34):
    with BuildPart() as jp:
        with BuildSketch(Plane.XY.offset(z_top-h)): Circle(outer_r); Circle(bore_r, mode=Mode.SUBTRACT)
        extrude(amount=h)
    j = jp.part.moved(Location((x, y, 0))); j.label = name; j.color = Color(0.86, 0.08, 0.28); return j

solids = []
with BuildPart() as spc:
    with BuildSketch(Plane.XY): Circle(R_CASE); Circle(R_PLATE-0.10, mode=Mode.SUBTRACT)
    extrude(amount=Z_BT+0.14)
s = spc.part; s.label = "AS1130_Spacer_Ring"; s.color = Color(0.28,0.30,0.34); solids.append(s)

with BuildPart() as mp:
    with BuildSketch(Plane.XY): Circle(R_PLATE); Circle(0.86, mode=Mode.SUBTRACT)
    extrude(amount=H_MAIN)
    for (wx, wy, wr, d) in [(BX,BY,5.1,0.36),(RX,RY,5.8,0.38)]:
        with BuildSketch(Plane.XY.offset(H_MAIN-d)):
            with Locations((wx, wy)): Circle(wr)
        extrude(amount=d+0.16, mode=Mode.SUBTRACT)
m = mp.part; m.label = "Mainplate"; m.color = Color(0.75,0.72,0.65); solids.append(m)

barrel = make_gear(5.55, 5.20, 0.96, 80, bore_r=1.15).moved(Location((RX,RY,H_MAIN-0.34)))
barrel.label = "Mainspring_Barrel_Approx"; barrel.color = Color(0.84,0.56,0.28); solids.append(barrel)
ew = make_gear(2.25, 1.88, 0.24, 15, bore_r=0.38, spokes=3).moved(Location((2.8,-3.8,H_MAIN-0.08)))
ew.label = "Escape_Wheel_15T"; ew.color = Color(0.92,0.76,0.34); solids.append(ew)

screw_pts = [(-10.4,3.8,"S1"),(-9.6,-4.8,"S2"),(-1.2,-10.2,"S3"),(8.2,6.2,"S4"),(10.2,1.6,"S5")]
jewel_pts = [(0.0,0.0,"CJ"),(-3.2,-4.4,"TJ"),(2.8,-3.8,"EJ")]
with BuildPart() as btp:
    with BuildSketch(Plane.XY.offset(Z_B)):
        Circle(R_PLATE-0.68)
        with Locations((BX,BY)): Circle(5.20, mode=Mode.SUBTRACT)
        with Locations((RX,RY)): Circle(5.45, mode=Mode.SUBTRACT)
        with Locations((3.2,7.2)): Circle(3.65, mode=Mode.SUBTRACT)
    extrude(amount=H_B)
    for (sx,sy,_) in screw_pts:
        with BuildSketch(Plane.XY.offset(Z_BT-0.34)):
            with Locations((sx,sy)): Circle(1.14)
        extrude(amount=0.46, mode=Mode.SUBTRACT)
    for (jx,jy,_) in jewel_pts:
        with BuildSketch(Plane.XY.offset(Z_BT-0.28)):
            with Locations((jx,jy)): Circle(0.90)
        extrude(amount=0.40, mode=Mode.SUBTRACT)
fb = btp.part; fb.label = "Sculpted_Full_Bridge_Plate"; fb.color = Color(0.80,0.82,0.85); solids.append(fb)
for (sx,sy,nm) in screw_pts: solids.append(make_screw_flush(sx,sy,Z_BT-0.02,nm))
for (jx,jy,nm) in jewel_pts: solids.append(make_jewel(jx,jy,Z_BT-0.02,nm))

rat = make_gear(5.05, 4.65, 0.50, 58, bore_r=0.90).moved(Location((RX,RY,Z_BT-0.64)))
rat.label = "Ratchet_Wheel_Approx"; rat.color = Color(0.86,0.88,0.92); solids.append(rat)
solids.append(make_screw_flush(RX,RY,Z_BT-0.05,"Ratchet_Screw",head_r=1.18))
crw = make_gear(3.35, 3.02, 0.46, 44, bore_r=0.72).moved(Location((3.2,7.2,Z_BT-0.60)))
crw.label = "Crown_Wheel_Approx"; crw.color = Color(0.84,0.87,0.91); solids.append(crw)
solids.append(make_screw_flush(3.2,7.2,Z_BT-0.05,"Crown_Screw",head_r=0.98))

with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_MAIN-0.05)):
        with Locations((BX,BY)):
            Circle(4.65); Circle(4.05, mode=Mode.SUBTRACT)
            for s in range(3): Rectangle(8.2, 0.38, rotation=s*120.0+18.0)
    extrude(amount=0.38)
b = bw.part; b.label = "Balance_Wheel"; b.color = Color(0.95,0.74,0.22); solids.append(b)
with BuildPart() as hs:
    with BuildSketch(Plane.XY.offset(H_MAIN+0.33)):
        with Locations((BX,BY)):
            for r in [1.15,1.55,1.95,2.35]: Circle(r+0.06); Circle(r, mode=Mode.SUBTRACT)
    extrude(amount=0.12)
h = hs.part; h.label = "Hairspring"; h.color = Color(0.08,0.24,0.85); solids.append(h)
with BuildPart() as bc:
    with BuildSketch(Plane.XY.offset(Z_B+0.24)):
        with Locations((BX+2.6,BY-1.8)): SlotOverall(8.4, 3.65, rotation=-34)
        with Locations((BX,BY)): Circle(2.0)
    extrude(amount=0.72)
c = bc.part; c.label = "Balance_Cock_Incabloc"; c.color = Color(0.82,0.84,0.88); solids.append(c)
solids.append(make_jewel(BX,BY,Z_BT+0.04,"Incabloc_Jewel",outer_r=0.88,h=0.36))
solids.append(make_screw_flush(BX+4.6,BY-3.1,Z_BT-0.02,"Balance_Cock_Screw"))

with BuildPart() as st:
    with BuildSketch(Plane.YZ.offset(R_PLATE-2.6)): Circle(0.54)
    extrude(amount=5.4)
    with BuildSketch(Plane.YZ.offset(R_CASE+1.8)): Circle(2.30)
    extrude(amount=2.3)
stm = st.part; stm.label = "Winding_Stem_Crown"; stm.color = Color(0.86,0.88,0.92); solids.append(stm)

part = Compound(children=solids)
export_step(part, r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\cad\as_1130_v2.step")
print(f"Exported AS 1130 v2 with {len(solids)} solids.")

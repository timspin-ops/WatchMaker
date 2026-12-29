import math
from build123d import *

# ETA / Unitas 6498-1 (Savonnette 6h small seconds) — FULL-COVERAGE SCULPTED PLATE (Ø36.60 mm x 4.50 mm H)
R_CASE, R_PLATE, H_MAIN = 19.15, 18.30, 1.55
Z_B, H_B = 1.71, 1.16
Z_BT = Z_B + H_B
BX, BY = -4.2, -9.8   # Rotated 6h Savonnette balance well!
RX, RY =  3.2,  8.6

def make_gear(outer_r, root_r, thickness, n_teeth, bore_r=0.70, spokes=0, rim_w=0.45, hub_r=1.05):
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
            if spokes > 0 and (root_r - rim_w) > (hub_r + 0.35):
                for s in range(spokes):
                    sa, ha = s*(2*math.pi/spokes), (math.pi/spokes)*0.72
                    sp = [((root_r-rim_w)*math.cos(sa-ha+2*ha*k/5), (root_r-rim_w)*math.sin(sa-ha+2*ha*k/5)) for k in range(6)]
                    sp += [(hub_r*math.cos(sa+ha-2*ha*k/5), hub_r*math.sin(sa+ha-2*ha*k/5)) for k in range(6)]
                    Polygon(*sp, align=None, mode=Mode.SUBTRACT)
        extrude(amount=thickness)
    return gp.part

def make_screw_flush(x, y, z_top, name, head_r=1.06, head_h=0.48, slot_w=0.22, color=(0.10, 0.24, 0.74)):
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top-head_h)): Circle(head_r)
        extrude(amount=head_h)
        with BuildSketch(Plane.XY.offset(z_top-0.24)): Rectangle(head_r*2.2, slot_w)
        extrude(amount=0.34, mode=Mode.SUBTRACT)
    p = sp.part.moved(Location((x, y, 0))); p.label = name; p.color = Color(*color); return p

def make_jewel(x, y, z_top, name, outer_r=0.92, bore_r=0.26, h=0.40):
    with BuildPart() as jp:
        with BuildSketch(Plane.XY.offset(z_top-h)): Circle(outer_r); Circle(bore_r, mode=Mode.SUBTRACT)
        extrude(amount=h)
    j = jp.part.moved(Location((x, y, 0))); j.label = name; j.color = Color(0.86, 0.08, 0.28); return j

solids = []
with BuildPart() as spc:
    with BuildSketch(Plane.XY): Circle(R_CASE); Circle(R_PLATE-0.12, mode=Mode.SUBTRACT)
    extrude(amount=Z_BT+0.16)
s = spc.part; s.label = "ETA6498_Spacer_Ring"; s.color = Color(0.28,0.30,0.34); solids.append(s)

with BuildPart() as mp:
    with BuildSketch(Plane.XY): Circle(R_PLATE); Circle(1.05, mode=Mode.SUBTRACT)
    extrude(amount=H_MAIN)
    for (wx, wy, wr, d) in [(BX,BY,6.3,0.45),(RX,RY,7.4,0.50)]:
        with BuildSketch(Plane.XY.offset(H_MAIN-d)):
            with Locations((wx, wy)): Circle(wr)
        extrude(amount=d+0.2, mode=Mode.SUBTRACT)
m = mp.part; m.label = "Mainplate"; m.color = Color(0.76,0.74,0.68); solids.append(m)

barrel = make_gear(7.0, 6.62, 1.24, 80, bore_r=1.4).moved(Location((RX,RY,H_MAIN-0.42)))
barrel.label = "Mainspring_Barrel_80T"; barrel.color = Color(0.84,0.56,0.28); solids.append(barrel)
ew = make_gear(2.70, 2.26, 0.30, 15, bore_r=0.45, spokes=3).moved(Location((4.8,-4.2,H_MAIN-0.08)))
ew.label = "Escape_Wheel_15T"; ew.color = Color(0.92,0.76,0.34); solids.append(ew)

screw_pts = [(-13.4,5.6,"S1"),(-12.6,-5.8,"S2"),(11.8,-6.2,"S3"),(12.8,2.6,"S4"),(-4.4,13.6,"S5")]
jewel_pts = [(0.0,0.0,"CJ"),(4.8,-4.2,"EJ"),(0.0,-8.6,"FJ")]
with BuildPart() as btp:
    with BuildSketch(Plane.XY.offset(Z_B)):
        Circle(R_PLATE-0.85)
        with Locations((BX,BY)): Circle(6.45, mode=Mode.SUBTRACT)
        with Locations((RX,RY)): Circle(6.75, mode=Mode.SUBTRACT)
        with Locations((-5.6,8.2)): Circle(4.55, mode=Mode.SUBTRACT)
    extrude(amount=H_B)
    for (sx,sy,_) in screw_pts:
        with BuildSketch(Plane.XY.offset(Z_BT-0.42)):
            with Locations((sx,sy)): Circle(1.36)
        extrude(amount=0.55, mode=Mode.SUBTRACT)
    for (jx,jy,_) in jewel_pts:
        with BuildSketch(Plane.XY.offset(Z_BT-0.36)):
            with Locations((jx,jy)): Circle(1.22)
        extrude(amount=0.50, mode=Mode.SUBTRACT)
fb = btp.part; fb.label = "Sculpted_Full_Bridge_Plate"; fb.color = Color(0.80,0.82,0.86); solids.append(fb)
for (sx,sy,nm) in screw_pts: solids.append(make_screw_flush(sx,sy,Z_BT-0.02,nm))
for (jx,jy,nm) in jewel_pts: solids.append(make_jewel(jx,jy,Z_BT-0.02,nm))

rat = make_gear(6.35, 5.88, 0.62, 62, bore_r=1.1).moved(Location((RX,RY,Z_BT-0.78)))
rat.label = "Ratchet_Wheel_Approx"; rat.color = Color(0.86,0.88,0.92); solids.append(rat)
solids.append(make_screw_flush(RX,RY,Z_BT-0.06,"Ratchet_Screw",head_r=1.45,head_h=0.52))
crw = make_gear(4.20, 3.82, 0.56, 48, bore_r=0.95).moved(Location((-5.6,8.2,Z_BT-0.72)))
crw.label = "Crown_Wheel_Approx"; crw.color = Color(0.84,0.87,0.91); solids.append(crw)
solids.append(make_screw_flush(-5.6,8.2,Z_BT-0.06,"Crown_Screw",head_r=1.22,head_h=0.50))

with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_MAIN-0.06)):
        with Locations((BX,BY)):
            Circle(5.65); Circle(4.95, mode=Mode.SUBTRACT)
            for s in range(3): Rectangle(10.0, 0.46, rotation=s*120.0+18.0)
    extrude(amount=0.46)
b = bw.part; b.label = "Balance_Wheel"; b.color = Color(0.95,0.74,0.22); solids.append(b)
with BuildPart() as hs:
    with BuildSketch(Plane.XY.offset(H_MAIN+0.40)):
        with Locations((BX,BY)):
            for r in [1.35,1.85,2.35,2.85]: Circle(r+0.075); Circle(r, mode=Mode.SUBTRACT)
    extrude(amount=0.16)
h = hs.part; h.label = "Hairspring"; h.color = Color(0.08,0.24,0.85); solids.append(h)
with BuildPart() as bc:
    with BuildSketch(Plane.XY.offset(Z_B+0.30)):
        with Locations((BX-3.4,BY-2.2)): SlotOverall(10.2, 4.25, rotation=32)
        with Locations((BX,BY)): Circle(2.40)
    extrude(amount=0.86)
c = bc.part; c.label = "Balance_Cock_Incabloc"; c.color = Color(0.82,0.84,0.88); solids.append(c)
solids.append(make_jewel(BX,BY,Z_BT+0.05,"Incabloc_Jewel",outer_r=1.05,h=0.44))
solids.append(make_screw_flush(BX-5.8,BY-3.8,Z_BT-0.02,"Balance_Cock_Screw",head_r=1.10))

with BuildPart() as st:
    with BuildSketch(Plane.YZ.offset(R_PLATE-3.2)): Circle(0.65)
    extrude(amount=6.2)
    with BuildSketch(Plane.YZ.offset(R_CASE+2.0)): Circle(2.85)
    extrude(amount=2.8)
stm = st.part; stm.label = "Winding_Stem_Crown"; stm.color = Color(0.86,0.88,0.92); solids.append(stm)

part = Compound(children=solids)
export_step(part, r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\cad\eta_6498_1_v2.step")
print(f"Exported ETA 6498-1 v2 with {len(solids)} solids.")

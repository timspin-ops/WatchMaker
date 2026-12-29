import math
from build123d import *

# Omega Cal. 565 Vintage Rose-Copper / Pink-Gilt Automatic (Ø27.90 mm x 5.05 mm H, 19,800 vph)
R_CASE, R_PLATE, H_MAIN = 14.70, 13.95, 1.55
Z_B, H_B = 1.72, 1.06
Z_BT = Z_B + H_B
BX, BY = 4.6, -5.8
RX, RY = -4.8, 4.2
COPPER = (0.86, 0.46, 0.24)
COPPER_DARK = (0.76, 0.39, 0.19)

def make_gear(outer_r, root_r, thickness, n_teeth, bore_r=0.56, spokes=0, rim_w=0.38, hub_r=0.88):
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

def make_screw_flush(x, y, z_top, name, head_r=0.80, head_h=0.38, slot_w=0.17, color=(0.82, 0.85, 0.90)):
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top-head_h)): Circle(head_r)
        extrude(amount=head_h)
        with BuildSketch(Plane.XY.offset(z_top-0.19)): Rectangle(head_r*2.2, slot_w)
        extrude(amount=0.27, mode=Mode.SUBTRACT)
    p = sp.part.moved(Location((x, y, 0))); p.label = name; p.color = Color(*color); return p

def make_jewel(x, y, z_top, name, outer_r=0.70, bore_r=0.21, h=0.32):
    with BuildPart() as jp:
        with BuildSketch(Plane.XY.offset(z_top-h)): Circle(outer_r); Circle(bore_r, mode=Mode.SUBTRACT)
        extrude(amount=h)
    j = jp.part.moved(Location((x, y, 0))); j.label = name; j.color = Color(0.86, 0.08, 0.28); return j

solids = []
with BuildPart() as spc:
    with BuildSketch(Plane.XY): Circle(R_CASE); Circle(R_PLATE-0.08, mode=Mode.SUBTRACT)
    extrude(amount=Z_BT+0.14)
s = spc.part; s.label = "Omega565_Spacer_Ring"; s.color = Color(0.28,0.30,0.34); solids.append(s)

with BuildPart() as mp:
    with BuildSketch(Plane.XY): Circle(R_PLATE); Circle(0.82, mode=Mode.SUBTRACT)
    extrude(amount=H_MAIN)
    for (wx, wy, wr, d) in [(BX,BY,4.8,0.40),(RX,RY,5.2,0.42)]:
        with BuildSketch(Plane.XY.offset(H_MAIN-d)):
            with Locations((wx, wy)): Circle(wr)
        extrude(amount=d+0.18, mode=Mode.SUBTRACT)
m = mp.part; m.label = "Mainplate_Rose_Copper"; m.color = Color(*COPPER_DARK); solids.append(m)

barrel = make_gear(5.0, 4.68, 1.04, 78, bore_r=1.05).moved(Location((RX,RY,H_MAIN-0.38)))
barrel.label = "Mainspring_Barrel_Approx"; barrel.color = Color(0.92,0.74,0.28); solids.append(barrel)
ew = make_gear(2.05, 1.70, 0.24, 15, bore_r=0.34, spokes=3).moved(Location((1.0,-3.2,H_MAIN-0.08)))
ew.label = "Escape_Wheel_15T"; ew.color = Color(0.92,0.76,0.34); solids.append(ew)

screw_pts = [(-9.4,5.4,"OS1"),(-9.2,-2.2,"OS2"),(-2.8,-9.2,"OS3"),(9.2,2.4,"OS4"),(3.0,9.8,"OS5")]
jewel_pts = [(-2.6,-3.8,"OJ1"),(-0.8,-6.0,"OJ2"),(1.4,4.6,"OJ3")]
with BuildPart() as btp:
    with BuildSketch(Plane.XY.offset(Z_B)):
        Circle(R_PLATE-0.66)
        with Locations((BX,BY)): Circle(4.86, mode=Mode.SUBTRACT)
        with Locations((RX,RY)): Circle(4.92, mode=Mode.SUBTRACT)
    extrude(amount=H_B)
    for (sx,sy,_) in screw_pts:
        with BuildSketch(Plane.XY.offset(Z_BT-0.34)):
            with Locations((sx,sy)): Circle(1.04)
        extrude(amount=0.46, mode=Mode.SUBTRACT)
    for (jx,jy,_) in jewel_pts:
        with BuildSketch(Plane.XY.offset(Z_BT-0.28)):
            with Locations((jx,jy)): Circle(0.84)
        extrude(amount=0.40, mode=Mode.SUBTRACT)
fb = btp.part; fb.label = "Sculpted_Rose_Copper_Bridge"; fb.color = Color(*COPPER); solids.append(fb)
for (sx,sy,nm) in screw_pts: solids.append(make_screw_flush(sx,sy,Z_BT-0.02,nm))
for (jx,jy,nm) in jewel_pts: solids.append(make_jewel(jx,jy,Z_BT-0.02,nm))

rat = make_gear(4.55, 4.18, 0.48, 58, bore_r=0.84).moved(Location((RX,RY,Z_BT-0.62)))
rat.label = "Ratchet_Wheel_Approx"; rat.color = Color(0.86,0.88,0.92); solids.append(rat)
solids.append(make_screw_flush(RX,RY,Z_BT-0.05,"Ratchet_Screw",head_r=1.10))

with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_MAIN-0.06)):
        with Locations((BX,BY)):
            Circle(4.32); Circle(3.72, mode=Mode.SUBTRACT)
            for s in range(3): Rectangle(7.4, 0.35, rotation=s*120.0+12.0)
    extrude(amount=0.38)
b = bw.part; b.label = "Balance_Wheel"; b.color = Color(0.95,0.74,0.22); solids.append(b)
with BuildPart() as hs:
    with BuildSketch(Plane.XY.offset(H_MAIN+0.32)):
        with Locations((BX,BY)):
            for r in [1.05,1.44,1.82,2.20]: Circle(r+0.055); Circle(r, mode=Mode.SUBTRACT)
    extrude(amount=0.12)
h = hs.part; h.label = "Hairspring"; h.color = Color(0.08,0.24,0.85); solids.append(h)
with BuildPart() as bc:
    with BuildSketch(Plane.XY.offset(Z_B+0.26)):
        with Locations((BX+2.6,BY-1.8)): SlotOverall(8.2, 3.45, rotation=-32)
        with Locations((BX,BY)): Circle(1.92)
    extrude(amount=0.80)
c = bc.part; c.label = "Balance_Cock_SwanNeck_Copper"; c.color = Color(*COPPER); solids.append(c)
solids.append(make_jewel(BX,BY,Z_BT+0.04,"Incabloc_Jewel",outer_r=0.84,h=0.38))
solids.append(make_screw_flush(BX+4.6,BY-3.1,Z_BT-0.02,"Balance_Cock_Screw"))

with BuildPart() as hub:
    with BuildSketch(Plane.XY.offset(Z_BT-0.03)): Circle(3.1); Circle(1.1, mode=Mode.SUBTRACT)
    extrude(amount=0.60)
bh = hub.part; bh.label = "Rotor_Hub_Rose_Copper"; bh.color = Color(*COPPER); solids.append(bh)

with BuildPart() as st:
    with BuildSketch(Plane.YZ.offset(R_PLATE-2.6)): Circle(0.52)
    extrude(amount=5.2)
    with BuildSketch(Plane.YZ.offset(R_CASE+1.8)): Circle(2.20)
    extrude(amount=2.2)
stm = st.part; stm.label = "Winding_Stem_Crown"; stm.color = Color(0.86,0.88,0.92); solids.append(stm)

part = Compound(children=solids)
export_step(part, r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\cad\omega_565_v2.step")
print(f"Exported Omega 565 v2 with {len(solids)} solids.")

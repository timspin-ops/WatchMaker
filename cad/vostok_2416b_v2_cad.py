import math
from build123d import *

# Vostok 2416B Robust Russian Automatic (Ø24.00 mm x 6.30 mm H, 19,800 vph, 31 jewels)
R_CASE, R_PLATE, H_MAIN = 12.80, 12.00, 1.95
Z_B, H_B = 2.12, 1.18
Z_BT = Z_B + H_B
BX, BY = -4.2, -4.4
RX, RY =  4.2,  3.8

def make_gear(outer_r, root_r, thickness, n_teeth, bore_r=0.52, spokes=0, rim_w=0.35, hub_r=0.82):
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

def make_screw_flush(x, y, z_top, name, head_r=0.72, head_h=0.38, slot_w=0.16, color=(0.78, 0.80, 0.84)):
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top-head_h)): Circle(head_r)
        extrude(amount=head_h)
        with BuildSketch(Plane.XY.offset(z_top-0.19)): Rectangle(head_r*2.2, slot_w)
        extrude(amount=0.27, mode=Mode.SUBTRACT)
    p = sp.part.moved(Location((x, y, 0))); p.label = name; p.color = Color(*color); return p

def make_jewel(x, y, z_top, name, outer_r=0.64, bore_r=0.19, h=0.32):
    with BuildPart() as jp:
        with BuildSketch(Plane.XY.offset(z_top-h)): Circle(outer_r); Circle(bore_r, mode=Mode.SUBTRACT)
        extrude(amount=h)
    j = jp.part.moved(Location((x, y, 0))); j.label = name; j.color = Color(0.86, 0.08, 0.28); return j

solids = []
with BuildPart() as spc:
    with BuildSketch(Plane.XY): Circle(R_CASE); Circle(R_PLATE-0.08, mode=Mode.SUBTRACT)
    extrude(amount=Z_BT+0.14)
s = spc.part; s.label = "Vostok_Spacer_Ring"; s.color = Color(0.26,0.28,0.32); solids.append(s)

with BuildPart() as mp:
    with BuildSketch(Plane.XY): Circle(R_PLATE); Circle(0.75, mode=Mode.SUBTRACT)
    extrude(amount=H_MAIN)
    for (wx, wy, wr, d) in [(BX,BY,4.2,0.42),(RX,RY,4.5,0.42)]:
        with BuildSketch(Plane.XY.offset(H_MAIN-d)):
            with Locations((wx, wy)): Circle(wr)
        extrude(amount=d+0.18, mode=Mode.SUBTRACT)
m = mp.part; m.label = "Mainplate"; m.color = Color(0.72,0.74,0.78); solids.append(m)

barrel = make_gear(4.4, 4.12, 1.15, 76, bore_r=0.95).moved(Location((RX,RY,H_MAIN-0.38)))
barrel.label = "Mainspring_Barrel_Approx"; barrel.color = Color(0.82,0.56,0.28); solids.append(barrel)
ew = make_gear(1.85, 1.54, 0.22, 15, bore_r=0.32, spokes=3).moved(Location((-1.4,-2.6,H_MAIN-0.08)))
ew.label = "Escape_Wheel_15T"; ew.color = Color(0.92,0.76,0.34); solids.append(ew)

screw_pts = [(7.8,-2.4,"VS1"),(4.2,-7.8,"VS2"),(-2.8,-8.4,"VS3"),(-7.8,3.8,"VS4"),(-1.4,8.6,"VS5")]
jewel_pts = [(2.6,-3.8,"VJ1"),(0.8,-5.4,"VJ2"),(-2.6,3.2,"VJ3")]
with BuildPart() as btp:
    with BuildSketch(Plane.XY.offset(Z_B)):
        Circle(R_PLATE-0.60)
        with Locations((BX,BY)): Circle(4.28, mode=Mode.SUBTRACT)
        with Locations((RX,RY)): Circle(4.35, mode=Mode.SUBTRACT)
    extrude(amount=H_B)
    for (sx,sy,_) in screw_pts:
        with BuildSketch(Plane.XY.offset(Z_BT-0.34)):
            with Locations((sx,sy)): Circle(0.96)
        extrude(amount=0.46, mode=Mode.SUBTRACT)
    for (jx,jy,_) in jewel_pts:
        with BuildSketch(Plane.XY.offset(Z_BT-0.28)):
            with Locations((jx,jy)): Circle(0.78)
        extrude(amount=0.40, mode=Mode.SUBTRACT)
fb = btp.part; fb.label = "Sculpted_Full_Bridge_Plate"; fb.color = Color(0.77,0.79,0.82); solids.append(fb)
for (sx,sy,nm) in screw_pts: solids.append(make_screw_flush(sx,sy,Z_BT-0.02,nm))
for (jx,jy,nm) in jewel_pts: solids.append(make_jewel(jx,jy,Z_BT-0.02,nm))

rat = make_gear(4.02, 3.68, 0.48, 54, bore_r=0.74).moved(Location((RX,RY,Z_BT-0.62)))
rat.label = "Ratchet_Wheel_Approx"; rat.color = Color(0.86,0.88,0.92); solids.append(rat)
solids.append(make_screw_flush(RX,RY,Z_BT-0.05,"Ratchet_Screw",head_r=0.98))

with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_MAIN-0.06)):
        with Locations((BX,BY)):
            Circle(3.85); Circle(3.32, mode=Mode.SUBTRACT)
            for s in range(3): Rectangle(6.6, 0.32, rotation=s*120.0+18.0)
    extrude(amount=0.36)
b = bw.part; b.label = "Balance_Wheel"; b.color = Color(0.95,0.74,0.22); solids.append(b)
with BuildPart() as hs:
    with BuildSketch(Plane.XY.offset(H_MAIN+0.30)):
        with Locations((BX,BY)):
            for r in [0.96,1.32,1.68,2.04]: Circle(r+0.05); Circle(r, mode=Mode.SUBTRACT)
    extrude(amount=0.11)
h = hs.part; h.label = "Hairspring"; h.color = Color(0.08,0.24,0.85); solids.append(h)
with BuildPart() as bc:
    with BuildSketch(Plane.XY.offset(Z_B+0.28)):
        with Locations((BX-1.8,BY-1.8)): SlotOverall(7.2, 3.20, rotation=44)
        with Locations((BX,BY)): Circle(1.70)
    extrude(amount=0.90)
c = bc.part; c.label = "Balance_Cock_Vostok"; c.color = Color(0.80,0.82,0.85); solids.append(c)
solids.append(make_jewel(BX,BY,Z_BT+0.04,"Shock_Jewel",outer_r=0.78,h=0.36))
solids.append(make_screw_flush(BX-3.4,BY-3.4,Z_BT-0.02,"Balance_Cock_Screw"))

with BuildPart() as hub:
    with BuildSketch(Plane.XY.offset(Z_BT-0.03)): Circle(2.75); Circle(1.00, mode=Mode.SUBTRACT)
    extrude(amount=0.60)
bh = hub.part; bh.label = "Rotor_Hub_Vostok"; bh.color = Color(0.82,0.84,0.88); solids.append(bh)

with BuildPart() as st:
    with BuildSketch(Plane.YZ.offset(R_PLATE-2.4)): Circle(0.48)
    extrude(amount=5.0)
    with BuildSketch(Plane.YZ.offset(R_CASE+1.6)): Circle(2.05)
    extrude(amount=2.1)
stm = st.part; stm.label = "Winding_Stem_Crown"; stm.color = Color(0.86,0.88,0.92); solids.append(stm)

part = Compound(children=solids)
export_step(part, r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\cad\vostok_2416b_v2.step")
print(f"Exported Vostok 2416B v2 with {len(solids)} solids.")

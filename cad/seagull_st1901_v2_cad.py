import math
from build123d import *

# Seagull ST1901 / Venus 175 Manual 7-Pillar Column-Wheel Chronograph (Ø31.30 mm x 6.25 mm H)
R_CASE, R_PLATE, H_MAIN = 16.40, 15.65, 1.75
Z_B, H_B = 1.92, 1.12
Z_BT = Z_B + H_B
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

def make_screw_flush(x, y, z_top, name, head_r=0.84, head_h=0.42, slot_w=0.18, color=(0.10, 0.24, 0.74)):
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top-head_h)): Circle(head_r)
        extrude(amount=head_h)
        with BuildSketch(Plane.XY.offset(z_top-0.21)): Rectangle(head_r*2.2, slot_w)
        extrude(amount=0.29, mode=Mode.SUBTRACT)
    p = sp.part.moved(Location((x, y, 0))); p.label = name; p.color = Color(*color); return p

def make_jewel(x, y, z_top, name, outer_r=0.72, bore_r=0.22, h=0.34):
    with BuildPart() as jp:
        with BuildSketch(Plane.XY.offset(z_top-h)): Circle(outer_r); Circle(bore_r, mode=Mode.SUBTRACT)
        extrude(amount=h)
    j = jp.part.moved(Location((x, y, 0))); j.label = name; j.color = Color(0.86, 0.08, 0.28); return j

solids = []
with BuildPart() as spc:
    with BuildSketch(Plane.XY): Circle(R_CASE); Circle(R_PLATE-0.10, mode=Mode.SUBTRACT)
    extrude(amount=Z_BT+0.16)
s = spc.part; s.label = "ST1901_Spacer_Ring"; s.color = Color(0.28,0.30,0.34); solids.append(s)

with BuildPart() as mp:
    with BuildSketch(Plane.XY): Circle(R_PLATE); Circle(0.85, mode=Mode.SUBTRACT)
    extrude(amount=H_MAIN)
    with BuildSketch(Plane.XY.offset(H_MAIN-0.42)):
        with Locations((BX,BY)): Circle(5.1)
    extrude(amount=0.60, mode=Mode.SUBTRACT)
m = mp.part; m.label = "Mainplate"; m.color = Color(0.73,0.75,0.79); solids.append(m)

barrel = make_gear(5.6, 5.25, 1.15, 80, bore_r=1.1).moved(Location((6.2,4.4,H_MAIN-0.38)))
barrel.label = "Mainspring_Barrel_Approx"; barrel.color = Color(0.82,0.56,0.28); solids.append(barrel)
ew = make_gear(2.15, 1.78, 0.24, 15, bore_r=0.36, spokes=3).moved(Location((-2.0,-4.4,H_MAIN-0.08)))
ew.label = "Escape_Wheel_15T"; ew.color = Color(0.92,0.76,0.34); solids.append(ew)

screw_pts = [(9.6,5.8,"CS1"),(10.6,-2.2,"CS2"),(4.8,-10.2,"CS3"),(-10.2,4.4,"CS4"),(3.4,10.6,"CS5")]
jewel_pts = [(0.0,0.0,"CJ"),(4.4,-2.6,"TJ"),(1.8,-6.0,"EJ")]
with BuildPart() as btp:
    with BuildSketch(Plane.XY.offset(Z_B)):
        Circle(R_PLATE-0.75)
        with Locations((BX,BY)): Circle(5.18, mode=Mode.SUBTRACT)
        with Locations((CWX,CWY)): Circle(3.45, mode=Mode.SUBTRACT)
    extrude(amount=H_B)
    for (sx,sy,_) in screw_pts:
        with BuildSketch(Plane.XY.offset(Z_BT-0.36)):
            with Locations((sx,sy)): Circle(1.10)
        extrude(amount=0.48, mode=Mode.SUBTRACT)
    for (jx,jy,_) in jewel_pts:
        with BuildSketch(Plane.XY.offset(Z_BT-0.28)):
            with Locations((jx,jy)): Circle(0.86)
        extrude(amount=0.42, mode=Mode.SUBTRACT)
fb = btp.part; fb.label = "Sculpted_Full_Chrono_Bridge"; fb.color = Color(0.81,0.83,0.87); solids.append(fb)
for (sx,sy,nm) in screw_pts: solids.append(make_screw_flush(sx,sy,Z_BT-0.02,nm))
for (jx,jy,nm) in jewel_pts: solids.append(make_jewel(jx,jy,Z_BT-0.02,nm))

# Signature 7-Pillar Vertical Column Wheel inside upper recess!
cw_base = make_gear(2.85, 2.55, 0.42, 14, bore_r=0.72).moved(Location((CWX,CWY,Z_BT-0.62)))
cw_base.label = "Column_Wheel_7Pillar_Base"; cw_base.color = Color(0.86,0.88,0.92); solids.append(cw_base)
for k in range(7):
    ang = k * (2.0 * math.pi / 7.0)
    with BuildPart() as pil:
        with BuildSketch(Plane.XY.offset(Z_BT-0.22)):
            with Locations((CWX + 2.0*math.cos(ang), CWY + 2.0*math.sin(ang))):
                Circle(0.42)
        extrude(amount=1.05)
    pp = pil.part; pp.label = f"Column_Pillar_{k+1}"; pp.color = Color(0.90,0.92,0.96); solids.append(pp)
solids.append(make_screw_flush(CWX,CWY,Z_BT+0.32,"Column_Wheel_Screw",head_r=0.88))

# Lateral clutch & reset hammer levers across the bridge!
with BuildPart() as cl:
    with BuildSketch(Plane.XY.offset(Z_BT+0.02)):
        with Locations((3.8,3.6)): SlotOverall(9.6, 1.85, rotation=-28)
    extrude(amount=0.40)
cll = cl.part; cll.label = "Lateral_Clutch_Lever"; cll.color = Color(0.87,0.89,0.92); solids.append(cll)
with BuildPart() as hm:
    with BuildSketch(Plane.XY.offset(Z_BT+0.04)):
        with Locations((-0.4,1.2)): SlotOverall(8.8, 2.10, rotation=24)
    extrude(amount=0.42)
rh = hm.part; rh.label = "Reset_Hammer"; rh.color = Color(0.89,0.91,0.94); solids.append(rh)

with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_MAIN-0.04)):
        with Locations((BX,BY)):
            Circle(4.42); Circle(3.82, mode=Mode.SUBTRACT)
            for s in range(3): Rectangle(7.6, 0.36, rotation=s*120.0+16.0)
    extrude(amount=0.40)
b = bw.part; b.label = "Balance_Wheel"; b.color = Color(0.95,0.74,0.22); solids.append(b)
with BuildPart() as hs:
    with BuildSketch(Plane.XY.offset(H_MAIN+0.36)):
        with Locations((BX,BY)):
            for r in [1.10,1.48,1.86,2.24]: Circle(r+0.06); Circle(r, mode=Mode.SUBTRACT)
    extrude(amount=0.12)
h = hs.part; h.label = "Hairspring"; h.color = Color(0.08,0.24,0.85); solids.append(h)
with BuildPart() as bc:
    with BuildSketch(Plane.XY.offset(Z_B+0.28)):
        with Locations((BX-2.6,BY-2.0)): SlotOverall(8.6, 3.60, rotation=36)
        with Locations((BX,BY)): Circle(1.98)
    extrude(amount=0.84)
c = bc.part; c.label = "Balance_Cock_SwanNeck"; c.color = Color(0.82,0.84,0.88); solids.append(c)
solids.append(make_jewel(BX,BY,Z_BT+0.04,"Shock_Jewel",outer_r=0.86,h=0.38))
solids.append(make_screw_flush(BX-4.6,BY-3.5,Z_BT-0.02,"Balance_Cock_Screw",head_r=0.86))

with BuildPart() as st:
    with BuildSketch(Plane.YZ.offset(R_PLATE-2.6)): Circle(0.55)
    extrude(amount=5.4)
    with BuildSketch(Plane.YZ.offset(R_CASE+1.8)): Circle(2.25)
    extrude(amount=2.3)
stm = st.part; stm.label = "Winding_Stem_Crown"; stm.color = Color(0.86,0.88,0.92); solids.append(stm)
for idx, deg in enumerate([30.0, -30.0]):
    with BuildPart() as pu:
        with BuildSketch(Plane.YZ.offset(R_PLATE-1.2)): Circle(0.76)
        extrude(amount=3.8)
        with BuildSketch(Plane.YZ.offset(R_CASE+1.8)): Circle(1.65)
        extrude(amount=2.0)
    p = pu.part.rotate(Axis.Z, deg); p.label = f"Chrono_Pusher_{'2h' if idx == 0 else '4h'}"; p.color = Color(0.88,0.90,0.94); solids.append(p)

part = Compound(children=solids)
export_step(part, r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\cad\seagull_st1901_v2.step")
print(f"Exported Seagull ST1901 v2 with {len(solids)} solids.")

import math
from build123d import *

# Parametric TMI NH35A / 4R36 Family Base v2 — FULL-COVERAGE SCULPTED INTERLOCKING PLATES!
# Directly matches the approved side-by-side blueprint (`nh35a_side_by_side.md`):
#   - ~85% coverage broad satin-silver brushed barrel/train bridge plate
#   - Boolean-cut circular machined RECESS around Balance Wheel (7–9 o'clock)
#   - Boolean-cut circular machined RECESS around exposed Ratchet Wheel (1–3 o'clock)
#   - Going-train gears tucked cleanly UNDER the broad sculpted bridge plate (only ruby pivots poke through!)
#   - Countersunk screw pockets so every slotted screw sits FLUSH inside the plate
#   - Outer matte movement spacer ring hugging the movement just like a real NH35A grey holder!
#
# Tooth count honesty note:
#   - Escape wheel = 15T (standard 3 Hz lever escapement fact).
#   - Other gear tooth counts are VISUAL APPROXIMATIONS (TMI/Seiko does not publish full tooth tables).

R_CASE = 14.60   # Grey polymer/metal movement spacer ring OD
R_PLATE = 13.70  # Ø27.40 mm NH35A movement OD
H_MAIN = 1.65    # Mainplate thickness
Z_BRIDGE_BOT = H_MAIN + 0.16
H_BRIDGE = 1.12  # Thick sculpted interlocking bridge plates!
Z_BRIDGE_TOP = Z_BRIDGE_BOT + H_BRIDGE

# Key layout coordinates (rear view, crown at 3 o'clock / +X):
BX, BY = -6.10, -1.60   # Balance wheel center (7–9 o'clock!)
RX, RY =  4.40,  4.80   # Ratchet wheel & barrel center (1–3 o'clock!)

def make_gear(outer_r, root_r, thickness, n_teeth, bore_r=0.55, spokes=0, rim_w=0.40, hub_r=0.90):
    pts = []
    step = 2.0 * math.pi / n_teeth
    for i in range(n_teeth):
        a0 = i * step
        pts.append((root_r * math.cos(a0), root_r * math.sin(a0)))
        pts.append((root_r * math.cos(a0 + step * 0.22), root_r * math.sin(a0 + step * 0.22)))
        pts.append((outer_r * math.cos(a0 + step * 0.34), outer_r * math.sin(a0 + step * 0.34)))
        pts.append((outer_r * math.cos(a0 + step * 0.56), outer_r * math.sin(a0 + step * 0.56)))
        pts.append((root_r * math.cos(a0 + step * 0.68), root_r * math.sin(a0 + step * 0.68)))
    with BuildPart() as gp:
        with BuildSketch(Plane.XY):
            Polygon(*pts, align=None)
            if bore_r > 0.05:
                Circle(bore_r, mode=Mode.SUBTRACT)
            if spokes > 0 and (root_r - rim_w) > (hub_r + 0.30):
                for s in range(spokes):
                    sa = s * (2.0 * math.pi / spokes)
                    half_ang = (math.pi / spokes) * 0.72
                    sp_pts = []
                    for k in range(6):
                        ang = sa - half_ang + (2 * half_ang) * (k / 5.0)
                        sp_pts.append(((root_r - rim_w) * math.cos(ang), (root_r - rim_w) * math.sin(ang)))
                    for k in range(6):
                        ang = sa + half_ang - (2 * half_ang) * (k / 5.0)
                        sp_pts.append((hub_r * math.cos(ang), hub_r * math.sin(ang)))
                    Polygon(*sp_pts, align=None, mode=Mode.SUBTRACT)
        extrude(amount=thickness)
    return gp.part

def make_screw_flush(x, y, z_top, name, head_r=0.82, head_h=0.40, slot_w=0.18, color=(0.76, 0.79, 0.84)):
    """Flush countersunk slotted screw sitting cleanly inside its bridge pocket."""
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top - head_h)):
            Circle(head_r)
        extrude(amount=head_h)
        with BuildSketch(Plane.XY.offset(z_top - 0.22)):
            Rectangle(head_r * 2.2, slot_w)
        extrude(amount=0.30, mode=Mode.SUBTRACT)
    p = sp.part.moved(Location((x, y, 0)))
    p.label = name
    p.color = Color(*color)
    return p

def make_jewel(x, y, z_top, name, outer_r=0.70, bore_r=0.22, h=0.34):
    with BuildPart() as jp:
        with BuildSketch(Plane.XY.offset(z_top - h)):
            Circle(outer_r)
            Circle(bore_r, mode=Mode.SUBTRACT)
        extrude(amount=h)
    j = jp.part.moved(Location((x, y, 0)))
    j.label = name
    j.color = Color(0.86, 0.08, 0.28)
    return j

solids = []

# 1. Outer Iconic Grey NH35A Movement Spacer Ring!
with BuildPart() as spc:
    with BuildSketch(Plane.XY):
        Circle(R_CASE)
        Circle(R_PLATE - 0.10, mode=Mode.SUBTRACT)
    extrude(amount=Z_BRIDGE_TOP + 0.15)
spacer = spc.part
spacer.label = "NH35A_Movement_Spacer_Ring"
spacer.color = Color(0.28, 0.30, 0.34)
solids.append(spacer)

# 2. MAINPLATE (Ø27.40 mm satin-silver baseplate with deep machined wells)
with BuildPart() as mp:
    with BuildSketch(Plane.XY):
        Circle(R_PLATE)
        Circle(0.85, mode=Mode.SUBTRACT)
    extrude(amount=H_MAIN)
    for (wx, wy, wr, d) in [(BX, BY, 4.95, 0.45), (RX, RY, 5.45, 0.50), (0.0, 0.0, 4.0, 0.32)]:
        with BuildSketch(Plane.XY.offset(H_MAIN - d)):
            with Locations((wx, wy)):
                Circle(wr)
        extrude(amount=d + 0.20, mode=Mode.SUBTRACT)
mainplate = mp.part
mainplate.label = "Mainplate"
mainplate.color = Color(0.70, 0.72, 0.75)
solids.append(mainplate)

# 3. INTERNAL GOING TRAIN (tucked neatly UNDERNEATH the sculpted full-coverage bridge!)
barrel = make_gear(5.20, 4.88, 1.10, n_teeth=78, bore_r=1.10).moved(Location((RX, RY, H_MAIN - 0.42)))
barrel.label = "Mainspring_Barrel_Approx"
barrel.color = Color(0.80, 0.54, 0.28)
solids.append(barrel)

center_w = make_gear(3.80, 3.55, 0.32, n_teeth=64, bore_r=0.70, spokes=5, rim_w=0.36, hub_r=1.0).moved(Location((0.0, 0.0, H_MAIN - 0.14)))
center_w.label = "Center_Wheel_Approx"
center_w.color = Color(0.90, 0.73, 0.30)
solids.append(center_w)

escape_w = make_gear(2.10, 1.74, 0.26, n_teeth=15, bore_r=0.36, spokes=3, rim_w=0.30, hub_r=0.58).moved(Location((-2.2, -3.4, H_MAIN - 0.12)))
escape_w.label = "Escape_Wheel_15T"
escape_w.color = Color(0.92, 0.76, 0.34)
solids.append(escape_w)

# 4. FULL-COVERAGE SCULPTED BARREL & TRAIN WHEEL BRIDGE PLATE (~85% coverage!)
# Boolean-cuts clean machined circular pockets around:
#   - Balance Wheel well (BX, BY)
#   - Exposed Ratchet Wheel pocket (RX, RY)
#   - Center rotor bearing hub (0, 0)
#   - Countersunk screw & jewel pockets!
with BuildPart() as btp:
    with BuildSketch(Plane.XY.offset(Z_BRIDGE_BOT)):
        Circle(R_PLATE - 0.68)
        # Cut open the Balance Wheel machined well (7–9 o'clock)!
        with Locations((BX, BY)):
            Circle(5.05, mode=Mode.SUBTRACT)
        # Cut crisp circular recess pocket for exposed Ratchet Wheel (1–3 o'clock)!
        with Locations((RX, RY)):
            Circle(5.18, mode=Mode.SUBTRACT)
        # Cut outer stepped bevel reliefs for authentic Seiko NH35 silhouette
        with Locations((R_PLATE - 0.6, -6.5)):
            Circle(3.8, mode=Mode.SUBTRACT)
        with Locations((-R_PLATE + 0.5, 6.2)):
            Circle(3.4, mode=Mode.SUBTRACT)
    extrude(amount=H_BRIDGE)

    # Countersunk screw pockets flush into the top of the sculpted bridge!
    screw_pts = [
        ( 7.6, -2.8, "Bridge_Screw_3h_Low"),
        ( 8.2,  1.2, "Bridge_Screw_3h_High"),
        (-1.2, -9.6, "Bridge_Screw_6h_Left"),
        ( 3.2, -8.8, "Bridge_Screw_6h_Right"),
        ( 0.8, 10.6, "Bridge_Screw_12h"),
    ]
    for (sx, sy, _) in screw_pts:
        with BuildSketch(Plane.XY.offset(Z_BRIDGE_TOP - 0.36)):
            with Locations((sx, sy)):
                Circle(1.06)
        extrude(amount=0.50, mode=Mode.SUBTRACT)

    # Recessed ruby jewel holes exposing the pivots of the hidden train underneath!
    jewel_pts = [
        ( 3.2, -4.6, "Train_Jewel_Lower"),
        ( 5.0, -2.2, "Train_Jewel_Mid"),
        (-1.4,  2.8, "Train_Jewel_Upper"),
    ]
    for (jx, jy, _) in jewel_pts:
        with BuildSketch(Plane.XY.offset(Z_BRIDGE_TOP - 0.30)):
            with Locations((jx, jy)):
                Circle(0.84)
        extrude(amount=0.45, mode=Mode.SUBTRACT)

full_bridge = btp.part
full_bridge.label = "Sculpted_Full_Bridge_Plate"
full_bridge.color = Color(0.79, 0.81, 0.84)
solids.append(full_bridge)

# Seat every bridge screw FLUSH inside its countersunk pocket!
for (sx, sy, nm) in screw_pts:
    solids.append(make_screw_flush(sx, sy, Z_BRIDGE_TOP - 0.02, nm))

# Seat every ruby jewel cleanly inside its recessed bridge hole!
for (jx, jy, nm) in jewel_pts:
    solids.append(make_jewel(jx, jy, Z_BRIDGE_TOP - 0.02, nm))

# 5. EXPOSED RATCHET WHEEL (1–3 o'clock, sitting cleanly INSIDE its machined circular recess!)
ratchet = make_gear(4.82, 4.44, 0.56, n_teeth=58, bore_r=0.92).moved(Location((RX, RY, Z_BRIDGE_TOP - 0.72)))
ratchet.label = "Ratchet_Wheel_Approx"
ratchet.color = Color(0.85, 0.87, 0.90)
solids.append(ratchet)
solids.append(make_screw_flush(RX, RY, Z_BRIDGE_TOP - 0.06, "Ratchet_Center_Screw", head_r=1.18, head_h=0.46))

# Ratchet Click Pawl & screw on outer rim of recess
with BuildPart() as clk:
    with BuildSketch(Plane.XY.offset(Z_BRIDGE_TOP - 0.32)):
        with Locations((RX + 4.3, RY - 3.0)):
            SlotOverall(3.0, 1.05, rotation=38)
    extrude(amount=0.30)
click = clk.part
click.label = "Click_Pawl"
click.color = Color(0.88, 0.90, 0.93)
solids.append(click)

# 6. BALANCE WHEEL, HAIRSPRING, SCULPTED BALANCE COCK & DIASHOCK (inside 7–9h machined well!)
with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_MAIN - 0.08)):
        with Locations((BX, BY)):
            Circle(4.45)
            Circle(3.82, mode=Mode.SUBTRACT)
            for s in range(3):
                Rectangle(7.8, 0.38, rotation=s * 120.0 + 18.0)
    extrude(amount=0.42)
bal_wheel = bw.part
bal_wheel.label = "Balance_Wheel"
bal_wheel.color = Color(0.95, 0.74, 0.22)
solids.append(bal_wheel)

with BuildPart() as hs:
    with BuildSketch(Plane.XY.offset(H_MAIN + 0.34)):
        with Locations((BX, BY)):
            for r in [1.10, 1.48, 1.86, 2.24]:
                Circle(r + 0.06)
                Circle(r, mode=Mode.SUBTRACT)
    extrude(amount=0.14)
hairspring = hs.part
hairspring.label = "Hairspring"
hairspring.color = Color(0.08, 0.24, 0.85)
solids.append(hairspring)

# Broad sweeping Sculpted Balance Cock arching cleanly from 11h down to the balance center!
with BuildPart() as bc:
    with BuildSketch(Plane.XY.offset(Z_BRIDGE_BOT + 0.28)):
        with Locations((BX + 0.8, BY + 4.1)):
            SlotOverall(9.6, 3.85, rotation=72)
        with Locations((BX, BY)):
            Circle(1.95)
    extrude(amount=0.84)
    # Countersunk screw hole at anchor end
    with BuildSketch(Plane.XY.offset(Z_BRIDGE_TOP - 0.34)):
        with Locations((BX + 1.8, BY + 7.2)):
            Circle(1.02)
    extrude(amount=0.50, mode=Mode.SUBTRACT)
bal_cock = bc.part
bal_cock.label = "Balance_Cock_Sculpted"
bal_cock.color = Color(0.81, 0.83, 0.87)
solids.append(bal_cock)

solids.append(make_jewel(BX, BY, Z_BRIDGE_TOP + 0.04, "Diashock_Jewel", outer_r=0.88, bore_r=0.24, h=0.40))
solids.append(make_screw_flush(BX + 1.8, BY + 7.2, Z_BRIDGE_TOP - 0.02, "Balance_Cock_Screw", head_r=0.82))

# 7. CENTRAL BALL-BEARING HUB (iconic raised ring seated right in center of the NH35A!)
with BuildPart() as hub:
    with BuildSketch(Plane.XY.offset(Z_BRIDGE_TOP - 0.05)):
        Circle(3.35)
        Circle(1.18, mode=Mode.SUBTRACT)
    extrude(amount=0.68)
    with BuildSketch(Plane.XY.offset(Z_BRIDGE_TOP + 0.42)):
        Circle(2.45)
        Circle(1.18, mode=Mode.SUBTRACT)
    extrude(amount=0.35, mode=Mode.SUBTRACT)
bearing_hub = hub.part
bearing_hub.label = "Rotor_Ball_Bearing_Hub"
bearing_hub.color = Color(0.83, 0.85, 0.88)
solids.append(bearing_hub)

# 8. Winding Stem & Fluted Crown protruding cleanly at 3 o'clock (+X)
with BuildPart() as st:
    with BuildSketch(Plane.YZ.offset(R_PLATE - 2.6)):
        Circle(0.55)
    extrude(amount=5.4)
    with BuildSketch(Plane.YZ.offset(R_CASE + 1.8)):
        Circle(2.35)
    extrude(amount=2.4)
stem = st.part
stem.label = "Winding_Stem_Crown"
stem.color = Color(0.86, 0.88, 0.92)
solids.append(stem)

part = Compound(children=solids)
export_step(part, r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\cad\tmi_nh35a_v2.step")
print(f"Exported NH35A v2 FULL-COVERAGE sculpted CAD with {len(solids)} solids.")

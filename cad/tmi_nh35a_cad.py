import math
from build123d import *

# Parametric TMI NH35A / 4R36 Family Base v3 — ZERO Z-FIGHTING, HIGH-CONTRAST SCULPTED PLATES!
# Fixes verified from Cycles inspection of shipped tmi-nh35a.usdz (verify_shipped_nh35a_usdz.png):
#   1. Balance Cock elevated strictly ABOVE full_bridge (Z_COCK_BOT = Z_BRIDGE_TOP + 0.08) -> ZERO black coplanar Z-fighting!
#   2. Ratchet Wheel raised cleanly ABOVE hidden barrel & flush with bridge top + proud slotted center screw.
#   3. Dark oxidized screw-slot inlays & dark bearing race groove so screws and central hub read unmistakably.
#   4. 18-flute knurled winding crown at 3 o'clock instead of a smooth cylinder.
#   5. Distinct satin rhodium vs darker mainplate vs rich carmine-ruby jewels vs matte charcoal spacer ring.
#
# Tooth count honesty note:
#   - Escape wheel = 15T (standard 3 Hz lever escapement fact).
#   - Other gear tooth counts are VISUAL APPROXIMATIONS (TMI/Seiko does not publish full tooth tables).

R_CASE = 14.60   # Outer matte dark-grey movement spacer ring OD
R_PLATE = 13.70  # Ø27.40 mm NH35A movement OD
H_MAIN = 1.65    # Mainplate thickness
Z_BRIDGE_BOT = H_MAIN + 0.16   # 1.81
H_BRIDGE = 1.00                # Sculpted interlocking bridge plate
Z_BRIDGE_TOP = Z_BRIDGE_BOT + H_BRIDGE  # 2.81
Z_COCK_BOT = Z_BRIDGE_TOP + 0.08        # 2.89 (strictly ABOVE bridge -> zero Z-fighting!)
H_COCK = 0.42
Z_COCK_TOP = Z_COCK_BOT + H_COCK        # 3.31

# Key layout coordinates (rear view, crown at 3 o'clock / +X):
BX, BY = -6.10, -1.60   # Balance wheel center (7–9 o'clock)
RX, RY =  4.40,  4.80   # Ratchet wheel & barrel center (1–3 o'clock)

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

def make_screw_with_slot(x, y, z_top, name, head_r=0.84, head_h=0.40, slot_w=0.22, slot_rot=0.0):
    """Slotted screw with separate dark-oxidized slot inlay so the slot reads crisply in any light."""
    parts = []
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top - head_h)):
            Circle(head_r)
        extrude(amount=head_h)
        with BuildSketch(Plane.XY.offset(z_top - 0.16)):
            Rectangle(head_r * 2.15, slot_w, rotation=slot_rot)
        extrude(amount=0.24, mode=Mode.SUBTRACT)
    head = sp.part.moved(Location((x, y, 0)))
    head.label = name
    head.color = Color(0.68, 0.71, 0.76)
    parts.append(head)

    with BuildPart() as sl:
        with BuildSketch(Plane.XY.offset(z_top - 0.14)):
            Rectangle(head_r * 1.92, slot_w * 0.88, rotation=slot_rot)
        extrude(amount=0.14)
    inlay = sl.part.moved(Location((x, y, 0)))
    inlay.label = f"{name}_Slot_Dark"
    inlay.color = Color(0.08, 0.09, 0.11)
    parts.append(inlay)
    return parts

def make_jewel_chaton(x, y, z_top, name, outer_r=0.72, bore_r=0.22, h=0.34):
    """Synthetic ruby jewel inside a crisp dark metallic/brass chaton bezel ring."""
    parts = []
    with BuildPart() as ring:
        with BuildSketch(Plane.XY.offset(z_top - h)):
            Circle(outer_r + 0.18)
            Circle(outer_r - 0.02, mode=Mode.SUBTRACT)
        extrude(amount=h + 0.03)
    ch = ring.part.moved(Location((x, y, 0)))
    ch.label = f"{name}_Chaton"
    ch.color = Color(0.46, 0.48, 0.52)
    parts.append(ch)

    with BuildPart() as jp:
        with BuildSketch(Plane.XY.offset(z_top - h + 0.02)):
            Circle(outer_r)
            Circle(bore_r, mode=Mode.SUBTRACT)
        extrude(amount=h - 0.02)
    j = jp.part.moved(Location((x, y, 0)))
    j.label = name
    j.color = Color(0.76, 0.04, 0.22)
    parts.append(j)
    return parts

solids = []

# 1. Outer Iconic Dark-Grey NH35A Movement Spacer Ring
with BuildPart() as spc:
    with BuildSketch(Plane.XY):
        Circle(R_CASE)
        Circle(R_PLATE - 0.08, mode=Mode.SUBTRACT)
    extrude(amount=Z_BRIDGE_TOP + 0.22)
spacer = spc.part
spacer.label = "NH35A_Movement_Spacer_Ring"
spacer.color = Color(0.20, 0.22, 0.25)
solids.append(spacer)

# 2. MAINPLATE (Ø27.40 mm darker satin-nickel baseplate)
with BuildPart() as mp:
    with BuildSketch(Plane.XY):
        Circle(R_PLATE)
        Circle(0.85, mode=Mode.SUBTRACT)
    extrude(amount=H_MAIN)
    for (wx, wy, wr, d) in [(BX, BY, 4.95, 0.45), (RX, RY, 5.45, 0.50), (0.0, 0.0, 3.8, 0.30)]:
        with BuildSketch(Plane.XY.offset(H_MAIN - d)):
            with Locations((wx, wy)):
                Circle(wr)
        extrude(amount=d + 0.20, mode=Mode.SUBTRACT)
mainplate = mp.part
mainplate.label = "Mainplate"
mainplate.color = Color(0.52, 0.54, 0.58)
solids.append(mainplate)

# 3. INTERNAL GOING TRAIN (tucked cleanly under the sculpted bridge)
barrel = make_gear(5.15, 4.82, 0.96, n_teeth=78, bore_r=1.10).moved(Location((RX, RY, H_MAIN - 0.40)))
barrel.label = "Mainspring_Barrel_Approx"
barrel.color = Color(0.76, 0.50, 0.22)
solids.append(barrel)

center_w = make_gear(3.80, 3.55, 0.30, n_teeth=64, bore_r=0.70, spokes=5, rim_w=0.36, hub_r=1.0).moved(Location((0.0, 0.0, H_MAIN - 0.14)))
center_w.label = "Center_Wheel_Approx"
center_w.color = Color(0.86, 0.68, 0.22)
solids.append(center_w)

escape_w = make_gear(2.10, 1.74, 0.26, n_teeth=15, bore_r=0.36, spokes=3, rim_w=0.30, hub_r=0.58).moved(Location((-2.2, -3.4, H_MAIN - 0.12)))
escape_w.label = "Escape_Wheel_15T"
escape_w.color = Color(0.90, 0.72, 0.26)
solids.append(escape_w)

# 4. FULL-COVERAGE SCULPTED BARREL & TRAIN WHEEL BRIDGE PLATE (~85% coverage)
with BuildPart() as btp:
    with BuildSketch(Plane.XY.offset(Z_BRIDGE_BOT)):
        Circle(R_PLATE - 0.68)
        # Balance wheel machined well (7–9 o'clock)
        with Locations((BX, BY)):
            Circle(5.05, mode=Mode.SUBTRACT)
        # Exposed Ratchet Wheel machined circular pocket (1–3 o'clock)
        with Locations((RX, RY)):
            Circle(5.22, mode=Mode.SUBTRACT)
        # Outer stepped bezel reliefs matching Seiko NH35 silhouette
        with Locations((R_PLATE - 0.5, -6.5)):
            Circle(3.8, mode=Mode.SUBTRACT)
        with Locations((-R_PLATE + 0.4, 6.2)):
            Circle(3.5, mode=Mode.SUBTRACT)
    extrude(amount=H_BRIDGE)

    screw_pts = [
        ( 7.8, -2.5, 25.0, "Bridge_Screw_3h_Low"),
        ( 8.2,  1.4, -35.0, "Bridge_Screw_3h_High"),
        (-1.2, -9.6, 55.0, "Bridge_Screw_6h_Left"),
        ( 3.2, -8.8, -15.0, "Bridge_Screw_6h_Right"),
        ( 0.8, 10.6, 12.0, "Bridge_Screw_12h"),
    ]
    for (sx, sy, _, _) in screw_pts:
        with BuildSketch(Plane.XY.offset(Z_BRIDGE_TOP - 0.34)):
            with Locations((sx, sy)):
                Circle(1.06)
        extrude(amount=0.45, mode=Mode.SUBTRACT)

    jewel_pts = [
        ( 3.2, -4.6, "Train_Jewel_Lower"),
        ( 5.0, -2.2, "Train_Jewel_Mid"),
        (-1.4,  2.8, "Train_Jewel_Upper"),
    ]
    for (jx, jy, _) in jewel_pts:
        with BuildSketch(Plane.XY.offset(Z_BRIDGE_TOP - 0.28)):
            with Locations((jx, jy)):
                Circle(0.92)
        extrude(amount=0.40, mode=Mode.SUBTRACT)

full_bridge = btp.part
full_bridge.label = "Sculpted_Full_Bridge_Plate"
full_bridge.color = Color(0.71, 0.73, 0.77)
solids.append(full_bridge)

# Seat every bridge screw proudly (+0.04 mm above pocket floor) with dark slot inlay
for (sx, sy, rot, nm) in screw_pts:
    solids.extend(make_screw_with_slot(sx, sy, Z_BRIDGE_TOP + 0.03, nm, slot_rot=rot))

# Seat every ruby jewel + metallic chaton ring
for (jx, jy, nm) in jewel_pts:
    solids.extend(make_jewel_chaton(jx, jy, Z_BRIDGE_TOP + 0.02, nm))

# 5. EXPOSED RATCHET WHEEL (1–3 o'clock — proudly visible steel toothed wheel + dark-slotted center screw!)
ratchet = make_gear(4.92, 4.46, 0.62, n_teeth=58, bore_r=0.95).moved(Location((RX, RY, Z_BRIDGE_TOP - 0.56)))
ratchet.label = "Ratchet_Wheel_Approx"
ratchet.color = Color(0.76, 0.78, 0.82)
solids.append(ratchet)

# Dark shadow ring groove on the ratchet face for authentic concentric turned finish
with BuildPart() as rg:
    with BuildSketch(Plane.XY.offset(Z_BRIDGE_TOP + 0.04)):
        with Locations((RX, RY)):
            Circle(3.35)
            Circle(3.15, mode=Mode.SUBTRACT)
    extrude(amount=0.05)
ratchet_ring = rg.part
ratchet_ring.label = "Ratchet_Recess_Groove"
ratchet_ring.color = Color(0.24, 0.26, 0.30)
solids.append(ratchet_ring)

solids.extend(make_screw_with_slot(RX, RY, Z_BRIDGE_TOP + 0.14, "Ratchet_Center_Screw", head_r=1.32, head_h=0.44, slot_w=0.28, slot_rot=35.0))

# Click pawl hugging the outer ratchet rim
with BuildPart() as clk:
    with BuildSketch(Plane.XY.offset(Z_BRIDGE_TOP - 0.12)):
        with Locations((RX + 4.35, RY - 2.95)):
            SlotOverall(3.0, 1.05, rotation=38)
    extrude(amount=0.26)
click = clk.part
click.label = "Click_Pawl"
click.color = Color(0.80, 0.82, 0.86)
solids.append(click)

# 6. BALANCE WHEEL, HAIRSPRING, ELEVATED SCULPTED BALANCE COCK & DIASHOCK
with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_MAIN - 0.06)):
        with Locations((BX, BY)):
            Circle(4.45)
            Circle(3.82, mode=Mode.SUBTRACT)
            for s in range(3):
                Rectangle(7.8, 0.38, rotation=s * 120.0 + 18.0)
    extrude(amount=0.44)
bal_wheel = bw.part
bal_wheel.label = "Balance_Wheel"
bal_wheel.color = Color(0.88, 0.67, 0.18)
solids.append(bal_wheel)

with BuildPart() as hs:
    with BuildSketch(Plane.XY.offset(H_MAIN + 0.38)):
        with Locations((BX, BY)):
            for r in [1.10, 1.48, 1.86, 2.24]:
                Circle(r + 0.06)
                Circle(r, mode=Mode.SUBTRACT)
    extrude(amount=0.14)
hairspring = hs.part
hairspring.label = "Hairspring"
hairspring.color = Color(0.06, 0.20, 0.78)
solids.append(hairspring)

# Elevated Balance Cock (Z_COCK_BOT = 2.89 > Z_BRIDGE_TOP = 2.81 -> ZERO black Z-fighting!)
with BuildPart() as bc:
    with BuildSketch(Plane.XY.offset(Z_COCK_BOT)):
        with Locations((BX + 0.8, BY + 4.1)):
            SlotOverall(9.6, 3.85, rotation=72)
        with Locations((BX, BY)):
            Circle(1.98)
    extrude(amount=H_COCK)
    with BuildSketch(Plane.XY.offset(Z_COCK_TOP - 0.26)):
        with Locations((BX + 1.8, BY + 7.2)):
            Circle(1.02)
    extrude(amount=0.35, mode=Mode.SUBTRACT)
bal_cock = bc.part
bal_cock.label = "Balance_Cock_Sculpted"
bal_cock.color = Color(0.75, 0.77, 0.81)
solids.append(bal_cock)

# Regulator / Etachron index arms on balance cock
with BuildPart() as reg:
    with BuildSketch(Plane.XY.offset(Z_COCK_TOP)):
        with Locations((BX - 1.5, BY - 1.5)):
            SlotOverall(3.4, 0.65, rotation=45)
        with Locations((BX + 0.4, BY - 2.3)):
            SlotOverall(2.9, 0.58, rotation=100)
    extrude(amount=0.14)
reg_arms = reg.part
reg_arms.label = "Balance_Regulator_Arms"
reg_arms.color = Color(0.62, 0.65, 0.70)
solids.append(reg_arms)

solids.extend(make_jewel_chaton(BX, BY, Z_COCK_TOP + 0.14, "Diashock_Jewel", outer_r=0.90, bore_r=0.26, h=0.34))
solids.extend(make_screw_with_slot(BX + 1.8, BY + 7.2, Z_COCK_TOP + 0.04, "Balance_Cock_Screw", head_r=0.84, slot_rot=-25.0))

# 7. CENTRAL ROTOR BALL-BEARING HUB (raised iconic concentric bearing with dark race groove!)
with BuildPart() as hub:
    with BuildSketch(Plane.XY.offset(Z_BRIDGE_TOP + 0.02)):
        Circle(3.40)
        Circle(1.18, mode=Mode.SUBTRACT)
    extrude(amount=0.68)
    with BuildSketch(Plane.XY.offset(Z_BRIDGE_TOP + 0.48)):
        Circle(2.45)
        Circle(1.18, mode=Mode.SUBTRACT)
    extrude(amount=0.30, mode=Mode.SUBTRACT)
bearing_hub = hub.part
bearing_hub.label = "Rotor_Ball_Bearing_Hub"
bearing_hub.color = Color(0.74, 0.76, 0.80)
solids.append(bearing_hub)

with BuildPart() as race:
    with BuildSketch(Plane.XY.offset(Z_BRIDGE_TOP + 0.48)):
        Circle(2.40)
        Circle(1.80, mode=Mode.SUBTRACT)
    extrude(amount=0.16)
bearing_race = race.part
bearing_race.label = "Bearing_Race_Dark"
bearing_race.color = Color(0.14, 0.16, 0.19)
solids.append(bearing_race)

# 8. WINDING STEM & REAL 18-FLUTE KNURLED CROWN at 3 o'clock (+X)
with BuildPart() as st:
    with BuildSketch(Plane.YZ.offset(R_PLATE - 2.6)):
        Circle(0.55)
    extrude(amount=5.6)
stem = st.part
stem.label = "Winding_Stem"
stem.color = Color(0.72, 0.75, 0.80)
solids.append(stem)

crown_gear = make_gear(2.55, 2.28, 2.50, n_teeth=18, bore_r=0.40)
crown = crown_gear.moved(Location((R_CASE + 1.85, 0, 0), (0, 90, 0)))
crown.label = "Winding_Crown_Fluted"
crown.color = Color(0.78, 0.80, 0.84)
solids.append(crown)

part = Compound(children=solids)
export_step(part, r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\cad\tmi_nh35a_v3.step")
print(f"Exported NH35A v3 HIGH-CONTRAST sculpted CAD with {len(solids)} solids.")

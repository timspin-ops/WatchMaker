import math
from build123d import *

# Parametric ETA / Unitas 6497-1 (Lépine: 36.60 mm OD x 4.50 mm H)
# 100% original parametric B-Rep CAD geometry — zero copyrighted files!
R_PLATE = 18.30
H_PLATE = 1.65

def make_gear(outer_r, root_r, thickness, n_teeth, bore_r=0.9, spokes=0, rim_w=1.2, hub_r=1.8):
    pts = []
    step = 2.0 * math.pi / n_teeth
    for i in range(n_teeth):
        a0 = i * step
        a1 = a0 + step * 0.18
        a2 = a0 + step * 0.32
        a3 = a0 + step * 0.56
        a4 = a0 + step * 0.70
        pts.append((root_r * math.cos(a0), root_r * math.sin(a0)))
        pts.append((root_r * math.cos(a1), root_r * math.sin(a1)))
        pts.append((outer_r * math.cos(a2), outer_r * math.sin(a2)))
        pts.append((outer_r * math.cos(a3), outer_r * math.sin(a3)))
        pts.append((root_r * math.cos(a4), root_r * math.sin(a4)))
    with BuildPart() as gp:
        with BuildSketch(Plane.XY):
            Polygon(*pts, align=None)
            if bore_r > 0.05:
                Circle(bore_r, mode=Mode.SUBTRACT)
            if spokes > 0 and (root_r - rim_w) > (hub_r + 0.6):
                inner_sp = hub_r
                outer_sp = root_r - rim_w
                for s in range(spokes):
                    sa = s * (2.0 * math.pi / spokes)
                    half_ang = (math.pi / spokes) * 0.66
                    sp_pts = []
                    for k in range(6):
                        ang = sa - half_ang + (2 * half_ang) * (k / 5.0)
                        sp_pts.append((outer_sp * math.cos(ang), outer_sp * math.sin(ang)))
                    for k in range(6):
                        ang = sa + half_ang - (2 * half_ang) * (k / 5.0)
                        sp_pts.append((inner_sp * math.cos(ang), inner_sp * math.sin(ang)))
                    Polygon(*sp_pts, align=None, mode=Mode.SUBTRACT)
        extrude(amount=thickness)
    return gp.part

def make_screw(x, y, z_top, head_r=1.05, head_h=0.55, slot_w=0.28, color=(0.14, 0.28, 0.68)):
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top - head_h)):
            Circle(head_r)
        extrude(amount=head_h)
        with BuildSketch(Plane.XY.offset(z_top - 0.30)):
            Rectangle(head_r * 2.2, slot_w)
        extrude(amount=0.35, mode=Mode.SUBTRACT)
    p = sp.part.moved(Location((x, y, 0)))
    p.color = Color(*color)
    return p

def make_jewel(x, y, z, outer_r=0.95, bore_r=0.28, h=0.42):
    with BuildPart() as jp:
        with BuildSketch(Plane.XY.offset(z)):
            Circle(outer_r)
            Circle(bore_r, mode=Mode.SUBTRACT)
        extrude(amount=h)
    j = jp.part.moved(Location((x, y, 0)))
    j.color = Color(0.84, 0.12, 0.30)
    return j

def make_chaton(x, y, z, outer_r=1.32, inner_r=0.95, h=0.44):
    with BuildPart() as cp:
        with BuildSketch(Plane.XY.offset(z)):
            Circle(outer_r)
            Circle(inner_r, mode=Mode.SUBTRACT)
        extrude(amount=h)
    c = cp.part.moved(Location((x, y, 0)))
    c.color = Color(0.86, 0.70, 0.32)
    return c

solids = []

# 1. MAINPLATE (Ø36.60 mm with machined recesses & center bore)
with BuildPart() as mp:
    with BuildSketch(Plane.XY):
        Circle(R_PLATE)
        Circle(1.05, mode=Mode.SUBTRACT) # center cannon pinion bore
    extrude(amount=H_PLATE)
    # Recessed barrel pocket
    with BuildSketch(Plane.XY.offset(H_PLATE - 0.45)):
        with Locations((0.0, 9.2)):
            Circle(8.4)
    extrude(amount=0.60, mode=Mode.SUBTRACT)
    # Recessed train wheel wells
    for (wx, wy, wr) in [(0.0, 0.0, 5.2), (-4.2, -5.8, 3.8), (-9.2, 0.0, 4.4), (5.8, -5.2, 3.6)]:
        with BuildSketch(Plane.XY.offset(H_PLATE - 0.32)):
            with Locations((wx, wy)):
                Circle(wr)
        extrude(amount=0.45, mode=Mode.SUBTRACT)
mainplate = mp.part
mainplate.label = "Mainplate"
mainplate.color = Color(0.76, 0.74, 0.68)
solids.append(mainplate)

# 2. MAINSPRING BARREL (at 12 o'clock / Y=+9.2)
barrel = make_gear(7.9, 7.25, 1.30, n_teeth=48, bore_r=1.6, spokes=0).moved(Location((0.0, 9.2, H_PLATE - 0.40)))
barrel.label = "Mainspring_Barrel"
barrel.color = Color(0.82, 0.56, 0.30)
solids.append(barrel)

# 3. GOING TRAIN WHEELS (Center, Third, Fourth @ 9h small seconds, Escape)
center_w = make_gear(4.9, 4.4, 0.45, n_teeth=32, bore_r=0.95, spokes=5, rim_w=0.65, hub_r=1.45).moved(Location((0.0, 0.0, H_PLATE - 0.12)))
center_w.label = "Center_Wheel"
center_w.color = Color(0.88, 0.72, 0.32)
solids.append(center_w)

third_w = make_gear(3.4, 3.0, 0.38, n_teeth=24, bore_r=0.65, spokes=5, rim_w=0.50, hub_r=1.05).moved(Location((-4.2, -5.8, H_PLATE - 0.10)))
third_w.label = "Third_Wheel"
third_w.color = Color(0.88, 0.72, 0.32)
solids.append(third_w)

fourth_w = make_gear(3.9, 3.45, 0.40, n_teeth=26, bore_r=0.70, spokes=5, rim_w=0.55, hub_r=1.15).moved(Location((-9.2, 0.0, H_PLATE - 0.08)))
fourth_w.label = "Fourth_Wheel_9h"
fourth_w.color = Color(0.84, 0.62, 0.34)
solids.append(fourth_w)

escape_w = make_gear(2.9, 2.35, 0.32, n_teeth=15, bore_r=0.50, spokes=3, rim_w=0.45, hub_r=0.85).moved(Location((5.8, -5.2, H_PLATE - 0.08)))
escape_w.label = "Escape_Wheel"
escape_w.color = Color(0.90, 0.75, 0.38)
solids.append(escape_w)

# 4. BARREL BRIDGE (sculpted upper plate holding mainspring barrel, ratchet & crown wheels)
Z_BR = H_PLATE + 0.90
with BuildPart() as bb:
    with BuildSketch(Plane.XY.offset(Z_BR)):
        with Locations((0.0, 9.2)):
            Circle(11.6)
        # Keep lower half cleanly open for train & balance bridges
        with Locations((0.0, -7.5)):
            Rectangle(38.0, 22.0, mode=Mode.SUBTRACT)
        with Locations((0.0, 9.2)):
            Circle(1.4, mode=Mode.SUBTRACT) # barrel arbor bore
    extrude(amount=0.85)
    # Trim outside movement radius cleanly
    with BuildSketch(Plane.XY.offset(Z_BR - 0.2)):
        Circle(R_PLATE + 6.0)
        Circle(R_PLATE - 0.15, mode=Mode.SUBTRACT)
    extrude(amount=1.4, mode=Mode.SUBTRACT)
barrel_br = bb.part
barrel_br.label = "Barrel_Bridge"
barrel_br.color = Color(0.80, 0.82, 0.85)
solids.append(barrel_br)

# 5. RATCHET WHEEL & CROWN WHEEL (exposed steel winding wheels!)
Z_WIND = Z_BR + 0.86
ratchet = make_gear(6.6, 5.85, 0.52, n_teeth=34, bore_r=1.05, spokes=0).moved(Location((0.0, 9.2, Z_WIND)))
ratchet.label = "Ratchet_Wheel"
ratchet.color = Color(0.86, 0.88, 0.92)
solids.append(ratchet)

crown_w = make_gear(4.2, 3.65, 0.50, n_teeth=24, bore_r=1.15, spokes=0).moved(Location((9.4, 5.4, Z_WIND)))
crown_w.label = "Crown_Wheel"
crown_w.color = Color(0.84, 0.86, 0.90)
solids.append(crown_w)

# Click pawl
with BuildPart() as clk:
    with BuildSketch(Plane.XY.offset(Z_WIND)):
        with Locations((-7.8, 7.6)):
            Rectangle(3.2, 1.4, rotation=-32)
    extrude(amount=0.45)
click_p = clk.part
click_p.label = "Click_Pawl"
click_p.color = Color(0.88, 0.90, 0.94)
solids.append(click_p)

# 6. TRAIN WHEEL BRIDGE (sweeping bridge across center, 3rd, 4th, escape)
with BuildPart() as tb:
    with BuildSketch(Plane.XY.offset(Z_BR)):
        Polygon(
            (-13.8, -1.8), (-11.2, 2.2), (-2.5, 2.2),
            (3.0, 0.5), (4.2, -3.5), (-3.8, -9.8), (-10.8, -5.8),
            align=None
        )
    extrude(amount=0.80)
train_br = tb.part
train_br.label = "Train_Wheel_Bridge"
train_br.color = Color(0.78, 0.80, 0.84)
solids.append(train_br)

# 7. BALANCE WHEEL, HAIRSPRING & BALANCE COCK (at 4–5 o'clock!)
BX, BY = 9.0, -7.8
with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.15)):
        with Locations((BX, BY)):
            Circle(5.6)
            Circle(4.8, mode=Mode.SUBTRACT)
            for s in range(3):
                with Locations((0, 0)):
                    Rectangle(10.0, 0.65, rotation=s * 60.0)
    extrude(amount=0.42)
balance_w = bw.part
balance_w.label = "Balance_Wheel"
balance_w.color = Color(0.90, 0.72, 0.28)
solids.append(balance_w)

# Spiral hairspring (3 concentric blued coils)
for k in range(3):
    rr = 1.6 + k * 0.78
    with BuildPart() as hs:
        with BuildSketch(Plane.XY.offset(H_PLATE + 0.68)):
            with Locations((BX, BY)):
                Circle(rr + 0.14)
                Circle(rr, mode=Mode.SUBTRACT)
        extrude(amount=0.22)
    coil = hs.part
    coil.label = f"Hairspring_Coil_{k+1}"
    coil.color = Color(0.14, 0.30, 0.74)
    solids.append(coil)

# Balance Cock
with BuildPart() as bc:
    with BuildSketch(Plane.XY.offset(Z_BR + 0.15)):
        with Locations((BX, BY)):
            Circle(2.6)
        with Locations((BX + 4.4, BY - 3.6)):
            Rectangle(6.8, 3.6, rotation=-38)
    extrude(amount=0.72)
bal_cock = bc.part
bal_cock.label = "Balance_Cock"
bal_cock.color = Color(0.82, 0.84, 0.88)
solids.append(bal_cock)

# 8. RUBY JEWELS IN GOLD CHATONS
for (jx, jy, jz) in [
    (0.0, 0.0, Z_BR + 0.62),
    (-4.2, -5.8, Z_BR + 0.62),
    (-9.2, 0.0, Z_BR + 0.62),
    (5.8, -5.2, Z_BR + 0.58),
    (BX, BY, Z_BR + 0.72),
]:
    solids.append(make_chaton(jx, jy, jz))
    solids.append(make_jewel(jx, jy, jz + 0.02))

# 9. SLOTTED HEAT-BLUED SCREWS (exact 6497-1 layout!)
solids.append(make_screw(0.0, 9.2, Z_WIND + 0.58, head_r=1.35, color=(0.14, 0.28, 0.68))) # Ratchet RH
solids.append(make_screw(9.4, 5.4, Z_WIND + 0.56, head_r=1.25, color=(0.14, 0.28, 0.68))) # Crown LH
solids.append(make_screw(-7.8, 7.6, Z_WIND + 0.48, head_r=0.95, color=(0.14, 0.28, 0.68))) # Click
for (sx, sy) in [(-10.5, 11.2), (10.5, 11.2), (0.0, 16.0)]: # 3x Barrel Bridge #5105
    solids.append(make_screw(sx, sy, Z_BR + 0.88, head_r=1.05))
for (sx, sy) in [(-12.2, -2.0), (-3.0, -8.2)]: # 2x Train Bridge #5110
    solids.append(make_screw(sx, sy, Z_BR + 0.84, head_r=0.95))
solids.append(make_screw(BX + 5.8, BY - 4.8, Z_BR + 0.90, head_r=1.02)) # Balance Cock #5121

result = Compound(children=solids)
result.label = "ETA_6497_1_Parametric_CAD"

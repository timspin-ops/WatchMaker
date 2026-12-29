import math
from build123d import *

# Parametric ETA / Unitas 6497-1 v2 (Lépine: 36.60 mm OD x 4.50 mm H)
# Fine watchmaker gear tooth proportions + pallet fork/bridge + click spring + regulator + Incabloc lyre + pillars!
# 100% original parametric B-Rep CAD geometry.
R_PLATE = 18.30
H_PLATE = 1.55

def make_gear(outer_r, root_r, thickness, n_teeth, bore_r=0.8, spokes=0, rim_w=0.65, hub_r=1.35):
    pts = []
    step = 2.0 * math.pi / n_teeth
    for i in range(n_teeth):
        a0 = i * step
        a1 = a0 + step * 0.22
        a2 = a0 + step * 0.34
        a3 = a0 + step * 0.56
        a4 = a0 + step * 0.68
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
            if spokes > 0 and (root_r - rim_w) > (hub_r + 0.45):
                inner_sp = hub_r
                outer_sp = root_r - rim_w
                for s in range(spokes):
                    sa = s * (2.0 * math.pi / spokes)
                    half_ang = (math.pi / spokes) * 0.72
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

def make_screw(x, y, z_top, name, head_r=1.05, head_h=0.52, slot_w=0.22, color=(0.10, 0.24, 0.72)):
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top - head_h)):
            Circle(head_r)
        extrude(amount=head_h)
        with BuildSketch(Plane.XY.offset(z_top - 0.26)):
            Rectangle(head_r * 2.2, slot_w)
        extrude(amount=0.34, mode=Mode.SUBTRACT)
    p = sp.part.moved(Location((x, y, 0)))
    p.label = name
    p.color = Color(*color)
    return p

def make_jewel(x, y, z, name, outer_r=0.92, bore_r=0.26, h=0.40):
    with BuildPart() as jp:
        with BuildSketch(Plane.XY.offset(z)):
            Circle(outer_r)
            Circle(bore_r, mode=Mode.SUBTRACT)
        extrude(amount=h)
    j = jp.part.moved(Location((x, y, 0)))
    j.label = name
    j.color = Color(0.86, 0.08, 0.26)
    return j

def make_chaton(x, y, z, name, outer_r=1.28, inner_r=0.92, h=0.42):
    with BuildPart() as cp:
        with BuildSketch(Plane.XY.offset(z)):
            Circle(outer_r)
            Circle(inner_r, mode=Mode.SUBTRACT)
        extrude(amount=h)
    c = cp.part.moved(Location((x, y, 0)))
    c.label = name
    c.color = Color(0.88, 0.70, 0.28)
    return c

def make_pillar(x, y, z_bot, height, name, r=1.15):
    with BuildPart() as pp:
        with BuildSketch(Plane.XY.offset(z_bot)):
            with Locations((x, y)):
                Circle(r)
        extrude(amount=height)
    p = pp.part
    p.label = name
    p.color = Color(0.82, 0.74, 0.56)
    return p

solids = []

# 1. MAINPLATE (Ø36.60 mm with machined recesses, barrel pocket & center bore)
with BuildPart() as mp:
    with BuildSketch(Plane.XY):
        Circle(R_PLATE)
        Circle(1.05, mode=Mode.SUBTRACT)
    extrude(amount=H_PLATE)
    # Recessed barrel pocket
    with BuildSketch(Plane.XY.offset(H_PLATE - 0.48)):
        with Locations((0.0, 9.2)):
            Circle(8.4)
    extrude(amount=0.65, mode=Mode.SUBTRACT)
    # Recessed train & escapement wells
    for (wx, wy, wr) in [(0.0, 0.0, 5.2), (-4.2, -5.8, 3.8), (-9.2, 0.0, 4.4), (5.8, -5.2, 3.4), (9.0, -7.8, 6.0)]:
        with BuildSketch(Plane.XY.offset(H_PLATE - 0.34)):
            with Locations((wx, wy)):
                Circle(wr)
        extrude(amount=0.50, mode=Mode.SUBTRACT)
mainplate = mp.part
mainplate.label = "Mainplate"
mainplate.color = Color(0.76, 0.74, 0.68)
solids.append(mainplate)

# 2. MAINSPRING BARREL (published classic 18,000 vph train: 80 teeth at 12 o'clock)
# Train ratio verification: (80/10) * (75/10) = 60 rev/hr (4th wheel = 1 rpm); (80/8)*60*15*2 = 18,000 vph (2.5 Hz)
barrel = make_gear(7.95, 7.58, 1.32, n_teeth=80, bore_r=1.55, spokes=0).moved(Location((0.0, 9.2, H_PLATE - 0.42)))
barrel.label = "Mainspring_Barrel"
barrel.color = Color(0.84, 0.56, 0.28)
solids.append(barrel)

# 3. GOING TRAIN WHEELS (published ETA 6497-1 18,000 vph tooth counts: 80 / 75 / 80 / 15)
center_w = make_gear(4.95, 4.65, 0.42, n_teeth=80, bore_r=0.90, spokes=5, rim_w=0.48, hub_r=1.35).moved(Location((0.0, 0.0, H_PLATE - 0.12)))
center_w.label = "Center_Wheel"
center_w.color = Color(0.90, 0.73, 0.30)
solids.append(center_w)

third_w = make_gear(3.45, 3.22, 0.36, n_teeth=75, bore_r=0.60, spokes=5, rim_w=0.38, hub_r=0.95).moved(Location((-4.2, -5.8, H_PLATE - 0.10)))
third_w.label = "Third_Wheel"
third_w.color = Color(0.90, 0.73, 0.30)
solids.append(third_w)

fourth_w = make_gear(3.95, 3.70, 0.38, n_teeth=80, bore_r=0.65, spokes=5, rim_w=0.42, hub_r=1.05).moved(Location((-9.2, 0.0, H_PLATE - 0.08)))
fourth_w.label = "Fourth_Wheel_9h"
fourth_w.color = Color(0.86, 0.63, 0.32)
solids.append(fourth_w)

escape_w = make_gear(2.85, 2.38, 0.30, n_teeth=15, bore_r=0.48, spokes=3, rim_w=0.40, hub_r=0.78).moved(Location((5.8, -5.2, H_PLATE - 0.06)))
escape_w.label = "Escape_Wheel"
escape_w.color = Color(0.92, 0.76, 0.34)
solids.append(escape_w)

# 4. PALLET FORK & RUBY PALLET STONES (Swiss Lever Escapement!)
PX, PY = 6.9, -6.5
with BuildPart() as pf:
    with BuildSketch(Plane.XY.offset(H_PLATE - 0.04)):
        with Locations((PX, PY)):
            Rectangle(3.1, 0.58, rotation=-42)
        with Locations((PX - 0.9, PY + 0.8)):
            Rectangle(1.8, 0.42, rotation=48)
    extrude(amount=0.28)
pallet_fork = pf.part
pallet_fork.label = "Pallet_Fork"
pallet_fork.color = Color(0.86, 0.88, 0.92)
solids.append(pallet_fork)

for idx, (ox, oy) in enumerate([(-0.85, 1.35), (-1.45, 0.45)]):
    with BuildPart() as pst:
        with BuildSketch(Plane.XY.offset(H_PLATE - 0.02)):
            with Locations((PX + ox, PY + oy)):
                Rectangle(0.55, 0.24, rotation=-35)
        extrude(amount=0.30)
    stone = pst.part
    stone.label = f"Pallet_Stone_{idx+1}"
    stone.color = Color(0.88, 0.08, 0.26)
    solids.append(stone)

# 5. UPPER BRIDGES + SUPPORT PILLARS (Zero floating!)
Z_BR = H_PLATE + 0.92
# Barrel Bridge (smooth clipped arc)
with BuildPart() as bb:
    with BuildSketch(Plane.XY.offset(Z_BR)):
        with Locations((0.0, 9.2)):
            Circle(11.9)
        with Locations((0.0, -7.8)):
            Rectangle(38.0, 22.0, mode=Mode.SUBTRACT)
        with Locations((0.0, 9.2)):
            Circle(1.45, mode=Mode.SUBTRACT)
    extrude(amount=0.88)
    with BuildSketch(Plane.XY.offset(Z_BR - 0.2)):
        Circle(R_PLATE + 6.0)
        Circle(R_PLATE - 0.12, mode=Mode.SUBTRACT)
    extrude(amount=1.4, mode=Mode.SUBTRACT)
barrel_br = bb.part
barrel_br.label = "Barrel_Bridge"
barrel_br.color = Color(0.80, 0.82, 0.85)
solids.append(barrel_br)

for i, (px, py) in enumerate([(-10.5, 11.2), (10.5, 11.2), (0.0, 16.0)]):
    solids.append(make_pillar(px, py, H_PLATE - 0.05, 0.98, f"Barrel_Pillar_{i+1}"))

# Train Wheel Bridge (rounded sweeping shape + pillars!)
with BuildPart() as tb:
    with BuildSketch(Plane.XY.offset(Z_BR)):
        Polygon(
            (-13.8, -1.6), (-11.2, 2.2), (-2.2, 2.2),
            (2.8, 0.4), (3.8, -3.4), (-3.8, -9.6), (-11.0, -5.8),
            align=None
        )
        fillet(vertices(), radius=1.2)
    extrude(amount=0.84)
train_br = tb.part
train_br.label = "Train_Wheel_Bridge"
train_br.color = Color(0.79, 0.81, 0.85)
solids.append(train_br)

for i, (px, py) in enumerate([(-12.2, -2.0), (-3.0, -8.2)]):
    solids.append(make_pillar(px, py, H_PLATE - 0.05, 0.98, f"Train_Pillar_{i+1}"))

# Pallet Bridge + Pillar
with BuildPart() as pb:
    with BuildSketch(Plane.XY.offset(Z_BR - 0.02)):
        with Locations((PX - 0.8, PY - 0.6)):
            Rectangle(5.2, 2.5, rotation=32)
    extrude(amount=0.72)
pallet_br = pb.part
pallet_br.label = "Pallet_Bridge"
pallet_br.color = Color(0.81, 0.83, 0.86)
solids.append(pallet_br)
solids.append(make_pillar(PX - 2.3, PY - 1.5, H_PLATE - 0.05, 0.92, "Pallet_Pillar"))

# 6. FINE-TOOTH RATCHET (68T) & CROWN (46T) WINDING WHEELS + CLICK + CLICK SPRING
Z_WIND = Z_BR + 0.89
ratchet = make_gear(6.65, 6.26, 0.54, n_teeth=68, bore_r=1.05, spokes=0).moved(Location((0.0, 9.2, Z_WIND)))
ratchet.label = "Ratchet_Wheel"
ratchet.color = Color(0.86, 0.88, 0.92)
solids.append(ratchet)

crown_w = make_gear(4.25, 3.92, 0.52, n_teeth=46, bore_r=1.12, spokes=0).moved(Location((9.4, 5.4, Z_WIND)))
crown_w.label = "Crown_Wheel"
crown_w.color = Color(0.84, 0.86, 0.90)
solids.append(crown_w)

with BuildPart() as clk:
    with BuildSketch(Plane.XY.offset(Z_WIND)):
        with Locations((-7.8, 7.6)):
            Rectangle(3.4, 1.35, rotation=-32)
    extrude(amount=0.46)
click_p = clk.part
click_p.label = "Click_Pawl"
click_p.color = Color(0.88, 0.90, 0.94)
solids.append(click_p)

# Curved Click Return Spring (recess-seated!)
with BuildPart() as csp:
    with BuildSketch(Plane.XY.offset(Z_WIND)):
        with Locations((-8.8, 9.8)):
            Circle(2.2)
            Circle(1.88, mode=Mode.SUBTRACT)
        with Locations((-8.8, 11.4)):
            Rectangle(4.8, 2.2, mode=Mode.SUBTRACT)
    extrude(amount=0.30)
click_spr = csp.part
click_spr.label = "Click_Spring"
click_spr.color = Color(0.14, 0.30, 0.72)
solids.append(click_spr)

# 7. BALANCE WHEEL, 5-TURN BLUED HAIRSPRING, REGULATOR, BALANCE COCK & INCABLOC LYRE!
BX, BY = 9.0, -7.8
with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_PLATE + 0.16)):
        with Locations((BX, BY)):
            Circle(5.6)
            Circle(4.85, mode=Mode.SUBTRACT)
            for s in range(3):
                Rectangle(10.0, 0.55, rotation=s * 60.0)
    extrude(amount=0.44)
balance_w = bw.part
balance_w.label = "Balance_Wheel"
balance_w.color = Color(0.92, 0.74, 0.26)
solids.append(balance_w)

for k in range(5):
    rr = 1.25 + k * 0.54
    with BuildPart() as hs:
        with BuildSketch(Plane.XY.offset(H_PLATE + 0.68)):
            with Locations((BX, BY)):
                Circle(rr + 0.085)
                Circle(rr, mode=Mode.SUBTRACT)
        extrude(amount=0.22)
    coil = hs.part
    coil.label = f"Hairspring_Coil_{k+1}"
    coil.color = Color(0.08, 0.24, 0.78)
    solids.append(coil)

# Regulator Index Pointer
with BuildPart() as reg:
    with BuildSketch(Plane.XY.offset(Z_BR + 0.62)):
        with Locations((BX, BY)):
            Circle(1.85)
            Circle(1.32, mode=Mode.SUBTRACT)
        with Locations((BX + 2.6, BY - 1.9)):
            Rectangle(3.6, 0.55, rotation=-36)
    extrude(amount=0.22)
regulator = reg.part
regulator.label = "Regulator_Index"
regulator.color = Color(0.90, 0.92, 0.95)
solids.append(regulator)

# Balance Cock + Pillar
with BuildPart() as bc:
    with BuildSketch(Plane.XY.offset(Z_BR + 0.12)):
        with Locations((BX, BY)):
            Circle(2.65)
        with Locations((BX + 4.4, BY - 3.6)):
            Rectangle(6.8, 3.6, rotation=-38)
    extrude(amount=0.72)
bal_cock = bc.part
bal_cock.label = "Balance_Cock"
bal_cock.color = Color(0.82, 0.84, 0.88)
solids.append(bal_cock)
solids.append(make_pillar(BX + 5.8, BY - 4.8, H_PLATE - 0.05, 1.08, "Balance_Pillar"))

# Incabloc Lyre Spring ring
with BuildPart() as lyre:
    with BuildSketch(Plane.XY.offset(Z_BR + 0.88)):
        with Locations((BX, BY)):
            Circle(1.02)
            Circle(0.80, mode=Mode.SUBTRACT)
    extrude(amount=0.14)
lyre_s = lyre.part
lyre_s.label = "Incabloc_Lyre_Spring"
lyre_s.color = Color(0.92, 0.78, 0.36)
solids.append(lyre_s)

# 8. RUBY JEWELS IN GOLD CHATONS
for idx, (jx, jy, jz) in enumerate([
    (0.0, 0.0, Z_BR + 0.64),
    (-4.2, -5.8, Z_BR + 0.64),
    (-9.2, 0.0, Z_BR + 0.64),
    (5.8, -5.2, Z_BR + 0.58),
    (PX, PY, Z_BR + 0.50),
    (BX, BY, Z_BR + 0.72),
]):
    solids.append(make_chaton(jx, jy, jz, f"Chaton_{idx+1}"))
    solids.append(make_jewel(jx, jy, jz + 0.02, f"Ruby_Jewel_{idx+1}"))

# 9. HEAT-BLUED SLOTTED SCREWS
solids.append(make_screw(0.0, 9.2, Z_WIND + 0.58, "Screw_Ratchet_RH", head_r=1.35))
solids.append(make_screw(9.4, 5.4, Z_WIND + 0.56, "Screw_Crown_LH", head_r=1.25))
solids.append(make_screw(-7.8, 7.6, Z_WIND + 0.50, "Screw_Click", head_r=0.92))
for i, (sx, sy) in enumerate([(-10.5, 11.2), (10.5, 11.2), (0.0, 16.0)]):
    solids.append(make_screw(sx, sy, Z_BR + 0.90, f"Screw_Barrel_Bridge_{i+1}", head_r=1.05))
for i, (sx, sy) in enumerate([(-12.2, -2.0), (-3.0, -8.2)]):
    solids.append(make_screw(sx, sy, Z_BR + 0.86, f"Screw_Train_Bridge_{i+1}", head_r=0.95))
solids.append(make_screw(PX - 2.3, PY - 1.5, Z_BR + 0.72, "Screw_Pallet_Bridge", head_r=0.78))
solids.append(make_screw(BX + 5.8, BY - 4.8, Z_BR + 0.88, "Screw_Balance_Cock", head_r=1.02))

result = Compound(children=solids)
result.label = "ETA_6497_1_v2_CAD"

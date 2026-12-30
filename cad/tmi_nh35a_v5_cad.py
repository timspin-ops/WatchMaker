"""
WatchBench — TMI / Seiko NH35A Official-Blueprint CAD v5
Traced directly from TMI Cal. NH3 Series Technical Guide & Parts Catalogue (25062025):
  - Page 9  (Parts 23-33): Oscillating weight (#23), Auto train bridge (0191 183), Second reduction wheel (0514 183),
                           Ratchet wheel (0285 051), Balance bridge (0173 353), Pallet bridge (0161 300), Pallet fork (0301 383)
  - Page 10 (Parts 34-45): Barrel & train wheel bridge (0114 283), Lower plate (0436 166), First reduction wheel (0511 010),
                           Pawl lever / Magic Lever (0831 183), Reduction wheel holder (0836 002), Barrel (0201 083), Click (0381 004)
  - Page 11 (Parts 46-58): Center wheel bridge (0122 302), Escape wheel 15T (0251 383), Balance stop lever (0601 183), Stem (0351 200)
  - Page 14: Exact Barrel & train bridge organic silhouette, 3x screw bores, jewel towers, cap jewel clip, lower plate & pawl
  - Page 15: Exact orthographic full plan view (R = 13.70 mm, stem at +X / 3 o'clock, balance at -X / 9 o'clock!)
  - Page 17: Exact Balance bridge flare, +/- & 3 index marks, notched regulator ring, stud support & regulator pin

Coordinate system (rear / bridge view):
  - Origin (0, 0) = center wheel / oscillating weight axis
  - +X = 3 o'clock (winding stem 0351 200 & crown)
  - +Y = 12 o'clock
  - -X = 9 o'clock (balance wheel & Diashock)
  - Z = 0.00 mm (dial side floor) -> Z = 5.32 mm (total NH35A height!)
"""
import json
import math
import os
from build123d import *

OUT_DIR = r"C:\Users\timsp\.gemini\antigravity\brain\90bd5afb-67ac-4983-bbf8-c4dd00705823\scratch\nh35a_v5_parts"
os.makedirs(OUT_DIR, exist_ok=True)
for fn in os.listdir(OUT_DIR):
    os.remove(os.path.join(OUT_DIR, fn))

# Official TMI NH35A outer dimensions (mm)
R_PLATE = 13.70     # Ø27.40 mm outside diameter
H_MAIN = 1.60       # Mainplate base thickness (Z: 0.00 .. 1.60)
Z_TRAIN = 1.62      # Going train wheel centerplane
Z_BTB_BOT = 1.98    # Barrel & Train Wheel Bridge (0114 283) bottom
H_BTB = 0.88        # Bridge thickness (top = 2.86)
Z_BTB_TOP = Z_BTB_BOT + H_BTB
Z_ATB_BOT = 3.29    # Automatic Train Bridge (0191 183) bottom (clears Second Reduction Wheel top 3.26!)
H_ATB = 0.34
Z_ATB_TOP = Z_ATB_BOT + H_ATB  # 3.63
Z_BBC_BOT = 2.94    # Balance Bridge (0173 353) bottom
H_BBC = 0.56
Z_BBC_TOP = Z_BBC_BOT + H_BBC  # 3.50
Z_ROT_BOT = 3.96    # Oscillating Weight (#23) bottom (clears ATB 3.63 + Diashock + rim!)
H_ROT_PLATE = 0.52
Z_ROT_TOP = Z_ROT_BOT + H_ROT_PLATE  # 4.48 (total incl. rim/screw ≈ 5.38 mm!)

# Official coordinates traced from grid_p15_full.png (center=(600,825), scale=36.5 px/mm):
BX, BY = -6.90, 0.00     # Balance wheel center (9 o'clock!)
BSX, BSY = -6.90, 7.20   # Balance bridge screw (0012 100) straight above balance
RX, RY = -1.35, 6.65     # First reduction wheel (0511 010) center (cleared of BS1 & ATBS1!)
BARX, BARY = 0.85, -5.90 # Mainspring barrel (0201 083) & Ratchet wheel (0285 051)
SR2X, SR2Y = 1.40, 3.40  # Second reduction wheel (0514 183)
EX, EY = -3.65, -4.35    # Escape wheel (0251 383, 15T exact!)
PX, PY = -5.15, -3.55    # Pallet fork (0301 383)
TX, TY = 0.90, -0.85     # Third wheel (0231 070)
FX, FY = -2.20, -1.65    # Fourth wheel (0144 184)

manifest = []

def save_part(solid, name, mat_key, group="misc", uv_mode="planar", part_code=""):
    safe = "".join(c if c.isalnum() or c == "_" else "_" for c in name)
    stl_path = os.path.join(OUT_DIR, f"{safe}.stl")
    export_stl(solid, stl_path, tolerance=0.045, angular_tolerance=0.22)
    bb = solid.bounding_box()
    manifest.append({
        "name": name,
        "safe_name": safe,
        "part_code": part_code,
        "stl": stl_path,
        "material": mat_key,
        "group": group,
        "uv_mode": uv_mode,
        "bbox_min_mm": [round(bb.min.X, 3), round(bb.min.Y, 3), round(bb.min.Z, 3)],
        "bbox_max_mm": [round(bb.max.X, 3), round(bb.max.Y, 3), round(bb.max.Z, 3)],
    })

def make_gear(outer_r, root_r, thickness, n_teeth, bore_r=0.50, spokes=0, rim_w=0.38, hub_r=0.85):
    pts = []
    step = 2.0 * math.pi / n_teeth
    for i in range(n_teeth):
        a0 = i * step
        pts.extend([
            (root_r * math.cos(a0), root_r * math.sin(a0)),
            (root_r * math.cos(a0 + step * 0.22), root_r * math.sin(a0 + step * 0.22)),
            (outer_r * math.cos(a0 + step * 0.34), outer_r * math.sin(a0 + step * 0.34)),
            (outer_r * math.cos(a0 + step * 0.56), outer_r * math.sin(a0 + step * 0.56)),
            (root_r * math.cos(a0 + step * 0.68), root_r * math.sin(a0 + step * 0.68)),
        ])
    with BuildPart() as gp:
        with BuildSketch(Plane.XY):
            Polygon(*pts, align=None)
            if bore_r > 0.05:
                Circle(bore_r, mode=Mode.SUBTRACT)
            if spokes > 0 and (root_r - rim_w) > (hub_r + 0.26):
                for s in range(spokes):
                    sa = s * (2.0 * math.pi / spokes)
                    ha = (math.pi / spokes) * 0.68
                    sp_pts = [((root_r - rim_w) * math.cos(sa - ha + 2 * ha * k / 5.0),
                               (root_r - rim_w) * math.sin(sa - ha + 2 * ha * k / 5.0)) for k in range(6)]
                    sp_pts += [(hub_r * math.cos(sa + ha - 2 * ha * k / 5.0),
                                hub_r * math.sin(sa + ha - 2 * ha * k / 5.0)) for k in range(6)]
                    Polygon(*sp_pts, align=None, mode=Mode.SUBTRACT)
        extrude(amount=thickness)
    return gp.part

def make_smooth_closed_solid(pts, z_bot, height, holes=(), countersinks=(), bevel=0.0):
    """Creates a smooth organic watch bridge/plate using a closed cubic spline loop."""
    with BuildPart() as p:
        with BuildSketch(Plane.XY.offset(z_bot)):
            with BuildLine():
                Spline(*pts, periodic=True)
            make_face()
            for (hx, hy, hr) in holes:
                with Locations((hx, hy)):
                    Circle(hr, mode=Mode.SUBTRACT)
        extrude(amount=height)
        for (cx, cy, cr, cd) in countersinks:
            with BuildSketch(Plane.XY.offset(z_bot + height - cd)):
                with Locations((cx, cy)):
                    Circle(cr)
            extrude(amount=cd + 0.15, mode=Mode.SUBTRACT)
        if bevel > 0.0:
            z_top = z_bot + height
            top_e = [e for e in p.edges() if abs(e.bounding_box().min.Z - z_top) < 0.015 and abs(e.bounding_box().max.Z - z_top) < 0.015]
            if top_e:
                try:
                    chamfer(top_e, length=bevel)
                except Exception:
                    pass
    return p.part

def add_slotted_screw(x, y, z_top, name, head_r=0.92, head_h=0.44, slot_w=0.22, slot_rot=0.0, group="screw", part_code="", shank_len=0.95):
    """Creates a realistic horological slotted screw WITH stepped cylindrical shank,
    machined annular thread rings & chamfered tip so exploded views show REAL screws!"""
    with BuildPart() as sp:
        # Chamfered cylindrical head
        with BuildSketch(Plane.XY.offset(z_top - head_h)):
            Circle(head_r)
        extrude(amount=head_h)
        try:
            te = sp.edges().filter_by(GeomType.CIRCLE).sort_by(Axis.Z)[-1:]
            if te:
                chamfer(te, length=min(0.08, head_h * 0.24))
        except Exception:
            pass
        # Full threaded cylindrical shank extending down from underside of head!
        if shank_len > 0.15:
            shank_r = max(0.18, head_r * 0.42)
            z_shank_bot = z_top - head_h - shank_len
            # Smooth unthreaded neck / core shaft
            with BuildSketch(Plane.XY.offset(z_shank_bot + 0.10)):
                Circle(shank_r * 0.86)
            extrude(amount=shank_len - 0.06)
            # Machined annular thread ridges for unmistakable realism in exploded close-ups!
            n_threads = max(3, min(7, int(shank_len / 0.18)))
            t_start = z_shank_bot + 0.14
            t_end = z_top - head_h - 0.16
            if t_end > t_start:
                step_t = (t_end - t_start) / max(n_threads - 1, 1)
                for ti in range(n_threads):
                    with BuildSketch(Plane.XY.offset(t_start + ti * step_t)):
                        Circle(shank_r * 1.04)
                    extrude(amount=0.075)
            # Chamfered pilot tip at bottom of screw
            with BuildSketch(Plane.XY.offset(z_shank_bot)):
                Circle(shank_r * 0.62)
            extrude(amount=0.12)
        with BuildSketch(Plane.XY.offset(z_top - 0.18)):
            Rectangle(head_r * 2.20, slot_w, rotation=slot_rot)
        extrude(amount=0.28, mode=Mode.SUBTRACT)
    save_part(sp.part.moved(Location((x, y, 0))), name, "polished_steel", group=group, part_code=part_code)
    with BuildPart() as sl:
        with BuildSketch(Plane.XY.offset(z_top - 0.17)):
            Rectangle(head_r * 1.92, slot_w * 0.88, rotation=slot_rot)
        extrude(amount=0.14)
    save_part(sl.part.moved(Location((x, y, 0))), f"{name}_Slot", "dark_slot", group=group, part_code=part_code)

def add_jewel(x, y, z_top, name, outer_r=0.56, bore_r=0.16, h=0.34, chaton_mat="polished_steel", group="jewel", part_code=""):
    with BuildPart() as ring:
        with BuildSketch(Plane.XY.offset(z_top - h)):
            Circle(outer_r + 0.26)
            Circle(outer_r - 0.02, mode=Mode.SUBTRACT)
        extrude(amount=h + 0.04)
        try:
            te = ring.edges().filter_by(GeomType.CIRCLE).sort_by(Axis.Z)[-2:]
            if te:
                chamfer(te, length=0.05)
        except Exception:
            pass
    save_part(ring.part.moved(Location((x, y, 0))), f"{name}_Chaton", chaton_mat, group=group, part_code=part_code)
    with BuildPart() as jp:
        with BuildSketch(Plane.XY.offset(z_top - h + 0.04)):
            Circle(outer_r)
            if bore_r > 0.04:
                Circle(bore_r, mode=Mode.SUBTRACT)
        extrude(amount=h - 0.03)
    save_part(jp.part.moved(Location((x, y, 0))), name, "ruby_jewel", group=group, part_code=part_code)

def add_sector_arc_pts(r_in, r_out, a_start_deg, a_end_deg, n_pts=56):
    a0, a1 = math.radians(a_start_deg), math.radians(a_end_deg)
    pts = [(r_out * math.cos(a0 + (a1 - a0) * k / n_pts), r_out * math.sin(a0 + (a1 - a0) * k / n_pts)) for k in range(n_pts + 1)]
    pts += [(r_in * math.cos(a1 - (a1 - a0) * k / n_pts), r_in * math.sin(a1 - (a1 - a0) * k / n_pts)) for k in range(n_pts + 1)]
    return pts

def add_curved_slot_pts(cx, cy, r_mid, a0_deg, a1_deg, half_w=0.62, n_pts=18):
    a0, a1 = math.radians(a0_deg), math.radians(a1_deg)
    # Rounded capsule arc
    pts = []
    for k in range(n_pts + 1):
        a = a0 + (a1 - a0) * k / n_pts
        pts.append((cx + (r_mid + half_w) * math.cos(a), cy + (r_mid + half_w) * math.sin(a)))
    # End cap at a1
    ex, ey = cx + r_mid * math.cos(a1), cy + r_mid * math.sin(a1)
    for k in range(1, 8):
        th = a1 + math.pi * (k / 8.0)
        pts.append((ex + half_w * math.cos(th), ey + half_w * math.sin(th)))
    for k in range(n_pts, -1, -1):
        a = a0 + (a1 - a0) * k / n_pts
        pts.append((cx + (r_mid - half_w) * math.cos(a), cy + (r_mid - half_w) * math.sin(a)))
    # End cap at a0
    sx, sy = cx + r_mid * math.cos(a0), cy + r_mid * math.sin(a0)
    for k in range(1, 8):
        th = a0 + math.pi + math.pi * (k / 8.0)
        pts.append((sx + half_w * math.cos(th), sy + half_w * math.sin(th)))
    return pts

def add_spiral_hairspring(x, y, z_bot, turns=5.0, r_start=1.08, r_end=2.68, ribbon_w=0.072, h=0.14):
    pts_o, pts_i = [], []
    steps = max(120, int(turns * 36))
    for i in range(steps + 1):
        t = i / steps
        ang = t * turns * 2.0 * math.pi
        r = r_start + (r_end - r_start) * t
        pts_o.append(((r + ribbon_w * 0.5) * math.cos(ang), (r + ribbon_w * 0.5) * math.sin(ang)))
        pts_i.append(((r - ribbon_w * 0.5) * math.cos(ang), (r - ribbon_w * 0.5) * math.sin(ang)))
    with BuildPart() as hs:
        with BuildSketch(Plane.XY.offset(z_bot)):
            Polygon(*(pts_o + list(reversed(pts_i))), align=None)
        extrude(amount=h)
    save_part(hs.part.moved(Location((x, y, 0))), "Hairspring_Spron_Alloy", "polished_steel", group="balance", part_code="0310_183")

# ==============================================================================
# 1. MAINPLATE — Real NH35A Ø27.40 mm multi-stepped chassis w/ real recesses,
#    casing clamp tabs, perimeter screw/pin divots & push-detent "A"! (Page 15)
# ==============================================================================
with BuildPart() as mp:
    with BuildSketch(Plane.XY):
        Circle(R_PLATE)
        Circle(0.82, mode=Mode.SUBTRACT)
    extrude(amount=H_MAIN)

    # Outer stepped bevel flange matching Page 15 concentric rings
    with BuildSketch(Plane.XY.offset(H_MAIN - 0.34)):
        Circle(R_PLATE + 0.5)
        Circle(R_PLATE - 0.58, mode=Mode.SUBTRACT)
    extrude(amount=0.48, mode=Mode.SUBTRACT)

    # Authentic perimeter casing notches & slots from grid_p15_full.png
    for deg, w_n, l_n in [(14, 1.5, 2.1), (-14, 1.5, 2.1), (42, 1.1, 1.8), (118, 1.2, 2.4),
                          (148, 1.3, 2.2), (-148, 1.3, 2.2), (-98, 1.1, 2.0), (-42, 1.1, 1.8)]:
        rad = math.radians(deg)
        nx, ny = (R_PLATE - 0.08) * math.cos(rad), (R_PLATE - 0.08) * math.sin(rad)
        with BuildSketch(Plane.XY.offset(-0.1)):
            with Locations((nx, ny)):
                Rectangle(w_n, l_n, rotation=deg)
        extrude(amount=H_MAIN + 0.25, mode=Mode.SUBTRACT)

    # Machined wheel pockets in mainplate (real NH35A depth hierarchy!)
    for (wx, wy, wr, d) in [
        (BX, BY, 5.10, 0.62),      # Deep balance wheel well
        (BARX, BARY, 5.45, 0.58),  # Deep mainspring barrel pocket
        (RX, RY, 3.65, 0.44),      # First reduction wheel recess
        (EX, EY, 2.35, 0.46),      # Escape wheel pocket
        (TX, TY, 2.65, 0.40),      # Third wheel pocket
        (FX, FY, 2.20, 0.38),      # Fourth wheel pocket
        (0.0, 0.0, 3.60, 0.42),    # Center wheel pocket
    ]:
        with BuildSketch(Plane.XY.offset(H_MAIN - d)):
            with Locations((wx, wy)):
                Circle(wr)
        extrude(amount=d + 0.20, mode=Mode.SUBTRACT)

    # Real perimeter locating pins, divots & casing bores traced directly from grid_p15_full.png!
    divots = [
        (-13.30,  0.00, 0.42, 0.72),   # 9h edge locating pin hole
        (-10.85,  6.55, 0.68, 0.76),   # 10h large casing bore
        (-10.10,  8.65, 0.58, 0.72),   # 10:30 bore
        ( -6.25, 10.05, 0.68, 0.78),   # 11h recessed screw/clamp bore
        ( -4.35, 11.45, 0.48, 0.65),   # 11:30 pin bore
        (  4.45, 12.60, 0.52, 0.65),   # 1h perimeter bore
        ( 12.75, -2.55, 0.52, 0.75),   # Stem push-detent "A" hole (Page 15!)
        (-10.60, -7.80, 0.58, 0.72),   # 7:30 bore
        ( -6.20, -10.85, 0.56, 0.72),  # 6:30 bore
        ( 10.90,  6.40, 0.60, 0.72),   # 2h bore
    ]
    for (dx, dy, dr, dd) in divots:
        with BuildSketch(Plane.XY.offset(H_MAIN - dd)):
            with Locations((dx, dy)):
                Circle(dr)
        extrude(amount=dd + 0.20, mode=Mode.SUBTRACT)

save_part(mp.part, "Mainplate_Perlage", "perlage_nickel", group="mainplate", part_code="0100")

# Dark machined bore shadow liners inside perimeter locating holes (razor-sharp realism!)
with BuildPart() as mp_bores:
    for (dx, dy, dr, dd) in divots:
        if (dx, dy) == (12.75, -2.55):
            continue
        with BuildSketch(Plane.XY.offset(H_MAIN - dd + 0.02)):
            with Locations((dx, dy)):
                Circle(dr * 0.96)
        extrude(amount=0.14)
save_part(mp_bores.part, "Mainplate_Bore_Shadows", "dark_race", group="mainplate")

# Dark machined recessed pocket liners inside balance well & outer flange step (crisp visual depth!)
with BuildPart() as bwl:
    with BuildSketch(Plane.XY.offset(H_MAIN - 0.58)):
        with Locations((BX, BY)):
            Circle(5.12)
            Circle(4.84, mode=Mode.SUBTRACT)
    extrude(amount=0.58)
save_part(bwl.part, "Balance_Well_Wall", "dark_race", group="mainplate")

# Thin stainless outer flange ring (lower lip only — matches Page 15 perimeter!)
with BuildPart() as flg:
    with BuildSketch(Plane.XY):
        Circle(R_PLATE + 0.16)
        Circle(R_PLATE - 0.30, mode=Mode.SUBTRACT)
    extrude(amount=H_MAIN - 0.38)
save_part(flg.part, "Mainplate_Outer_Flange", "polished_steel", group="mainplate")

# Real push-detent "A" button visible at 3 o'clock right beside winding stem (Page 15 bottom-right!)
with BuildPart() as det:
    with BuildSketch(Plane.XY.offset(H_MAIN - 0.50)):
        with Locations((12.75, -2.55)):
            Circle(0.36)
    extrude(amount=0.45)
save_part(det.part, "Setting_Lever_Detent_A", "polished_steel", group="keyless", part_code="0383_185")

# Real L-shaped Balance Stop / Hacking Lever (0601 183, Page 15 yellow highlight!)
stop_pts = [
    (-11.4, -3.8), (-10.8, -5.6), (-8.8, -7.8), (-5.2, -9.8), (-3.8, -9.2),
    (-5.0, -8.5), (-8.2, -6.8), (-10.1, -4.8), (-10.5, -3.4)
]
stop_lever = make_smooth_closed_solid(stop_pts, H_MAIN - 0.02, 0.24, holes=[(-4.4, -9.4, 0.34)], bevel=0.03)
save_part(stop_lever, "Balance_Stop_Lever_0601_183", "brushed_steel_alt", group="keyless", part_code="0601_183")

# ==============================================================================
# 2. GOING TRAIN & BARREL (Exact NH35A layout, Escape wheel = 15T exact!)
# ==============================================================================
def make_pinion_arbor(x, y, z_bot, z_top, pinion_z_bot, pinion_h, pinion_r_out, pinion_r_root, n_leaves=10, shaft_r=0.22, pivot_r=0.11, name="", group="geartrain", part_code=""):
    """Creates a realistic horological stepped steel pinion (fluted leaves) + arbor shaft + tapered upper/lower pivots."""
    # Fluted steel pinion gear section
    pin = make_gear(pinion_r_out, pinion_r_root, pinion_h, n_teeth=n_leaves, bore_r=0.04)
    # Full vertical arbor shaft + collar + upper/lower pivot tips
    with BuildPart() as arb:
        total_h = max(z_top - z_bot, 0.4)
        with BuildSketch(Plane.XY.offset(z_bot + 0.14)):
            Circle(shaft_r)
        extrude(amount=max(total_h - 0.28, 0.2))
        # Lower tapered pivot tip
        with BuildSketch(Plane.XY.offset(z_bot)):
            Circle(pivot_r)
        extrude(amount=0.18)
        # Upper tapered pivot tip
        with BuildSketch(Plane.XY.offset(z_top - 0.18)):
            Circle(pivot_r)
        extrude(amount=0.18)
        # Pinion collar shoulder
        with BuildSketch(Plane.XY.offset(pinion_z_bot + pinion_h)):
            Circle(pinion_r_root * 0.92)
        extrude(amount=0.10)
    combined = arb.part + pin.moved(Location((0, 0, pinion_z_bot)))
    save_part(combined.moved(Location((x, y, 0))), name, "polished_steel", group=group, part_code=part_code)

def add_c_clip(x, y, z_bot, outer_r, inner_r, thickness, gap_deg=66, rot_deg=0, name="", group="clips", part_code=""):
    """Creates a realistic open horseshoe retaining C-clip (e.g. 0836 002) with tiny gripping ears."""
    a0 = rot_deg + gap_deg * 0.5
    a1 = rot_deg + 360.0 - gap_deg * 0.5
    with BuildPart() as cp:
        with BuildSketch(Plane.XY.offset(z_bot)):
            Polygon(*add_sector_arc_pts(inner_r, outer_r, a0, a1, 36), align=None)
            # Subtle ear notches at clip opening ends for tweezer removal!
            for ea in (a0, a1):
                rad = math.radians(ea)
                with Locations(((outer_r + inner_r) * 0.52 * math.cos(rad), (outer_r + inner_r) * 0.52 * math.sin(rad))):
                    Circle((outer_r - inner_r) * 0.62)
        extrude(amount=thickness)
    save_part(cp.part.moved(Location((x, y, 0))), name, "polished_steel", group=group, part_code=part_code)

def add_barrel_arbor(x, y, z_bot, z_top):
    with BuildPart() as ba:
        with BuildSketch(Plane.XY.offset(z_bot)):
            Circle(0.70)
        extrude(amount=z_top - z_bot)
        with BuildSketch(Plane.XY.offset(z_bot + 0.15)):
            Circle(1.06)
        extrude(amount=0.58)
        # Square upper ratchet winding core
        with BuildSketch(Plane.XY.offset(z_top - 0.35)):
            Rectangle(1.02, 1.02)
        extrude(amount=0.35)
    save_part(ba.part.moved(Location((x, y, 0))), "Barrel_Arbor_0201_083", "polished_steel", group="barrel", part_code="0201_083")

barrel = make_gear(4.86, 4.62, 0.90, n_teeth=78, bore_r=1.05).moved(Location((BARX, BARY, H_MAIN - 0.54)))
save_part(barrel, "Mainspring_Barrel_0201_083", "warm_brass", group="barrel", part_code="0201_083")
add_barrel_arbor(BARX, BARY, H_MAIN - 0.72, Z_BTB_BOT + 0.84)

center_w = make_gear(3.35, 3.06, 0.30, n_teeth=60, bore_r=0.68, spokes=5, rim_w=0.34, hub_r=0.92).moved(Location((0.0, 0.0, Z_TRAIN - 0.12)))
save_part(center_w, "Center_Wheel_0221_183", "warm_gold", group="geartrain", part_code="0221_183")
make_pinion_arbor(0.0, 0.0, 0.25, Z_BTB_TOP + 0.18, Z_TRAIN - 0.55, 0.42, 0.94, 0.72, n_leaves=12, shaft_r=0.40, pivot_r=0.22, name="Center_Wheel_Pinion_Arbor", group="geartrain", part_code="0221_183")

third_w = make_gear(2.45, 2.22, 0.26, n_teeth=48, bore_r=0.45, spokes=5, rim_w=0.28, hub_r=0.70).moved(Location((TX, TY, Z_TRAIN - 0.08)))
save_part(third_w, "Third_Wheel_0231_070", "warm_gold", group="geartrain", part_code="0231_070")
make_pinion_arbor(TX, TY, 0.85, Z_BTB_TOP + 0.16, Z_TRAIN - 0.48, 0.38, 0.62, 0.46, n_leaves=10, shaft_r=0.22, pivot_r=0.11, name="Third_Wheel_Pinion_Arbor", group="geartrain", part_code="0231_070")

fourth_w = make_gear(2.05, 1.84, 0.26, n_teeth=42, bore_r=0.38, spokes=5, rim_w=0.24, hub_r=0.58).moved(Location((FX, FY, Z_TRAIN - 0.06)))
save_part(fourth_w, "Fourth_Wheel_0144_184", "warm_brass", group="geartrain", part_code="0144_184")
# Extra-long lower sweep-seconds pivot shaft (Page 10 *1!)
make_pinion_arbor(FX, FY, -0.42, Z_BTB_TOP + 0.10, Z_TRAIN - 0.46, 0.38, 0.56, 0.40, n_leaves=8, shaft_r=0.20, pivot_r=0.10, name="Fourth_Wheel_Sweep_Pinion", group="geartrain", part_code="0144_184")

escape_w = make_gear(2.15, 1.76, 0.26, n_teeth=15, bore_r=0.34, spokes=3, rim_w=0.26, hub_r=0.56).moved(Location((EX, EY, Z_TRAIN - 0.04)))
save_part(escape_w, "Escape_Wheel_15T_0251_383", "warm_gold", group="geartrain", part_code="0251_383")
make_pinion_arbor(EX, EY, 0.82, Z_BTB_TOP - 0.02, Z_TRAIN - 0.44, 0.38, 0.48, 0.34, n_leaves=7, shaft_r=0.17, pivot_r=0.09, name="Escape_Wheel_Pinion_Arbor", group="geartrain", part_code="0251_383")

# Center Wheel Bridge (0122 302, Page 11 shield shape + 1x 0012 354 screw!)
cwb_pts = [(-1.4, 2.6), (1.8, 2.4), (2.2, 0.6), (1.2, -1.6), (-1.4, -1.4), (-2.1, 0.8)]
cwb = make_smooth_closed_solid(cwb_pts, Z_TRAIN + 0.16, 0.20, holes=[(0.0, 0.0, 0.65)], countersinks=[(1.4, 1.8, 0.72, 0.12)], bevel=0.03)
save_part(cwb, "Center_Wheel_Bridge_0122_302", "brushed_steel_alt", group="cwb", part_code="0122_302")
add_slotted_screw(1.4, 1.8, Z_TRAIN + 0.36, "Center_Wheel_Bridge_Screw_0012_354", head_r=0.60, head_h=0.28, slot_w=0.15, slot_rot=32, group="cwb", part_code="0012_354", shank_len=0.85)

# Real winged Swiss-lever Pallet Fork (0301 383, Page 9 *2!) + arbor + 2 ruby pallet stones!
with BuildPart() as pf:
    with BuildSketch(Plane.XY.offset(Z_TRAIN + 0.06)):
        # Central beam
        with Locations((PX, PY)):
            SlotOverall(3.6, 0.42, rotation=24)
            Circle(0.46)
        # Fork horns + guard pin facing balance roller
        with Locations((PX - 1.55, PY + 0.55)):
            Rectangle(0.65, 0.16, rotation=46)
        with Locations((PX - 1.65, PY + 0.18)):
            Rectangle(0.65, 0.16, rotation=4)
        # Curved winged anchor arms embracing escape wheel
        with Locations((EX + 0.42, EY + 1.05)):
            Rectangle(1.75, 0.28, rotation=-58)
        with Locations((EX + 0.85, EY + 0.35)):
            Rectangle(1.55, 0.26, rotation=-105)
    extrude(amount=0.16)
save_part(pf.part, "Pallet_Fork_0301_383", "polished_steel", group="pallet", part_code="0301_383")

with BuildPart() as p_arb:
    with BuildSketch(Plane.XY.offset(Z_TRAIN - 0.36)):
        with Locations((PX, PY)):
            Circle(0.14)
    extrude(amount=0.92)
save_part(p_arb.part, "Pallet_Arbor_Pivot", "polished_steel", group="pallet", part_code="0301_383")

for st_nm, sx_off, sy_off, s_rot in [
    ("Pallet_Entry_Stone_Ruby", EX + 0.10, EY + 1.65, -42),
    ("Pallet_Exit_Stone_Ruby",  EX + 1.08, EY - 0.22, -98),
]:
    with BuildPart() as pst:
        with BuildSketch(Plane.XY.offset(Z_TRAIN + 0.05)):
            with Locations((sx_off, sy_off)):
                Rectangle(0.56, 0.19, rotation=s_rot)
        extrude(amount=0.19)
    save_part(pst.part, st_nm, "ruby_jewel", group="pallet", part_code="0301_383")

pb_pts = [
    (-7.2, -4.6), (-6.2, -6.2), (-4.0, -5.8), (-2.9, -4.2),
    (-3.2, -2.5), (-4.9, -1.9), (-6.6, -2.8)
]
pb = make_smooth_closed_solid(
    pb_pts, Z_TRAIN + 0.26, 0.26,
    countersinks=[(-6.2, -5.2, 0.78, 0.14), (-3.8, -3.1, 0.78, 0.14), (PX, PY, 0.52, 0.12)],
    bevel=0.05
)
save_part(pb, "Pallet_Bridge_0161_300", "brushed_steel_alt", group="pallet", part_code="0161_300")
add_slotted_screw(-6.2, -5.2, Z_TRAIN + 0.54, "Pallet_Bridge_Screw_1_0012_354", head_r=0.64, head_h=0.28, slot_w=0.16, slot_rot=-40, group="pallet", part_code="0012_354", shank_len=0.92)
add_slotted_screw(-3.8, -3.1, Z_TRAIN + 0.54, "Pallet_Bridge_Screw_2_0012_354", head_r=0.64, head_h=0.28, slot_w=0.16, slot_rot=18, group="pallet", part_code="0012_354", shank_len=0.92)
add_jewel(PX, PY, Z_TRAIN + 0.54, "Pallet_Pivot_Jewel", outer_r=0.38, bore_r=0.12, h=0.24, group="pallet")

# ==============================================================================
# 3. BARREL & TRAIN WHEEL BRIDGE (0114 283) — EXACT MULTI-LEVEL ORGANIC
#    SILHOUETTE TRACED FROM TMI PAGE 14 (ZERO GENERIC CIRCLES!)
#    3x 0012 100 screws, 3x stepped jewel towers, cap jewel + spring,
#    recessed barrel pocket, outer scalloped ears, chamfered top edges!
# ==============================================================================
btb_pts = [
    (-3.4,  11.4), ( 1.8, 11.7), ( 6.8,  9.8), (10.6,  6.2), (11.8,  1.4),
    (11.6,  -3.6), (10.2, -7.8), ( 7.2, -10.8), ( 3.2, -11.8), (-1.4, -11.2),
    (-3.2,  -9.8), (-2.2, -7.4), (-1.6,  -5.2), (-2.0,  -3.2), ( 0.4,  -2.2),
    ( 1.4,  -0.2), (-0.8,  1.4), (-3.8,   3.0), (-4.7,   5.8), (-4.8,   9.6),
]
# 3 exact 0012 100 screw bores from TMI Page 14 & Page 15 (cleared of First Reduction Wheel!)
btb_screws = [
    (-3.40, 10.15,  42.0, "Bridge_Screw_1_0012_100"),
    ( 7.20,  7.60, -28.0, "Bridge_Screw_2_0012_100"),
    ( 8.20, -6.20,  16.0, "Bridge_Screw_3_0012_100"),
]
# Raised cylindrical jewel towers / countersinks on 0114 283 (cleared of ATB screw!)
btb_jewels = [
    ( 0.0,  0.0, "Center_Train_Jewel"),
    ( TX,   TY,  "Third_Wheel_Jewel"),
    ( 3.2,  5.0, "Reduction_Pivot_Jewel"),
    ( 6.2, -0.5, "Upper_Train_Jewel"),
]
btb = make_smooth_closed_solid(
    btb_pts, Z_BTB_BOT, H_BTB,
    holes=[(BARX, BARY, 4.95)],  # Open recessed well for mainspring barrel & ratchet!
    countersinks=[
        *[(sx, sy, 1.18, 0.36) for (sx, sy, _, _) in btb_screws],
        *[(jx, jy, 0.92, 0.24) for (jx, jy, _) in btb_jewels],
        (RX, RY, 2.86, 0.34),         # Stepped pocket for First Reduction Wheel (0511 010)
        (4.8, -2.4, 0.85, 0.26),      # Divot / steady pin recess (Page 14)
        (5.8, -8.2, 0.72, 0.26),      # Lower steady pin divot (Page 14)
        (2.4,  9.2, 0.72, 0.26),      # Upper locating dimple (Page 14)
        (9.2,  2.2, 0.72, 0.26),      # Outer locating dimple (Page 14)
    ],
    bevel=0.14
)
save_part(btb, "Barrel_And_Train_Bridge_0114_283", "brushed_steel", group="btb", part_code="0114_283")

# Upper sculpted stepped terrace on 0114 283 (creates authentic multi-layered horological depth!)
btb_step_pts = [
    ( 3.0,  9.8), ( 6.6,  8.8), ( 9.8,  5.6), (10.9,  1.4),
    (10.6, -2.8), ( 9.2, -5.6), ( 6.4, -5.0), ( 4.8, -2.2),
    ( 3.8,  1.8), ( 2.6,  5.4), ( 2.2,  8.2),
]
btb_terrace = make_smooth_closed_solid(
    btb_step_pts, Z_BTB_TOP - 0.02, 0.16,
    countersinks=[
        (7.20, 7.60, 1.24, 0.18),
        (6.20, -0.50, 1.28, 0.18),
        (9.20, 2.20, 0.78, 0.18),
        (4.80, -2.40, 0.88, 0.18),
        (3.20, 5.00, 0.96, 0.18),
    ],
    bevel=0.06
)
save_part(btb_terrace, "Barrel_Bridge_Upper_Terrace", "brushed_steel_alt", group="btb", part_code="0114_283")

# Dark machined counterbore shadow walls on all 3 screw pockets + 4 locating divots!
with BuildPart() as btb_cb:
    for (sx, sy, _, _) in btb_screws:
        with BuildSketch(Plane.XY.offset(Z_BTB_TOP - 0.34)):
            with Locations((sx, sy)):
                Circle(1.16)
                Circle(0.95, mode=Mode.SUBTRACT)
        extrude(amount=0.33)
    for (dvx, dvy, dvr) in [(4.8, -2.4, 0.83), (5.8, -8.2, 0.70), (2.4, 9.2, 0.70), (9.2, 2.2, 0.70)]:
        with BuildSketch(Plane.XY.offset(Z_BTB_TOP - 0.25)):
            with Locations((dvx, dvy)):
                Circle(dvr)
        extrude(amount=0.08)
save_part(btb_cb.part, "Bridge_Counterbore_Liners", "dark_race", group="btb", part_code="0114_283")

# Stepped milled cylindrical bearing bosses on top of 0114 283 (gives genuine sculpted 3D relief!)
for (bx_j, by_j, r_o, r_i, h_t, nm) in [
    (0.0,  0.0, 1.72, 1.05, 0.24, "Bridge_Tower_Center"),
    (TX,   TY,  1.25, 0.78, 0.20, "Bridge_Tower_Third"),
    (6.2, -0.5, 1.15, 0.72, 0.22, "Bridge_Tower_Upper"),
]:
    with BuildPart() as tw:
        with BuildSketch(Plane.XY.offset(Z_BTB_TOP - 0.02)):
            with Locations((bx_j, by_j)):
                Circle(r_o)
                Circle(r_i, mode=Mode.SUBTRACT)
        extrude(amount=h_t)
        try:
            te = tw.edges().filter_by(GeomType.CIRCLE).sort_by(Axis.Z)[-2:]
            if te:
                chamfer(te, length=0.04)
        except Exception:
            pass
    save_part(tw.part, nm, "brushed_steel_alt", group="btb", part_code="0114_283")

for (sx, sy, rot, nm) in btb_screws:
    add_slotted_screw(sx, sy, Z_BTB_TOP + 0.02, nm, head_r=0.92, head_h=0.40, slot_w=0.22, slot_rot=rot, group="btb_screw", part_code="0012_100", shank_len=1.32)

for (jx, jy, nm) in btb_jewels:
    add_jewel(jx, jy, Z_BTB_TOP + 0.10, nm, outer_r=0.52, bore_r=0.16, h=0.28, group="btb_jewel")

# Real Cap-jewel retaining spring clip (35-1, Page 10 omega/split-arm clip!) above Third_Wheel_Jewel
with BuildPart() as cjs:
    with BuildSketch(Plane.XY.offset(Z_BTB_TOP + 0.19)):
        with Locations((TX, TY)):
            Polygon(*add_sector_arc_pts(0.60, 0.88, -145, 145, 32), align=None)
        with Locations((TX + 0.92, TY + 0.30)):
            SlotOverall(0.95, 0.28, rotation=20)
        with Locations((TX + 0.92, TY - 0.30)):
            SlotOverall(0.95, 0.28, rotation=-20)
        with Locations((TX - 0.90, TY)):
            Rectangle(0.65, 0.42)
    extrude(amount=0.075)
save_part(cjs.part, "Cap_Jewel_Spring_Clip_35_1", "polished_steel", group="clips", part_code="35-1")

# Real Ratchet Sliding Wheel Spring (0363 184, TMI PDF p.9 — pin/slot-retained, NO separate screw!)
with BuildPart() as rsws:
    with BuildSketch(Plane.XY.offset(Z_BTB_TOP + 0.01)):
        with Locations((BARX + 5.75, BARY + 1.30)):
            SlotOverall(3.6, 0.54, rotation=74)
            with Locations((0.0, -1.35)):
                Circle(0.55)
        with Locations((BARX + 4.95, BARY + 2.75)):
            SlotOverall(1.8, 0.34, rotation=16)
        with Locations((BARX + 5.75, BARY - 0.05)):
            Circle(0.24, mode=Mode.SUBTRACT)
    extrude(amount=0.14)
save_part(rsws.part, "Ratchet_Sliding_Spring_0363_184", "polished_steel", group="clips", part_code="0363_184")
# Retaining boss pin (replaces fabricated Ratchet_Spring_Screw per TMI PDF p.9!)
with BuildPart() as rswp:
    with BuildSketch(Plane.XY.offset(Z_BTB_TOP)):
        with Locations((BARX + 5.75, BARY - 0.05)):
            Circle(0.22)
    extrude(amount=0.22)
save_part(rswp.part, "Ratchet_Spring_Boss_Pin", "polished_steel", group="clips", part_code="0114_283")

# Lower plate for barrel & train wheel bridge (0436 166, Page 14 green part!) + screw (0012 354)
lp_pts = [(2.6, 1.8), (4.6, 2.2), (5.2, 0.4), (4.4, -1.6), (2.4, -1.2), (2.0, 0.6)]
lp = make_smooth_closed_solid(lp_pts, Z_BTB_BOT - 0.18, 0.16, countersinks=[(3.8, -0.8, 0.68, 0.08)], bevel=0.02)
save_part(lp, "Lower_Bridge_Plate_0436_166", "brushed_steel_alt", group="lower_plate", part_code="0436_166")
add_slotted_screw(3.8, -0.8, Z_BTB_BOT + 0.02, "Lower_Plate_Screw_0012_354", head_r=0.56, head_h=0.24, slot_w=0.14, slot_rot=45, group="lower_plate", part_code="0012_354", shank_len=0.80)

# Click (0381 004) hugging the ratchet wheel pocket rim — captured pin-pivoted pawl (NO separate screw per TMI PDF p.9!)
with BuildPart() as clk:
    with BuildSketch(Plane.XY.offset(Z_BTB_TOP - 0.08)):
        with Locations((BARX + 5.15, BARY - 1.65)):
            SlotOverall(3.2, 1.05, rotation=64)
    extrude(amount=0.20)
save_part(clk.part, "Click_Pawl_0381_004", "brushed_steel_alt", group="winding", part_code="0381_004")
with BuildPart() as clkp:
    with BuildSketch(Plane.XY.offset(Z_BTB_TOP - 0.10)):
        with Locations((BARX + 5.45, BARY - 2.30)):
            Circle(0.24)
    extrude(amount=0.28)
save_part(clkp.part, "Click_Pivot_Pin", "polished_steel", group="winding", part_code="0381_004")

# ==============================================================================
# 4. EXPOSED RATCHET WHEEL (0285 051), FIRST REDUCTION WHEEL (0511 010),
#    MAGIC LEVER / PAWL LEVER (0831 183) & SECOND REDUCTION WHEEL (0514 183)!
# ==============================================================================
ratchet = make_gear(4.62, 4.22, 0.56, n_teeth=56, bore_r=0.90).moved(Location((BARX, BARY, Z_BTB_BOT + 0.34)))
save_part(ratchet, "Ratchet_Wheel_0285_051", "sunburst_steel", group="winding", uv_mode="radial", part_code="0285_051")
with BuildPart() as rgr:
    with BuildSketch(Plane.XY.offset(Z_BTB_BOT + 0.89)):
        with Locations((BARX, BARY)):
            Circle(3.22)
            Circle(3.04, mode=Mode.SUBTRACT)
    extrude(amount=0.05)
save_part(rgr.part, "Ratchet_Turned_Groove", "dark_race", group="winding")
add_slotted_screw(BARX, BARY, Z_BTB_BOT + 0.98, "Ratchet_Wheel_Screw_0012_919", head_r=1.35, head_h=0.46, slot_w=0.30, slot_rot=48, group="winding", part_code="0012_919", shank_len=1.08)

# First Reduction Wheel (0511 010) cleanly pocketed at (-1.35, +6.65) + eccentric cam + long pinion shaft (Page 14 *4!)
frw = make_gear(2.68, 2.38, 0.44, n_teeth=44, bore_r=0.62).moved(Location((RX, RY, Z_BTB_BOT + 0.48)))
save_part(frw, "First_Reduction_Wheel_0511_010", "sunburst_steel", group="auto_train", uv_mode="radial", part_code="0511_010")
make_pinion_arbor(RX, RY, Z_BTB_BOT - 0.65, Z_BTB_BOT + 1.24, Z_BTB_BOT + 0.02, 0.44, 0.72, 0.54, n_leaves=10, shaft_r=0.34, pivot_r=0.16, name="First_Reduction_Eccentric_Pinion", group="auto_train", part_code="0511_010")
# Eccentric drive cam boss on top of 0511 010 that drives Magic Lever Pawl (0831 183)!
with BuildPart() as ecc:
    with BuildSketch(Plane.XY.offset(Z_BTB_BOT + 0.90)):
        with Locations((RX + 0.42, RY - 0.28)):
            Circle(0.64)
            Circle(0.22, mode=Mode.SUBTRACT)
    extrude(amount=0.22)
save_part(ecc.part, "First_Reduction_Eccentric_Cam", "polished_steel", group="auto_train", part_code="0511_010")

# Seiko Magic Lever / Pawl Lever (0831 183 — authentic twin-prong V-fork from Page 10 & 14!)
with BuildPart() as pawl:
    with BuildSketch(Plane.XY.offset(Z_BTB_BOT + 0.96)):
        with Locations((RX + 1.8, RY - 2.0)):
            Circle(0.70)
        with Locations((RX + 0.55, RY - 0.55)):
            SlotOverall(3.5, 0.38, rotation=46)
        with Locations((RX + 2.35, RY - 0.25)):
            SlotOverall(3.5, 0.38, rotation=-68)
    extrude(amount=0.18)
save_part(pawl.part, "Magic_Lever_Pawl_0831_183", "brushed_steel_alt", group="auto_train", part_code="0831_183")

# REAL tiny Reduction Wheel Holder C-Clip (0836 002, Page 10 & Page 14 *4 — snaps onto 0511 010 shaft!)
add_c_clip(RX, RY, Z_BTB_BOT + 1.15, outer_r=0.88, inner_r=0.40, thickness=0.12, gap_deg=72, rot_deg=35, name="Reduction_Wheel_C_Clip_0836_002", group="clips", part_code="0836_002")

# Second Reduction Wheel & Pinion (0514 183, Page 9!) + concentric steel pinion!
srw = make_gear(2.48, 2.18, 0.36, n_teeth=36, bore_r=0.50).moved(Location((SR2X, SR2Y, Z_BTB_TOP + 0.04)))
save_part(srw, "Second_Reduction_Wheel_0514_183", "sunburst_steel_dark", group="auto_train", uv_mode="radial", part_code="0514_183")
make_pinion_arbor(SR2X, SR2Y, Z_BTB_BOT + 0.30, Z_ATB_TOP + 0.04, Z_BTB_TOP - 0.30, 0.34, 0.66, 0.48, n_leaves=9, shaft_r=0.28, pivot_r=0.14, name="Second_Reduction_Pinion_Arbor", group="auto_train", part_code="0514_183")

# ==============================================================================
# 5. AUTOMATIC TRAIN BRIDGE (0191 183) — EXACT BOOMERANG/SADDLE SHAPE
#    TRACED FROM TMI PAGE 9! Cleared above SRW (Z_ATB_BOT=3.29 > 3.26) & FRW!
# ==============================================================================
atb_pts = [
    ( 1.2,  6.8), ( 3.4,  6.8), ( 6.8,  5.6), ( 8.8,  3.8), ( 8.0,  1.4),
    ( 5.0,  0.2), ( 2.6, -1.8), ( 1.0, -2.2), (-0.6, -0.8), ( 1.2,  1.0),
    ( 2.2,  2.8), ( 1.0,  4.8),
]
atb_screws = [
    (2.45, 5.95,  30.0, "Auto_Bridge_Screw_1_0012_354"),
    (7.40, 3.60, -40.0, "Auto_Bridge_Screw_2_0012_354"),
]
atb = make_smooth_closed_solid(
    atb_pts, Z_ATB_BOT, H_ATB,
    countersinks=[
        *[(sx, sy, 0.92, 0.18) for (sx, sy, _, _) in atb_screws],
        (SR2X, SR2Y, 0.65, 0.16),
        (5.4, 0.8, 0.48, 0.14),   # Steady pin dimple
        (1.6, -1.8, 0.48, 0.14),  # Steady pin dimple
    ],
    bevel=0.07
)
save_part(atb, "Automatic_Train_Bridge_0191_183", "brushed_steel_alt", group="auto_bridge", part_code="0191_183")
for (sx, sy, rot, nm) in atb_screws:
    add_slotted_screw(sx, sy, Z_ATB_TOP + 0.04, nm, head_r=0.72, head_h=0.32, slot_w=0.18, slot_rot=rot, group="auto_bridge", part_code="0012_354", shank_len=0.92)

# ==============================================================================
# 6. BALANCE COMPLETE (30-1 / 0310 183) + BALANCE BRIDGE (0173 353)
#    HONEST NH35A: smooth beveled annular glucydur-style rim (NO timing screws!)
#    + stepped underside poising shelf, staff arbor, roller table + ruby impulse
#    pin, collet, 10-turn delicate blued hairspring + outer stud leg + curb pins,
#    and REAL 3-tab open Diashock retaining lyre spring clip (30-2)!
# ==============================================================================
with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_MAIN - 0.18)):
        with Locations((BX, BY)):
            Circle(4.65)
            Circle(3.92, mode=Mode.SUBTRACT)
            for s in range(3):
                Rectangle(8.2, 0.38, rotation=s * 120.0 + 18.0)
            Circle(0.86)
    extrude(amount=0.46)
    # Stepped chamfered outer/inner poise bevel ledge on top face of rim
    with BuildSketch(Plane.XY.offset(H_MAIN + 0.22)):
        with Locations((BX, BY)):
            Circle(4.48)
            Circle(4.06, mode=Mode.SUBTRACT)
    extrude(amount=0.06)
    te = [e for e in bw.edges() if abs(e.bounding_box().min.Z - (H_MAIN + 0.28)) < 0.02]
    if te:
        try:
            chamfer(te, length=0.04)
        except Exception:
            pass
save_part(bw.part, "Balance_Wheel_Gold_0310_183", "warm_gold", group="balance", part_code="0310_183")

# Full vertical balance staff arbor + tapered pivots (connects dial-side shock setting -> Diashock cap jewel!)
with BuildPart() as b_staff:
    with BuildSketch(Plane.XY.offset(H_MAIN - 0.72)):
        with Locations((BX, BY)):
            Circle(0.16)
    extrude(amount=2.66)
    with BuildSketch(Plane.XY.offset(H_MAIN - 0.28)):
        with Locations((BX, BY)):
            Circle(0.46)
    extrude(amount=0.72)
save_part(b_staff.part, "Balance_Staff_Arbor", "polished_steel", group="balance", part_code="30-1")

# Lower impulse roller table + crimson ruby impulse pin!
with BuildPart() as b_roll:
    with BuildSketch(Plane.XY.offset(H_MAIN - 0.48)):
        with Locations((BX, BY)):
            Circle(0.95)
            Circle(0.32, mode=Mode.SUBTRACT)
    extrude(amount=0.22)
save_part(b_roll.part, "Balance_Roller_Table", "polished_steel", group="balance", part_code="30-1")
with BuildPart() as imp_pin:
    with BuildSketch(Plane.XY.offset(H_MAIN - 0.54)):
        with Locations((BX + 0.62, BY - 0.34)):
            Circle(0.14)
    extrude(amount=0.22)
save_part(imp_pin.part, "Balance_Impulse_Jewel_Ruby", "ruby_jewel", group="balance", part_code="30-1")

# Hairspring Collet (split steel collar pinning inner coil to balance staff!)
with BuildPart() as collet:
    with BuildSketch(Plane.XY.offset(H_MAIN + 0.28)):
        with Locations((BX, BY)):
            Circle(0.90)
            Circle(0.44, mode=Mode.SUBTRACT)
    extrude(amount=0.20)
save_part(collet.part, "Hairspring_Collet_Steel", "polished_steel", group="balance", part_code="30-1")

# Delicate 10-turn flat spiral blued hairspring + outer terminal leg sweeping to stud block!
add_spiral_hairspring(BX, BY, H_MAIN + 0.32, turns=10.0, r_start=0.88, r_end=2.76, ribbon_w=0.056, h=0.14)
with BuildPart() as hs_leg:
    with BuildSketch(Plane.XY.offset(H_MAIN + 0.32)):
        with Locations((BX - 1.72, BY - 2.95)):
            SlotOverall(1.35, 0.08, rotation=60)
        with Locations((BX - 2.40, BY - 0.02)):
            SlotOverall(1.45, 0.08, rotation=0)
    extrude(amount=0.14)
save_part(hs_leg.part, "Hairspring_Terminal_Leg", "polished_steel", group="balance", part_code="30-1")

# Steel Hairspring Stud Block pinned cleanly under Stud_Support_Arm!
with BuildPart() as hs_stud:
    with BuildSketch(Plane.XY.offset(H_MAIN + 0.30)):
        with Locations((BX - 3.05, BY)):
            Rectangle(0.46, 0.42)
    extrude(amount=0.42)
save_part(hs_stud.part, "Hairspring_Stud_Block", "polished_steel", group="balance_cock", part_code="30-1")

# Exact flared NH35A Balance Bridge (0173 353) traced from grid_p15_full.png & crop_p17_balance.png!
bbc_pts = [
    (-9.0,  1.2), (-9.8,  3.4), (-10.4,  6.0), (-9.8,  8.6), (-7.2,  9.3),
    (-5.0,  8.5), ( -3.8,  6.4), ( -4.2,  3.8), (-4.7,  1.4), (-5.2, -0.5),
    (-6.0, -1.8), ( -7.6, -1.9), ( -8.7, -0.8),
]
bbc = make_smooth_closed_solid(
    bbc_pts, Z_BBC_BOT, H_BBC,
    countersinks=[
        (BSX, BSY, 1.18, 0.28),          # Balance bridge screw pocket (0012 100)
        (BX,  BY,  1.52, 0.20),          # Diashock recess
        (-3.6, 3.6, 0.48, 0.20),         # Guide pin notch area (Page 15!)
    ],
    bevel=0.11
)
save_part(bbc, "Balance_Bridge_0173_353", "brushed_steel_cock", group="balance_cock", part_code="0173_353")

# Exact engraved "+", "-", and 3 index tick marks from Page 15 & Page 17!
with BuildPart() as eng:
    with BuildSketch(Plane.XY.offset(Z_BBC_TOP + 0.005)):
        # "+" mark at (-8.5, +4.4)
        with Locations((-8.45, 4.35)):
            Rectangle(0.82, 0.14)
            Rectangle(0.14, 0.82)
        # "-" mark at (-5.6, +4.1)
        with Locations((-5.75, 4.10)):
            Rectangle(0.78, 0.14)
        # 3 crisp regulator index tick marks
        for ang_deg, r_t in [(116, 3.15), (90, 3.22), (64, 3.15)]:
            rad = math.radians(ang_deg)
            with Locations((BX + r_t * math.cos(rad), BY + r_t * math.sin(rad))):
                Rectangle(0.12, 0.72, rotation=ang_deg - 90)
    extrude(amount=0.05)
save_part(eng.part, "Balance_Bridge_Engraving", "dark_slot", group="balance_cock", part_code="0173_353")

# Authentic blue/steel Regulator Ring with notch & pointer arm (Page 17 blue part!)
with BuildPart() as reg_ring:
    with BuildSketch(Plane.XY.offset(Z_BBC_TOP + 0.02)):
        with Locations((BX, BY)):
            Polygon(*add_sector_arc_pts(1.38, 1.88, -110, 215, 40), align=None)
        # Regulator pointer arm extending down-right (towards ~-118°)
        with Locations((BX - 1.15, BY - 2.05)):
            SlotOverall(2.5, 0.62, rotation=60)
    extrude(amount=0.18)
save_part(reg_ring.part, "Regulator_Ring_Arm", "polished_steel", group="balance_cock", part_code="0173_353")

# Stud Support arm sticking straight LEFT (-X) at 9 o'clock (Page 15 & Page 17 grey part!)
with BuildPart() as stud_arm:
    with BuildSketch(Plane.XY.offset(Z_BBC_TOP + 0.02)):
        with Locations((BX - 2.25, BY)):
            SlotOverall(2.2, 0.96, rotation=0)
    extrude(amount=0.16)
save_part(stud_arm.part, "Stud_Support_Arm", "brushed_steel_alt", group="balance_cock", part_code="0173_353")

# Brass regulator pin tip (Page 17 yellow part!) + twin tiny steel curb pins clamping hairspring!
with BuildPart() as reg_pin:
    with BuildSketch(Plane.XY.offset(Z_BBC_TOP + 0.14)):
        with Locations((BX - 1.72, BY - 3.00)):
            Circle(0.36)
    extrude(amount=0.12)
save_part(reg_pin.part, "Regulator_Pin_Brass", "warm_gold", group="balance_cock", part_code="0173_353")
with BuildPart() as curb:
    for dx_p, dy_p in [(-0.08, 0.08), (0.08, -0.08)]:
        with BuildSketch(Plane.XY.offset(H_MAIN + 0.28)):
            with Locations((BX - 1.72 + dx_p, BY - 3.00 + dy_p)):
                Circle(0.055)
        extrude(amount=Z_BBC_TOP - H_MAIN - 0.12)
save_part(curb.part, "Regulator_Curb_Pins", "polished_steel", group="balance_cock", part_code="0173_353")

# Authentic Diashock ruby + gold chaton + REAL 3-tab open horseshoe retaining lyre spring clip (30-2)!
add_jewel(BX, BY, Z_BBC_TOP + 0.24, "Diashock_Cap_Jewel_30_3", outer_r=0.92, bore_r=0.18, h=0.38, chaton_mat="warm_gold", group="balance_cock", part_code="30-3")
with BuildPart() as lyre:
    with BuildSketch(Plane.XY.offset(Z_BBC_TOP + 0.26)):
        with Locations((BX, BY)):
            Polygon(*add_sector_arc_pts(0.95, 1.24, -148, 148, 42), align=None)
            # 3 authentic radial Seiko Diashock retention ears (hinge + twin lock prongs!)
            for tab_deg, tab_len, tab_w in [(0.0, 0.56, 0.34), (118.0, 0.44, 0.28), (-118.0, 0.44, 0.28)]:
                rad = math.radians(tab_deg)
                with Locations((1.22 * math.cos(rad), 1.22 * math.sin(rad))):
                    Rectangle(tab_len, tab_w, rotation=tab_deg)
    extrude(amount=0.07)
save_part(lyre.part, "Diashock_Lyre_Spring_30_2", "polished_steel", group="clips", part_code="30-2")
add_slotted_screw(BSX, BSY, Z_BBC_TOP + 0.04, "Balance_Bridge_Screw_0012_100", head_r=0.96, head_h=0.44, slot_w=0.22, slot_rot=-38, group="balance_cock", part_code="0012_100", shank_len=1.38)

# ==============================================================================
# 7. SEMI-SKELETONIZED 3-SPOKE OSCILLATING WEIGHT (matches user's preferred
#    cut-out style from hero_tmi_nh35a_ref.png so sculpted bridges, ratchet wheel,
#    reduction gears & jewels stay visibly gleaming THROUGH the rotor windows!)
# ==============================================================================
with BuildPart() as rot_hub:
    with BuildSketch(Plane.XY.offset(Z_ROT_BOT - 0.16)):
        Circle(3.75)
        Circle(1.38, mode=Mode.SUBTRACT)
    extrude(amount=0.98)
    with BuildSketch(Plane.XY.offset(Z_ROT_BOT + 0.56)):
        Circle(2.85)
        Circle(1.38, mode=Mode.SUBTRACT)
    extrude(amount=0.32, mode=Mode.SUBTRACT)
save_part(rot_hub.part, "Rotor_Bearing_Hub", "sunburst_steel", group="bearing", uv_mode="radial", part_code="23")

with BuildPart() as rot_race:
    with BuildSketch(Plane.XY.offset(Z_ROT_BOT + 0.56)):
        Circle(2.80)
        Circle(2.15, mode=Mode.SUBTRACT)
    extrude(amount=0.20)
save_part(rot_race.part, "Rotor_Bearing_Race_Dark", "dark_race", group="bearing", part_code="23")

with BuildPart() as rot_balls:
    for k in range(7):
        ang = k * (2.0 * math.pi / 7.0)
        with Locations((2.48 * math.cos(ang), 2.48 * math.sin(ang), Z_ROT_BOT + 0.72)):
            Sphere(0.24)
save_part(rot_balls.part, "Rotor_Bearing_Balls", "polished_steel", group="bearing", part_code="23")

# Central split-slot rotor bearing retaining collar
add_slotted_screw(0.0, 0.0, Z_ROT_BOT + 0.86, "Rotor_Center_Screw", head_r=1.82, head_h=0.46, slot_w=0.28, slot_rot=0, group="rotor_screw", part_code="23", shank_len=0.86)

# Sleek 3-spoke skeletonized oscillating weight spider (3 big open windows!)
with BuildPart() as rot_body:
    with BuildSketch(Plane.XY.offset(Z_ROT_BOT)):
        # Central collar ring (R = 3.70 .. 5.25 mm)
        Circle(5.25)
        # Inner structural web arc connecting the 3 radial spokes into the heavy outer rim
        Polygon(*add_sector_arc_pts(10.55, 11.65, -90, 90, 60), align=None)
        # 3 bold brushed radial spokes (-62°, +14°, +76° — crisp wide viewing windows!)
        for spoke_deg, sp_w in [(-62.0, 2.05), (14.0, 2.15), (76.0, 2.05)]:
            rad = math.radians(spoke_deg)
            with Locations((7.85 * math.cos(rad), 7.85 * math.sin(rad))):
                Rectangle(7.2, sp_w, rotation=spoke_deg)
        # Subtract inner bearing seat hole cleanly through the center!
        Circle(3.68, mode=Mode.SUBTRACT)
    extrude(amount=H_ROT_PLATE)
    te = [e for e in rot_body.edges() if abs(e.bounding_box().min.Z - Z_ROT_TOP) < 0.015]
    if te:
        try:
            chamfer(te, length=0.09)
        except Exception:
            pass
save_part(rot_body.part, "Oscillating_Weight_Body_23", "brushed_steel_rotor", group="rotor", uv_mode="planar", part_code="23")

# Heavy stepped outer tungsten/steel counterweight rim (wider radial band like hero ref!)
with BuildPart() as rot_rim:
    with BuildSketch(Plane.XY.offset(Z_ROT_BOT - 0.14)):
        Polygon(*add_sector_arc_pts(11.15, 13.52, -92, 92, 64), align=None)
    extrude(amount=0.84)
    te = [e for e in rot_rim.edges() if abs(e.bounding_box().min.Z - (Z_ROT_BOT + 0.70)) < 0.015]
    if te:
        try:
            chamfer(te, length=0.14)
        except Exception:
            pass
save_part(rot_rim.part, "Oscillating_Weight_Rim_23", "sunburst_steel_dark", group="rotor", uv_mode="radial", part_code="23")

# ==============================================================================
# 8. WINDING STEM (0351 200) & 18-FLUTE KNURLED STEEL CROWN at 3 o'clock (+X)
# ==============================================================================
Z_STEM = H_MAIN * 0.50
with BuildPart() as st:
    with BuildSketch(Plane.YZ.offset(R_PLATE - 2.6)):
        with Locations((0, Z_STEM)):
            Circle(0.60)
    extrude(amount=6.0)
save_part(st.part, "Winding_Stem_0351_200", "polished_steel", group="stem", part_code="0351_200")

crown = make_gear(2.58, 2.26, 2.62, n_teeth=18, bore_r=0.42).moved(Location((R_PLATE + 2.85, 0, Z_STEM), (0, 90, 0)))
save_part(crown, "Winding_Crown_Fluted", "brushed_steel_alt", group="crown")

# Write manifest
manifest_path = os.path.join(OUT_DIR, "manifest.json")
with open(manifest_path, "w") as f:
    json.dump(manifest, f, indent=2)

print(f"Exported OFFICIAL-BLUEPRINT TMI NH35A v5: {len(manifest)} named STL parts + manifest.json")

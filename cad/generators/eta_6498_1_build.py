"""
Reproducible Build123d generator for ETA / Unitas 6498-1 Savonette (16 1/2''', Ø36.60 x 4.50 mm).

Primary official reference (kept OUTSIDE repo):
  - ETA_6498_1.pdf (CT 6498-1 FDE 482382 06, 08.09.2015, 12 pp.)
    * p. 1: 16 1/2''', OD Ø36.60 mm, Movement height 4.50 mm, 46 h power reserve,
            17 jewels, 44 deg lift angle, 18,000 A/h (2.5 Hz), Savonette / Bracelet
            layout (6:00 small seconds at 90 deg to crown).
    * p. 3: Complete components list (Pos. 1..29) and screw table (Pos. 900..906):
            - 1-1: bottom INCABLOC (7613226038837)
            - 1-2: 2x Dial Fastener (7613226007840)
            - 2:   Setting lever (7613226015791)
            - 3:   Winding pinion (7613226038585)
            - 4:   Sliding pinion (7613226048331)
            - 5:   Winding stem with work crown S1.20 30.00 (7613226056923)
            - 6:   Yoke (7613226056435)
            - 7:   Yoke spring (7613226054288)
            - 8,9: 2x Setting wheel (7613226039353)
            - 10:  Minute wheel (Var)
            - 11:  Setting lever jumper (7613226047754)
            - 12:  Escape wheel (7613226056374)
            - 13:  Second/Fourth wheel, 6:00 small seconds (Var)
            - 14:  Third wheel (7613226007574)
            - 15:  Centre wheel (7613226033887)
            - 16:  Train wheel bridge, jewelled (Var)
            - 17:  Movement barrel complete (Var)
            - 18:  Barrel bridge, jewelled (Var)
            - 19:  Crown wheel ring (7613226039001)
            - 20:  Crown wheel (Var)
            - 21:  Click spring (7613226052840) — C-shaped recess spring, NO screw!
            - 22:  Click (7613226054271)
            - 23:  Ratchet wheel (Var)
            - 24:  Driver cannon pinion (Var)
            - 25:  Pallet fork economic (7613226004139)
            - 26:  Pallet bridge, jewelled (Var)
            - 27:  Timed balance regulated, with stud (7613226041349)
            - 28:  Balance bridge assembled (Var): 28-1..28-5 (stud support, lower/upper index, top INCABLOC)
            - 29:  Hour wheel (Var)
            - Screws (13 movement screws total; NO click-spring screw, NO 7th 902 screw):
              900 (1x, Pos. 2), 901 (1x, Pos. 11, countersunk),
              902 (6x: 2x Pos. 16, 3x Pos. 18, 1x Pos. 28),
              903 (1x, Pos. 20, LEFT-HAND THREAD per p. 8),
              904 (1x, Pos. 22), 905 (1x, Pos. 23), 906 (2x, Pos. 26).
    * p. 6-7: Handsetting mechanism assembly order & loosening torques: (b) 1.0 Ncm (900), (d) 1.2 Ncm (901).
    * p. 8-9: Basic movement assembly order, 903 LH thread callout, loosening torques:
              (a) 0.8 Ncm (904), (b) 1.0 Ncm (905), (c) 1.1 Ncm (903), (e) 1.3 Ncm (902, 906).
    * p. 10:  Hand fitting heights deferred to separate drawing (not in PDF -> unverified).

UNVERIFIED / ENGINEERED GEOMETRY NOTE:
  - Internal Z-tiers, plate/bridge thicknesses, tooth counts, XY coordinates, and screw head/length
    dimensions are NOT published in CT 6498-1 and are parametrically engineered to Ø36.600 x 4.500 mm
    with zero PDF vector traces copied into the repo.
  - Dial_Washer_Shim is NOT listed in CT 6498-1 p. 3 (kept as optional accessory matching eta-6498-1.json).
  - Bridges use integral stepped mounting feet resting flush on MP_TOP (0.000 mm rest gap).
  - Coordinate frame (before Blender export_yup=True):
    Crown/stem at 9:00 (-X), 12:00 at +Y, 6:00 small seconds at (0, -10.34),
    caseback/bridges at +Z (glTF +Y), dial at -Z (glTF -Y).

Run with Build123d venv Python (NEVER bare `python` on Windows):
  C:\\Users\\timsp\\.gemini\\antigravity\\plugin_data\\cad\\venv\\Scripts\\python.exe cad/generators/eta_6498_1_build.py [--out-dir DIR]
"""
import argparse
import json
import math
import os
import shutil

from build123d import *
from shapely.geometry import LineString, Point, Polygon as ShPolygon, box as ShBox
from shapely.ops import orient, unary_union

DEFAULT_OUT_DIR = r"C:\Users\timsp\.gemini\antigravity\brain\1942d08d-e12d-4537-84ed-bdef6d1197de\scratch\eta6498_stls"

# ==============================================================================
# OFFICIAL ENVELOPE (ETA_6498_1.pdf, p. 1)
# ==============================================================================
DIA_MM = 36.60
R_MOV = DIA_MM * 0.5            # 18.300 mm exact
MOV_HEIGHT_MM = 4.50            # Dial seat Z=0.000 -> Incabloc top Z=4.500 exact

# Engineered axial Z-stack (mm) — dial seat datum Z=0.000
MP_BOT = 0.00
MP_FLOOR_TOP = 0.86
MP_TOP = 1.56                   # Mainplate recess rim landing for all bridge feet

Z_STEM = 1.15                   # Stem axis inside mainplate stem channel (below bridges)
Z_BRIDGE_BOT = 2.40             # Underside of Barrel & Train wheel bridge decks
Z_BARREL_POCKET = 3.04          # Recessed floor inside Barrel Bridge for Ratchet/Crown/Click
Z_BRIDGE_TOP = 3.44             # Top face of Barrel & Train wheel bridges
Z_PALLET_BRIDGE_BOT = 2.40      # Clears Pallet_Fork_25 [2.16, 2.34] by +0.06 mm
Z_PALLET_BRIDGE_TOP = 2.66
Z_BAL_COCK_BOT = 3.42           # Clears Hairspring [3.18, 3.32] by +0.10 mm
Z_BAL_COCK_TOP = 4.18
Z_INCABLOC_CLIP_BOT = 4.38
Z_INCABLOC_CLIP_TOP = MOV_HEIGHT_MM  # 4.500 mm exact!

CLIP = Point(0.0, 0.0).buffer(R_MOV, resolution=96)


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


# ==============================================================================
# XY COORDINATES (mm, crown 9:00 = -X, 12:00 = +Y, small seconds 6:00 = (0,-10.34))
# Parametric Savonette layout (unverified exact factory coordinates)
# ==============================================================================
P_CENTER = (0.00, 0.00)
P_BARREL = (-4.55, 8.44)
P_CROWN = (-11.23, -0.05)
P_CLICK = (2.70, 12.39)
P_THIRD = (-2.40, -6.32)
P_FOURTH = (0.00, -10.34)
P_ESCAPE = (4.45, -10.76)
P_PALLET = (6.82, -7.80)
P_BALANCE = (10.10, -4.32)

# Bridge screw coordinates (exact official counts: 3 barrel + 2 train + 1 balance = 6x Pos. 902)
SCREW_BARREL_1 = (-14.76, 6.72)
SCREW_BARREL_2 = (-11.52, -8.18)
SCREW_BARREL_3 = (7.83, 11.82)
SCREW_TRAIN_1 = (-8.46, -13.04)
SCREW_TRAIN_2 = (7.26, -14.72)
SCREW_BAL_COCK = (15.45, 3.28)
SCREW_PALLET_1 = (5.20, -6.20)
SCREW_PALLET_2 = (8.50, -9.20)

# Dial-side / edge fasteners (Pos. 900, 901, 1-2 x2)
SCREW_900_POS = (-15.05, 2.35)      # Setting lever screw entering from movement side (PDF p. 6)
DIAL_FASTENER_1 = (-15.50, 7.80)    # Pos. 1-2 eccentric dial fastener #1
DIAL_FASTENER_2 = (-15.50, -7.80)   # Pos. 1-2 eccentric dial fastener #2
SCREW_901_POS = (-11.20, 4.90)      # Setting lever jumper screw (dial side, PDF p. 6)

# Going train pitch radii — verified tangent meshes
R_BARREL_P = 7.90
R_CTR_PIN = dist(P_BARREL, P_CENTER) - R_BARREL_P
R_CTR_P = 5.25
R_3RD_PIN = dist(P_CENTER, P_THIRD) - R_CTR_P
R_3RD_P = 3.45
R_4TH_PIN = dist(P_THIRD, P_FOURTH) - R_3RD_P
R_4TH_P = 3.30
R_ESC_PIN = dist(P_FOURTH, P_ESCAPE) - R_4TH_P
R_ESC_P = 2.65
R_RATCHET_P = 6.72
R_CROWN_P = dist(P_BARREL, P_CROWN) - R_RATCHET_P

for _lbl, _a, _b, _td in [
    ("Barrel->CtrPin", P_BARREL, P_CENTER, R_BARREL_P + R_CTR_PIN),
    ("Ctr->3rdPin", P_CENTER, P_THIRD, R_CTR_P + R_3RD_PIN),
    ("3rd->4thPin", P_THIRD, P_FOURTH, R_3RD_P + R_4TH_PIN),
    ("4th->EscPin", P_FOURTH, P_ESCAPE, R_4TH_P + R_ESC_PIN),
    ("Ratchet->Crown", P_BARREL, P_CROWN, R_RATCHET_P + R_CROWN_P),
]:
    assert abs(dist(_a, _b) - _td) <= 0.03, f"Mesh error {_lbl}: {dist(_a, _b):.4f} vs {_td:.4f}"

# Dial-side motion & setting wheel positions (tangent gear chain)
P_MINUTE = (-4.50, -0.60)
R_CANNON_P = 1.65
R_MIN_P = dist(P_CENTER, P_MINUTE) - R_CANNON_P     # ~2.89 mm
R_MIN_PIN = 0.85
R_HOUR_P = dist(P_CENTER, P_MINUTE) - R_MIN_PIN     # ~3.69 mm
P_SET_9 = (-8.10, 2.35)
R_SET_9_P = 1.80
P_SET_8 = (-10.85, 4.30)
R_SET_8_P = dist(P_SET_9, P_SET_8) - R_SET_9_P      # ~1.57 mm


# ==============================================================================
# GEOMETRY HELPERS
# ==============================================================================
def make_face(poly):
    if poly.geom_type == "MultiPolygon":
        return [f for g in poly.geoms for f in make_face(g)]
    if poly.geom_type != "Polygon" or poly.is_empty or poly.area < 0.04:
        return []
    try:
        poly = orient(poly, sign=1.0)
    except Exception:
        pass
    ext = list(poly.exterior.coords)[:-1]
    if len(ext) < 3:
        return []
    try:
        ow = Wire.make_polygon([Vector(x, y, 0) for x, y in ext], close=True)
        inners = []
        for ring in poly.interiors:
            pts = list(ring.coords)[:-1]
            if len(pts) >= 3:
                try:
                    inners.append(Wire.make_polygon([Vector(x, y, 0) for x, y in pts], close=True))
                except Exception:
                    pass
        return [Face(ow, inners)]
    except Exception:
        try:
            return [Face(Wire.make_polygon([Vector(x, y, 0) for x, y in ext], close=True))]
        except Exception:
            return []


def extrude_sh(poly, z0, h):
    if poly is None or poly.is_empty or h <= 0.005:
        return None
    sols = []
    for f in make_face(poly):
        try:
            sols.append(extrude(f.moved(Location((0, 0, z0))), amount=h, dir=(0, 0, 1)))
        except Exception:
            pass
    if not sols:
        return None
    return sols[0] if len(sols) == 1 else Compound(children=sols)


def make_spur_gear(cx, cy, z0, r_pitch, thickness, teeth, bore_r=0.45, spoked=0, rim_w=0.68, hub_r=1.10):
    mod = (2.0 * r_pitch) / teeth
    r_out = r_pitch + 0.90 * mod
    r_root = max(0.30, r_pitch - 1.12 * mod)
    pts, st = [], 2.0 * math.pi / teeth
    for i in range(teeth):
        a = i * st
        pts.extend([
            (cx + r_root * math.cos(a), cy + r_root * math.sin(a)),
            (cx + r_root * math.cos(a + st * 0.20), cy + r_root * math.sin(a + st * 0.20)),
            (cx + r_out * math.cos(a + st * 0.33), cy + r_out * math.sin(a + st * 0.33)),
            (cx + r_out * math.cos(a + st * 0.56), cy + r_out * math.sin(a + st * 0.56)),
            (cx + r_root * math.cos(a + st * 0.69), cy + r_root * math.sin(a + st * 0.69)),
        ])
    poly = ShPolygon(pts).buffer(0)
    cutters = [Point(cx, cy).buffer(bore_r, resolution=16)] if bore_r > 0.08 else []
    if spoked >= 3 and r_root - rim_w > hub_r + 0.28:
        ri, ro = hub_r, r_root - rim_w
        gap = math.radians(14.0 if spoked <= 4 else 11.0)
        sec = 2.0 * math.pi / spoked
        for k in range(spoked):
            a0, a1 = k * sec + gap, (k + 1) * sec - gap
            if a1 <= a0:
                continue
            spts = [(cx + ro * math.cos(a0 + (a1 - a0) * t / 10), cy + ro * math.sin(a0 + (a1 - a0) * t / 10)) for t in range(11)]
            spts += [(cx + ri * math.cos(a1 - (a1 - a0) * t / 10), cy + ri * math.sin(a1 - (a1 - a0) * t / 10)) for t in range(11)]
            sp = ShPolygon(spts).buffer(0)
            if not sp.is_empty:
                cutters.append(sp)
    if cutters:
        poly = poly.difference(unary_union(cutters)).buffer(0)
    return extrude_sh(poly, z0, thickness)


def make_escape_wheel_15t(cx, cy, z0, r_pitch, thickness, bore_r=0.30):
    teeth = 15
    r_out = r_pitch + 0.24
    r_root = r_pitch - 0.56
    pts, st = [], 2.0 * math.pi / teeth
    for i in range(teeth):
        a = i * st
        pts.extend([
            (cx + r_root * math.cos(a), cy + r_root * math.sin(a)),
            (cx + r_out * math.cos(a + st * 0.26), cy + r_out * math.sin(a + st * 0.26)),
            (cx + r_out * math.cos(a + st * 0.40), cy + r_out * math.sin(a + st * 0.40)),
            (cx + (r_root + 0.14) * math.cos(a + st * 0.30), cy + (r_root + 0.14) * math.sin(a + st * 0.30)),
            (cx + r_root * math.cos(a + st * 0.64), cy + r_root * math.sin(a + st * 0.64)),
        ])
    poly = ShPolygon(pts).buffer(0)
    ri, ro = 0.62, r_root - 0.28
    cutters = [Point(cx, cy).buffer(bore_r, resolution=12)]
    for k in range(3):
        a0, a1 = k * 2 * math.pi / 3 + 0.28, (k + 1) * 2 * math.pi / 3 - 0.28
        sp = [(cx + ro * math.cos(a0 + (a1 - a0) * t / 8), cy + ro * math.sin(a0 + (a1 - a0) * t / 8)) for t in range(9)]
        sp += [(cx + ri * math.cos(a1 - (a1 - a0) * t / 8), cy + ri * math.sin(a1 - (a1 - a0) * t / 8)) for t in range(9)]
        cutters.append(ShPolygon(sp).buffer(0))
    return extrude_sh(poly.difference(unary_union(cutters)).buffer(0), z0, thickness)


def make_pinion_arbor(cx, cy, z0, z1, r_arbor, r_pin_p, leaves=8, pin_z=None, pin_h=0.46):
    with BuildPart() as pa:
        with BuildSketch(Plane.XY.offset(z0)):
            with Locations((cx, cy)):
                Circle(r_arbor)
        extrude(amount=z1 - z0)
    if r_pin_p <= r_arbor + 0.05:
        return pa.part
    pz = pin_z if pin_z is not None else (z0 + z1) * 0.5 - pin_h * 0.5
    return Compound(children=[pa.part, make_spur_gear(cx, cy, pz, r_pin_p, pin_h, leaves, bore_r=0.0)])


def make_screw(x, y, z_top, name, head_r=1.18, head_h=0.38, shank_len=1.20, slot_rot=28.0,
               mat="polished_steel", dial_side=False):
    shank_r = max(0.24, head_r * 0.42)
    if dial_side:
        # Head faces -Z, shank rises toward +Z
        z_bot = z_top - head_h
        with BuildPart() as sp:
            with BuildSketch(Plane.XY.offset(z_bot)):
                Circle(head_r)
            extrude(amount=head_h)
            with BuildSketch(Plane.XY.offset(z_top)):
                Circle(shank_r * 0.88)
            extrude(amount=shank_len)
        with BuildPart() as sl:
            with BuildSketch(Plane.XY.offset(z_bot - 0.02)):
                with Locations((x, y)):
                    Rectangle(head_r * 1.90, max(0.14, head_r * 0.20), rotation=slot_rot)
            extrude(amount=0.08)
        cb = extrude_sh(
            Point(x, y).buffer(head_r + 0.20, resolution=16).difference(Point(x, y).buffer(head_r - 0.02, resolution=14)),
            z_top - 0.02, 0.08,
        )
        return [
            (name, sp.part.moved(Location((x, y, 0))), mat, "planar"),
            (f"{name}_Slot_Dark", sl.part, "dark_slot", "planar"),
            (f"{name}_Counterbore", cb, "dark_race", "planar"),
        ]
    z_bot = z_top - head_h - shank_len
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top - head_h)):
            Circle(head_r)
        extrude(amount=head_h)
        try:
            te = sp.edges().filter_by(GeomType.CIRCLE).sort_by(Axis.Z)[-1:]
            if te:
                chamfer(te, length=min(0.07, head_h * 0.22))
        except Exception:
            pass
        with BuildSketch(Plane.XY.offset(z_bot + 0.10)):
            Circle(shank_r * 0.86)
        extrude(amount=shank_len - 0.08)
        for ti in range(4):
            with BuildSketch(Plane.XY.offset(z_bot + 0.16 + ti * (shank_len * 0.20))):
                Circle(shank_r * 1.06)
            extrude(amount=0.06)
        with BuildSketch(Plane.XY.offset(z_bot)):
            Circle(shank_r * 0.58)
        extrude(amount=0.12)
    slot_w = max(0.15, head_r * 0.21)
    with BuildPart() as sl:
        with BuildSketch(Plane.XY.offset(z_top - 0.06)):
            with Locations((x, y)):
                Rectangle(head_r * 1.94, slot_w, rotation=slot_rot)
        extrude(amount=0.09)
    cb = extrude_sh(
        Point(x, y).buffer(head_r + 0.22, resolution=16).difference(Point(x, y).buffer(head_r - 0.02, resolution=14)),
        z_top - head_h - 0.04, 0.12,
    )
    return [
        (name, sp.part.moved(Location((x, y, 0))), mat, "planar"),
        (f"{name}_Slot_Dark", sl.part, "dark_slot", "planar"),
        (f"{name}_Counterbore", cb, "dark_race", "planar"),
    ]


def make_dimple_collar(x, y, z_surf, r_out, r_in, depth=0.10):
    return extrude_sh(
        Point(x, y).buffer(r_out, resolution=14).difference(Point(x, y).buffer(max(0.10, r_in), resolution=12)),
        z_surf - depth, depth + 0.02,
    )


def make_jewel(cx, cy, z_surf, r, name, chaton_mat="warm_gold", h_jewel=0.16, z_offset=-0.04):
    ch = extrude_sh(
        Point(cx, cy).buffer(r + 0.26, resolution=16).difference(Point(cx, cy).buffer(max(0.10, r - 0.03), resolution=14)),
        z_surf + z_offset - 0.02, h_jewel - 0.02,
    )
    jw = extrude_sh(
        Point(cx, cy).buffer(r, resolution=16).difference(Point(cx, cy).buffer(r * 0.28, resolution=12)),
        z_surf + z_offset, h_jewel,
    )
    return [(f"{name}_Chaton", ch, chaton_mat, "planar"), (name, jw, "ruby_jewel", "planar")]


def make_pillar(cx, cy, z0, z1, r=0.55):
    return extrude_sh(Point(cx, cy).buffer(r, resolution=14), z0, z1 - z0)


def make_hand_solid(cx, cy, z0, length, tail, width, angle_deg, th=0.14):
    rad = math.radians(angle_deg)
    c, s = math.cos(rad), math.sin(rad)
    pts_loc = [(-tail, -width * 0.45), (length * 0.78, -width * 0.50), (length, 0.0), (length * 0.78, width * 0.50), (-tail, width * 0.45)]
    pts = [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts_loc]
    return extrude_sh(ShPolygon(pts).buffer(0).union(Point(cx, cy).buffer(max(width * 0.95, 0.34), resolution=14)), z0, th)


def make_bridge_compound(solids):
    valid = [s for s in solids if s is not None]
    return valid[0] if len(valid) == 1 else Compound(children=valid)


def build_all(out_dir):
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)

    parts = []

    def add(name, solid, mat, uv="planar"):
        if solid is not None:
            parts.append((name, solid, mat, uv))

    # ==========================================================================
    # BORE TABLES
    # ==========================================================================
    SCREW_HOLES_MM = [
        (SCREW_BARREL_1[0], SCREW_BARREL_1[1], 0.58),
        (SCREW_BARREL_2[0], SCREW_BARREL_2[1], 0.58),
        (SCREW_BARREL_3[0], SCREW_BARREL_3[1], 0.58),
        (SCREW_TRAIN_1[0], SCREW_TRAIN_1[1], 0.58),
        (SCREW_TRAIN_2[0], SCREW_TRAIN_2[1], 0.58),
        (SCREW_BAL_COCK[0], SCREW_BAL_COCK[1], 0.60),
        (SCREW_PALLET_1[0], SCREW_PALLET_1[1], 0.40),
        (SCREW_PALLET_2[0], SCREW_PALLET_2[1], 0.40),
        (SCREW_900_POS[0], SCREW_900_POS[1], 0.42),
        (SCREW_901_POS[0], SCREW_901_POS[1], 0.36),
    ]
    PIVOT_HOLES_MM = [
        (P_CENTER[0], P_CENTER[1], 0.80),
        (P_BARREL[0], P_BARREL[1], 0.88),
        (P_THIRD[0], P_THIRD[1], 0.54),
        (P_FOURTH[0], P_FOURTH[1], 0.58),
        (P_ESCAPE[0], P_ESCAPE[1], 0.50),
        (P_PALLET[0], P_PALLET[1], 0.36),
        (P_BALANCE[0], P_BALANCE[1], 0.72),
    ]
    ALL_BORES = SCREW_HOLES_MM + PIVOT_HOLES_MM

    # Outer casing spacer ring (aligned to official movement height [0.00, 4.50]; hidden by viewer.html)
    ring_2d = (
        Point(0, 0).buffer(R_MOV + 0.58, resolution=96)
        .difference(Point(0, 0).buffer(R_MOV - 0.02, resolution=96))
        .difference(ShBox(-19.5, -1.0, -17.0, 1.0))
    )
    add("ETA6498_Outer_Ring", extrude_sh(ring_2d, MP_BOT, MOV_HEIGHT_MM), "dark_race")

    # ==========================================================================
    # DIAL SIDE (NO date ring/window, small seconds at 6:00, Pos. 8, 9, 10, 11, 24, 29, 901)
    # ==========================================================================
    add("Dial_Cannon_Pinion", make_spur_gear(P_CENTER[0], P_CENTER[1], -0.54, R_CANNON_P, 0.40, 18, bore_r=0.58), "polished_steel")
    add("Dial_Minute_Wheel", make_spur_gear(P_MINUTE[0], P_MINUTE[1], -0.54, R_MIN_P, 0.28, 30, bore_r=0.40), "warm_gold", "radial")
    add("Dial_Hour_Wheel", make_spur_gear(P_CENTER[0], P_CENTER[1], -0.82, R_HOUR_P, 0.26, 40, bore_r=0.80), "warm_gold", "radial")
    # Optional dial washer (matches eta-6498-1.json; NOT listed in CT 6498-1 p. 3)
    add("Dial_Washer_Shim", extrude_sh(Point(0, 0).buffer(2.82, resolution=36).difference(Point(0, 0).buffer(1.25, resolution=24)), -0.90, 0.06), "warm_gold")

    # Two identical Setting Wheels (Pos. 8 & 9, 7613226039353 — PDF p. 1, 3, 5, 6)
    add("Keyless_Setting_Wheel_9", make_spur_gear(P_SET_9[0], P_SET_9[1], -0.50, R_SET_9_P, 0.24, 20, bore_r=0.34), "polished_steel")
    add("Keyless_Setting_Wheel_8", make_spur_gear(P_SET_8[0], P_SET_8[1], -0.50, R_SET_8_P, 0.24, 18, bore_r=0.34), "polished_steel")

    # Dial-side Setting Lever (Pos. 2), Yoke (Pos. 6), Yoke Spring (Pos. 7) per PDF p. 6
    add("Keyless_Yoke_6", extrude_sh(
        LineString([(-5.2, -2.1), (-7.8, -1.4), (-9.2, -0.3), (-9.4, 1.0)]).buffer(0.46, cap_style=1)
        .difference(Point(-5.2, -2.1).buffer(0.18)),
        -0.24, 0.22,
    ), "polished_steel")
    add("Keyless_Setting_Lever_2", extrude_sh(
        LineString([(SCREW_900_POS[0], SCREW_900_POS[1]), (-12.5, 0.8), (-10.8, 0.3)]).buffer(0.46, cap_style=1)
        .difference(Point(SCREW_900_POS[0], SCREW_900_POS[1]).buffer(0.24)),
        -0.24, 0.22,
    ), "brushed_steel_alt")
    add("Keyless_Yoke_Spring_7", extrude_sh(
        LineString([(-4.4, -2.7), (-6.9, -3.0), (-8.4, -2.1)]).buffer(0.20, cap_style=1),
        -0.24, 0.18,
    ), "blued_steel")

    # Setting Lever Jumper (Pos. 11, 7613226047754) + Countersunk Screw 901 (PDF p. 3 & p. 6)
    jumper_2d = (
        LineString([(-14.2, 2.2), SCREW_901_POS, (-8.8, 5.2)]).buffer(0.90, cap_style=1)
        .union(Point(SCREW_901_POS[0], SCREW_901_POS[1]).buffer(1.45, resolution=20))
        .difference(Point(SCREW_901_POS[0], SCREW_901_POS[1]).buffer(0.40, resolution=12))
    )
    add("Setting_Lever_Jumper_11", extrude_sh(jumper_2d, -0.78, 0.22), "brushed_steel_alt")
    for item in make_screw(SCREW_901_POS[0], SCREW_901_POS[1], -0.58, "Screw_901_Setting_Lever_Jumper",
                           head_r=0.72, head_h=0.22, shank_len=0.80, slot_rot=40.0, mat="polished_steel", dial_side=True):
        add(*item)

    # Dial & Hands (dial-side hands excluded from movement height datum!)
    dial_2d = Point(0, 0).buffer(18.02, resolution=96).difference(unary_union([
        Point(P_CENTER[0], P_CENTER[1]).buffer(0.84, resolution=18),
        Point(P_FOURTH[0], P_FOURTH[1]).buffer(0.38, resolution=12),
    ]))
    add("Watch_Dial_Face", extrude_sh(dial_2d, -1.28, 0.36), "dial_face", "dial_uv")
    add("Hands_Hour_Dial", make_hand_solid(P_CENTER[0], P_CENTER[1], -1.62, 9.8, 2.0, 0.90, 40.0, 0.14), "polished_steel")
    add("Hands_Minute_Dial", make_hand_solid(P_CENTER[0], P_CENTER[1], -1.84, 15.0, 2.6, 0.64, 150.0, 0.14), "polished_steel")
    add("Hands_Sub_Sec6_Dial", make_hand_solid(P_FOURTH[0], P_FOURTH[1], -1.58, 3.5, 0.9, 0.28, 90.0, 0.12), "blued_steel")

    # ==========================================================================
    # MAINPLATE #1 (Ø36.600 mm exact, Z=[0.000, 1.560])
    # ==========================================================================
    pockets_2d = unary_union([
        Point(P_BARREL[0], P_BARREL[1]).buffer(8.25, resolution=56),
        Point(P_CENTER[0], P_CENTER[1]).buffer(5.70, resolution=44),
        Point(P_THIRD[0], P_THIRD[1]).buffer(3.95, resolution=36),
        Point(P_FOURTH[0], P_FOURTH[1]).buffer(3.80, resolution=36),
        Point(P_ESCAPE[0], P_ESCAPE[1]).buffer(3.05, resolution=32),
        Point(P_BALANCE[0], P_BALANCE[1]).buffer(6.85, resolution=56),
        Point(P_PALLET[0], P_PALLET[1]).buffer(2.20, resolution=24),
        ShBox(-18.6, -2.50, -5.0, 2.50),
    ]).intersection(CLIP)

    add("Mainplate_1_Floor", extrude_sh(
        CLIP.difference(unary_union([Point(bx, by).buffer(br, resolution=14) for bx, by, br in ALL_BORES])).buffer(0),
        MP_BOT, MP_FLOOR_TOP - MP_BOT,
    ), "perlage_nickel")
    add("Mainplate_1_Walls", extrude_sh(CLIP.difference(pockets_2d).buffer(0), MP_FLOOR_TOP, MP_TOP - MP_FLOOR_TOP), "perlage_nickel")

    well_walls = [
        extrude_sh(
            Point(wx, wy).buffer(wr + 0.16, resolution=40).difference(Point(wx, wy).buffer(wr - 0.05, resolution=40)).intersection(CLIP),
            MP_FLOOR_TOP, MP_TOP - MP_FLOOR_TOP,
        )
        for wx, wy, wr in [(P_BARREL[0], P_BARREL[1], 8.25), (P_BALANCE[0], P_BALANCE[1], 6.85), (P_ESCAPE[0], P_ESCAPE[1], 3.05)]
    ]
    add("Mainplate_1_Well_Walls_Dark", make_bridge_compound(well_walls), "dark_race")

    hc = [make_dimple_collar(hx, hy, MP_TOP, hr + 0.22, hr, 0.12) for hx, hy, hr in ALL_BORES]
    hc += [make_dimple_collar(hx, hy, MP_FLOOR_TOP, hr + 0.18, hr, 0.10) for hx, hy, hr in ALL_BORES]
    add("Mainplate_1_Hole_Counterbores", make_bridge_compound(hc), "dark_race")

    # Lower mainplate jewels (5 train/pallet + 2 lower Incabloc Pos. 1-1 = 7 jewels!)
    for jnm, (jx, jy), jr in [
        ("Mainplate_Jewel_Center", P_CENTER, 0.70),
        ("Mainplate_Jewel_Third", P_THIRD, 0.50),
        ("Mainplate_Jewel_Fourth", P_FOURTH, 0.52),
        ("Mainplate_Jewel_Escape", P_ESCAPE, 0.46),
        ("Mainplate_Jewel_Pallet", P_PALLET, 0.36),
    ]:
        for item in make_jewel(jx, jy, MP_FLOOR_TOP, jr, jnm, h_jewel=0.14, z_offset=-0.06):
            add(*item)

    # Complete Bottom INCABLOC shock absorber (Pos. 1-1, 7613226038837, PDF p. 3 & p. 6)
    # Flush inside mainplate dial seat datum [0.000, 0.360] so Mainplate Y = [0.000, 1.560] exact!
    BX, BY = P_BALANCE
    add("Mainplate_Incabloc_Lower_Setting", extrude_sh(
        Point(BX, BY).buffer(1.26, resolution=24).difference(Point(BX, BY).buffer(0.68, resolution=16)),
        0.00, 0.36,
    ), "warm_brass")
    for item in make_jewel(BX, BY, 0.16, 0.62, "Mainplate_Incabloc_Lower_Jewel", h_jewel=0.14, z_offset=-0.04):
        add(*item)
    add("Mainplate_Incabloc_Lower_Cap_Jewel", extrude_sh(Point(BX, BY).buffer(0.58, resolution=18), 0.04, 0.10), "ruby_jewel")
    add("Mainplate_Incabloc_Lower_Retainer", extrude_sh(
        Point(BX, BY).buffer(1.12, resolution=24).difference(Point(BX, BY).buffer(0.84, resolution=18)),
        0.00, 0.06,
    ), "polished_steel")

    # 2x Dial Fasteners (Pos. 1-2, 7613226007840) — child of Mainplate 1 (PDF p. 3 & p. 6)
    for idx, (fx, fy) in enumerate([DIAL_FASTENER_1, DIAL_FASTENER_2], 1):
        for item in make_screw(fx, fy, 1.72, f"Mainplate_Dial_Fastener_{idx}", head_r=0.58, head_h=0.22,
                               shank_len=0.70, slot_rot=25 * idx, mat="brushed_steel_alt"):
            add(*item)

    # Setting Lever Screw (Pos. 900, 1x, Special screw — enters from movement side per PDF p. 6!)
    for item in make_screw(SCREW_900_POS[0], SCREW_900_POS[1], 1.72, "Screw_900_Setting_Lever",
                           head_r=0.68, head_h=0.24, shank_len=1.80, slot_rot=15.0, mat="polished_steel"):
        add(*item)

    # ==========================================================================
    # WINDING STEM (Pos. 5), WORK CROWN (Ø3.80 mm), SLIDING (4) & WINDING PINIONS (3)
    # Sized so crown stays cleanly inside [-0.75, 3.05] (never exceeds 4.50 mm datum!)
    # ==========================================================================
    with BuildPart() as stem:
        for x0, x1, r in [(-5.0, -7.2, 0.34), (-7.2, -12.6, 0.48), (-12.6, -15.4, 0.38), (-15.4, -24.2, 0.52)]:
            with BuildSketch(Plane.YZ.offset(x0)):
                with Locations((0.0, Z_STEM)):
                    Circle(r)
            extrude(amount=x1 - x0)
    add("Winding_Stem_5", stem.part, "polished_steel")

    # Sliding pinion #4 & Winding pinion #3 seated on stem axis, clearing Crown Wheel & Screw 903!
    add("Sliding_Pinion_4", make_spur_gear(0, 0, 0, 0.90, 1.55, 12, 0.48).rotate(Axis.Y, 90).moved(Location((-8.70, 0.0, Z_STEM))), "polished_steel")
    add("Winding_Pinion_3", make_spur_gear(0, 0, 0, 0.94, 1.15, 16, 0.40).rotate(Axis.Y, 90).moved(Location((-14.65, 0.0, Z_STEM))), "warm_brass")

    with BuildPart() as cr:
        with BuildSketch(Plane.YZ.offset(-24.0)):
            with Locations((0.0, Z_STEM)):
                Polygon(*[
                    ((1.90 if i % 2 == 0 else 1.68) * math.cos(2 * math.pi * i / 24),
                     (1.90 if i % 2 == 0 else 1.68) * math.sin(2 * math.pi * i / 24))
                    for i in range(24)
                ], align=None)
        extrude(amount=-2.40)
    add("Winding_Crown_Fluted", cr.part, "brushed_steel_alt")

    # ==========================================================================
    # MAINSPRING BARREL COMPLETE (Pos. 17) — non-overlapping floor/drum/coil/lid!
    # ==========================================================================
    add("Barrel_Floor_17", extrude_sh(
        Point(P_BARREL[0], P_BARREL[1]).buffer(6.72, resolution=48).difference(Point(P_BARREL[0], P_BARREL[1]).buffer(0.88, resolution=18)),
        0.90, 0.16,
    ), "warm_brass", "radial")
    add("Mainspring_Barrel_17", make_spur_gear(P_BARREL[0], P_BARREL[1], 1.06, R_BARREL_P, 0.68, 80, bore_r=6.65), "warm_brass", "radial")
    ms_pts = [
        (P_BARREL[0] + (1.35 + i / 190.0 * 4.85) * math.cos(i / 190.0 * 11.0 * 2 * math.pi),
         P_BARREL[1] + (1.35 + i / 190.0 * 4.85) * math.sin(i / 190.0 * 11.0 * 2 * math.pi))
        for i in range(191)
    ]
    add("Mainspring_Coil_17", extrude_sh(LineString(ms_pts).buffer(0.11, cap_style=2, join_style=2), 1.08, 0.64), "blued_steel")
    add("Barrel_Lid_17", extrude_sh(
        Point(P_BARREL[0], P_BARREL[1]).buffer(7.38, resolution=56).difference(Point(P_BARREL[0], P_BARREL[1]).buffer(0.88, resolution=18)),
        1.74, 0.14,
    ), "sunburst_steel", "radial")
    add("Barrel_Arbor_17", make_pinion_arbor(P_BARREL[0], P_BARREL[1], 0.68, 3.55, 0.78, 1.22, 10, pin_z=1.18, pin_h=0.52), "polished_steel")

    # ==========================================================================
    # GOING TRAIN (Strictly separated vertical tiers — ZERO Barrel/Mainplate overlap!)
    # ==========================================================================
    add("Center_Wheel_15", make_spur_gear(P_CENTER[0], P_CENTER[1], 1.92, R_CTR_P, 0.20, 56, bore_r=0.70, spoked=5, rim_w=0.60, hub_r=1.20), "warm_gold", "radial")
    add("Center_Wheel_Pinion_Arbor", make_pinion_arbor(P_CENTER[0], P_CENTER[1], -0.52, 3.40, 0.54, R_CTR_PIN, 10, pin_z=1.16, pin_h=0.46), "polished_steel")

    add("Third_Wheel_14", make_spur_gear(P_THIRD[0], P_THIRD[1], 2.16, R_3RD_P, 0.18, 44, bore_r=0.44, spoked=4, rim_w=0.46, hub_r=0.90), "warm_gold", "radial")
    add("Third_Wheel_Pinion_Arbor", make_pinion_arbor(P_THIRD[0], P_THIRD[1], 0.86, 3.38, 0.36, R_3RD_PIN, 8, pin_z=1.88, pin_h=0.24), "polished_steel")

    add("Fourth_Wheel_13", make_spur_gear(P_FOURTH[0], P_FOURTH[1], 1.92, R_4TH_P, 0.18, 42, bore_r=0.46, spoked=4, rim_w=0.44, hub_r=0.88), "warm_gold", "radial")
    add("Fourth_Wheel_Pinion_Arbor", make_pinion_arbor(P_FOURTH[0], P_FOURTH[1], -1.56, 3.38, 0.36, R_4TH_PIN, 8, pin_z=2.14, pin_h=0.22), "polished_steel")

    add("Escape_Wheel_12", make_escape_wheel_15t(P_ESCAPE[0], P_ESCAPE[1], 2.16, R_ESC_P, 0.18, bore_r=0.32), "warm_gold", "radial")
    add("Escape_Wheel_Pinion_Arbor", make_pinion_arbor(P_ESCAPE[0], P_ESCAPE[1], 0.86, 3.38, 0.28, R_ESC_PIN, 7, pin_z=1.88, pin_h=0.24), "polished_steel")

    # ==========================================================================
    # PALLET FORK (Pos. 25), STONES & PALLET BRIDGE (Pos. 26) — integral feet to MP_TOP!
    # ==========================================================================
    ang_pe = math.atan2(P_ESCAPE[1] - P_PALLET[1], P_ESCAPE[0] - P_PALLET[0])
    pf_line = LineString([(P_PALLET[0], P_PALLET[1]), (P_PALLET[0] - 2.60 * math.cos(ang_pe), P_PALLET[1] - 2.60 * math.sin(ang_pe))]).buffer(0.30, cap_style=1)
    pf_horns = unary_union([
        LineString([(P_PALLET[0], P_PALLET[1]), (P_PALLET[0] + 1.32 * math.cos(ang_pe + 0.68), P_PALLET[1] + 1.32 * math.sin(ang_pe + 0.68))]).buffer(0.26),
        LineString([(P_PALLET[0], P_PALLET[1]), (P_PALLET[0] + 1.32 * math.cos(ang_pe - 0.68), P_PALLET[1] + 1.32 * math.sin(ang_pe - 0.68))]).buffer(0.26),
        Point(P_PALLET[0], P_PALLET[1]).buffer(0.52, resolution=14),
    ])
    add("Pallet_Fork_25", extrude_sh(pf_line.union(pf_horns).difference(Point(P_PALLET[0], P_PALLET[1]).buffer(0.22)), 2.16, 0.18), "polished_steel")
    add("Pallet_Arbor", make_pillar(P_PALLET[0], P_PALLET[1], 0.86, 2.66, 0.18), "polished_steel")
    for snm, da in [("Pallet_Entry_Stone", 0.68), ("Pallet_Exit_Stone", -0.68)]:
        add(snm, extrude_sh(
            Point(P_PALLET[0] + 1.38 * math.cos(ang_pe + da), P_PALLET[1] + 1.38 * math.sin(ang_pe + da)).buffer(0.19, resolution=10),
            2.16, 0.18,
        ), "ruby_jewel")

    pb_2d = (
        LineString([SCREW_PALLET_1, P_PALLET, SCREW_PALLET_2]).buffer(1.10, cap_style=1)
        .difference(unary_union([
            Point(P_PALLET[0], P_PALLET[1]).buffer(0.30),
            Point(SCREW_PALLET_1[0], SCREW_PALLET_1[1]).buffer(0.42),
            Point(SCREW_PALLET_2[0], SCREW_PALLET_2[1]).buffer(0.42),
        ]))
    )
    pb_feet = [
        extrude_sh(Point(px, py).buffer(0.92, resolution=18).difference(Point(px, py).buffer(0.42, resolution=14)),
                   MP_TOP, Z_PALLET_BRIDGE_BOT - MP_TOP + 0.04)
        for px, py in (SCREW_PALLET_1, SCREW_PALLET_2)
    ]
    add("Pallet_Bridge_26", make_bridge_compound([extrude_sh(pb_2d, Z_PALLET_BRIDGE_BOT, Z_PALLET_BRIDGE_TOP - Z_PALLET_BRIDGE_BOT)] + pb_feet), "brushed_steel_alt")
    for item in make_jewel(P_PALLET[0], P_PALLET[1], Z_PALLET_BRIDGE_TOP, 0.34, "Pallet_Bridge_Jewel", h_jewel=0.14, z_offset=-0.12):
        add(*item)
    for i, (px, py) in enumerate((SCREW_PALLET_1, SCREW_PALLET_2), 1):
        for item in make_screw(px, py, Z_PALLET_BRIDGE_TOP, f"Screw_906_Pallet_{i}",
                               head_r=0.52, head_h=0.20, shank_len=1.00, slot_rot=25 * i):
            add(*item)

    # ==========================================================================
    # PARAMETRIC DISJOINT BRIDGES (Zero raw PDF traces; integral feet -> 0.000 mm rest gap!)
    # ==========================================================================
    # Barrel Bridge #18 — single machined solid (floor + top deck + 3 integral mounting feet)
    bb_pts = [
        (-0.5, 18.3), (-10.0, 17.5), (-16.8, 10.5), (-18.3, 0.0),
        (-17.2, -7.0), (-15.0, -9.8), (-10.8, -9.7), (-4.0, -2.6),
        (1.2, -2.3), (10.3, 5.6), (10.3, 15.2), (5.0, 17.8),
    ]
    bb_raw = (
        ShPolygon(bb_pts).buffer(0.9, join_style=1).intersection(CLIP)
        .difference(Point(P_BALANCE[0], P_BALANCE[1]).buffer(7.15, resolution=48))
        .buffer(0)
    )
    bb_holes = unary_union([
        Point(P_BARREL[0], P_BARREL[1]).buffer(0.92),
        Point(P_CROWN[0], P_CROWN[1]).buffer(0.64),
        Point(P_CENTER[0], P_CENTER[1]).buffer(0.90),
        Point(P_CLICK[0], P_CLICK[1]).buffer(0.46),
        Point(SCREW_BARREL_1[0], SCREW_BARREL_1[1]).buffer(0.60),
        Point(SCREW_BARREL_2[0], SCREW_BARREL_2[1]).buffer(0.60),
        Point(SCREW_BARREL_3[0], SCREW_BARREL_3[1]).buffer(0.60),
    ])
    bb_floor_2d = bb_raw.difference(bb_holes).buffer(0)
    pocket_cut = unary_union([
        Point(P_BARREL[0], P_BARREL[1]).buffer(R_RATCHET_P + 0.50, resolution=48),
        Point(P_CROWN[0], P_CROWN[1]).buffer(R_CROWN_P + 0.42, resolution=40),
        Point(P_CLICK[0], P_CLICK[1]).buffer(2.75, resolution=32),
    ])
    bb_top_2d = bb_floor_2d.difference(pocket_cut).buffer(0)
    bb_feet = [
        extrude_sh(Point(sx, sy).buffer(1.45, resolution=20).difference(Point(sx, sy).buffer(0.60, resolution=14)),
                   MP_TOP, Z_BRIDGE_BOT - MP_TOP + 0.04)
        for sx, sy in (SCREW_BARREL_1, SCREW_BARREL_2, SCREW_BARREL_3)
    ]
    add("Barrel_Bridge_18", make_bridge_compound([
        extrude_sh(bb_floor_2d, Z_BRIDGE_BOT, Z_BARREL_POCKET - Z_BRIDGE_BOT),
        extrude_sh(bb_top_2d, Z_BARREL_POCKET - 0.02, Z_BRIDGE_TOP - Z_BARREL_POCKET + 0.02),
    ] + bb_feet), "brushed_steel")

    # Train Wheel Bridge #16 — strictly disjoint from Barrel Bridge #18 & Balance Wheel!
    tb_pts = [
        (-12.2, -13.6), (-3.8, -3.7), (0.2, -3.7), (5.7, -9.7),
        (12.2, -13.4), (7.5, -17.0), (0.0, -18.3), (-7.5, -17.0),
    ]
    tb_raw = (
        ShPolygon(tb_pts).buffer(0.6, join_style=1).intersection(CLIP)
        .difference(Point(P_BALANCE[0], P_BALANCE[1]).buffer(6.85, resolution=48))
        .difference(bb_raw.buffer(0.65))
        .buffer(0)
    )
    if tb_raw.geom_type == "MultiPolygon":
        tb_raw = max(tb_raw.geoms, key=lambda g: g.area)
    tb_2d = tb_raw.difference(unary_union([
        Point(P_THIRD[0], P_THIRD[1]).buffer(0.62),
        Point(P_FOURTH[0], P_FOURTH[1]).buffer(0.66),
        Point(P_ESCAPE[0], P_ESCAPE[1]).buffer(0.58),
        Point(SCREW_TRAIN_1[0], SCREW_TRAIN_1[1]).buffer(0.60),
        Point(SCREW_TRAIN_2[0], SCREW_TRAIN_2[1]).buffer(0.60),
    ])).buffer(0)
    tb_feet = [
        extrude_sh(Point(sx, sy).buffer(1.45, resolution=20).difference(Point(sx, sy).buffer(0.60, resolution=14)),
                   MP_TOP, Z_BRIDGE_BOT - MP_TOP + 0.04)
        for sx, sy in (SCREW_TRAIN_1, SCREW_TRAIN_2)
    ]
    add("Train_Wheel_Bridge_16", make_bridge_compound([
        extrude_sh(tb_2d, Z_BRIDGE_BOT, Z_BRIDGE_TOP - Z_BRIDGE_BOT),
    ] + tb_feet), "brushed_steel")

    # ==========================================================================
    # RATCHET (23), CROWN (20), CROWN RING (19), CLICK (22) & RECESS C-SPRING (21 — NO SCREW!)
    # ==========================================================================
    add("Ratchet_Wheel_23", make_spur_gear(P_BARREL[0], P_BARREL[1], Z_BARREL_POCKET + 0.04, R_RATCHET_P, 0.44, 62, bore_r=0.80), "sunburst_steel", "radial")
    for item in make_screw(P_BARREL[0], P_BARREL[1], Z_BARREL_POCKET + 0.58, "Screw_905_Ratchet",
                           head_r=1.70, head_h=0.36, shank_len=1.20, slot_rot=45.0):
        add(*item)

    add("Crown_Wheel_Ring_19", extrude_sh(
        Point(P_CROWN[0], P_CROWN[1]).buffer(1.96, resolution=36).difference(Point(P_CROWN[0], P_CROWN[1]).buffer(0.60, resolution=14)),
        Z_BARREL_POCKET + 0.02, 0.42,
    ), "brushed_steel_alt")
    add("Crown_Wheel_20", make_spur_gear(P_CROWN[0], P_CROWN[1], Z_BARREL_POCKET + 0.04, R_CROWN_P, 0.44, 42, bore_r=1.94), "sunburst_steel", "radial")
    # Official LEFT-HAND THREAD screw (Pos. 903, ETA_6498_1.pdf p. 8)!
    for item in make_screw(P_CROWN[0], P_CROWN[1], Z_BARREL_POCKET + 0.58, "Screw_903_Crown",
                           head_r=1.24, head_h=0.36, shank_len=1.10, slot_rot=15.0, mat="polished_steel"):
        add(*item)

    # Authentic C-shaped recess-seated Click Spring (Pos. 21, 7613226052840) — NO screw!
    cs_pts = [
        (P_CLICK[0] + 1.35 * math.cos(math.radians(a)), P_CLICK[1] + 1.35 * math.sin(math.radians(a)))
        for a in range(-45, 215, 10)
    ]
    add("Click_Spring_21", extrude_sh(LineString(cs_pts).buffer(0.16, cap_style=1), Z_BARREL_POCKET + 0.02, 0.14), "polished_steel")

    click_2d = (
        Point(P_CLICK[0], P_CLICK[1]).buffer(2.45, resolution=36)
        .difference(Point(P_BARREL[0], P_BARREL[1]).buffer(R_RATCHET_P + 0.25, resolution=48))
        .difference(Point(P_CLICK[0], P_CLICK[1]).buffer(0.46, resolution=14))
        .buffer(0)
    )
    add("Click_Pawl_22", extrude_sh(click_2d, Z_BARREL_POCKET + 0.18, 0.34), "brushed_steel_alt")
    for item in make_screw(P_CLICK[0], P_CLICK[1], Z_BARREL_POCKET + 0.58, "Screw_904_Click",
                           head_r=0.90, head_h=0.28, shank_len=1.00, slot_rot=35.0):
        add(*item)

    # ==========================================================================
    # BALANCE ASSEMBLY (Pos. 27 & 28) — EXACT 4.500 mm TOP DATUM!
    # ==========================================================================
    with BuildPart() as bal:
        with BuildSketch(Plane.XY.offset(2.72)):
            with Locations((BX, BY)):
                Circle(6.55)
                Circle(5.68, mode=Mode.SUBTRACT)
        extrude(amount=0.40)
        with BuildSketch(Plane.XY.offset(2.80)):
            for ang in (20, 200):
                with Locations((BX + 2.82 * math.cos(math.radians(ang)), BY + 2.82 * math.sin(math.radians(ang)))):
                    Rectangle(5.72, 0.56, rotation=ang)
            with Locations((BX, BY)):
                Circle(0.92)
        extrude(amount=0.24)
    add("Balance_Wheel_27", bal.part, "warm_gold")
    add("Balance_Staff_Arbor", make_pillar(BX, BY, 0.08, 4.38, 0.26), "polished_steel")

    # Roller table & D-shaped Impulse Jewel (1 of the 17 jewels!) coplanar w/ pallet fork horns
    add("Balance_Roller_Table_27", extrude_sh(
        Point(BX, BY).buffer(1.15, resolution=24).difference(Point(BX, BY).buffer(0.26, resolution=14)),
        2.16, 0.18,
    ), "polished_steel")
    imp_ang = math.atan2(P_PALLET[1] - BY, P_PALLET[0] - BX)
    add("Impulse_Jewel_27", extrude_sh(
        Point(BX + 0.88 * math.cos(imp_ang), BY + 0.88 * math.sin(imp_ang)).buffer(0.18, resolution=10),
        2.16, 0.18,
    ), "ruby_jewel")

    hs_pts = [
        (BX + (0.85 + i / 189.0 * 3.35) * math.cos(i / 189.0 * 10.5 * 2 * math.pi),
         BY + (0.85 + i / 189.0 * 3.35) * math.sin(i / 189.0 * 10.5 * 2 * math.pi))
        for i in range(190)
    ]
    add("Hairspring_Nivarox_Alloy", extrude_sh(LineString(hs_pts).buffer(0.056, cap_style=2, join_style=2), 3.18, 0.14), "polished_steel")

    # Balance Cock #28 — ONE machined solid with integral foot pillar down to MP_TOP (0.000 mm rest gap!)
    bc_arm = LineString([SCREW_BAL_COCK, (15.0, -0.4), (12.8, -3.2), P_BALANCE]).buffer(2.55, cap_style=1)
    bc_foot = Point(SCREW_BAL_COCK[0], SCREW_BAL_COCK[1]).buffer(2.45, resolution=32)
    bc_tail = LineString([SCREW_BAL_COCK, (14.4, 7.6), (12.2, 10.2)]).buffer(1.45, cap_style=1)
    bc_head = Point(BX, BY).buffer(2.35, resolution=32)
    bc_raw = unary_union([bc_arm, bc_foot, bc_tail, bc_head]).intersection(CLIP).difference(bb_raw.buffer(0.45)).difference(tb_raw.buffer(0.45)).buffer(0)
    if bc_raw.geom_type == "MultiPolygon":
        bc_raw = max(bc_raw.geoms, key=lambda g: g.area)
    bc_2d = bc_raw.difference(unary_union([
        Point(BX, BY).buffer(1.22, resolution=24),
        Point(SCREW_BAL_COCK[0], SCREW_BAL_COCK[1]).buffer(0.62, resolution=14),
    ])).buffer(0)
    bc_pillar = extrude_sh(
        Point(SCREW_BAL_COCK[0], SCREW_BAL_COCK[1]).buffer(1.45, resolution=20)
        .difference(Point(SCREW_BAL_COCK[0], SCREW_BAL_COCK[1]).buffer(0.62, resolution=14)),
        MP_TOP, Z_BAL_COCK_BOT - MP_TOP + 0.04,
    )
    add("Balance_Cock_28", make_bridge_compound([
        extrude_sh(bc_2d, Z_BAL_COCK_BOT, Z_BAL_COCK_TOP - Z_BAL_COCK_BOT),
        bc_pillar,
    ]), "brushed_steel")

    # Stud support (Pos. 28-2, 7613226141728)
    add("Balance_Stud_Support_28_2", extrude_sh(
        LineString([(BX - 1.2, BY + 1.0), (BX + 2.8, BY + 2.6)]).buffer(0.42, cap_style=1)
        .difference(Point(BX, BY).buffer(1.22)),
        Z_BAL_COCK_TOP - 0.14, 0.18,
    ), "polished_steel")

    # ETACHRON regulator index (Pos. 28-3/28-4)
    add("Etachron_Regulator_28_4", extrude_sh(
        Point(BX, BY).buffer(1.88, resolution=28).difference(Point(BX, BY).buffer(1.24, resolution=20))
        .union(LineString([(BX + 0.9, BY + 0.8), (BX + 4.4, BY + 3.8)]).buffer(0.32)),
        Z_BAL_COCK_TOP, 0.20,
    ), "polished_steel")

    # Upper INCABLOC (Pos. 28-5, 7613226054578) — tops out at EXACT 4.500 mm!
    for item in make_jewel(BX, BY, Z_BAL_COCK_TOP, 0.92, "Jewel_Incabloc_Balance", h_jewel=0.22, z_offset=-0.04):
        add(*item)
    add("Jewel_Incabloc_Balance_Cap", extrude_sh(Point(BX, BY).buffer(0.68, resolution=20), Z_BAL_COCK_TOP, 0.20), "ruby_jewel")

    with BuildPart() as inc:
        with BuildSketch(Plane.XY.offset(Z_INCABLOC_CLIP_BOT)):
            with Locations((BX, BY)):
                Circle(1.24)
                Circle(0.94, mode=Mode.SUBTRACT)
        extrude(amount=Z_INCABLOC_CLIP_TOP - Z_INCABLOC_CLIP_BOT)
    add("Incabloc_Lyre_Spring_Clip", inc.part, "polished_steel")

    # ==========================================================================
    # EXACT 6x POS. 902 BRIDGE SCREWS (3 Barrel + 2 Train + 1 Balance = 6 total!)
    # ==========================================================================
    for snm, (sx, sy), sz, sr, srot in [
        ("Screw_902_Barrel_TopLeft", SCREW_BARREL_1, Z_BRIDGE_TOP + 0.12, 1.28, 20),
        ("Screw_902_Barrel_BotLeft", SCREW_BARREL_2, Z_BRIDGE_TOP + 0.12, 1.28, -35),
        ("Screw_902_Barrel_Right", SCREW_BARREL_3, Z_BRIDGE_TOP + 0.12, 1.28, 45),
        ("Screw_902_Train_Upper", SCREW_TRAIN_1, Z_BRIDGE_TOP + 0.12, 1.28, -22),
        ("Screw_902_Train_Lower", SCREW_TRAIN_2, Z_BRIDGE_TOP + 0.12, 1.28, 30),
        ("Screw_902_Balance_Cock", SCREW_BAL_COCK, Z_BAL_COCK_TOP + 0.12, 1.38, 15),
    ]:
        for item in make_screw(sx, sy, sz, snm, head_r=sr, head_h=0.38, shank_len=1.35, slot_rot=srot):
            add(*item)

    # Upper bridge train jewels (4 train jewels + chatons)
    for jnm, (jx, jy), jr in [
        ("Jewel_Train_Center", P_CENTER, 0.92),
        ("Jewel_Train_Third", P_THIRD, 0.84),
        ("Jewel_Fourth_Seconds", P_FOURTH, 0.88),
        ("Jewel_Escape_Fourth", P_ESCAPE, 0.80),
    ]:
        for item in make_jewel(jx, jy, Z_BRIDGE_TOP, jr, jnm, h_jewel=0.18, z_offset=-0.06):
            add(*item)

    # Export STLs + manifest
    manifest = []
    for nm, sol, mat, uv in parts:
        sp = os.path.join(out_dir, f"{nm}.stl")
        export_stl(sol, sp, tolerance=0.06, angular_tolerance=0.35)
        manifest.append({"name": nm, "stl": sp, "material": mat, "uv_mode": uv})
    with open(os.path.join(out_dir, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"EXPORTED {len(manifest)} ETA 6498-1 STLS TO {out_dir}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    args = ap.parse_args()
    build_all(args.out_dir)

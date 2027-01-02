"""
Reproducible Build123d generator for ETA / Peseux 7001 Extra-Flat (10 1/2''', Ø23.30 x 2.50 mm).

Primary official reference (kept OUTSIDE repo — zero PDF traces copied):
  - ETA_7001.pdf (Technical Communication 328 464, 18.12.2003 / RédaTech / 03, 8 pp.)
    * p. 1: 10 1/2''', OD Ø23.30 mm, Movement height 2.50 mm, manual wind, 6:00 small seconds,
            movement/dial-side layout illustrations (stem at 3:00 on dial = -X / 9:00 viewed from bridge side).
    * p. 2-3: Official parts list & screw table:
            - 100  Main plate, jewelled (10.020.07)
            - 105  Barrel bridge, jewelled (10.041.07)
            - 110  Train wheel bridge, jewelled (10.048.07)
            - 121/3 Balance bridge, for shock-absorber & stud support, regulator w/o pointer (10.058.61)
            - 125  Pallet bridge, jewelled (10.057.07)
            - 144  Dial fastener (10.300.00)
            - 182  Barrel (drum and cover) (20.030.00; complete barrel 180/1 = 182+195+770 on p. 5)
            - 195  Barrel arbor (20.060.00)
            - 201  Centre wheel (30.015.00)
            - 210  Third wheel (30.025.00)
            - 220/224 Second/Fourth wheel, long lower pivot (30.027.00 / 30.027.13)
            - 240  Driver cannon pinion (31.080.00)
            - 250  Hour wheel (31.046.00)
            - 260  Minute wheel (31.041.00)
            - 307/1 Regulator without pointer, for stud support (40.301.61)
            - 375  Stud support (40.200.00)
            - 401  Winding stem, thread diameter 0.90 mm (51.010.21)
            - 407  Sliding pinion (31.121.00)
            - 410  Winding pinion (31.120.00)
            - 415  Ratchet wheel (31.020.00)
            - 420  Crown wheel (31.023.00)
            - 423  Crown wheel core (81.136.00)
            - 425  Click (51.120.00)
            - 430  Click spring (61.080.00) — bent wire spring, NO click-spring screw!
            - 435  Yoke (51.050.00)
            - 440  Yoke spring (61.100.00)
            - 443  Setting lever (51.080.00)
            - 445  Setting lever jumper (51.090.00)
            - 450  Setting wheel (31.100.00)
            - 705  Escape wheel (30.040.00)
            - 710  Pallet fork (40.010.00)
            - 714  Pallet staff (40.020.00)
            - 721  Timed annular balance (40.050.21)
            - 728  Balance staff (40.100.21)
            - 730  Double roller (40.120.00)
            - 770  Mainspring (20.100.00)
            - 3024 Jewelled shock-absorber, top, shouldered (70.500.00)
            - 3025 Jewelled shock-absorber, bottom, cylindrical (70.531.00)
            - Screws (14 standard movement screws + 1 optional special stud screw 5738):
              5105 (3x, barrel bridge, identical to 5110/5121 per fn. 1)
              5110 (2x, train wheel bridge, identical to 5105/5121 per fn. 1)
              5121 (1x, balance bridge, identical to 5105/5110 per fn. 1)
              5125 (1x, pallet bridge — NOT 2x!)
              5415 (1x, ratchet wheel)
              5423 (2x, crown wheel core — NO ref 5420 in PDF; LH thread NOT marked in PDF!)
              5425 (1x, click)
              5443 (1x, setting lever)
              5445 (2x, setting lever jumper)
              5738 (1x, stud screw, only with special stud)
              (Case screws 5101 2x / 5102 2x are external casing parts.)
    * p. 4-5: Assembly orders & lubrication charts (handsetting & basic movement).
    * p. 6: Drawing Z0091272 Rev 00 (25.09.2003) — Hand fitting heights (Height 2 normal):
            - Cannon pinion 240: E = 1.19 mm over dial seat (A = 1.80 mm, fit Ø0.8 ±0.04)
            - Hour wheel 250:    F = 0.89 mm over dial seat (B = 1.10 mm, fit Ø1.3 +0.04/-0.02)
            - Second pinion 224: G = 0.40 mm over dial seat (C = 2.77 mm, fit Ø0.17 +0.08/-0.02, 3% conicity)

UNVERIFIED / ENGINEERED GEOMETRY NOTE:
  - Internal Z-tiers, plate/bridge thicknesses, tooth counts, XY coordinates (beyond official
    envelope & 6h small-seconds alignment with viewer.html D*0.245 = 5.71 mm), screw head/shank
    dimensions, lift angle (50 deg in eta-7001.json), VPH (21,600), power reserve (42-45 h),
    and 17-jewel count are NOT published in ETA_7001.pdf and are marked unverified in audits.
  - Screw finish is plain polished_steel (PDF does NOT specify heat-blued screws).
  - Bridges/cock use integral stepped mounting feet resting flush on MP_TOP = 0.840 mm (0.000 mm gap).
  - Removed fake parts from legacy v6/enrich_wave12: Click_Spring_17, Screw_Click_Spring,
    2nd pallet screw Screw_5125_Pallet_2, wrong ref 902/771/303/430(pawl)/182(arbor),
    and un-sourced Dial_Washer_Shim.
  - Coordinate frame (before Blender export_yup=True):
    Crown/stem at 9:00 (-X = 3:00 dial crown viewed from back), 12:00 at +Y,
    6:00 small seconds at (0, -5.71), bridges at +Z (glTF +Y), dial at -Z (glTF -Y).

Run with Build123d venv Python (NEVER bare `python` on Windows):
  C:\\Users\\timsp\\.gemini\\antigravity\\plugin_data\\cad\\venv\\Scripts\\python.exe cad/generators/eta_7001_build.py [--out-dir DIR]
"""
import argparse
import json
import math
import os
import shutil

from build123d import *
from shapely.geometry import LineString, Point, Polygon as ShPolygon, box as ShBox
from shapely.ops import orient, unary_union

DEFAULT_OUT_DIR = r"C:\Users\timsp\.gemini\antigravity\brain\b20fbcdd-d67d-42e7-970e-1b41c87bfe34\scratch\eta7001_stls"

# ==============================================================================
# OFFICIAL ENVELOPE (ETA_7001.pdf, p. 1 & p. 6)
# ==============================================================================
DIA_MM = 23.30
R_MOV = DIA_MM * 0.5            # 11.650 mm exact
MOV_HEIGHT_MM = 2.50            # Dial seat Z=0.000 -> top of movement Z=2.500 exact

# Official hand fitting heights over dial seat (ETA_7001.pdf p. 6, Height 2 normal)
HAND_E_CANNON = 1.19
HAND_F_HOUR = 0.89
HAND_G_SECOND = 0.40

# Engineered axial Z-stack (mm) — dial seat datum Z=0.000
DIAL_RIM_BOT = 0.00
DIAL_RIM_TOP = 0.28
MP_FLOOR_BOT = 0.28
MP_FLOOR_TOP = 0.48
MP_TOP = 0.84                   # Landing rim for ALL bridge/cock integral feet

Z_STEM = 0.62                   # Winding stem axis inside mainplate stem channel
Z_BRIDGE_BOT = 1.22             # Deck underside for Barrel Bridge 105 & Train Bridge 110 (clears 4th wheel 1.19)
Z_BARREL_POCKET = 1.44          # Recessed winding pocket floor inside Barrel Bridge 105
Z_BRIDGE_TOP = 1.72             # Deck top of 105 & 110
Z_PALLET_BRIDGE_BOT = 1.12      # Clears Pallet_Fork_710 [0.98, 1.08] by +0.04 mm
Z_PALLET_BRIDGE_TOP = 1.28
Z_BAL_COCK_BOT = 1.80           # Clears Hairspring [1.60, 1.70] by +0.10 mm
Z_BAL_COCK_TOP = 2.20
Z_SHOCK_TOP = MOV_HEIGHT_MM     # 2.500 mm exact!

CLIP = Point(0.0, 0.0).buffer(R_MOV, resolution=96)
CLIP_IN = Point(0.0, 0.0).buffer(R_MOV - 0.02, resolution=96)

# ==============================================================================
# XY KINEMATIC CENTERS (aligned to ETA 7001 p. 1 rotated 90° CCW & viewer small_sec_6)
# ==============================================================================
P_CENTER  = ( 0.00,  0.00)
P_BARREL  = (-2.30,  5.30)      # ~11:00 (2:00 on PDF p.1 rotated 90° CCW)
P_THIRD   = (-1.35, -3.05)
P_FOURTH  = ( 0.00, -5.71)      # 6:00 small seconds (matches viewer.html D*0.245 = 5.7085 mm)
P_ESCAPE  = ( 3.10, -5.65)
P_PALLET  = ( 4.45, -3.65)
P_BALANCE = ( 6.45, -1.25)      # ~3:30 (6:30 on PDF p.1 rotated 90° CCW)
P_CROWN   = (-6.75, -0.35)      # ~8:30-9:00 over winding stem channel


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


R_BARREL_P  = 4.75              # 9.50 mm Ø barrel (within ~9.0-9.5 mm catalog range)
R_CTR_PIN   = dist(P_BARREL, P_CENTER) - R_BARREL_P
R_CTR_P     = 2.55
R_3RD_PIN   = dist(P_CENTER, P_THIRD) - R_CTR_P
R_3RD_P     = 2.25
R_4TH_PIN   = dist(P_THIRD, P_FOURTH) - R_3RD_P
R_4TH_P     = 2.25
R_ESC_PIN   = dist(P_FOURTH, P_ESCAPE) - R_4TH_P
R_ESC_P     = 1.65
R_RATCHET_P = 4.45
R_CROWN_P   = dist(P_BARREL, P_CROWN) - R_RATCHET_P

# Screw coordinates (mm)
SC_BARREL_1 = (-9.45,  3.80)    # 5105 #1
SC_BARREL_2 = (-9.30, -3.90)    # 5105 #2
SC_BARREL_3 = ( 3.85,  8.30)    # 5105 #3
SC_TRAIN_1  = (-5.50, -7.85)    # 5110 #1
SC_TRAIN_2  = ( 6.50, -7.30)    # 5110 #2
SC_BALANCE  = ( 7.95,  5.55)    # 5121 (1x)
SC_PALLET   = ( 3.05, -2.55)    # 5125 (1x ONLY per PDF pp. 2, 5!)
SC_CLICK    = (-7.35,  6.85)    # 5425 (1x, 0.83 mm outside ratchet pitch R=4.45)
SC_SET_LEV  = (-8.65, -2.10)    # 5443 (1x)
SC_JUMP_1   = (-5.65, -3.60)    # 5445 #1
SC_JUMP_2   = (-3.30, -4.40)    # 5445 #2

for lbl, a, b, td in [
    ("Barrel->CtrPin", P_BARREL, P_CENTER, R_BARREL_P + R_CTR_PIN),
    ("Ctr->3rdPin",    P_CENTER, P_THIRD,  R_CTR_P + R_3RD_PIN),
    ("3rd->4thPin",    P_THIRD,  P_FOURTH, R_3RD_P + R_4TH_PIN),
    ("4th->EscPin",    P_FOURTH, P_ESCAPE, R_4TH_P + R_ESC_PIN),
    ("Ratchet->Crown", P_BARREL, P_CROWN,  R_RATCHET_P + R_CROWN_P),
]:
    assert abs(dist(a, b) - td) <= 0.02, f"Mesh error {lbl}: {dist(a,b):.4f} vs {td:.4f}"


# ==============================================================================
# GEOMETRY HELPERS
# ==============================================================================
def make_face(poly):
    if poly.geom_type == "MultiPolygon":
        return [f for g in poly.geoms for f in make_face(g)]
    if poly.geom_type != "Polygon" or poly.is_empty or poly.area < 0.02:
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
    return None if not sols else (sols[0] if len(sols) == 1 else Compound(children=sols))


def fuse_solids(solids):
    sols = [s for s in solids if s is not None]
    if not sols:
        return None
    return sols[0] if len(sols) == 1 else Compound(children=sols)


def make_spur_gear(cx, cy, z0, r_pitch, thickness, teeth, bore_r=0.30, spoked=0, rim_w=0.40, hub_r=0.66):
    mod = (2.0 * r_pitch) / teeth
    r_out = r_pitch + 0.90 * mod
    r_root = max(0.24, r_pitch - 1.10 * mod)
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
    cutters = [Point(cx, cy).buffer(bore_r, resolution=16)] if bore_r > 0.05 else []
    if spoked >= 3 and r_root - rim_w > hub_r + 0.16:
        ri, ro = hub_r, r_root - rim_w
        gap = math.radians(14.0 if spoked <= 4 else 11.0)
        sec = 2.0 * math.pi / spoked
        for k in range(spoked):
            a0, a1 = k * sec + gap, (k + 1) * sec - gap
            if a1 <= a0:
                continue
            spts = (
                [(cx + ro * math.cos(a0 + (a1 - a0) * t / 10), cy + ro * math.sin(a0 + (a1 - a0) * t / 10)) for t in range(11)]
                + [(cx + ri * math.cos(a1 - (a1 - a0) * t / 10), cy + ri * math.sin(a1 - (a1 - a0) * t / 10)) for t in range(11)]
            )
            sp = ShPolygon(spts).buffer(0)
            if not sp.is_empty:
                cutters.append(sp)
    if cutters:
        poly = poly.difference(unary_union(cutters)).buffer(0)
    return extrude_sh(poly, z0, thickness)


def make_escape_wheel_15t(cx, cy, z0, r_pitch, thickness, bore_r=0.20):
    teeth = 15
    r_out = r_pitch + 0.18
    r_root = r_pitch - 0.38
    pts, st = [], 2.0 * math.pi / teeth
    for i in range(teeth):
        a = i * st
        pts.extend([
            (cx + r_root * math.cos(a), cy + r_root * math.sin(a)),
            (cx + r_out * math.cos(a + st * 0.26), cy + r_out * math.sin(a + st * 0.26)),
            (cx + r_out * math.cos(a + st * 0.40), cy + r_out * math.sin(a + st * 0.40)),
            (cx + (r_root + 0.10) * math.cos(a + st * 0.30), cy + (r_root + 0.10) * math.sin(a + st * 0.30)),
            (cx + r_root * math.cos(a + st * 0.64), cy + r_root * math.sin(a + st * 0.64)),
        ])
    poly = ShPolygon(pts).buffer(0)
    ri, ro = 0.40, r_root - 0.16
    cutters = [Point(cx, cy).buffer(bore_r, resolution=12)]
    for k in range(3):
        a0, a1 = k * 2 * math.pi / 3 + 0.28, (k + 1) * 2 * math.pi / 3 - 0.28
        sp = (
            [(cx + ro * math.cos(a0 + (a1 - a0) * t / 8), cy + ro * math.sin(a0 + (a1 - a0) * t / 8)) for t in range(9)]
            + [(cx + ri * math.cos(a1 - (a1 - a0) * t / 8), cy + ri * math.sin(a1 - (a1 - a0) * t / 8)) for t in range(9)]
        )
        cutters.append(ShPolygon(sp).buffer(0))
    return extrude_sh(poly.difference(unary_union(cutters)).buffer(0), z0, thickness)


def make_pinion_arbor(cx, cy, z0, z1, r_arbor, r_pin_p, leaves=8, pin_z=None, pin_h=0.22):
    with BuildPart() as pa:
        with BuildSketch(Plane.XY.offset(z0)):
            with Locations((cx, cy)):
                Circle(r_arbor)
        extrude(amount=z1 - z0)
    pz = pin_z if pin_z is not None else (z0 + z1) * 0.5 - pin_h * 0.5
    return Compound(children=[pa.part, make_spur_gear(cx, cy, pz, r_pin_p, pin_h, leaves, bore_r=0.0)])


def make_threaded_steel_screw(x, y, z_top, name, head_r=0.68, head_h=0.20, shank_len=0.68, slot_rot=25.0, mat="polished_steel"):
    """Plain steel watch screw (ETA_7001.pdf does not specify blued finish)."""
    shank_r = max(0.14, head_r * 0.42)
    z_bot = z_top - head_h - shank_len
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top - head_h)):
            Circle(head_r)
        extrude(amount=head_h)
        try:
            te = sp.edges().filter_by(GeomType.CIRCLE).sort_by(Axis.Z)[-1:]
            if te:
                chamfer(te, length=0.03)
        except Exception:
            pass
        with BuildSketch(Plane.XY.offset(z_bot + 0.06)):
            Circle(shank_r * 0.85)
        extrude(amount=shank_len - 0.04)
        for ti in range(3):
            with BuildSketch(Plane.XY.offset(z_bot + 0.10 + ti * (shank_len * 0.26))):
                Circle(shank_r * 1.06)
            extrude(amount=0.04)
        with BuildSketch(Plane.XY.offset(z_bot)):
            Circle(shank_r * 0.58)
        extrude(amount=0.07)
    slot_w = max(0.09, head_r * 0.20)
    with BuildPart() as sl:
        with BuildSketch(Plane.XY.offset(z_top - 0.04)):
            with Locations((x, y)):
                Rectangle(head_r * 1.92, slot_w, rotation=slot_rot)
        extrude(amount=0.06)
    cs = extrude_sh(
        Point(x, y).buffer(head_r + 0.12, resolution=16).difference(Point(x, y).buffer(max(0.08, head_r - 0.02), resolution=14)),
        z_top - head_h - 0.03,
        0.09,
    )
    return [
        (name, sp.part.moved(Location((x, y, 0))), mat, "planar"),
        (f"{name}_Slot_Dark", sl.part, "dark_slot", "planar"),
        (f"{name}_Counterbore", cs, "dark_race", "planar"),
    ]


def make_jewel(cx, cy, z_surf, r, name, chaton_mat="warm_gold", z_offset=-0.04, h_ch=0.10, h_jw=0.12):
    ch = extrude_sh(
        Point(cx, cy).buffer(r + 0.15, resolution=16).difference(Point(cx, cy).buffer(max(0.07, r - 0.02), resolution=14)),
        z_surf + z_offset,
        h_ch,
    )
    jw = extrude_sh(
        Point(cx, cy).buffer(r, resolution=16).difference(Point(cx, cy).buffer(r * 0.26, resolution=10)),
        z_surf + z_offset + 0.01,
        h_jw,
    )
    return [(f"{name}_Chaton", ch, chaton_mat, "planar"), (name, jw, "ruby_jewel", "planar")]


def make_dimple_collar(x, y, z_surf, r_out, r_in, depth=0.07):
    return extrude_sh(
        Point(x, y).buffer(r_out, resolution=14).difference(Point(x, y).buffer(max(0.07, r_in), resolution=12)),
        z_surf - depth,
        depth + 0.02,
    )


def make_pillar(cx, cy, z0, z1, r=0.40):
    return extrude_sh(Point(cx, cy).buffer(r, resolution=16), z0, z1 - z0)


def make_hand_solid(cx, cy, z0, length, tail, width, angle_deg, th=0.08):
    rad = math.radians(angle_deg)
    c, s = math.cos(rad), math.sin(rad)
    pts_loc = [(-tail, -width * 0.44), (length * 0.78, -width * 0.50), (length, 0.0), (length * 0.78, width * 0.50), (-tail, width * 0.44)]
    pts = [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts_loc]
    return extrude_sh(ShPolygon(pts).buffer(0).union(Point(cx, cy).buffer(max(width * 0.90, 0.22), resolution=14)), z0, th)


# ==============================================================================
# BUILD ASSEMBLY
# ==============================================================================
def build_all(out_dir):
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)

    parts = []

    def add(name, solid, mat, uv="planar"):
        if solid is not None:
            parts.append((name, solid, mat, uv))

    screw_holes = [
        (SC_BARREL_1[0], SC_BARREL_1[1], 0.36),
        (SC_BARREL_2[0], SC_BARREL_2[1], 0.36),
        (SC_BARREL_3[0], SC_BARREL_3[1], 0.36),
        (SC_TRAIN_1[0], SC_TRAIN_1[1], 0.36),
        (SC_TRAIN_2[0], SC_TRAIN_2[1], 0.36),
        (SC_BALANCE[0], SC_BALANCE[1], 0.36),
        (SC_PALLET[0], SC_PALLET[1], 0.28),
        (SC_CLICK[0], SC_CLICK[1], 0.28),
        (SC_SET_LEV[0], SC_SET_LEV[1], 0.28),
        (SC_JUMP_1[0], SC_JUMP_1[1], 0.26),
        (SC_JUMP_2[0], SC_JUMP_2[1], 0.26),
    ]
    pivot_holes = [
        (P_CENTER[0], P_CENTER[1], 0.48),
        (P_BARREL[0], P_BARREL[1], 0.50),
        (P_THIRD[0], P_THIRD[1], 0.34),
        (P_FOURTH[0], P_FOURTH[1], 0.36),
        (P_ESCAPE[0], P_ESCAPE[1], 0.30),
        (P_PALLET[0], P_PALLET[1], 0.24),
        (P_BALANCE[0], P_BALANCE[1], 0.46),
        (P_CROWN[0], P_CROWN[1], 0.36),
    ]
    all_bores = screw_holes + pivot_holes

    # --- OUTER MOVEMENT HOLDER RING (notched for stem!) ---
    ring_2d = (
        Point(0, 0).buffer(R_MOV + 0.42, resolution=96)
        .difference(Point(0, 0).buffer(R_MOV + 0.02, resolution=96))
        .difference(ShBox(-12.5, -0.85, -10.8, 0.85))
    )
    add("ETA7001_Outer_Ring", extrude_sh(ring_2d, -0.24, 2.34), "dark_race")

    # --- DIAL SIDE (PDF p. 6 normal heights E=1.19, F=0.89, G=0.40 over dial seat Z=0.000) ---
    dial_hole_union = unary_union([
        Point(P_CENTER[0], P_CENTER[1]).buffer(0.76, resolution=24),
        Point(P_FOURTH[0], P_FOURTH[1]).buffer(0.24, resolution=16),
    ])
    dial_2d = Point(0, 0).buffer(R_MOV - 0.15, resolution=96).difference(dial_hole_union)
    add("Watch_Dial_Face", extrude_sh(dial_2d, -0.24, 0.22), "dial_face", "dial_uv")

    # Motion works recessed cleanly inside dial-side pocket [0.02, 0.26] with official protruding pipes!
    cp_gear = make_spur_gear(P_CENTER[0], P_CENTER[1], 0.06, 0.96, 0.18, 14, bore_r=0.34)
    cp_pipe = extrude_sh(
        Point(P_CENTER[0], P_CENTER[1]).buffer(0.42, resolution=20).difference(Point(P_CENTER[0], P_CENTER[1]).buffer(0.22, resolution=14)),
        -HAND_E_CANNON,
        HAND_E_CANNON + 0.24,
    )
    add("Dial_Cannon_Pinion_240", fuse_solids([cp_gear, cp_pipe]), "polished_steel")

    hw_gear = make_spur_gear(P_CENTER[0], P_CENTER[1], 0.02, 2.35, 0.12, 36, bore_r=0.58)
    hw_pipe = extrude_sh(
        Point(P_CENTER[0], P_CENTER[1]).buffer(0.65, resolution=24).difference(Point(P_CENTER[0], P_CENTER[1]).buffer(0.46, resolution=16)),
        -HAND_F_HOUR,
        HAND_F_HOUR + 0.14,
    )
    add("Dial_Hour_Wheel_250", fuse_solids([hw_gear, hw_pipe]), "warm_gold", "radial")
    add("Dial_Minute_Wheel_260", make_spur_gear(-2.55, 1.55, 0.05, 1.42, 0.16, 26, bore_r=0.24), "warm_gold", "radial")
    add("Setting_Wheel_450", make_spur_gear(-4.65, 2.05, 0.06, 1.02, 0.15, 20, bore_r=0.20), "polished_steel", "radial")

    # Keyless works on dial side (PDF pp. 2, 3, 4: 435, 440, 443, 5443, 445, 5445 x2)
    yoke_2d = LineString([(-3.60, -1.45), (-5.20, -0.95), (-6.05, -0.15), (-6.15, 0.45)]).buffer(0.28, cap_style=1)
    add("Keyless_Yoke_435", extrude_sh(yoke_2d, 0.06, 0.18), "polished_steel")
    yspr_2d = LineString([(-2.85, -1.90), (-4.40, -1.95), (-5.45, -1.35)]).buffer(0.11, cap_style=1)
    add("Keyless_Yoke_Spring_440", extrude_sh(yspr_2d, 0.07, 0.14), "polished_steel")
    slev_2d = (
        LineString([(SC_SET_LEV[0], SC_SET_LEV[1]), (-7.55, -0.55), (-6.95, 0.45)])
        .buffer(0.32, cap_style=1)
        .difference(Point(SC_SET_LEV[0], SC_SET_LEV[1]).buffer(0.18, resolution=12))
    )
    add("Keyless_Setting_Lever_443", extrude_sh(slev_2d, 0.06, 0.18), "brushed_steel_alt")
    for item in make_threaded_steel_screw(SC_SET_LEV[0], SC_SET_LEV[1], 0.86, "Screw_5443_Setting_Lever", head_r=0.46, head_h=0.14, shank_len=0.60, slot_rot=40):
        add(*item)

    jmp_2d = (
        LineString([SC_JUMP_1, (-4.55, -3.15), (-4.15, -2.05), (-4.55, -3.75), SC_JUMP_2])
        .buffer(0.30, cap_style=1)
        .union(Point(SC_JUMP_1[0], SC_JUMP_1[1]).buffer(0.42, resolution=16))
        .union(Point(SC_JUMP_2[0], SC_JUMP_2[1]).buffer(0.42, resolution=16))
        .difference(unary_union([
            Point(SC_JUMP_1[0], SC_JUMP_1[1]).buffer(0.18, resolution=12),
            Point(SC_JUMP_2[0], SC_JUMP_2[1]).buffer(0.18, resolution=12),
        ]))
    )
    add("Keyless_Setting_Lever_Jumper_445", extrude_sh(jmp_2d, 0.02, 0.14), "brushed_steel")
    for idx, (jx, jy) in enumerate((SC_JUMP_1, SC_JUMP_2), 1):
        for item in make_threaded_steel_screw(jx, jy, 0.02, f"Screw_5445_Setting_Lever_Jumper_{idx}", head_r=0.34, head_h=0.10, shank_len=0.36, slot_rot=-15 if idx == 1 else 30):
            # Orient jumper screw heads on dial side (-Z face) by inverting shank upward into mainplate
            nm, sol, mt, uv = item
            if nm.endswith("_Slot_Dark"):
                with BuildPart() as sl:
                    with BuildSketch(Plane.XY.offset(-0.02)):
                        with Locations((jx, jy)):
                            Rectangle(0.64, 0.08, rotation=-15 if idx == 1 else 30)
                    extrude(amount=0.04)
                add(nm, sl.part, mt, uv)
            elif nm.endswith("_Counterbore"):
                cs = extrude_sh(
                    Point(jx, jy).buffer(0.44, resolution=14).difference(Point(jx, jy).buffer(0.32, resolution=12)),
                    0.01,
                    0.06,
                )
                add(nm, cs, mt, uv)
            else:
                # Flip head to Z=[0.00, 0.10] and shank into plate [0.10, 0.44]
                with BuildPart() as sc_d:
                    with BuildSketch(Plane.XY.offset(0.00)):
                        with Locations((jx, jy)):
                            Circle(0.34)
                    extrude(amount=0.10)
                    with BuildSketch(Plane.XY.offset(0.10)):
                        with Locations((jx, jy)):
                            Circle(0.15)
                    extrude(amount=0.34)
                add(nm, sc_d.part, mt, uv)

    # Hands (excluded from 2.500 mm movement height; positioned at PDF p. 6 normal heights)
    add("Hands_Sub_Sec6_Dial", make_hand_solid(P_FOURTH[0], P_FOURTH[1], -HAND_G_SECOND - 0.06, 2.25, 0.55, 0.18, 90.0, 0.07), "blued_steel")
    add("Hands_Hour_Dial", make_hand_solid(0.0, 0.0, -HAND_F_HOUR - 0.05, 5.8, 1.2, 0.56, 40.0, 0.08), "polished_steel")
    add("Hands_Minute_Dial", make_hand_solid(0.0, 0.0, -HAND_E_CANNON - 0.05, 9.2, 1.6, 0.40, 150.0, 0.08), "polished_steel")

    # --- MAINPLATE #100 (Ø23.300 mm exact, dial seat datum Z=0.000, MP_TOP=0.840) ---
    dial_pocket_2d = unary_union([
        Point(P_CENTER[0], P_CENTER[1]).buffer(3.85, resolution=48),
        Point(-2.55, 1.55).buffer(1.75, resolution=28),
        Point(-4.65, 2.05).buffer(1.30, resolution=24),
        Point(SC_JUMP_1[0], SC_JUMP_1[1]).buffer(1.30, resolution=24),
        Point(SC_JUMP_2[0], SC_JUMP_2[1]).buffer(1.30, resolution=24),
        ShBox(-11.7, -2.55, -2.8, 1.50),
    ]).intersection(CLIP)
    add("Mainplate_100_DialRim", extrude_sh(CLIP.difference(dial_pocket_2d).buffer(0), DIAL_RIM_BOT, DIAL_RIM_TOP - DIAL_RIM_BOT), "perlage_nickel")

    bore_union = unary_union([Point(bx, by).buffer(br, resolution=14) for bx, by, br in all_bores])
    add("Mainplate_100_Floor", extrude_sh(CLIP.difference(bore_union).buffer(0), MP_FLOOR_BOT, MP_FLOOR_TOP - MP_FLOOR_BOT), "perlage_nickel")

    pockets_2d = unary_union([
        Point(P_BARREL[0], P_BARREL[1]).buffer(5.05, resolution=56),
        Point(P_CENTER[0], P_CENTER[1]).buffer(3.05, resolution=36),
        Point(P_THIRD[0], P_THIRD[1]).buffer(2.60, resolution=32),
        Point(P_FOURTH[0], P_FOURTH[1]).buffer(2.60, resolution=32),
        Point(P_ESCAPE[0], P_ESCAPE[1]).buffer(1.95, resolution=28),
        Point(P_PALLET[0], P_PALLET[1]).buffer(1.25, resolution=24),
        Point(P_BALANCE[0], P_BALANCE[1]).buffer(4.35, resolution=48),
        ShBox(-11.7, -1.55, -3.0, 1.55),
    ]).intersection(CLIP)
    add("Mainplate_100_Walls", extrude_sh(CLIP.difference(pockets_2d).buffer(0), MP_FLOOR_TOP, MP_TOP - MP_FLOOR_TOP), "perlage_nickel")

    hc = [make_dimple_collar(hx, hy, MP_TOP, hr + 0.13, hr, 0.08) for hx, hy, hr in screw_holes + pivot_holes]
    add("Mainplate_100_Hole_Counterbores", fuse_solids(hc), "dark_race")

    # Dial fastener #144 (PDF pp. 2, 5 — eccentric dial-foot clamp on mainplate rim)
    df_2d = LineString([(-1.60, 10.65), (0.60, 10.65)]).buffer(0.38, cap_style=1)
    add("Dial_Fastener_144", extrude_sh(df_2d, 0.56, 0.24), "brushed_steel_alt")

    # Mainplate lower jewels (5 hole jewels + bottom shock absorber 3025 = 7/17 jewels)
    for jnm, (jx, jy), jr in [
        ("Mainplate_Jewel_Center", P_CENTER, 0.42),
        ("Mainplate_Jewel_Third", P_THIRD, 0.30),
        ("Mainplate_Jewel_Fourth", P_FOURTH, 0.32),
        ("Mainplate_Jewel_Escape", P_ESCAPE, 0.28),
        ("Mainplate_Jewel_Pallet", P_PALLET, 0.24),
    ]:
        for item in make_jewel(jx, jy, MP_FLOOR_TOP, jr, jnm, z_offset=-0.03, h_ch=0.09, h_jw=0.11):
            add(*item)
    # Bottom shock absorber #3025 (cylindrical, 2 jewels: hole + cap)
    for item in make_jewel(P_BALANCE[0], P_BALANCE[1], MP_FLOOR_TOP, 0.46, "Mainplate_Jewel_Balance_3025", z_offset=-0.16, h_ch=0.18, h_jw=0.18):
        add(*item)

    # --- WINDING STEM #401 (thread Ø0.90 mm per PDF p. 2), #407, #410, CROWN ---
    with BuildPart() as stem:
        for x0, x1, r in [(-3.2, -4.4, 0.22), (-4.4, -7.8, 0.34), (-7.8, -9.8, 0.28), (-9.8, -15.6, 0.45)]:
            with BuildSketch(Plane.YZ.offset(x0)):
                with Locations((0.0, Z_STEM)):
                    Circle(r)
            extrude(amount=x1 - x0)
    add("Winding_Stem_401", stem.part, "polished_steel")
    add("Sliding_Pinion_407", make_spur_gear(0, 0, 0, 0.56, 0.96, 12, 0.28).rotate(Axis.Y, 90).moved(Location((-5.4, 0.0, Z_STEM))), "polished_steel")
    add("Winding_Pinion_410", make_spur_gear(0, 0, 0, 0.58, 0.78, 16, 0.28).rotate(Axis.Y, 90).moved(Location((-7.7, 0.0, Z_STEM))), "warm_brass")
    with BuildPart() as cr:
        with BuildSketch(Plane.YZ.offset(-15.5)):
            with Locations((0.0, Z_STEM)):
                Polygon(*[((1.65 if i % 2 == 0 else 1.48) * math.cos(2 * math.pi * i / 22), (1.65 if i % 2 == 0 else 1.48) * math.sin(2 * math.pi * i / 22)) for i in range(22)], align=None)
        extrude(amount=-1.75)
    add("Winding_Crown_Fluted", cr.part, "brushed_steel_alt")

    # --- MAINSPRING BARREL #180/1 (#182 drum/cover + #195 arbor + #770 mainspring) ---
    add("Mainspring_Barrel_182", make_spur_gear(P_BARREL[0], P_BARREL[1], 0.50, R_BARREL_P, 0.30, 68, bore_r=4.05), "warm_brass", "radial")
    add("Barrel_Floor_182", extrude_sh(Point(P_BARREL[0], P_BARREL[1]).buffer(4.08, resolution=48).difference(Point(P_BARREL[0], P_BARREL[1]).buffer(0.48, resolution=16)), 0.50, 0.06), "warm_brass", "radial")
    ms_pts = [(P_BARREL[0] + (0.88 + i / 160.0 * 2.90) * math.cos(i / 160.0 * 9.5 * 2 * math.pi), P_BARREL[1] + (0.88 + i / 160.0 * 2.90) * math.sin(i / 160.0 * 9.5 * 2 * math.pi)) for i in range(161)]
    add("Mainspring_Coil_770", extrude_sh(LineString(ms_pts).buffer(0.068, cap_style=2, join_style=2), 0.57, 0.21), "blued_steel")
    add("Barrel_Lid_182", extrude_sh(Point(P_BARREL[0], P_BARREL[1]).buffer(4.45, resolution=48).difference(Point(P_BARREL[0], P_BARREL[1]).buffer(0.48, resolution=16)), 0.80, 0.05), "sunburst_steel", "radial")
    add("Barrel_Arbor_195", make_pinion_arbor(P_BARREL[0], P_BARREL[1], 0.40, 1.82, 0.42, 0.72, 10, pin_z=0.58, pin_h=0.20), "polished_steel")

    # --- GOING TRAIN (strictly separated Z-tiers, zero barrel/lid collision!) ---
    add("Center_Wheel_201", make_spur_gear(P_CENTER[0], P_CENTER[1], 0.87, R_CTR_P, 0.10, 48, bore_r=0.40, spoked=5, rim_w=0.34, hub_r=0.72), "warm_gold", "radial")
    add("Center_Wheel_Pinion_Arbor", make_pinion_arbor(P_CENTER[0], P_CENTER[1], -HAND_E_CANNON, 1.72, 0.22, R_CTR_PIN, 10, pin_z=0.55, pin_h=0.20), "polished_steel")
    add("Third_Wheel_210", make_spur_gear(P_THIRD[0], P_THIRD[1], 0.99, R_3RD_P, 0.10, 42, bore_r=0.28, spoked=4, rim_w=0.30, hub_r=0.60), "warm_gold", "radial")
    add("Third_Wheel_Pinion_Arbor", make_pinion_arbor(P_THIRD[0], P_THIRD[1], 0.42, 1.72, 0.20, R_3RD_PIN, 8, pin_z=0.86, pin_h=0.11), "polished_steel")
    add("Fourth_Wheel_224", make_spur_gear(P_FOURTH[0], P_FOURTH[1], 1.10, R_4TH_P, 0.09, 40, bore_r=0.28, spoked=4, rim_w=0.28, hub_r=0.58), "warm_gold", "radial")
    add("Fourth_Wheel_Pinion_Arbor", make_pinion_arbor(P_FOURTH[0], P_FOURTH[1], -HAND_G_SECOND, 1.72, 0.16, R_4TH_PIN, 8, pin_z=0.98, pin_h=0.11), "polished_steel")
    add("Escape_Wheel_705", make_escape_wheel_15t(P_ESCAPE[0], P_ESCAPE[1], 0.98, R_ESC_P, 0.10, bore_r=0.18), "warm_gold", "radial")
    add("Escape_Wheel_Pinion_Arbor", make_pinion_arbor(P_ESCAPE[0], P_ESCAPE[1], 0.42, 1.72, 0.15, R_ESC_PIN, 7, pin_z=1.09, pin_h=0.10), "polished_steel")

    # --- PALLET FORK #710, STAFF #714, STONES (2/17), PALLET BRIDGE #125 (1x screw #5125) ---
    ang_pe = math.atan2(P_ESCAPE[1] - P_PALLET[1], P_ESCAPE[0] - P_PALLET[0])
    pf_line = LineString([(P_PALLET[0], P_PALLET[1]), (P_PALLET[0] - 1.55 * math.cos(ang_pe), P_PALLET[1] - 1.55 * math.sin(ang_pe))]).buffer(0.18, cap_style=1)
    pf_horns = unary_union([
        LineString([(P_PALLET[0], P_PALLET[1]), (P_PALLET[0] + 0.85 * math.cos(ang_pe + 0.68), P_PALLET[1] + 0.85 * math.sin(ang_pe + 0.68))]).buffer(0.16),
        LineString([(P_PALLET[0], P_PALLET[1]), (P_PALLET[0] + 0.85 * math.cos(ang_pe - 0.68), P_PALLET[1] + 0.85 * math.sin(ang_pe - 0.68))]).buffer(0.16),
        Point(P_PALLET[0], P_PALLET[1]).buffer(0.32, resolution=14),
    ])
    add("Pallet_Fork_710", extrude_sh(pf_line.union(pf_horns).difference(Point(P_PALLET[0], P_PALLET[1]).buffer(0.12)), 0.98, 0.10), "polished_steel")
    add("Pallet_Arbor_714", make_pillar(P_PALLET[0], P_PALLET[1], 0.42, 1.34, 0.12), "polished_steel")
    for snm, da in [("Pallet_Entry_Stone", 0.68), ("Pallet_Exit_Stone", -0.68)]:
        add(snm, extrude_sh(Point(P_PALLET[0] + 0.88 * math.cos(ang_pe + da), P_PALLET[1] + 0.88 * math.sin(ang_pe + da)).buffer(0.11, resolution=10), 0.99, 0.09), "ruby_jewel")

    pb_2d = (
        LineString([SC_PALLET, P_PALLET]).buffer(0.68, cap_style=1)
        .difference(unary_union([
            Point(P_PALLET[0], P_PALLET[1]).buffer(0.20, resolution=14),
            Point(SC_PALLET[0], SC_PALLET[1]).buffer(0.28, resolution=14),
        ]))
    )
    pb_foot_2d = Point(SC_PALLET[0], SC_PALLET[1]).buffer(0.62, resolution=18).difference(Point(SC_PALLET[0], SC_PALLET[1]).buffer(0.28, resolution=14))
    add("Pallet_Bridge_125", fuse_solids([
        extrude_sh(pb_2d, Z_PALLET_BRIDGE_BOT, Z_PALLET_BRIDGE_TOP - Z_PALLET_BRIDGE_BOT),
        extrude_sh(pb_foot_2d, MP_TOP, Z_PALLET_BRIDGE_BOT - MP_TOP),
    ]), "brushed_steel_alt")
    for item in make_jewel(P_PALLET[0], P_PALLET[1], Z_PALLET_BRIDGE_TOP, 0.22, "Pallet_Bridge_Jewel", z_offset=-0.03, h_ch=0.06, h_jw=0.08):
        add(*item)
    for item in make_threaded_steel_screw(SC_PALLET[0], SC_PALLET[1], Z_PALLET_BRIDGE_TOP + 0.06, "Screw_5125_Pallet_1", head_r=0.34, head_h=0.12, shank_len=0.58, slot_rot=25):
        add(*item)

    # --- BARREL BRIDGE #105 & TRAIN WHEEL BRIDGE #110 (integral feet flush on MP_TOP=0.840!) ---
    bal_bay = Point(P_BALANCE[0], P_BALANCE[1]).buffer(4.25, resolution=48)

    b_bridge_2d = (
        ShPolygon([
            (-11.2, -4.6), (-11.3, 4.2), (-8.4, 8.6), (-1.4, 11.4), (5.0, 10.2),
            (5.1, 6.8), (2.2, 3.0), (1.3, -1.2), (-2.1, -1.4), (-8.3, -6.2), (-10.6, -5.6),
        ])
        .buffer(0.20)
        .intersection(CLIP_IN)
        .difference(bal_bay)
        .difference(unary_union([
            Point(P_BARREL[0], P_BARREL[1]).buffer(0.50, resolution=18),
            Point(P_CROWN[0], P_CROWN[1]).buffer(0.38, resolution=16),
            Point(P_CENTER[0], P_CENTER[1]).buffer(0.46, resolution=18),
            Point(SC_BARREL_1[0], SC_BARREL_1[1]).buffer(0.36, resolution=14),
            Point(SC_BARREL_2[0], SC_BARREL_2[1]).buffer(0.36, resolution=14),
            Point(SC_BARREL_3[0], SC_BARREL_3[1]).buffer(0.36, resolution=14),
            Point(SC_CLICK[0], SC_CLICK[1]).buffer(0.28, resolution=12),
        ]))
        .buffer(0)
    )
    b_pocket = unary_union([
        Point(P_BARREL[0], P_BARREL[1]).buffer(R_RATCHET_P + 0.34, resolution=48),
        Point(P_CROWN[0], P_CROWN[1]).buffer(R_CROWN_P + 0.28, resolution=40),
        Point(SC_CLICK[0], SC_CLICK[1]).buffer(1.80, resolution=24),
    ]).buffer(0)
    b_feet_2d = unary_union([
        Point(SC_BARREL_1[0], SC_BARREL_1[1]).buffer(1.05, resolution=20),
        Point(SC_BARREL_2[0], SC_BARREL_2[1]).buffer(1.05, resolution=20),
        Point(SC_BARREL_3[0], SC_BARREL_3[1]).buffer(1.05, resolution=20),
    ]).intersection(b_bridge_2d).buffer(0)
    add("Barrel_Bridge_105", fuse_solids([
        extrude_sh(b_bridge_2d, Z_BRIDGE_BOT, Z_BARREL_POCKET - Z_BRIDGE_BOT),
        extrude_sh(b_bridge_2d.difference(b_pocket).buffer(0), Z_BARREL_POCKET, Z_BRIDGE_TOP - Z_BARREL_POCKET),
        extrude_sh(b_feet_2d, MP_TOP, Z_BRIDGE_BOT - MP_TOP),
    ]), "brushed_steel")

    t_bridge_2d = (
        ShPolygon([
            (-7.8, -8.8), (-2.0, -2.1), (1.3, -2.1), (1.6, -4.3),
            (4.7, -5.9), (9.0, -6.0), (8.6, -8.8), (3.0, -11.3), (-3.8, -11.3),
        ])
        .buffer(0.18)
        .intersection(CLIP_IN)
        .difference(bal_bay)
        .difference(b_bridge_2d.buffer(0.45))
        .difference(unary_union([
            Point(P_THIRD[0], P_THIRD[1]).buffer(0.32, resolution=16),
            Point(P_FOURTH[0], P_FOURTH[1]).buffer(0.34, resolution=16),
            Point(P_ESCAPE[0], P_ESCAPE[1]).buffer(0.28, resolution=16),
            Point(SC_TRAIN_1[0], SC_TRAIN_1[1]).buffer(0.36, resolution=14),
            Point(SC_TRAIN_2[0], SC_TRAIN_2[1]).buffer(0.36, resolution=14),
        ]))
        .buffer(0)
    )
    t_feet_2d = unary_union([
        Point(SC_TRAIN_1[0], SC_TRAIN_1[1]).buffer(1.05, resolution=20),
        Point(SC_TRAIN_2[0], SC_TRAIN_2[1]).buffer(1.05, resolution=20),
    ]).intersection(t_bridge_2d).buffer(0)
    add("Train_Wheel_Bridge_110", fuse_solids([
        extrude_sh(t_bridge_2d, Z_BRIDGE_BOT, Z_BRIDGE_TOP - Z_BRIDGE_BOT),
        extrude_sh(t_feet_2d, MP_TOP, Z_BRIDGE_BOT - MP_TOP),
    ]), "brushed_steel")

    assert b_bridge_2d.intersection(t_bridge_2d).area < 0.01, "105 and 110 must not intersect in 2D!"

    # --- RATCHET #415, CROWN #420 + CORE #423 (2x #5423), CLICK #425 + #5425, WIRE SPRING #430 ---
    add("Ratchet_Wheel_415", make_spur_gear(P_BARREL[0], P_BARREL[1], 1.46, R_RATCHET_P, 0.32, 56, bore_r=0.46), "sunburst_steel", "radial")
    for item in make_threaded_steel_screw(P_BARREL[0], P_BARREL[1], 1.88, "Screw_5415_Ratchet", head_r=1.00, head_h=0.20, shank_len=0.78, slot_rot=10):
        add(*item)

    add("Crown_Wheel_420", make_spur_gear(P_CROWN[0], P_CROWN[1], 1.46, R_CROWN_P, 0.28, 36, bore_r=1.36), "sunburst_steel", "radial")
    add("Crown_Wheel_Core_423", extrude_sh(Point(P_CROWN[0], P_CROWN[1]).buffer(1.42, resolution=36).difference(Point(P_CROWN[0], P_CROWN[1]).buffer(0.36, resolution=16)), 1.68, 0.16), "brushed_steel_alt")
    for i, dy in enumerate((-0.72, 0.72), 1):
        for item in make_threaded_steel_screw(P_CROWN[0], P_CROWN[1] + dy, 1.90, f"Screw_5423_Crown_{i}", head_r=0.40, head_h=0.14, shank_len=0.56, slot_rot=0):
            add(*item)

    # Authentic click #425 + screw #5425 + bent wire spring #430 (NO click-spring screw per PDF p. 5!)
    click_2d = (
        LineString([SC_CLICK, (SC_CLICK[0] + 0.90, SC_CLICK[1] + 0.60), (SC_CLICK[0] + 1.05, SC_CLICK[1] - 0.15)])
        .buffer(0.28, cap_style=1)
        .union(Point(SC_CLICK[0], SC_CLICK[1]).buffer(0.46, resolution=16))
        .difference(Point(SC_CLICK[0], SC_CLICK[1]).buffer(0.20, resolution=12))
    )
    add("Click_Pawl_425", extrude_sh(click_2d, 1.46, 0.28), "brushed_steel_alt")
    for item in make_threaded_steel_screw(SC_CLICK[0], SC_CLICK[1], 1.84, "Screw_5425_Click", head_r=0.38, head_h=0.14, shank_len=0.54, slot_rot=50):
        add(*item)
    cspr_pts = [
        (SC_CLICK[0] - 0.62, SC_CLICK[1] - 0.12),
        (SC_CLICK[0] - 0.42, SC_CLICK[1] + 0.85),
        (SC_CLICK[0] + 0.40, SC_CLICK[1] + 1.05),
        (SC_CLICK[0] + 0.95, SC_CLICK[1] + 0.55),
    ]
    add("Click_Spring_430", extrude_sh(LineString(cspr_pts).buffer(0.085, cap_style=1, join_style=2), 1.48, 0.18), "polished_steel")

    # --- BALANCE #721, STAFF #728, DOUBLE ROLLER #730, IMPULSE JEWEL, HAIRSPRING ---
    BX, BY = P_BALANCE
    with BuildPart() as bal:
        with BuildSketch(Plane.XY.offset(1.24)):
            with Locations((BX, BY)):
                Circle(4.05)
                Circle(3.48, mode=Mode.SUBTRACT)
        extrude(amount=0.30)
        with BuildSketch(Plane.XY.offset(1.32)):
            for ang in (20, 200):
                with Locations((BX + 1.72 * math.cos(math.radians(ang)), BY + 1.72 * math.sin(math.radians(ang)))):
                    Rectangle(3.50, 0.30, rotation=ang)
            with Locations((BX, BY)):
                Circle(0.54)
        extrude(amount=0.14)
    add("Balance_Wheel_721", bal.part, "warm_gold")
    add("Balance_Staff_Arbor_728", make_pillar(BX, BY, 0.42, 2.34, 0.18), "polished_steel")
    add("Balance_Roller_730", extrude_sh(Point(BX, BY).buffer(0.68, resolution=20).difference(Point(BX, BY).buffer(0.18, resolution=12)), 0.96, 0.12), "polished_steel")
    ang_bp = math.atan2(P_PALLET[1] - BY, P_PALLET[0] - BX)
    add("Balance_Impulse_Jewel", extrude_sh(Point(BX + 0.48 * math.cos(ang_bp), BY + 0.48 * math.sin(ang_bp)).buffer(0.09, resolution=10), 0.98, 0.10), "ruby_jewel")
    hs_pts = [(BX + (0.50 + i / 159.0 * 1.98) * math.cos(i / 159.0 * 9.5 * 2 * math.pi), BY + (0.50 + i / 159.0 * 1.98) * math.sin(i / 159.0 * 9.5 * 2 * math.pi)) for i in range(160)]
    add("Hairspring_Nivarox_Alloy", extrude_sh(LineString(hs_pts).buffer(0.038, cap_style=2, join_style=2), 1.60, 0.09), "polished_steel")

    # --- BALANCE COCK #121/3 (integral foot flush on MP_TOP=0.840!), #307/1, #375, #5738, #3024 ---
    bc_2d = (
        ShPolygon([
            (3.6, 4.8), (5.3, 7.6), (8.9, 6.8), (10.3, 3.0), (8.1, 0.2), (5.0, -1.6), (3.8, 1.6),
        ])
        .buffer(0.55)
        .union(Point(BX, BY).buffer(1.58, resolution=32))
        .intersection(CLIP_IN)
        .difference(unary_union([
            Point(BX, BY).buffer(0.76, resolution=18),
            Point(SC_BALANCE[0], SC_BALANCE[1]).buffer(0.36, resolution=14),
        ]))
        .buffer(0)
    )
    bc_foot_2d = Point(SC_BALANCE[0], SC_BALANCE[1]).buffer(1.10, resolution=20).intersection(bc_2d).buffer(0)
    add("Balance_Cock_121_3", fuse_solids([
        extrude_sh(bc_2d, Z_BAL_COCK_BOT, Z_BAL_COCK_TOP - Z_BAL_COCK_BOT),
        extrude_sh(bc_foot_2d, MP_TOP, Z_BAL_COCK_BOT - MP_TOP),
    ]), "brushed_steel")

    add("Regulator_307_1", extrude_sh(Point(BX, BY).buffer(1.16, resolution=24).difference(Point(BX, BY).buffer(0.78, resolution=18)), 2.20, 0.10), "polished_steel")
    stud_2d = Point(BX, BY).buffer(1.30, resolution=24).difference(Point(BX, BY).buffer(1.06, resolution=20)).union(LineString([(BX + 0.72, BY - 0.90), (BX + 1.48, BY - 1.95)]).buffer(0.20, cap_style=1))
    add("Balance_Stud_Support_375", extrude_sh(stud_2d, 2.20, 0.10), "brushed_steel_alt")
    for item in make_threaded_steel_screw(BX + 1.32, BY - 1.72, 2.36, "Balance_Stud_Screw_5738", head_r=0.28, head_h=0.09, shank_len=0.26, slot_rot=15):
        add(*item)

    # Top Incabloc shock setting #3024 (hole + cap jewel + lyre spring clip topping at 2.500 mm EXACT!)
    for item in make_jewel(BX, BY, Z_BAL_COCK_TOP, 0.56, "Jewel_Incabloc_Balance_Top_3024", z_offset=-0.04, h_ch=0.14, h_jw=0.18):
        add(*item)
    with BuildPart() as inc:
        with BuildSketch(Plane.XY.offset(Z_SHOCK_TOP - 0.08)):
            with Locations((BX, BY)):
                Circle(0.76)
                Circle(0.58, mode=Mode.SUBTRACT)
        extrude(amount=0.08)
    add("Incabloc_Lyre_Spring_Clip", inc.part, "polished_steel")

    # --- BRIDGE SCREWS: 5105 (3x), 5110 (2x), 5121 (1x) — IDENTICAL per PDF p. 3 fn. 1, plain steel ---
    for snm, (sx, sy), sz, srot in [
        ("Screw_5105_Barrel_TopLeft", SC_BARREL_1, Z_BRIDGE_TOP + 0.08, 20),
        ("Screw_5105_Barrel_BotLeft", SC_BARREL_2, Z_BRIDGE_TOP + 0.08, -35),
        ("Screw_5105_Barrel_Right",   SC_BARREL_3, Z_BRIDGE_TOP + 0.08, 45),
        ("Screw_5110_Train_Upper",    SC_TRAIN_1,  Z_BRIDGE_TOP + 0.08, -22),
        ("Screw_5110_Train_Lower",    SC_TRAIN_2,  Z_BRIDGE_TOP + 0.08, 30),
        ("Screw_5121_Balance_Cock",   SC_BALANCE,  Z_BAL_COCK_TOP + 0.08, 15),
    ]:
        for item in make_threaded_steel_screw(sx, sy, sz, snm, head_r=0.66, head_h=0.20, shank_len=0.72, slot_rot=srot):
            add(*item)

    # --- UPPER TRAIN & BARREL BRIDGE JEWELS (1 on 105 + 3 on 110 -> completes exact 17 jewels!) ---
    for jnm, (jx, jy), jr in [
        ("Jewel_Train_Center", P_CENTER, 0.44),
        ("Jewel_Train_Third", P_THIRD, 0.36),
        ("Jewel_Fourth_Seconds", P_FOURTH, 0.38),
        ("Jewel_Escape_Fourth", P_ESCAPE, 0.32),
    ]:
        for item in make_jewel(jx, jy, Z_BRIDGE_TOP, jr, jnm, z_offset=-0.04, h_ch=0.08, h_jw=0.10):
            add(*item)

    # Export STLs + manifest
    manifest = []
    for nm, sol, mat, uv in parts:
        sp = os.path.join(out_dir, f"{nm}.stl")
        export_stl(sol, sp, tolerance=0.05, angular_tolerance=0.28)
        manifest.append({"name": nm, "stl": sp, "material": mat, "uv_mode": uv})
    with open(os.path.join(out_dir, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"EXPORTED {len(manifest)} ETA 7001 STLs TO {out_dir}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    args = ap.parse_args()
    build_all(args.out_dir)

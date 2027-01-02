"""
Reproducible Build123d + Shapely generator for ETA 2892-A2 (11½''', Ø25.60 mm × 3.60 mm).

Provenance:
  Consolidated standalone source derived from:
    - build_eta2892_v6_glb.py (130 base meshes)
    - rotor_profiles.py ("eta-2892-a2" oscillating weight profile, inlined below)
    - enrich_wave12_clips.py (kept real Dial_Washer_Shim, Date_Driving_Wheel, Date_Jumper_*,
      Date_Cover_Plate + 2 screws renamed to official refs 52595 & 52536; REMOVED non-2892A2
      Click_Spring_17 + Screw_Click_Spring and replaced with official Click_Pawl_Plate_511 + Screw_Click_5511)
    - patch_date_cover_heights.py (integrated directly as explicit axial Z-tiers)

Primary manufacturer references (kept OUTSIDE repository — NOT copied in):
  - ETA 2892A2 Technical Communication (300 054 - 01.10.2004 / ETA / 04, 8 pp.):
      * p. 1:  11½''', Ø25.60 mm, movement height 3.60 mm (excl. hands), 42 h running time,
               21 jewels, 28,800 A/h (4 Hz), balance lift angle 51°.
      * p. 2:  Official part refs incl. 100, 105, 110, 121/4, 125, 144, 161, 180/1 (185/190/195/771),
               203, 210, 227, 242, 255/1, 260, 303/5, 358, 375, 401 (thread Ø0.90 mm), 407, 410,
               415, 417, 420, 425, 435, 443/1, 445/2, 450, 453, 462, 511, 516, 705, 710, 714,
               721, 728, 730, 1134, 1141, 1143/1, 1481, 1482.
      * p. 3:  Official screw table (18 screws across 13 refs; NO blued finishes, NO LH flags,
               NO screw head/height/pitch dimensions published):
                 5105 (3x), 5110 (1x), 5121 (1x), 5125 (1x), 5166 (2x casing clamp),
                 5445 (1x), 5462 (1x), 5511 (1x), 51134 (3x), 51141 (1x),
                 51497 (3x), 52536 (1x; typo "52535" on p.4 drawing), 52595 (1x).
               Identical screw groups: (5105, 5121), (5125, 5445, 5462, 51141, 52595), (5511, 51497).
               NOTE: No #5415 ratchet screw or #5423 crown screw exists on ETA 2892-A2.
      * p. 5:  Basic movement assembly order (note: real 2892-A2 houses 415/417/420/516/425/511/1482
               UNDER barrel bridge 105; kept above 105 here only to match WatchmakerSceneBuilder.swift
               shared teardown sequence — documented honestly in audit report).
      * p. 6:  Self-winding assembly order (9433, 1134, 1490, 1481, 1488, 1485, 1141, 51141 1x,
               1514, 1143/1, 51497 3x, 51134 3x). NO ruby jewel in rotor hub!
      * p. 7:  Hand-winding / hand-setting / date assembly order (2539, 443/1, 435, 445/2, 5445 1x,
               242, 260, 450, 453, 2566, 462, 5462 1x, 2556, 2557/1, 2576, 2543, 2595, 52595 1x,
               2536/1, 52536 1x, 255/1).
      * p. 8:  Drawing Z0072587 Rev 01 (Hand fitting heights): Height 1 (normal) over dial seat:
               F (Hour Ø1.50) = 0.80 mm, E (Minute Ø0.90) = 1.20 mm, G (Seconds Ø0.25) = 1.60 mm;
               full lengths A=1.90, B=1.04, C=4.61, D=2.20 mm; dial thickness ref = 0.40 mm.
  - Secondary vintage reference: ETA 2890 / 2892 Technical Sheet (ETA 9, 1976, 2 pp., Ø28.00 mm base;
    53° lift angle — superseded by 51° on 2004 2892A2; NOT used for OD or lift angle).

UNVERIFIED / ENGINEERED GEOMETRY NOTE:
  ETA_2892A2.pdf does NOT publish internal bridge/wheel/plate thicknesses, XY pivot coordinates,
  tooth counts, or screw dimensions. Those are parametric approximations constrained to
  Ø25.60 mm × 3.60 mm (dial seat -0.800 mm -> rotor rim top +2.800 mm) with integral seated
  bridge pillars/feet (0.000 mm rest gap on mainplate top) and non-overlapping axial tiers.

Run with Build123d venv Python (NEVER bare `python` on Windows):
  C:\\Users\\timsp\\.gemini\\antigravity\\plugin_data\\cad\\venv\\Scripts\\python.exe cad/generators/eta_2892_a2_build.py [--out-dir DIR]
"""
import argparse
import json
import math
import os
import shutil

from build123d import *
from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Point, Polygon as ShPolygon, box as ShBox
from shapely.ops import orient, unary_union

DEFAULT_OUT_DIR = r"C:\Users\timsp\.gemini\antigravity\brain\bd0fd20e-8c04-489d-8be1-89a5d0750af0\scratch\eta2892_stls"

# ==============================================================================
# OFFICIAL ENVELOPE (ETA_2892A2.pdf, p. 1 & p. 8 Z0072587 Height 1 "normal")
# ==============================================================================
DIA_MM = 25.60
R_MOV = DIA_MM * 0.5          # 12.80 mm exact
MOVEMENT_HEIGHT_MM = 3.60     # dial seat -> highest point of rotor (excl. hands)

# Axial Z-stack datum (mm; Build123d +Z -> glTF +Y after Blender export_yup=True)
DIAL_SEAT_Z = -0.800          # underside of Watch_Dial_Face (0.40 mm thick ref per p. 8)
MOV_TOP_Z = DIAL_SEAT_Z + MOVEMENT_HEIGHT_MM  # +2.800 mm EXACT
assert abs((MOV_TOP_Z - DIAL_SEAT_Z) - 3.600) < 1e-9

# Hand heights over dial seat (ETA_2892A2.pdf p. 8, Z0072587 Height 1 normal)
HAND_HOUR_TOP_OVER_SEAT = 0.80    # F
HAND_MIN_TOP_OVER_SEAT = 1.20     # E
HAND_SEC_TOP_OVER_SEAT = 1.60     # G
DIAL_THICK_REF = 0.40             # *0.3 for reduced height

# Mainplate tiers (engineered within 3.600 mm envelope)
MP_BOT = 0.000
MP_FLOOR_TOP = 0.420
MP_TOP = 0.900

CLIP = Point(0.0, 0.0).buffer(R_MOV, resolution=96)
CLIP_IN = Point(0.0, 0.0).buffer(R_MOV - 0.08, resolution=96)


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def solve_circle_pair(p1, r1, p2, r2, pick_sign=+1):
    d = dist(p1, p2)
    assert abs(r1 - r2) < d < (r1 + r2), f"No intersect d={d:.3f} r1={r1:.3f} r2={r2:.3f}"
    a = (r1 * r1 - r2 * r2 + d * d) / (2.0 * d)
    h = math.sqrt(max(0.0, r1 * r1 - a * a))
    ux, uy = (p2[0] - p1[0]) / d, (p2[1] - p1[1]) / d
    return (p1[0] + a * ux - pick_sign * h * uy, p1[1] + a * uy + pick_sign * h * ux)


# ==============================================================================
# XY KINEMATIC LAYOUT (engineered, NOT in PDF; crown at 9:00 = -X, 12:00 = +Y)
# ==============================================================================
P_CENTER  = ( 0.00,  0.00)
P_BALANCE = ( 0.00,  6.85)
P_BARREL  = (-4.10, -4.55)
P_INTER   = ( 1.65, -2.55)
P_THIRD   = ( 3.30,  0.70)
P_ESCAPE  = ( 2.85,  3.30)
P_PALLET  = ( 1.55,  4.85)

R_BARREL_P  = 5.15
R_INTER_PIN = dist(P_BARREL, P_INTER) - R_BARREL_P
R_INTER_P   = 2.86
R_3RD_PIN   = dist(P_INTER, P_THIRD) - R_INTER_P
R_3RD_P     = 2.65
R_CTR_PIN   = dist(P_THIRD, P_CENTER) - R_3RD_P
R_CTR_P     = 3.55
R_ESC_PIN   = dist(P_CENTER, P_ESCAPE) - R_CTR_P
R_ESC_P     = 1.62

R_RATCHET_P = 3.60
R_CROWN_P   = 2.30
P_CROWN = solve_circle_pair(P_BARREL, R_RATCHET_P + R_CROWN_P, (-7.20, 0.0), R_CROWN_P + 0.30, pick_sign=-1)
if P_CROWN[1] > 1.0 or P_CROWN[0] > -2.5 or math.hypot(*P_CROWN) + R_CROWN_P > 12.25:
    P_CROWN = solve_circle_pair(P_BARREL, R_RATCHET_P + R_CROWN_P, (-7.20, 0.0), R_CROWN_P + 0.30, pick_sign=+1)

R_HUB_P = 2.45
R_REV1_P = 1.92
P_REV1 = ((R_HUB_P + R_REV1_P) * math.cos(math.radians(26.0)),
          (R_HUB_P + R_REV1_P) * math.sin(math.radians(26.0)))
R_REV2_P = 1.82
P_REV2 = solve_circle_pair(P_REV1, R_REV1_P + R_REV2_P, (4.8, -2.5), 1.5, pick_sign=-1)
if P_REV2[1] > P_REV1[1]:
    P_REV2 = solve_circle_pair(P_REV1, R_REV1_P + R_REV2_P, (4.8, -2.5), 1.5, pick_sign=+1)
P_1481 = (1.15, -3.65)
R_REV2_PIN = 0.88
R_1481_P = dist(P_REV2, P_1481) - R_REV2_PIN
R_1481_PIN = 0.88
R_1482_P = 2.15
R_1482_PIN = 0.90
P_1482 = solve_circle_pair(P_1481, R_1481_PIN + R_1482_P, P_BARREL, R_RATCHET_P + R_1482_PIN, pick_sign=+1)
if P_1482[1] < -10.5 or math.hypot(*P_1482) > 10.6:
    P_1482 = solve_circle_pair(P_1481, R_1481_PIN + R_1482_P, P_BARREL, R_RATCHET_P + R_1482_PIN, pick_sign=-1)

for lbl, a, b, td in [
    ("Barrel->InterPin", P_BARREL, P_INTER, R_BARREL_P + R_INTER_PIN),
    ("Inter->3rdPin", P_INTER, P_THIRD, R_INTER_P + R_3RD_PIN),
    ("3rd->CtrPin", P_THIRD, P_CENTER, R_3RD_P + R_CTR_PIN),
    ("Ctr->EscPin", P_CENTER, P_ESCAPE, R_CTR_P + R_ESC_PIN),
    ("Ratchet->Crown", P_BARREL, P_CROWN, R_RATCHET_P + R_CROWN_P),
    ("Hub->Rev1", P_CENTER, P_REV1, R_HUB_P + R_REV1_P),
    ("Rev1->Rev2", P_REV1, P_REV2, R_REV1_P + R_REV2_P),
    ("Rev2Pin->1481", P_REV2, P_1481, R_REV2_PIN + R_1481_P),
    ("1481Pin->1482", P_1481, P_1482, R_1481_PIN + R_1482_P),
    ("1482Pin->Ratchet", P_1482, P_BARREL, R_1482_PIN + R_RATCHET_P),
]:
    assert abs(dist(a, b) - td) <= 0.03, f"Mesh error {lbl}: {dist(a, b):.3f} vs {td:.3f}"
print(f"ALL 10 ETA 2892-A2 KINEMATIC MESHES VERIFIED! P_CROWN=({P_CROWN[0]:.2f},{P_CROWN[1]:.2f})")

# Official screw anchor coordinates (engineered XY)
# 3x #5105 barrel bridge
POS_5105 = [(-7.20, 4.30), (-6.80, -2.05), (-4.20, -8.50)]
# 1x #5110 train wheel bridge
POS_5110 = (6.60, 6.50)
# 1x #5125 pallet bridge (steady pin at other end)
POS_5125 = (-1.45, 5.05)
POS_PALLET_PIN = (3.20, 5.25)
# 1x #5121 balance bridge
POS_5121 = (-7.60, 6.85)
# 3x #51134 automatic device framework bridge
POS_51134 = [(-5.80, 2.80), (7.80, 2.00), (0.00, -6.20)]
# 1x #51141 automatic device lower bridge
POS_51141 = (4.60, -6.80)
# 1x #5511 click plate screw
POS_5511 = (P_BARREL[0] + 3.15, P_BARREL[1] + 2.15)


# ==============================================================================
# GEOMETRY HELPERS
# ==============================================================================
def make_face(poly):
    if poly is None or poly.is_empty:
        return []
    if poly.geom_type == "MultiPolygon":
        return [f for g in poly.geoms for f in make_face(g)]
    if poly.geom_type != "Polygon" or poly.area < 0.02:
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


def fuse_compound(*sols):
    valid = [s for s in sols if s is not None]
    if not valid:
        return None
    if len(valid) == 1:
        return valid[0]
    return Compound(children=valid)


def make_spur_gear(cx, cy, z0, r_pitch, thickness, teeth, bore_r=0.38, spoked=0, rim_w=0.52, hub_r=0.82):
    mod = (2.0 * r_pitch) / teeth
    r_out = r_pitch + 0.90 * mod
    r_root = max(0.28, r_pitch - 1.15 * mod)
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
    if spoked >= 3 and r_root - rim_w > hub_r + 0.20:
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


def make_escape_wheel_15t(cx, cy, z0, r_pitch, thickness, bore_r=0.22):
    teeth = 15
    r_out = r_pitch + 0.16
    r_root = r_pitch - 0.42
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
    ri, ro = 0.44, r_root - 0.18
    cutters = [Point(cx, cy).buffer(bore_r, resolution=12)]
    for k in range(3):
        a0, a1 = k * 2 * math.pi / 3 + 0.28, (k + 1) * 2 * math.pi / 3 - 0.28
        sp = (
            [(cx + ro * math.cos(a0 + (a1 - a0) * t / 8), cy + ro * math.sin(a0 + (a1 - a0) * t / 8)) for t in range(9)]
            + [(cx + ri * math.cos(a1 - (a1 - a0) * t / 8), cy + ri * math.sin(a1 - (a1 - a0) * t / 8)) for t in range(9)]
        )
        cutters.append(ShPolygon(sp).buffer(0))
    return extrude_sh(poly.difference(unary_union(cutters)).buffer(0), z0, thickness)


def make_pinion_arbor(cx, cy, z0, z1, r_arbor, r_pin_p, leaves=8, pin_z=None, pin_h=0.28):
    with BuildPart() as pa:
        with BuildSketch(Plane.XY.offset(z0)):
            with Locations((cx, cy)):
                Circle(r_arbor)
        extrude(amount=z1 - z0)
    pz = (z0 + z1) * 0.5 - pin_h * 0.5 if pin_z is None else pin_z
    return Compound(children=[pa.part, make_spur_gear(cx, cy, pz, r_pin_p, pin_h, leaves, bore_r=0.0)])


def make_threaded_steel_screw(x, y, z_top, name, head_r=0.68, head_h=0.18, shank_len=0.55,
                              slot_rot=28.0, cb_z=None, mat="polished_steel", invert_z=False):
    """Polished steel screw (ETA 2892A2 PDF p. 3 specifies NO blued screws).

    When invert_z=True (dial-side screws), z_top is the outward head face facing -Z
    and the threaded shank points +Z into the mainplate.
    """
    shank_r = max(0.16, head_r * 0.42)
    if invert_z:
        z_head_bot = z_top
        z_shank_top = z_top + head_h + shank_len
        with BuildPart() as sp:
            with BuildSketch(Plane.XY.offset(z_head_bot)):
                Circle(head_r)
            extrude(amount=head_h)
            with BuildSketch(Plane.XY.offset(z_head_bot + head_h - 0.01)):
                Circle(shank_r * 0.88)
            extrude(amount=shank_len)
        slot_w = max(0.09, head_r * 0.20)
        with BuildPart() as sl:
            with BuildSketch(Plane.XY.offset(z_head_bot - 0.02)):
                with Locations((x, y)):
                    Rectangle(head_r * 1.92, slot_w, rotation=slot_rot)
            extrude(amount=0.04)
        out = [
            (name, sp.part.moved(Location((x, y, 0))), mat, "planar"),
            (f"{name}_Slot_Dark", sl.part, "dark_slot", "planar"),
        ]
        if cb_z is not None:
            cs = extrude_sh(
                Point(x, y).buffer(head_r + 0.14, resolution=16).difference(Point(x, y).buffer(head_r - 0.02, resolution=14)),
                cb_z, 0.07,
            )
            out.append((f"{name}_Counterbore", cs, "dark_race", "planar"))
        return out
    z_bot = z_top - head_h - shank_len
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top - head_h)):
            Circle(head_r)
        extrude(amount=head_h)
        try:
            te = sp.edges().filter_by(GeomType.CIRCLE).sort_by(Axis.Z)[-1:]
            if te:
                chamfer(te, length=min(0.04, head_h * 0.28))
        except Exception:
            pass
        with BuildSketch(Plane.XY.offset(z_bot + 0.06)):
            Circle(shank_r * 0.85)
        extrude(amount=max(0.08, shank_len - 0.04))
        for ti in range(3):
            tz = z_bot + 0.09 + ti * (shank_len * 0.26)
            if tz + 0.04 < z_top - head_h:
                with BuildSketch(Plane.XY.offset(tz)):
                    Circle(shank_r * 1.06)
                extrude(amount=0.04)
    slot_w = max(0.09, head_r * 0.20)
    with BuildPart() as sl:
        with BuildSketch(Plane.XY.offset(z_top - 0.03)):
            with Locations((x, y)):
                Rectangle(head_r * 1.92, slot_w, rotation=slot_rot)
        extrude(amount=0.05)
    out = [
        (name, sp.part.moved(Location((x, y, 0))), mat, "planar"),
        (f"{name}_Slot_Dark", sl.part, "dark_slot", "planar"),
    ]
    if cb_z is not None:
        cs = extrude_sh(
            Point(x, y).buffer(head_r + 0.14, resolution=16).difference(Point(x, y).buffer(head_r - 0.02, resolution=14)),
            cb_z, 0.09,
        )
        out.append((f"{name}_Counterbore", cs, "dark_race", "planar"))
    return out


def make_dimple_collar(x, y, z_surf, r_out, r_in, depth=0.08):
    return extrude_sh(
        Point(x, y).buffer(r_out, resolution=14).difference(Point(x, y).buffer(max(0.08, r_in), resolution=12)),
        z_surf - depth, depth + 0.03,
    )


def make_jewel(cx, cy, z_surf, r, name, chaton_mat="polished_steel"):
    """Pressed-in ruby jewel + chaton bonded strictly to host surface z_surf."""
    ch = extrude_sh(
        Point(cx, cy).buffer(r + 0.18, resolution=16).difference(Point(cx, cy).buffer(max(0.08, r - 0.02), resolution=14)),
        z_surf - 0.06, 0.11,
    )
    jw = extrude_sh(
        Point(cx, cy).buffer(r, resolution=16).difference(Point(cx, cy).buffer(r * 0.28, resolution=12)),
        z_surf - 0.04, 0.12,
    )
    return [(f"{name}_Chaton", ch, chaton_mat, "planar"), (name, jw, "ruby_jewel", "planar")]


def make_pillar(cx, cy, z0, z1, r=0.44):
    return extrude_sh(Point(cx, cy).buffer(r, resolution=16), z0, z1 - z0)


def make_foot(cx, cy, z0, z1, r_out=0.68, r_hole=0.34):
    ring = Point(cx, cy).buffer(r_out, resolution=20).difference(Point(cx, cy).buffer(r_hole, resolution=16))
    return extrude_sh(ring, z0, z1 - z0)


def sector_pts(r_in, r_out, a0_deg, a1_deg, n=48):
    a0, a1 = math.radians(a0_deg), math.radians(a1_deg)
    return (
        [(r_out * math.cos(a0 + (a1 - a0) * k / n), r_out * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
        + [(r_in * math.cos(a1 - (a1 - a0) * k / n), r_in * math.sin(a1 - (a1 - a0) * k / n)) for k in range(n + 1)]
    )


def make_hand_solid(cx, cy, z0, length, tail, width, angle_deg, th=0.09):
    rad = math.radians(angle_deg)
    c, s = math.cos(rad), math.sin(rad)
    pts_loc = [(-tail, -width * 0.45), (length * 0.78, -width * 0.50), (length, 0.0), (length * 0.78, width * 0.50), (-tail, width * 0.45)]
    pts = [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts_loc]
    return extrude_sh(ShPolygon(pts).buffer(0).union(Point(cx, cy).buffer(max(width * 0.95, 0.28), resolution=14)), z0, th)


def build_eta2892_rotor_shapes():
    """Inlined ETA 2892-A2 #1143/1 oscillating weight profile (from rotor_profiles.py)."""
    r_out = 12.62
    r_flange = 9.78
    full_disk = Point(0.0, 0.0).buffer(r_out, resolution=96)
    waist = ShPolygon([
        (-13.5, -13.5), (-13.5, -0.05),
        (-12.2, -0.10), (-6.4, 0.68), (-5.0, 3.2),
        (0.0, 5.40),
        (5.0, 3.2), (6.4, 0.68), (12.2, -0.10),
        (13.5, -0.05), (13.5, -13.5),
    ]).buffer(0)
    outer_2d = full_disk.intersection(waist).union(Point(0.0, 0.0).buffer(5.98, resolution=72)).buffer(0)
    outer_2d = outer_2d.intersection(Point(0.0, 0.0).buffer(r_out, resolution=96)).buffer(0)
    bore = Point(0.0, 0.0).buffer(3.92, resolution=64)
    flange_in = Point(0.0, 0.0).buffer(r_flange, resolution=96)
    stakes = []
    for i in range(16):
        ang = -172.0 + i * (164.0 / 15.0)
        st = ShBox(-0.26, r_flange - 0.14, 0.26, r_flange + 0.30)
        stakes.append(affinity.rotate(st, ang - 90.0, origin=(0, 0)))
    stakes_u = unary_union(stakes)
    body_2d = outer_2d.intersection(flange_in).difference(bore).difference(stakes_u).buffer(0)
    rim_2d = outer_2d.difference(flange_in).difference(stakes_u).buffer(0)
    collar = Point(0.0, 0.0).buffer(4.78, resolution=64).difference(Point(0.0, 0.0).buffer(3.88, resolution=64)).buffer(0)
    # Top of Oscillating_Weight_Rim lands EXACTLY at MOV_TOP_Z = +2.800 mm!
    return [
        {"name": "Oscillating_Weight_Body", "geom": body_2d, "z0": 2.360, "h": 0.320, "mat": "brushed_steel_rotor", "uv": "rotor_uv"},
        {"name": "Oscillating_Weight_Rim", "geom": rim_2d, "z0": 2.280, "h": MOV_TOP_Z - 2.280, "mat": "sunburst_steel_bright", "uv": "radial"},
        {"name": "Oscillating_Weight_Collar", "geom": collar, "z0": 2.400, "h": 0.340, "mat": "sunburst_steel", "uv": "radial"},
    ]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    args = parser.parse_args()
    out_dir = args.out_dir
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)

    parts = []

    def add(name, solid, mat, uv="planar"):
        if solid is not None:
            parts.append((name, solid, mat, uv))

    # ==========================================================================
    # DIAL SIDE (strictly non-overlapping tiers, dial seat = -0.800 mm!)
    # Hands follow ETA_2892A2.pdf p. 8 (Z0072587 Height 1 normal):
    #   F (Hour) = 0.80, E (Minute) = 1.20, G (Seconds) = 1.60 mm over dial seat
    # ==========================================================================
    add("Hands_Hour_Dial",
        make_hand_solid(0.0, 0.0, DIAL_SEAT_Z - HAND_HOUR_TOP_OVER_SEAT, 6.4, 1.4, 0.66, 40.0, 0.09),
        "polished_steel")
    add("Hands_Minute_Dial",
        make_hand_solid(0.0, 0.0, DIAL_SEAT_Z - HAND_MIN_TOP_OVER_SEAT, 10.2, 1.8, 0.46, 150.0, 0.09),
        "polished_steel")
    add("Hands_Sweep_Sec_Dial",
        make_hand_solid(0.0, 0.0, DIAL_SEAT_Z - HAND_SEC_TOP_OVER_SEAT, 11.2, 2.8, 0.18, 90.0, 0.08),
        "blued_steel")

    date_win = ShBox(-11.45, -1.16, -8.85, 1.16)
    dial_2d = Point(0, 0).buffer(12.60, resolution=96).difference(
        unary_union([date_win, Point(0, 0).buffer(0.62, resolution=24)])
    )
    add("Watch_Dial_Face", extrude_sh(dial_2d, DIAL_SEAT_Z - DIAL_THICK_REF, DIAL_THICK_REF), "dial_face", "dial_uv")
    add("Dial_Window_Frames",
        extrude_sh(ShBox(-11.65, -1.36, -8.65, 1.36).difference(date_win), DIAL_SEAT_Z - DIAL_THICK_REF - 0.04, 0.12),
        "polished_steel")

    # Under-dial stack strictly inside [-0.785, -0.020] (zero dial-side conflicts!)
    add("Dial_Washer_Shim",
        extrude_sh(Point(0, 0).buffer(2.70, resolution=48).difference(Point(0, 0).buffer(1.25, resolution=32)), -0.785, 0.040),
        "warm_gold")
    add("Dial_Hour_Wheel",
        make_spur_gear(P_CENTER[0], P_CENTER[1], -0.730, 2.55, 0.110, 38, bore_r=0.62),
        "warm_gold", "radial")
    add("Date_Cover_Plate",
        extrude_sh(Point(0, 0).buffer(8.35, resolution=72).difference(Point(0, 0).buffer(3.20, resolution=48)), -0.730, 0.070),
        "brushed_steel")
    # Official ETA #52595 (1x) & #52536 (1x) retaining plate screws (dial-side: inverted, shank points +Z!)
    for item in make_threaded_steel_screw(4.62, 4.62, -0.770, "Date_Cover_Screw_52595",
                                          head_r=0.44, head_h=0.06, shank_len=0.10, slot_rot=30.0, invert_z=True):
        add(*item)
    for item in make_threaded_steel_screw(-4.62, -4.62, -0.770, "Date_Cover_Screw_52536",
                                          head_r=0.44, head_h=0.06, shank_len=0.10, slot_rot=120.0, invert_z=True):
        add(*item)

    # Date ring #2557/1 + driving wheel #2556 + jumper #2576 + spring — strictly behind Date_Cover_Plate (-0.660) & Hour Wheel (-0.620)!
    date_2d = Point(0, 0).buffer(11.95, resolution=96).difference(Point(0, 0).buffer(8.45, resolution=72))
    add("Date_Ring_2557", extrude_sh(date_2d, -0.595, 0.125), "date_ring", "dial_uv")
    add("Date_Driving_Wheel", make_spur_gear(0.0, 5.45, -0.595, 2.35, 0.125, 32, bore_r=0.68), "warm_brass", "radial")
    j_poly = LineString([(2.4, 8.60), (0.8, 10.15), (-1.2, 8.70)]).buffer(0.38, cap_style=1)
    add("Date_Jumper_Lever", extrude_sh(j_poly, -0.595, 0.125), "polished_steel")
    add("Date_Jumper_Spring",
        extrude_sh(LineString([(3.7, 8.40), (2.6, 9.25), (1.3, 9.55)]).buffer(0.11, cap_style=1), -0.595, 0.100),
        "blued_steel")
    # Added official PDF p. 7 date parts: intermediate date wheel #2543 & date corrector #2566
    add("Date_Driving_Inter_2543", make_spur_gear(3.35, 5.85, -0.450, 1.02, 0.120, 20, bore_r=0.30), "warm_brass", "radial")
    add("Date_Driving_Corrector_2566", make_spur_gear(-4.50, 5.60, -0.450, 1.05, 0.120, 22, bore_r=0.30), "polished_steel", "radial")

    # Cannon pinion #242 + minute wheel #260
    add("Dial_Cannon_Pinion", make_spur_gear(0.0, 0.0, -0.560, 0.92, 0.540, 16, bore_r=0.40), "polished_steel")
    add("Dial_Minute_Wheel", make_spur_gear(-2.55, -0.55, -0.450, 1.58, 0.190, 28, bore_r=0.32), "warm_gold", "radial")

    # Dial-side keyless levers (ETA #435, #443/1, #445/2 + #5445 screw) strictly between date tier & mainplate
    add("Keyless_Setting_Lever_443",
        extrude_sh(LineString([(-10.2, -1.65), (-8.6, -0.40), (-7.8, 0.55)]).buffer(0.36, cap_style=1), -0.220, 0.180),
        "brushed_steel_alt")
    add("Keyless_Yoke_435",
        extrude_sh(LineString([(-3.8, -1.40), (-5.6, -1.00), (-6.7, -0.20), (-6.9, 0.55)]).buffer(0.34, cap_style=1), -0.220, 0.180),
        "polished_steel")
    add("Keyless_Yoke_Spring_440",
        extrude_sh(LineString([(-3.1, -1.85), (-4.9, -2.05), (-6.1, -1.40)]).buffer(0.14, cap_style=1), -0.220, 0.140),
        "blued_steel")
    add("Keyless_Setting_Jumper_445_2",
        extrude_sh(LineString([(-8.8, 2.15), (-6.6, 1.55), (-4.4, 2.10)]).buffer(0.28, cap_style=1), -0.220, 0.160),
        "polished_steel")
    for item in make_threaded_steel_screw(-6.60, 1.55, -0.260, "Keyless_Jumper_Screw_5445",
                                          head_r=0.46, head_h=0.06, shank_len=0.14, slot_rot=15.0, invert_z=True):
        add(*item)

    # ==========================================================================
    # MAINPLATE #100 (Ø25.60 mm EXACT — NO legacy Outer_Ring collar!)
    # ==========================================================================
    SCREW_HOLES_MM = [
        (POS_5121[0], POS_5121[1], 0.42),
        (POS_5105[0][0], POS_5105[0][1], 0.42),
        (POS_5105[1][0], POS_5105[1][1], 0.42),
        (POS_5105[2][0], POS_5105[2][1], 0.42),
        (POS_5110[0], POS_5110[1], 0.42),
        (POS_51134[0][0], POS_51134[0][1], 0.40),
        (POS_51134[1][0], POS_51134[1][1], 0.40),
        (POS_51134[2][0], POS_51134[2][1], 0.40),
        (POS_51141[0], POS_51141[1], 0.36),
        (POS_5125[0], POS_5125[1], 0.34),
        (POS_PALLET_PIN[0], POS_PALLET_PIN[1], 0.32),
    ]
    PIVOT_HOLES_MM = [
        (P_CENTER[0], P_CENTER[1], 0.56), (P_BARREL[0], P_BARREL[1], 0.56), (P_INTER[0], P_INTER[1], 0.38),
        (P_THIRD[0], P_THIRD[1], 0.36), (P_ESCAPE[0], P_ESCAPE[1], 0.36), (P_PALLET[0], P_PALLET[1], 0.28),
        (P_BALANCE[0], P_BALANCE[1], 0.52), (P_CROWN[0], P_CROWN[1], 0.42), (P_REV1[0], P_REV1[1], 0.36),
        (P_REV2[0], P_REV2[1], 0.36), (P_1481[0], P_1481[1], 0.36), (P_1482[0], P_1482[1], 0.36),
    ]
    ALL_BORES = SCREW_HOLES_MM + PIVOT_HOLES_MM
    pockets_2d = unary_union([
        Point(P_BARREL[0], P_BARREL[1]).buffer(5.50, resolution=48),
        Point(P_INTER[0], P_INTER[1]).buffer(3.25, resolution=32),
        Point(P_THIRD[0], P_THIRD[1]).buffer(3.00, resolution=32),
        Point(P_CENTER[0], P_CENTER[1]).buffer(3.90, resolution=36),
        Point(P_ESCAPE[0], P_ESCAPE[1]).buffer(2.05, resolution=24),
        Point(P_BALANCE[0], P_BALANCE[1]).buffer(5.15, resolution=48),
        ShBox(-12.90, -1.60, -3.20, 1.60),
    ]).intersection(CLIP)
    add("Mainplate_100_Floor",
        extrude_sh(CLIP.difference(unary_union([Point(bx, by).buffer(br, resolution=12) for bx, by, br in ALL_BORES])).buffer(0),
                   MP_BOT, MP_FLOOR_TOP - MP_BOT),
        "perlage_nickel")
    add("Mainplate_100_Walls",
        extrude_sh(CLIP.difference(pockets_2d).buffer(0), MP_FLOOR_TOP, MP_TOP - MP_FLOOR_TOP),
        "perlage_nickel")
    hc = (
        [make_dimple_collar(hx, hy, MP_TOP, hr + 0.16, hr, 0.08) for hx, hy, hr in ALL_BORES]
        + [make_dimple_collar(hx, hy, MP_FLOOR_TOP, hr + 0.14, hr, 0.07) for hx, hy, hr in ALL_BORES]
    )
    add("Mainplate_100_Hole_Counterbores", Compound(children=[c for c in hc if c is not None]), "dark_race")
    for jnm, (jx, jy), jr in [
        ("Mainplate_Jewel_Center", P_CENTER, 0.48),
        ("Mainplate_Jewel_Inter", P_INTER, 0.34),
        ("Mainplate_Jewel_Third", P_THIRD, 0.32),
        ("Mainplate_Jewel_Escape", P_ESCAPE, 0.32),
        ("Mainplate_Jewel_Pallet", P_PALLET, 0.26),
        ("Mainplate_Jewel_Balance", P_BALANCE, 0.46),
    ]:
        for item in make_jewel(jx, jy, MP_FLOOR_TOP, jr, jnm, chaton_mat="warm_gold"):
            add(*item)

    # Dial fastener eccentric cams (#144, PDF p. 2 & p. 5) on mainplate rim
    for idx, (fx, fy) in enumerate([(11.65, -2.50), (-11.65, 2.50)], start=1):
        add(f"Mainplate_Dial_Fastener_144_{idx}",
            extrude_sh(Point(fx, fy).buffer(0.62, resolution=16), -0.06, 0.48),
            "polished_steel")

    # ==========================================================================
    # WINDING STEM (#401, Ø0.90 mm thread ref) + PINIONS (#407, #410) + CROWN
    # ==========================================================================
    STEM_Z = 0.620
    with BuildPart() as stem:
        for x0, x1, r in [(-3.0, -4.4, 0.24), (-4.4, -7.8, 0.36), (-7.8, -9.8, 0.28), (-9.8, -17.2, 0.45)]:
            with BuildSketch(Plane.YZ.offset(x0)):
                with Locations((0.0, STEM_Z)):
                    Circle(r)
            extrude(amount=x1 - x0)
    add("Winding_Stem_401", stem.part, "polished_steel")
    add("Sliding_Pinion_407",
        make_spur_gear(0, 0, 0, 0.72, 1.15, 12, 0.36).rotate(Axis.Y, 90).moved(Location((-5.4, 0.0, STEM_Z))),
        "polished_steel")
    add("Winding_Pinion_410",
        make_spur_gear(0, 0, 0, 0.80, 0.85, 16, 0.36).rotate(Axis.Y, 90).moved(Location((-7.2, 0.0, STEM_Z))),
        "warm_brass")
    with BuildPart() as cr:
        with BuildSketch(Plane.YZ.offset(-17.0)):
            with Locations((0.0, STEM_Z)):
                Polygon(*[
                    ((2.05 if i % 2 == 0 else 1.82) * math.cos(2 * math.pi * i / 22),
                     (2.05 if i % 2 == 0 else 1.82) * math.sin(2 * math.pi * i / 22))
                    for i in range(22)
                ], align=None)
        extrude(amount=-1.90)
    add("Winding_Crown_Fluted", cr.part, "brushed_steel_alt")

    # ==========================================================================
    # HOLLOWED BARREL #180/1 (185/190/195/771) + 10-TURN COILED MAINSPRING
    # ==========================================================================
    add("Mainspring_Barrel_180_1",
        make_spur_gear(P_BARREL[0], P_BARREL[1], 0.440, R_BARREL_P, 0.390, 72, bore_r=4.40),
        "warm_brass", "radial")
    add("Barrel_Floor_180",
        extrude_sh(Point(P_BARREL[0], P_BARREL[1]).buffer(4.44, resolution=48).difference(
            Point(P_BARREL[0], P_BARREL[1]).buffer(0.60, resolution=16)), 0.440, 0.050),
        "warm_brass", "radial")
    ms_pts = [
        (P_BARREL[0] + (0.98 + i / 170.0 * 3.12) * math.cos(i / 170.0 * 10.0 * 2 * math.pi),
         P_BARREL[1] + (0.98 + i / 170.0 * 3.12) * math.sin(i / 170.0 * 10.0 * 2 * math.pi))
        for i in range(171)
    ]
    add("Mainspring_Coil_771",
        extrude_sh(LineString(ms_pts).buffer(0.082, cap_style=2, join_style=2), 0.500, 0.270),
        "blued_steel")
    add("Barrel_Lid_180",
        extrude_sh(Point(P_BARREL[0], P_BARREL[1]).buffer(4.86, resolution=48).difference(
            Point(P_BARREL[0], P_BARREL[1]).buffer(0.60, resolution=16)), 0.835, 0.045),
        "sunburst_steel", "radial")
    add("Barrel_Arbor_182",
        make_pinion_arbor(P_BARREL[0], P_BARREL[1], 0.360, 1.560, 0.50, 0.84, 10, pin_z=0.520, pin_h=0.260),
        "polished_steel")

    # ==========================================================================
    # GOING TRAIN (strictly non-overlapping axial Z-tiers above barrel lid 0.880!)
    # ==========================================================================
    add("Intermediate_Wheel_10",
        make_spur_gear(P_INTER[0], P_INTER[1], 0.890, R_INTER_P, 0.065, 42, bore_r=0.34, spoked=4, rim_w=0.38, hub_r=0.68),
        "warm_gold", "radial")
    add("Intermediate_Pinion_Arbor",
        make_pinion_arbor(P_INTER[0], P_INTER[1], 0.420, 1.180, 0.26, R_INTER_PIN, 10, pin_z=0.520, pin_h=0.240),
        "polished_steel")
    add("Third_Wheel_11",
        make_spur_gear(P_THIRD[0], P_THIRD[1], 0.960, R_3RD_P, 0.065, 40, bore_r=0.32, spoked=4, rim_w=0.36, hub_r=0.64),
        "warm_gold", "radial")
    add("Third_Wheel_Pinion_Arbor",
        make_pinion_arbor(P_THIRD[0], P_THIRD[1], 0.420, 1.180, 0.24, R_3RD_PIN, 8, pin_z=0.600, pin_h=0.220),
        "polished_steel")
    add("Second_Wheel_12",
        make_spur_gear(P_CENTER[0], P_CENTER[1], 1.030, R_CTR_P, 0.065, 48, bore_r=0.46, spoked=5, rim_w=0.42, hub_r=0.82),
        "warm_gold", "radial")
    add("Second_Wheel_Pinion_Arbor",
        make_pinion_arbor(P_CENTER[0], P_CENTER[1], -0.020, 1.420, 0.34, R_CTR_PIN, 8, pin_z=0.720, pin_h=0.220),
        "polished_steel")
    add("Escape_Wheel_9",
        make_escape_wheel_15t(P_ESCAPE[0], P_ESCAPE[1], 1.030, R_ESC_P, 0.065, bore_r=0.22),
        "warm_gold", "radial")
    add("Escape_Wheel_Pinion_Arbor",
        make_pinion_arbor(P_ESCAPE[0], P_ESCAPE[1], 0.420, 1.180, 0.20, R_ESC_PIN, 7, pin_z=0.840, pin_h=0.200),
        "polished_steel")

    ang_pe = math.atan2(P_ESCAPE[1] - P_PALLET[1], P_ESCAPE[0] - P_PALLET[0])
    pf_line = LineString([(P_PALLET[0], P_PALLET[1]),
                          (P_PALLET[0] - 1.80 * math.cos(ang_pe), P_PALLET[1] - 1.80 * math.sin(ang_pe))]).buffer(0.20, cap_style=1)
    pf_horns = unary_union([
        LineString([(P_PALLET[0], P_PALLET[1]),
                    (P_PALLET[0] + 0.92 * math.cos(ang_pe + 0.68), P_PALLET[1] + 0.92 * math.sin(ang_pe + 0.68))]).buffer(0.18),
        LineString([(P_PALLET[0], P_PALLET[1]),
                    (P_PALLET[0] + 0.92 * math.cos(ang_pe - 0.68), P_PALLET[1] + 0.92 * math.sin(ang_pe - 0.68))]).buffer(0.18),
        Point(P_PALLET[0], P_PALLET[1]).buffer(0.34, resolution=14),
    ])
    add("Pallet_Fork_710",
        extrude_sh(pf_line.union(pf_horns).difference(Point(P_PALLET[0], P_PALLET[1]).buffer(0.15)), 1.032, 0.063),
        "polished_steel")
    add("Pallet_Arbor", make_pillar(P_PALLET[0], P_PALLET[1], 0.420, 1.140, 0.14), "polished_steel")
    for snm, da in [("Pallet_Entry_Stone", 0.68), ("Pallet_Exit_Stone", -0.68)]:
        add(snm,
            extrude_sh(Point(P_PALLET[0] + 0.98 * math.cos(ang_pe + da), P_PALLET[1] + 0.98 * math.sin(ang_pe + da)).buffer(0.13, resolution=10),
                       1.036, 0.059),
            "ruby_jewel")

    # ==========================================================================
    # BRIDGES WITH INTEGRAL SEATED FEET DOWN TO MP_TOP = 0.900 mm (0.000 GAP!)
    # Explicitly separated in XY so Barrel / Train / Pallet NEVER overlap!
    # ==========================================================================
    Z_BR_BOT = 1.120
    Z_BR_TOP = 1.380

    pb_raw = LineString([POS_5125, P_PALLET, POS_PALLET_PIN]).buffer(0.66, cap_style=1)
    pb_2d = pb_raw.difference(unary_union([
        Point(P_PALLET[0], P_PALLET[1]).buffer(0.22),
        Point(*POS_5125).buffer(0.30),
        Point(*POS_PALLET_PIN).buffer(0.24),
    ]))
    pb_feet = [make_foot(POS_5125[0], POS_5125[1], MP_TOP, Z_BR_BOT + 0.04, 0.62, 0.30),
               make_pillar(POS_PALLET_PIN[0], POS_PALLET_PIN[1], MP_TOP, Z_BR_BOT + 0.04, 0.48)]
    add("Pallet_Bridge_125", fuse_compound(extrude_sh(pb_2d, Z_BR_BOT, 0.280), *pb_feet), "brushed_steel_alt")
    # Official ETA #5125 qty = 1x (steady pin locates opposite end per PDF p. 3 & p. 5)
    for item in make_threaded_steel_screw(POS_5125[0], POS_5125[1], 1.380, "Screw_5125_Pallet_1",
                                          head_r=0.38, head_h=0.14, shank_len=0.45, cb_z=1.280):
        add(*item)

    b_raw = ShPolygon([
        (-10.8, 3.2), (-8.5, 6.2), (-5.2, 5.2), (-3.8, 2.2), (-2.2, -1.0),
        (-0.8, -4.8), (-1.5, -10.0), (-5.8, -11.2), (-10.2, -8.0), (-11.6, -2.5),
    ]).buffer(0.65).intersection(CLIP_IN)
    # Subtract stem channel + pallet bridge + holes
    b_2d = b_raw.difference(pb_raw.buffer(0.25)).difference(ShBox(-12.9, -1.35, -4.2, 1.35)).difference(
        unary_union([
            Point(P_BARREL[0], P_BARREL[1]).buffer(0.60),
            Point(P_CROWN[0], P_CROWN[1]).buffer(0.46),
            *[Point(sx, sy).buffer(0.44) for sx, sy in POS_5105],
        ])
    )
    b_feet = [make_foot(sx, sy, MP_TOP, Z_BR_BOT + 0.04, 0.72, 0.38) for sx, sy in POS_5105]
    add("Barrel_Bridge_105", fuse_compound(extrude_sh(b_2d, Z_BR_BOT, Z_BR_TOP - Z_BR_BOT), *b_feet), "perlage_nickel")

    t_raw = ShPolygon([
        (-1.0, -1.2), (1.2, -5.8), (6.5, -7.8), (11.2, -5.0), (11.8, 0.5),
        (10.8, 6.2), (7.2, 9.2), (4.5, 8.0), (4.0, 3.8), (2.2, 2.0), (-0.8, 0.8),
    ]).buffer(0.65).intersection(CLIP_IN)
    # Explicitly subtract barrel bridge & pallet bridge so ZERO bridge-to-bridge interpenetration!
    t_2d = t_raw.difference(b_2d.buffer(0.28)).difference(pb_raw.buffer(0.28)).difference(
        unary_union([
            Point(P_CENTER[0], P_CENTER[1]).buffer(0.58),
            Point(P_INTER[0], P_INTER[1]).buffer(0.40),
            Point(P_THIRD[0], P_THIRD[1]).buffer(0.38),
            Point(P_ESCAPE[0], P_ESCAPE[1]).buffer(0.38),
            Point(*POS_5110).buffer(0.44),
        ])
    )
    t_feet = [make_foot(POS_5110[0], POS_5110[1], MP_TOP, Z_BR_BOT + 0.04, 0.72, 0.38),
              make_pillar(6.80, -4.60, MP_TOP, Z_BR_BOT + 0.04, 0.52),
              make_pillar(10.20, 4.50, MP_TOP, Z_BR_BOT + 0.04, 0.52)]
    add("Train_Wheel_Bridge_110", fuse_compound(extrude_sh(t_2d, Z_BR_BOT, Z_BR_TOP - Z_BR_BOT), *t_feet), "perlage_nickel")

    # Official ETA #5105 (3x) barrel bridge screws & #5110 (1x) train bridge screw
    barrel_scr_names = ["Screw_Barrel_Left_5105", "Screw_Barrel_Bot_5105_2", "Screw_Barrel_Bot_5105_3"]
    for nm, (sx, sy), rot in zip(barrel_scr_names, POS_5105, (-32.0, 48.0, 10.0)):
        for item in make_threaded_steel_screw(sx, sy, Z_BR_TOP + 0.08, nm,
                                              head_r=0.68, head_h=0.18, shank_len=0.50, slot_rot=rot, cb_z=Z_BR_TOP - 0.05):
            add(*item)
    for item in make_threaded_steel_screw(POS_5110[0], POS_5110[1], Z_BR_TOP + 0.08, "Train_Bridge_Screw_1_5110",
                                          head_r=0.70, head_h=0.18, shank_len=0.50, slot_rot=-22.0, cb_z=Z_BR_TOP - 0.05):
        add(*item)

    # Train bridge jewels bonded directly to Train_Wheel_Bridge_110 top (1.380)
    for jnm, (jx, jy), jr in [("Jewel_Train_Center", P_CENTER, 0.44), ("Jewel_Escape", P_ESCAPE, 0.40)]:
        for item in make_jewel(jx, jy, Z_BR_TOP, jr, jnm):
            add(*item)

    # ==========================================================================
    # WINDING TRAIN (NO fabricated #5415/#5423 screws; NO fake Click_Spring_17!)
    # Official click #425 + click plate #511 + screw #5511 (1x)
    # Note: real 2892A2 houses 415/417/420/516/425/511/1482 UNDER 105 (PDF p. 5);
    # placed above 105 here to match shared WatchmakerSceneBuilder.swift teardown order.
    # ==========================================================================
    add("Ratchet_Wheel_415",
        make_spur_gear(P_BARREL[0], P_BARREL[1], 1.400, R_RATCHET_P, 0.160, 48, bore_r=0.52),
        "sunburst_steel", "radial")
    add("Crown_Wheel_420",
        make_spur_gear(P_CROWN[0], P_CROWN[1], 1.400, R_CROWN_P, 0.160, 36, bore_r=1.28),
        "sunburst_steel", "radial")
    add("Crown_Wheel_Core_423",
        extrude_sh(Point(P_CROWN[0], P_CROWN[1]).buffer(1.32, resolution=32).difference(
            Point(P_CROWN[0], P_CROWN[1]).buffer(0.36, resolution=14)), 1.400, 0.160),
        "brushed_steel_alt")
    click_2d = LineString([(P_BARREL[0] + 3.2, P_BARREL[1] + 2.0),
                           (P_BARREL[0] + 1.8, P_BARREL[1] + 3.5),
                           (P_BARREL[0] - 0.3, P_BARREL[1] + 3.9)]).buffer(0.20, cap_style=1)
    add("Click_Pawl_425", extrude_sh(click_2d, 1.400, 0.130), "polished_steel")
    # Official click plate #511 (named Click_Pawl_Plate_511 so viewer.html maps to clickPawl)
    click_plate_2d = Point(*POS_5511).buffer(0.88, resolution=24).union(
        LineString([POS_5511, (P_BARREL[0] + 2.2, P_BARREL[1] + 3.2)]).buffer(0.45, cap_style=1)
    ).difference(Point(*POS_5511).buffer(0.28, resolution=14))
    add("Click_Pawl_Plate_511", extrude_sh(click_plate_2d, 1.540, 0.080), "brushed_steel_alt")
    for item in make_threaded_steel_screw(POS_5511[0], POS_5511[1], 1.660, "Screw_Click_5511",
                                          head_r=0.40, head_h=0.10, shank_len=0.22, slot_rot=35.0):
        add(*item)

    # ==========================================================================
    # BALANCE #721 + HAIRSPRING + STOP LEVER #9433 + BALANCE COCK #121/4 (0 GAP!)
    # ==========================================================================
    BX, BY = P_BALANCE
    with BuildPart() as bal:
        with BuildSketch(Plane.XY.offset(1.260)):
            with Locations((BX, BY)):
                Circle(4.85)
                Circle(4.18, mode=Mode.SUBTRACT)
        extrude(amount=0.240)
        with BuildSketch(Plane.XY.offset(1.320)):
            for ang in (0, 120, 240):
                with Locations((BX + 2.15 * math.cos(math.radians(ang)), BY + 2.15 * math.sin(math.radians(ang)))):
                    Rectangle(4.30, 0.34, rotation=ang)
            with Locations((BX, BY)):
                Circle(0.64)
        extrude(amount=0.120)
    add("Balance_Wheel_721", bal.part, "warm_gold")
    add("Balance_Staff_Arbor", make_pillar(BX, BY, MP_FLOOR_TOP, 1.980, 0.20), "polished_steel")
    hs_pts = [
        (BX + (0.60 + i / 169.0 * 2.40) * math.cos(i / 169.0 * 9.5 * 2 * math.pi),
         BY + (0.60 + i / 169.0 * 2.40) * math.sin(i / 169.0 * 9.5 * 2 * math.pi))
        for i in range(170)
    ]
    add("Hairspring_Nivarox_Alloy",
        extrude_sh(LineString(hs_pts).buffer(0.042, cap_style=2, join_style=2), 1.540, 0.080),
        "polished_steel")
    # Added official PDF p. 6 stop/hacking lever #9433 (clear outside balance rim radius 4.85!)
    add("Balance_Stop_Lever_9433",
        extrude_sh(LineString([(-5.80, 4.90), (-5.50, 6.20), (-5.18, 7.35)]).buffer(0.15, cap_style=1), 1.280, 0.140),
        "polished_steel")

    Z_BC_BOT, Z_BC_TOP = 1.680, 1.940
    bc_2d = Point(BX, BY).buffer(1.74, resolution=32).union(Point(*POS_5121).buffer(1.32, resolution=24)).union(
        ShPolygon([(-7.3, 6.00), (-4.8, 6.28), (-1.4, 5.78), (-1.4, 7.92), (-4.8, 7.42), (-7.3, 7.70)]).buffer(0.26)
    ).difference(unary_union([
        Point(BX, BY).buffer(0.88),
        Point(*POS_5121).buffer(0.44),
        ShBox(-6.20, 6.54, -3.50, 7.16),
    ])).intersection(CLIP_IN)
    bc_foot = make_foot(POS_5121[0], POS_5121[1], MP_TOP, Z_BC_BOT + 0.04, 0.72, 0.38)
    add("Balance_Cock_Etachron_121_4", fuse_compound(extrude_sh(bc_2d, Z_BC_BOT, Z_BC_TOP - Z_BC_BOT), bc_foot), "brushed_steel_cock")
    add("Etachron_Regulator_303_5",
        extrude_sh(Point(BX, BY).buffer(1.44, resolution=24).difference(Point(BX, BY).buffer(0.94)).union(
            LineString([(BX + 0.92, BY + 0.40), (BX + 2.58, BY + 1.20)]).buffer(0.20)), Z_BC_TOP, 0.080),
        "polished_steel")
    with BuildPart() as inc:
        with BuildSketch(Plane.XY.offset(1.985)):
            with Locations((BX, BY)):
                Circle(0.95)
                Circle(0.73, mode=Mode.SUBTRACT)
        extrude(amount=0.055)
    add("Incabloc_Lyre_Spring_Clip", inc.part, "polished_steel")
    for item in make_jewel(BX, BY, Z_BC_TOP, 0.70, "Jewel_Incabloc_Balance"):
        add(*item)
    for item in make_threaded_steel_screw(POS_5121[0], POS_5121[1], Z_BC_TOP + 0.08, "Screw_5121_Balance_Cock",
                                          head_r=0.70, head_h=0.18, shank_len=0.55, slot_rot=25.0, cb_z=Z_BC_TOP - 0.05):
        add(*item)

    # ==========================================================================
    # AUTOMATIC MODULE (#1141 lower bridge + #1481/#1482/#1485/#1488 + #1134 bridge)
    # ==========================================================================
    Z_AUTO_LOW_BOT, Z_AUTO_LOW_TOP = 1.420, 1.560
    al_2d = Point(*POS_51141).buffer(1.45, resolution=24).union(
        LineString([POS_51141, P_1482, P_1481]).buffer(0.72, cap_style=1)
    ).difference(unary_union([
        Point(*POS_51141).buffer(0.36),
        Point(*P_1481).buffer(0.34),
        Point(*P_1482).buffer(0.34),
    ])).intersection(CLIP_IN)
    al_foot = make_foot(POS_51141[0], POS_51141[1], MP_TOP, Z_AUTO_LOW_BOT + 0.04, 0.68, 0.32)
    add("Auto_Lower_Bridge_1141",
        fuse_compound(extrude_sh(al_2d, Z_AUTO_LOW_BOT, Z_AUTO_LOW_TOP - Z_AUTO_LOW_BOT), al_foot),
        "brushed_steel_alt")
    for item in make_threaded_steel_screw(POS_51141[0], POS_51141[1], Z_AUTO_LOW_TOP + 0.07, "Auto_Bridge_Screw_2_51141",
                                          head_r=0.46, head_h=0.12, shank_len=0.35, slot_rot=18.0, cb_z=Z_AUTO_LOW_TOP - 0.04):
        add(*item)

    # Auto gears (strictly layered between 1141 top 1.560 and 1134 bottom 2.040!)
    add("Ratchet_Driver_1482",
        make_spur_gear(P_1482[0], P_1482[1], 1.580, R_1482_P, 0.140, 32, bore_r=0.36),
        "sunburst_steel_dark", "radial")
    add("Ratchet_Driver_Pinion_1482",
        make_pinion_arbor(P_1482[0], P_1482[1], 1.440, 1.880, 0.30, R_1482_PIN, 10, pin_z=1.590, pin_h=0.160),
        "polished_steel")
    add("Reduction_Wheel_1481",
        make_spur_gear(P_1481[0], P_1481[1], 1.740, R_1481_P, 0.140, 34, bore_r=0.34, spoked=3, rim_w=0.36, hub_r=0.66),
        "sunburst_steel", "radial")
    add("Reduction_Pinion_1481",
        make_pinion_arbor(P_1481[0], P_1481[1], 1.440, 1.980, 0.28, R_1481_PIN, 10, pin_z=1.750, pin_h=0.160),
        "polished_steel")
    add("Bearing_Drive_Gear_1497",
        make_spur_gear(P_CENTER[0], P_CENTER[1], 1.900, R_HUB_P, 0.130, 34, bore_r=0.88),
        "sunburst_steel_dark", "radial")
    add("Reversing_Wheel_1_1488",
        make_spur_gear(P_REV1[0], P_REV1[1], 1.900, R_REV1_P, 0.130, 30, bore_r=0.36),
        "red_reverser", "radial")
    add("Reversing_Pinion_1488",
        make_pinion_arbor(P_REV1[0], P_REV1[1], 1.580, 2.180, 0.28, 0.80, 10, pin_z=1.760, pin_h=0.160),
        "polished_steel")
    add("Reversing_Wheel_2_1485",
        make_spur_gear(P_REV2[0], P_REV2[1], 1.900, R_REV2_P, 0.130, 30, bore_r=0.36),
        "red_reverser", "radial")
    add("Reversing_Pinion_1489",
        make_pinion_arbor(P_REV2[0], P_REV2[1], 1.580, 2.180, 0.28, R_REV2_PIN, 10, pin_z=1.760, pin_h=0.160),
        "polished_steel")

    # Auto Device Framework Bridge #1134 (includes "Bridge" -> recognized as parent of reverser jewels & 51134 counterbores!)
    Z_AUTO_BOT, Z_AUTO_TOP = 2.040, 2.220
    auto_2d = ShPolygon(sector_pts(3.55, 8.35, -18.0, 202.0, 56)).union(
        Point(0, 0).buffer(3.70, resolution=36)
    ).union(
        Point(*POS_51134[2]).buffer(1.25, resolution=24)
    ).difference(Point(0, 0).buffer(2.20, resolution=24)).difference(
        Point(P_BALANCE[0], P_BALANCE[1]).buffer(5.15, resolution=36)
    ).difference(unary_union([
        *[Point(sx, sy).buffer(0.42) for sx, sy in POS_51134],
        Point(P_REV1[0], P_REV1[1]).buffer(0.38),
        Point(P_REV2[0], P_REV2[1]).buffer(0.38),
    ])).intersection(CLIP_IN)
    auto_feet = [make_foot(sx, sy, MP_TOP, Z_AUTO_BOT + 0.04, 0.72, 0.36) for sx, sy in POS_51134]
    add("Auto_Device_Framework_Bridge_1134",
        fuse_compound(extrude_sh(auto_2d, Z_AUTO_BOT, Z_AUTO_TOP - Z_AUTO_BOT), *auto_feet),
        "brushed_steel")

    # 3x official #51134 screws (PDF p. 3 & p. 6 qty = 3x!)
    for nm, (sx, sy), rot in zip(
        ["Screw_51134_Auto_Left", "Screw_51134_Auto_Right", "Screw_51134_Auto_Top"],
        POS_51134, (-18.0, 42.0, 8.0),
    ):
        for item in make_threaded_steel_screw(sx, sy, Z_AUTO_TOP + 0.06, nm,
                                              head_r=0.60, head_h=0.14, shank_len=0.45, slot_rot=rot, cb_z=Z_AUTO_TOP - 0.05):
            add(*item)
    # Reverser jewels bonded strictly into Auto_Device_Framework_Bridge_1134 top (2.220)
    for jnm, (jx, jy), jr in [("Jewel_Reverser_1", P_REV1, 0.40), ("Jewel_Reverser_2", P_REV2, 0.40)]:
        for item in make_jewel(jx, jy, Z_AUTO_TOP, jr, jnm):
            add(*item)

    # ==========================================================================
    # GIANT CENTRAL BALL-BEARING HUB #1497 + 3x #51497 SCREWS + #1143/1 ROTOR
    # NOTE: NO ruby jewel in rotor hub (per official ETA_2892A2.pdf p. 6)!
    # Rotor rim top lands EXACTLY at MOV_TOP_Z = +2.800 mm (3.600 mm movement height!)
    # ==========================================================================
    with BuildPart() as hub:
        with BuildSketch(Plane.XY.offset(2.220)):
            Circle(4.45)
            Circle(2.85, mode=Mode.SUBTRACT)
        extrude(amount=0.340)
        with BuildSketch(Plane.XY.offset(2.260)):
            Circle(2.15)
        extrude(amount=0.300)
    add("Ball_Bearing_Hub_1497", hub.part, "sunburst_steel", "radial")
    add("Bearing_Race_Dark",
        extrude_sh(Point(0, 0).buffer(2.92, resolution=40).difference(Point(0, 0).buffer(2.10, resolution=32)), 2.260, 0.220),
        "dark_race")
    with BuildPart() as balls:
        for k in range(11):
            a = k * 2.0 * math.pi / 11.0
            with Locations((2.52 * math.cos(a), 2.52 * math.sin(a), 2.410)):
                Sphere(0.18)
    add("Rotor_Bearing_Balls", balls.part, "polished_steel")
    # 3x official #51497 ball-bearing screws (PDF p. 3 & p. 6; named Rotor_Mount_Screw_51497_* for viewer.html)
    for k in range(3):
        a = math.radians(90 + k * 120)
        sx, sy = 1.45 * math.cos(a), 1.45 * math.sin(a)
        for item in make_threaded_steel_screw(sx, sy, 2.620, f"Rotor_Mount_Screw_51497_{k+1}",
                                              head_r=0.34, head_h=0.10, shank_len=0.28, slot_rot=90 + k * 120):
            add(*item)

    for rs in build_eta2892_rotor_shapes():
        add(rs["name"], extrude_sh(rs["geom"], rs["z0"], rs["h"]), rs["mat"], rs["uv"])

    manifest = []
    for nm, sol, mat, uv in parts:
        sp = os.path.join(out_dir, f"{nm}.stl")
        export_stl(sol, sp, tolerance=0.060, angular_tolerance=0.28)
        manifest.append({"name": nm, "stl": sp, "material": mat, "uv_mode": uv})
    with open(os.path.join(out_dir, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"EXPORTED {len(manifest)} ETA 2892-A2 STLS TO {out_dir}")
    print(f"DATUM CHECK: DIAL_SEAT_Z={DIAL_SEAT_Z:.3f}, MOV_TOP_Z={MOV_TOP_Z:.3f}, HEIGHT={MOV_TOP_Z - DIAL_SEAT_Z:.3f} mm")


if __name__ == "__main__":
    main()

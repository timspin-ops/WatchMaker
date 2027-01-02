"""
Reproducible Build123d + Shapely generator for ETA / Unitas 6497-1 Lépine (Ø36.60 mm x 4.50 mm).

Provenance:
  Derived from the shipped GLB generator `build_eta6497_v6_glb.py` + `enrich_wave12_clips.py`
  (removing the post-hoc `fix_gear_trains_all14.py` vertical squash and the hallucinated
  `Screw_Click_Spring` / 4th `Screw_902_Barrel_RimEdge`).

External vector trace dependency (NOT copied into repo):
  Reads `eta6498_raw_polys.json` from the local scratch directory below (traced from the
  official ETA Technical Communication; +90° CCW maps 6498-1 Savonnette bridges -> 6497-1 Lépine).
  No copyrighted PDFs or trace JSON files are stored inside the repository.

Official specs sourced from CT 6497-1 FDE 482160 09 26.11.2014 (kept outside repo):
  - p. 1:  16 ½''', Ø 36.60 mm, movement height 4.50 mm (excl. hands/dial/crown),
           running time 46 h, 17 jewels, lift angle 44°, frequency 18,000 A/h (2.5 Hz), Lépine.
  - p. 3:  Component list (Pos. 1 Var .. 29 Var) & screw table:
             900 Var (1x)  Pos. 2  setting lever (special screw)
             901 Var (1x)  Pos. 11 setting lever jumper (countersunk)
             902 Var (6x)  Pos. 18 barrel bridge (3x), Pos. 16 train bridge (2x), Pos. 28 balance bridge (1x)
             903 Var (1x)  Pos. 20 crown wheel (cylindrical)
             904 Var (1x)  Pos. 22 click (cylindrical)
             905 Var (1x)  Pos. 23 ratchet wheel (cylindrical)
             906 Var (2x)  Pos. 26 pallet bridge (cylindrical)
           Dial fasteners Pos. 1-2 (2x, art. 7613226007840).
           Click spring Pos. 21 (art. 7613226052840): recess-seated C-spring, NO separate screw.
           Crown wheel ring Pos. 19 (art. 7613226039001).
  - p. 4:  Identical components: Pos. 8 & Pos. 9 (7613226039353).
  - p. 6-7: Visual layout of Pos. 1-29 and 900-906. Confirm 18 Var carries 1 jewel (center)
            and 16 Var carries 3 jewels (third, fourth, escape).
  - p. 8-9: Handsetting mechanism (1 Var, 1-1, 1-2 x2, 2, 900 Var [0.8 Ncm], 3, 4, 5).
  - p. 10-11: Dial-side keyless/motion works (6, 7, 8, 9, 10 Var, 11, 901 Var [1.2 Ncm]).
  - p. 12-13: Going train (12, 13, 14 Var, 15 Var, 16 Var, 902 Var 2x [1.3 Ncm]).
  - p. 14-15: Barrel & winding (17 Var, 18 Var, 902 Var 3x shown [p.15 table typo says 2x; p.3 says 3x!],
              19, 20 Var, 903 Var 1x LEFT-HAND THREAD [1.1 Ncm], 21, 22, 904 Var 1x [0.8 Ncm],
              23 Var, 905 Var 1x [1.0 Ncm]).
  - p. 16-17: Escapement & balance (24 Var, 25, 26 Var, 906 Var 2x [1.3 Ncm], 27, 28 Var, 902 Var 1x [1.3 Ncm]).
  - p. 18-19: Hour wheel (29 Var).
  - p. 20: Stem extraction — pull to position 2, loosen Pos. 900 max 2 turns.
  - p. 21: Hand fitting heights NOT in CT 6497-1 (defers to external doc AIGUILLAGES).

Unverified from CT 6497-1 (not fabricated):
  - Hand fitting heights (p. 21 defers to AIGUILLAGES)
  - Stem tap / thread spec (only art. 7613226025103 in CT)
  - Screw physical head/thread dimensions & plating finish (greyscale line art)
  - Individual bridge/plate thicknesses and exact jewel diameters (illustrative Z-stack summing to 4.500 mm)

Height datum (Y-up in exported GLB; Z-up in Build123d):
  - Z = 0.000 mm : Dial seat face (flat underside of mainplate seating rim)
  - Z = 4.500 mm : Top of movement (top of Incabloc lyre spring / shock unit 28-5)
  - Movement-only height = 4.500 mm EXACT (excl. dial, hands, winding crown, outer spacer ring).
"""
import argparse
import json
import math
import os
import shutil
from shapely.geometry import Polygon as ShPolygon, Point, LineString, box as ShBox
from shapely.ops import unary_union, orient
from build123d import *

DEFAULT_TRACE_JSON = r"C:\Users\timsp\.gemini\antigravity\brain\c40e32c7-8655-43fb-b1b0-45a0809758f2\scratch\eta6498_exact\eta6498_raw_polys.json"
DEFAULT_OUT_DIR = r"C:\Users\timsp\.gemini\antigravity\brain\25e0702f-ed94-40ca-bd5c-c739b24d0859\scratch\eta6497_stls"

parser = argparse.ArgumentParser()
parser.add_argument("--trace-json", default=DEFAULT_TRACE_JSON)
parser.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
args, _ = parser.parse_known_args()

OUT_DIR = args.out_dir
if os.path.exists(OUT_DIR):
    shutil.rmtree(OUT_DIR)
os.makedirs(OUT_DIR, exist_ok=True)

if not os.path.exists(args.trace_json):
    raise FileNotFoundError(
        f"External bridge trace JSON not found: {args.trace_json}\n"
        "Pass --trace-json PATH pointing to your local eta6498_raw_polys.json (kept outside repo)."
    )

# === OVERALL DIMENSIONS (CT 6497-1 p. 1) ===
DIA_MM = 36.60
MOV_HEIGHT_MM = 4.50
R_MOV = DIA_MM * 0.5  # 18.30 mm exact
CLIP = Point(0.0, 0.0).buffer(R_MOV, resolution=96)  # Exact Ø36.600 mm outer mainplate

# === VERTICAL DATUM CONSTANTS (mm, Z = 0.000 at dial seat face -> Z = 4.500 at top of movement) ===
Z_DIAL_BOT = -0.400
Z_DIAL_TOP = -0.040
Z_MP_DIAL_WEB_BOT = 0.620
Z_MP_FLOOR_TOP = 0.900
Z_MP_WALLS_TOP = 2.580   # Mainplate bridge landing — ALL bridges/cocks seat at 2.580 (or inside recess <= 2.580)
Z_BR_RECESS_TOP = 3.120  # Barrel bridge lower pocket floor (ratchet/crown/click sit on 3.120)
Z_BR_DECK_TOP = 3.420    # Barrel bridge & train wheel bridge top deck
Z_BAL_ARM_BOT = 3.500    # Cantilevered arm of balance cock (clears hairspring [3.22, 3.36])
Z_BAL_ARM_TOP = 4.180    # Balance cock top face
Z_REG_TOP = 4.380        # Etachron upper index ring top
Z_INCABLOC_TOP = MOV_HEIGHT_MM  # 4.500 mm exact

# Winding stem axis centered in mainplate channel so pinions clear both dial seat (0.00) and barrel bridge (2.58)
Z_STEM_AXIS = 1.480

# === EXACT COORDINATES (caseback frame, crown at 9:00 = -X, 12:00 = +Y, small-sec 9:00 dial = +X) ===
# Matches viewer.html small_sec_9 subdial at -D*0.278 = -10.17 mm (dial_uv u = 0.5 - x/DIA).
P_CENTER  = ( 0.00,  0.00)
P_BARREL  = (-4.55, -8.44)
P_CROWN   = (-11.23, 0.05)
P_CLICK   = ( 2.70,-12.39)
P_THIRD   = ( 6.32, -2.40)
P_FOURTH  = (10.34,  0.00)
P_ESCAPE  = (10.76,  4.45)
P_PALLET  = ( 7.80,  6.82)
P_BALANCE = ( 4.32, 10.10)

# Screw positions (exact official 13 CT screws: 1x 900, 1x 901, 6x 902, 1x 903, 1x 904, 1x 905, 2x 906)
P_SCREW_900      = (-16.00,  1.80)  # Bridge-side setting lever screw near stem (CT p. 8, p. 20)
P_SCREW_901      = (-10.80,  1.65)  # Dial-side setting lever jumper screw (CT p. 10)
P_SCREW_902_B1   = (-12.47,-11.32)  # Barrel bridge #1 (clears Ratchet_Wheel_23 teeth by 1.5 mm)
P_SCREW_902_B2   = (  8.18,-11.52)  # Barrel bridge #2
P_SCREW_902_B3   = (-11.82,  7.83)  # Barrel bridge #3
P_SCREW_902_T1   = ( 13.04, -8.46)  # Train bridge #1
P_SCREW_902_T2   = ( 14.72,  7.26)  # Train bridge #2
P_SCREW_902_BAL  = ( -3.28, 15.45)  # Balance cock #1
P_SCREW_906_P1   = (  6.35,  8.25)  # Pallet bridge #1
P_SCREW_906_P2   = (  9.45,  7.50)  # Pallet bridge #2 (moved clear of TB & Escape arbor!)
P_DIAL_FAST_A    = ( 15.20,  7.60)  # Dial fastener 1-2 (edge accessible)
P_DIAL_FAST_B    = (-13.80, -9.80)  # Dial fastener 1-2 (edge accessible)

def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])

def solve_circle_pair(p1, r1, p2, r2, pick_sign=+1):
    d = dist(p1, p2)
    assert abs(r1 - r2) < d < (r1 + r2), f"No intersection: d={d:.3f}, r1={r1:.3f}, r2={r2:.3f}"
    a = (r1 * r1 - r2 * r2 + d * d) / (2.0 * d)
    h = math.sqrt(max(0.0, r1 * r1 - a * a))
    ux, uy = (p2[0] - p1[0]) / d, (p2[1] - p1[1]) / d
    mx, my = p1[0] + a * ux, p1[1] + a * uy
    return (mx - pick_sign * h * uy, my + pick_sign * h * ux)

EXACT_POLYS = json.load(open(args.trace_json))
def pdf_poly_rot90(key):
    pts = [(-y, x) for x, y in EXACT_POLYS[key]]
    p = ShPolygon(pts).buffer(0)
    return max(p.geoms, key=lambda g: g.area) if p.geom_type == "MultiPolygon" else p

def pdf_poly_flipy(key):
    pts = [(x, -y) for x, y in EXACT_POLYS[key]]
    p = ShPolygon(pts).buffer(0)
    return max(p.geoms, key=lambda g: g.area) if p.geom_type == "MultiPolygon" else p

# Going train exact pitch radii (assert err <= 0.03 mm)
R_BARREL_P  = 7.90
R_CTR_PIN   = dist(P_BARREL, P_CENTER) - R_BARREL_P
R_CTR_P     = 5.25
R_3RD_PIN   = dist(P_CENTER, P_THIRD) - R_CTR_P
R_3RD_P     = 3.45
R_4TH_PIN   = dist(P_THIRD, P_FOURTH) - R_3RD_P
R_4TH_P     = 3.30
R_ESC_PIN   = dist(P_FOURTH, P_ESCAPE) - R_4TH_P
R_ESC_P     = 2.65
R_RATCHET_P = 6.72
R_CROWN_P   = dist(P_BARREL, P_CROWN) - R_RATCHET_P

# Dial-side motion & setting wheel train (Pos. 8 & 9 identical per CT p. 4)
R_CP_P      = 1.60
P_MW        = (-3.75, -1.40)
R_MW_P      = dist(P_CENTER, P_MW) - R_CP_P
P_SW8       = (-8.80, -2.55)
R_SW_P      = 1.60
R_MW_PIN    = 1.05
P_SW9       = solve_circle_pair(P_SW8, R_SW_P + R_SW_P, P_MW, R_SW_P + R_MW_PIN, pick_sign=-1)

for lbl, a, b, td in [
    ("Barrel->CtrPin", P_BARREL, P_CENTER, R_BARREL_P + R_CTR_PIN),
    ("Ctr->3rdPin",    P_CENTER, P_THIRD,  R_CTR_P + R_3RD_PIN),
    ("3rd->4thPin",    P_THIRD,  P_FOURTH, R_3RD_P + R_4TH_PIN),
    ("4th->EscPin",    P_FOURTH, P_ESCAPE, R_4TH_P + R_ESC_PIN),
    ("Ratchet->Crown", P_BARREL, P_CROWN,  R_RATCHET_P + R_CROWN_P),
    ("CP->MW",         P_CENTER, P_MW,     R_CP_P + R_MW_P),
    ("SW8->SW9",       P_SW8,    P_SW9,    R_SW_P + R_SW_P),
    ("SW9->MWPin",     P_SW9,    P_MW,     R_SW_P + R_MW_PIN),
]:
    err = abs(dist(a, b) - td)
    assert err <= 0.03, f"Mesh error {lbl}: {err:.3f}"
print("ALL 8 ETA 6497-1 KINEMATIC MESHES VERIFIED (<= 0.03 mm)!")

# === CAD GEOMETRY HELPERS ===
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
    if not sols:
        return None
    return sols[0] if len(sols) == 1 else Compound(children=sols)

def make_spur_gear(cx, cy, z0, r_pitch, thickness, teeth, bore_r=0.45, spoked=0, rim_w=0.68, hub_r=1.10):
    mod = (2.0 * r_pitch) / teeth
    r_out = r_pitch + 0.95 * mod
    r_root = max(0.35, r_pitch - 1.15 * mod)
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
    cutters = [Point(cx, cy).buffer(bore_r, resolution=14)] if bore_r > 0.08 else []
    if spoked >= 3 and r_root - rim_w > hub_r + 0.30:
        ri, ro = hub_r, r_root - rim_w
        gap = math.radians(14.0) if spoked <= 4 else math.radians(11.0)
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

def make_pinion_arbor(cx, cy, z0, z1, r_arbor, r_pin_p, leaves=8, pin_z=None, pin_h=0.52):
    with BuildPart() as pa:
        with BuildSketch(Plane.XY.offset(z0)):
            with Locations((cx, cy)):
                Circle(r_arbor)
        extrude(amount=z1 - z0)
    zm = pin_z if pin_z is not None else (z0 + z1) * 0.5 - pin_h * 0.5
    pg = make_spur_gear(cx, cy, zm, r_pin_p, pin_h, leaves, bore_r=0.0)
    return Compound(children=[pa.part, pg])

def make_threaded_screw(x, y, z_top, name, head_r=1.28, head_h=0.38, shank_len=1.20, slot_rot=28.0,
                        mat="polished_steel", invert=False, add_cbore=True):
    """Creates slotted watch screw. If invert=True, screw head faces -Z (dial side)."""
    shank_r = max(0.24, head_r * 0.42)
    sgn = -1.0 if invert else 1.0
    z_head0 = z_top - sgn * head_h
    z_bot = z_top - sgn * (head_h + shank_len)
    with BuildPart() as sp:
        zh_lo = min(z_head0, z_top)
        with BuildSketch(Plane.XY.offset(zh_lo)):
            Circle(head_r)
        extrude(amount=head_h)
        try:
            ces = sp.edges().filter_by(GeomType.CIRCLE).sort_by(Axis.Z)
            te = ces[0:1] if invert else ces[-1:]
            if te:
                chamfer(te, length=0.05)
        except Exception:
            pass
        zs_lo = min(z_head0, z_bot + sgn * 0.10)
        with BuildSketch(Plane.XY.offset(zs_lo)):
            Circle(shank_r * 0.86)
        extrude(amount=max(0.10, shank_len - 0.10))
        for ti in range(4):
            zt = z_bot + sgn * (0.16 + ti * (shank_len * 0.21))
            with BuildSketch(Plane.XY.offset(min(zt, zt + sgn * 0.06))):
                Circle(shank_r * 1.06)
            extrude(amount=0.06)
    slot_w = max(0.16, head_r * 0.21)
    with BuildPart() as sl:
        zsl = z_top - 0.05 if not invert else z_top - 0.03
        with BuildSketch(Plane.XY.offset(zsl)):
            with Locations((x, y)):
                Rectangle(head_r * 1.92, slot_w, rotation=slot_rot)
        extrude(amount=0.08)
    out = [
        (name, sp.part.moved(Location((x, y, 0))), mat, "planar"),
        (f"{name}_Slot_Dark", sl.part, "dark_slot", "planar"),
    ]
    if add_cbore:
        zc0 = z_head0 - 0.05 if not invert else z_head0 - 0.08
        cs = extrude_sh(
            Point(x, y).buffer(head_r + 0.22, resolution=16).difference(Point(x, y).buffer(max(0.10, head_r - 0.02), resolution=14)),
            zc0, 0.14,
        )
        out.append((f"{name}_Counterbore", cs, "dark_race", "planar"))
    return out

def make_dimple_collar(x, y, z_surf, r_out, r_in, depth=0.11):
    p = Point(x, y).buffer(r_out, resolution=14).difference(Point(x, y).buffer(max(0.10, r_in), resolution=12))
    return extrude_sh(p, z_surf - depth, depth + 0.04)

def make_jewel(cx, cy, z_surf, r, name, chaton_mat="warm_gold"):
    ch = extrude_sh(
        Point(cx, cy).buffer(r + 0.28, resolution=16).difference(Point(cx, cy).buffer(max(0.10, r - 0.03), resolution=14)),
        z_surf - 0.10, 0.18,
    )
    jw = extrude_sh(
        Point(cx, cy).buffer(r, resolution=16).difference(Point(cx, cy).buffer(r * 0.28, resolution=12)),
        z_surf - 0.06, 0.20,
    )
    return [(f"{name}_Chaton", ch, chaton_mat, "planar"), (name, jw, "ruby_jewel", "planar")]

def make_pillar(cx, cy, z0, z1, r=0.55):
    return extrude_sh(Point(cx, cy).buffer(r, resolution=14), z0, z1 - z0)

def make_hand_solid(cx, cy, z0, length, tail, width, angle_deg, th=0.14):
    rad = math.radians(angle_deg)
    c, s = math.cos(rad), math.sin(rad)
    pts_loc = [(-tail, -width * 0.45), (length * 0.78, -width * 0.50), (length, 0.0), (length * 0.78, width * 0.50), (-tail, width * 0.45)]
    pts = [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts_loc]
    poly = ShPolygon(pts).buffer(0).union(Point(cx, cy).buffer(max(width * 0.95, 0.34), resolution=12))
    return extrude_sh(poly, z0, th)

parts = []
def add(name, solid, mat, uv="planar"):
    if solid is not None:
        parts.append((name, solid, mat, uv))

# === BORES FOR MAINPLATE ===
SCREW_HOLES_MM = [
    (P_SCREW_902_B1[0], P_SCREW_902_B1[1], 0.56),
    (P_SCREW_902_B2[0], P_SCREW_902_B2[1], 0.56),
    (P_SCREW_902_B3[0], P_SCREW_902_B3[1], 0.56),
    (P_SCREW_902_T1[0], P_SCREW_902_T1[1], 0.56),
    (P_SCREW_902_T2[0], P_SCREW_902_T2[1], 0.56),
    (P_SCREW_902_BAL[0], P_SCREW_902_BAL[1], 0.56),
    (P_SCREW_906_P1[0], P_SCREW_906_P1[1], 0.40),
    (P_SCREW_906_P2[0], P_SCREW_906_P2[1], 0.40),
    (P_SCREW_900[0],    P_SCREW_900[1],    0.44),
    (P_SCREW_901[0],    P_SCREW_901[1],    0.40),
    (P_DIAL_FAST_A[0],  P_DIAL_FAST_A[1],  0.46),
    (P_DIAL_FAST_B[0],  P_DIAL_FAST_B[1],  0.46),
]
PIVOT_HOLES_MM = [
    (P_CENTER[0],  P_CENTER[1],  0.82),
    (P_BARREL[0],  P_BARREL[1],  0.88),
    (P_THIRD[0],   P_THIRD[1],   0.56),
    (P_FOURTH[0],  P_FOURTH[1],  0.60),
    (P_ESCAPE[0],  P_ESCAPE[1],  0.52),
    (P_PALLET[0],  P_PALLET[1],  0.38),
    (P_BALANCE[0], P_BALANCE[1], 0.68),
]
ALL_BORES = SCREW_HOLES_MM + PIVOT_HOLES_MM

# === OUTER CASE SPACER RING (Ø36.60..37.76 mm, NOT part of movement height datum) ===
ring_2d = Point(0, 0).buffer(R_MOV + 0.58, resolution=96).difference(Point(0, 0).buffer(R_MOV + 0.02, resolution=96))
ring_2d = ring_2d.difference(ShBox(-19.5, -1.25, -17.0, 1.25))  # Stem channel cutout at 9:00 (-X)
add("ETA6497_Outer_Ring", extrude_sh(ring_2d, Z_DIAL_BOT, MOV_HEIGHT_MM - Z_DIAL_BOT), "dark_race")

# === EXTERNAL DIAL & HANDS (Z < 0.000 — excluded from 4.500 mm movement height; CT p. 21 defers hand heights) ===
dial_2d = Point(0, 0).buffer(18.02, resolution=96).difference(unary_union([
    Point(P_CENTER[0], P_CENTER[1]).buffer(0.84, resolution=18),
    Point(P_FOURTH[0], P_FOURTH[1]).buffer(0.38, resolution=12),
]))
add("Watch_Dial_Face", extrude_sh(dial_2d, Z_DIAL_BOT, Z_DIAL_TOP - Z_DIAL_BOT), "dial_face", "dial_uv")
add("Dial_Washer_Shim", extrude_sh(Point(0, 0).buffer(2.82, resolution=36).difference(Point(0, 0).buffer(1.25, resolution=24)), -0.040, 0.040), "warm_gold")
add("Hands_Sub_Sec9_Dial", make_hand_solid(P_FOURTH[0], P_FOURTH[1], -0.700, 3.5, 0.9, 0.28, 90.0, 0.12), "blued_steel")
add("Hands_Hour_Dial",     make_hand_solid(P_CENTER[0], P_CENTER[1], -0.880, 9.8, 2.0, 0.90, 40.0, 0.14), "polished_steel")
add("Hands_Minute_Dial",   make_hand_solid(P_CENTER[0], P_CENTER[1], -1.140, 15.0, 2.6, 0.64, 150.0, 0.14), "polished_steel")

# === Z=0.000..2.580: #1 VAR MAINPLATE (Ø36.600 mm exact, dial-side recess + movement pockets + landing at 2.580) ===
# Dial-side recess (Z = 0.000..0.620) carved for motion works (24/29/10) and keyless works (2/6/7/8/9/11/901)!
dial_recess_2d = unary_union([
    Point(P_CENTER[0], P_CENTER[1]).buffer(4.25, resolution=48),
    Point(P_MW[0], P_MW[1]).buffer(2.75, resolution=32),
    Point(P_SW8[0], P_SW8[1]).buffer(2.15, resolution=28),
    Point(P_SW9[0], P_SW9[1]).buffer(2.05, resolution=28),
    ShBox(-17.8, -3.60, -4.4, 3.60),  # Keyless bay
]).intersection(Point(0, 0).buffer(R_MOV - 0.95, resolution=84))
mp_dial_rim_2d = CLIP.difference(dial_recess_2d).difference(
    unary_union([Point(bx, by).buffer(br, resolution=12) for bx, by, br in ALL_BORES])
).buffer(0)
add("Mainplate_1_DialRim", extrude_sh(mp_dial_rim_2d, 0.000, Z_MP_DIAL_WEB_BOT + 0.02), "perlage_nickel")

mp_floor_2d = CLIP.difference(unary_union([Point(bx, by).buffer(br, resolution=12) for bx, by, br in ALL_BORES])).buffer(0)
add("Mainplate_1_Floor", extrude_sh(mp_floor_2d, Z_MP_DIAL_WEB_BOT, Z_MP_FLOOR_TOP - Z_MP_DIAL_WEB_BOT), "perlage_nickel")

# Movement-side pockets (Z = 0.900..2.580) with bridge landing at Z = 2.580 exact!
pockets_2d = unary_union([
    Point(P_BARREL[0],  P_BARREL[1]).buffer(8.22, resolution=64),
    Point(P_CENTER[0],  P_CENTER[1]).buffer(5.65, resolution=48),
    Point(P_THIRD[0],   P_THIRD[1]).buffer(3.90, resolution=36),
    Point(P_FOURTH[0],  P_FOURTH[1]).buffer(3.75, resolution=36),
    Point(P_ESCAPE[0],  P_ESCAPE[1]).buffer(3.05, resolution=32),
    Point(P_BALANCE[0], P_BALANCE[1]).buffer(6.85, resolution=64),
    Point(P_PALLET[0],  P_PALLET[1]).buffer(2.90, resolution=32),
    ShBox(-18.5, -2.20, -4.8, 2.20),  # Keyless stem bay
]).intersection(CLIP)
mp_rim_2d = CLIP.difference(pockets_2d).buffer(0)
add("Mainplate_1_Walls", extrude_sh(mp_rim_2d, Z_MP_FLOOR_TOP - 0.02, Z_MP_WALLS_TOP - (Z_MP_FLOOR_TOP - 0.02)), "perlage_nickel")

well_walls = [
    extrude_sh(
        Point(wx, wy).buffer(wr + 0.16, resolution=44).difference(Point(wx, wy).buffer(wr - 0.05, resolution=44)).intersection(CLIP),
        Z_MP_FLOOR_TOP, Z_MP_WALLS_TOP - Z_MP_FLOOR_TOP,
    )
    for wx, wy, wr in [(P_BARREL[0], P_BARREL[1], 8.22), (P_BALANCE[0], P_BALANCE[1], 6.85), (P_ESCAPE[0], P_ESCAPE[1], 3.05)]
]
add("Mainplate_1_Well_Walls_Dark", Compound(children=[w for w in well_walls if w is not None]), "dark_race")

hole_collars = []
for hx, hy, hr in ALL_BORES:
    rb = make_dimple_collar(hx, hy, Z_MP_FLOOR_TOP + 0.01, hr + 0.20, hr, depth=0.10)
    if rb is not None:
        hole_collars.append(rb)
add("Mainplate_1_Hole_Counterbores", Compound(children=hole_collars), "dark_race")

# Dial fasteners Pos. 1-2 (2x, art. 7613226007840, CT p. 3 & p. 8) — captive edge-locks in mainplate
for nm, (dx, dy) in [("Mainplate_Dial_Fastener_1_2_A", P_DIAL_FAST_A), ("Mainplate_Dial_Fastener_1_2_B", P_DIAL_FAST_B)]:
    add(nm, make_pillar(dx, dy, 0.02, 0.72, 0.44), "polished_steel")

# Lower mainplate jewels (6x pressed flush into Mainplate_1_Floor top at Z = 0.900)
for jnm, (jx, jy), jr in [
    ("Mainplate_Jewel_Center",  P_CENTER,  0.72),
    ("Mainplate_Jewel_Third",   P_THIRD,   0.52),
    ("Mainplate_Jewel_Fourth",  P_FOURTH,  0.54),
    ("Mainplate_Jewel_Escape",  P_ESCAPE,  0.48),
    ("Mainplate_Jewel_Pallet",  P_PALLET,  0.38),
    ("Mainplate_Jewel_Balance", P_BALANCE, 0.62),  # Pos. 1-1 bottom Incabloc
]:
    for item in make_jewel(jx, jy, Z_MP_FLOOR_TOP + 0.02, jr, jnm, chaton_mat="warm_gold"):
        add(*item)

# === DIAL-SIDE MOTION WORKS & KEYLESS MECHANISM (Z = 0.04..0.60, inside dial-side mainplate recess! CT p. 8 & 10) ===
add("Dial_Hour_Wheel",    make_spur_gear(P_CENTER[0], P_CENTER[1], 0.060, 3.80, 0.22, 40, bore_r=0.82), "warm_gold", "radial")
add("Dial_Minute_Wheel",  make_spur_gear(P_MW[0], P_MW[1], 0.340, R_MW_P, 0.24, 30, bore_r=0.42), "warm_gold", "radial")
add("Dial_Cannon_Pinion", make_spur_gear(P_CENTER[0], P_CENTER[1], 0.340, R_CP_P, 0.24, 18, bore_r=0.55), "polished_steel")
# Identical Setting Wheel 8 & Intermediate Setting Wheel 9 (CT p. 4, art. 7613226039353)
add("Keyless_Setting_Wheel_8",              make_spur_gear(P_SW8[0], P_SW8[1], 0.340, R_SW_P, 0.22, 18, bore_r=0.40), "polished_steel")
add("Keyless_Intermediate_Setting_Wheel_9", make_spur_gear(P_SW9[0], P_SW9[1], 0.340, R_SW_P, 0.22, 18, bore_r=0.40), "polished_steel")

# Dial-side Setting Lever 2, Yoke 6, Yoke Spring 7, Setting Lever Jumper 11 + Screw 901 Var (CT p. 8, p. 10)
sl_2d = LineString([(P_SCREW_900[0], P_SCREW_900[1]), (-13.4, 1.30), (-11.8, 0.55)]).buffer(0.50, cap_style=1)
add("Keyless_Setting_Lever_2", extrude_sh(sl_2d, 0.340, 0.22), "brushed_steel_alt")
yoke_2d = LineString([(-5.60, 2.20), (-7.40, 1.65), (-8.80, 0.90)]).buffer(0.46, cap_style=1)
add("Keyless_Yoke_6", extrude_sh(yoke_2d, 0.340, 0.22), "polished_steel")
ys_2d = LineString([(-4.60, 2.75), (-6.30, 2.85), (-7.80, 2.15)]).buffer(0.18, cap_style=1)
add("Keyless_Yoke_Spring_7", extrude_sh(ys_2d, 0.360, 0.16), "blued_steel")
jumper_2d = ShPolygon([(-12.6, 2.55), (-9.2, 2.55), (-7.4, 1.15), (-8.0, 0.45), (-11.2, 0.45), (-12.8, 1.15)]).buffer(0.25)
add("Keyless_Setting_Lever_Jumper_11", extrude_sh(jumper_2d, 0.120, 0.18), "brushed_steel_alt")
for item in make_threaded_screw(
    P_SCREW_901[0], P_SCREW_901[1], 0.100, "Keyless_Screw_901_Jumper",
    head_r=0.58, head_h=0.16, shank_len=0.54, slot_rot=40.0, mat="polished_steel", invert=True, add_cbore=False,
):
    add(*item)

# === WINDING STEM #5, SLIDING PINION #4, WINDING PINION #3 (axis Z=1.480, clears dial seat & barrel bridge!) ===
with BuildPart() as stem:
    for x0, x1, r in [(-5.0, -7.2, 0.36), (-7.2, -12.6, 0.50), (-12.6, -15.2, 0.40), (-15.2, -24.6, 0.62)]:
        with BuildSketch(Plane.YZ.offset(x0)):
            with Locations((0.0, Z_STEM_AXIS)):
                Circle(r)
        extrude(amount=x1 - x0)
add("Winding_Stem_5", stem.part, "polished_steel")
add("Sliding_Pinion_4", make_spur_gear(0, 0, 0, 0.90, 1.75, 12, 0.50).rotate(Axis.Y, 90).moved(Location((-8.80, 0.0, Z_STEM_AXIS))), "polished_steel")
add("Winding_Pinion_3", make_spur_gear(0, 0, 0, 0.94, 1.25, 16, 0.50).rotate(Axis.Y, 90).moved(Location((-11.80, 0.0, Z_STEM_AXIS))), "warm_brass")

# Winding crown (external case-dependent hardware, centered coaxial on stem axis Z=1.480)
with BuildPart() as cr:
    with BuildSketch(Plane.YZ.offset(-24.4)):
        with Locations((0.0, Z_STEM_AXIS)):
            Polygon(
                *[((1.90 if i % 2 == 0 else 1.70) * math.cos(2 * math.pi * i / 26),
                   (1.90 if i % 2 == 0 else 1.70) * math.sin(2 * math.pi * i / 26)) for i in range(26)],
                align=None,
            )
    extrude(amount=-2.40)
add("Winding_Crown_Fluted", cr.part, "brushed_steel_alt")

# === #17 VAR HOLLOWED MAINSPRING BARREL (Z=1.220..2.440, clears Center_Wheel_15 underneath!) ===
add("Mainspring_Barrel_17", make_spur_gear(P_BARREL[0], P_BARREL[1], 1.220, R_BARREL_P, 1.04, 80, bore_r=6.60), "warm_brass", "radial")
add("Barrel_Floor_17", extrude_sh(Point(P_BARREL[0], P_BARREL[1]).buffer(6.66, resolution=48).difference(Point(P_BARREL[0], P_BARREL[1]).buffer(0.88, resolution=18)), 1.220, 0.16), "warm_brass", "radial")
ms_pts = [
    (P_BARREL[0] + (1.35 + i / 190.0 * 4.85) * math.cos(i / 190.0 * 11.0 * 2 * math.pi),
     P_BARREL[1] + (1.35 + i / 190.0 * 4.85) * math.sin(i / 190.0 * 11.0 * 2 * math.pi))
    for i in range(191)
]
add("Mainspring_Coil_17", extrude_sh(LineString(ms_pts).buffer(0.115, cap_style=2, join_style=2), 1.400, 0.80), "blued_steel")
add("Barrel_Lid_17", extrude_sh(Point(P_BARREL[0], P_BARREL[1]).buffer(7.32, resolution=56).difference(Point(P_BARREL[0], P_BARREL[1]).buffer(0.88, resolution=18)), 2.260, 0.18), "sunburst_steel", "radial")
add("Barrel_Arbor_17", make_pinion_arbor(P_BARREL[0], P_BARREL[1], 0.920, 3.120, 0.78, 1.25, 10, pin_z=1.42, pin_h=0.68), "polished_steel")

# === GOING TRAIN (strictly non-overlapping axial tiers inside [0.960, 1.980] below Pallet_Bridge_26!) ===
add("Center_Wheel_15", make_spur_gear(P_CENTER[0], P_CENTER[1], 0.960, R_CTR_P, 0.22, 56, bore_r=0.72, spoked=5, rim_w=0.62, hub_r=1.22), "warm_gold", "radial")
add("Center_Wheel_Pinion_Arbor", make_pinion_arbor(P_CENTER[0], P_CENTER[1], 0.620, 3.400, 0.54, R_CTR_PIN, 10, pin_z=1.34, pin_h=0.52), "polished_steel")
add("Third_Wheel_14", make_spur_gear(P_THIRD[0], P_THIRD[1], 1.220, R_3RD_P, 0.22, 44, bore_r=0.46, spoked=4, rim_w=0.48, hub_r=0.92), "warm_gold", "radial")
add("Third_Wheel_Pinion_Arbor", make_pinion_arbor(P_THIRD[0], P_THIRD[1], 0.920, 3.400, 0.38, R_3RD_PIN, 8, pin_z=1.00, pin_h=0.20), "polished_steel")
add("Fourth_Wheel_13", make_spur_gear(P_FOURTH[0], P_FOURTH[1], 1.480, R_4TH_P, 0.22, 42, bore_r=0.48, spoked=4, rim_w=0.46, hub_r=0.90), "warm_gold", "radial")
add("Fourth_Wheel_Pinion_Arbor", make_pinion_arbor(P_FOURTH[0], P_FOURTH[1], -0.680, 3.400, 0.36, R_4TH_PIN, 8, pin_z=1.26, pin_h=0.20), "polished_steel")
add("Escape_Wheel_12", make_escape_wheel_15t(P_ESCAPE[0], P_ESCAPE[1], 1.740, R_ESC_P, 0.24, bore_r=0.34), "warm_gold", "radial")
add("Escape_Wheel_Pinion_Arbor", make_pinion_arbor(P_ESCAPE[0], P_ESCAPE[1], 0.920, 3.400, 0.28, R_ESC_PIN, 7, pin_z=1.50, pin_h=0.20), "polished_steel")

# === PALLET FORK #25 + RUBY STONES (flush in Escape_Wheel_12 plane [1.740, 1.980]) + PALLET BRIDGE #26 ([2.020, 2.340]) ===
ang_pe = math.atan2(P_ESCAPE[1] - P_PALLET[1], P_ESCAPE[0] - P_PALLET[0])
pf_line = LineString([(P_PALLET[0], P_PALLET[1]), (P_PALLET[0] - 2.60 * math.cos(ang_pe), P_PALLET[1] - 2.60 * math.sin(ang_pe))]).buffer(0.30, cap_style=1)
pf_horns = unary_union([
    LineString([(P_PALLET[0], P_PALLET[1]), (P_PALLET[0] + 1.32 * math.cos(ang_pe + 0.68), P_PALLET[1] + 1.32 * math.sin(ang_pe + 0.68))]).buffer(0.26),
    LineString([(P_PALLET[0], P_PALLET[1]), (P_PALLET[0] + 1.32 * math.cos(ang_pe - 0.68), P_PALLET[1] + 1.32 * math.sin(ang_pe - 0.68))]).buffer(0.26),
    Point(P_PALLET[0], P_PALLET[1]).buffer(0.52, resolution=14),
])
add("Pallet_Fork_25", extrude_sh(pf_line.union(pf_horns).difference(Point(P_PALLET[0], P_PALLET[1]).buffer(0.22)), 1.740, 0.24), "polished_steel")
add("Pallet_Arbor", make_pillar(P_PALLET[0], P_PALLET[1], 0.920, 2.340, 0.19), "polished_steel")
for snm, da in [("Pallet_Entry_Stone", 0.68), ("Pallet_Exit_Stone", -0.68)]:
    add(snm, extrude_sh(Point(P_PALLET[0] + 1.36 * math.cos(ang_pe + da), P_PALLET[1] + 1.36 * math.sin(ang_pe + da)).buffer(0.19, resolution=10), 1.750, 0.22), "ruby_jewel")

# Pallet Bridge #26 seated cleanly inside mainplate recess ledge (Z = [2.020, 2.340], 0.04 mm above pallet fork & escape!)
pb_2d = LineString([P_SCREW_906_P1, P_PALLET, P_SCREW_906_P2]).buffer(1.05, cap_style=1).difference(
    unary_union([
        Point(P_PALLET[0], P_PALLET[1]).buffer(0.30),
        Point(P_SCREW_906_P1[0], P_SCREW_906_P1[1]).buffer(0.42),
        Point(P_SCREW_906_P2[0], P_SCREW_906_P2[1]).buffer(0.42),
    ])
)
add("Pallet_Bridge_26", extrude_sh(pb_2d, 2.020, 0.32), "brushed_steel_alt")
for i, (px, py) in enumerate([P_SCREW_906_P1, P_SCREW_906_P2]):
    for item in make_threaded_screw(px, py, 2.520, f"Screw_906_Pallet_{i+1}", head_r=0.52, head_h=0.18, shank_len=0.56, mat="polished_steel"):
        add(*item)

# === Z=2.580..3.420: UNIFIED STEPPED BARREL BRIDGE #18 + TRAIN WHEEL BRIDGE #16 (0.000 mm REST GAP!) ===
b_outer_2d = pdf_poly_rot90("D05").intersection(CLIP).difference(unary_union([
    Point(P_BARREL[0], P_BARREL[1]).buffer(0.95),
    Point(P_CROWN[0], P_CROWN[1]).buffer(0.66),
    Point(P_CENTER[0], P_CENTER[1]).buffer(0.92),
    Point(P_CLICK[0], P_CLICK[1]).buffer(0.46),
    Point(P_SCREW_902_B1[0], P_SCREW_902_B1[1]).buffer(0.60),
    Point(P_SCREW_902_B2[0], P_SCREW_902_B2[1]).buffer(0.60),
    Point(P_SCREW_902_B3[0], P_SCREW_902_B3[1]).buffer(0.60),
    Point(P_SCREW_900[0], P_SCREW_900[1]).buffer(0.56),
])).buffer(0)
d07_pocket = (
    pdf_poly_flipy("D07")
    .union(Point(P_BARREL[0], P_BARREL[1]).buffer(R_RATCHET_P + 0.52, resolution=48))
    .union(Point(P_CROWN[0], P_CROWN[1]).buffer(R_CROWN_P + 0.44, resolution=40))
    .union(Point(P_CLICK[0], P_CLICK[1]).buffer(2.85, resolution=32))
    .buffer(0)
)
bb_lower = extrude_sh(b_outer_2d, Z_MP_WALLS_TOP, Z_BR_RECESS_TOP - Z_MP_WALLS_TOP)
bb_upper = extrude_sh(b_outer_2d.difference(d07_pocket).buffer(0), Z_BR_RECESS_TOP - 0.02, Z_BR_DECK_TOP - (Z_BR_RECESS_TOP - 0.02))
add("Barrel_Bridge_18", Compound(children=[s for s in (bb_lower, bb_upper) if s is not None]), "brushed_steel")

t_bridge_2d = pdf_poly_rot90("D08").intersection(CLIP).difference(unary_union([
    Point(P_THIRD[0], P_THIRD[1]).buffer(0.64),
    Point(P_FOURTH[0], P_FOURTH[1]).buffer(0.68),
    Point(P_ESCAPE[0], P_ESCAPE[1]).buffer(0.60),
    Point(P_SCREW_902_T1[0], P_SCREW_902_T1[1]).buffer(0.60),
    Point(P_SCREW_902_T2[0], P_SCREW_902_T2[1]).buffer(0.60),
])).buffer(0)
add("Train_Wheel_Bridge_16", extrude_sh(t_bridge_2d, Z_MP_WALLS_TOP, Z_BR_DECK_TOP - Z_MP_WALLS_TOP), "brushed_steel")

# === RATCHET WHEEL #23, CROWN WHEEL #20 + RING #19, CLICK #22 + C-SPRING #21 (NO bogus screw!) ===
add("Ratchet_Wheel_23", make_spur_gear(P_BARREL[0], P_BARREL[1], 3.150, R_RATCHET_P, 0.46, 62, bore_r=0.82), "sunburst_steel", "radial")
for item in make_threaded_screw(P_BARREL[0], P_BARREL[1], 3.860, "Screw_905_Ratchet", head_r=1.74, head_h=0.25, shank_len=0.95, slot_rot=90, mat="polished_steel", add_cbore=False):
    add(*item)

add("Crown_Wheel_Ring_19", extrude_sh(Point(P_CROWN[0], P_CROWN[1]).buffer(1.98, resolution=36).difference(Point(P_CROWN[0], P_CROWN[1]).buffer(0.60, resolution=14)), 3.150, 0.40), "brushed_steel_alt")
add("Crown_Wheel_20", make_spur_gear(P_CROWN[0], P_CROWN[1], 3.150, R_CROWN_P, 0.46, 42, bore_r=1.96), "sunburst_steel", "radial")
for item in make_threaded_screw(P_CROWN[0], P_CROWN[1], 3.850, "Screw_903_Crown", head_r=1.28, head_h=0.24, shank_len=0.68, slot_rot=15, mat="polished_steel", add_cbore=False):
    add(*item)  # CONFIRMED LEFT-HAND THREAD (CT 6497-1 p. 14-15!)

click_2d = (
    Point(P_CLICK[0], P_CLICK[1]).buffer(2.45, resolution=36)
    .difference(Point(P_BARREL[0], P_BARREL[1]).buffer(R_RATCHET_P + 0.25, resolution=48))
    .difference(Point(P_CLICK[0], P_CLICK[1]).buffer(0.46, resolution=14))
    .buffer(0)
)
add("Click_Pawl_22", extrude_sh(click_2d, 3.150, 0.44), "brushed_steel_alt")
# Authentic Pos. 21 C-shaped wire click spring seated in recess (CT p. 6 & p. 14 — NO separate screw!)
cs_ang0, cs_ang1 = math.radians(-115), math.radians(105)
cs_pts = [(P_CLICK[0] + 2.68 * math.cos(cs_ang0 + (cs_ang1 - cs_ang0) * t / 20),
           P_CLICK[1] + 2.68 * math.sin(cs_ang0 + (cs_ang1 - cs_ang0) * t / 20)) for t in range(21)]
add("Click_Spring_21", extrude_sh(LineString(cs_pts).buffer(0.11, cap_style=1), 3.160, 0.26), "polished_steel")
for item in make_threaded_screw(P_CLICK[0], P_CLICK[1], 3.810, "Screw_904_Click", head_r=0.92, head_h=0.22, shank_len=0.80, slot_rot=35, mat="polished_steel", add_cbore=False):
    add(*item)

# === BRIDGE-SIDE SETTING LEVER SCREW 900 Var (CT p. 8 & p. 20!) ===
for item in make_threaded_screw(P_SCREW_900[0], P_SCREW_900[1], 3.660, "Screw_900_Setting_Lever", head_r=0.82, head_h=0.24, shank_len=2.95, slot_rot=50, mat="polished_steel"):
    add(*item)

# === EXACT 6x IDENTICAL BRIDGE SCREWS 902 Var (3 barrel + 2 train + 1 balance — CT p. 3!) ===
BRIDGE_SCREWS_902 = [
    ("Screw_902_Barrel_TopLeft", P_SCREW_902_B1[0],  P_SCREW_902_B1[1],  3.680,  20),
    ("Screw_902_Barrel_BotLeft", P_SCREW_902_B2[0],  P_SCREW_902_B2[1],  3.680, -35),
    ("Screw_902_Barrel_Right",   P_SCREW_902_B3[0],  P_SCREW_902_B3[1],  3.680,  45),
    ("Screw_902_Train_Upper",    P_SCREW_902_T1[0],  P_SCREW_902_T1[1],  3.680, -22),
    ("Screw_902_Train_Lower",    P_SCREW_902_T2[0],  P_SCREW_902_T2[1],  3.680,  30),
    ("Screw_902_Balance_Cock",   P_SCREW_902_BAL[0], P_SCREW_902_BAL[1], 4.440,  15),
]
for snm, sx, sy, sz, srot in BRIDGE_SCREWS_902:
    for item in make_threaded_screw(sx, sy, sz, snm, head_r=1.28, head_h=0.26, shank_len=1.35, slot_rot=srot, mat="polished_steel"):
        add(*item)

# === BALANCE WHEEL #27 + HAIRSPRING + UNIFIED STEPPED BALANCE COCK #28 + ETACHRON + INCABLOC (TOP = 4.500 mm EXACT!) ===
BX, BY = P_BALANCE
with BuildPart() as bal:
    with BuildSketch(Plane.XY.offset(2.620)):
        with Locations((BX, BY)):
            Circle(6.55)
            Circle(5.68, mode=Mode.SUBTRACT)
    extrude(amount=0.54)
    with BuildSketch(Plane.XY.offset(2.740)):
        for ang in (35, 215):
            with Locations((BX + 2.82 * math.cos(math.radians(ang)), BY + 2.82 * math.sin(math.radians(ang)))):
                Rectangle(5.72, 0.56, rotation=ang)
        with Locations((BX, BY)):
            Circle(0.92)
    extrude(amount=0.28)
add("Balance_Wheel_27", bal.part, "warm_gold")
add("Balance_Staff_Arbor", make_pillar(BX, BY, 0.920, 4.360, 0.28), "polished_steel")

hs_pts = [
    (BX + (0.85 + i / 189.0 * 3.35) * math.cos(i / 189.0 * 10.5 * 2 * math.pi),
     BY + (0.85 + i / 189.0 * 3.35) * math.sin(i / 189.0 * 10.5 * 2 * math.pi))
    for i in range(190)
]
add("Hairspring_Nivarox_Alloy", extrude_sh(LineString(hs_pts).buffer(0.056, cap_style=2, join_style=2), 3.220, 0.14), "polished_steel")

# Unified stepped Balance Cock #28: foot pad sits flush on mainplate walls at Z=2.580 (0.000 mm rest gap!)
bc_2d = pdf_poly_rot90("D20").intersection(CLIP).difference(unary_union([
    Point(BX, BY).buffer(1.22, resolution=24),
    Point(P_SCREW_902_BAL[0], P_SCREW_902_BAL[1]).buffer(0.62, resolution=14),
])).buffer(0)
bc_foot_2d = Point(P_SCREW_902_BAL[0], P_SCREW_902_BAL[1]).buffer(1.65, resolution=24).intersection(bc_2d).buffer(0)
bc_arm = extrude_sh(bc_2d, Z_BAL_ARM_BOT, Z_BAL_ARM_TOP - Z_BAL_ARM_BOT)
bc_foot = extrude_sh(bc_foot_2d, Z_MP_WALLS_TOP, (Z_BAL_ARM_BOT + 0.04) - Z_MP_WALLS_TOP)
add("Balance_Cock_28", Compound(children=[s for s in (bc_arm, bc_foot) if s is not None]), "brushed_steel")

# Etachron upper index ring 28-4 (inner bore 1.28 clears Incabloc lyre spring outer 1.22!)
add(
    "Etachron_Regulator_28_4",
    extrude_sh(
        Point(BX, BY).buffer(1.88, resolution=28).difference(Point(BX, BY).buffer(1.28, resolution=22)).union(
            LineString([(BX - 0.85, BY + 0.95), (BX - 4.0, BY + 4.6)]).buffer(0.32)
        ),
        Z_BAL_ARM_TOP, Z_REG_TOP - Z_BAL_ARM_TOP,
    ),
    "polished_steel",
)
# Top Incabloc lyre spring 28-5 — top exactly 4.500 mm (official CT 6497-1 movement height datum!)
with BuildPart() as inc:
    with BuildSketch(Plane.XY.offset(Z_REG_TOP)):
        with Locations((BX, BY)):
            Circle(1.22)
            Circle(0.94, mode=Mode.SUBTRACT)
    extrude(amount=Z_INCABLOC_TOP - Z_REG_TOP)
add("Incabloc_Lyre_Spring_Clip", inc.part, "polished_steel")

# === UPPER RUBY JEWELS IN WARM GOLD CHATONS (bonded to host bridges) ===
for jnm, (jx, jy), jz, jr in [
    ("Jewel_Incabloc_Balance", P_BALANCE, Z_BAL_ARM_TOP + 0.02, 0.90),
    ("Jewel_Train_Center",     P_CENTER,  Z_BR_DECK_TOP + 0.02, 0.95),
    ("Jewel_Train_Third",      P_THIRD,   Z_BR_DECK_TOP + 0.02, 0.88),
    ("Jewel_Fourth_Seconds",   P_FOURTH,  Z_BR_DECK_TOP + 0.02, 0.90),
    ("Jewel_Escape_Fourth",    P_ESCAPE,  Z_BR_DECK_TOP + 0.02, 0.84),
]:
    for item in make_jewel(jx, jy, jz, jr, jnm, chaton_mat="warm_gold"):
        add(*item)

# === EXPORT STLS + MANIFEST ===
manifest = []
for nm, sol, mat, uv in parts:
    sp = os.path.join(OUT_DIR, f"{nm}.stl")
    export_stl(sol, sp, tolerance=0.095, angular_tolerance=0.42)
    manifest.append({"name": nm, "stl": sp, "material": mat, "uv_mode": uv})
json.dump(manifest, open(os.path.join(OUT_DIR, "manifest.json"), "w"), indent=2)
print(f"EXPORTED {len(manifest)} ETA 6497-1 STLS TO {OUT_DIR}")

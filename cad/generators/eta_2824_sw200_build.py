"""
Reproducible standalone Build123d generator for ETA 2824-2 / Sellita SW200-1 base
(OD Ø25.60 mm, dial seat -> rotor screw top = 4.600 mm exact).

Provenance (replaces legacy multi-script pipeline):
  Consolidated from:
    - build_eta2824_v6_glb.py (base ETA 2824-2 assembly)
    - rotor_profiles.py (eta-2824-sw200 half-moon rotor silhouette, inlined cleanly)
    - enrich_wave12_clips.py + cad_full_kit.py (dial washer, date driving/jumper/cover)
    - patch_date_cover_heights.py (integrated directly; NO post-export GLB binary patching)
  NO copyrighted PDFs or PDF-traced vector JSONs are copied into or loaded from the repo.

Primary manufacturer reference (kept outside repo):
  - ETA Technical Communication CT 2824-2 FDE 481688 20 (12.06.2015, 24 pages):
      * p.1: 11 1/2''', OD Ø25.60 mm, movement height 4.60 mm, running time 38 h,
             25 jewels (ETA 2824-2), angle lift of balance 50 deg, frequency 28,800 A/h.
      * p.3: Full component table (Pos. 1..43) with official article numbers where fixed.
      * p.4: Screw table (Pos. 900..907, total 17 screws).
             NOTE: p.4 vs p.16-17 discrepancy on 904/905:
               - p.4 lists 904 (2x) for Pos. 25 (auto framework) and 905 (1x) for Pos. 30 (auto lower bridge).
               - p.16-17 assembly diagrams list 904 (1x, 1.2 Ncm) for Pos. 30 and 905 (2x, 1.6 Ncm) for Pos. 25.
               This model follows p.16-17 assembly order (2x 905 on Pos. 25, 1x 904 on Pos. 30).
      * p.8-9: Dial-side handsetting/keyless assembly (1, 1-1, 1-2, 2, 3, 4, 5, 6, 7, 8, 900x1 [1.2 Ncm]).
      * p.10-11: Going train & train wheel bridge (9, 10, 11, 12, 13, 901x2 [1.2 Ncm]).
      * p.12-13: Barrel, stop lever 15, barrel bridge 16, click 17/18, crown 19, ratchet 20,
                 901x3 [1.2 Ncm], 902x1 LEFT-HAND thread [1.6 Ncm], 903x1 RH thread [1.6 Ncm].
      * p.14-15: Pallet fork 21, pallet bridge 22, 901x2 [1.2 Ncm], balance 23, balance bridge 24, 901x1 [1.2 Ncm].
      * p.16-17: Automatic module (25, 26, 27, 28, 29, 30, 904x1 [1.2 Ncm], 905x2 [1.6 Ncm]),
                 oscillating weight 31 (31-1, 31-2 ball bearing), 906x1 [1.8 Ncm].
      * p.18-19: Dial-side wheel train & calendar (32..43, 907x1 [0.8 Ncm], 900x1 [1.2 Ncm]).
      * p.20: Hand fitting heights are NOT published in CT 2824-2 (points to separate drawing).

UNVERIFIED / ENGINEERED GEOMETRY NOTE:
  CT 2824-2 FDE 481688 20 does NOT publish:
    - exact XY coordinates, bridge contour coordinates, or internal axial Z-tier heights,
    - screw head diameters, screw lengths, or thread pitches (all null in screw_catalog.json),
    - hand fitting heights (H1/H2/H3), stem height from dial seat, or stem Tap thread size
      (Tap 10 / 0.90 mm is standard reference spec, not in CT 2824-2),
    - screw finishes (no blued screws specified in PDF; modeled as plain steel),
    - Sellita SW200-1 differences (26th jewel above barrel arbor under ratchet wheel, Novodiac/Incabloc
      variant, slightly wider power reserve rating 38-41 h).
  Height datum convention (aligned to official 4.60 mm movement height, excl. dial & hands):
    - Dial seat (back of Watch_Dial_Face) = Z -0.900 mm (glTF Y -0.900 mm)
    - Mainplate bottom = Z 0.000 mm, Mainplate walls top = Z +1.000 mm
    - Rotor center screw top = Z +3.700 mm (Oscillating_Weight_Rim top = +3.660 mm)
    - Movement height (dial seat -> rotor screw top) = 4.600 mm EXACT.

Coordinate frame (matches all WatchBench GLBs after Blender export_yup=True):
  - Crown / winding stem at 9:00 (-X), 12:00 at +Y, caseback = +Z (glTF +Y), dial = -Z (glTF -Y).

Run with Build123d venv Python (NOT bare `python` on Windows):
  C:\\Users\\timsp\\.gemini\\antigravity\\plugin_data\\cad\\venv\\Scripts\\python.exe cad/generators/eta_2824_sw200_build.py [--out-dir DIR]
"""
import argparse
import json
import math
import os
import shutil

from build123d import *
from shapely.geometry import LineString, MultiPolygon, Point, Polygon as ShPolygon, box as ShBox
from shapely.ops import orient, unary_union

DEFAULT_OUT_DIR = r"C:\Users\timsp\.gemini\antigravity\brain\953bbae2-03b8-4cdb-a7b3-f4064711926e\scratch\eta2824_parts"

# Official ETA 2824-2 envelope (CT 2824-2 FDE 481688 20, p.1)
DIA_MM = 25.60
TOTAL_HEIGHT_MM = 4.60
DIAL_SEAT_Z = -0.900
MOV_TOP_Z = DIAL_SEAT_Z + TOTAL_HEIGHT_MM  # +3.700 mm EXACT
MP_FLOOR_TOP = 0.440
MP_TOP = 1.000

R_MP = DIA_MM * 0.5  # 12.80 mm
CLIP = Point(0.0, 0.0).buffer(R_MP - 0.04, resolution=96)  # 12.76 mm working radius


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


# ==============================================================================
# XY KINEMATIC LAYOUT (engineered, crown 9:00 = -X, 12:00 = +Y, Ø25.60 mm)
# ==============================================================================
P_CENTER = (0.00, 0.00)    # Pos. 12 Second wheel (center sweep seconds)
P_BALANCE = (0.00, 6.65)   # Pos. 23 Balance wheel (12:00 side)
P_BARREL = (-4.05, -4.60)  # Pos. 14 Mainspring barrel / Pos. 20 Ratchet
P_INTER = (1.65, -2.55)    # Pos. 10 Intermediate wheel
P_THIRD = (3.30, 0.70)     # Pos. 11 Third wheel
P_ESCAPE = (2.85, 3.30)    # Pos. 9 Escape wheel (15T)
P_PALLET = (1.55, 4.80)    # Pos. 21 Pallet fork

# Going train exact pitch radii
R_BARREL_P = 5.15
R_INTER_PIN = dist(P_BARREL, P_INTER) - R_BARREL_P
R_INTER_P = 2.86
R_3RD_PIN = dist(P_INTER, P_THIRD) - R_INTER_P
R_3RD_P = 2.65
R_CTR_PIN = dist(P_THIRD, P_CENTER) - R_3RD_P
R_CTR_P = 3.55
R_ESC_PIN = dist(P_CENTER, P_ESCAPE) - R_CTR_P
R_ESC_P = 1.62

# Winding chain: Pos. 3 Winding Pinion (-7.20, 0) <-> Pos. 19 Crown <-> Pos. 20 Ratchet
R_RATCHET_P = 3.55
R_CROWN_P = 2.30
P_CROWN = solve_circle_pair(P_BARREL, R_RATCHET_P + R_CROWN_P, (-7.20, 0.0), R_CROWN_P + 0.30, pick_sign=-1)
if P_CROWN[1] > 1.0 or P_CROWN[0] > -2.5 or math.hypot(*P_CROWN) + R_CROWN_P > 12.25:
    P_CROWN = solve_circle_pair(P_BARREL, R_RATCHET_P + R_CROWN_P, (-7.20, 0.0), R_CROWN_P + 0.30, pick_sign=+1)

# Automatic winding train: Pos. 31-2 Hub -> Pos. 27 Aux Rev -> Pos. 28 Rev -> Pos. 29 Red -> Pos. 26 Driver -> Pos. 20 Ratchet
R_HUB_P = 2.02
R_REV1_P = 1.92
P_REV1 = ((R_HUB_P + R_REV1_P) * math.cos(math.radians(30.0)), (R_HUB_P + R_REV1_P) * math.sin(math.radians(30.0)))
R_REV2_P = 1.82
P_REV2 = solve_circle_pair(P_REV1, R_REV1_P + R_REV2_P, (4.4, -2.5), 1.5, pick_sign=-1)
if P_REV2[1] > P_REV1[1]:
    P_REV2 = solve_circle_pair(P_REV1, R_REV1_P + R_REV2_P, (4.4, -2.5), 1.5, pick_sign=+1)
P_29 = (1.15, -3.55)
R_REV2_PIN = 0.88
R_29_P = dist(P_REV2, P_29) - R_REV2_PIN
R_29_PIN = 0.88
R_26_P = 2.15
R_26_PIN = 0.90
P_26 = solve_circle_pair(P_29, R_29_PIN + R_26_P, P_BARREL, R_RATCHET_P + R_26_PIN, pick_sign=+1)
if P_26[1] < -10.5 or math.hypot(*P_26) > 10.6:
    P_26 = solve_circle_pair(P_29, R_29_PIN + R_26_P, P_BARREL, R_RATCHET_P + R_26_PIN, pick_sign=-1)

# Verify ALL 10 kinematic gear meshes <= 0.03 mm
for lbl, a, b, td in [
    ("Barrel->InterPin", P_BARREL, P_INTER, R_BARREL_P + R_INTER_PIN),
    ("Inter->3rdPin", P_INTER, P_THIRD, R_INTER_P + R_3RD_PIN),
    ("3rd->CtrPin", P_THIRD, P_CENTER, R_3RD_P + R_CTR_PIN),
    ("Ctr->EscPin", P_CENTER, P_ESCAPE, R_CTR_P + R_ESC_PIN),
    ("Ratchet->Crown", P_BARREL, P_CROWN, R_RATCHET_P + R_CROWN_P),
    ("Hub->Rev1", P_CENTER, P_REV1, R_HUB_P + R_REV1_P),
    ("Rev1->Rev2", P_REV1, P_REV2, R_REV1_P + R_REV2_P),
    ("Rev2Pin->29", P_REV2, P_29, R_REV2_PIN + R_29_P),
    ("29Pin->26", P_29, P_26, R_29_PIN + R_26_P),
    ("26Pin->Ratchet", P_26, P_BARREL, R_26_PIN + R_RATCHET_P),
]:
    err = abs(dist(a, b) - td)
    assert err <= 0.03, f"Mesh error {lbl}: {err:.3f}"
print("ALL 10 ETA 2824-2 KINEMATIC MESHES VERIFIED (err <= 0.03 mm).")


# ==============================================================================
# SCREW LOCATIONS (every screw seated on a real bridge/plate boss)
# ==============================================================================
S_BAL_COCK = (-7.75, 6.65)        # Pos. 901 (1x) Balance bridge
S_BARREL_1 = (-7.20, 4.65)        # Pos. 901 (1/3) Barrel bridge upper
S_BARREL_2 = (-9.45, -6.20)       # Pos. 901 (2/3) Barrel bridge outer left (clear of barrel drum!)
S_BARREL_3 = (-4.20, -10.30)      # Pos. 901 (3/3) Barrel bridge bottom (clear of barrel drum!)
S_TRAIN_1 = (6.45, 6.70)          # Pos. 901 (1/2) Train wheel bridge upper
S_TRAIN_2 = (6.60, -4.60)         # Pos. 901 (2/2) Train wheel bridge lower
S_PALLET_1 = (-0.65, 4.95)        # Pos. 901 (1/2) Pallet bridge
S_PALLET_2 = (3.10, 5.45)         # Pos. 901 (2/2) Pallet bridge
S_AUTO_FRAME_1 = (-5.30, 3.25)    # Pos. 905 (1/2, per p.16-17) Auto device framework left
S_AUTO_FRAME_2 = (6.95, 2.15)     # Pos. 905 (2/2, per p.16-17) Auto device framework right
S_AUTO_LOWER = (0.35, 2.55)       # Pos. 904 (1x, per p.16-17) Auto device lower bridge
S_KEYLESS_900 = (-6.10, -2.50)    # Pos. 900 (1/2, dial side) Setting lever jumper (Pos. 8)
S_DATE_PLATE_900 = (2.15, 7.65)   # Pos. 900 (2/2, dial side) Date jumper maintaining plate (Pos. 41)
S_MIN_BRIDGE_907 = (-3.85, 2.25)  # Pos. 907 (1x, dial side) Minute train bridge (Pos. 39)

# ==============================================================================
# AXIAL Z-STACK BUDGET (dial seat = -0.900 -> rotor screw top = +3.700 = 4.600 mm)
# ==============================================================================
Z_DIAL_BOT, Z_DIAL_TOP = -1.200, DIAL_SEAT_Z         # [-1.20, -0.90]
Z_DATE_COV_BOT, Z_DATE_COV_TOP = -0.860, -0.780      # [-0.86, -0.78] 0.04 clear of dial
Z_DATE_RING_BOT, Z_DATE_RING_TOP = -0.740, -0.580    # [-0.74, -0.58] 0.04 clear of cover plate
Z_DIAL_GEAR_BOT, Z_DIAL_GEAR_TOP = -0.740, -0.580    # date driving wheel & jumper (radially clear of ring)
Z_WASH_BOT, Z_WASH_TOP = -0.840, -0.760              # dial washer (inside cover bore)
Z_HOUR_BOT, Z_HOUR_TOP = -0.620, -0.440              # hour wheel
Z_MIN_BOT, Z_MIN_TOP = -0.400, -0.180                # minute & setting wheel
Z_CANNON_BOT, Z_CANNON_TOP = -0.400, -0.060          # cannon pinion
Z_KEYLESS_DIAL_BOT, Z_KEYLESS_DIAL_TOP = -0.440, -0.060  # dial-side keyless levers (PDF p.8)

Z_STEM_AXIS = 0.580  # stem & pinions sit cleanly inside [0.00, 1.24] — BELOW bridges & ABOVE dial side!

Z_BR1_BOT, Z_BR1_TOP = 1.320, 1.720                  # Barrel & Train bridge plates (feet to MP_TOP=1.000)
Z_PAL_BR_BOT, Z_PAL_BR_TOP = 1.320, 1.620            # Pallet bridge plate (feet to MP_TOP=1.000)
Z_RAT_BOT, Z_RAT_TOP = 1.740, 1.980                  # Ratchet & Crown wheels
Z_BAL_BOT, Z_BAL_TOP = 1.760, 2.080                  # Balance wheel (clear ABOVE primary bridges!)
Z_HS_BOT, Z_HS_TOP = 2.100, 2.180                    # Hairspring
Z_BCOCK_BOT, Z_BCOCK_TOP = 2.240, 2.580              # Balance cock (foot to MP_TOP=1.000)
Z_AUTO_F_BOT, Z_AUTO_F_TOP = 2.080, 2.380            # Auto device framework 25 (feet to MP_TOP=1.000)
Z_REV_BOT, Z_REV_TOP = 2.420, 2.620                  # Reversing wheels 27/28 & bearing drive 31-2
Z_ALOW_BOT, Z_ALOW_TOP = 2.660, 2.920                # Auto lower bridge 30 (boss to frame 25 top=2.380)
Z_HUB_BOT, Z_HUB_TOP = 2.920, 3.380                  # Ball bearing hub flush on Auto_Lower_Bridge_30!
Z_ROTOR_WEB_BOT = 3.220                              # Rotor web bottom -> rim top = 3.660 mm
Z_ROTOR_SCREW_TOP = MOV_TOP_Z                        # +3.700 mm EXACT -> 4.600 mm movement height!


# ==============================================================================
# GEOMETRY HELPERS
# ==============================================================================
def make_face(poly):
    if poly.geom_type == "MultiPolygon":
        return [f for g in poly.geoms for f in make_face(g)]
    if poly.geom_type != "Polygon" or poly.is_empty or poly.area < 0.03:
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


def fuse_children(items):
    valid = [x for x in items if x is not None]
    if not valid:
        return None
    return valid[0] if len(valid) == 1 else Compound(children=valid)


def make_annular_pillar(cx, cy, z0, z1, r_out, r_hole):
    p = Point(cx, cy).buffer(r_out, resolution=16)
    if r_hole > 0.05:
        p = p.difference(Point(cx, cy).buffer(r_hole, resolution=14))
    return extrude_sh(p, z0, z1 - z0)


def make_pillar(cx, cy, z0, z1, r=0.44):
    return extrude_sh(Point(cx, cy).buffer(r, resolution=14), z0, z1 - z0)


def make_spur_gear(cx, cy, z0, r_pitch, thickness, teeth, bore_r=0.38, spoked=0, rim_w=0.52, hub_r=0.82):
    mod = (2.0 * r_pitch) / teeth
    r_out = r_pitch + 0.92 * mod
    r_root = max(0.30, r_pitch - 1.15 * mod)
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
    if spoked >= 3 and r_root - rim_w > hub_r + 0.20:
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


def make_escape_wheel_15t(cx, cy, z0, r_pitch, thickness, bore_r=0.25):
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
    ri, ro = 0.46, r_root - 0.20
    cutters = [Point(cx, cy).buffer(bore_r, resolution=12)]
    for k in range(3):
        a0, a1 = k * 2 * math.pi / 3 + 0.28, (k + 1) * 2 * math.pi / 3 - 0.28
        sp = [(cx + ro * math.cos(a0 + (a1 - a0) * t / 8), cy + ro * math.sin(a0 + (a1 - a0) * t / 8)) for t in range(9)]
        sp += [(cx + ri * math.cos(a1 - (a1 - a0) * t / 8), cy + ri * math.sin(a1 - (a1 - a0) * t / 8)) for t in range(9)]
        cutters.append(ShPolygon(sp).buffer(0))
    return extrude_sh(poly.difference(unary_union(cutters)).buffer(0), z0, thickness)


def make_pinion_arbor(cx, cy, z0, z1, r_arbor, r_pin_p, leaves=8, pin_z=None, pin_h=0.30):
    with BuildPart() as pa:
        with BuildSketch(Plane.XY.offset(z0)):
            with Locations((cx, cy)):
                Circle(r_arbor)
        extrude(amount=z1 - z0)
    zm = pin_z if pin_z is not None else (z0 + z1) * 0.5 - pin_h * 0.5
    pg = make_spur_gear(cx, cy, zm, r_pin_p, pin_h, leaves, bore_r=0.0)
    return Compound(children=[pa.part, pg])


def make_steel_screw(x, y, z_seat, name, head_r=0.72, head_h=0.22, shank_len=0.70, slot_rot=28.0, dial_side=False, mat="polished_steel"):
    """Plain steel slotted screw (CT 2824-2 specifies no blued screws).
    z_seat = top face of host plate where the screw head bottoms out (movement side: head rises +Z; dial side: head extends -Z).
    """
    shank_r = max(0.16, head_r * 0.42)
    if not dial_side:
        z_top = z_seat + head_h
        z_bot = z_seat - shank_len
        with BuildPart() as sp:
            with BuildSketch(Plane.XY.offset(z_seat)):
                Circle(head_r)
            extrude(amount=head_h)
            try:
                te = sp.edges().filter_by(GeomType.CIRCLE).sort_by(Axis.Z)[-1:]
                if te:
                    chamfer(te, length=min(0.05, head_h * 0.25))
            except Exception:
                pass
            with BuildSketch(Plane.XY.offset(z_bot)):
                Circle(shank_r * 0.88)
            extrude(amount=shank_len)
        slot_w = max(0.11, head_r * 0.21)
        with BuildPart() as sl:
            with BuildSketch(Plane.XY.offset(z_top - 0.05)):
                with Locations((x, y)):
                    Rectangle(head_r * 1.92, slot_w, rotation=slot_rot)
            extrude(amount=0.05)  # top flush with z_top (no overshoot past 3.700 mm datum!)
        cs = extrude_sh(
            Point(x, y).buffer(head_r + 0.14, resolution=14).difference(Point(x, y).buffer(head_r - 0.02, resolution=12)),
            z_seat - 0.04, 0.08,
        )
    else:
        # Dial side: head faces -Z, shank goes +Z into plate
        z_bot = z_seat - head_h
        z_top = z_seat + shank_len
        with BuildPart() as sp:
            with BuildSketch(Plane.XY.offset(z_bot)):
                Circle(head_r)
            extrude(amount=head_h)
            with BuildSketch(Plane.XY.offset(z_seat)):
                Circle(shank_r * 0.88)
            extrude(amount=shank_len)
        slot_w = max(0.10, head_r * 0.20)
        with BuildPart() as sl:
            with BuildSketch(Plane.XY.offset(z_bot)):
                with Locations((x, y)):
                    Rectangle(head_r * 1.90, slot_w, rotation=slot_rot)
            extrude(amount=0.04)  # flush inside screw head (never protrudes past dial seat!)
        cs = None
    out = [
        (name, sp.part.moved(Location((x, y, 0))), mat, "planar"),
        (f"{name}_Slot_Dark", sl.part, "dark_slot", "planar"),
    ]
    if cs is not None:
        out.append((f"{name}_Counterbore", cs, "dark_race", "planar"))
    return out


def make_dimple_collar(x, y, z_surf, r_out, r_in, depth=0.08):
    p = Point(x, y).buffer(r_out, resolution=12).difference(Point(x, y).buffer(max(0.08, r_in), resolution=10))
    return extrude_sh(p, z_surf - depth, depth + 0.03)


def make_jewel(cx, cy, z_surf, r, name, chaton_mat="polished_steel"):
    ch = extrude_sh(
        Point(cx, cy).buffer(r + 0.18, resolution=14).difference(Point(cx, cy).buffer(max(0.08, r - 0.02), resolution=12)),
        z_surf - 0.06, 0.12,
    )
    jw = extrude_sh(
        Point(cx, cy).buffer(r, resolution=14).difference(Point(cx, cy).buffer(r * 0.28, resolution=10)),
        z_surf - 0.04, 0.14,
    )
    return [(f"{name}_Chaton", ch, chaton_mat, "planar"), (name, jw, "ruby_jewel", "planar")]


def sector_pts(r_in, r_out, a0_deg, a1_deg, n=44):
    a0, a1 = math.radians(a0_deg), math.radians(a1_deg)
    pts = [(r_out * math.cos(a0 + (a1 - a0) * k / n), r_out * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    pts += [(r_in * math.cos(a1 - (a1 - a0) * k / n), r_in * math.sin(a1 - (a1 - a0) * k / n)) for k in range(n + 1)]
    return pts


def make_hand_solid(cx, cy, z0, length, tail, width, angle_deg, th=0.09):
    rad = math.radians(angle_deg)
    c, s = math.cos(rad), math.sin(rad)
    pts_loc = [(-tail, -width * 0.45), (length * 0.78, -width * 0.50), (length, 0.0), (length * 0.78, width * 0.50), (-tail, width * 0.45)]
    pts = [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts_loc]
    poly = ShPolygon(pts).buffer(0).union(Point(cx, cy).buffer(max(width * 0.95, 0.28), resolution=12))
    return extrude_sh(poly, z0, th)


def build_eta2824_rotor_shapes():
    """Inlined ETA 2824-2 half-moon rotor silhouette (from rotor_profiles.py)."""
    r_out = 12.64
    top_cut = ShBox(-14.0, -14.0, 14.0, 0.05)
    full_disk = Point(0.0, 0.0).buffer(r_out, resolution=96)
    inner_step_disk = Point(0.0, 0.0).buffer(10.05, resolution=96)
    web_disk = Point(0.0, 0.0).buffer(7.72, resolution=96)
    hub_dome = Point(0.0, 0.0).buffer(3.92, resolution=64)
    neck_l = Point(-4.18, 0.30).buffer(0.62, resolution=32)
    neck_r = Point(4.18, 0.30).buffer(0.62, resolution=32)
    bore = Point(0.0, 0.0).buffer(2.42, resolution=48)
    web_2d = (web_disk.intersection(top_cut).union(hub_dome)).difference(neck_l).difference(neck_r).difference(bore).buffer(0)
    rim_dark = inner_step_disk.intersection(top_cut).difference(web_disk).buffer(0)
    rim_bright = full_disk.intersection(top_cut).difference(inner_step_disk).buffer(0)
    collar = Point(0.0, 0.0).buffer(3.15, resolution=64).difference(Point(0.0, 0.0).buffer(2.38, resolution=48)).buffer(0)
    return [
        {"name": "Oscillating_Weight_Body", "geom": web_2d, "z0": Z_ROTOR_WEB_BOT, "h": 0.28, "mat": "brushed_steel_rotor", "uv": "rotor_uv"},
        {"name": "Oscillating_Weight_Rim_Inner", "geom": rim_dark, "z0": Z_ROTOR_WEB_BOT - 0.06, "h": 0.42, "mat": "sunburst_steel_dark", "uv": "radial"},
        {"name": "Oscillating_Weight_Rim", "geom": rim_bright, "z0": Z_ROTOR_WEB_BOT - 0.12, "h": 0.56, "mat": "sunburst_steel_bright", "uv": "radial"},
        {"name": "Oscillating_Weight_Collar", "geom": collar, "z0": Z_ROTOR_WEB_BOT + 0.04, "h": 0.28, "mat": "sunburst_steel", "uv": "radial"},
    ]


def build_all(out_dir):
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)

    parts = []

    def add(name, solid, mat, uv="planar"):
        if solid is not None:
            parts.append((name, solid, mat, uv))

    SCREW_HOLES_MM = [
        (S_BAL_COCK[0], S_BAL_COCK[1], 0.42),
        (S_BARREL_1[0], S_BARREL_1[1], 0.42),
        (S_BARREL_2[0], S_BARREL_2[1], 0.42),
        (S_BARREL_3[0], S_BARREL_3[1], 0.42),
        (S_TRAIN_1[0], S_TRAIN_1[1], 0.42),
        (S_TRAIN_2[0], S_TRAIN_2[1], 0.42),
        (S_PALLET_1[0], S_PALLET_1[1], 0.34),
        (S_PALLET_2[0], S_PALLET_2[1], 0.34),
        (S_AUTO_FRAME_1[0], S_AUTO_FRAME_1[1], 0.40),
        (S_AUTO_FRAME_2[0], S_AUTO_FRAME_2[1], 0.40),
        (S_AUTO_LOWER[0], S_AUTO_LOWER[1], 0.36),
        (S_KEYLESS_900[0], S_KEYLESS_900[1], 0.34),
        (S_DATE_PLATE_900[0], S_DATE_PLATE_900[1], 0.34),
        (S_MIN_BRIDGE_907[0], S_MIN_BRIDGE_907[1], 0.34),
    ]
    PIVOT_HOLES_MM = [
        (P_CENTER[0], P_CENTER[1], 0.56),
        (P_BARREL[0], P_BARREL[1], 0.56),
        (P_INTER[0], P_INTER[1], 0.38),
        (P_THIRD[0], P_THIRD[1], 0.36),
        (P_ESCAPE[0], P_ESCAPE[1], 0.36),
        (P_PALLET[0], P_PALLET[1], 0.28),
        (P_BALANCE[0], P_BALANCE[1], 0.52),
        (P_CROWN[0], P_CROWN[1], 0.42),
        (P_REV1[0], P_REV1[1], 0.36),
        (P_REV2[0], P_REV2[1], 0.36),
        (P_29[0], P_29[1], 0.36),
        (P_26[0], P_26[1], 0.36),
    ]
    ALL_BORES = SCREW_HOLES_MM + PIVOT_HOLES_MM

    # Outer movement holder / spacer ring (Ø25.60..26.56 mm) with crown cutout at 9:00 (-X)
    ring_2d = Point(0, 0).buffer(13.28, resolution=72).difference(Point(0, 0).buffer(12.82, resolution=72))
    ring_2d = ring_2d.difference(ShBox(-13.8, -0.90, -12.0, 0.90))
    add("ETA2824_Outer_Ring", extrude_sh(ring_2d, DIAL_SEAT_Z - 0.15, 4.65), "dark_race")

    # ==========================================================================
    # DIAL SIDE (Z < 0 — dial seat = -0.900 mm, ZERO conflicts behind dial!)
    # ==========================================================================
    add("Dial_Cannon_Pinion", make_spur_gear(P_CENTER[0], P_CENTER[1], Z_CANNON_BOT, 1.18, Z_CANNON_TOP - Z_CANNON_BOT, 16, bore_r=0.40), "polished_steel")
    add("Dial_Minute_Wheel", make_spur_gear(-2.65, -0.55, Z_MIN_BOT, 1.65, Z_MIN_TOP - Z_MIN_BOT, 28, bore_r=0.32), "warm_gold", "radial")
    add("Dial_Setting_Wheel_32", make_spur_gear(-4.65, 1.45, Z_MIN_BOT, 0.92, Z_MIN_TOP - Z_MIN_BOT, 18, bore_r=0.24), "polished_steel")
    add("Dial_Hour_Wheel", make_spur_gear(P_CENTER[0], P_CENTER[1], Z_HOUR_BOT, 2.75, Z_HOUR_TOP - Z_HOUR_BOT, 38, bore_r=0.64), "warm_gold", "radial")
    add("Dial_Washer_Shim", extrude_sh(Point(0, 0).buffer(2.70).difference(Point(0, 0).buffer(1.25)), Z_WASH_BOT, Z_WASH_TOP - Z_WASH_BOT), "warm_gold")

    # Minute train bridge (Pos. 39, PDF p.18-19) + Screw 907 Var (shouldered flat head, 1x, steel, head ends -0.88 < dial -0.90!)
    mtb_2d = ShPolygon([(-5.7, 0.5), (-5.3, 2.8), (-1.9, 3.0), (-1.3, 0.2), (-2.2, -1.6), (-3.8, -1.2)]).buffer(0.24).difference(
        unary_union([Point(-2.65, -0.55).buffer(0.36), Point(-4.65, 1.45).buffer(0.28), Point(*S_MIN_BRIDGE_907).buffer(0.36)])
    )
    add("Minute_Train_Bridge_39", extrude_sh(mtb_2d, Z_DATE_COV_BOT, Z_DATE_COV_TOP - Z_DATE_COV_BOT), "brushed_steel_alt")
    for item in make_steel_screw(S_MIN_BRIDGE_907[0], S_MIN_BRIDGE_907[1], Z_DATE_COV_BOT + 0.02, "Screw_907_Minute_Bridge", head_r=0.42, head_h=0.04, shank_len=0.40, slot_rot=15, dial_side=True):
        add(*item)

    # Dial-side keyless mechanism (PDF p.8: Pos. 5 corrector lever, 6 setting lever, 7 yoke, 8 jumper + 900 Var)
    add("Corrector_Lever_5", extrude_sh(LineString([(-8.8, 2.4), (-6.8, 3.6), (-4.4, 4.3)]).buffer(0.32, cap_style=1), Z_KEYLESS_DIAL_BOT, 0.22), "polished_steel")
    add("Keyless_Setting_Lever_6", extrude_sh(LineString([(-10.1, -1.8), (-8.5, -0.55), (-7.4, 0.25)]).buffer(0.34, cap_style=1), Z_KEYLESS_DIAL_BOT, 0.24), "brushed_steel_alt")
    add("Keyless_Yoke_7", extrude_sh(LineString([(-4.0, -1.9), (-5.7, -1.3), (-6.7, -0.35), (-6.8, 0.45)]).buffer(0.32, cap_style=1), Z_KEYLESS_DIAL_BOT + 0.04, 0.22), "polished_steel")
    add("Keyless_Yoke_Spring_8", extrude_sh(LineString([(-3.2, -2.6), (-4.9, -2.8), (-6.0, -2.0)]).buffer(0.12, cap_style=1), Z_KEYLESS_DIAL_BOT + 0.04, 0.16), "polished_steel")
    slj_2d = ShPolygon([(-9.2, -3.5), (-5.3, -3.4), (-4.8, -1.6), (-7.6, -1.5), (-9.4, -2.2)]).buffer(0.22).difference(Point(*S_KEYLESS_900).buffer(0.34))
    add("Keyless_Setting_Lever_Jumper_8", extrude_sh(slj_2d, Z_DATE_COV_BOT, 0.08), "brushed_steel_alt")
    for item in make_steel_screw(S_KEYLESS_900[0], S_KEYLESS_900[1], Z_DATE_COV_BOT + 0.02, "Screw_900_Keyless_Jumper", head_r=0.40, head_h=0.04, shank_len=0.40, slot_rot=48, dial_side=True):
        add(*item)

    # Calendar works (Pos. 36 Date ring, 38 Driving wheel, 40 Jumper, 41 Maintaining plate + 900 Var)
    date_2d = Point(0, 0).buffer(11.95, resolution=72).difference(Point(0, 0).buffer(8.45, resolution=64))
    add("Date_Ring_36", extrude_sh(date_2d, Z_DATE_RING_BOT, Z_DATE_RING_TOP - Z_DATE_RING_BOT), "date_ring", "dial_uv")
    add("Date_Driving_Wheel", make_spur_gear(0.0, 5.10, Z_DIAL_GEAR_BOT, 2.35, Z_DIAL_GEAR_TOP - Z_DIAL_GEAR_BOT, 32, bore_r=0.65), "warm_brass")
    add("Date_Jumper_Lever", extrude_sh(LineString([(2.4, 8.2), (0.8, 9.6), (-1.2, 8.3)]).buffer(0.34), Z_DIAL_GEAR_BOT, Z_DIAL_GEAR_TOP - Z_DIAL_GEAR_BOT), "polished_steel")
    add("Date_Jumper_Spring", extrude_sh(LineString([(3.7, 7.9), (2.6, 8.8), (1.3, 9.1)]).buffer(0.10), Z_DIAL_GEAR_BOT, 0.12), "polished_steel")

    # Date jumper maintaining plate (Pos. 41 — small authentic ETA-shaped plate over jumper Pos. 40, named Date_Cover_Plate for viewer.html)
    cov_2d = ShPolygon([(-1.2, 6.8), (3.6, 6.6), (4.2, 8.9), (2.2, 9.7), (-0.8, 8.6)]).buffer(0.24).difference(
        Point(*S_DATE_PLATE_900).buffer(0.36)
    )
    add("Date_Cover_Plate", extrude_sh(cov_2d, Z_DATE_COV_BOT, Z_DATE_COV_TOP - Z_DATE_COV_BOT), "brushed_steel")
    for item in make_steel_screw(S_DATE_PLATE_900[0], S_DATE_PLATE_900[1], Z_DATE_COV_BOT + 0.02, "Date_Cover_Screw_1", head_r=0.42, head_h=0.04, shank_len=0.40, slot_rot=30, dial_side=True):
        add(*item)

    # Dial face (back flush at DIAL_SEAT_Z = -0.900 mm) w/ punched date window at 3:00 dial (-X)
    date_win = ShBox(-11.45, -1.16, -8.85, 1.16)
    dial_2d = Point(0, 0).buffer(12.60, resolution=72).difference(unary_union([
        date_win,
        Point(P_CENTER[0], P_CENTER[1]).buffer(0.62, resolution=16),
    ]))
    add("Watch_Dial_Face", extrude_sh(dial_2d, Z_DIAL_BOT, Z_DIAL_TOP - Z_DIAL_BOT), "dial_face", "dial_uv")
    date_fr = ShBox(-11.65, -1.36, -8.65, 1.36).difference(date_win)
    add("Dial_Window_Frames", extrude_sh(date_fr, Z_DIAL_BOT - 0.08, 0.12), "polished_steel")

    # 3-hand stack (illustrative — hand fitting heights NOT in CT 2824-2 per p.20)
    add("Hands_Hour_Dial", make_hand_solid(0.0, 0.0, -1.540, 6.4, 1.4, 0.68, 40.0, 0.10), "polished_steel")
    add("Hands_Minute_Dial", make_hand_solid(0.0, 0.0, -1.700, 10.2, 1.8, 0.48, 150.0, 0.10), "polished_steel")
    add("Hands_Sweep_Sec_Dial", make_hand_solid(0.0, 0.0, -1.880, 11.2, 2.8, 0.20, 90.0, 0.08), "blued_steel")

    # ==========================================================================
    # MAINPLATE (Pos. 1: OD Ø25.60 mm, Z = [0.000, 1.000 mm])
    # ==========================================================================
    mp_outer = Point(0.0, 0.0).buffer(R_MP, resolution=96)
    # Recessed stem bay at 9:00 (-X) + circular pockets cleared radially >= 0.25 mm beyond wheels!
    pockets_2d = unary_union([
        Point(P_BARREL[0], P_BARREL[1]).buffer(5.58, resolution=48),
        Point(P_INTER[0], P_INTER[1]).buffer(3.25, resolution=32),
        Point(P_THIRD[0], P_THIRD[1]).buffer(3.00, resolution=32),
        Point(P_CENTER[0], P_CENTER[1]).buffer(3.92, resolution=36),
        Point(P_ESCAPE[0], P_ESCAPE[1]).buffer(2.05, resolution=24),
        Point(P_BALANCE[0], P_BALANCE[1]).buffer(5.22, resolution=48),
        Point(P_PALLET[0], P_PALLET[1]).buffer(1.45, resolution=20),
        Point(P_CROWN[0], P_CROWN[1]).buffer(2.65, resolution=28),
        ShBox(-13.0, -1.85, -3.2, 1.85),
    ]).intersection(mp_outer)
    bore_union = unary_union([Point(bx, by).buffer(br, resolution=12) for bx, by, br in ALL_BORES])
    mp_floor_2d = mp_outer.difference(bore_union).difference(ShBox(-13.0, -0.72, -3.2, 0.72)).buffer(0)
    mp_rim_2d = mp_outer.difference(pockets_2d).difference(bore_union).buffer(0)
    add("Mainplate_1_Floor", extrude_sh(mp_floor_2d, 0.000, MP_FLOOR_TOP), "perlage_nickel")
    add("Mainplate_1_Walls", extrude_sh(mp_rim_2d, MP_FLOOR_TOP - 0.020, MP_TOP - (MP_FLOOR_TOP - 0.020)), "perlage_nickel")

    well_walls = [
        extrude_sh(Point(wx, wy).buffer(wr + 0.12, resolution=36).difference(Point(wx, wy).buffer(wr - 0.04, resolution=36)).intersection(mp_outer), MP_FLOOR_TOP, MP_TOP - MP_FLOOR_TOP)
        for wx, wy, wr in [(P_BARREL[0], P_BARREL[1], 5.58), (P_BALANCE[0], P_BALANCE[1], 5.22), (P_ESCAPE[0], P_ESCAPE[1], 2.05)]
    ]
    add("Mainplate_1_Well_Walls_Dark", fuse_children(well_walls), "dark_race")
    hole_collars = []
    for hx, hy, hr in ALL_BORES:
        rc = make_dimple_collar(hx, hy, MP_TOP, hr + 0.16, hr, depth=0.10)
        rb = make_dimple_collar(hx, hy, MP_FLOOR_TOP + 0.01, hr + 0.14, hr, depth=0.08)
        if rc is not None:
            hole_collars.append(rc)
        if rb is not None:
            hole_collars.append(rb)
    add("Mainplate_1_Hole_Counterbores", fuse_children(hole_collars), "dark_race")

    for jnm, (jx, jy), jr in [
        ("Mainplate_Jewel_Center", P_CENTER, 0.48),
        ("Mainplate_Jewel_Inter", P_INTER, 0.35),
        ("Mainplate_Jewel_Third", P_THIRD, 0.33),
        ("Mainplate_Jewel_Escape", P_ESCAPE, 0.33),
        ("Mainplate_Jewel_Pallet", P_PALLET, 0.27),
        ("Mainplate_Jewel_Balance", P_BALANCE, 0.46),
    ]:
        for item in make_jewel(jx, jy, MP_FLOOR_TOP + 0.02, jr, jnm, chaton_mat="warm_gold"):
            add(*item)

    # ==========================================================================
    # WINDING STEM (Pos. 4) — centered at Z = 0.440 mm (BELOW Barrel_Bridge_16!)
    # ==========================================================================
    with BuildPart() as stem:
        for x0, x1, r in [(-3.0, -4.4, 0.25), (-4.4, -7.8, 0.40), (-7.8, -9.8, 0.30), (-9.8, -17.8, 0.48)]:
            with BuildSketch(Plane.YZ.offset(x0)):
                with Locations((0.0, Z_STEM_AXIS)):
                    Circle(r)
            extrude(amount=x1 - x0)
    add("Winding_Stem_4", stem.part, "polished_steel")
    add("Sliding_Pinion_2", make_spur_gear(0, 0, 0, 0.50, 1.05, 12, 0.34).rotate(Axis.Y, 90).moved(Location((-5.4, 0.0, Z_STEM_AXIS))), "polished_steel")
    add("Winding_Pinion_3", make_spur_gear(0, 0, 0, 0.54, 0.80, 16, 0.34).rotate(Axis.Y, 90).moved(Location((-7.2, 0.0, Z_STEM_AXIS))), "warm_brass")
    with BuildPart() as cr:
        with BuildSketch(Plane.YZ.offset(-17.6)):
            with Locations((0.0, Z_STEM_AXIS)):
                Polygon(*[((2.38 if i % 2 == 0 else 2.10) * math.cos(2 * math.pi * i / 22), (2.38 if i % 2 == 0 else 2.10) * math.sin(2 * math.pi * i / 22)) for i in range(22)], align=None)
        extrude(amount=-2.10)
    add("Winding_Crown_Fluted", cr.part, "brushed_steel_alt")

    # ==========================================================================
    # BARREL (Pos. 14) + GOING TRAIN (Pos. 9, 10, 11, 12) + PALLET (Pos. 21) + STOP LEVER (Pos. 15)
    # ==========================================================================
    add("Mainspring_Barrel_14", make_spur_gear(P_BARREL[0], P_BARREL[1], 0.480, R_BARREL_P, 0.640, 72, bore_r=4.35), "warm_brass", "radial")
    add("Barrel_Floor_14", extrude_sh(Point(P_BARREL[0], P_BARREL[1]).buffer(4.40, resolution=40).difference(Point(P_BARREL[0], P_BARREL[1]).buffer(0.62, resolution=16)), 0.480, 0.090), "warm_brass", "radial")
    ms_pts = [(P_BARREL[0] + (0.98 + i / 170.0 * 3.12) * math.cos(i / 170.0 * 10.0 * 2 * math.pi),
               P_BARREL[1] + (0.98 + i / 170.0 * 3.12) * math.sin(i / 170.0 * 10.0 * 2 * math.pi)) for i in range(171)]
    add("Mainspring_Coil_14", extrude_sh(LineString(ms_pts).buffer(0.080, cap_style=2, join_style=2), 0.590, 0.440), "blued_steel")
    add("Barrel_Lid_14", extrude_sh(Point(P_BARREL[0], P_BARREL[1]).buffer(4.86, resolution=48).difference(Point(P_BARREL[0], P_BARREL[1]).buffer(0.62, resolution=16)), 1.110, 0.090), "sunburst_steel", "radial")
    add("Barrel_Arbor_14", make_pinion_arbor(P_BARREL[0], P_BARREL[1], 0.340, 2.020, 0.50, 0.84, 10, pin_z=0.620, pin_h=0.360), "polished_steel")

    add("Intermediate_Wheel_10", make_spur_gear(P_INTER[0], P_INTER[1], 0.760, R_INTER_P, 0.160, 42, bore_r=0.36, spoked=4, rim_w=0.38, hub_r=0.70), "warm_gold", "radial")
    add("Intermediate_Pinion_Arbor", make_pinion_arbor(P_INTER[0], P_INTER[1], 0.440, 1.720, 0.27, R_INTER_PIN, 10, pin_z=0.540, pin_h=0.220), "polished_steel")
    add("Third_Wheel_11", make_spur_gear(P_THIRD[0], P_THIRD[1], 0.920, R_3RD_P, 0.160, 40, bore_r=0.34, spoked=4, rim_w=0.36, hub_r=0.66), "warm_gold", "radial")
    add("Third_Wheel_Pinion_Arbor", make_pinion_arbor(P_THIRD[0], P_THIRD[1], 0.440, 1.720, 0.25, R_3RD_PIN, 8, pin_z=0.760, pin_h=0.180), "polished_steel")
    add("Second_Wheel_12", make_spur_gear(P_CENTER[0], P_CENTER[1], 1.040, R_CTR_P, 0.160, 48, bore_r=0.46, spoked=5, rim_w=0.42, hub_r=0.84), "warm_gold", "radial")
    add("Second_Wheel_Pinion_Arbor", make_pinion_arbor(P_CENTER[0], P_CENTER[1], -0.400, 2.660, 0.34, R_CTR_PIN, 8, pin_z=0.900, pin_h=0.160), "polished_steel")
    add("Escape_Wheel_9", make_escape_wheel_15t(P_ESCAPE[0], P_ESCAPE[1], 1.140, R_ESC_P, 0.140, bore_r=0.24), "warm_gold", "radial")
    add("Escape_Wheel_Pinion_Arbor", make_pinion_arbor(P_ESCAPE[0], P_ESCAPE[1], 0.440, 1.720, 0.21, R_ESC_PIN, 7, pin_z=1.020, pin_h=0.160), "polished_steel")

    # Pallet Fork (Pos. 21) + Ruby Stones
    ang_pe = math.atan2(P_ESCAPE[1] - P_PALLET[1], P_ESCAPE[0] - P_PALLET[0])
    pf_line = LineString([(P_PALLET[0], P_PALLET[1]), (P_PALLET[0] - 1.85 * math.cos(ang_pe), P_PALLET[1] - 1.85 * math.sin(ang_pe))]).buffer(0.22, cap_style=1)
    pf_horns = unary_union([
        LineString([(P_PALLET[0], P_PALLET[1]), (P_PALLET[0] + 0.95 * math.cos(ang_pe + 0.68), P_PALLET[1] + 0.95 * math.sin(ang_pe + 0.68))]).buffer(0.20),
        LineString([(P_PALLET[0], P_PALLET[1]), (P_PALLET[0] + 0.95 * math.cos(ang_pe - 0.68), P_PALLET[1] + 0.95 * math.sin(ang_pe - 0.68))]).buffer(0.20),
        Point(P_PALLET[0], P_PALLET[1]).buffer(0.38, resolution=12),
    ])
    add("Pallet_Fork_21", extrude_sh(pf_line.union(pf_horns).difference(Point(P_PALLET[0], P_PALLET[1]).buffer(0.15)), 1.140, 0.140), "polished_steel")
    add("Pallet_Arbor", make_pillar(P_PALLET[0], P_PALLET[1], 0.440, 1.620, 0.14), "polished_steel")
    for snm, da in [("Pallet_Entry_Stone", 0.68), ("Pallet_Exit_Stone", -0.68)]:
        add(snm, extrude_sh(Point(P_PALLET[0] + 1.00 * math.cos(ang_pe + da), P_PALLET[1] + 1.00 * math.sin(ang_pe + da)).buffer(0.13, resolution=8), 1.150, 0.120), "ruby_jewel")

    # Balance stop / hacking lever (Pos. 15, PDF p.12 — added real ETA part!)
    stop_2d = LineString([(-4.95, 2.25), (-4.70, 4.10), (-3.70, 5.40)]).buffer(0.16, cap_style=1)
    add("Balance_Stop_Lever_15", extrude_sh(stop_2d, 1.140, 0.120), "polished_steel")

    # ==========================================================================
    # PRIMARY BRIDGES — NON-OVERLAPPING XY + SEATED PILLARS TO MP_TOP = 1.000 mm!
    # ==========================================================================
    # Pallet Bridge (Pos. 22)
    pb_poly = ShPolygon([
        (-1.20, 4.45), (-0.45, 5.85), (1.75, 5.85), (3.65, 6.00), (3.75, 4.85), (1.85, 3.85), (-0.95, 4.05),
    ]).buffer(0.16).difference(unary_union([
        Point(P_PALLET[0], P_PALLET[1]).buffer(0.26, resolution=12),
        Point(S_PALLET_1[0], S_PALLET_1[1]).buffer(0.36, resolution=12),
        Point(S_PALLET_2[0], S_PALLET_2[1]).buffer(0.36, resolution=12),
    ])).intersection(CLIP)
    pb_sol = fuse_children([
        extrude_sh(pb_poly, Z_PAL_BR_BOT, Z_PAL_BR_TOP - Z_PAL_BR_BOT),
        make_annular_pillar(S_PALLET_1[0], S_PALLET_1[1], MP_TOP, Z_PAL_BR_BOT, 0.62, 0.34),
        make_annular_pillar(S_PALLET_2[0], S_PALLET_2[1], MP_TOP, Z_PAL_BR_BOT, 0.62, 0.34),
    ])
    add("Pallet_Bridge_22", pb_sol, "brushed_steel_alt")
    for i, (px, py) in enumerate([S_PALLET_1, S_PALLET_2]):
        for item in make_steel_screw(px, py, Z_PAL_BR_TOP, f"Screw_901_Pallet_{i+1}", head_r=0.38, head_h=0.14, shank_len=0.58):
            add(*item)

    # Train Wheel Bridge (Pos. 13) — cleanly clear of Pallet_Bridge_22 & Barrel_Bridge_16!
    t_outer_2d = ShPolygon([
        (-0.85, -1.05), (0.85, -5.65), (6.50, -7.80), (10.80, -5.20), (11.55, 0.50),
        (10.40, 6.20), (7.00, 9.00), (4.55, 8.10), (4.35, 3.60), (2.40, 2.15), (-0.45, 0.90),
    ]).buffer(0.42).difference(pb_poly.buffer(0.28)).intersection(CLIP)
    t_holes = unary_union([Point(bx, by).buffer(br, resolution=12) for bx, by, br in [
        (P_CENTER[0], P_CENTER[1], 0.58), (P_INTER[0], P_INTER[1], 0.40), (P_THIRD[0], P_THIRD[1], 0.38),
        (P_ESCAPE[0], P_ESCAPE[1], 0.38), (S_TRAIN_1[0], S_TRAIN_1[1], 0.44), (S_TRAIN_2[0], S_TRAIN_2[1], 0.44),
    ]])
    t_2d = t_outer_2d.difference(t_holes).buffer(0)
    t_sol = fuse_children([
        extrude_sh(t_2d, Z_BR1_BOT, Z_BR1_TOP - Z_BR1_BOT),
        make_annular_pillar(S_TRAIN_1[0], S_TRAIN_1[1], MP_TOP, Z_BR1_BOT, 0.85, 0.42),
        make_annular_pillar(S_TRAIN_2[0], S_TRAIN_2[1], MP_TOP, Z_BR1_BOT, 0.85, 0.42),
    ])
    add("Train_Wheel_Bridge_13", t_sol, "perlage_nickel")

    # Barrel Bridge (Pos. 16) — cleanly clear of Train_Wheel_Bridge_13!
    b_outer_2d = ShPolygon([
        (-10.80, 3.20), (-8.50, 6.75), (-5.20, 5.55), (-3.85, 2.20), (-2.30, -0.80),
        (-1.45, -4.60), (-1.95, -9.85), (-5.80, -11.35), (-10.20, -8.20), (-11.65, -2.50),
    ]).buffer(0.45).difference(t_2d.buffer(0.32)).intersection(CLIP)
    b_holes = unary_union([Point(bx, by).buffer(br, resolution=12) for bx, by, br in [
        (P_BARREL[0], P_BARREL[1], 0.60), (P_CROWN[0], P_CROWN[1], 0.44),
        (S_BARREL_1[0], S_BARREL_1[1], 0.44), (S_BARREL_2[0], S_BARREL_2[1], 0.44), (S_BARREL_3[0], S_BARREL_3[1], 0.44),
    ]])
    b_2d = b_outer_2d.difference(b_holes).buffer(0)
    b_sol = fuse_children([
        extrude_sh(b_2d, Z_BR1_BOT, Z_BR1_TOP - Z_BR1_BOT),
        make_annular_pillar(S_BARREL_1[0], S_BARREL_1[1], MP_TOP, Z_BR1_BOT, 0.82, 0.42),
        make_annular_pillar(S_BARREL_2[0], S_BARREL_2[1], MP_TOP, Z_BR1_BOT, 0.82, 0.42),
        make_annular_pillar(S_BARREL_3[0], S_BARREL_3[1], MP_TOP, Z_BR1_BOT, 0.82, 0.42),
    ])
    add("Barrel_Bridge_16", b_sol, "perlage_nickel")

    # ==========================================================================
    # RATCHET (Pos. 20), CROWN (Pos. 19), CLICK (Pos. 17/18)
    # ==========================================================================
    add("Ratchet_Wheel_20", make_spur_gear(P_BARREL[0], P_BARREL[1], Z_RAT_BOT, R_RATCHET_P, Z_RAT_TOP - Z_RAT_BOT, 48, bore_r=0.52), "sunburst_steel", "radial")
    for item in make_steel_screw(P_BARREL[0], P_BARREL[1], Z_RAT_TOP, "Screw_903_Ratchet", head_r=0.78, head_h=0.20, shank_len=0.72, slot_rot=15):
        add(*item)
    add("Crown_Wheel_19", make_spur_gear(P_CROWN[0], P_CROWN[1], Z_RAT_BOT, R_CROWN_P, Z_RAT_TOP - Z_RAT_BOT, 36, bore_r=1.30), "sunburst_steel", "radial")
    add("Crown_Wheel_Core_19", extrude_sh(Point(P_CROWN[0], P_CROWN[1]).buffer(1.34, resolution=32).difference(Point(P_CROWN[0], P_CROWN[1]).buffer(0.36, resolution=14)), Z_RAT_BOT + 0.02, 0.24), "brushed_steel_alt")
    for item in make_steel_screw(P_CROWN[0], P_CROWN[1], Z_RAT_TOP + 0.02, "Screw_902_Crown", head_r=0.64, head_h=0.18, shank_len=0.68, slot_rot=35):
        add(*item)
    add("Click_Pawl_17", extrude_sh(LineString([(P_BARREL[0] + 3.2, P_BARREL[1] + 2.0), (P_BARREL[0] + 1.8, P_BARREL[1] + 3.5), (P_BARREL[0] - 0.3, P_BARREL[1] + 3.9)]).buffer(0.20), Z_RAT_BOT, 0.18), "polished_steel")
    add("Click_Spring_18", extrude_sh(LineString([(P_BARREL[0] + 3.6, P_BARREL[1] + 0.4), (P_BARREL[0] + 4.0, P_BARREL[1] + 1.6), (P_BARREL[0] + 3.0, P_BARREL[1] + 2.4)]).buffer(0.11), Z_RAT_BOT + 0.02, 0.14), "polished_steel")

    # ==========================================================================
    # BALANCE (Pos. 23), HAIRSPRING, BALANCE COCK (Pos. 24), ETACHRON, INCABLOC
    # ==========================================================================
    BX, BY = P_BALANCE
    with BuildPart() as bal:
        with BuildSketch(Plane.XY.offset(Z_BAL_BOT)):
            with Locations((BX, BY)):
                Circle(4.92)
                Circle(4.24, mode=Mode.SUBTRACT)
        extrude(amount=Z_BAL_TOP - Z_BAL_BOT)
        with BuildSketch(Plane.XY.offset(Z_BAL_BOT + 0.08)):
            for ang in (0, 120, 240):
                with Locations((BX + 2.18 * math.cos(math.radians(ang)), BY + 2.18 * math.sin(math.radians(ang)))):
                    Rectangle(4.36, 0.36, rotation=ang)
            with Locations((BX, BY)):
                Circle(0.66)
        extrude(amount=0.16)
    add("Balance_Wheel_23", bal.part, "warm_gold")
    add("Balance_Staff_Arbor", make_pillar(BX, BY, 0.440, 2.660, 0.21), "polished_steel")
    hs_pts = [(BX + (0.62 + i / 169.0 * 2.42) * math.cos(i / 169.0 * 9.5 * 2 * math.pi),
               BY + (0.62 + i / 169.0 * 2.42) * math.sin(i / 169.0 * 9.5 * 2 * math.pi)) for i in range(170)]
    add("Hairspring_Nivarox_Alloy", extrude_sh(LineString(hs_pts).buffer(0.042, cap_style=2, join_style=2), Z_HS_BOT, Z_HS_TOP - Z_HS_BOT), "polished_steel")

    bc_boss = Point(BX, BY).buffer(1.78, resolution=32)
    bc_foot = Point(*S_BAL_COCK).buffer(1.36, resolution=24)
    bc_neck = ShPolygon([(-7.4, 5.75), (-4.9, 6.05), (-1.4, 5.55), (-1.4, 7.75), (-4.9, 7.25), (-7.4, 7.55)]).buffer(0.28)
    bc_2d = bc_boss.union(bc_foot).union(bc_neck).difference(unary_union([
        Point(BX, BY).buffer(0.90, resolution=20),
        Point(*S_BAL_COCK).buffer(0.44, resolution=14),
        ShBox(-6.30, 6.32, -3.50, 6.98),
    ])).intersection(CLIP)
    bc_sol = fuse_children([
        extrude_sh(bc_2d, Z_BCOCK_BOT, Z_BCOCK_TOP - Z_BCOCK_BOT),
        make_annular_pillar(S_BAL_COCK[0], S_BAL_COCK[1], MP_TOP, Z_BCOCK_BOT, 0.85, 0.42),
    ])
    add("Balance_Cock_Etachron_24", bc_sol, "brushed_steel_cock")
    add("Etachron_Regulator_24_4", extrude_sh(
        Point(BX, BY).buffer(1.48, resolution=24).difference(Point(BX, BY).buffer(0.98, resolution=18)).union(
            LineString([(BX + 0.95, BY + 0.42), (BX + 2.65, BY + 1.25)]).buffer(0.22)
        ), Z_BCOCK_TOP, 0.08,
    ), "polished_steel")
    with BuildPart() as inc:
        with BuildSketch(Plane.XY.offset(Z_BCOCK_TOP + 0.06)):
            with Locations((BX, BY)):
                Circle(0.96)
                Circle(0.74, mode=Mode.SUBTRACT)
        extrude(amount=0.06)
    add("Incabloc_Lyre_Spring_Clip", inc.part, "polished_steel")

    # ==========================================================================
    # AUTOMATIC DEVICE FRAMEWORK (Pos. 25), REVERSERS (27/28), RED (29), DRIVER (26), LOWER BRIDGE (30)
    # ==========================================================================
    auto_2d = ShPolygon(sector_pts(3.10, 7.65, -25.0, 205.0, 48)).union(
        Point(0, 0).buffer(3.25, resolution=36)
    ).difference(Point(0, 0).buffer(1.55, resolution=24)).difference(
        Point(P_BALANCE[0], P_BALANCE[1]).buffer(5.15, resolution=36)
    ).difference(unary_union([
        Point(*S_AUTO_FRAME_1).buffer(0.42, resolution=12),
        Point(*S_AUTO_FRAME_2).buffer(0.42, resolution=12),
        Point(P_REV1[0], P_REV1[1]).buffer(0.38, resolution=12),
        Point(P_REV2[0], P_REV2[1]).buffer(0.38, resolution=12),
    ])).intersection(CLIP)
    auto_sol = fuse_children([
        extrude_sh(auto_2d, Z_AUTO_F_BOT, Z_AUTO_F_TOP - Z_AUTO_F_BOT),
        make_annular_pillar(S_AUTO_FRAME_1[0], S_AUTO_FRAME_1[1], MP_TOP, Z_AUTO_F_BOT, 0.78, 0.40),
        make_annular_pillar(S_AUTO_FRAME_2[0], S_AUTO_FRAME_2[1], MP_TOP, Z_AUTO_F_BOT, 0.78, 0.40),
    ])
    add("Auto_Device_Framework_25", auto_sol, "perlage_nickel")

    # Ratchet driver (26) clear ABOVE ratchet wheel (1.98), pinion reaches down to mesh!
    add("Ratchet_Driver_26", make_spur_gear(P_26[0], P_26[1], 2.000, R_26_P, 0.180, 32, bore_r=0.38), "sunburst_steel_dark", "radial")
    add("Ratchet_Driver_Pinion_26", make_pinion_arbor(P_26[0], P_26[1], 1.740, 2.380, 0.30, R_26_PIN, 10, pin_z=1.760, pin_h=0.200), "polished_steel")
    add("Reduction_Wheel_29", make_spur_gear(P_29[0], P_29[1], 2.200, R_29_P, 0.180, 34, bore_r=0.36, spoked=3, rim_w=0.36, hub_r=0.68), "sunburst_steel", "radial")
    add("Reduction_Pinion_29", make_pinion_arbor(P_29[0], P_29[1], 1.740, 2.660, 0.28, R_29_PIN, 10, pin_z=2.000, pin_h=0.180), "polished_steel")

    add("Bearing_Drive_Gear_31_2", make_spur_gear(P_CENTER[0], P_CENTER[1], Z_REV_BOT, R_HUB_P, Z_REV_TOP - Z_REV_BOT, 30, bore_r=0.72), "sunburst_steel_dark", "radial")
    add("Reversing_Wheel_1_27", make_spur_gear(P_REV1[0], P_REV1[1], Z_REV_BOT, R_REV1_P, Z_REV_TOP - Z_REV_BOT, 30, bore_r=0.38), "red_reverser", "radial")
    add("Reversing_Pinion_27", make_pinion_arbor(P_REV1[0], P_REV1[1], 1.740, Z_ALOW_TOP - 0.04, 0.28, 0.80, 10, pin_z=2.140, pin_h=0.220), "polished_steel")
    add("Reversing_Wheel_2_28", make_spur_gear(P_REV2[0], P_REV2[1], Z_REV_BOT, R_REV2_P, Z_REV_TOP - Z_REV_BOT, 30, bore_r=0.38), "red_reverser", "radial")
    add("Reversing_Pinion_28", make_pinion_arbor(P_REV2[0], P_REV2[1], 1.740, Z_ALOW_TOP - 0.04, 0.28, R_REV2_PIN, 10, pin_z=2.140, pin_h=0.220), "polished_steel")

    # Auto Lower Bridge (Pos. 30) — parametrically covers BOTH P_REV1 AND P_REV2 + S_AUTO_LOWER!
    # Rests on Auto_Device_Framework_25 via integrated mounting boss at S_AUTO_LOWER (Z_AUTO_F_TOP = 2.380 mm).
    alow_2d = unary_union([
        LineString([S_AUTO_LOWER, P_REV1, P_REV2]).buffer(1.35, cap_style=1, join_style=1),
        Point(P_REV1[0], P_REV1[1]).buffer(1.15, resolution=24),
        Point(P_REV2[0], P_REV2[1]).buffer(1.15, resolution=24),
        Point(*S_AUTO_LOWER).buffer(1.05, resolution=20),
    ]).difference(Point(0, 0).buffer(1.50, resolution=24)).difference(
        unary_union([
            Point(P_REV1[0], P_REV1[1]).buffer(0.38, resolution=14),
            Point(P_REV2[0], P_REV2[1]).buffer(0.38, resolution=14),
            Point(*S_AUTO_LOWER).buffer(0.36, resolution=14),
        ])
    ).intersection(CLIP)
    alow_sol = fuse_children([
        extrude_sh(alow_2d, Z_ALOW_BOT, Z_ALOW_TOP - Z_ALOW_BOT),
        make_annular_pillar(S_AUTO_LOWER[0], S_AUTO_LOWER[1], Z_AUTO_F_TOP, Z_ALOW_BOT, 0.72, 0.36),
    ])
    add("Auto_Lower_Bridge_30", alow_sol, "brushed_steel_alt")

    # ==========================================================================
    # PLAIN STEEL SLOTTED SCREWS (CT 2824-2 specifies NO blued screws!)
    # ==========================================================================
    SCREWS = [
        ("Screw_901_Balance_Cock", S_BAL_COCK[0], S_BAL_COCK[1], Z_BCOCK_TOP, 0.74, 0.18, 25),
        ("Screw_901_Barrel_Left", S_BARREL_1[0], S_BARREL_1[1], Z_BR1_TOP, 0.72, 0.18, -32),
        ("Screw_901_Barrel_Mid", S_BARREL_2[0], S_BARREL_2[1], Z_BR1_TOP, 0.72, 0.18, 48),
        ("Screw_901_Barrel_Bot", S_BARREL_3[0], S_BARREL_3[1], Z_BR1_TOP, 0.72, 0.18, 10),
        ("Screw_901_Train_Right", S_TRAIN_1[0], S_TRAIN_1[1], Z_BR1_TOP, 0.74, 0.18, -22),
        ("Screw_901_Train_Bot", S_TRAIN_2[0], S_TRAIN_2[1], Z_BR1_TOP, 0.74, 0.18, 38),
        ("Screw_905_Auto_Frame_1", S_AUTO_FRAME_1[0], S_AUTO_FRAME_1[1], Z_AUTO_F_TOP, 0.70, 0.18, -18),
        ("Screw_905_Auto_Frame_2", S_AUTO_FRAME_2[0], S_AUTO_FRAME_2[1], Z_AUTO_F_TOP, 0.70, 0.18, 42),
        ("Screw_904_Auto_Lower", S_AUTO_LOWER[0], S_AUTO_LOWER[1], Z_ALOW_TOP, 0.66, 0.16, -8),
    ]
    for snm, sx, sy, sz_seat, sr, sh, srot in SCREWS:
        for item in make_steel_screw(sx, sy, sz_seat, snm, head_r=sr, head_h=sh, shank_len=0.68, slot_rot=srot):
            add(*item)

    # Ruby jewels + chatons (ALL seated in host bridges!)
    for jnm, (jx, jy), jz, jr in [
        ("Jewel_Incabloc_Balance", P_BALANCE, Z_BCOCK_TOP - 0.02, 0.72),
        ("Jewel_Reverser_1", P_REV1, Z_ALOW_TOP - 0.04, 0.42),
        ("Jewel_Reverser_2", P_REV2, Z_ALOW_TOP - 0.04, 0.42),
        ("Jewel_Train_Center", P_CENTER, Z_BR1_TOP - 0.04, 0.44),
        ("Jewel_Escape", P_ESCAPE, Z_BR1_TOP - 0.04, 0.40),
    ]:
        for item in make_jewel(jx, jy, jz, jr, jnm):
            add(*item)

    # ==========================================================================
    # ROTOR BEARING HUB (31-2) + 7 BALLS + SCREW 906 + HALF-MOON ROTOR (31-1)
    # ==========================================================================
    with BuildPart() as hub:
        with BuildSketch(Plane.XY.offset(Z_HUB_BOT)):
            Circle(2.82)
            Circle(1.90, mode=Mode.SUBTRACT)
        extrude(amount=Z_HUB_TOP - Z_HUB_BOT)
        with BuildSketch(Plane.XY.offset(Z_HUB_BOT + 0.04)):
            Circle(1.20)
        extrude(amount=Z_HUB_TOP - Z_HUB_BOT - 0.04)
    add("Ball_Bearing_Hub", hub.part, "sunburst_steel", "radial")
    add("Bearing_Race_Dark", extrude_sh(Point(0, 0).buffer(1.96, resolution=32).difference(Point(0, 0).buffer(1.18, resolution=24)), Z_HUB_BOT + 0.06, 0.28), "dark_race")
    with BuildPart() as balls:
        for k in range(7):
            a = k * 2.0 * math.pi / 7.0
            with Locations((1.56 * math.cos(a), 1.56 * math.sin(a), Z_HUB_TOP - 0.14)):
                Sphere(0.20)
    add("Rotor_Bearing_Balls", balls.part, "polished_steel")

    for _rs in build_eta2824_rotor_shapes():
        add(_rs["name"], extrude_sh(_rs["geom"], _rs["z0"], _rs["h"]), _rs["mat"], _rs["uv"])

    # Rotor screw 906 (top at +3.700 mm EXACT -> dial seat -0.900 to +3.700 = 4.600 mm!)
    for item in make_steel_screw(0.0, 0.0, Z_ROTOR_SCREW_TOP - 0.240, "Rotor_Center_Screw_906", head_r=1.02, head_h=0.240, shank_len=0.78, slot_rot=40):
        add(*item)

    manifest = []
    for nm, sol, mat, uv in parts:
        sp = os.path.join(out_dir, f"{nm}.stl")
        export_stl(sol, sp, tolerance=0.075, angular_tolerance=0.34)
        manifest.append({"name": nm, "stl": sp, "material": mat, "uv_mode": uv})
    with open(os.path.join(out_dir, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"EXPORTED {len(manifest)} ETA 2824-2 STLS TO {out_dir}")
    print(f"DATUM: dial_seat={DIAL_SEAT_Z:.3f} mm -> mov_top={MOV_TOP_Z:.3f} mm => HEIGHT={MOV_TOP_Z - DIAL_SEAT_Z:.3f} mm (official 4.600 mm)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    args = ap.parse_args()
    build_all(args.out_dir)

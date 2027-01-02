"""
Standalone Reproducible Build123d Generator — CITIZEN / MIYOTA Cal. 8215 (11 1/2''', Ø26.00 mm, H=5.67 mm)

Shared base for miyota-8215 (and sharedBase reference for miyota-8205, miyota-8315).
Zero external scratch helper imports. Zero copied PDFs or traced vectors.

Official Reference Sources (kept outside repo):
  - miyota_8215_spec.pdf (pp. 1-2): Ø26.00 mm, H=5.67 mm, 21J, 21,600 vph, 49° lift, ~42h,
    stem 065-212, dial screw 929-610, plastic holder 500-710, CCW winding (viewed from caseback).
  - miyota_8215_drawing.pdf:
      p. 1 (8215C020, 2021/03/12, 1/1000 mm):
          Mainplate OD Ø26.000 ± 0.020, steps Ø25.600, rotor max Ø25.600 (inner step Ø23.300),
          rotor rim edge 0.550, date dial OD Ø23.000, mainplate height 0.520+0.750+0.800 = 2.070,
          bridge deck 2.070+1.450 = 3.520, total height 2.070+3.600 = 5.670,
          stem centerline ST = 2.520 from dial seat face,
          balance wheel Ø9.400 centered at caseback (+3.461, -5.912),
          stem removal hole (-11.500, -2.200),
          dial feet DH1 (-2.200, -11.900), DH2 (+7.100, +9.800), DH1~DH2 = 23.609,
          casing clamp screws CS1 (-5.150, -10.750), CS2 (+10.450, +5.750),
          locating pins P17 (+5.100, -11.250), P18 (+6.150, +10.650),
          dial screws DS1 14.214° (6H->3H), DS2 39.692° (12H->9H),
          hand pipes (from 0.400 dial front): hour Ø1.520 h7 @ 1.130, minute Ø1.000 @ 1.500 (1.130+0.370),
          sweep seconds Ø0.170 ± 0.004 @ 1.850 (1.130+0.370+0.350).
      p. 2 (821AD000, 2015/08/18):
          Dial thickness 0.400 ± 0.040, center hole Ø2.000 ± 0.040,
          date window 8.950..11.300 (width 2.350) × height 1.900 at 3H,
          dial feet Ø0.725 ± 0.010, DH1 (-2.165, -11.855), DH2 (+7.065, +9.800) in caseback coords.
      p. 3 (2120S001, 2008/11/14):
          Setting stem 065-212: L=20.000, S0.9 P=0.225 thread, hub Ø1.200, square □0.600 on Ø0.740.
      p. 4 (8200E003, 2019/07/29):
          Movement holder 500-710: OD Ø29.230 (step Ø28.550), H=2.120 (total 2.840).
  - m8215_parts.pdf (p. 1): Official Cal. 8215 Parts List (part codes & screw counts).

INTERNAL GEOMETRY NOTE:
  XY centers of going train / winding wheels, exact bridge contour curves, tooth counts,
  and internal Z-tier thicknesses NOT published in the official PDFs are illustrative CAD
  ("unverified") laid out around the official verified datums and macro reference proportions.

Coordinate Convention (Build123d XY plane = watch caseback view, mm):
  - Center axis (hands / rotor pivot) = (0, 0)
  - 3H (crown/stem ST, date window) = -X (left in caseback view; RIGHT in dial view)
  - 9H = +X (right in caseback view; LEFT in dial view)
  - 12H = +Y (up in caseback view; maps to -Z in glTF Y-up)
  - 6H = -Y (down in caseback view; maps to +Z in glTF Y-up)
  - Z = 0.000 mm = Dial seat face (back of 0.400 mm dial)
  - +Z = Caseback / rotor side (total movement height excl. hands = [0.000, 5.670] mm)
  - -Z = Dial / hands side (watch dial = [-0.400, 0.000], hand tips down to -2.250 mm)
"""
import argparse
import json
import math
import os
import shutil
import sys

from shapely.geometry import LineString, MultiPolygon, Point, Polygon as ShPolygon, box as ShBox
from shapely.ops import orient, unary_union
from build123d import (
    Align,
    BuildLine,
    BuildPart,
    BuildSketch,
    Cylinder,
    Locations,
    Mode,
    Plane,
    Polyline,
    export_stl,
    extrude,
    make_face,
)

DEFAULT_OUT_DIR = r"C:\Users\timsp\.gemini\antigravity\brain\cb512f0c-996c-43e5-8efc-16e4e45c18a4\scratch\miyota8215_parts"

# ---------------------------------------------------------------------------
# 1. OFFICIAL VERIFIED CONSTANTS (mm) — cited doc + page in header
# ---------------------------------------------------------------------------
DIA_MM = 26.000              # 8215C020 p.1: φ26.000 ± 0.020
R_MP = DIA_MM * 0.5          # 13.000 mm exact
R_STEP = 12.800              # 8215C020 p.1: φ25.600 steps & max rotor OD
R_ROTOR_STEP = 11.650        # 8215C020 p.1: (φ23.300) rotor inner step
R_DATE_OD = 11.500           # 8215C020 p.1: φ23.000 (Date dial)
R_BAL_OUT = 4.700            # 8215C020 p.1: φ9.400 balance wheel OD
R_DIAL = 12.900              # Reference dial OD (case-dependent; clears R_MP)
R_DIAL_HOLE = 1.000          # 821AD000 p.2: φ2.000 ± 0.040 center hole

# Height datum (Z = 0.000 mm = dial seat face, +Z toward caseback/rotor)
Z_DIAL_FRONT = -0.400        # 821AD000 p.2: 0.400 ± 0.040 dial thickness
Z_DIAL_SEAT = 0.000          # Datum
Z_MP_STEP1 = 0.520           # 8215C020 p.1: 520
Z_MP_STEP2 = 1.270           # 8215C020 p.1: 520 + 750
Z_MP_TOP = 2.070             # 8215C020 p.1: 520 + 750 + 800 = 2070
Z_STEM = 2.520               # 8215C020 p.1: ST 2520 from dial seat face
Z_BRIDGE_TOP = 3.520         # 8215C020 p.1: 2070 + 1450 = 3520
Z_MOV_TOP = 5.670            # 8215C020 p.1: 2070 + 3600 = 5670 exact!

# Hand pipe diameters & heights (8215C020 p.1, measured from dial front Z_DIAL_FRONT = -0.400)
R_HOUR_PIPE = 0.760          # φ1.520 h7 (+0/-0.010)
R_MIN_PIPE = 0.500           # φ1.000 (+0.003/-0.005)
R_SEC_PIPE = 0.085           # φ0.170 ± 0.004
Z_HOUR_PIPE_TIP = Z_DIAL_FRONT - 1.130   # -1.530 mm
Z_MIN_PIPE_TIP = Z_HOUR_PIPE_TIP - 0.370 # -1.900 mm (1.500 above dial)
Z_SEC_PIPE_TIP = Z_MIN_PIPE_TIP - 0.350  # -2.250 mm (1.850 above dial)

# Official XY positions (caseback view: -X = 3H, +X = 9H, +Y = 12H, -Y = 6H)
P_CENTER = (0.000, 0.000)
P_BALANCE = (3.461, -5.912)        # 8215C020 p.1 exact!
P_STEM_REM = (-11.500, -2.200)     # 8215C020 p.1: hole for stem removal
P_DH1 = (-2.165, -11.855)          # 821AD000 p.2 (8215C020 nominal: -2.200, -11.900)
P_DH2 = (7.065, 9.800)             # 821AD000 p.2 (8215C020 nominal: +7.100, +9.800)
P_CS1 = (-5.150, -10.750)          # 8215C020 p.1 casing clamp screw 1
P_CS2 = (10.450, 5.750)            # 8215C020 p.1 casing clamp screw 2
P_P17 = (5.100, -11.250)           # 8215C020 p.1 locating pin P17
P_P18 = (6.150, 10.650)            # 8215C020 p.1 locating pin P18
ANG_DS1 = math.radians(14.214)     # 8215C020 p.1 (from 6H toward 3H)
ANG_DS2 = math.radians(39.692)     # 8215C020 p.1 (from 12H toward 9H)
P_DS1 = (-12.05 * math.sin(ANG_DS1), -12.05 * math.cos(ANG_DS1))
P_DS2 = (12.05 * math.sin(ANG_DS2), 12.05 * math.cos(ANG_DS2))

# ---------------------------------------------------------------------------
# 2. INTERNAL ILLUSTRATIVE GEOMETRY ("unverified" — not dimensioned in PDFs)
# ---------------------------------------------------------------------------
def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def solve_circle_pair(p1, r1, p2, r2, pick_sign=+1):
    d = dist(p1, p2)
    assert abs(r1 - r2) < d < (r1 + r2), f"No intersect d={d:.3f} r1={r1:.3f} r2={r2:.3f}"
    a = (r1 * r1 - r2 * r2 + d * d) / (2.0 * d)
    h = math.sqrt(max(0.0, r1 * r1 - a * a))
    ux, uy = (p2[0] - p1[0]) / d, (p2[1] - p1[1]) / d
    return (p1[0] + a * ux - pick_sign * h * uy, p1[1] + a * uy + pick_sign * h * ux)


# Barrel & train XY (unverified — placed to match caseback photo & official balance center)
P_BARREL = (-1.85, 5.75)
R_BAR_P = 4.70
R_3_PIN = 0.85
R_C_PIN = 0.85
P_THIRD = solve_circle_pair(P_BARREL, R_BAR_P + R_3_PIN, P_CENTER, 3.85, pick_sign=-1)
if P_THIRD[0] < 0:
    P_THIRD = solve_circle_pair(P_BARREL, R_BAR_P + R_3_PIN, P_CENTER, 3.85, pick_sign=+1)
R_3_P = dist(P_THIRD, P_CENTER) - R_C_PIN
P_FOURTH = (5.05, 2.35)
P_ESCAPE = (2.85, -1.35)
R_C_P = 2.80
R_E_P = 1.44
ue = (
    (P_BALANCE[0] - P_ESCAPE[0]) / dist(P_ESCAPE, P_BALANCE),
    (P_BALANCE[1] - P_ESCAPE[1]) / dist(P_ESCAPE, P_BALANCE),
)
P_PALLET = (P_ESCAPE[0] + ue[0] * 1.65, P_ESCAPE[1] + ue[1] * 1.65)
P_SWEEP_SEC = (1.15, 0.90)  # Indirect-drive sweep second pinion 025-670 region (unverified)

# Winding gear train (exact pitch-circle tangency -> zero tooth overlap!)
R_RATCHET_P = 3.40
R_CROWN_P = 1.90
P_CROWN = solve_circle_pair(P_BARREL, R_RATCHET_P + R_CROWN_P, (-6.25, 0.0), R_CROWN_P + 0.55, pick_sign=-1)
if P_CROWN[1] < 0.8 or math.hypot(*P_CROWN) + R_CROWN_P > 11.4:
    P_CROWN = solve_circle_pair(P_BARREL, R_RATCHET_P + R_CROWN_P, (-6.25, 0.0), R_CROWN_P + 0.55, pick_sign=+1)
# Guarantee zero overlap with ratchet wheel outer addendum
assert dist(P_BARREL, P_CROWN) >= R_RATCHET_P + R_CROWN_P - 0.01

P_RED1 = (5.75, 5.95)       # Reduction wheel 088-120 visible in ~1:30 cutout
P_PAWL = (-3.25, -5.65)     # Pawl winding wheel 141-190

# Mainplate inner web & dial-side cavity Z-tiers (unverified internal splits inside [0.000, 2.070])
Z_MP_WEB_BOT = 0.920
Z_MP_WEB_TOP = Z_MP_TOP     # 2.070 mm exact!

# Barrel recessed in punched mainplate well (unverified internal Z)
Z_BAR_FLOOR_0 = 1.180
Z_BAR_FLOOR_1 = 1.340
Z_BAR_DRUM_0 = 1.340
Z_BAR_DRUM_1 = 2.680
Z_BAR_LID_0 = 2.680
Z_BAR_LID_1 = 2.840

# Going train strictly non-overlapping vertical disc tiers (above 2.070 web, below 3.020 bridge deck!)
H_DISC = 0.160
Z_CTR = 2.120   # [2.120, 2.280]
Z_3RD = 2.320   # [2.320, 2.480]
Z_4TH = 2.500   # [2.500, 2.660]
Z_ESC = 2.680   # [2.680, 2.840] (clears pallet bridge bottom 2.880!)
Z_SWP = 2.900   # [2.900, 3.040] (sweep second pinion 025-670 wheel tier)

# Bridges & cocks — deck bottoms hover cleanly over train, seating legs touch Z_MP_TOP = 2.070 exact!
Z_BR_DECK_0 = 3.140
Z_BR_DECK_1 = Z_BRIDGE_TOP  # 3.520 mm exact (8215C020: 2070 + 1450)!
Z_CC_DECK_0 = 3.220
Z_CC_DECK_1 = 3.480         # Center wheel cock 711-074
Z_PB_DECK_0 = 2.880
Z_PB_DECK_1 = 3.100         # Pallet cock 708-095 (strictly below balance wheel!)
Z_BAL_0 = 3.160
Z_BAL_1 = 3.480             # Balance wheel rim [3.160, 3.480] (above pallet cock!)
Z_HS_0 = 3.520
Z_HS_1 = 3.620              # Hairspring [3.520, 3.620] (clear inside bridge cutout!)
Z_BC_DECK_0 = 3.680
Z_BC_DECK_1 = 4.080         # Balance cock 710-159 deck (clear below rotor 4.460!)

# Winding gears & automatic train (above 3.520 bridge deck!)
Z_RAT_0 = 3.560
Z_RAT_1 = 3.840
Z_CRN_0 = 3.560
Z_CRN_1 = 3.840
Z_RED_0 = 3.940
Z_RED_1 = 4.200
Z_PAWL_0 = 3.940
Z_PAWL_1 = 4.180

# Oscillating weight / rotor (top = 5.670 mm exact per 8215C020 p.1!)
Z_ROT_HUB_0 = 4.460
Z_ROT_HUB_1 = 5.040
Z_ROT_RIM_0 = 4.580
Z_ROT_RIM_1 = 5.130         # thickness = 0.550 mm exact (8215C020: 550)!
Z_ROT_BODY_0 = 4.700
Z_ROT_BODY_1 = 5.100
Z_ROT_SCREW_SEAT = 5.290
Z_ROT_SCREW_H = Z_MOV_TOP - Z_ROT_SCREW_SEAT  # 0.380 mm -> top = 5.670 mm EXACT!

# Clipping helpers
CLIP_MP = Point(0.0, 0.0).buffer(R_MP, resolution=128)
CLIP_IN = Point(0.0, 0.0).buffer(12.22, resolution=96)
CLIP_CAV = Point(0.0, 0.0).buffer(11.75, resolution=96)


# ---------------------------------------------------------------------------
# 3. GEOMETRY & EXPORT HELPERS
# ---------------------------------------------------------------------------
def poly_to_solid(sh_poly, z0, h):
    if sh_poly is None or sh_poly.is_empty:
        return None
    parts = [
        g
        for g in (sh_poly.geoms if hasattr(sh_poly, "geoms") else [sh_poly])
        if g.geom_type == "Polygon" and g.area > 0.005
    ]
    sols = []
    for g in parts:
        g = orient(g, sign=1.0)
        ext = list(g.exterior.coords)[:-1]
        if len(ext) < 3:
            continue
        with BuildPart() as bp:
            with BuildSketch(Plane.XY.offset(z0)):
                with BuildLine():
                    Polyline(ext, close=True)
                make_face()
                for hole in g.interiors:
                    hc = list(hole.coords)[:-1]
                    if len(hc) >= 3:
                        with BuildLine():
                            Polyline(hc, close=True)
                        make_face(mode=Mode.SUBTRACT)
            extrude(amount=h)
        sols.append(bp.part)
    if not sols:
        return None
    out = sols[0]
    for s in sols[1:]:
        out = out + s
    return out


def gear_poly(cx, cy, r_pitch, teeth, spoke_n=0, hub_r=0.50, bore_r=0.20, tooth_add=0.72, tooth_ded=1.05):
    m = (2.0 * r_pitch) / teeth
    r_out = r_pitch + tooth_add * m
    r_root = max(hub_r + 0.12, r_pitch - tooth_ded * m)
    pts = []
    for i in range(teeth):
        a0 = (i / teeth) * math.tau
        da = math.tau / teeth
        pts += [
            (cx + r_root * math.cos(a0), cy + r_root * math.sin(a0)),
            (cx + r_out * math.cos(a0 + da * 0.22), cy + r_out * math.sin(a0 + da * 0.22)),
            (cx + r_out * math.cos(a0 + da * 0.44), cy + r_out * math.sin(a0 + da * 0.44)),
            (cx + r_root * math.cos(a0 + da * 0.66), cy + r_root * math.sin(a0 + da * 0.66)),
        ]
    p = ShPolygon(pts).buffer(0)
    if spoke_n > 0 and r_root - hub_r > 0.58:
        ri, rr = hub_r + 0.20, r_root - 0.28
        if rr > ri + 0.20:
            hs = []
            for s in range(spoke_n):
                s0 = (s / spoke_n) * math.tau + 0.22
                s1 = ((s + 1) / spoke_n) * math.tau - 0.22
                a = [(cx + ri * math.cos(s0 + (s1 - s0) * t / 9), cy + ri * math.sin(s0 + (s1 - s0) * t / 9)) for t in range(10)]
                a += [(cx + rr * math.cos(s1 - (s1 - s0) * t / 9), cy + rr * math.sin(s1 - (s1 - s0) * t / 9)) for t in range(10)]
                hs.append(ShPolygon(a).buffer(0))
            p = p.difference(unary_union(hs))
    if bore_r > 0.0:
        p = p.difference(Point(cx, cy).buffer(bore_r, resolution=20))
    return p.buffer(0)


def smooth_dome_sector(r_out, r_hub, shoulder_y, a_span_deg=180.0, n_arc=72, neck_dip=0.25):
    """Smooth half-moon rotor crescent with hub dome (inlined cleanly, zero external imports)."""
    def _arc(r, a0_deg, a1_deg, n=48):
        return [
            (r * math.cos(math.radians(a0_deg + (a1_deg - a0_deg) * i / n)),
             r * math.sin(math.radians(a0_deg + (a1_deg - a0_deg) * i / n)))
            for i in range(n + 1)
        ]

    disk = Point(0.0, 0.0).buffer(r_out, resolution=96)
    x_ext = r_out + 2.0
    tx = math.sqrt(max(0.1, r_hub * r_hub - shoulder_y * shoulder_y)) if r_hub > abs(shoulder_y) else r_hub
    top_pts = [(-x_ext, -x_ext), (-x_ext, shoulder_y)]
    if neck_dip > 0.0:
        top_pts += [(-tx - 2.2, shoulder_y), (-tx - 0.9, shoulder_y - neck_dip * 0.55), (-tx - 0.15, shoulder_y - neck_dip * 0.3)]
    else:
        top_pts.append((-tx, shoulder_y))
    a_left = math.degrees(math.atan2(shoulder_y - neck_dip * 0.2, -tx))
    a_right = math.degrees(math.atan2(shoulder_y - neck_dip * 0.2, tx))
    if a_left < 0:
        a_left += 360.0
    if a_right < 0:
        a_right += 360.0
    top_pts.extend(_arc(r_hub, a_left, a_right, 40))
    if neck_dip > 0.0:
        top_pts += [(tx + 0.15, shoulder_y - neck_dip * 0.3), (tx + 0.9, shoulder_y - neck_dip * 0.55), (tx + 2.2, shoulder_y)]
    top_pts += [(x_ext, shoulder_y), (x_ext, -x_ext)]
    clip = ShPolygon(top_pts).buffer(0)
    return disk.intersection(clip).union(Point(0.0, 0.0).buffer(r_hub, resolution=48)).buffer(0)


def rotate_geom(g, deg):
    from shapely import affinity
    return affinity.rotate(g, deg, origin=(0.0, 0.0))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    args = parser.parse_args()
    out_dir = args.out_dir
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)

    manifest = []
    geom_records = []  # for fast Shapely pre-check

    def save_part(name, shape_obj, material, uv_mode="planar", poly=None, z0=None, z1=None):
        assert shape_obj is not None, f"Empty solid for {name}"
        stl = os.path.join(out_dir, f"{name}.stl")
        export_stl(shape_obj, stl, tolerance=0.014, angular_tolerance=0.12)
        manifest.append({"name": name, "stl": stl, "material": material, "uv_mode": uv_mode})
        if poly is not None and z0 is not None and z1 is not None:
            geom_records.append((name, poly, z0, z1))

    def save_poly(name, poly, z0, h, material, uv_mode="planar"):
        save_part(name, poly_to_solid(poly, z0, h), material, uv_mode, poly=poly, z0=z0, z1=z0 + h)

    def make_screw(name, x, y, z_seat, head_r=0.72, h_shank=0.90, head_h=0.28, mat="polished_steel",
                   cb_z=None, slot_deg=35, dial_side=False):
        if dial_side:
            # Head faces -Z (toward dial), shank extends +Z into mainplate
            with BuildPart() as bp:
                with Locations([(x, y, z_seat)]):
                    Cylinder(radius=head_r * 0.44, height=h_shank, align=(Align.CENTER, Align.CENTER, Align.MIN))
                with Locations([(x, y, z_seat - head_h)]):
                    Cylinder(radius=head_r, height=head_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
            save_part(name, bp.part, mat, "radial")
            rd = math.radians(slot_deg)
            sl = LineString([
                (x - head_r * 0.90 * math.cos(rd), y - head_r * 0.90 * math.sin(rd)),
                (x + head_r * 0.90 * math.cos(rd), y + head_r * 0.90 * math.sin(rd)),
            ]).buffer(max(0.06, head_r * 0.14), cap_style=2)
            save_part(f"{name}_Slot_Dark", poly_to_solid(sl, z_seat - head_h - 0.015, 0.045), "dark_slot")
        else:
            # Head faces +Z (toward caseback), shank extends -Z into plate
            with BuildPart() as bp:
                with Locations([(x, y, z_seat - h_shank + 0.10)]):
                    Cylinder(radius=head_r * 0.44, height=h_shank, align=(Align.CENTER, Align.CENTER, Align.MIN))
                with Locations([(x, y, z_seat)]):
                    Cylinder(radius=head_r, height=head_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
            save_part(name, bp.part, mat, "radial")
            rd = math.radians(slot_deg)
            # Slot dark inlay rises +0.004 mm above metal head top (zero Z-fighting in Workbench/WebGL!)
            # Rotor_Center_Screw_925 head_h = Z_MOV_TOP - Z_ROT_SCREW_SEAT - 0.004 so final top = 5.670 exact!
            sl = LineString([
                (x - head_r * 0.90 * math.cos(rd), y - head_r * 0.90 * math.sin(rd)),
                (x + head_r * 0.90 * math.cos(rd), y + head_r * 0.90 * math.sin(rd)),
            ]).buffer(max(0.06, head_r * 0.14), cap_style=2)
            save_part(f"{name}_Slot_Dark", poly_to_solid(sl, z_seat + head_h - 0.026, 0.030), "dark_slot")
            if cb_z is not None:
                cb_ring = Point(x, y).buffer(head_r + 0.16, resolution=24).difference(
                    Point(x, y).buffer(head_r - 0.02, resolution=24)
                )
                save_part(f"{name}_Counterbore", poly_to_solid(cb_ring, cb_z, 0.09), "dark_race")

    def make_jewel(name, x, y, z0, ro=0.56, rh=0.18, h=0.22):
        save_part(name, poly_to_solid(Point(x, y).buffer(ro, resolution=28).difference(Point(x, y).buffer(rh, resolution=20)), z0, h), "ruby_jewel")
        save_part(f"{name}_Chaton_Gold", poly_to_solid(Point(x, y).buffer(ro + 0.18, resolution=28).difference(Point(x, y).buffer(ro - 0.02, resolution=24)), z0 - 0.02, h * 0.72), "warm_brass")

    def post(name, x, y, z0, z1, r=0.22, mat="polished_steel"):
        with BuildPart() as bp:
            with Locations([(x, y, z0)]):
                Cylinder(radius=r, height=max(0.12, z1 - z0), align=(Align.CENTER, Align.CENTER, Align.MIN))
        save_part(name, bp.part, mat)

    def make_bridge_with_feet(name, deck_poly, deck_z0, deck_z1, foot_points_r, material, uv_mode="planar"):
        """Create a real bridge/cock deck seated via authentic vertical feet/pillars onto Z_MP_TOP (2.070 mm)."""
        sol = poly_to_solid(deck_poly, deck_z0, deck_z1 - deck_z0)
        for fx, fy, fr in foot_points_r:
            with BuildPart() as fp:
                with Locations([(fx, fy, Z_MP_TOP)]):
                    Cylinder(radius=fr, height=max(0.10, deck_z0 - Z_MP_TOP + 0.04), align=(Align.CENTER, Align.CENTER, Align.MIN))
            sol = sol + fp.part
        save_part(name, sol, material, uv_mode, poly=deck_poly, z0=deck_z0, z1=deck_z1)

    # =========================================================================
    # 1. MAINPLATE CHASSIS Ø26.000 mm EXACT, [0.000, 2.070] mm (8215C020 p.1)
    # =========================================================================
    mp_web = CLIP_MP.difference(ShBox(-13.5, -1.65, -7.10, 1.65))
    # Punch real through-holes: barrel well, balance well, train pivots, dial feet, clamp screws, pins, stem removal
    holes = [
        (0.0, 0.0, 0.90),
        (P_BARREL[0], P_BARREL[1], 5.18),          # Barrel well (barrel drum recessed cleanly!)
        (P_BALANCE[0], P_BALANCE[1], 1.48),        # Lower balance Parashock well
        (P_THIRD[0], P_THIRD[1], 0.42),
        (P_FOURTH[0], P_FOURTH[1], 0.42),
        (P_ESCAPE[0], P_ESCAPE[1], 0.42),
        (P_PALLET[0], P_PALLET[1], 0.36),
        (P_SWEEP_SEC[0], P_SWEEP_SEC[1], 0.36),
        (P_RED1[0], P_RED1[1], 0.42),
        (P_DH1[0], P_DH1[1], 0.42),
        (P_DH2[0], P_DH2[1], 0.42),
        (P_CS1[0], P_CS1[1], 0.65),
        (P_CS2[0], P_CS2[1], 0.65),
        (P_STEM_REM[0], P_STEM_REM[1], 0.45),      # Official "Hole for stem removal" (8215C020 p.1)
    ]
    for hx, hy, hr in holes:
        mp_web = mp_web.difference(Point(hx, hy).buffer(hr, resolution=24))
    save_poly("Mainplate_Miyota8215", mp_web, Z_MP_WEB_BOT, Z_MP_WEB_TOP - Z_MP_WEB_BOT, "perlage_nickel")

    # Outer Ø26.000 mm flange wall framing the dial-side recess [0.000, 0.920] + stepped lip up to 2.070
    # Subtract stem channel at 3H (-X) and DS1/DS2 dial-fix screw slots!
    flange_2d = CLIP_MP.difference(Point(0.0, 0.0).buffer(11.95, resolution=96))
    flange_2d = flange_2d.difference(ShBox(-13.5, -1.65, -11.40, 1.65))
    flange_2d = flange_2d.difference(Point(*P_DS1).buffer(0.65, resolution=16))
    flange_2d = flange_2d.difference(Point(*P_DS2).buffer(0.65, resolution=16))
    save_poly("Mainplate_Outer_Flange", flange_2d, Z_DIAL_SEAT, Z_MP_TOP - Z_DIAL_SEAT, "brushed_steel")

    # Locating pins P17 & P18 (8215C020 p.1; capped flush at Z_MP_TOP = 2.070 mm)
    post("Mainplate_Locating_Pin_P17", P_P17[0], P_P17[1], Z_DIAL_SEAT + 0.05, Z_MP_TOP, 0.24)
    post("Mainplate_Locating_Pin_P18", P_P18[0], P_P18[1], Z_DIAL_SEAT + 0.05, Z_MP_TOP, 0.24)

    # Dial fix side-locking screws 929-610 (x2) at official DS1 & DS2 positions!
    make_screw("Screw_929_610_Dial_1", P_DS1[0], P_DS1[1], Z_MP_STEP1 + 0.55, head_r=0.58, h_shank=0.90, head_h=0.22, slot_deg=15)
    make_screw("Screw_929_610_Dial_2", P_DS2[0], P_DS2[1], Z_MP_STEP1 + 0.55, head_r=0.58, h_shank=0.90, head_h=0.22, slot_deg=50)

    # Mainplate pressed-in ruby jewels (chatons bonded flush into Mainplate web!)
    make_jewel("Mainplate_Jewel_Center", 0.0, 0.0, Z_MP_TOP - 0.18, 0.66, 0.22, 0.22)
    make_jewel("Mainplate_Jewel_Balance", P_BALANCE[0], P_BALANCE[1], Z_MP_WEB_BOT + 0.04, 0.86, 0.24, 0.24)
    make_jewel("Mainplate_Jewel_Escape", P_ESCAPE[0], P_ESCAPE[1], Z_MP_TOP - 0.18, 0.48, 0.15, 0.20)
    make_jewel("Mainplate_Jewel_Pallet", P_PALLET[0], P_PALLET[1], Z_MP_TOP - 0.18, 0.44, 0.14, 0.20)
    make_jewel("Mainplate_Jewel_Third", P_THIRD[0], P_THIRD[1], Z_MP_TOP - 0.18, 0.44, 0.14, 0.20)
    make_jewel("Mainplate_Jewel_Fourth", P_FOURTH[0], P_FOURTH[1], Z_MP_TOP - 0.18, 0.44, 0.14, 0.20)

    # =========================================================================
    # 2. SETTING STEM 065-212 (2120S001 p.3, ST centerline = 2.520 mm!) + CROWN
    # =========================================================================
    with BuildPart() as bs:
        # Hub Ø1.20 mm inside stem channel + thread S0.9 (Ø0.90) extending outward
        with Locations([(-15.90, 0.0, Z_STEM)]):
            Cylinder(radius=0.45, height=4.40, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations([(-11.50, 0.0, Z_STEM)]):
            Cylinder(radius=0.60, height=2.20, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations([(-9.30, 0.0, Z_STEM)]):
            Cylinder(radius=0.35, height=2.90, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
    save_part("Winding_Stem_065", bs.part, "polished_steel")

    # Reference fluted winding crown (case-dependent; coaxial at Z_STEM = 2.520)
    with BuildPart() as bc:
        with Locations([(-17.40, 0.0, Z_STEM)]):
            Cylinder(radius=2.12, height=1.75, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
            for fi in range(20):
                a = (fi / 20.0) * math.tau
                with Locations([(-17.40, 2.10 * math.cos(a), Z_STEM + 2.10 * math.sin(a))]):
                    Cylinder(radius=0.17, height=1.60, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    save_part("Winding_Crown_065", bc.part, "brushed_steel", "radial")

    # Sliding pinion / clutch wheel (064-450) & winding pinion (placed cleanly clear of barrel!)
    with BuildPart() as bsl:
        with Locations([(-9.25, 0.0, Z_STEM)]):
            Cylinder(radius=0.95, height=0.95, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
    save_part("Sliding_Pinion_064", bsl.part, "polished_steel")
    with BuildPart() as bwp:
        with Locations([(-7.80, 0.0, Z_STEM)]):
            Cylinder(radius=0.98, height=0.92, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
    save_part("Winding_Pinion_063", bwp.part, "warm_brass")

    # =========================================================================
    # 3. BARREL COMPLETE 001-870 (non-overlapping floor / drum / coil / lid!)
    # =========================================================================
    bar_drum_poly = gear_poly(P_BARREL[0], P_BARREL[1], R_BAR_P, 68, 0, 4.22, bore_r=3.98)
    save_poly("Mainspring_Barrel_001", bar_drum_poly, Z_BAR_DRUM_0, Z_BAR_DRUM_1 - Z_BAR_DRUM_0, "warm_brass")
    bar_floor_poly = Point(*P_BARREL).buffer(4.32, resolution=48).difference(Point(*P_BARREL).buffer(0.68, resolution=24))
    save_poly("Barrel_Floor", bar_floor_poly, Z_BAR_FLOOR_0, Z_BAR_FLOOR_1 - Z_BAR_FLOOR_0, "warm_brass")
    bar_lid_poly = Point(*P_BARREL).buffer(4.32, resolution=48).difference(Point(*P_BARREL).buffer(0.68, resolution=24))
    save_poly("Barrel_Lid", bar_lid_poly, Z_BAR_LID_0, Z_BAR_LID_1 - Z_BAR_LID_0, "sunburst_steel")
    post("Barrel_Arbor", P_BARREL[0], P_BARREL[1], Z_BAR_FLOOR_0 - 0.08, Z_RAT_1 + 0.02, 0.62)
    cpts = [
        (P_BARREL[0] + (1.02 + k / 260 * 2.65) * math.cos(k / 260 * 8 * math.tau),
         P_BARREL[1] + (1.02 + k / 260 * 2.65) * math.sin(k / 260 * 8 * math.tau))
        for k in range(260)
    ]
    save_part("Mainspring_Coil", poly_to_solid(LineString(cpts).buffer(0.085), Z_BAR_DRUM_0 + 0.06, Z_BAR_DRUM_1 - Z_BAR_DRUM_0 - 0.14), "blued_steel")

    # =========================================================================
    # 4. GOING TRAIN + INDIRECT SWEEP SECOND PINION 025-670 & FRICTION SPRING
    # =========================================================================
    save_poly("Center_Wheel_012", gear_poly(0, 0, R_C_P, 52, 4, 0.72), Z_CTR, H_DISC, "warm_gold")
    post("Center_Wheel_Pinion", 0.0, 0.0, Z_MP_WEB_BOT, Z_CC_DECK_1 - 0.06, 0.34)
    save_poly("Third_Wheel_017", gear_poly(*P_THIRD, R_3_P, 44, 5, 0.54), Z_3RD, H_DISC, "warm_gold")
    post("Third_Wheel_Pinion", P_THIRD[0], P_THIRD[1], Z_MP_TOP - 0.10, Z_BR_DECK_1 - 0.08, 0.23)
    save_poly("Fourth_Wheel_023", gear_poly(*P_FOURTH, 2.02, 40, 4, 0.52), Z_4TH, H_DISC, "warm_gold")
    post("Fourth_Wheel_Pinion", P_FOURTH[0], P_FOURTH[1], Z_MP_TOP - 0.10, Z_BR_DECK_1 - 0.08, 0.22)
    save_poly("Escape_Wheel_032", gear_poly(*P_ESCAPE, R_E_P, 15, 3, 0.40), Z_ESC, H_DISC, "warm_brass")
    post("Escape_Pinion", P_ESCAPE[0], P_ESCAPE[1], Z_MP_TOP - 0.10, Z_BR_DECK_1 - 0.08, 0.17)

    # Signature Miyota 8215 indirect-drive sweep second pinion 025-670 + friction spring 903-690!
    save_poly("Sweep_Second_Pinion_025_670", gear_poly(*P_SWEEP_SEC, 0.92, 24, 0, 0.28, bore_r=0.10), Z_SWP, 0.13, "polished_steel")
    post("Sweep_Second_Post_025_670", 0.0, 0.0, Z_SEC_PIPE_TIP, Z_SWP + 0.14, R_SEC_PIPE, "polished_steel")
    fric_pts = [(0.15, 1.35), (0.85, 1.15), (1.15, 0.90)]
    save_poly("Friction_Spring_903_690", LineString(fric_pts).buffer(0.11), Z_SWP + 0.14, 0.06, "blued_steel")

    # Pallet fork & ruby pallet stones (035-560)
    pf_a = math.atan2(P_BALANCE[1] - P_ESCAPE[1], P_BALANCE[0] - P_ESCAPE[0])
    pl = LineString([
        (P_PALLET[0] - 0.82 * math.cos(pf_a), P_PALLET[1] - 0.82 * math.sin(pf_a)),
        (P_PALLET[0] + 1.25 * math.cos(pf_a), P_PALLET[1] + 1.25 * math.sin(pf_a)),
    ]).buffer(0.17)
    ph = LineString([
        (P_PALLET[0] - 0.56 * math.sin(pf_a), P_PALLET[1] + 0.56 * math.cos(pf_a)),
        (P_PALLET[0] + 0.56 * math.sin(pf_a), P_PALLET[1] - 0.56 * math.cos(pf_a)),
    ]).buffer(0.14)
    save_poly("Pallet_Fork_035", unary_union([pl, ph]), Z_ESC, 0.16, "polished_steel")
    save_poly("Pallet_Entry_Stone", Point(P_PALLET[0] - 0.50 * math.sin(pf_a) - 0.19 * math.cos(pf_a), P_PALLET[1] + 0.50 * math.cos(pf_a) - 0.19 * math.sin(pf_a)).buffer(0.17), Z_ESC - 0.01, 0.18, "ruby_jewel")
    save_poly("Pallet_Exit_Stone", Point(P_PALLET[0] + 0.50 * math.sin(pf_a) - 0.19 * math.cos(pf_a), P_PALLET[1] - 0.50 * math.cos(pf_a) - 0.19 * math.sin(pf_a)).buffer(0.17), Z_ESC - 0.01, 0.18, "ruby_jewel")

    # =========================================================================
    # 5. BRIDGES & COCKS (ALL seated flush at Z_MP_TOP = 2.070 mm!)
    # =========================================================================
    # 5a. Combined Barrel & Train Wheel Bridge 701-263 (deck = [3.060, 3.520] exact!)
    br_pts = [
        (-7.4, 8.6), (-2.4, 11.7), (4.2, 11.3), (7.8, 9.5), (10.5, 6.5), (11.5, 3.8),
        (11.0, 0.5), (6.4, -0.4), (2.2, -1.8), (0.6, -6.2), (-1.4, -11.4), (-4.7, -10.6),
        (-6.4, -5.6), (-6.8, 1.0), (-7.7, 5.2),
    ]
    br_poly = ShPolygon(br_pts).buffer(0.42).intersection(CLIP_IN)
    # Subtract generous balance cutout (clear of Ø9.40 mm balance rim!) & reduction wheel cutout @ 1:30
    br_poly = br_poly.difference(Point(*P_BALANCE).buffer(R_BAL_OUT + 0.45, resolution=56))
    br_poly = br_poly.difference(Point(*P_RED1).buffer(2.38, resolution=40))
    # Subtract stem/clutch channel pocket on -X side
    br_poly = br_poly.difference(ShBox(-13.0, -1.65, -7.10, 1.65))
    # Subtract holes for arbors, pivots & 3x 924-460 screws
    s_br_1 = (8.85, 4.25)
    s_br_2 = (-2.65, -10.10)
    s_br_3 = (-6.05, 7.65)
    for hx, hy, hr in [
        (0, 0, 0.90),
        (P_BARREL[0], P_BARREL[1], 0.80),
        (P_THIRD[0], P_THIRD[1], 0.46),
        (P_FOURTH[0], P_FOURTH[1], 0.46),
        (s_br_1[0], s_br_1[1], 0.44),
        (s_br_2[0], s_br_2[1], 0.44),
        (s_br_3[0], s_br_3[1], 0.44),
    ]:
        br_poly = br_poly.difference(Point(hx, hy).buffer(hr, resolution=24))
    # Authentic seating legs under screw bosses reaching Z_MP_TOP = 2.070 EXACT!
    make_bridge_with_feet(
        "Barrel_Bridge_701_263",
        br_poly,
        Z_BR_DECK_0,
        Z_BR_DECK_1,
        [(s_br_1[0], s_br_1[1], 1.15), (s_br_2[0], s_br_2[1], 1.15), (s_br_3[0], s_br_3[1], 1.15)],
        "brushed_steel_alt",
    )
    make_jewel("Jewel_Train_Third", P_THIRD[0], P_THIRD[1], Z_BR_DECK_1 - 0.14, 0.54, 0.17, 0.20)
    make_jewel("Jewel_Train_Fourth", P_FOURTH[0], P_FOURTH[1], Z_BR_DECK_1 - 0.14, 0.52, 0.17, 0.20)
    make_jewel("Jewel_Bridge_Lower", -1.55, -7.25, Z_BR_DECK_1 - 0.14, 0.54, 0.17, 0.20)

    # 5b. Center Wheel Cock 711-074 (separate official part in m8215_parts.pdf!) + 2x 923-600
    s_cc_1 = (-1.65, 1.15)
    s_cc_2 = (1.65, -1.15)
    cc_poly = LineString([s_cc_1, (0.0, 0.0), s_cc_2]).buffer(0.80)
    cc_poly = cc_poly.difference(Point(0.0, 0.0).buffer(0.42, resolution=24))
    cc_poly = cc_poly.difference(Point(*s_cc_1).buffer(0.30, resolution=18))
    cc_poly = cc_poly.difference(Point(*s_cc_2).buffer(0.30, resolution=18))
    # Clear of Ratchet Wheel outer radius!
    make_bridge_with_feet(
        "Center_Wheel_Cock_711_074",
        cc_poly,
        Z_BR_DECK_1 + 0.02,
        Z_BR_DECK_1 + 0.26,
        [(s_cc_1[0], s_cc_1[1], 0.54), (s_cc_2[0], s_cc_2[1], 0.54)],
        "brushed_steel",
    )

    # 5c. Pallet Cock / Bridge 708-095 — strictly below Balance Wheel [3.16, 3.48] & clear of Barrel Bridge!
    s_pal = (1.35, -2.55)
    pb_poly = LineString([P_PALLET, (2.25, -2.25), s_pal]).buffer(0.60)
    pb_poly = pb_poly.difference(Point(*P_PALLET).buffer(0.32, resolution=20))
    pb_poly = pb_poly.difference(Point(*s_pal).buffer(0.30, resolution=18))
    pb_clean = pb_poly.difference(br_poly.buffer(0.10))
    if not pb_clean.is_empty and pb_clean.area >= 1.2:
        pb_poly = pb_clean
    make_bridge_with_feet(
        "Pallet_Bridge_708_095",
        pb_poly,
        Z_PB_DECK_0,
        Z_PB_DECK_1,
        [(s_pal[0], s_pal[1], 0.52)],
        "brushed_steel",
    )
    make_jewel("Jewel_Pallet_Top", P_PALLET[0], P_PALLET[1], Z_PB_DECK_1 - 0.12, 0.42, 0.14, 0.18)

    # =========================================================================
    # 6. BALANCE COMPLETE 039-102 (Ø9.400 @ +3.461, -5.912) & BALANCE COCK 710-159
    # =========================================================================
    bal_r = Point(*P_BALANCE).buffer(R_BAL_OUT, resolution=72).difference(Point(*P_BALANCE).buffer(R_BAL_OUT - 0.68, resolution=64))
    bal_b = LineString([(P_BALANCE[0] - (R_BAL_OUT - 0.25), P_BALANCE[1]), (P_BALANCE[0] + (R_BAL_OUT - 0.25), P_BALANCE[1])]).buffer(0.28)
    save_poly("Balance_Wheel_039", unary_union([bal_r, bal_b]), Z_BAL_0, Z_BAL_1 - Z_BAL_0, "warm_gold")
    hs = [
        (P_BALANCE[0] + (0.62 + k / 180 * 2.70) * math.cos(k / 180 * 6.5 * math.tau),
         P_BALANCE[1] + (0.62 + k / 180 * 2.70) * math.sin(k / 180 * 6.5 * math.tau))
        for k in range(180)
    ]
    save_part("Hairspring_039", poly_to_solid(LineString(hs).buffer(0.052), Z_HS_0, Z_HS_1 - Z_HS_0), "polished_steel", poly=Point(*P_BALANCE).buffer(3.38), z0=Z_HS_0, z1=Z_HS_1)

    s_bal = (8.95, -2.50)
    bc_pts = [(2.15, -4.55), (4.60, -4.35), (7.30, -1.15), (11.35, -0.45), (11.20, -4.85), (8.25, -7.25), (4.20, -7.75), (2.05, -6.95)]
    bc_poly = ShPolygon(bc_pts).buffer(0.36).intersection(CLIP_IN)
    bc_poly = bc_poly.difference(Point(*P_BALANCE).buffer(1.48, resolution=36))
    bc_poly = bc_poly.difference(Point(*s_bal).buffer(0.45, resolution=20))
    make_bridge_with_feet(
        "Balance_Cock_710_159",
        bc_poly,
        Z_BC_DECK_0,
        Z_BC_DECK_1,
        [(s_bal[0], s_bal[1], 1.15)],
        "brushed_steel_cock",
    )
    stud_arm = LineString([(P_BALANCE[0] - 1.54, P_BALANCE[1] + 0.48), (P_BALANCE[0] - 3.35, P_BALANCE[1] + 1.12)]).buffer(0.32).difference(Point(*P_BALANCE).buffer(1.48, resolution=36))
    save_poly("Balance_Stud_Holder", stud_arm, Z_BC_DECK_1 + 0.01, 0.16, "dark_race")
    save_poly("Balance_Stud_Pin_1", Point(P_BALANCE[0] - 2.68, P_BALANCE[1] + 0.89).buffer(0.14), Z_BC_DECK_1 + 0.17, 0.08, "warm_gold")
    save_poly("Balance_Stud_Pin_2", Point(P_BALANCE[0] - 3.12, P_BALANCE[1] + 1.05).buffer(0.14), Z_BC_DECK_1 + 0.17, 0.08, "warm_gold")
    # Official stud clamp screw 920-010!
    make_screw("Screw_920_010_Stud", P_BALANCE[0] - 2.25, P_BALANCE[1] + 0.74, Z_BC_DECK_1 + 0.17, head_r=0.34, h_shank=0.28, head_h=0.14, slot_deg=20)
    reg_arm = LineString([(P_BALANCE[0] - 0.15, P_BALANCE[1] - 1.56), (P_BALANCE[0] + 0.75, P_BALANCE[1] - 3.25)]).buffer(0.22)
    save_poly("Balance_Regulator_Arm", reg_arm, Z_BC_DECK_1 + 0.01, 0.14, "polished_steel")
    # Parashock non-hinged circular wire spring 098-090 + housing + mounted cap/hole jewel 094-010
    save_poly("Parashock_Housing_Dark", Point(*P_BALANCE).buffer(1.47, resolution=36).difference(Point(*P_BALANCE).buffer(1.18, resolution=32)), Z_BC_DECK_1 - 0.02, 0.18, "dark_race")
    make_jewel("Jewel_Incabloc_Top", P_BALANCE[0], P_BALANCE[1], Z_BC_DECK_0 + 0.16, 0.88, 0.26, 0.32)
    ps_ring = Point(*P_BALANCE).buffer(1.24, resolution=36).difference(Point(*P_BALANCE).buffer(0.92, resolution=32))
    ps_tab1 = LineString([(P_BALANCE[0], P_BALANCE[1] + 1.08), (P_BALANCE[0], P_BALANCE[1] + 1.62)]).buffer(0.14)
    ps_tab2 = LineString([(P_BALANCE[0] - 0.82, P_BALANCE[1] - 0.82), (P_BALANCE[0] - 1.26, P_BALANCE[1] - 1.26)]).buffer(0.14)
    save_poly("Parashock_Wire_Spring", unary_union([ps_ring, ps_tab1, ps_tab2]), Z_BC_DECK_1 + 0.17, 0.09, "polished_steel")

    # =========================================================================
    # 7. WINDING GEAR & AUTOMATIC TRAIN (zero overlap, RH crown screw!)
    # =========================================================================
    save_poly("Ratchet_Wheel_059", gear_poly(*P_BARREL, R_RATCHET_P, 50, 0, 0.82), Z_RAT_0, Z_RAT_1 - Z_RAT_0, "sunburst_steel")
    save_poly("Crown_Wheel_058", gear_poly(*P_CROWN, R_CROWN_P, 30, 0, 0.58), Z_CRN_0, Z_CRN_1 - Z_CRN_0, "sunburst_steel")
    # Click pawl 060-390 & click spring 903-700 positioned cleanly clockwise of Screw_924_460_Train_Top!
    clk_x, clk_y = -4.25, 10.10
    click_pts = [(-4.85, 10.20), (-3.65, 10.45), (-2.95, 9.45), (-3.50, 8.95), (-4.20, 9.65)]
    save_poly("Click_Pawl_060", ShPolygon(click_pts).buffer(0.12), Z_RAT_0, 0.22, "polished_steel")
    cs_pts = [(-2.35, 10.50), (-1.10, 10.65), (0.35, 10.40)]
    save_poly("Click_Spring_903_700", LineString(cs_pts).buffer(0.10).union(Point(-2.35, 10.50).buffer(0.26)), Z_RAT_0 + 0.02, 0.12, "blued_steel")

    # Reduction wheel 088-120 (visible in 1:30 bridge cutout!) & Pawl winding wheel 141-190
    save_poly("Reduction_Wheel_088", gear_poly(*P_RED1, 2.22, 38, 0, 0.56), Z_RED_0, Z_RED_1 - Z_RED_0, "sunburst_steel_dark")
    post("Reduction_Wheel_Arbor_088", P_RED1[0], P_RED1[1], Z_MP_TOP - 0.05, Z_RED_1 + 0.08, 0.42)
    save_poly("Reduction_Wheel_Hub_Ring", Point(*P_RED1).buffer(0.74).difference(Point(*P_RED1).buffer(0.40)), Z_RED_1, 0.08, "dark_race")
    save_poly("Pawl_Winding_Wheel_141", gear_poly(*P_PAWL, 1.82, 30, 0, 0.46), Z_PAWL_0, Z_PAWL_1 - Z_PAWL_0, "sunburst_steel")
    post("Pawl_Winding_Arbor_141", P_PAWL[0], P_PAWL[1], Z_MP_TOP - 0.05, Z_PAWL_1 + 0.08, 0.38)

    # =========================================================================
    # 8. OSCILLATING WEIGHT / ROTOR 119-A76 (Ø25.600 max, rim 0.550, top 5.670!)
    # =========================================================================
    # Oriented onto -X / +Y hemisphere matching grid_8215.png (72°..252°)
    r_raw = smooth_dome_sector(R_STEP, 3.55, shoulder_y=0.05, a_span_deg=180.0, n_arc=72, neck_dip=0.22)
    r_rot = rotate_geom(r_raw, -108.0)  # swings heavy mass from -Y to -X/+Y!
    bore = Point(0.0, 0.0).buffer(2.35, resolution=48)
    step_disk = Point(0.0, 0.0).buffer(R_ROTOR_STEP, resolution=96)
    rotor_body_2d = r_rot.intersection(step_disk).difference(bore).buffer(0)
    rotor_rim_2d = r_rot.difference(step_disk).buffer(0)
    save_poly("Oscillating_Weight_Body", rotor_body_2d, Z_ROT_BODY_0, Z_ROT_BODY_1 - Z_ROT_BODY_0, "brushed_steel_rotor", "dial_uv")
    save_poly("Oscillating_Weight_Rim", rotor_rim_2d, Z_ROT_RIM_0, Z_ROT_RIM_1 - Z_ROT_RIM_0, "sunburst_steel_dark", "dial_uv")
    save_poly("Rotor_Bearing_Hub", Point(0.0, 0.0).buffer(2.28, resolution=48).difference(Point(0.0, 0.0).buffer(1.10, resolution=36)), Z_ROT_HUB_0, Z_ROT_HUB_1 - Z_ROT_HUB_0, "sunburst_steel", "radial")
    # Solid central bearing post seating the rotor hub onto the center wheel cock / bridge!
    save_poly("Rotor_Bearing_Post", Point(0.0, 0.0).buffer(1.08, resolution=36).difference(Point(0.0, 0.0).buffer(0.56, resolution=24)), Z_BR_DECK_1 + 0.26, Z_ROT_SCREW_SEAT - (Z_BR_DECK_1 + 0.26), "sunburst_steel", "radial")

    # =========================================================================
    # 9. MOVEMENT-SIDE SCREWS (official m8215_parts.pdf codes! ZERO floating CBs!)
    # =========================================================================
    # 3x Barrel & train bridge screws 924-460
    make_screw("Screw_924_460_Train_Right", s_br_1[0], s_br_1[1], Z_BR_DECK_1 - 0.06, 0.84, 1.15, 0.30, "polished_steel", Z_BR_DECK_1 - 0.08, 125)
    make_screw("Screw_924_460_Train_Bot", s_br_2[0], s_br_2[1], Z_BR_DECK_1 - 0.06, 0.84, 1.15, 0.30, "polished_steel", Z_BR_DECK_1 - 0.08, 85)
    make_screw("Screw_924_460_Train_Top", s_br_3[0], s_br_3[1], Z_BR_DECK_1 - 0.06, 0.84, 1.15, 0.30, "polished_steel", Z_BR_DECK_1 - 0.08, 15)
    # 1x Balance bridge screw 924-460
    make_screw("Screw_924_460_Balance", s_bal[0], s_bal[1], Z_BC_DECK_1 - 0.06, 0.84, 1.15, 0.30, "polished_steel", Z_BC_DECK_1 - 0.08, 42)
    # 1x Click screw 924-460 (no floating counterbore!)
    make_screw("Screw_924_460_Click", clk_x, clk_y, Z_RAT_0 + 0.16, 0.66, 0.72, 0.24, "polished_steel", None, 145)
    # 2x Center wheel cock screws 923-600
    make_screw("Screw_923_600_Center_Cock_1", s_cc_1[0], s_cc_1[1], Z_BR_DECK_1 + 0.22, 0.56, 0.70, 0.22, "polished_steel", None, 35)
    make_screw("Screw_923_600_Center_Cock_2", s_cc_2[0], s_cc_2[1], Z_BR_DECK_1 + 0.22, 0.56, 0.70, 0.22, "polished_steel", None, 115)
    # 1x Pallet bridge screw 923-600
    make_screw("Screw_923_600_Pallet_1", s_pal[0], s_pal[1], Z_PB_DECK_1 - 0.05, 0.58, 0.80, 0.24, "polished_steel", Z_PB_DECK_1 - 0.07, 60)
    # 1x Click spring screw 923-600 (no floating counterbore!)
    make_screw("Screw_923_600_Click_Spring", -2.35, 10.50, Z_RAT_0 + 0.12, 0.42, 0.65, 0.18, "polished_steel", None, 40)
    # Unnumbered in m8215_parts.pdf: Ratchet wheel screw & Crown wheel screw (STANDARD RH THREAD!)
    make_screw("Ratchet_Wheel_Screw", P_BARREL[0], P_BARREL[1], Z_RAT_1 - 0.02, 1.05, 0.90, 0.26, "polished_steel", None, 110)
    make_screw("Screw_Crown_Wheel", P_CROWN[0], P_CROWN[1], Z_CRN_1 - 0.02, 0.82, 0.85, 0.24, "polished_steel", None, 35)
    # 1x Oscillating weight screw 925-490 (head top 5.666 + slot 0.004 = 5.670 mm EXACT! no floating counterbore!)
    make_screw("Rotor_Center_Screw_925", 0.0, 0.0, Z_ROT_SCREW_SEAT, 1.24, 1.00, Z_ROT_SCREW_H - 0.004, "polished_steel", None, 142)

    # =========================================================================
    # 10. DIAL-SIDE MECHANICS (recessed cleanly in [0.04, 0.90] INSIDE mainplate!)
    # =========================================================================
    # Keyless works: NO bogus Setting_Lever_Screw_6! Push-button stem release detent at P_STEM_REM!
    sl_pts = [(-11.20, -2.10), (-9.20, -1.45), (-7.85, -0.35)]
    save_poly("Keyless_Setting_Lever_067", LineString(sl_pts).buffer(0.42).union(Point(-11.15, -2.10).buffer(0.38)), 0.56, 0.14, "polished_steel")
    yoke_pts = [(-6.90, 2.50), (-8.50, 1.05), (-8.05, 0.35)]
    save_poly("Keyless_Yoke_071", LineString(yoke_pts).buffer(0.40), 0.56, 0.14, "polished_steel")
    sls_pts = [(-5.40, 3.60), (-6.80, 2.55), (-8.15, 1.60)]
    save_poly("Keyless_Setting_Lever_Spring_077", LineString(sls_pts).buffer(0.14), 0.72, 0.12, "blued_steel")
    make_screw("Screw_923_640_Yoke", -6.90, 2.50, 0.56, 0.42, 0.34, 0.10, "polished_steel", None, 70, dial_side=True)
    make_screw("Screw_923_640_Setting_Lever_Spring", -5.40, 3.60, 0.72, 0.42, 0.34, 0.10, "polished_steel", None, 25, dial_side=True)

    # Motion works & minute wheel guard 079-600 (+ 2x 923-630)
    save_poly("Dial_Minute_Wheel", gear_poly(-2.55, -2.05, 1.85, 32, 0, 0.50), 0.58, 0.16, "warm_brass")
    save_poly("Setting_Wheel_076", gear_poly(-5.80, -2.85, 1.25, 22, 0, 0.36), 0.58, 0.16, "polished_steel")
    save_poly("Intermediate_Wheel_087", gear_poly(-5.25, -0.10, 1.25, 20, 0, 0.36), 0.58, 0.16, "warm_brass")
    mwg_poly = ShPolygon([(-6.4, -3.4), (-1.2, -3.6), (-0.8, -0.6), (-6.2, 0.8)]).buffer(0.28).difference(Point(0, 0).buffer(1.45))
    save_poly("Minute_Wheel_Guard_079", mwg_poly, 0.46, 0.10, "brushed_steel")
    make_screw("Screw_923_630_Minute_Guard_1", -5.90, -2.90, 0.46, 0.38, 0.34, 0.10, "polished_steel", None, 15, dial_side=True)
    make_screw("Screw_923_630_Minute_Guard_2", -1.45, -3.15, 0.46, 0.38, 0.34, 0.10, "polished_steel", None, 110, dial_side=True)

    # Hour wheel 075-124 (with Ø1.520 pipe to Z=-1.530!) + dial washer
    save_poly("Dial_Hour_Wheel", gear_poly(0.0, 0.0, 2.45, 32, 0, 0.80, bore_r=0.56), 0.28, 0.16, "warm_brass")
    save_poly("Dial_Hour_Pipe", Point(0.0, 0.0).buffer(R_HOUR_PIPE, resolution=36).difference(Point(0.0, 0.0).buffer(R_MIN_PIPE + 0.04, resolution=32)), Z_HOUR_PIPE_TIP, 0.28 - Z_HOUR_PIPE_TIP, "warm_brass")
    save_poly("Dial_Washer_Shim", Point(0.0, 0.0).buffer(2.65, resolution=48).difference(Point(0.0, 0.0).buffer(1.22, resolution=32)), 0.19, 0.06, "warm_gold")

    # Calendar: Date dial 108-9500 (Ø23.000 exact!), driving wheel 103-650, intermediate date wheel 100-170, jumper 109-350
    dr_poly = Point(0.0, 0.0).buffer(R_DATE_OD, resolution=96).difference(Point(0.0, 0.0).buffer(7.90, resolution=84))
    save_poly("Date_Ring_1_31", dr_poly, 0.18, 0.20, "date_ring", "dial_uv")
    save_poly("Date_Driving_Wheel", gear_poly(0.0, 5.20, 2.15, 30, 0, 0.62), 0.20, 0.16, "warm_brass")
    make_screw("Screw_923_600_Date_Driving", 0.0, 5.20, 0.20, 0.44, 0.48, 0.12, "polished_steel", None, 40, dial_side=True)
    save_poly("Intermediate_Date_Wheel_100", gear_poly(3.65, 4.95, 1.45, 22, 0, 0.42), 0.20, 0.16, "warm_brass")
    dj_poly = LineString([(2.55, 7.65), (0.8, 7.80), (-1.15, 7.45)]).buffer(0.28).difference(Point(0.0, 5.20).buffer(2.30, resolution=32))
    save_poly("Date_Jumper_Lever", dj_poly, 0.20, 0.14, "polished_steel")
    save_poly("Date_Jumper_Spring", LineString([(3.75, 6.80), (2.75, 7.25), (1.75, 7.35)]).buffer(0.09), 0.20, 0.10, "blued_steel")

    # Date dial guard 176-150 (Date_Cover_Plate) + 4x official 923-630 micro-screws!
    dcp_poly = Point(0.0, 0.0).buffer(8.55, resolution=72).difference(Point(0.0, 0.0).buffer(3.25, resolution=48))
    save_poly("Date_Cover_Plate", dcp_poly, 0.06, 0.10, "brushed_steel")
    for idx, ang_deg in enumerate((42, 138, 222, 318), start=1):
        ar = math.radians(ang_deg)
        sx, sy = 6.95 * math.cos(ar), 6.95 * math.sin(ar)
        make_screw(f"Date_Cover_Screw_{idx}", sx, sy, 0.06, 0.36, 0.34, 0.055, "polished_steel", None, ang_deg + 20, dial_side=True)

    # Cannon pinion (Ø1.000 pipe reaching Z = -1.900 exact, clear inside Ø2.000 dial hole!)
    save_poly("Dial_Cannon_Pinion", Point(0.0, 0.0).buffer(R_MIN_PIPE, resolution=36).difference(Point(0.0, 0.0).buffer(R_SEC_PIPE + 0.04, resolution=24)), Z_MIN_PIPE_TIP, 1.15 - Z_MIN_PIPE_TIP, "polished_steel")

    # =========================================================================
    # 11. REFERENCE DIAL (821AD000 p.2 exact!) & HANDS (8215C020 p.1 heights!)
    # =========================================================================
    date_win = ShBox(-11.300, -0.950, -8.950, 0.950)  # Exact 821AD000 p.2: 8.950..11.300 x 1.900 at 3H!
    dial_p = Point(0.0, 0.0).buffer(R_DIAL, resolution=128).difference(Point(0.0, 0.0).buffer(R_DIAL_HOLE, resolution=48)).difference(date_win)
    save_poly("Watch_Dial_Face", dial_p, Z_DIAL_FRONT, Z_DIAL_SEAT - Z_DIAL_FRONT, "dial_face", "dial_uv")

    def hand_poly(L, wb, wt, deg, hub_ro, bore_r):
        a = math.radians(deg)
        c, s = math.cos(a), math.sin(a)
        blade = ShPolygon([
            (-1.05 * c + wb * s, -1.05 * s - wb * c),
            (L * c + wt * s, L * s - wt * c),
            ((L + 0.45) * c, (L + 0.45) * s),
            (L * c - wt * s, L * s + wt * c),
            (-1.05 * c - wb * s, -1.05 * s + wb * c),
        ]).buffer(0)
        return blade.union(Point(0.0, 0.0).buffer(hub_ro, resolution=28)).difference(Point(0.0, 0.0).buffer(bore_r, resolution=24))

    save_poly("Hands_Hour", hand_poly(7.1, 0.50, 0.14, 150, 0.92, R_HOUR_PIPE + 0.01), -1.490, 0.100, "polished_steel")
    save_poly("Hands_Minute", hand_poly(10.0, 0.38, 0.11, 32, 0.72, R_MIN_PIPE + 0.01), -1.860, 0.100, "polished_steel")
    save_poly("Hands_Seconds", hand_poly(10.8, 0.18, 0.06, -38, 0.36, R_SEC_PIPE + 0.01), -2.190, 0.080, "warm_brass")

    # =========================================================================
    # 12. FAST TRUE-2D/Z PRE-VALIDATION CHECK (real polygons, NOT coarse AABB!)
    # =========================================================================
    bad = 0
    for i in range(len(geom_records)):
        n1, p1, a0, a1 = geom_records[i]
        for j in range(i + 1, len(geom_records)):
            n2, p2, b0, b1 = geom_records[j]
            oz = min(a1, b1) - max(a0, b0)
            if oz <= 0.005:
                continue
            inter = p1.intersection(p2)
            if inter.area > 0.05:
                print(f"[WARN 3D OVERLAP] {n1} vs {n2}: area={inter.area:.3f} mm2, dz={oz:.3f} mm")
                bad += 1

    with open(os.path.join(out_dir, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"WROTE {len(manifest)} MIYOTA 8215 STL PARTS -> {out_dir} (real-polygon overlaps={bad})")


if __name__ == "__main__":
    main()

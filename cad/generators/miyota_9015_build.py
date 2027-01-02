"""
Standalone reproducible Build123d generator for Citizen / Miyota 9015
(11 1/2''', OD 26.00 mm, Height 3.90 mm dial seat -> rotor top, 24J, 28,800 vph, 51° lift).

Shared base GLB for: miyota-9015 (native), miyota-9039 (no-date sharedBase), miyota-9075 (GMT sharedBase).

PROVENANCE (zero copyrighted PDFs/traces committed to repo):
  - Spec sheet: miyota_9015_spec.pdf (2 pp.)
  - Parts list: miyota_9015_parts.pdf (1 p.)
  - Tech drawings: m9015_tech.pdf — p. 1 901500C0 (Frame for Case), p. 2 901500D0 (Dial), p. 3 A05000S0 (Stem 065-A05)
  - Visual layout reference: real Miyota 9015 caseback macro photo (not copied into repo)

Every dimension NOT explicitly stated in the three official PDFs above is engineered
within the official envelope and labeled unverified in comments / audit reports.

Usage:
  C:\\Users\\timsp\\.gemini\\antigravity\\plugin_data\\cad\\venv\\Scripts\\python.exe cad/generators/miyota_9015_build.py [--out-dir DIR]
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

DEFAULT_OUT_DIR = r"C:\Users\timsp\.gemini\antigravity\brain\96b9f9cf-10ba-44e0-8bf6-79b254308c7c\scratch\miyota9015_stls"

# ==============================================================================
# OFFICIAL ENVELOPE (miyota_9015_spec.pdf p. 1; m9015_tech.pdf p. 1 901500C0)
# ==============================================================================
DIA_MM = 26.000                 # 901500C0: Φ26000±20
R_MP = DIA_MM * 0.5             # 13.000 mm
CASING_DIA_MM = 25.600          # 901500C0: Φ25600 js8±16.5
R_CASING = CASING_DIA_MM * 0.5  # 12.800 mm
DATE_DIAL_OD_MM = 23.400        # 901500C0: Φ23400
R_DATE_OUT = DATE_DIAL_OD_MM * 0.5  # 11.700 mm
ROTOR_MAX_DIA_MM = 25.500       # 901500C0: Φ25500 max.
ROTOR_BOSS_DIA_MM = 12.190      # 901500C0: Φ12190 (outer hub boss circle)
MOVEMENT_HEIGHT_MM = 3.900      # miyota_9015_spec.pdf p. 1 (901500C0 shows 4.100 mm max envelope incl. 0.180 dial ring + 0.020)

# Axial Z-stack datum (mm; Build123d +Z -> glTF +Y after Blender export_yup=True)
# DIAL_SEAT_Z is the underside of Watch_Dial_Face (movement dial-mounting datum).
DIAL_SEAT_Z = -0.800
MOV_TOP_Z = DIAL_SEAT_Z + MOVEMENT_HEIGHT_MM  # +3.100 mm EXACT
assert abs((MOV_TOP_Z - DIAL_SEAT_Z) - MOVEMENT_HEIGHT_MM) < 1e-9

# Official dial & hand post dimensions (901500C0 p. 1 & 901500D0 p. 2)
DIAL_THICK_MM = 0.400           # 901500D0: 400±40 µm
DIAL_CTR_HOLE_R = 1.000         # 901500D0: Φ2000±40 µm
HAND_HOUR_TOP_OVER_SEAT = 1.200 # 901500C0: 1200 µm
HAND_MIN_TOP_OVER_SEAT = 1.650  # 901500C0: 1200 + 450 (~410) = 1650 µm
HAND_SEC_TOP_OVER_SEAT = 2.100  # 901500C0: 2100 (~2060) µm
HAND_HOUR_PIPE_R = 0.760        # 901500C0: Φ1520 -1/-9 µm
HAND_MIN_PIPE_R = 0.500         # 901500C0: Φ1000 +3/-5 µm
HAND_SEC_POST_R = 0.085         # 901500C0: Φ170±4 µm
STEM_HEIGHT_OVER_SEAT = 1.530   # 901500C0: 1530 µm above dial seat
STEM_Z = DIAL_SEAT_Z + STEM_HEIGHT_OVER_SEAT  # +0.730 mm EXACT

# Official date window (901500D0 p. 2: radial 8.850..11.550, height 2.000 mm)
# Note: Build123d crown is at 9:00 = -X (caseback view), which maps to 3:00 dial view via dial_uv.
DATE_WIN_X0 = -11.550
DATE_WIN_X1 = -8.850
DATE_WIN_HALF_Y = 1.000

# Engineered mainplate & tier heights (NOT individually dimensioned in PDFs — "unverified")
MP_BOT = 0.000
MP_FLOOR_TOP = 0.300            # thin floor under recessed barrel & train
MP_TOP = 1.380                  # unified bridge-seating ledge height (rest_gaps = 0.000 mm!)
Z_BAR_FL = 0.320
Z_BAR_TP = 1.320                # 1.00 mm barrel height (floor 0.32..0.42, coil 0.46..1.18, lid 1.22..1.32)
Z_CTR = 0.520                   # center wheel disc [0.52, 0.70]
Z_3RD = 0.740                   # third wheel disc  [0.74, 0.92]
Z_4TH = 0.960                   # fourth wheel disc [0.96, 1.14]
Z_ESC = 1.180                   # escape & pallet   [1.18, 1.36]
H_D = 0.180
Z_BAL = 0.740                   # balance wheel     [0.74, 1.12]
Z_HS = 1.160                    # hairspring        [1.16, 1.28]

# Bridges seat FLUSH on MP_TOP = 1.380 mm (zero rest gaps!)
Z_PAL_BR_BOT = MP_TOP           # 1.380 -> 1.640
Z_PAL_BR_TP = 1.640
Z_CTR_BR_BOT = MP_TOP           # 1.380 -> 1.640 (702-201 center wheel bridge)
Z_CTR_BR_TP = 1.640
Z_TR_BR_BOT = MP_TOP            # feet at 1.380, main deck [1.660, 2.000]
Z_TR_BR_DECK = 1.660
Z_TR_BR_TP = 2.000
Z_BAL_BR_BOT = MP_TOP           # foot at 1.380, arm deck [1.980, 2.340]
Z_BAL_BR_DECK = 1.980
Z_BAL_BR_TP = 2.340

# Winding & automatic reduction layer (above train bridge top 2.000 mm)
Z_RAT = 2.020                   # ratchet/crown/click/click-spring [2.020, 2.220]
Z_CRN = 2.020
Z_GOLD_RD = 2.040               # exposed golden reduction wheel 088-254 [2.040, 2.260]
Z_AUTO_SUB = 2.040              # reversing & 2nd reduction wheel under rotor [2.040, 2.240]

# Rotor layer (top of central rotor screws hits MOV_TOP_Z = 3.100 mm EXACT!)
Z_ROT_B = 2.520                 # body [2.520, 2.860], rim [2.420, 2.980]
Z_ROT_SCREW_TOP = MOV_TOP_Z - 0.030  # slot dark protrudes +0.030 -> exact 3.100 mm!

# ==============================================================================
# XY KINEMATIC LAYOUT (engineered inside Ø26.00 mm; NOT in PDF — "unverified")
# Crown at 9:00 = -X, 12:00 = +Y (viewed from caseback)
# ==============================================================================
P_CENTER = (0.00, 0.00)
P_BALANCE = (3.75, 6.55)        # ~1:00 upper-right Parashock jewel
P_GOLD_RD = (-5.75, 2.75)       # iconic exposed golden reduction wheel 088-254
P_BARREL = (-4.90, -5.00)       # barrel lower-left under rotor zone
R_BAR_P = 4.25                  # outer teeth ~4.36 -> clears Center & Stem channel!
R_C_P = 2.15                    # center wheel outer teeth ~2.22 -> clears barrel!
R_3_P = 2.30
R_4_P = 1.90
R_E_P = 1.40
P_THIRD = (0.85, -3.55)         # clean tier separation [0.74, 0.92]
P_FOURTH = (4.35, -3.35)        # clean tier separation [0.96, 1.14]
P_ESCAPE = (1.75, 2.55)         # approaches balance wheel cleanly
_ue_d = math.hypot(P_BALANCE[0] - P_ESCAPE[0], P_BALANCE[1] - P_ESCAPE[1])
_ue = ((P_BALANCE[0] - P_ESCAPE[0]) / _ue_d, (P_BALANCE[1] - P_ESCAPE[1]) / _ue_d)
P_PALLET = (P_ESCAPE[0] + _ue[0] * 1.50, P_ESCAPE[1] + _ue[1] * 1.50)

R_RATCHET_P = 3.45
R_CROWN_P = 1.95
# Place crown wheel strictly tangent outside ratchet wheel (zero radial overlap!)
_crn_ang = math.radians(146.0)
P_CROWN = (
    P_BARREL[0] + (R_RATCHET_P + R_CROWN_P + 0.14) * math.cos(_crn_ang),
    P_BARREL[1] + (R_RATCHET_P + R_CROWN_P + 0.14) * math.sin(_crn_ang),
)
# Reversing wheel & 2nd reduction wheel under lower-right rotor zone (clear of ratchet & train jewels!)
P_REV_WH = (2.85, -6.55)
P_RED2_WH = (-0.55, -8.55)

CLIP = Point(0, 0).buffer(R_MP - 0.01, resolution=96)
CLIP_IN = Point(0, 0).buffer(R_CASING - 0.25, resolution=96)
CLIP_ROT = Point(0, 0).buffer(ROTOR_MAX_DIA_MM * 0.5, resolution=96)


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _clean_poly(g):
    g = g.buffer(0)
    if isinstance(g, MultiPolygon):
        return max(g.geoms, key=lambda p: p.area)
    return g


def poly_to_solid(sh_poly, z0, h):
    if sh_poly is None or sh_poly.is_empty or h <= 0.005:
        return None
    parts = [
        g for g in (sh_poly.geoms if hasattr(sh_poly, "geoms") else [sh_poly])
        if g.geom_type == "Polygon" and g.area > 0.006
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
    return sols[0] if len(sols) == 1 else Compound(children=sols)


def gear_poly(cx, cy, r_pitch, teeth, spoke_n=0, hub_r=0.52):
    m = (2.0 * r_pitch) / teeth
    r_out = r_pitch + 0.85 * m
    r_root = max(hub_r + 0.12, r_pitch - 1.15 * m)
    pts = []
    for i in range(teeth):
        a0 = (i / teeth) * math.tau
        da = math.tau / teeth
        pts += [
            (cx + r_root * math.cos(a0), cy + r_root * math.sin(a0)),
            (cx + r_out * math.cos(a0 + da * 0.20), cy + r_out * math.sin(a0 + da * 0.20)),
            (cx + r_out * math.cos(a0 + da * 0.44), cy + r_out * math.sin(a0 + da * 0.44)),
            (cx + r_root * math.cos(a0 + da * 0.66), cy + r_root * math.sin(a0 + da * 0.66)),
        ]
    p = ShPolygon(pts).buffer(0)
    if spoke_n > 0 and r_root - hub_r > 0.60:
        ri, rr = hub_r + 0.20, r_root - 0.26
        if rr > ri + 0.20:
            hs = []
            for s in range(spoke_n):
                s0 = (s / spoke_n) * math.tau + 0.22
                s1 = ((s + 1) / spoke_n) * math.tau - 0.22
                a = [(cx + ri * math.cos(s0 + (s1 - s0) * t / 9), cy + ri * math.sin(s0 + (s1 - s0) * t / 9)) for t in range(10)]
                a += [(cx + rr * math.cos(s1 - (s1 - s0) * t / 9), cy + rr * math.sin(s1 - (s1 - s0) * t / 9)) for t in range(10)]
                hs.append(ShPolygon(a).buffer(0))
            p = p.difference(unary_union(hs))
    return p.difference(Point(cx, cy).buffer(0.18, resolution=20))


def hand_poly(length, w_base, w_tip, deg, tail=1.15):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return ShPolygon([
        (-tail * c + w_base * s, -tail * s - w_base * c),
        (length * c + w_tip * s, length * s - w_tip * c),
        ((length + 0.50) * c, (length + 0.50) * s),
        (length * c - w_tip * s, length * s + w_tip * c),
        (-tail * c - w_base * s, -tail * s + w_base * c),
    ]).buffer(0).union(Point(0, 0).buffer(max(0.42, w_base * 1.10)))


def build_all(out_dir):
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    manifest = []

    def save(name, shape_obj, material, uv_mode="planar"):
        if shape_obj is None:
            return
        stl = os.path.join(out_dir, f"{name}.stl")
        export_stl(shape_obj, stl, tolerance=0.015, angular_tolerance=0.12)
        manifest.append({"name": name, "stl": stl, "material": material, "uv_mode": uv_mode})

    def post(name, x, y, z0, z1, r=0.22, mat="polished_steel"):
        with BuildPart() as bp:
            with Locations([(x, y, z0)]):
                Cylinder(radius=r, height=max(0.12, z1 - z0), align=(Align.CENTER, Align.CENTER, Align.MIN))
        save(name, bp.part, mat)

    def make_screw(name, x, y, z_seat, head_r=0.72, h_shank=0.78, head_h=0.26, mat="polished_steel",
                   cb_z=None, slot_deg=35, well_only=False, shank_up=False):
        with BuildPart() as bp:
            if h_shank > 0.05:
                sz = z_seat if shank_up else (z_seat - h_shank + 0.08)
                with Locations([(x, y, sz)]):
                    Cylinder(radius=head_r * 0.45, height=h_shank, align=(Align.CENTER, Align.CENTER, Align.MIN))
            with Locations([(x, y, z_seat)]):
                Cylinder(radius=head_r, height=head_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
        save(name, bp.part, mat, "radial")
        rd = math.radians(slot_deg)
        sl = LineString([
            (x - head_r * 0.90 * math.cos(rd), y - head_r * 0.90 * math.sin(rd)),
            (x + head_r * 0.90 * math.cos(rd), y + head_r * 0.90 * math.sin(rd)),
        ]).buffer(max(0.06, head_r * 0.13), cap_style=2)
        slot_z = (z_seat - 0.03) if shank_up else (z_seat + head_h - 0.04)
        save(f"{name}_Slot_Dark", poly_to_solid(sl, slot_z, 0.07), "dark_slot")
        if cb_z is not None:
            ring = Point(x, y).buffer(head_r + 0.15).difference(Point(x, y).buffer(head_r - 0.02))
            suffix = "Well_Dark" if well_only else "Counterbore"
            save(f"{name}_{suffix}", poly_to_solid(ring, cb_z, 0.08), "dark_race")

    def make_jewel(name, x, y, z0, ro=0.60, rh=0.18, h=0.20):
        save(name, poly_to_solid(Point(x, y).buffer(ro).difference(Point(x, y).buffer(rh)), z0, h), "ruby_jewel")
        save(f"{name}_Chaton_Gold", poly_to_solid(Point(x, y).buffer(ro + 0.20).difference(Point(x, y).buffer(ro - 0.02)), z0 - 0.03, h * 0.72), "warm_brass")

    # Sanity checks (catch any unintentional wheel/stem/plate collision early!)
    assert dist(P_BARREL, P_CENTER) > R_BAR_P + R_C_P + 0.12, f"Barrel-Center overlap: d={dist(P_BARREL, P_CENTER):.2f}"
    assert dist(P_BARREL, P_CROWN) > R_RATCHET_P + R_CROWN_P + 0.05, f"Ratchet-Crown overlap"
    assert dist(P_BARREL, P_GOLD_RD) > R_RATCHET_P + 3.25 + 0.05, f"Ratchet-GoldRD overlap"
    assert math.hypot(*P_CROWN) + R_CROWN_P < R_CASING - 0.25, f"Crown outside casing"
    assert math.hypot(*P_BALANCE) + 4.65 < R_MP - 0.15, f"Balance outside mainplate"
    print(f"MIYOTA 9015 GEOM CHECK: d(Bar,Ctr)={dist(P_BARREL, P_CENTER):.2f}, d(Bar,Crn)={dist(P_BARREL, P_CROWN):.2f}, "
          f"d(Bar,GoldRD)={dist(P_BARREL, P_GOLD_RD):.2f}, stem_Z={STEM_Z:.3f}, MOV_TOP={MOV_TOP_Z:.3f}")

    # ==========================================================================
    # 1. MAINPLATE (Ø26.000 mm exact, floor [0.000, 0.300], upper ledge = 1.380 mm)
    # ==========================================================================
    stem_slot = ShBox(-13.5, -1.45, -8.55, 1.45)
    mp_holes = [
        (0, 0, 0.72),
        (P_BALANCE[0], P_BALANCE[1], 1.32),
        (P_BARREL[0], P_BARREL[1], 0.78),
        (P_THIRD[0], P_THIRD[1], 0.42),
        (P_FOURTH[0], P_FOURTH[1], 0.42),
        (P_ESCAPE[0], P_ESCAPE[1], 0.42),
        (P_PALLET[0], P_PALLET[1], 0.36),
        (P_GOLD_RD[0], P_GOLD_RD[1], 0.45),
        # Official dial foot holes DH11/DH12 (901500D0, mirrored to caseback X convention)
        (-11.850, 2.830, 0.38),
        (11.600, -3.760, 0.38),
        # Bridge screw holes
        (9.95, 5.05, 0.48),
        (8.30, 1.75, 0.44),
        (-1.60, 10.20, 0.44),
        (-9.60, 4.80, 0.44),
        (4.10, -9.20, 0.44),
        (-8.90, -6.20, 0.44),
    ]
    mp_floor = CLIP.difference(stem_slot)
    for hx, hy, hr in mp_holes:
        mp_floor = mp_floor.difference(Point(hx, hy).buffer(hr, resolution=24))
    save("Mainplate_Miyota9015_Floor", poly_to_solid(mp_floor, MP_BOT, MP_FLOOR_TOP), "perlage_nickel")

    # Outer stepped casing ring / bridge seating ledge rising to MP_TOP = 1.380 mm
    # Clears barrel, wheels, balance, and stem channel cleanly!
    mp_rim = CLIP.difference(Point(0, 0).buffer(R_CASING - 0.55, resolution=96)).difference(stem_slot)
    # Add real perimeter bridge-seating ledges at screw bosses so bridges rest physically solid on MP_TOP
    boss_pts = [
        (9.95, 5.05, 1.25),   # balance bridge seat
        (8.30, 1.75, 1.15),   # train screw 1
        (-1.60, 10.20, 1.15), # train screw 2
        (-9.60, 4.80, 1.15),  # train screw 3
        (4.10, -9.20, 1.15),  # train screw 4
        (-8.90, -6.20, 1.15), # train screw 5
    ]
    mp_ledge = mp_rim
    for bx, by, br in boss_pts:
        mp_ledge = mp_ledge.union(Point(bx, by).buffer(br, resolution=24).intersection(CLIP))
    for hx, hy, hr in mp_holes:
        mp_ledge = mp_ledge.difference(Point(hx, hy).buffer(hr, resolution=24))
    # Clear barrel & balance pockets so rim never cuts into moving parts!
    mp_ledge = mp_ledge.difference(Point(*P_BARREL).buffer(R_BAR_P + 0.35, resolution=48))
    mp_ledge = mp_ledge.difference(Point(*P_BALANCE).buffer(4.78, resolution=48))
    mp_ledge = mp_ledge.difference(stem_slot)
    save("Mainplate_Miyota9015", poly_to_solid(mp_ledge, MP_FLOOR_TOP - 0.02, MP_TOP - (MP_FLOOR_TOP - 0.02)), "brushed_steel")

    make_jewel("Mainplate_Jewel_Center", 0, 0, MP_FLOOR_TOP - 0.04, 0.64, 0.20, 0.18)
    make_jewel("Mainplate_Jewel_Balance", P_BALANCE[0], P_BALANCE[1], MP_BOT + 0.12, 0.84, 0.24, 0.20)
    make_jewel("Mainplate_Jewel_Escape", P_ESCAPE[0], P_ESCAPE[1], MP_FLOOR_TOP - 0.04, 0.46, 0.15, 0.18)
    make_jewel("Mainplate_Jewel_Pallet", P_PALLET[0], P_PALLET[1], MP_FLOOR_TOP - 0.04, 0.42, 0.14, 0.18)

    # ==========================================================================
    # 2. WINDING STEM (065-A05, A05000S0) + CROWN + CLUTCH/WINDING PINIONS
    # Stem height = 1.530 mm above dial seat (Z = +0.730 mm EXACT!)
    # ==========================================================================
    with BuildPart() as bs:
        with Locations([(-16.80, 0, STEM_Z)]):
            Cylinder(radius=0.45, height=8.25, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
    save("Winding_Stem_065", bs.part, "polished_steel")
    with BuildPart() as bc:
        with Locations([(-18.30, 0, STEM_Z)]):
            Cylinder(radius=2.05, height=1.70, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
            for fi in range(20):
                a = (fi / 20.0) * math.tau
                with Locations([(-18.30, 2.04 * math.cos(a), STEM_Z + 2.04 * math.sin(a))]):
                    Cylinder(radius=0.16, height=1.55, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    save("Winding_Crown_065", bc.part, "brushed_steel", "radial")
    with BuildPart() as bsl:
        with Locations([(-11.20, 0, STEM_Z)]):
            Cylinder(radius=0.58, height=1.05, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
    save("Sliding_Pinion_064", bsl.part, "polished_steel")
    with BuildPart() as bwp:
        with Locations([(-9.75, 0, STEM_Z)]):
            Cylinder(radius=0.60, height=0.90, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
    save("Winding_Pinion_063", bwp.part, "warm_brass")

    # ==========================================================================
    # 3. HOLLOWED MAINSPRING BARREL (001-992) + COILED MAINSPRING
    # ==========================================================================
    save("Mainspring_Barrel_001", poly_to_solid(gear_poly(*P_BARREL, R_BAR_P, 64, 0, 3.72), Z_BAR_FL, Z_BAR_TP - Z_BAR_FL), "warm_brass")
    save("Barrel_Floor", poly_to_solid(Point(*P_BARREL).buffer(3.84).difference(Point(*P_BARREL).buffer(0.62)), Z_BAR_FL, 0.12), "warm_brass")
    save("Barrel_Lid", poly_to_solid(Point(*P_BARREL).buffer(3.84).difference(Point(*P_BARREL).buffer(0.62)), Z_BAR_TP - 0.12, 0.12), "sunburst_steel")
    post("Barrel_Arbor", P_BARREL[0], P_BARREL[1], 0.12, Z_RAT + 0.24, 0.56)
    cpts = [
        (P_BARREL[0] + (0.95 + k / 220 * 2.40) * math.cos(k / 220 * 7.5 * math.tau),
         P_BARREL[1] + (0.95 + k / 220 * 2.40) * math.sin(k / 220 * 7.5 * math.tau))
        for k in range(220)
    ]
    save("Mainspring_Coil", poly_to_solid(LineString(cpts).buffer(0.075), Z_BAR_FL + 0.16, 0.72), "blued_steel")

    # ==========================================================================
    # 4. GOING TRAIN (non-overlapping slim disc tiers!)
    # ==========================================================================
    save("Center_Wheel_012", poly_to_solid(gear_poly(0, 0, R_C_P, 50, 4, 0.68), Z_CTR, H_D), "warm_gold")
    post("Center_Wheel_Pinion", 0, 0, -0.58, Z_CTR_BR_TP - 0.04, 0.30)
    save("Third_Wheel_017", poly_to_solid(gear_poly(*P_THIRD, R_3_P, 42, 5, 0.54), Z_3RD, H_D), "warm_gold")
    post("Third_Wheel_Pinion", P_THIRD[0], P_THIRD[1], MP_FLOOR_TOP - 0.02, Z_TR_BR_TP - 0.04, 0.22)
    save("Fourth_Wheel_023", poly_to_solid(gear_poly(*P_FOURTH, R_4_P, 38, 4, 0.48), Z_4TH, H_D), "warm_gold")
    post("Fourth_Wheel_Pinion", P_FOURTH[0], P_FOURTH[1], MP_FLOOR_TOP - 0.02, Z_TR_BR_TP - 0.04, 0.20)
    save("Escape_Wheel_032", poly_to_solid(gear_poly(*P_ESCAPE, R_E_P, 15, 3, 0.38), Z_ESC, H_D), "warm_brass")
    post("Escape_Pinion", P_ESCAPE[0], P_ESCAPE[1], MP_FLOOR_TOP - 0.02, Z_TR_BR_TP - 0.04, 0.17)

    pf_a = math.atan2(P_BALANCE[1] - P_ESCAPE[1], P_BALANCE[0] - P_ESCAPE[0])
    pl = LineString([
        (P_PALLET[0] - 0.78 * math.cos(pf_a), P_PALLET[1] - 0.78 * math.sin(pf_a)),
        (P_PALLET[0] + 1.24 * math.cos(pf_a), P_PALLET[1] + 1.24 * math.sin(pf_a)),
    ]).buffer(0.15)
    ph = LineString([
        (P_PALLET[0] - 0.55 * math.sin(pf_a), P_PALLET[1] + 0.55 * math.cos(pf_a)),
        (P_PALLET[0] + 0.55 * math.sin(pf_a), P_PALLET[1] - 0.55 * math.cos(pf_a)),
    ]).buffer(0.13)
    save("Pallet_Fork_035", poly_to_solid(unary_union([pl, ph]), Z_ESC, 0.16), "polished_steel")
    save("Pallet_Entry_Stone", poly_to_solid(Point(P_PALLET[0] - 0.50 * math.sin(pf_a) - 0.17 * math.cos(pf_a), P_PALLET[1] + 0.50 * math.cos(pf_a) - 0.17 * math.sin(pf_a)).buffer(0.16), Z_ESC - 0.01, 0.18), "ruby_jewel")
    save("Pallet_Exit_Stone", poly_to_solid(Point(P_PALLET[0] + 0.50 * math.sin(pf_a) - 0.17 * math.cos(pf_a), P_PALLET[1] - 0.50 * math.cos(pf_a) - 0.17 * math.sin(pf_a)).buffer(0.16), Z_ESC - 0.01, 0.18), "ruby_jewel")

    # ==========================================================================
    # 5. BRIDGES — ALL SEATED FLUSH ON MP_TOP = 1.380 mm (0.000 mm REST GAPS!)
    # ==========================================================================
    # 5a. Pallet Bridge (708-091) + 2× 922-820 screws
    pal_br = LineString([
        P_PALLET,
        (P_PALLET[0] - 1.15, P_PALLET[1] - 1.10),
        (P_PALLET[0] + 1.05, P_PALLET[1] - 1.35),
    ]).buffer(0.62).difference(Point(*P_PALLET).buffer(0.36))
    save("Pallet_Bridge_708", poly_to_solid(pal_br, Z_PAL_BR_BOT, Z_PAL_BR_TP - Z_PAL_BR_BOT), "brushed_steel_alt")
    make_jewel("Jewel_Pallet_Upper", P_PALLET[0], P_PALLET[1], Z_PAL_BR_TP - 0.12, 0.44, 0.14, 0.16)
    make_screw("Screw_922_820_Pallet_1", P_PALLET[0] - 1.05, P_PALLET[1] - 1.05, Z_PAL_BR_TP - 0.03, 0.50, 0.72, 0.20, "polished_steel", Z_PAL_BR_TP - 0.06, 45)
    make_screw("Screw_922_820_Pallet_2", P_PALLET[0] + 0.95, P_PALLET[1] - 1.25, Z_PAL_BR_TP - 0.03, 0.50, 0.72, 0.20, "polished_steel", Z_PAL_BR_TP - 0.06, 125)

    # 5b. Center Wheel Bridge (702-201) + 1× 923-998 screw (official parts list!)
    ctr_br = LineString([(0.0, 0.0), (-2.35, 1.35)]).buffer(0.92).difference(Point(0, 0).buffer(0.62))
    save("Center_Wheel_Bridge_702", poly_to_solid(ctr_br, Z_CTR_BR_BOT, Z_CTR_BR_TP - Z_CTR_BR_BOT), "brushed_steel_alt")
    make_screw("Screw_923_998_Center_Bridge", -2.10, 1.20, Z_CTR_BR_TP - 0.03, 0.54, 0.72, 0.20, "polished_steel", Z_CTR_BR_TP - 0.06, 70)

    # 5c. Barrel & Train Wheel Bridge (701-J09) + 5× 923-998 screws (official parts list!)
    br_pts = [
        (-10.8, 0.8), (-10.2, 6.2), (-6.8, 10.2), (-2.0, 11.2), (-1.2, 2.2),
        (2.2, 1.4), (7.6, 2.5), (11.2, 2.3), (11.2, 0.3), (7.6, -2.0),
        (5.8, -5.8), (4.4, -10.0), (1.8, -10.6), (-2.4, -10.4), (-8.4, -9.2), (-10.4, -4.4),
    ]
    br = ShPolygon(br_pts).buffer(0.42).intersection(CLIP_IN)
    br = br.difference(Point(*P_BALANCE).buffer(4.82, resolution=48))
    br = br.difference(pal_br.buffer(0.25))
    tr_screw_pos = [
        (8.30, 1.75, "Train_Right", 30),
        (-1.60, 10.20, "Train_Top", 80),
        (-9.60, 4.80, "Train_Left", 150),
        (4.10, -9.20, "Train_BottomRight", 110),
        (-8.90, -6.20, "Train_BottomLeft", 55),
    ]
    for hx, hy, hr in [
        (0, 0, 0.72), (P_BARREL[0], P_BARREL[1], 0.72),
        (P_THIRD[0], P_THIRD[1], 0.42), (P_FOURTH[0], P_FOURTH[1], 0.42),
        (-6.80, 6.80, 0.46),
    ] + [(sx, sy, 0.46) for sx, sy, _, _ in tr_screw_pos]:
        br = br.difference(Point(hx, hy).buffer(hr, resolution=22))
    # Main upper deck [1.660, 2.000] + integral perimeter seating feet down to MP_TOP (1.380 mm)
    feet = unary_union([Point(sx, sy).buffer(1.10, resolution=20) for sx, sy, _, _ in tr_screw_pos]).intersection(br)
    save("Barrel_And_Train_Bridge_701_J09", poly_to_solid(br, Z_TR_BR_DECK, Z_TR_BR_TP - Z_TR_BR_DECK) + poly_to_solid(feet, Z_TR_BR_BOT, Z_TR_BR_DECK - Z_TR_BR_BOT + 0.02), "brushed_steel")
    make_jewel("Jewel_Auto_UpperLeft", -6.80, 6.80, Z_TR_BR_TP - 0.12, 0.48, 0.15, 0.18)
    make_jewel("Jewel_Train_Third", P_THIRD[0], P_THIRD[1], Z_TR_BR_TP - 0.12, 0.48, 0.15, 0.18)
    make_jewel("Jewel_Train_Fourth", P_FOURTH[0], P_FOURTH[1], Z_TR_BR_TP - 0.12, 0.48, 0.15, 0.18)
    for sx, sy, label, sdg in tr_screw_pos:
        make_screw(f"Screw_923_998_{label}", sx, sy, Z_TR_BR_TP - 0.03, 0.68, 0.85, 0.24, "polished_steel", Z_TR_BR_TP - 0.06, sdg)

    # 5d. Balance Bridge (710-204) — arm deck [1.980, 2.340] + integral foot down to MP_TOP (1.380 mm)!
    bc_pts = [(1.8, 7.6), (4.6, 8.2), (8.6, 7.9), (11.2, 6.2), (11.2, 3.6), (7.6, 3.4), (5.0, 5.2), (2.4, 5.6)]
    bc = ShPolygon(bc_pts).buffer(0.36).intersection(CLIP_IN).difference(Point(*P_BALANCE).buffer(1.48)).difference(Point(9.95, 5.05).buffer(0.50))
    bc_foot = Point(9.95, 5.05).buffer(1.25, resolution=24).intersection(bc)
    save("Balance_Bridge_710_204", poly_to_solid(bc, Z_BAL_BR_DECK, Z_BAL_BR_TP - Z_BAL_BR_DECK) + poly_to_solid(bc_foot, Z_BAL_BR_BOT, Z_BAL_BR_DECK - Z_BAL_BR_BOT + 0.02), "brushed_steel_cock")
    make_screw("Screw_923_998_Balance", 9.95, 5.05, Z_BAL_BR_TP - 0.03, 0.78, 0.92, 0.26, "polished_steel", Z_BAL_BR_TP - 0.06, 120)

    # Balance Wheel (039-993) + Hairspring + Stud Holder + Stud Screw (927-020) + Parashock + Hacking Lever (269-402)
    bal_r = Point(*P_BALANCE).buffer(4.65, resolution=64).difference(Point(*P_BALANCE).buffer(3.95, resolution=56))
    bal_b = LineString([(P_BALANCE[0] - 4.3, P_BALANCE[1]), (P_BALANCE[0] + 4.3, P_BALANCE[1])]).buffer(0.28)
    save("Balance_Wheel_039", poly_to_solid(unary_union([bal_r, bal_b]), Z_BAL, 0.38), "warm_gold")
    hs = [
        (P_BALANCE[0] + (0.62 + k / 180 * 2.85) * math.cos(k / 180 * 6.5 * math.tau),
         P_BALANCE[1] + (0.62 + k / 180 * 2.85) * math.sin(k / 180 * 6.5 * math.tau))
        for k in range(180)
    ]
    save("Hairspring_039", poly_to_solid(LineString(hs).buffer(0.050), Z_HS, 0.12), "polished_steel")
    # Dark stud arm extending left w/ 2 tiny gold dots + real Screw_927_020_Stud (parts list!)
    stud = LineString([(P_BALANCE[0] - 1.4, P_BALANCE[1]), (P_BALANCE[0] - 3.6, P_BALANCE[1])]).buffer(0.45)
    save("Balance_Stud_Holder", poly_to_solid(stud, Z_BAL_BR_DECK + 0.10, 0.26), "dark_race")
    save("Balance_Stud_Pin_1", poly_to_solid(Point(P_BALANCE[0] - 2.70, P_BALANCE[1] + 0.16).buffer(0.15), Z_BAL_BR_TP - 0.02, 0.08), "warm_gold")
    save("Balance_Stud_Pin_2", poly_to_solid(Point(P_BALANCE[0] - 3.18, P_BALANCE[1] - 0.16).buffer(0.15), Z_BAL_BR_TP - 0.02, 0.08), "warm_gold")
    make_screw("Screw_927_020_Stud", P_BALANCE[0] - 2.15, P_BALANCE[1], Z_BAL_BR_TP - 0.02, 0.34, 0.24, 0.12, "polished_steel", None, 40)
    save("Parashock_Housing_Dark", poly_to_solid(Point(*P_BALANCE).buffer(1.52).difference(Point(*P_BALANCE).buffer(1.22)), Z_BAL_BR_DECK + 0.14, 0.24), "dark_race")
    make_jewel("Jewel_Incabloc_Top", P_BALANCE[0], P_BALANCE[1], Z_BAL_BR_DECK + 0.10, 0.88, 0.26, 0.28)
    ls_ring = Point(*P_BALANCE).buffer(1.28).difference(Point(*P_BALANCE).buffer(0.92))
    ls_arm1 = LineString([(P_BALANCE[0], P_BALANCE[1] + 1.10), (P_BALANCE[0], P_BALANCE[1] + 1.72)]).buffer(0.17)
    ls_arm2 = LineString([(P_BALANCE[0], P_BALANCE[1] - 1.10), (P_BALANCE[0], P_BALANCE[1] - 1.72)]).buffer(0.17)
    save("Parashock_Lyre_Spring", poly_to_solid(unary_union([ls_ring, ls_arm1, ls_arm2]), Z_BAL_BR_TP + 0.01, 0.10), "polished_steel")
    # Hacking stop-seconds brake lever (269-402, official parts list!) tucked at balance rim edge
    hl = LineString([(-1.45, 7.65), (-0.75, 6.95), (-0.25, 6.25)]).buffer(0.14)
    save("Balance_Stop_Lever_269", poly_to_solid(hl, Z_BAL + 0.10, 0.14), "polished_steel")

    # ==========================================================================
    # 6. WINDING & AUTOMATIC REDUCTION LAYER (Z = 2.020 .. 2.360)
    # ==========================================================================
    save("Ratchet_Wheel_059", poly_to_solid(gear_poly(*P_BARREL, R_RATCHET_P, 48, 0, 0.78), Z_RAT, 0.20), "sunburst_steel")
    make_screw("Screw_Ratchet_Wheel", P_BARREL[0], P_BARREL[1], Z_RAT + 0.16, 0.92, 0.70, 0.22, "polished_steel", None, 115)
    save("Crown_Wheel_058", poly_to_solid(gear_poly(*P_CROWN, R_CROWN_P, 28, 0, 0.56), Z_CRN, 0.20), "sunburst_steel")
    make_screw("Screw_Crown_Wheel", P_CROWN[0], P_CROWN[1], Z_CRN + 0.16, 0.74, 0.65, 0.20, "polished_steel", None, 20)

    # Click pawl (060-551) + Click spring (903-A15) — both clearly outside ratchet teeth!
    click_pts = [(-6.90, -9.25), (-5.80, -9.75), (-5.10, -8.55), (-5.70, -8.15), (-6.45, -8.85)]
    save("Click_Pawl_060", poly_to_solid(ShPolygon(click_pts).buffer(0.12), Z_RAT, 0.18), "polished_steel")
    make_screw("Screw_922_820_Click", -6.30, -9.15, Z_RAT + 0.14, 0.52, 0.55, 0.18, "polished_steel", None, 95)
    cs_arc = [(-6.30 + 1.5 * math.cos(math.radians(a)), -9.15 + 1.5 * math.sin(math.radians(a))) for a in range(-25, 45, 10)]
    save("Click_Spring_903_A15", poly_to_solid(LineString(cs_arc).buffer(0.09), Z_RAT + 0.02, 0.14), "polished_steel")
    make_screw("Screw_922_820_Click_Spring", cs_arc[0][0], cs_arc[0][1], Z_RAT + 0.13, 0.42, 0.52, 0.16, "polished_steel", None, 35)

    # Iconic exposed golden First Reduction Wheel (088-254) + 2 holes + 3-ear C-clip (115-101)
    grd = gear_poly(*P_GOLD_RD, 3.22, 50, 0, 1.35)
    grd = grd.difference(Point(P_GOLD_RD[0] + 2.22, P_GOLD_RD[1] + 0.40).buffer(0.32)).difference(Point(P_GOLD_RD[0] - 2.12, P_GOLD_RD[1] - 0.54).buffer(0.32))
    save("First_Reduction_Wheel_088_Gold", poly_to_solid(grd, Z_GOLD_RD, 0.22), "warm_brass")
    post("Reduction_Wheel_Pinion_088", P_GOLD_RD[0], P_GOLD_RD[1], MP_FLOOR_TOP - 0.02, Z_GOLD_RD + 0.30, 0.70)
    save("Reduction_Wheel_Bore_Dark", poly_to_solid(Point(*P_GOLD_RD).buffer(1.40).difference(Point(*P_GOLD_RD).buffer(0.74)), Z_GOLD_RD - 0.01, 0.24), "dark_race")
    clip_ring = Point(*P_GOLD_RD).buffer(1.20).difference(Point(*P_GOLD_RD).buffer(0.74)).difference(ShBox(P_GOLD_RD[0] - 0.22, P_GOLD_RD[1] - 1.30, P_GOLD_RD[0] + 0.22, P_GOLD_RD[1] - 0.45))
    ears = [Point(P_GOLD_RD[0] + 1.10 * math.cos(math.radians(a)), P_GOLD_RD[1] + 1.10 * math.sin(math.radians(a))).buffer(0.22) for a in (90, 210, 330)]
    save("Reduction_Wheel_C_Clip_115", poly_to_solid(unary_union([clip_ring] + ears).difference(Point(*P_GOLD_RD).buffer(0.68)), Z_GOLD_RD + 0.20, 0.12), "polished_steel")

    # Additional real auto winding wheels from miyota_9015_parts.pdf (under rotor)
    save("Reversing_Wheel_141", poly_to_solid(gear_poly(*P_REV_WH, 1.95, 34, 0, 0.56), Z_AUTO_SUB, 0.18), "sunburst_steel")
    save("Second_Reduction_Wheel_088", poly_to_solid(gear_poly(*P_RED2_WH, 1.72, 30, 0, 0.48), Z_AUTO_SUB, 0.18), "warm_brass")

    # ==========================================================================
    # 7. SCALLOPED MIYOTA 9015 ROTOR (119-A70) + 3-SCREW BEARING HUB (923-999 ×3)
    # Inlined directly from rotor_profiles.py (verified scalloped silhouette!)
    # Rotor top hits MOV_TOP_Z = +3.100 mm EXACT!
    # ==========================================================================
    R_ROT = ROTOR_MAX_DIA_MM * 0.5  # 12.750 mm (901500C0 Φ25500 max!)
    r_flange = R_ROT - 1.15
    rot_base = Point(0, 0).buffer(R_ROT, resolution=96).intersection(ShBox(-14.0, -14.0, 14.0, 0.25))
    rot_hub = Point(0, 0).buffer(5.15, resolution=72)
    scallop_l = Point(-8.1, 4.15).buffer(4.75, resolution=48)
    scallop_r = Point(8.1, 4.15).buffer(4.75, resolution=48)
    rot_outer = _clean_poly(rot_base.union(rot_hub).difference(scallop_l).difference(scallop_r).intersection(CLIP_ROT)).buffer(-0.16).buffer(0.16)
    rot_bore = Point(0, 0).buffer(3.20, resolution=64)
    rot_flange = Point(0, 0).buffer(r_flange, resolution=96)
    rot_body = rot_outer.intersection(rot_flange).difference(rot_bore).buffer(0)
    rot_rim = rot_outer.difference(rot_flange).buffer(0)
    rot_rivets = unary_union([
        Point((r_flange + 0.45) * math.cos(math.radians(a)), (r_flange + 0.45) * math.sin(math.radians(a))).buffer(0.30, resolution=20)
        for a in (-158.0, -90.0, -22.0)
    ])
    rot_collar = Point(0, 0).buffer(4.08, resolution=64).difference(Point(0, 0).buffer(3.16, resolution=64)).buffer(0)
    save("Oscillating_Weight_Body", poly_to_solid(rot_body, Z_ROT_B, 0.34), "brushed_steel_rotor", "dial_uv")
    save("Oscillating_Weight_Rim", poly_to_solid(rot_rim, Z_ROT_B - 0.10, 0.56), "sunburst_steel_bright", "dial_uv")
    save("Oscillating_Weight_Rivets", poly_to_solid(rot_rivets, Z_ROT_B + 0.38, 0.12), "polished_steel")
    save("Oscillating_Weight_Collar", poly_to_solid(rot_collar, Z_ROT_B + 0.04, 0.34), "sunburst_steel", "radial")
    save("Rotor_Bearing_Hub", poly_to_solid(Point(0, 0).buffer(2.66), Z_ROT_B - 0.04, 0.42), "sunburst_steel", "radial")
    save("Rotor_Bearing_Race_Dark", poly_to_solid(Point(0, 0).buffer(2.94).difference(Point(0, 0).buffer(2.64)), Z_ROT_B - 0.02, 0.34), "dark_race")
    for bi in range(7):
        ba = (bi / 7.0) * math.tau
        with BuildPart() as bb:
            with Locations([(2.79 * math.cos(ba), 2.79 * math.sin(ba), Z_ROT_B + 0.22)]):
                Sphere(radius=0.13)
        save(f"Rotor_Bearing_Ball_{bi+1}", bb.part, "polished_steel")
    # Signature 3-screw Miyota 9015 bearing triad (923-999 ×3 @ 120°)
    # Slot dark top = Z_ROT_SCREW_TOP + 0.030 = MOV_TOP_Z = +3.100 mm EXACT!
    for k, ang in enumerate((90, 210, 330)):
        rd = math.radians(ang)
        sx, sy = 1.12 * math.cos(rd), 1.12 * math.sin(rd)
        make_screw(
            f"Rotor_Center_Screw_923_{k+1}", sx, sy,
            Z_ROT_SCREW_TOP - 0.22, head_r=0.78, h_shank=0.38, head_h=0.22,
            mat="polished_steel", cb_z=Z_ROT_B + 0.31, slot_deg=40 + k * 55, well_only=True,
        )

    # ==========================================================================
    # 8. DIAL-SIDE MOTION WORKS, KEYLESS (NO FAKE SETTING LEVER SCREW!),
    #    CALENDAR (OD 23.400 mm), DIAL (0.400 mm), HANDS (901500C0 heights!)
    # All dial-side mechanism sits cleanly inside [DIAL_SEAT_Z=-0.800, 0.000]!
    # ==========================================================================
    # Dial & Date Ring
    date_win = ShBox(DATE_WIN_X0, -DATE_WIN_HALF_Y, DATE_WIN_X1, DATE_WIN_HALF_Y)
    dial_p = Point(0, 0).buffer(R_CASING, resolution=96).difference(Point(0, 0).buffer(DIAL_CTR_HOLE_R)).difference(date_win)
    save("Watch_Dial_Face", poly_to_solid(dial_p, DIAL_SEAT_Z - DIAL_THICK_MM, DIAL_THICK_MM), "dial_face", "dial_uv")
    # Official Date Dial OD = Φ23.400 mm (901500C0) — strictly above Date_Cover_Plate [-0.700, -0.630]
    dr_p = Point(0, 0).buffer(R_DATE_OUT, resolution=96).difference(Point(0, 0).buffer(7.70, resolution=84))
    save("Date_Ring_1_31", poly_to_solid(dr_p, -0.600, 0.140), "date_ring", "dial_uv")

    # Dial Washer (078-400) — closer to dial than maintaining plate & outside cannon pinion!
    save("Dial_Washer_Shim", poly_to_solid(Point(0, 0).buffer(2.55).difference(Point(0, 0).buffer(1.05)), -0.780, 0.060), "warm_gold")
    # Date Indicator Maintaining Plate / Hour Wheel Spring (176-A04) + 5× 930-701 screws (official parts list!)
    # Heads face dial at [-0.750, -0.690], shanks point UP (+Z) into mainplate (zero dial poke-through!)
    cov = Point(0, 0).buffer(7.65, resolution=72).difference(Point(0, 0).buffer(2.75, resolution=48))
    save("Date_Cover_Plate", poly_to_solid(cov, -0.700, 0.070), "brushed_steel")
    for k, ang in enumerate((30, 102, 174, 246, 318)):
        rd = math.radians(ang)
        sx, sy = 5.45 * math.cos(rd), 5.45 * math.sin(rd)
        make_screw(f"Date_Cover_Screw_{k+1}", sx, sy, -0.750, head_r=0.40, h_shank=0.22, head_h=0.06, mat="polished_steel", cb_z=None, slot_deg=ang + 25, shank_up=True)
    # Date Driving Wheel, Jumper (109-875), Corrector Lever Spring (903-A17) — strictly outside R=2.75!
    save("Date_Driving_Wheel", poly_to_solid(gear_poly(0.0, 5.10, 2.15, 30, 0, 0.62), -0.600, 0.140), "warm_brass")
    save("Date_Jumper_Lever", poly_to_solid(LineString([(2.4, 8.2), (0.6, 9.7), (-1.4, 8.3)]).buffer(0.36), -0.600, 0.140), "polished_steel")
    save("Date_Jumper_Spring", poly_to_solid(LineString([(3.7, 7.9), (2.6, 8.8), (1.3, 9.1)]).buffer(0.10), -0.600, 0.110), "blued_steel")
    # 24-hour wheel (103-A16, official parts list!) — clear of hour wheel!
    save("Dial_24Hour_Wheel_103", poly_to_solid(gear_poly(4.55, 3.65, 1.50, 24, 0, 0.45), -0.460, 0.140), "warm_brass")

    # Motion Works: Cannon Pinion (028-A16), Hour Wheel (075-A51), Minute Wheel (072-998), Setting Wheel (076-751)
    save("Dial_Hour_Wheel", poly_to_solid(gear_poly(0, 0, 2.45, 32, 0, HAND_HOUR_PIPE_R), -0.480, 0.160), "warm_brass")
    save("Dial_Minute_Wheel", poly_to_solid(gear_poly(-3.45, -1.90, 1.85, 30, 0, 0.48), -0.300, 0.160), "warm_brass")
    save("Dial_Setting_Wheel_076", poly_to_solid(gear_poly(-5.85, -2.05, 1.25, 20, 0, 0.36), -0.300, 0.160), "polished_steel")
    # Dial-side keyless: PUSH-BUTTON DETENT Setting Lever (067-995 + pin 906-A12), Yoke (071-995), Spring (077-996)
    # NO fake Setting_Lever_Screw_6 — Miyota 9015 has a push-button detent!
    sl_poly = LineString([(-8.10, -2.35), (-7.25, 0.0), (-4.70, 0.55)]).buffer(0.46)
    save("Keyless_Setting_Lever_067", poly_to_solid(sl_poly, -0.460, 0.160), "polished_steel")
    post("Keyless_Setting_Lever_Pin_906", -8.10, -2.35, -0.460, -0.140, 0.28)
    save("Keyless_Setting_Lever_Spring_077", poly_to_solid(LineString([(-8.90, -1.80), (-7.80, -3.10), (-6.00, -3.35)]).buffer(0.11), -0.460, 0.120), "blued_steel")
    yoke_poly = LineString([(-6.90, 2.25), (-8.50, 0.90), (-8.10, -0.10)]).buffer(0.40)
    save("Keyless_Yoke_071", poly_to_solid(yoke_poly, -0.460, 0.160), "polished_steel")

    # Hand pipes & hands matching 901500C0 exact heights & diameters!
    # Hour pipe top = DIAL_SEAT_Z - 1.200 = -2.000; Minute tip = -2.450; Seconds tip = -2.900
    save("Dial_Hour_Pipe", poly_to_solid(Point(0, 0).buffer(HAND_HOUR_PIPE_R).difference(Point(0, 0).buffer(HAND_MIN_PIPE_R + 0.03)), DIAL_SEAT_Z - HAND_HOUR_TOP_OVER_SEAT, HAND_HOUR_TOP_OVER_SEAT - 0.10), "warm_brass")
    save("Dial_Cannon_Pinion", poly_to_solid(Point(0, 0).buffer(HAND_MIN_PIPE_R).difference(Point(0, 0).buffer(HAND_SEC_POST_R + 0.04)), DIAL_SEAT_Z - HAND_MIN_TOP_OVER_SEAT, HAND_MIN_TOP_OVER_SEAT - 0.05), "polished_steel")
    post("Dial_Seconds_Post", 0, 0, DIAL_SEAT_Z - HAND_SEC_TOP_OVER_SEAT, 0.000, HAND_SEC_POST_R, "polished_steel")

    save("Hands_Hour", poly_to_solid(hand_poly(7.1, 0.50, 0.14, 150), DIAL_SEAT_Z - HAND_HOUR_TOP_OVER_SEAT, 0.11), "polished_steel")
    save("Hands_Minute", poly_to_solid(hand_poly(10.1, 0.38, 0.10, 32), DIAL_SEAT_Z - HAND_MIN_TOP_OVER_SEAT, 0.11), "polished_steel")
    save("Hands_Seconds", poly_to_solid(hand_poly(10.9, 0.17, 0.06, -38), DIAL_SEAT_Z - HAND_SEC_TOP_OVER_SEAT, 0.09), "warm_brass")

    # Side-edge Dial Fixing Screws (929-808 ×2, thread S0.6, DS1/DS2 from 901500C0!)
    # Seated flush inside mainplate outer perimeter at Z = DIAL_SEAT_Z + 1.180 = +0.380 mm
    for idx, ang_deg in enumerate((17.22, 180.0 - 21.76), start=1):
        rd = math.radians(ang_deg)
        sx, sy = (R_MP - 0.72) * math.cos(rd), (R_MP - 0.72) * math.sin(rd)
        with BuildPart() as ds:
            with Locations([(sx, sy, DIAL_SEAT_Z + 1.180)]):
                Cylinder(radius=0.30, height=0.65, rotation=(0, 90, ang_deg), align=(Align.CENTER, Align.CENTER, Align.CENTER))
        save(f"Dial_Fix_Screw_929_808_{idx}", ds.part, "polished_steel")

    with open(os.path.join(out_dir, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"WROTE {len(manifest)} MIYOTA 9015 STL PARTS -> {out_dir}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    args = parser.parse_args()
    build_all(args.out_dir)


if __name__ == "__main__":
    main()

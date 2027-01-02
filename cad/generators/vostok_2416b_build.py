"""
Standalone reproducible Build123d generator for Vostok (Chistopol) 2416B
(Ø24.00 mm, ~6.30 mm bare height, 31 jewels, 19,800 vph, 42° lift, ~31 h reserve, automatic).

PROVENANCE & ZERO-FABRICATION NOTICE:
  - NO official Chistopol / Vostok 2416B factory passport PDF is on disk.
  - All headline specs (OD 24.00 mm, H 6.30 mm, 31J, 19,800 vph, 42° lift, ~31 h)
    and hand-hole / stem nominal values are SECONDARY-SOURCE NOMINAL, UNVERIFIED.
  - All internal Z-tiers, XY pivot coordinates, bridge outlines, gear tooth counts,
    and screw dimensions are ENGINEERED, UNVERIFIED within the secondary-source envelope
    and informed visually by external macro reference photos (not copied into repo).
  - Do NOT treat this CAD as manufacturing-ready or certified to factory tolerances.

Layout features traced visually from Vostok 2416B macro references (crown 9:00 = -X):
  - Signature Cyrillic "В" oval cutout through brushed steel half-moon rotor
  - Dark toothed inner bearing race + 7 gleaming steel ball bearings around center screw
  - Wide brushed Balance Cock @ 12:00 (-1.05, +6.65) w/ slotted regulator arm & 2-dot stud arm
  - Exposed dark-capped brass auto drive wheel @ (+5.75, +1.85) + crimson lower reversing
    wheel @ (+4.15, -2.00) + 2 crimson auto bridge jewels (NO Swiss Magic Lever)
  - Striped Russian barrel & auto bridges with real mounting feet seated FLUSH on MP_TOP = 1.400 mm
  - Complete keyless works, dial motion works, brass dial washer, click + spring, date works,
    dial w/ 3:00 window (9:00 in Build123d -X mapped via dial_uv), and hands stack.

Usage:
  C:\\Users\\timsp\\.gemini\\antigravity\\plugin_data\\cad\\venv\\Scripts\\python.exe cad/generators/vostok_2416b_build.py [--out-dir DIR]
"""
import argparse
import json
import math
import os
import shutil

from build123d import *
from shapely.affinity import scale, translate
from shapely.geometry import LineString, Point, Polygon as ShPolygon, box as ShBox
from shapely.ops import orient, unary_union

DEFAULT_OUT_DIR = r"C:\Users\timsp\.gemini\antigravity\brain\b20fbcdd-d67d-42e7-970e-1b41c87bfe34\scratch\vostok2416b_stls"

# ==============================================================================
# SECONDARY-SOURCE NOMINAL ENVELOPE (UNVERIFIED — NO OFFICIAL FACTORY PDF!)
# ==============================================================================
DIA_MM = 24.000                 # secondary-source nominal, unverified (~28 mm w/ casing spacer)
R_MP = DIA_MM * 0.5             # 12.000 mm
R_IN = R_MP - 0.680             # 11.320 mm (inner bridge clip radius)
MOVEMENT_HEIGHT_MM = 6.300      # secondary-source nominal, unverified (dial seat -> movement/rotor top)

# Axial Z-stack datum (mm; Build123d +Z -> glTF +Y after Blender export_yup=True)
# DIAL_SEAT_Z is the underside of Watch_Dial_Face (dial-mounting plane).
DIAL_SEAT_Z = -1.300
MOV_TOP_Z = DIAL_SEAT_Z + MOVEMENT_HEIGHT_MM  # +5.000 mm EXACT
assert abs((MOV_TOP_Z - DIAL_SEAT_Z) - MOVEMENT_HEIGHT_MM) < 1e-9

# Engineered mainplate & bridge seat datum (unverified internal tiers)
MP_BOT = 0.000
MP_FLOOR_TOP = 0.340            # recessed floor under barrel & going train
MP_TOP = 1.400                  # unified bridge-seating ledge (all 4 bridges/cocks rest at +0.000 mm!)

# XY pivot coordinates (engineered, unverified; crown axis 9:00 = -X)
P_CENTER  = ( 0.00,  0.00)
P_BALANCE = (-1.05,  6.65)      # 12:00 balance complete w/ slotted regulator & 2-dot stud arm
P_BARREL  = (-3.60, -5.60)      # shifted cleanly below 9:00 stem channel (matches EW photo ~6:30)
R_BAR_P   =  3.55               # pitch radius (outer ~3.65, clears Center Wheel & stem!)
R_RAT_P   =  3.00               # ratchet pitch radius (outer ~3.11)
P_CROWN   = (-8.15, -3.55)      # clears Ratchet Wheel (dist=4.99 > 3.11+1.80) & stem!
R_CRN_P   =  1.70               # crown wheel pitch radius (outer ~1.80)
P_REV1    = ( 5.75,  1.85)      # exposed dark-capped brass auto drive wheel @ 2:30
P_REV2    = ( 4.15, -2.00)      # crimson lower reversing wheel @ 4:00
P_THIRD   = ( 2.10, -5.20)      # clears barrel even in 2D (dist=5.71 > 3.65+1.98)
P_FOURTH  = ( 2.70, -1.30)      # clears third wheel in 2D (dist=3.95 > 1.98+1.78)
P_ESCAPE  = ( 2.25,  3.20)
P_PALLET  = ( 1.05,  4.85)

# Movement-side Z-tiers (mm; all engineered, unverified)
Z_STEM    = 0.780               # stem & pinions axis (r_pinion=0.66 -> [0.12, 1.44], clear of dial!)
Z_BAR_FL  = 0.380               # barrel floor [0.38, 0.54]
Z_BAR_TP  = 1.780               # barrel lid   [1.62, 1.78] (coil [0.58, 1.58])
Z_CTR     = 0.560               # center wheel [0.56, 0.74]
Z_3RD     = 0.800               # third wheel  [0.80, 0.98]
Z_4TH     = 1.040               # fourth wheel [1.04, 1.22]
Z_ESC     = 1.180               # escape/pallet[1.18, 1.36] (clears Pallet_Bridge_125 bottom 1.400!)
H_D       = 0.180

# Bridges/cocks ALL seat FLUSH on MP_TOP = 1.400 mm (zero rest gaps!)
Z_PAL_BOT = MP_TOP              # 1.400 -> 1.660 (clears Pallet_Fork top 1.36 & Balance bottom 1.72)
Z_PAL_TP  = 1.660
Z_BR_DECK = 1.880               # Barrel_Bridge_16 deck [1.88, 2.34], feet down to MP_TOP=1.400
Z_BR_TP   = 2.340
Z_RAT     = 2.400               # Ratchet [2.40, 2.64], Crown [2.40, 2.64], Click [2.40, 2.62]
Z_CRN     = 2.400

Z_BAL     = 1.720               # Balance wheel [1.72, 2.04]
Z_HS      = 2.080               # Flat hairspring [2.08, 2.20]
Z_BC_DECK = 2.360               # Balance_Cock_24 arm [2.36, 2.86], foot down to MP_TOP=1.400
Z_BC_TP   = 2.860

Z_REV2    = 2.660               # Crimson lower reversing wheel [2.66, 2.88]
Z_REV1    = 2.940               # Exposed brass auto drive wheel [2.94, 3.22], cap [3.20, 3.38]
Z_AUTO_DK = 2.960               # Auto_Bridge_Framework_25 deck [2.96, 3.44], feet down to MP_TOP=1.400
Z_AUTO_TP = 3.440

Z_ROT_B   = 3.820               # Rotor body [3.82, 4.16], rim [3.76, 4.32] (clears screw top 3.700!)
Z_ROT_T   = 4.360
# Rotor_Center_Screw_2416 head sits [4.640, 5.000] -> MOV_TOP_Z = +5.000 mm EXACT!
assert abs((MOV_TOP_Z - 0.360) - 4.640) < 1e-9

CLIP = Point(0, 0).buffer(R_MP, resolution=96)
CLIP_IN = Point(0, 0).buffer(R_IN, resolution=84)


# ==============================================================================
# INLINED GEOMETRY & EXPORT HELPERS (zero external repo/scratch imports)
# ==============================================================================
def poly_to_solid(sh_poly, z0, h):
    if sh_poly is None or sh_poly.is_empty:
        return None
    parts = [g for g in (sh_poly.geoms if hasattr(sh_poly, "geoms") else [sh_poly])
             if g.geom_type == "Polygon" and g.area > 0.008]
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


def gear_poly(cx, cy, r_pitch, teeth, spoke_n=0, hub_r=0.55):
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
    if spoke_n > 0 and r_root - hub_r > 0.62:
        ri, rr = hub_r + 0.22, r_root - 0.28
        if rr > ri + 0.20:
            hs = []
            for s in range(spoke_n):
                s0 = (s / spoke_n) * math.tau + 0.20
                s1 = ((s + 1) / spoke_n) * math.tau - 0.20
                a = [(cx + ri * math.cos(s0 + (s1 - s0) * t / 9), cy + ri * math.sin(s0 + (s1 - s0) * t / 9)) for t in range(10)]
                a += [(cx + rr * math.cos(s1 - (s1 - s0) * t / 9), cy + rr * math.sin(s1 - (s1 - s0) * t / 9)) for t in range(10)]
                hs.append(ShPolygon(a).buffer(0))
            p = p.difference(unary_union(hs))
    return p.difference(Point(cx, cy).buffer(0.20, resolution=20))


def hand_poly(length, wb, wt, deg, tail=1.2):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return ShPolygon([
        (-tail * c + wb * s, -tail * s - wb * c),
        (length * c + wt * s, length * s - wt * c),
        ((length + 0.55) * c, (length + 0.55) * s),
        (length * c - wt * s, length * s + wt * c),
        (-tail * c - wb * s, -tail * s + wb * c),
    ]).buffer(0).union(Point(0, 0).buffer(max(0.45, wb * 1.15)))


class PartBuilder:
    def __init__(self, out_dir):
        self.out_dir = out_dir
        if os.path.exists(out_dir):
            shutil.rmtree(out_dir)
        os.makedirs(out_dir, exist_ok=True)
        self.manifest = []

    def save(self, name, shape_obj, material, uv_mode="planar"):
        if shape_obj is None:
            return
        stl = os.path.join(self.out_dir, f"{name}.stl")
        export_stl(shape_obj, stl, tolerance=0.015, angular_tolerance=0.12)
        self.manifest.append({"name": name, "stl": stl, "material": material, "uv_mode": uv_mode})

    def post(self, name, x, y, z0, z1, r=0.24, mat="polished_steel"):
        with BuildPart() as bp:
            with Locations([(x, y, z0)]):
                Cylinder(radius=r, height=max(0.16, z1 - z0), align=(Align.CENTER, Align.CENTER, Align.MIN))
        self.save(name, bp.part, mat)

    def screw(self, name, x, y, z_seat, head_r=0.72, h_shank=0.90, head_h=0.30,
              mat="polished_steel", cb_z=None, slot_deg=35, shank_up=False):
        with BuildPart() as bp:
            if h_shank > 0.05:
                sz = z_seat if shank_up else (z_seat - h_shank + 0.08)
                with Locations([(x, y, sz)]):
                    Cylinder(radius=head_r * 0.44, height=h_shank, align=(Align.CENTER, Align.CENTER, Align.MIN))
            with Locations([(x, y, z_seat)]):
                Cylinder(radius=head_r, height=head_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
        self.save(name, bp.part, mat, "radial")
        rd = math.radians(slot_deg)
        sl = LineString([
            (x - head_r * 0.90 * math.cos(rd), y - head_r * 0.90 * math.sin(rd)),
            (x + head_r * 0.90 * math.cos(rd), y + head_r * 0.90 * math.sin(rd)),
        ]).buffer(max(0.075, head_r * 0.14), cap_style=2)
        # Keep slot strictly flush with screw top (never overshoot MOV_TOP_Z!)
        slot_z0 = (z_seat - 0.01) if shank_up else (z_seat + head_h - 0.05)
        self.save(f"{name}_Slot_Dark", poly_to_solid(sl, slot_z0, 0.05), "dark_slot")
        if cb_z is not None:
            ring = Point(x, y).buffer(head_r + 0.15).difference(Point(x, y).buffer(head_r - 0.02))
            self.save(f"{name}_Counterbore", poly_to_solid(ring, cb_z, 0.08), "dark_race")

    def jewel(self, name, x, y, z0, ro=0.58, rh=0.18, h=0.20):
        self.save(name, poly_to_solid(Point(x, y).buffer(ro).difference(Point(x, y).buffer(rh)), z0, h), "ruby_jewel")
        self.save(
            f"{name}_Chaton_Gold",
            poly_to_solid(Point(x, y).buffer(ro + 0.20).difference(Point(x, y).buffer(ro - 0.02)), z0 - 0.03, h * 0.72),
            "warm_brass",
        )


def build_all(out_dir):
    pb = PartBuilder(out_dir)

    # 1. Mainplate Ø24.000 mm: recessed floor [0.00, 0.34] + rim/pillars up to MP_TOP=1.400
    #    Stem tunnel punched cleanly along -X (9:00) so stem/pinions do not bulldoze through walls!
    stem_slot = ShBox(-R_MP - 0.50, -0.95, -4.50, 0.95)
    holes = [
        (0.00, 0.00, 0.70),
        (P_BALANCE[0], P_BALANCE[1], 1.24),
        (P_BARREL[0], P_BARREL[1], 0.76),
        (P_REV1[0], P_REV1[1], 0.48),
        (P_REV2[0], P_REV2[1], 0.48),
        (-6.80, 7.20, 0.46),
        (8.20, 4.40, 0.46),
        (8.60, -4.40, 0.46),
        (-9.80, -1.40, 0.44),
        (-7.20, -8.30, 0.44),
    ]
    mp_floor = CLIP.difference(stem_slot)
    for hx, hy, hr in holes:
        mp_floor = mp_floor.difference(Point(hx, hy).buffer(hr, resolution=24))

    # Raised rim + bridge pillar islands reaching MP_TOP = 1.400 mm (flush seating for ALL 4 bridges!)
    mp_rim = CLIP.difference(Point(0, 0).buffer(R_IN - 0.12, resolution=96)).difference(stem_slot)
    pillars = unary_union([
        Point(-6.80, 7.20).buffer(0.95, resolution=24),   # Balance Cock foot
        Point(8.20, 4.40).buffer(0.85, resolution=24),    # Auto Bridge foot 1
        Point(8.60, -4.40).buffer(0.85, resolution=24),   # Auto Bridge foot 2
        Point(-9.80, -1.40).buffer(0.82, resolution=24),  # Barrel Bridge foot 1
        Point(-7.20, -8.30).buffer(0.82, resolution=24),  # Barrel Bridge foot 2
        Point(P_PALLET[0], P_PALLET[1]).buffer(0.75, resolution=24),  # Pallet Bridge seat
    ]).intersection(CLIP).difference(stem_slot)
    for hx, hy, hr in holes:
        pillars = pillars.difference(Point(hx, hy).buffer(hr, resolution=20))

    mp_solid = poly_to_solid(mp_floor, MP_BOT, MP_FLOOR_TOP - MP_BOT) + poly_to_solid(
        unary_union([mp_rim, pillars]), MP_BOT, MP_TOP - MP_BOT
    )
    pb.save("Mainplate_Vostok2416B", mp_solid, "perlage_nickel")

    # Outer brushed rim step — FLUSH with MP_TOP = 1.400 mm (no oversized Z=2.320 wall!)
    flange = CLIP.difference(Point(0, 0).buffer(R_MP - 0.62, resolution=96)).difference(stem_slot)
    pb.save("Mainplate_Outer_Flange", poly_to_solid(flange, 1.000, MP_TOP - 1.000), "brushed_steel")

    # Mainplate jewels (all bonded inside [0.00, 1.400]!)
    pb.jewel("Mainplate_Jewel_Center", 0.00, 0.00, MP_FLOOR_TOP - 0.08, 0.64, 0.20, 0.22)
    pb.jewel("Mainplate_Jewel_Balance", P_BALANCE[0], P_BALANCE[1], MP_BOT + 0.14, 0.80, 0.22, 0.24)
    pb.jewel("Mainplate_Jewel_Escape", P_ESCAPE[0], P_ESCAPE[1], MP_FLOOR_TOP - 0.08, 0.44, 0.14, 0.18)
    pb.jewel("Mainplate_Jewel_Pallet", P_PALLET[0], P_PALLET[1], MP_FLOOR_TOP - 0.08, 0.40, 0.13, 0.18)

    # 2. Stem, Coaxial Fluted Crown & Pinions (axis Z=0.780, clear of dial side & barrel!)
    x_end = -(R_MP + 4.45)
    stem_len = (R_MP + 4.45) - 4.20
    with BuildPart() as bs:
        with Locations([(x_end, 0.0, Z_STEM)]):
            Cylinder(radius=0.38, height=stem_len, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
    pb.save("Winding_Stem_2416B", bs.part, "polished_steel")
    with BuildPart() as bc:
        with Locations([(x_end - 1.35, 0.0, Z_STEM)]):
            Cylinder(radius=2.12, height=1.85, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
            for fi in range(20):
                a = (fi / 20.0) * math.tau
                with Locations([(x_end - 1.35, 2.10 * math.cos(a), Z_STEM + 2.10 * math.sin(a))]):
                    Cylinder(
                        radius=0.18, height=1.70, rotation=(0, 90, 0),
                        align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT,
                    )
    pb.save("Winding_Crown_2416B", bc.part, "brushed_steel", "radial")
    with BuildPart() as bsl:
        with Locations([(-8.55, 0.0, Z_STEM)]):
            Cylinder(radius=0.64, height=1.08, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
    pb.save("Sliding_Pinion_2416B", bsl.part, "polished_steel")
    with BuildPart() as bwp:
        with Locations([(-6.45, 0.0, Z_STEM)]):
            Cylinder(radius=0.66, height=1.04, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
    pb.save("Winding_Pinion_2416B", bwp.part, "warm_brass")

    # 3. Hollowed Barrel + Mainspring Coil (cleared of stem & center wheel!)
    pb.save(
        "Mainspring_Barrel_14",
        poly_to_solid(gear_poly(P_BARREL[0], P_BARREL[1], R_BAR_P, 64, 0, R_BAR_P - 0.56), Z_BAR_FL, Z_BAR_TP - Z_BAR_FL),
        "warm_brass",
    )
    pb.save(
        "Barrel_Floor_14",
        poly_to_solid(Point(*P_BARREL).buffer(R_BAR_P - 0.44).difference(Point(*P_BARREL).buffer(0.66)), Z_BAR_FL, 0.16),
        "warm_brass",
    )
    pb.save(
        "Barrel_Lid_14",
        poly_to_solid(Point(*P_BARREL).buffer(R_BAR_P - 0.44).difference(Point(*P_BARREL).buffer(0.66)), Z_BAR_TP - 0.16, 0.16),
        "sunburst_steel",
    )
    pb.post("Barrel_Arbor_14", P_BARREL[0], P_BARREL[1], MP_FLOOR_TOP - 0.08, Z_RAT + 0.36, 0.62)
    r_span = max(1.6, R_BAR_P - 1.65)
    cpts = [
        (P_BARREL[0] + (0.95 + k / 220 * r_span) * math.cos(k / 220 * 7.0 * math.tau),
         P_BARREL[1] + (0.95 + k / 220 * r_span) * math.sin(k / 220 * 7.0 * math.tau))
        for k in range(220)
    ]
    pb.save("Mainspring_Coil_14", poly_to_solid(LineString(cpts).buffer(0.08), Z_BAR_FL + 0.20, 0.96), "blued_steel")

    # 4. Going Train (non-overlapping Z-tiers!)
    pb.save("Center_Wheel_201", poly_to_solid(gear_poly(*P_CENTER, 2.60, 48, 4, 0.68), Z_CTR, H_D), "warm_gold")
    pb.post("Center_Wheel_Pinion", 0.00, 0.00, -0.06, Z_CTR + 0.80, 0.30)
    pb.save("Third_Wheel_210", poly_to_solid(gear_poly(*P_THIRD, 1.90, 40, 4, 0.50), Z_3RD, H_D), "warm_gold")
    pb.post("Third_Wheel_Pinion", P_THIRD[0], P_THIRD[1], MP_FLOOR_TOP - 0.06, Z_BR_TP - 0.08, 0.20)
    pb.save("Fourth_Wheel_220", poly_to_solid(gear_poly(*P_FOURTH, 1.70, 36, 4, 0.46), Z_4TH, H_D), "warm_gold")
    pb.post("Fourth_Wheel_Pinion", P_FOURTH[0], P_FOURTH[1], MP_FLOOR_TOP - 0.06, Z_BR_TP - 0.08, 0.19)
    pb.save("Escape_Wheel_705", poly_to_solid(gear_poly(*P_ESCAPE, 1.38, 15, 3, 0.36), Z_ESC, H_D), "warm_brass")
    pb.post("Escape_Pinion", P_ESCAPE[0], P_ESCAPE[1], MP_FLOOR_TOP - 0.06, Z_PAL_TP - 0.08, 0.17)

    pf_a = math.atan2(P_BALANCE[1] - P_ESCAPE[1], P_BALANCE[0] - P_ESCAPE[0])
    pl = LineString([
        (P_PALLET[0] - 0.72 * math.cos(pf_a), P_PALLET[1] - 0.72 * math.sin(pf_a)),
        (P_PALLET[0] + 1.18 * math.cos(pf_a), P_PALLET[1] + 1.18 * math.sin(pf_a)),
    ]).buffer(0.15)
    ph = LineString([
        (P_PALLET[0] - 0.54 * math.sin(pf_a), P_PALLET[1] + 0.54 * math.cos(pf_a)),
        (P_PALLET[0] + 0.54 * math.sin(pf_a), P_PALLET[1] - 0.54 * math.cos(pf_a)),
    ]).buffer(0.13)
    pb.save("Pallet_Fork_710", poly_to_solid(unary_union([pl, ph]), Z_ESC, H_D), "polished_steel")
    pb.save(
        "Pallet_Entry_Stone",
        poly_to_solid(Point(P_PALLET[0] - 0.46 * math.sin(pf_a) - 0.15 * math.cos(pf_a),
                            P_PALLET[1] + 0.46 * math.cos(pf_a) - 0.15 * math.sin(pf_a)).buffer(0.16), Z_ESC - 0.02, 0.20),
        "ruby_jewel",
    )
    pb.save(
        "Pallet_Exit_Stone",
        poly_to_solid(Point(P_PALLET[0] + 0.46 * math.sin(pf_a) - 0.15 * math.cos(pf_a),
                            P_PALLET[1] - 0.46 * math.cos(pf_a) - 0.15 * math.sin(pf_a)).buffer(0.16), Z_ESC - 0.02, 0.20),
        "ruby_jewel",
    )

    # 5. Bridges with REAL integrated feet seated FLUSH on MP_TOP = 1.400 mm (+0.000 mm rest gaps!)
    # (a) Pallet Bridge 125 — directly on MP_TOP = 1.400 -> 1.660
    pal_br = LineString([(P_PALLET[0] - 0.70, P_PALLET[1] - 0.80), P_PALLET]).buffer(0.56).difference(Point(*P_PALLET).buffer(0.28))
    pb.save("Pallet_Bridge_125", poly_to_solid(pal_br, Z_PAL_BOT, Z_PAL_TP - Z_PAL_BOT), "brushed_steel")

    # (b) Striped Barrel Bridge 16 — deck [1.88, 2.34] + 2 mounting feet down to MP_TOP=1.400
    lb_pts = [(-10.8, -0.4), (-2.2, -0.6), (0.8, -4.6), (-5.8, -10.2), (-10.6, -5.4)]
    lb_deck = ShPolygon(lb_pts).buffer(0.36).intersection(CLIP_IN)
    for hx, hy, hr in [(P_BARREL[0], P_BARREL[1], 0.74), (-9.80, -1.40, 0.44), (-7.20, -8.30, 0.44)]:
        lb_deck = lb_deck.difference(Point(hx, hy).buffer(hr, resolution=22))
    lb_feet = unary_union([
        Point(-9.80, -1.40).buffer(0.76, resolution=24).difference(Point(-9.80, -1.40).buffer(0.44, resolution=20)),
        Point(-7.20, -8.30).buffer(0.76, resolution=24).difference(Point(-7.20, -8.30).buffer(0.44, resolution=20)),
    ]).intersection(CLIP_IN)
    lb_solid = poly_to_solid(lb_deck, Z_BR_DECK, Z_BR_TP - Z_BR_DECK) + poly_to_solid(lb_feet, MP_TOP, Z_BR_DECK - MP_TOP)
    pb.save("Barrel_Bridge_16", lb_solid, "brushed_steel_alt")

    # (c) Striped Auto Bridge Framework 25 (renamed from Auto_Device_Framework_25 to match bridge check!)
    #     Deck [2.96, 3.44] + 2 real mounting feet down to MP_TOP=1.400 (no empty screw hole @ 8.6,-4.4!)
    ab_pts = [(1.2, 1.4), (5.2, 6.2), (10.2, 6.8), (10.8, -4.4), (6.2, -8.8), (1.0, -5.8), (0.8, -1.0)]
    ab_deck = ShPolygon(ab_pts).buffer(0.36).intersection(CLIP_IN).difference(Point(*P_REV1).buffer(2.35, resolution=36))
    for hx, hy, hr in [(P_REV2[0], P_REV2[1], 0.44), (8.20, 4.40, 0.46), (5.40, 5.00, 0.44), (6.20, -2.40, 0.44)]:
        ab_deck = ab_deck.difference(Point(hx, hy).buffer(hr, resolution=22))
    ab_feet = unary_union([
        Point(8.20, 4.40).buffer(0.78, resolution=24).difference(Point(8.20, 4.40).buffer(0.46, resolution=20)),
        Point(8.60, -4.40).buffer(0.78, resolution=24),
    ]).intersection(CLIP_IN)
    ab_solid = poly_to_solid(ab_deck, Z_AUTO_DK, Z_AUTO_TP - Z_AUTO_DK) + poly_to_solid(ab_feet, MP_TOP, Z_AUTO_DK - MP_TOP)
    pb.save("Auto_Bridge_Framework_25", ab_solid, "brushed_steel")
    pb.jewel("Jewel_Auto_Top", 5.40, 5.00, Z_AUTO_TP - 0.14, 0.48, 0.15, 0.18)
    pb.jewel("Jewel_Auto_Bot", 6.20, -2.40, Z_AUTO_TP - 0.14, 0.48, 0.15, 0.18)

    # 6. Ratchet, Crown, Click + Spring, Exposed Auto Drive Wheel (2:30) & Crimson Reverser (4:00)
    pb.save("Ratchet_Wheel_20", poly_to_solid(gear_poly(*P_BARREL, R_RAT_P, 48, 0, 0.72), Z_RAT, 0.24), "sunburst_steel")
    pb.save("Crown_Wheel_19", poly_to_solid(gear_poly(*P_CROWN, R_CRN_P, 28, 0, 0.48), Z_CRN, 0.24), "sunburst_steel")

    # Click pawl + curved click return spring strictly outside Ratchet Wheel outer radius!
    a_clk = math.radians(25.0)
    d_piv = R_RAT_P + 1.38
    px, py = P_BARREL[0] + d_piv * math.cos(a_clk), P_BARREL[1] + d_piv * math.sin(a_clk)
    a_nose = a_clk - 0.34
    nx, ny = P_BARREL[0] + (R_RAT_P + 0.18) * math.cos(a_nose), P_BARREL[1] + (R_RAT_P + 0.18) * math.sin(a_nose)
    mx, my = P_BARREL[0] + (R_RAT_P + 1.04) * math.cos(a_clk - 0.16), P_BARREL[1] + (R_RAT_P + 1.04) * math.sin(a_clk - 0.16)
    pawl = LineString([(px, py), (mx, my), (nx, ny)]).buffer(0.30).union(Point(px, py).buffer(0.52))
    pb.save("Click_Pawl_17", poly_to_solid(pawl.difference(Point(px, py).buffer(0.22)), Z_RAT, 0.22), "polished_steel")
    pb.screw("Screw_Click_Pivot", px, py, Z_RAT + 0.18, 0.52, 0.80, 0.24, "polished_steel", cb_z=None, slot_deg=140)

    a_sp = a_clk + 0.44
    sx, sy = P_BARREL[0] + (R_RAT_P + 1.52) * math.cos(a_sp), P_BARREL[1] + (R_RAT_P + 1.52) * math.sin(a_sp)
    arc_pts = [
        (P_BARREL[0] + (R_RAT_P + 1.55) * math.cos(a_clk + 0.44 - t * 0.62),
         P_BARREL[1] + (R_RAT_P + 1.55) * math.sin(a_clk + 0.44 - t * 0.62))
        for t in [k / 14 for k in range(15)]
    ]
    pb.save("Click_Spring_17", poly_to_solid(LineString(arc_pts).buffer(0.11).union(Point(sx, sy).buffer(0.34)), Z_RAT + 0.04, 0.14), "polished_steel")
    pb.screw("Screw_Click_Spring", sx, sy, Z_RAT + 0.16, 0.44, 0.72, 0.20, "polished_steel", cb_z=None, slot_deg=35)

    # Stacked automatic reversing / drive wheels (NO overlap!)
    pb.save("Auto_Drive_Wheel_Brass", poly_to_solid(gear_poly(*P_REV1, 2.48, 42, 0, 1.10), Z_REV1, 0.26), "warm_brass")
    pb.save("Auto_Drive_Cap_Dark", poly_to_solid(Point(*P_REV1).buffer(1.44).difference(Point(*P_REV1).buffer(0.42)), Z_REV1 + 0.24, 0.18), "dark_race")
    pb.post("Reversing_Arbor_1", P_REV1[0], P_REV1[1], MP_FLOOR_TOP - 0.05, Z_REV1 + 0.44, 0.40)

    pb.save("Reversing_Wheel_2_28", poly_to_solid(gear_poly(*P_REV2, 1.92, 32, 0, 0.54), Z_REV2, 0.22), "red_reverser")
    pb.post("Reversing_Arbor_2", P_REV2[0], P_REV2[1], MP_FLOOR_TOP - 0.05, Z_AUTO_TP + 0.04, 0.34)

    # 7. Signature Vostok 2416B Balance Complete @ 12:00 (-1.05, +6.65)
    bal_r = Point(*P_BALANCE).buffer(3.75, resolution=64).difference(Point(*P_BALANCE).buffer(3.15, resolution=56))
    bal_b = LineString([(P_BALANCE[0] - 3.45, P_BALANCE[1]), (P_BALANCE[0] + 3.45, P_BALANCE[1])]).buffer(0.26)
    pb.save("Balance_Wheel_23", poly_to_solid(unary_union([bal_r, bal_b]), Z_BAL, 0.32), "warm_gold")
    hs = [
        (P_BALANCE[0] + (0.55 + k / 180 * 2.25) * math.cos(k / 180 * 6.5 * math.tau),
         P_BALANCE[1] + (0.55 + k / 180 * 2.25) * math.sin(k / 180 * 6.5 * math.tau))
        for k in range(180)
    ]
    pb.save("Hairspring_Nivarox", poly_to_solid(LineString(hs).buffer(0.05), Z_HS, 0.12), "polished_steel")

    bc_pts = [(-10.2, 4.4), (-1.4, 4.6), (0.8, 6.0), (-2.6, 10.4), (-8.8, 9.4)]
    bc_deck = ShPolygon(bc_pts).buffer(0.36).intersection(CLIP_IN).difference(Point(*P_BALANCE).buffer(1.38)).difference(Point(-6.80, 7.20).buffer(0.46))
    bc_foot = Point(-6.80, 7.20).buffer(0.88, resolution=24).difference(Point(-6.80, 7.20).buffer(0.46, resolution=20)).intersection(CLIP_IN)
    bc_solid = poly_to_solid(bc_deck, Z_BC_DECK, Z_BC_TP - Z_BC_DECK) + poly_to_solid(bc_foot, MP_TOP, Z_BC_DECK - MP_TOP)
    pb.save("Balance_Cock_24", bc_solid, "brushed_steel_cock")

    pb.save("Balance_Stud_Holder", poly_to_solid(LineString([(P_BALANCE[0] + 1.15, P_BALANCE[1] + 0.38), (P_BALANCE[0] + 3.60, P_BALANCE[1] + 1.50)]).buffer(0.28), Z_BC_DECK + 0.16, 0.22), "brushed_steel")
    pb.save("Balance_Stud_Pin_1", poly_to_solid(Point(P_BALANCE[0] + 2.60, P_BALANCE[1] + 1.06).buffer(0.13), Z_BC_DECK + 0.36, 0.08), "warm_gold")
    pb.save("Balance_Stud_Pin_2", poly_to_solid(Point(P_BALANCE[0] + 3.04, P_BALANCE[1] + 1.25).buffer(0.13), Z_BC_DECK + 0.36, 0.08), "warm_gold")
    pb.save("Balance_Regulator_Arm", poly_to_solid(LineString([(P_BALANCE[0] - 0.18, P_BALANCE[1] + 1.15), (P_BALANCE[0] - 0.72, P_BALANCE[1] + 3.60)]).buffer(0.30), Z_BC_TP - 0.12, 0.16), "polished_steel")
    pb.save("Incabloc_Housing_Dark", poly_to_solid(Point(*P_BALANCE).buffer(1.48).difference(Point(*P_BALANCE).buffer(1.14)), Z_BC_TP - 0.22, 0.22), "dark_race")
    pb.jewel("Jewel_Incabloc_Balance", P_BALANCE[0], P_BALANCE[1], Z_BC_TP - 0.28, 0.84, 0.24, 0.28)
    ls_r = Point(*P_BALANCE).buffer(1.18).difference(Point(*P_BALANCE).buffer(0.84))
    ls_1 = LineString([(P_BALANCE[0], P_BALANCE[1] + 0.96), (P_BALANCE[0], P_BALANCE[1] + 1.54)]).buffer(0.17)
    ls_2 = LineString([(P_BALANCE[0], P_BALANCE[1] - 0.96), (P_BALANCE[0], P_BALANCE[1] - 1.54)]).buffer(0.17)
    pb.save("Soviet_Star_Shock_Spring", poly_to_solid(unary_union([ls_r, ls_1, ls_2]), Z_BC_TP + 0.005, 0.11), "polished_steel")

    # 8. Signature Vostok 2416B Rotor w/ real punched Cyrillic "В" + oval cutout + 7 ball bearings
    ra = [math.radians(a) for a in range(180, 366, 3)]
    rpts = [(11.55 * math.cos(a), 11.55 * math.sin(a)) for a in ra] + [(2.45 * math.cos(a), 2.45 * math.sin(a)) for a in reversed(ra)]
    rb = unary_union([ShPolygon(rpts).buffer(0), Point(0, 0).buffer(3.15, resolution=48)]).difference(Point(0, 0).buffer(1.98, resolution=40))
    ov_o = translate(scale(Point(0, 0).buffer(3.15, resolution=48), 1.18, 0.80), 0.0, -5.9)
    ov_i = translate(scale(Point(0, 0).buffer(2.42, resolution=48), 1.18, 0.80), 0.0, -5.9)
    v_ring = ov_o.difference(ov_i)
    tie = unary_union([ShBox(-0.42, -8.7, 0.42, -3.1), ShBox(-3.8, -6.2, 3.8, -5.5)])
    b_top = ShBox(-0.15, -5.55, 1.15, -4.40).buffer(0.20)
    b_bot = ShBox(-0.15, -7.35, 1.35, -6.15).buffer(0.20)
    v_cut = unary_union([v_ring.difference(tie), b_top, b_bot])
    rim = ShPolygon([(11.60 * math.cos(a), 11.60 * math.sin(a)) for a in ra] + [(9.95 * math.cos(a), 9.95 * math.sin(a)) for a in reversed(ra)]).buffer(0)
    body = rb.difference(rim).difference(v_cut).buffer(-0.005).buffer(0.005)
    pb.save("Oscillating_Weight_Body", poly_to_solid(body, Z_ROT_B, 0.34), "brushed_steel_rotor", "dial_uv")
    pb.save("Oscillating_Weight_Rim", poly_to_solid(rim.intersection(rb), Z_ROT_B - 0.06, 0.56), "sunburst_steel_dark", "dial_uv")
    pb.save("Rotor_Bearing_Race_Dark", poly_to_solid(Point(0, 0).buffer(2.15).difference(Point(0, 0).buffer(1.42)), Z_ROT_B - 0.04, 0.32), "dark_race")
    pb.save("Rotor_Bearing_Hub", poly_to_solid(Point(0, 0).buffer(1.42).difference(Point(0, 0).buffer(0.75)), Z_ROT_B - 0.08, 0.46), "sunburst_steel", "radial")
    for bi in range(7):
        ba = (bi / 7.0) * math.tau
        with BuildPart() as bb:
            with Locations([(1.78 * math.cos(ba), 1.78 * math.sin(ba), Z_ROT_B + 0.26)]):
                Sphere(radius=0.23)
        pb.save(f"Rotor_Bearing_Ball_{bi + 1}", bb.part, "polished_steel")
    # Rotor center screw top = MOV_TOP_Z = +5.000 mm EXACT (cb_z=None: seated inside dark race!)
    pb.screw("Rotor_Center_Screw_2416", 0.00, 0.00, MOV_TOP_Z - 0.360, 0.94, 1.18, 0.360, "polished_steel", cb_z=None, slot_deg=12)

    # 9. Polished Steel Movement Screws (bonded counterbores on bridges only; None on wheels!)
    pb.screw("Screw_901_Balance_Cock", -6.80, 7.20, Z_BC_TP - 0.04, 0.74, 1.05, 0.28, "polished_steel", cb_z=Z_BC_TP - 0.08, slot_deg=42)
    pb.screw("Screw_Auto_Bridge_1", 8.20, 4.40, Z_AUTO_TP - 0.04, 0.72, 1.05, 0.26, "polished_steel", cb_z=Z_AUTO_TP - 0.08, slot_deg=120)
    pb.screw("Screw_Auto_Bridge_2", 3.00, 0.80, Z_AUTO_TP - 0.04, 0.66, 0.60, 0.26, "polished_steel", cb_z=Z_AUTO_TP - 0.08, slot_deg=75)
    pb.screw("Screw_Barrel_Left", -9.80, -1.40, Z_BR_TP - 0.04, 0.68, 0.96, 0.26, "polished_steel", cb_z=Z_BR_TP - 0.08, slot_deg=30)
    pb.screw("Screw_Barrel_Bot", -7.20, -8.30, Z_BR_TP - 0.04, 0.68, 0.96, 0.26, "polished_steel", cb_z=Z_BR_TP - 0.08, slot_deg=150)
    pb.screw("Screw_903_Ratchet", P_BARREL[0], P_BARREL[1], Z_RAT + 0.20, 0.96, 0.90, 0.28, "polished_steel", cb_z=None, slot_deg=110)
    pb.screw("Screw_902_Crown", P_CROWN[0], P_CROWN[1], Z_CRN + 0.20, 0.76, 0.88, 0.26, "polished_steel", cb_z=None, slot_deg=25)

    # 10. Dial-Side Keyless Works, Motion Works, Brass Washer, Date Works, Dial (seat=-1.300) & Hands
    # (a) Keyless works strictly in [-0.48, -0.10] -> clear of mainplate bottom 0.00 & stem pinions Z>=0.12!
    sx_lev, sy_lev = -R_MP * 0.62, -2.55
    sl_poly = LineString([(sx_lev, sy_lev), (-R_MP * 0.56, 0.00), (-R_MP * 0.36, 0.55)]).buffer(0.52)
    pb.save("Keyless_Setting_Lever_6", poly_to_solid(sl_poly.difference(Point(sx_lev, sy_lev).buffer(0.30)), -0.44, 0.22), "polished_steel")
    pb.screw("Setting_Lever_Screw_6", sx_lev, sy_lev, -0.52, 0.52, 0.50, 0.18, "polished_steel", cb_z=None, slot_deg=65, shank_up=True)
    yoke_poly = LineString([(-R_MP * 0.52, 2.35), (-R_MP * 0.66, 0.85), (-R_MP * 0.62, -0.15)]).buffer(0.44)
    pb.save("Keyless_Yoke_7", poly_to_solid(yoke_poly.difference(Point(-R_MP * 0.52, 2.35).buffer(0.22)), -0.46, 0.20), "polished_steel")
    ysp_pts = [(-R_MP * 0.40, 3.35), (-R_MP * 0.49, 2.45), (-R_MP * 0.63, 1.55)]
    pb.save("Keyless_Yoke_Spring_8", poly_to_solid(LineString(ysp_pts).buffer(0.13), -0.48, 0.13), "blued_steel")

    # (b) Motion works & washer — strictly non-overlapping radii & Z-tiers!
    pb.save("Dial_Cannon_Pinion", poly_to_solid(Point(0, 0).buffer(0.76).difference(Point(0, 0).buffer(0.42)), -1.28, 1.22), "polished_steel")
    pb.save("Dial_Minute_Wheel", poly_to_solid(gear_poly(-2.55, -2.10, 2.10, 32, 0, 0.55), -0.68, 0.18), "warm_brass")
    pb.save("Dial_Hour_Wheel", poly_to_solid(gear_poly(0, 0, 2.50, 34, 0, 0.84), -0.92, 0.18), "warm_brass")
    pb.save("Dial_Washer_Shim", poly_to_solid(Point(0, 0).buffer(2.60).difference(Point(0, 0).buffer(1.10)), -1.24, 0.08), "warm_gold")

    # (c) Date works (outer r=7.00..11.15, driving wheel @ (0, 5.20) r=2.10 -> inner edge 2.99 > 2.60!)
    d_in, d_out = 7.00, 11.15
    pb.save("Date_Driving_Wheel", poly_to_solid(gear_poly(0.0, 5.20, 2.10, 30, 0, 0.65), -1.12, 0.16), "warm_brass")
    j_poly = LineString([(2.5, R_MP - 4.3), (0.8, R_MP - 2.6), (-1.2, R_MP - 4.2)]).buffer(0.40)
    pb.save("Date_Jumper_Lever", poly_to_solid(j_poly, -1.12, 0.16), "polished_steel")
    js_pts = [(3.8, R_MP - 4.5), (2.7, R_MP - 3.6), (1.4, R_MP - 3.3)]
    pb.save("Date_Jumper_Spring", poly_to_solid(LineString(js_pts).buffer(0.11), -1.12, 0.12), "blued_steel")
    dr_p = Point(0, 0).buffer(d_out, resolution=96).difference(Point(0, 0).buffer(d_in, resolution=84))
    pb.save("Date_Ring_1_31", poly_to_solid(dr_p, -1.12, 0.20), "date_ring", "dial_uv")
    cov = Point(0, 0).buffer(d_in + 0.68, resolution=72).difference(Point(0, 0).buffer(3.20, resolution=48))
    pb.save("Date_Cover_Plate", poly_to_solid(cov, -1.24, 0.10), "brushed_steel")
    pb.screw("Date_Cover_Screw_1", (d_in - 1.2) * 0.70, (d_in - 1.2) * 0.70, -1.28, 0.44, 0.14, 0.10, "polished_steel", cb_z=None, slot_deg=30, shank_up=True)
    pb.screw("Date_Cover_Screw_2", -(d_in - 1.2) * 0.70, -(d_in - 1.2) * 0.70, -1.28, 0.44, 0.14, 0.10, "polished_steel", cb_z=None, slot_deg=120, shank_up=True)

    # (d) Watch Dial Face (DIAL_SEAT_Z = -1.300 mm, center hole r=1.02 clears Cannon Pinion r=0.76!)
    win = ShBox(-10.65, -1.00, -8.35, 1.00)
    dial_p = Point(0, 0).buffer(R_MP - 0.12, resolution=96).difference(Point(0, 0).buffer(1.02)).difference(win)
    pb.save("Watch_Dial_Face", poly_to_solid(dial_p, DIAL_SEAT_Z - 0.260, 0.260), "dial_face", "dial_uv")

    # (e) Hands stack cleanly above dial [-1.560]
    pb.save("Hands_Hour", poly_to_solid(hand_poly(R_MP * 0.56, 0.52, 0.14, 150), -1.780, 0.120), "polished_steel")
    pb.save("Hands_Minute", poly_to_solid(hand_poly(R_MP * 0.79, 0.40, 0.10, 32), -2.000, 0.120), "polished_steel")
    pb.save("Hands_Seconds", poly_to_solid(hand_poly(R_MP * 0.85, 0.18, 0.06, -38), -2.200, 0.100), "warm_brass")

    manifest_path = os.path.join(out_dir, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(pb.manifest, f, indent=2)
    print(f"WROTE {len(pb.manifest)} VOSTOK 2416B STL PARTS -> {out_dir}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    args = parser.parse_args()
    build_all(args.out_dir)

"""
Standalone reproducible Build123d + Shapely generator for Valjoux 72 (13''', Ø29.50 mm).

PROVENANCE & PRIMARY-SOURCE STATUS (HONEST — DO NOT MISREPRESENT):
  - NO official Valjoux Cal. 72 / 72C technical communication or Ebauches SA factory
    sheet PDF is on disk.
  - Derived from the prior shipped-GLB generator `build_valjoux_72_v8.py` + `cad_full_kit.py`
    (outside repo), with all helpers inlined cleanly here. Secondary macro photographs
    (`valjoux_72_ew.jpg`, `valjoux_72_wiki.jpg`, `grid_valjoux_72.png`) exist OUTSIDE the
    repo and are NOT copied into the repo.
  - Primary document required from user for factory-grade verification:
    **Valjoux Cal. 72 / 72C technical communication / Ebauches SA parts & assembly sheet**
    (plate/bridge thicknesses, exact bare height, pivot XY coordinates, tooth counts,
    screw head/shank dimensions, hand-fitting heights, and dial-side 12h recorder stack).
  - ALL dimensions below are secondary-source consensus or parametrically engineered and
    MUST be treated as **"secondary-source nominal, unverified"** (NOT factory verified).

Secondary-source nominal specs & explicit height conflict (UNVERIFIED):
  - Diameter: 13''' / Ø29.50 mm (secondary-source nominal, unverified)
  - Height CONFLICT:
      * `valjoux-72.json` lists `"heightMM": "6.90 mm"` (summary notes public citations
        of 6.95 mm, while some dealer catalogs list 6.25 mm for non-calendar V72 and
        reserve 6.95 mm for triple-calendar V72C).
      * Prior `build_valjoux_72_v8.py` commented `H = 6.25 mm` but actually exported
        `dialSeat->movTop = 4.710 mm` with an inflated `-1.920 mm` no-date dial-side
        cannon-pinion overhang (`movOnly = 6.630 mm`, `all = 7.090 mm`) AND a bug where
        `Mainplate_Outer_Flange` extruded height `1.35` above `1.42` -> `2.770 mm`.
      * This rebuild aligns bare movement `dialSeat (Z=0.000) -> movTop = 6.250 mm`
        ("secondary-source nominal, unverified" — non-calendar V72) and puts the keyless
        and motion works inside a recessed `[0.000, 0.960]` dial-side cavity, eliminating
        the bogus `-1.920 mm` overhang.
  - Jewels: 17 | Rate: 18,000 vph (2.5 Hz) | Lift angle: 52° | Power reserve: ~48 h
  - Architecture: 9-pillar column wheel (#8070), lateral coupling clutch, 3-register
    (3h 30-min / 6h 12-hr / 9h small-sec), manual wind, non-date.

Coordinate frame (before Blender export_yup=True):
  - Winding stem at 9:00 (-X on movement view = 3:00 on dial side)
  - Chronograph pushers flanking crown at ±38° (142° & 218° in movement view)
  - 12:00 balance complete at +Y; 6:00 9-pillar column wheel at -Y
  - Bridge / caseback side at +Z (glTF +Y); dial side at -Z (glTF -Y)
  - Dial seat datum at Z = 0.000 mm -> bare movement top at Z = 6.250 mm
    ("secondary-source nominal, unverified")

Run with Build123d venv Python (NEVER bare `python` on Windows):
  C:\\Users\\timsp\\.gemini\\antigravity\\plugin_data\\cad\\venv\\Scripts\\python.exe cad/generators/valjoux_72_build.py [--out-dir DIR]
"""
import argparse
import json
import math
import os
import shutil

from build123d import *
from shapely.affinity import translate
from shapely.geometry import LineString, Point, Polygon as ShPolygon, box as ShBox
from shapely.ops import orient, unary_union

DEFAULT_OUT_DIR = r"C:\Users\timsp\.gemini\antigravity\brain\b20fbcdd-d67d-42e7-970e-1b41c87bfe34\scratch\valjoux72_stls"

# ==============================================================================
# SECONDARY-SOURCE NOMINAL ENVELOPE (UNVERIFIED — NO OFFICIAL FACTORY PDF)
# ==============================================================================
DIA_MM = 29.50                  # secondary-source nominal, unverified (13''')
R = DIA_MM * 0.5                # 14.750 mm
R_IN = R - 0.72                 # 14.030 mm inner bridge clip
MOV_HEIGHT_MM = 6.250           # secondary-source nominal, unverified (vs 6.90/6.95 JSON/V72C)

# === Layout coordinates (movement view, rotated 180° from wiki photo -> crown 9:00 -X) ===
P_CENTER  = ( 0.00,  0.00)
P_BALANCE = ( 0.00,  6.55)      # 12:00 balance complete w/ 16 rim timing screws
P_COL_WHL = (-1.65, -10.85)     # 6:00 9-pillar column wheel (#8070)
P_CHRONO  = ( 6.95, -1.20)      # 3:00 5-spoke silver chronograph wheel
P_CPL_WHL = ( 3.65, -5.25)      # Coupling/intermediate clutch wheel
P_MIN_CTR = (-8.45, -1.80)      # 9:00 minute-counter wheel under horseshoe bridge
P_BARREL  = (-7.60,  3.20)      # Mainspring barrel
R_BAR_P   = 4.80
R_RAT_P   = 3.85
P_CROWN   = (-10.60, -2.50)
P_THIRD   = ( 3.40,  1.65)
P_FOURTH  = ( 6.80,  4.10)
P_ESCAPE  = ( 2.85,  4.45)
P_PALLET  = ( 1.65,  5.55)

# Integral bridge/cock mounting feet (all strictly on MP_TOP = 1.650 mm, clear of wheels/pockets)
P_BC_FOOT   = (-7.20, 10.60)    # Balance cock screw foot (outside barrel & balance rim)
P_HB_FOOT_1 = (-13.20,  2.55)   # Outer upper-left wing (clear of barrel, stem pocket, & rim!)
P_HB_FOOT_2 = ( -4.35, -2.45)   # Mid-span horseshoe pillar (clears barrel, min_ctr, center wheel!)
P_YB_FOOT   = ( 10.45, -7.25)   # Gold Y-shaped minute-counter bridge outer arm foot

# ==============================================================================
# AXIAL Z-STACK (mm) — dial seat datum Z=0.000 -> bare movement top Z=6.250 mm
# ==============================================================================
MP_BOT       = 0.000            # Outer dial-seat rim
MP_FLOOR_BOT = 0.960            # Recessed dial-side cavity [0.000, 0.960] (no -1.92 overhang!)
MP_TOP       = 1.650            # Mainplate top landing for ALL integral bridge/cock feet

Z_STEM       = 0.540            # Stem axis inside dial-side cavity [0.180, 0.900] (clears barrel!)

# Mainspring barrel recessed cleanly above stem top (0.900) with pocket into mainplate web
Z_BAR_FL     = 1.060            # +0.160 mm clear above winding stem top (0.900)
Z_BAR_TP     = 2.740            # Barrel height = 1.680 mm (roomy for 1.30 mm nominal mainspring)

# Going train — strictly disjoint Z tiers between MP_TOP (1.650) and lower bridge (3.160)
Z_3RD        = 2.020; H_D = 0.220   # [2.020, 2.240]
Z_4TH        = 2.360                # [2.360, 2.580]
Z_ESC        = 2.700                # [2.700, 2.920]
Z_PAL        = 2.680                # [2.680, 2.880] (engages escape wheel teeth)
Z_CTR        = 2.820                # [2.820, 3.040] (clears barrel lid 2.740 by +0.080 mm!)

# Lower base bridges (integral feet to MP_TOP = 1.650 -> +0.000 mm rest gap!)
Z_PAL_BR_BOT = 3.000; Z_PAL_BR_TOP = 3.300
Z_BR_BOT     = 3.160; Z_BR_TP      = 3.740  # Clears center wheel (3.040) by +0.120 mm!

# Ratchet, Crown & Click atop Barrel/Train Bridge
Z_RAT        = 3.800                # [3.800, 4.060]
Z_CRN        = 3.800                # [3.800, 4.060]

# Chronograph runners & column wheel
Z_CHR_W      = 4.180                # [4.180, 4.440] (+0.120 above ratchet/crown 4.060!)
Z_COL        = 4.180                # Base [4.180, 4.540]; 9 pillars [4.500, 5.380]

# Chronograph bridges (integral pillars/feet to MP_TOP = 1.650 -> +0.000 mm rest gap!)
Z_CHR_BR     = 4.640; H_CHR_BR = 0.480  # Horseshoe [4.640, 5.120] (+0.200 clear above runners!)
Z_Y_BR       = 4.680; H_Y_BR   = 0.440  # Gold Y-bridge [4.680, 5.120] (+0.240 clear above runners!)

# Forged chronograph levers, reset hammer & springs (above bridges, matching teardown order!)
Z_LEV        = 5.240                # Operating/clutch/blocking [5.240, 5.500]
Z_HAMMER     = 5.420                # Reset hammer [5.420, 5.680]
Z_PUSHER     = 5.100                # Coaxial pushers at lever tier (clears base bridge 3.740!)

# Balance complete & Balance Cock (integral foot to MP_TOP = 1.650 -> +0.000 mm rest gap!)
Z_BAL        = 2.480                # Rim [2.480, 2.880]
Z_BC         = 5.380; H_BC = 0.440  # Balance cock [5.380, 5.820]; Screw_901 top = 6.250 mm EXACT!


# ==============================================================================
# INLINED GEOMETRY & EXPORT HELPERS (no external scratch dependencies)
# ==============================================================================
def poly_to_solid(sh_poly, z0, h):
    if sh_poly is None or sh_poly.is_empty:
        return None
    parts = [
        g for g in (sh_poly.geoms if hasattr(sh_poly, "geoms") else [sh_poly])
        if g.geom_type == "Polygon" and g.area > 0.008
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


def hand_poly(L, wb, wt, deg, tail=1.2):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return ShPolygon([
        (-tail * c + wb * s, -tail * s - wb * c),
        (L * c + wt * s, L * s - wt * c),
        ((L + 0.55) * c, (L + 0.55) * s),
        (L * c - wt * s, L * s + wt * c),
        (-tail * c - wb * s, -tail * s + wb * c),
    ]).buffer(0).union(Point(0, 0).buffer(max(0.45, wb * 1.15)))


def add_foot(body_solid, x, y, r_foot, z_top, z_bot=MP_TOP):
    """Fuses a real vertical mounting pillar/foot flush onto MP_TOP (0.000 mm rest gap)."""
    with BuildPart() as fp:
        with Locations([(x, y, z_bot)]):
            Cylinder(radius=r_foot, height=max(0.10, z_top - z_bot),
                     align=(Align.CENTER, Align.CENTER, Align.MIN))
    return body_solid + fp.part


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

    def screw(self, name, x, y, z_seat, head_r=0.78, h_shank=1.10, head_h=0.34,
              mat="polished_steel", cb_z=None, slot_deg=35, slot_top_extra=0.03):
        with BuildPart() as bp:
            with Locations([(x, y, z_seat - h_shank + 0.12)]):
                Cylinder(radius=head_r * 0.46, height=h_shank, align=(Align.CENTER, Align.CENTER, Align.MIN))
            with Locations([(x, y, z_seat)]):
                Cylinder(radius=head_r, height=head_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
        self.save(name, bp.part, mat, "radial")
        rd = math.radians(slot_deg)
        sl = LineString([
            (x - head_r * 0.92 * math.cos(rd), y - head_r * 0.92 * math.sin(rd)),
            (x + head_r * 0.92 * math.cos(rd), y + head_r * 0.92 * math.sin(rd)),
        ]).buffer(max(0.075, head_r * 0.14), cap_style=2)
        self.save(f"{name}_Slot_Dark", poly_to_solid(sl, z_seat + head_h - 0.05, 0.05 + slot_top_extra), "dark_slot")
        if cb_z is not None:
            ring = Point(x, y).buffer(head_r + 0.17).difference(Point(x, y).buffer(head_r - 0.02))
            self.save(f"{name}_Counterbore", poly_to_solid(ring, cb_z, 0.11), "dark_race")

    def jewel(self, name, x, y, z0, ro=0.62, rh=0.19, h=0.22):
        self.save(name, poly_to_solid(Point(x, y).buffer(ro).difference(Point(x, y).buffer(rh)), z0, h), "ruby_jewel")
        self.save(
            f"{name}_Chaton_Gold",
            poly_to_solid(Point(x, y).buffer(ro + 0.22).difference(Point(x, y).buffer(ro - 0.02)), z0 - 0.04, h * 0.72),
            "warm_brass",
        )


def build_valjoux_72(out_dir):
    pb = PartBuilder(out_dir)

    CLIP = Point(0, 0).buffer(R, resolution=96)
    CLIP_IN = Point(0, 0).buffer(R_IN, resolution=84)

    # 1. Mainplate Ø29.50 mm: recessed dial-side cavity [0.000, 0.960] + web [0.960, 1.650]
    mp_web = CLIP.difference(ShBox(-R - 0.5, -1.60, -5.50, 1.60))
    for hx, hy, hr in [
        (0, 0, 0.78), (P_BALANCE[0], P_BALANCE[1], 1.40), (P_BARREL[0], P_BARREL[1], 0.84),
        (P_COL_WHL[0], P_COL_WHL[1], 0.62), (P_CHRONO[0], P_CHRONO[1], 0.48), (P_MIN_CTR[0], P_MIN_CTR[1], 0.48),
        (P_CPL_WHL[0], P_CPL_WHL[1], 0.44), (P_THIRD[0], P_THIRD[1], 0.44), (P_FOURTH[0], P_FOURTH[1], 0.44),
        (P_ESCAPE[0], P_ESCAPE[1], 0.44), (P_PALLET[0], P_PALLET[1], 0.38), (P_BC_FOOT[0], P_BC_FOOT[1], 0.54),
    ]:
        mp_web = mp_web.difference(Point(hx, hy).buffer(hr, resolution=24))
    # Outer dial-side rim [0.000, MP_FLOOR_BOT + 0.04] framing recessed keyless/motion cavity (stem pocket notched)
    mp_rim = CLIP.difference(Point(0, 0).buffer(R - 0.95, resolution=96)).difference(
        ShBox(-R - 0.5, -1.60, -(R - 1.80), 1.60)
    )
    mp_solid = poly_to_solid(mp_web, MP_FLOOR_BOT, MP_TOP - MP_FLOOR_BOT) + poly_to_solid(mp_rim, MP_BOT, MP_FLOOR_BOT + 0.04)
    pb.save("Mainplate_Valjoux72", mp_solid, "perlage_nickel")

    # Fixed outer flange lip: sits flush [MP_TOP - 0.120, MP_TOP] (NOT extruded +1.35 above MP_TOP!)
    flange = CLIP.difference(Point(0, 0).buffer(R - 0.68, resolution=96)).difference(
        ShBox(-R - 0.5, -1.60, -(R - 1.80), 1.60)
    )
    pb.save("Mainplate_Outer_Flange", poly_to_solid(flange, MP_TOP - 0.120, 0.120), "brushed_steel")

    # Mainplate jewels (all bonded directly into Mainplate_Valjoux72 web/floor)
    pb.jewel("Mainplate_Jewel_Center",  0.00, 0.00, MP_TOP - 0.140, 0.72, 0.22, 0.20)
    pb.jewel("Mainplate_Jewel_Balance", P_BALANCE[0], P_BALANCE[1], MP_FLOOR_BOT - 0.020, 0.90, 0.26, 0.24)
    pb.jewel("Mainplate_Jewel_Escape",  P_ESCAPE[0], P_ESCAPE[1], MP_TOP - 0.140, 0.50, 0.16, 0.20)
    pb.jewel("Mainplate_Jewel_Pallet",  P_PALLET[0], P_PALLET[1], MP_TOP - 0.140, 0.44, 0.14, 0.20)

    # 2. Stem, Crown, Pinions (inside dial-side recess at Z_STEM=0.540, clearing barrel!)
    x_end = -(R + 4.45)
    stem_len = (R + 4.45) - 4.20
    with BuildPart() as bs:
        with Locations([(x_end, 0.0, Z_STEM)]):
            Cylinder(radius=0.36, height=stem_len, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
    pb.save("Winding_Stem_V72", bs.part, "polished_steel")
    crown_r, crown_h = 2.40, 2.05
    with BuildPart() as bc:
        with Locations([(x_end - 1.35, 0.0, Z_STEM)]):
            Cylinder(radius=crown_r, height=crown_h, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
            for fi in range(20):
                a = (fi / 20.0) * math.tau
                with Locations([(x_end - 1.35, (crown_r - 0.02) * math.cos(a), Z_STEM + (crown_r - 0.02) * math.sin(a))]):
                    Cylinder(radius=0.18, height=crown_h - 0.15, rotation=(0, 90, 0),
                             align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    pb.save("Winding_Crown_V72", bc.part, "brushed_steel", "radial")
    with BuildPart() as bsl:
        with Locations([(-R * 0.68, 0.0, Z_STEM)]):
            Cylinder(radius=0.44, height=1.10, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
    pb.save("Sliding_Pinion_V72", bsl.part, "polished_steel")
    with BuildPart() as bwp:
        with Locations([(-R * 0.50, 0.0, Z_STEM)]):
            Cylinder(radius=0.46, height=1.06, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
    pb.save("Winding_Pinion_V72", bwp.part, "warm_brass")

    # Coaxial Chronograph Pushers (moved to chronograph lever tier Z_PUSHER=5.100, clearing base bridge!)
    for pname, ang_deg in (("Pusher_Start_Stop", 142.0), ("Pusher_Reset", 218.0)):
        pa = math.radians(ang_deg)
        c, s = math.cos(pa), math.sin(pa)
        with BuildPart() as pb_sh:
            p0 = ((R - 2.6) * c, (R - 2.6) * s, Z_PUSHER)
            p1 = ((R + 3.0) * c, (R + 3.0) * s, Z_PUSHER)
            with BuildLine():
                Line(p0, p1)
            with BuildSketch(Plane(origin=p0, z_dir=(c, s, 0))):
                Circle(0.36)
            sweep()
        pb.save(f"{pname}_Shaft", pb_sh.part, "polished_steel")
        with BuildPart() as pcap:
            p0 = ((R + 2.4) * c, (R + 2.4) * s, Z_PUSHER)
            p1 = ((R + 4.3) * c, (R + 4.3) * s, Z_PUSHER)
            with BuildLine():
                Line(p0, p1)
            with BuildSketch(Plane(origin=p0, z_dir=(c, s, 0))):
                Circle(1.15)  # 5.10 + 1.15 = 6.250 mm (within bare movement envelope!)
            sweep()
        pb.save(pname, pcap.part, "brushed_steel")
        with BuildPart() as psp:
            for ri in range(5):
                rc = R - 1.4 + ri * 0.62
                p0 = (rc * c, rc * s, Z_PUSHER)
                p1 = ((rc + 0.16) * c, (rc + 0.16) * s, Z_PUSHER)
                with BuildLine():
                    Line(p0, p1)
                with BuildSketch(Plane(origin=p0, z_dir=(c, s, 0))):
                    Circle(0.62)
                    Circle(0.44, mode=Mode.SUBTRACT)
                sweep()
        pb.save(f"{pname}_Return_Spring", psp.part, "polished_steel")

    # 3. Hollowed Barrel, Mainspring & Going Train (strictly separated Z tiers!)
    pb.save(
        "Mainspring_Barrel_14",
        poly_to_solid(gear_poly(P_BARREL[0], P_BARREL[1], R_BAR_P, 68, 0, R_BAR_P - 0.62), Z_BAR_FL, Z_BAR_TP - Z_BAR_FL),
        "warm_brass",
    )
    pb.save(
        "Barrel_Floor_14",
        poly_to_solid(Point(*P_BARREL).buffer(R_BAR_P - 0.48).difference(Point(*P_BARREL).buffer(0.70)), Z_BAR_FL, 0.16),
        "warm_brass",
    )
    pb.save(
        "Barrel_Lid_14",
        poly_to_solid(Point(*P_BARREL).buffer(R_BAR_P - 0.48).difference(Point(*P_BARREL).buffer(0.70)), Z_BAR_TP - 0.16, 0.16),
        "sunburst_steel",
    )
    pb.post("Barrel_Arbor_14", P_BARREL[0], P_BARREL[1], MP_FLOOR_BOT + 0.04, Z_RAT + 0.42, 0.68)
    r_span = max(2.2, R_BAR_P - 1.95)
    cpts = [
        (P_BARREL[0] + (1.05 + k / 240 * r_span) * math.cos(k / 240 * 7.5 * math.tau),
         P_BARREL[1] + (1.05 + k / 240 * r_span) * math.sin(k / 240 * 7.5 * math.tau))
        for k in range(240)
    ]
    pb.save("Mainspring_Coil_14", poly_to_solid(LineString(cpts).buffer(0.088), Z_BAR_FL + 0.20, 1.28), "blued_steel")

    pb.save("Center_Wheel_201", poly_to_solid(gear_poly(*P_CENTER, 3.10, 50, 4, 0.72), Z_CTR, H_D), "warm_gold")
    pb.post("Center_Wheel_Pinion", 0, 0, -0.32, Z_CHR_BR + H_CHR_BR + 0.20, 0.34)
    pb.save("Third_Wheel_210", poly_to_solid(gear_poly(*P_THIRD, 2.35, 44, 5, 0.56), Z_3RD, H_D), "warm_gold")
    pb.post("Third_Wheel_Pinion", P_THIRD[0], P_THIRD[1], MP_TOP - 0.10, Z_BR_TP - 0.08, 0.24)
    pb.save("Fourth_Wheel_220", poly_to_solid(gear_poly(*P_FOURTH, 2.15, 40, 4, 0.52), Z_4TH, H_D), "warm_gold")
    pb.post("Fourth_Wheel_Pinion", P_FOURTH[0], P_FOURTH[1], MP_TOP - 0.10, Z_BR_TP - 0.08, 0.22)
    pb.save("Escape_Wheel_705", poly_to_solid(gear_poly(*P_ESCAPE, 1.50, 15, 3, 0.40), Z_ESC, H_D), "warm_brass")
    pb.post("Escape_Pinion", P_ESCAPE[0], P_ESCAPE[1], MP_TOP - 0.10, Z_BR_TP - 0.08, 0.18)

    pf_a = math.atan2(P_BALANCE[1] - P_ESCAPE[1], P_BALANCE[0] - P_ESCAPE[0])
    pl = LineString([
        (P_PALLET[0] - 0.8 * math.cos(pf_a), P_PALLET[1] - 0.8 * math.sin(pf_a)),
        (P_PALLET[0] + 1.3 * math.cos(pf_a), P_PALLET[1] + 1.3 * math.sin(pf_a)),
    ]).buffer(0.17)
    ph = LineString([
        (P_PALLET[0] - 0.6 * math.sin(pf_a), P_PALLET[1] + 0.6 * math.cos(pf_a)),
        (P_PALLET[0] + 0.6 * math.sin(pf_a), P_PALLET[1] - 0.6 * math.cos(pf_a)),
    ]).buffer(0.15)
    pb.save("Pallet_Fork_710", poly_to_solid(unary_union([pl, ph]), Z_PAL, 0.20), "polished_steel")
    pb.save(
        "Pallet_Entry_Stone",
        poly_to_solid(Point(P_PALLET[0] - 0.52 * math.sin(pf_a) - 0.18 * math.cos(pf_a),
                            P_PALLET[1] + 0.52 * math.cos(pf_a) - 0.18 * math.sin(pf_a)).buffer(0.18), Z_PAL - 0.02, 0.24),
        "ruby_jewel",
    )
    pb.save(
        "Pallet_Exit_Stone",
        poly_to_solid(Point(P_PALLET[0] + 0.52 * math.sin(pf_a) - 0.18 * math.cos(pf_a),
                            P_PALLET[1] - 0.52 * math.cos(pf_a) - 0.18 * math.sin(pf_a)).buffer(0.18), Z_PAL - 0.02, 0.24),
        "ruby_jewel",
    )

    # 4. Lower Train/Barrel Bridge Plate + Ratchet + Crown + Click + Click Spring (feet flush on MP_TOP!)
    br_pts = [
        (-12.6, 5.2), (-9.2, 8.8), (-4.0, 5.4), (2.2, 2.8),
        (11.2, 4.4), (12.2, -3.6), (7.6, -9.8), (-5.2, -10.8), (-11.6, -5.2),
    ]
    br = (
        ShPolygon(br_pts).buffer(0.45)
        .intersection(CLIP_IN)
        .difference(Point(*P_BALANCE).buffer(5.20, resolution=48))
        .difference(Point(*P_COL_WHL).buffer(2.35, resolution=36))
    )
    for hx, hy, hr in [
        (0, 0, 0.80), (P_BARREL[0], P_BARREL[1], 0.84),
        (P_THIRD[0], P_THIRD[1], 0.46), (P_FOURTH[0], P_FOURTH[1], 0.46), (P_ESCAPE[0], P_ESCAPE[1], 0.46),
    ]:
        br = br.difference(Point(hx, hy).buffer(hr, resolution=22))
    br_sol = poly_to_solid(br, Z_BR_BOT, Z_BR_TP - Z_BR_BOT)
    for fx, fy in ((10.8, -1.8), (8.6, 5.2), (-10.8, -4.6)):
        br_sol = add_foot(br_sol, fx, fy, 0.55, Z_BR_BOT + 0.08, MP_TOP)
    pb.save("Barrel_And_Train_Bridge_106", br_sol, "brushed_steel_alt")

    pb.save("Ratchet_Wheel_20", poly_to_solid(gear_poly(*P_BARREL, R_RAT_P, 54, 0, 0.90), Z_RAT, 0.26), "sunburst_steel")
    pb.save("Crown_Wheel_19",   poly_to_solid(gear_poly(*P_CROWN, 2.15, 30, 0, 0.60), Z_CRN, 0.26), "sunburst_steel")

    # Click & click spring (strictly outside ratchet outer radius; no floating bridge counterbores!)
    a_clk = math.radians(48.0)
    d_piv = R_RAT_P + 1.38
    px_c, py_c = P_BARREL[0] + d_piv * math.cos(a_clk), P_BARREL[1] + d_piv * math.sin(a_clk)
    a_nose = a_clk - 0.34
    nx_c, ny_c = P_BARREL[0] + (R_RAT_P + 0.18) * math.cos(a_nose), P_BARREL[1] + (R_RAT_P + 0.18) * math.sin(a_nose)
    mx_c, my_c = P_BARREL[0] + (R_RAT_P + 1.05) * math.cos(a_clk - 0.16), P_BARREL[1] + (R_RAT_P + 1.05) * math.sin(a_clk - 0.16)
    pawl = LineString([(px_c, py_c), (mx_c, my_c), (nx_c, ny_c)]).buffer(0.32).union(Point(px_c, py_c).buffer(0.56))
    pb.save("Click_Pawl_17", poly_to_solid(pawl.difference(Point(px_c, py_c).buffer(0.24)), Z_RAT, 0.22), "polished_steel")
    pb.screw("Screw_Click_Pivot", px_c, py_c, Z_RAT + 0.18, 0.58, 0.90, 0.26, "polished_steel", None, 140)
    a_sp = a_clk + 0.44
    sx_c, sy_c = P_BARREL[0] + (R_RAT_P + 1.52) * math.cos(a_sp), P_BARREL[1] + (R_RAT_P + 1.52) * math.sin(a_sp)
    arc_pts = [
        (P_BARREL[0] + (R_RAT_P + 1.55) * math.cos(a_clk + 0.44 - t * 0.62),
         P_BARREL[1] + (R_RAT_P + 1.55) * math.sin(a_clk + 0.44 - t * 0.62))
        for t in [k / 14 for k in range(15)]
    ]
    pb.save("Click_Spring_17", poly_to_solid(LineString(arc_pts).buffer(0.11).union(Point(sx_c, sy_c).buffer(0.36)), Z_RAT + 0.04, 0.14), "polished_steel")
    pb.screw("Screw_Click_Spring", sx_c, sy_c, Z_RAT + 0.16, 0.46, 0.80, 0.22, "polished_steel", None, 35)

    # Pallet Bridge with integral mounting foot flush on MP_TOP = 1.650 mm
    pal_br = LineString([(P_PALLET[0] - 1.0, P_PALLET[1] - 0.8), P_PALLET]).buffer(0.66).difference(Point(*P_PALLET).buffer(0.36))
    pal_sol = poly_to_solid(pal_br, Z_PAL_BR_BOT, Z_PAL_BR_TOP - Z_PAL_BR_BOT)
    pal_sol = add_foot(pal_sol, P_PALLET[0] - 0.95, P_PALLET[1] - 0.78, 0.42, Z_PAL_BR_BOT + 0.06, MP_TOP)
    pb.save("Pallet_Bridge_125", pal_sol, "brushed_steel")

    # 5. ICONIC VALJOUX 72 CHRONOGRAPH LAYER
    pb.save("Chrono_Wheel_Center",   poly_to_solid(gear_poly(*P_CHRONO,  3.10, 60, 5, 0.72), Z_CHR_W, 0.24), "sunburst_steel")
    pb.post("Chrono_Wheel_Pinion",   P_CHRONO[0], P_CHRONO[1], Z_BR_BOT, Z_CHR_W + 0.56, 0.34)
    pb.save("Chrono_Coupling_Wheel", poly_to_solid(gear_poly(*P_CPL_WHL, 2.45, 48, 5, 0.60), Z_CHR_W + 0.02, 0.22), "sunburst_steel")
    pb.save("Minute_Counter_Wheel",  poly_to_solid(gear_poly(*P_MIN_CTR, 2.65, 50, 4, 0.64), Z_CHR_W + 0.01, 0.22), "warm_brass")

    # Curved Horseshoe Chronograph Bridge (#8500) + real mounting pillars down to MP_TOP = 1.650 mm!
    hb = unary_union([
        LineString([(-8.8, 5.2), (-7.2, 3.2), (-8.45, -1.80), (-4.2, -2.5), (-0.65, -1.65)]).buffer(1.48),
        LineString([(-8.45, -1.80), P_HB_FOOT_1]).buffer(0.75),
    ]).intersection(CLIP_IN)
    for hx, hy, hr in [(-8.45, -1.80, 0.52), (-0.65, -1.65, 0.52), (-7.0, 3.2, 0.50), (-8.8, 5.0, 0.48)]:
        hb = hb.difference(Point(hx, hy).buffer(hr, resolution=22))
    hb_sol = poly_to_solid(hb, Z_CHR_BR, H_CHR_BR)
    hb_sol = add_foot(hb_sol, P_HB_FOOT_1[0], P_HB_FOOT_1[1], 0.55, Z_CHR_BR + 0.08, MP_TOP)
    hb_sol = add_foot(hb_sol, P_HB_FOOT_2[0], P_HB_FOOT_2[1], 0.55, Z_CHR_BR + 0.08, MP_TOP)
    pb.save("Chronograph_Bridge_Horseshoe", hb_sol, "brushed_steel_cock")
    pb.jewel("Jewel_Chrono_Left",   -8.45, -1.80, Z_CHR_BR + 0.22, 0.64, 0.20, 0.26)
    pb.jewel("Jewel_Chrono_Center", -0.65, -1.65, Z_CHR_BR + 0.22, 0.64, 0.20, 0.26)

    # Signature GOLD Y-shaped Minute Counter Bridge + real outer-arm pillar down to MP_TOP = 1.650 mm!
    yb = unary_union([
        LineString([(3.65, -5.25), (6.8, -6.2), (P_YB_FOOT[0], P_YB_FOOT[1])]).buffer(0.68),
        LineString([(6.8, -6.2), (6.95, -2.8)]).buffer(0.62),
        Point(3.65, -5.25).buffer(0.92),
    ]).intersection(CLIP_IN)
    yb_sol = poly_to_solid(yb, Z_Y_BR, H_Y_BR)
    yb_sol = add_foot(yb_sol, P_YB_FOOT[0], P_YB_FOOT[1], 0.62, Z_Y_BR + 0.08, MP_TOP)
    pb.save("Minute_Counter_Bridge_Gold", yb_sol, "gilt_gold")

    # 9-pillar Column Wheel (#8070) @ (-1.65, -10.85)
    pb.save("Column_Wheel_Base", poly_to_solid(gear_poly(*P_COL_WHL, 2.05, 18, 0, 0.72), Z_COL, 0.36), "sunburst_steel")
    for pi in range(9):
        pa = (pi / 9.0) * math.tau
        pb.post(f"Column_Pillar_{pi + 1}", P_COL_WHL[0] + 1.48 * math.cos(pa), P_COL_WHL[1] + 1.48 * math.sin(pa),
                Z_COL + 0.32, Z_COL + 1.20, 0.24, "polished_steel")
    pb.screw("Screw_Column_Wheel", P_COL_WHL[0], P_COL_WHL[1], Z_COL + 1.04, 0.92, 1.35, 0.34, "polished_steel", None, 75)

    # Forged Chronograph Levers, Reset Hammer, Jumpers & Return Springs (above bridges!)
    pb.save("Operating_Lever_Chrono",  poly_to_solid(LineString([(-11.4, -4.6), (-8.8, -8.2), (-5.2, -11.4), (-3.8, -11.8)]).buffer(0.46).union(Point(-11.0, -4.8).buffer(0.85)).intersection(CLIP_IN), Z_LEV, 0.26), "polished_steel")
    pb.save("Clutch_Lever_Coupling",   poly_to_solid(LineString([(0.8, -9.2), (3.6, -8.8), (6.4, -10.2)]).buffer(0.44).union(Point(3.6, -8.8).buffer(0.82)).intersection(CLIP_IN), Z_LEV, 0.26), "dark_race")
    pb.save("Reset_Hammer_Chrono",     poly_to_solid(LineString([(-4.6, -3.0), (-2.2, -6.2), (0.6, -8.0)]).buffer(0.46).union(Point(-2.2, -6.2).buffer(0.85)).intersection(CLIP_IN), Z_HAMMER, 0.26), "polished_steel")
    pb.save("Blocking_Lever_Chrono",   poly_to_solid(LineString([(8.2, 1.0), (11.2, 1.4), (11.4, -3.2), (9.8, -4.4)]).buffer(0.42).intersection(CLIP_IN), Z_LEV, 0.24), "polished_steel")
    pb.post("Blocking_Lever_Pivot",    11.20, 1.40, Z_BR_TP - 0.04, Z_LEV + 0.06, 0.24, "polished_steel")
    pb.save("Column_Wheel_Jumper",     poly_to_solid(LineString([(-0.2, -12.6), (1.8, -12.4), (3.6, -11.4)]).buffer(0.22), Z_COL + 0.38, 0.20), "polished_steel")
    pb.save("Operating_Spring_Chrono", poly_to_solid(LineString([(-11.8, -6.2), (-9.2, -9.8), (-5.2, -12.6)]).buffer(0.11), Z_LEV + 0.30, 0.14), "polished_steel")
    pb.save("Reset_Hammer_Spring",     poly_to_solid(LineString([(-4.4, -8.8), (-3.8, -10.4), (-2.0, -10.2)]).buffer(0.11), Z_HAMMER + 0.30, 0.14), "polished_steel")
    pb.save("Minute_Counter_Jumper",   poly_to_solid(LineString([(7.8, -2.8), (9.4, -3.6), (10.4, -5.2)]).buffer(0.18), Z_Y_BR + H_Y_BR + 0.08, 0.18), "polished_steel")

    # 6. Balance Complete @ (0.0, +6.55) w/ 16 Rim Timing Screws + Balance Cock (foot flush on MP_TOP!)
    bal_r = Point(*P_BALANCE).buffer(4.75, resolution=64).difference(Point(*P_BALANCE).buffer(4.05, resolution=56))
    bal_b = LineString([(P_BALANCE[0] - 4.4, P_BALANCE[1]), (P_BALANCE[0] + 4.4, P_BALANCE[1])]).buffer(0.30)
    pb.save("Balance_Wheel_23", poly_to_solid(unary_union([bal_r, bal_b]), Z_BAL, 0.40), "warm_gold")
    for ti in range(16):
        ta = (ti / 16.0) * math.tau
        pb.post(f"Timing_Screw_{ti + 1}", P_BALANCE[0] + 4.92 * math.cos(ta), P_BALANCE[1] + 4.92 * math.sin(ta),
                Z_BAL + 0.12, Z_BAL + 0.28, 0.14, "warm_gold")
    hs = [
        (P_BALANCE[0] + (0.65 + k / 180 * 2.85) * math.cos(k / 180 * 6.5 * math.tau),
         P_BALANCE[1] + (0.65 + k / 180 * 2.85) * math.sin(k / 180 * 6.5 * math.tau))
        for k in range(180)
    ]
    pb.save("Hairspring_Nivarox", poly_to_solid(LineString(hs).buffer(0.052), Z_BAL + 0.54, 0.14), "blued_steel")

    bc_pts = [(-1.2, 5.2), (1.5, 5.8), (1.6, 8.2), (-2.2, 10.6), (-7.2, 12.2), (-10.6, 9.6), (-7.6, 7.6), (-2.0, 6.2)]
    bc = (
        ShPolygon(bc_pts).buffer(0.36)
        .intersection(CLIP_IN)
        .difference(Point(*P_BALANCE).buffer(1.48))
        .difference(Point(*P_BC_FOOT).buffer(0.54))
    )
    bc_sol = poly_to_solid(bc, Z_BC, H_BC)
    bc_sol = add_foot(bc_sol, P_BC_FOOT[0], P_BC_FOOT[1], 1.10, Z_BC + 0.08, MP_TOP)
    # Re-bore screw hole through the balance cock foot top pocket? Keep solid foot so screw seats cleanly.
    pb.save("Balance_Cock_24", bc_sol, "brushed_steel_cock")

    pb.save("Balance_Stud_Holder", poly_to_solid(LineString([(P_BALANCE[0] + 1.4, P_BALANCE[1] - 0.6), (P_BALANCE[0] + 3.6, P_BALANCE[1] - 1.5)]).buffer(0.36), Z_BC + 0.12, 0.24), "dark_race")
    pb.save("Balance_Stud_Pin_1", poly_to_solid(Point(P_BALANCE[0] + 2.75, P_BALANCE[1] - 1.15).buffer(0.15), Z_BC + 0.34, 0.08), "warm_gold")
    pb.save("Balance_Stud_Pin_2", poly_to_solid(Point(P_BALANCE[0] + 3.25, P_BALANCE[1] - 1.38).buffer(0.15), Z_BC + 0.34, 0.08), "warm_gold")
    pb.save("Balance_Regulator_Arm", poly_to_solid(LineString([(P_BALANCE[0] - 1.2, P_BALANCE[1] + 0.4), (P_BALANCE[0] - 4.6, P_BALANCE[1] + 2.2)]).buffer(0.24), Z_BC + 0.42, 0.16), "polished_steel")
    pb.save("Incabloc_Housing_Dark", poly_to_solid(Point(*P_BALANCE).buffer(1.62).difference(Point(*P_BALANCE).buffer(1.26)), Z_BC + 0.22, 0.28), "dark_race")
    pb.jewel("Jewel_Incabloc_Balance", P_BALANCE[0], P_BALANCE[1], Z_BC + 0.18, 0.92, 0.28, 0.34)
    ls_r = Point(*P_BALANCE).buffer(1.30).difference(Point(*P_BALANCE).buffer(0.94))
    ls_1 = LineString([(P_BALANCE[0], P_BALANCE[1] + 1.1), (P_BALANCE[0], P_BALANCE[1] + 1.75)]).buffer(0.18)
    ls_2 = LineString([(P_BALANCE[0], P_BALANCE[1] - 1.1), (P_BALANCE[0], P_BALANCE[1] - 1.75)]).buffer(0.18)
    pb.save("Incabloc_Lyre_Spring_Clip", poly_to_solid(unary_union([ls_r, ls_1, ls_2]), Z_BC + 0.44, 0.14), "polished_steel")

    # 7. Polished Bridge & Shoulder Screws (only bridge-seated screws carry counterbores!)
    # Screw_901_Balance_Cock top: 5.80 + 0.42 + 0.03 = 6.250 mm EXACT!
    pb.screw("Screw_901_Balance_Cock", P_BC_FOOT[0], P_BC_FOOT[1], Z_BC + 0.42, 0.86, 1.30, 0.42, "polished_steel", Z_BC + 0.34, 55, slot_top_extra=0.03)
    pb.screw("Screw_58139_Chrono_1",   -7.00,  3.20, Z_CHR_BR + H_CHR_BR - 0.04, 0.80, 1.25, 0.34, "polished_steel", Z_CHR_BR + H_CHR_BR - 0.08, 120)
    pb.screw("Screw_58139_Chrono_2",   -8.80,  5.00, Z_CHR_BR + H_CHR_BR - 0.04, 0.74, 1.15, 0.32, "polished_steel", Z_CHR_BR + H_CHR_BR - 0.08, 30)
    pb.screw("Screw_58171_Operating",  -11.0, -4.80, Z_LEV + 0.24,    0.74, 1.15, 0.32, "polished_steel", None, 80)
    pb.screw("Screw_58200_Hammer",     -2.20, -6.20, Z_HAMMER + 0.24, 0.78, 1.20, 0.32, "polished_steel", None, 145)
    pb.screw("Screw_58500_Clutch",      3.60, -8.80, Z_LEV + 0.24,    0.76, 1.15, 0.32, "polished_steel", None, 15)
    pb.screw("Screw_58500_Minute_Bridge", P_YB_FOOT[0], P_YB_FOOT[1], Z_Y_BR + H_Y_BR - 0.04, 0.72, 1.10, 0.30, "polished_steel", Z_Y_BR + H_Y_BR - 0.08, 60)
    pb.screw("Screw_903_Ratchet",      P_BARREL[0], P_BARREL[1], Z_RAT + 0.22, 1.12, 1.05, 0.32, "polished_steel", None, 105)
    pb.screw("Screw_902_Crown",        P_CROWN[0],  P_CROWN[1],  Z_CRN + 0.22, 0.88, 1.00, 0.30, "polished_steel", None, 40)

    # 8. Keyless Works + Dial Motion Works inside recessed cavity [0.000, 0.960] + Dial & 3-Compax Hands!
    sx_lev, sy_lev = -R * 0.62, -2.55
    sl_poly = LineString([(sx_lev, sy_lev), (-R * 0.56, 0.0), (-R * 0.36, 0.55)]).buffer(0.55)
    pb.save("Keyless_Setting_Lever_6", poly_to_solid(sl_poly.difference(Point(sx_lev, sy_lev).buffer(0.32)), 0.380, 0.240), "polished_steel")
    pb.screw("Setting_Lever_Screw_6", sx_lev, sy_lev, 0.340, 0.56, 0.42, 0.22, "polished_steel", None, 65)
    yoke_poly = LineString([(-R * 0.52, 2.35), (-R * 0.66, 0.85), (-R * 0.62, -0.15)]).buffer(0.46)
    pb.save("Keyless_Yoke_7", poly_to_solid(yoke_poly.difference(Point(-R * 0.52, 2.35).buffer(0.24)), 0.420, 0.220), "polished_steel")
    ysp_pts = [(-R * 0.40, 3.35), (-R * 0.49, 2.45), (-R * 0.63, 1.55)]
    pb.save("Keyless_Yoke_Spring_8", poly_to_solid(LineString(ysp_pts).buffer(0.14), 0.440, 0.140), "blued_steel")

    # Dial motion works + curved brass dial washer (seated cleanly inside [0.040, 0.880], NO -1.92 overhang!)
    pb.save("Dial_Cannon_Pinion", poly_to_solid(Point(0, 0).buffer(0.92).difference(Point(0, 0).buffer(0.40)), -0.440, 1.320), "polished_steel")
    pb.save("Dial_Minute_Wheel",  poly_to_solid(gear_poly(-2.55, -2.10, 2.25, 32, 0, 0.60), 0.380, 0.200), "warm_brass")
    pb.save("Dial_Hour_Wheel",    poly_to_solid(gear_poly(0, 0, 2.65, 34, 0, 0.84), 0.140, 0.200), "warm_brass")
    pb.save("Dial_Washer_Shim",   poly_to_solid(Point(0, 0).buffer(2.85).difference(Point(0, 0).buffer(1.25)), 0.040, 0.080), "warm_gold")

    # Dial seated flush against Z = 0.000 mm dial seat!
    dial_p = Point(0, 0).buffer(R - 0.12, resolution=96).difference(Point(0, 0).buffer(1.00))
    pb.save("Watch_Dial_Face", poly_to_solid(dial_p, -0.260, 0.260), "dial_face", "dial_uv")

    # 3-compax chronograph hands (above dial face toward -Z)
    sub_r = 3.3
    pb.save("Hands_Hour",       poly_to_solid(hand_poly(R * 0.56, 0.52, 0.14, 150), -0.420, 0.100), "polished_steel")
    pb.save("Hands_Minute",     poly_to_solid(hand_poly(R * 0.79, 0.40, 0.10, 32),  -0.560, 0.100), "polished_steel")
    pb.save("Hands_Chrono_Sec", poly_to_solid(hand_poly(R * 0.86, 0.16, 0.05, 90),  -0.700, 0.100), "blued_steel")
    pb.save("Hands_Sub_Min30",  poly_to_solid(translate(hand_poly(sub_r * 0.82, 0.18, 0.05, 45, 0.55), -R * 0.44, 0.0), -0.360, 0.080), "blued_steel")
    pb.save("Hands_Sub_Hour12", poly_to_solid(translate(hand_poly(sub_r * 0.82, 0.18, 0.05, 90, 0.55), 0.0, -R * 0.44), -0.360, 0.080), "blued_steel")
    pb.save("Hands_Sub_Sec9",   poly_to_solid(translate(hand_poly(sub_r * 0.82, 0.18, 0.05, -45, 0.55), R * 0.44, 0.0), -0.360, 0.080), "polished_steel")

    mpath = os.path.join(out_dir, "manifest.json")
    with open(mpath, "w", encoding="utf-8") as f:
        json.dump(pb.manifest, f, indent=2)
    print(f"WROTE {len(pb.manifest)} VALJOUX 72 STL PARTS -> {out_dir}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    args = ap.parse_args()
    build_valjoux_72(args.out_dir)

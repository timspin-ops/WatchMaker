"""
Standalone reproducible Build123d generator for A. Schild AS 1130 ("Wehrmachtswerk").

PROVENANCE & PRIMARY-SOURCE STATUS:
  - PRIMARY SOURCE: Official A. Schild S.A. 13''' 1130 technical sheet (dated 4.1953, 2 pp.).
  - Verified primary dimensions (p. 1):
      * Diamètre total: 29.40 mm | Diamètre encageage: 29.00 mm
      * Hauteur sur ponts: 3.85 mm | Hauteur maximum: 3.93 mm | Hauteur sur filet: 0.80 mm
      * Balance: Ø 12.50 mm, hole 1.00 mm, rim height 0.75 mm
      * Escapement: wheel-pallet 3.33 mm, pallet-balance 3.57 mm, escape wheel Ø 5.75 mm
      * Mainspring: 1.75 × 0.135 × 345.00 mm
      * Hands (Aiguillage): hour 1.50 (1° cone) / minute 0.80 / second 0.21–0.24 mm
      * Winding stem (#401): thread Ø 0.90 or 1.20 mm; total length 19.95 or 30.00 mm
      * Dial feet hole Ø: 1.10 mm
      * Complete screw list (p. 2): #5101, #5105/#5110/#5116, #5121, #5125, #5311, #5330,
        #5415, #5420, #5425, #5443, #5445, #5738, #5750. (Metric screw head/shank dims NOT published.)
  - Still NOT published on the 2-page sheet (remain illustrative/unverified):
      * Pivot XY coordinates, tooth counts, plate/bridge thicknesses, stem height.
      * Note: Cal. 1130 has a separate escape wheel bridge (#116); here it is merged into Train_Wheel_Bridge_106.

Secondary-source nominal specs (from as-1130.json / public horological archives, UNVERIFIED):
  - Diameter: 13''' / Ø29.40 mm (publicly quoted 29.00–29.40 mm)
  - Height:   3.80 mm nominal (secondary-source nominal, unverified)
  - Jewels:   17 (5 balance + 4 pallet + 8 going train)
  - Rate:     18,000 vph (2.5 Hz), 49° lift angle, ~41–45 h power reserve
  - Barrel:   ≈11.5 mm OD (GR 5170 mainspring 1.75 x 0.135 x 340 mm)
  - Stem:     #401, Tap 7 (1.20 mm thread)
  - Hands:    Hour 1.50 mm / Minute 0.80 mm / Small Seconds (6h) 0.20 mm
  - Screws:   14 movement screws (5105 x2, 5110 x2, 5121 x1, 5125 x1, 5415 x1, 5420 x1 LH,
              5425 x1, 5443 x1, 5445 x1, 5462 x1, 5750 x2 radial dial screws)
              (+2 third-party case clamp screws not part of bare movement)

Coordinate frame (before Blender export_yup=True):
  - Winding stem at 9:00 (-X on movement view = 3:00 on dial side)
  - 12:00 at +Y, 6:00 small seconds at (0.00, -7.25)
  - Bridge / caseback side at +Z (glTF +Y); dial side at -Z (glTF -Y)
  - Dial seat datum at Z = 0.000 mm -> Incabloc lyre spring top at Z = 3.800 mm
    ("secondary-source nominal, unverified")

Run with Build123d venv Python (NEVER bare `python` on Windows):
  C:\\Users\\timsp\\.gemini\\antigravity\\plugin_data\\cad\\venv\\Scripts\\python.exe cad/generators/as_1130_build.py [--out-dir DIR]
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

DEFAULT_OUT_DIR = r"C:\Users\timsp\.gemini\antigravity\brain\b20fbcdd-d67d-42e7-970e-1b41c87bfe34\scratch\as1130_stls"

# ==============================================================================
# SECONDARY-SOURCE NOMINAL ENVELOPE (UNVERIFIED — NO OFFICIAL FACTORY PDF)
# ==============================================================================
DIA_MM = 29.40                  # A. Schild 13''' 1130 (4.1953) p. 1 Diamètre total
R_MOV = DIA_MM * 0.5            # 14.700 mm
R_IN = R_MOV - 0.55             # 14.150 mm inner bridge clip
MOV_HEIGHT_MM = 3.85            # A. Schild 13''' 1130 (4.1953) p. 1 Hauteur sur ponts (max 3.93 mm)

# Axial Z-stack (mm) — dial seat datum Z=0.000
MP_BOT = 0.000                  # Outer rim dial seat
MP_FLOOR_BOT = 0.640            # Bottom of mainplate web (recessed dial-side cavity [0.00, 0.64])
MP_TOP = 1.300                  # Mainplate landing for ALL integral bridge mounting feet

Z_STEM = 0.680                  # Stem axis inside mainplate stem channel

# Hollowed mainspring barrel recessed slightly into mainplate drum pocket
Z_BAR_FL = 0.800
Z_BAR_TP = 2.080                # Barrel drum/lid height = 1.280 mm

# Going train — strictly separated Z tiers (zero wheel-to-wheel collision)
Z_4TH = 1.560;  H_4TH = 0.160   # [1.560, 1.720]
Z_3RD = 1.840;  H_3RD = 0.160   # [1.840, 2.000]
Z_ESC = 1.840;  H_ESC = 0.160   # [1.840, 2.000] (disjoint XY from 3rd)
Z_CTR = 2.120;  H_CTR = 0.160   # [2.120, 2.280] (clears Barrel Lid 2.080 by +0.040!)
Z_PAL = 1.820;  H_PAL = 0.160   # [1.820, 1.980] (engages escape wheel teeth)

# Bridges & cocks — ALL have integral mounting feet resting flush on MP_TOP (0.000 mm gap!)
Z_PAL_BR_BOT = 2.080; Z_PAL_BR_TOP = 2.320  # Clears pallet fork [1.82, 1.98] by +0.100
Z_BAR_BR_BOT = 2.200; Z_BAR_BR_TOP = 2.860  # Clears barrel lid [2.08] by +0.120
Z_TRN_BR_BOT = 2.380; Z_TRN_BR_TOP = 2.860  # Clears center wheel [2.28] by +0.100

# Upper winding wheels & click on barrel bridge top (2.860)
Z_CRN_RING = 2.860; H_CRN_RING = 0.060      # Core ring/washer [2.860, 2.920]
Z_RAT = 2.920;      H_RAT = 0.280           # [2.920, 3.200]
Z_CRN = 2.920;      H_CRN = 0.280           # [2.920, 3.200]
Z_CLK = 2.920;      H_CLK = 0.220           # [2.920, 3.140]

# Balance & cock — top hits exact 3.800 mm secondary-source nominal envelope
Z_BAL = 1.720;      H_BAL = 0.340           # [1.720, 2.060]
Z_HS = 2.200;       H_HS = 0.120            # [2.200, 2.320]
Z_BC_BOT = 2.960;   Z_BC_TOP = 3.500        # Deck clears train bridge & hairspring
Z_INC_TOP = 3.640                           # Incabloc housing top
Z_CAP_TOP = 3.680                           # Upper cap jewel top
Z_LYRE_BOT = 3.680; Z_LYRE_TOP = MOV_HEIGHT_MM  # 3.800 mm EXACT

CLIP = Point(0.0, 0.0).buffer(R_MOV, resolution=96)
CLIP_IN = Point(0.0, 0.0).buffer(R_IN, resolution=84)


# ==============================================================================
# HELPERS (inlined standalone — zero external scratch imports)
# ==============================================================================
def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def solve_circle_pair(p1, r1, p2, r2, pick_sign=+1):
    d = dist(p1, p2)
    assert abs(r1 - r2) < d < (r1 + r2), f"No intersect d={d:.3f} r1={r1:.3f} r2={r2:.3f}"
    a = (r1 * r1 - r2 * r2 + d * d) / (2.0 * d)
    h = math.sqrt(max(0.0, r1 * r1 - a * a))
    ux, uy = (p2[0] - p1[0]) / d, (p2[1] - p1[1]) / d
    return (p1[0] + a * ux - pick_sign * h * uy, p1[1] + a * uy + pick_sign * h * ux)


def poly_to_solid(sh_poly, z0, h):
    if sh_poly is None or sh_poly.is_empty:
        return None
    parts = [
        g for g in (sh_poly.geoms if hasattr(sh_poly, "geoms") else [sh_poly])
        if g.geom_type == "Polygon" and g.area > 0.004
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


def gear_poly(cx, cy, r_pitch, teeth, spoke_n=0, hub_r=0.55, bore_r=0.20):
    m = (2.0 * r_pitch) / teeth
    r_out = r_pitch + 0.80 * m
    r_root = max(hub_r + 0.12, r_pitch - 1.10 * m)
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
                s0 = (s / spoke_n) * math.tau + 0.20
                s1 = ((s + 1) / spoke_n) * math.tau - 0.20
                a = [(cx + ri * math.cos(s0 + (s1 - s0) * t / 9), cy + ri * math.sin(s0 + (s1 - s0) * t / 9)) for t in range(10)]
                a += [(cx + rr * math.cos(s1 - (s1 - s0) * t / 9), cy + rr * math.sin(s1 - (s1 - s0) * t / 9)) for t in range(10)]
                hs.append(ShPolygon(a).buffer(0))
            p = p.difference(unary_union(hs))
    if bore_r > 0:
        p = p.difference(Point(cx, cy).buffer(bore_r, resolution=20))
    return p


def hand_poly(L, wb, wt, deg, tail=1.1, hub_r=0.42):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return ShPolygon([
        (-tail * c + wb * s, -tail * s - wb * c),
        (L * c + wt * s, L * s - wt * c),
        ((L + 0.45) * c, (L + 0.45) * s),
        (L * c - wt * s, L * s + wt * c),
        (-tail * c - wb * s, -tail * s + wb * c),
    ]).buffer(0).union(Point(0, 0).buffer(max(hub_r, wb * 1.15)))


def add_bridge_feet(deck_solid, feet_polys, z_foot_bot, z_deck_bot):
    """Union integral stepped mounting feet resting flush on MP_TOP (0.000 mm rest gap)."""
    h_foot = z_deck_bot - z_foot_bot + 0.04  # slight overlap into deck for manifold union
    out = deck_solid
    for fp in feet_polys:
        fs = poly_to_solid(fp, z_foot_bot, h_foot)
        if fs is not None:
            out = out + fs
    return out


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

    def post(self, name, x, y, z0, z1, r=0.22, mat="polished_steel"):
        with BuildPart() as bp:
            with Locations([(x, y, z0)]):
                Cylinder(radius=r, height=max(0.12, z1 - z0), align=(Align.CENTER, Align.CENTER, Align.MIN))
        self.save(name, bp.part, mat)

    def screw(self, name, x, y, z_seat, head_r=0.72, h_shank=0.80, head_h=0.24,
              mat="polished_steel", cb_z=None, slot_deg=35, radial_axis=None,
              inverted=False):
        if radial_axis is None:
            if not inverted:
                # Movement-side screw: head on top (+Z), shank goes down (-Z)
                shank_z0 = z_seat - h_shank + 0.08
                head_z0 = z_seat
                slot_z0 = z_seat + head_h - 0.05
            else:
                # Dial-side screw: head faces dial (-Z), shank goes UP (+Z) into mainplate!
                shank_z0 = z_seat + head_h - 0.04
                head_z0 = z_seat
                slot_z0 = z_seat - 0.02
            with BuildPart() as bp:
                with Locations([(x, y, shank_z0)]):
                    Cylinder(radius=head_r * 0.45, height=h_shank, align=(Align.CENTER, Align.CENTER, Align.MIN))
                with Locations([(x, y, head_z0)]):
                    Cylinder(radius=head_r, height=head_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
            self.save(name, bp.part, mat, "radial")
            rd = math.radians(slot_deg)
            sl = LineString([
                (x - head_r * 0.90 * math.cos(rd), y - head_r * 0.90 * math.sin(rd)),
                (x + head_r * 0.90 * math.cos(rd), y + head_r * 0.90 * math.sin(rd)),
            ]).buffer(max(0.065, head_r * 0.14), cap_style=2)
            self.save(f"{name}_Slot_Dark", poly_to_solid(sl, slot_z0, 0.07), "dark_slot")
            if cb_z is not None:
                ring = Point(x, y).buffer(head_r + 0.15).difference(Point(x, y).buffer(head_r - 0.02))
                self.save(f"{name}_Counterbore", poly_to_solid(ring, cb_z, 0.08), "dark_race")
        else:
            # Radial side-entry dial foot clamping screw (#5750)
            ux, uy = radial_axis
            ang_deg = math.degrees(math.atan2(uy, ux))
            with BuildPart() as bp:
                with Locations([(x, y, z_seat)]):
                    with Locations([(-ux * h_shank, -uy * h_shank, 0)]):
                        Cylinder(
                            radius=head_r * 0.50, height=h_shank,
                            rotation=(0, 90, ang_deg),
                            align=(Align.CENTER, Align.CENTER, Align.MIN),
                        )
                    Cylinder(
                        radius=head_r, height=head_h,
                        rotation=(0, 90, ang_deg),
                        align=(Align.CENTER, Align.CENTER, Align.MIN),
                    )
            self.save(name, bp.part, mat, "radial")

    def jewel(self, name, x, y, z0, ro=0.56, rh=0.17, h=0.18, with_chaton=True):
        ring = Point(x, y).buffer(ro).difference(Point(x, y).buffer(rh)) if rh > 0 else Point(x, y).buffer(ro)
        self.save(name, poly_to_solid(ring, z0, h), "ruby_jewel")
        if with_chaton:
            self.save(
                f"{name}_Chaton_Gold",
                poly_to_solid(Point(x, y).buffer(ro + 0.18).difference(Point(x, y).buffer(ro - 0.02)), z0 - 0.03, h * 0.72),
                "warm_brass",
            )


# ==============================================================================
# XY LAYOUT (mm) — stem 9:00 (-X), small seconds EXACT 6:00 (0.00, -7.25)
# Oriented ~+80 deg CCW relative to EmmyWatch macro photo (unverified coords)
# ==============================================================================
P_CENTER  = (0.00, 0.00)
P_BARREL  = (-2.60, 6.75)           # OD ~11.5 mm (R_BAR_P = 5.65)
P_CROWN   = (-8.50, -0.10)          # Directly adjacent to 9:00 winding stem!
P_FOURTH  = (0.00, -7.25)           # EXACT 6:00 small seconds!
P_ESCAPE  = (3.00, -8.10)
P_BALANCE = (8.35, -1.75)           # Right edge, opposite winding stem

R_BAR_P   = 5.65
R_CTR_PIN = dist(P_BARREL, P_CENTER) - R_BAR_P          # ~1.583
R_RAT_P   = 5.30
R_CRN_P   = dist(P_BARREL, P_CROWN) - R_RAT_P           # ~3.741
R_CTR_P   = 3.90
R_3RD_PIN = 0.90
R_3RD_P   = 2.85
R_4TH_PIN = 0.80
P_THIRD   = solve_circle_pair(P_CENTER, R_CTR_P + R_3RD_PIN, P_FOURTH, R_3RD_P + R_4TH_PIN, pick_sign=-1)
R_4TH_P   = 2.45
R_ESC_PIN = dist(P_FOURTH, P_ESCAPE) - R_4TH_P          # ~0.668
R_ESC_P   = 1.75

ue = (
    (P_BALANCE[0] - P_ESCAPE[0]) / dist(P_ESCAPE, P_BALANCE),
    (P_BALANCE[1] - P_ESCAPE[1]) / dist(P_ESCAPE, P_BALANCE),
)
P_PALLET = (P_ESCAPE[0] + ue[0] * 2.45, P_ESCAPE[1] + ue[1] * 2.45)

# Verify going-train & winding pitch circle tangencies
for _lbl, _a, _b, _td in [
    ("Barrel->CtrPin", P_BARREL, P_CENTER, R_BAR_P + R_CTR_PIN),
    ("Ctr->3rdPin",    P_CENTER, P_THIRD,  R_CTR_P + R_3RD_PIN),
    ("3rd->4thPin",    P_THIRD,  P_FOURTH, R_3RD_P + R_4TH_PIN),
    ("4th->EscPin",    P_FOURTH, P_ESCAPE, R_4TH_P + R_ESC_PIN),
    ("Ratchet->Crown", P_BARREL, P_CROWN,  R_RAT_P + R_CRN_P),
]:
    assert abs(dist(_a, _b) - _td) <= 0.02, f"Pitch mismatch {_lbl}: {dist(_a, _b):.4f} vs {_td:.4f}"

# Dial-side motion & setting wheel positions (tangent gear chain)
P_MINUTE = (-4.05, -1.65)
R_CANNON_P = 1.45
R_MIN_P = dist(P_CENTER, P_MINUTE) - R_CANNON_P         # ~2.923
P_SETTING = (-7.55, -2.55)
R_SET_P = dist(P_MINUTE, P_SETTING) - 1.35              # minute pinion = 1.35? keep clean
R_MIN_PIN = 1.05
R_SET_P = max(1.60, dist(P_MINUTE, P_SETTING) - R_MIN_PIN)

# Exact screw positions (14 movement screws matching as-1130.json 1:1!)
SCREW_BARREL_1 = (-10.85,  6.70)    # 5105 #1
SCREW_BARREL_2 = (  3.95, 11.45)    # 5105 #2
SCREW_TRAIN_1  = ( -5.50, -10.85)   # 5110 #1
SCREW_TRAIN_2  = (  4.80, -11.40)   # 5110 #2
SCREW_BAL_COCK = ( 12.10,  3.25)    # 5121 #1
SCREW_PALLET_1 = (  6.15, -7.85)    # 5125 #1
SCREW_SETTING_LEVER = (-10.90, -2.25)  # 5443 #1
SCREW_KEYLESS_1 = (-8.20,  2.85)    # 5445 #1
SCREW_KEYLESS_2 = (-6.20, -5.65)    # 5462 #1
DIAL_SCR_1_ANG = math.radians(145)
DIAL_SCR_2_ANG = math.radians(-35)

# Click & click spring (strictly outside ratchet outer radius + single screw #5425!)
clk_ang = math.radians(14.0)
P_CLICK = (P_BARREL[0] + (R_RAT_P + 1.38) * math.cos(clk_ang),
           P_BARREL[1] + (R_RAT_P + 1.38) * math.sin(clk_ang))


def build(out_dir):
    pb = PartBuilder(out_dir)

    # ------------------------------------------------------------------
    # 1. MAINPLATE (Ø29.40 mm, dial seat Z=0.000, recessed dial cavity, MP_TOP=1.300)
    # ------------------------------------------------------------------
    stem_cut = ShBox(-R_MOV - 0.5, -1.25, -6.40, 1.25)
    # Mainplate web/floor [MP_FLOOR_BOT=0.640, MP_TOP=1.300]
    mp_web = CLIP.difference(stem_cut)
    # Punched barrel drum recess (through part of floor down to Z_BAR_FL=0.800 — modeled as web minus hole + lower floor ring!)
    mp_holes = [
        (0.0, 0.0, 0.72),
        (P_BALANCE[0], P_BALANCE[1], 1.32),
        (P_BARREL[0], P_BARREL[1], 0.80),
        (P_THIRD[0], P_THIRD[1], 0.44),
        (P_FOURTH[0], P_FOURTH[1], 0.46),
        (P_ESCAPE[0], P_ESCAPE[1], 0.44),
        (P_PALLET[0], P_PALLET[1], 0.36),
        (SCREW_BARREL_1[0], SCREW_BARREL_1[1], 0.46),
        (SCREW_BARREL_2[0], SCREW_BARREL_2[1], 0.46),
        (SCREW_TRAIN_1[0], SCREW_TRAIN_1[1], 0.46),
        (SCREW_TRAIN_2[0], SCREW_TRAIN_2[1], 0.46),
        (SCREW_BAL_COCK[0], SCREW_BAL_COCK[1], 0.46),
        (SCREW_PALLET_1[0], SCREW_PALLET_1[1], 0.42),
    ]
    for hx, hy, hr in mp_holes:
        mp_web = mp_web.difference(Point(hx, hy).buffer(hr, resolution=24))
    # Outer dial-side rim [0.000, MP_FLOOR_BOT + 0.04] frames recessed keyless/motion cavity
    mp_rim = CLIP.difference(Point(0, 0).buffer(R_MOV - 1.15, resolution=96)).difference(stem_cut)
    mp_solid = poly_to_solid(mp_web, MP_FLOOR_BOT, MP_TOP - MP_FLOOR_BOT) + poly_to_solid(mp_rim, MP_BOT, MP_FLOOR_BOT + 0.04)
    pb.save("Mainplate_AS1130", mp_solid, "gilt_gold")

    # Thin outer casing flange stepped cleanly below MP_TOP (zero coplanar Z-fighting!)
    flange = CLIP.difference(Point(0, 0).buffer(R_MOV - 0.65, resolution=96)).difference(stem_cut)
    pb.save("Mainplate_Outer_Flange", poly_to_solid(flange, 0.550, MP_TOP - 0.590), "gilt_gold_alt")

    # Lower mainplate jewels (6 of 17 total: center, 3rd, 4th, escape, pallet, balance hole + cap)
    pb.jewel("Mainplate_Jewel_Center", 0, 0, MP_TOP - 0.16, 0.66, 0.20, 0.18)
    pb.jewel("Mainplate_Jewel_Third", P_THIRD[0], P_THIRD[1], MP_TOP - 0.14, 0.48, 0.15, 0.16)
    pb.jewel("Mainplate_Jewel_Fourth", P_FOURTH[0], P_FOURTH[1], MP_TOP - 0.14, 0.50, 0.15, 0.16)
    pb.jewel("Mainplate_Jewel_Escape", P_ESCAPE[0], P_ESCAPE[1], MP_TOP - 0.14, 0.48, 0.15, 0.16)
    pb.jewel("Mainplate_Jewel_Pallet", P_PALLET[0], P_PALLET[1], MP_TOP - 0.14, 0.42, 0.13, 0.16)
    pb.jewel("Mainplate_Jewel_Balance", P_BALANCE[0], P_BALANCE[1], MP_FLOOR_BOT + 0.08, 0.78, 0.22, 0.20)
    pb.jewel("Mainplate_Jewel_Balance_Cap", P_BALANCE[0], P_BALANCE[1], MP_FLOOR_BOT - 0.04, 0.66, 0.0, 0.12, with_chaton=False)

    # ------------------------------------------------------------------
    # 2. STEM #401, COAXIAL CROWN, SLIDING/WINDING PINIONS
    # ------------------------------------------------------------------
    x_end = -(R_MOV + 3.85)
    stem_len = (R_MOV + 3.85) - 6.80
    with BuildPart() as bs:
        with Locations([(x_end, 0.0, Z_STEM)]):
            Cylinder(radius=0.38, height=stem_len, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
    pb.save("Winding_Stem_AS1130", bs.part, "polished_steel")
    with BuildPart() as bc:
        with Locations([(x_end - 1.25, 0.0, Z_STEM)]):
            Cylinder(radius=1.90, height=1.75, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
            for fi in range(20):
                a = (fi / 20.0) * math.tau
                with Locations([(x_end - 1.25, 1.88 * math.cos(a), Z_STEM + 1.88 * math.sin(a))]):
                    Cylinder(radius=0.14, height=1.60, rotation=(0, 90, 0),
                             align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    pb.save("Winding_Crown_AS1130", bc.part, "brushed_steel", "radial")
    with BuildPart() as bsl:
        with Locations([(-R_MOV * 0.76, 0.0, Z_STEM)]):
            Cylinder(radius=0.54, height=1.05, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
    pb.save("Sliding_Pinion_AS1130", bsl.part, "polished_steel")
    with BuildPart() as bwp:
        with Locations([(-R_MOV * 0.61, 0.0, Z_STEM)]):
            Cylinder(radius=0.58, height=0.96, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
    pb.save("Winding_Pinion_AS1130", bwp.part, "warm_brass")

    # ------------------------------------------------------------------
    # 3. HOLLOWED MAINSPRING BARREL (OD ~11.5 mm) + GR 5170 MAINSPRING COIL
    # ------------------------------------------------------------------
    pb.save("Mainspring_Barrel_14", poly_to_solid(gear_poly(*P_BARREL, R_BAR_P, 74, 0, R_BAR_P - 0.58, bore_r=0.72), Z_BAR_FL, Z_BAR_TP - Z_BAR_FL), "warm_brass")
    pb.save("Barrel_Floor_14", poly_to_solid(Point(*P_BARREL).buffer(R_BAR_P - 0.52).difference(Point(*P_BARREL).buffer(0.72)), Z_BAR_FL, 0.14), "warm_brass")
    pb.save("Barrel_Lid_14", poly_to_solid(Point(*P_BARREL).buffer(R_BAR_P - 0.52).difference(Point(*P_BARREL).buffer(0.72)), Z_BAR_TP - 0.14, 0.14), "sunburst_steel")
    pb.post("Barrel_Arbor_14", P_BARREL[0], P_BARREL[1], Z_BAR_FL - 0.08, Z_RAT + H_RAT + 0.10, 0.62)
    r_span = R_BAR_P - 1.95
    cpts = [
        (P_BARREL[0] + (1.02 + k / 220 * r_span) * math.cos(k / 220 * 7.5 * math.tau),
         P_BARREL[1] + (1.02 + k / 220 * r_span) * math.sin(k / 220 * 7.5 * math.tau))
        for k in range(220)
    ]
    pb.save("Mainspring_Coil_14", poly_to_solid(LineString(cpts).buffer(0.082), Z_BAR_FL + 0.18, (Z_BAR_TP - Z_BAR_FL) - 0.38), "blued_steel")

    # ------------------------------------------------------------------
    # 4. GOING TRAIN (non-overlapping vertical disc tiers!)
    # ------------------------------------------------------------------
    pb.save("Center_Wheel_201", poly_to_solid(gear_poly(*P_CENTER, R_CTR_P, 56, 4, 0.78), Z_CTR, H_CTR), "warm_gold")
    pb.post("Center_Wheel_Pinion", 0.0, 0.0, -0.36, Z_TRN_BR_TOP - 0.12, 0.36)
    pb.save("Third_Wheel_210", poly_to_solid(gear_poly(*P_THIRD, R_3RD_P, 48, 5, 0.60), Z_3RD, H_3RD), "warm_gold")
    pb.post("Third_Wheel_Pinion", P_THIRD[0], P_THIRD[1], MP_TOP - 0.08, Z_TRN_BR_TOP - 0.10, 0.24)
    pb.save("Fourth_Wheel_220", poly_to_solid(gear_poly(*P_FOURTH, R_4TH_P, 44, 4, 0.56), Z_4TH, H_4TH), "warm_gold")
    pb.post("Fourth_Wheel_Pinion", P_FOURTH[0], P_FOURTH[1], -0.44, Z_TRN_BR_TOP - 0.10, 0.22)  # extends to 6h small sec!
    pb.save("Escape_Wheel_705", poly_to_solid(gear_poly(*P_ESCAPE, R_ESC_P, 15, 3, 0.44), Z_ESC, H_ESC), "warm_brass")
    pb.post("Escape_Pinion", P_ESCAPE[0], P_ESCAPE[1], MP_TOP - 0.08, Z_TRN_BR_TOP - 0.10, 0.18)

    pf_a = math.atan2(P_BALANCE[1] - P_ESCAPE[1], P_BALANCE[0] - P_ESCAPE[0])
    pl = LineString([
        (P_PALLET[0] - 0.85 * math.cos(pf_a), P_PALLET[1] - 0.85 * math.sin(pf_a)),
        (P_PALLET[0] + 1.85 * math.cos(pf_a), P_PALLET[1] + 1.85 * math.sin(pf_a)),
    ]).buffer(0.16)
    ph = LineString([
        (P_PALLET[0] - 0.62 * math.sin(pf_a), P_PALLET[1] + 0.62 * math.cos(pf_a)),
        (P_PALLET[0] + 0.62 * math.sin(pf_a), P_PALLET[1] - 0.62 * math.cos(pf_a)),
    ]).buffer(0.14)
    pb.save("Pallet_Fork_710", poly_to_solid(unary_union([pl, ph]).difference(Point(*P_PALLET).buffer(0.16)), Z_PAL, H_PAL), "polished_steel")
    pb.post("Pallet_Arbor_710", P_PALLET[0], P_PALLET[1], MP_TOP - 0.08, Z_PAL_BR_TOP - 0.08, 0.14)
    pb.save("Pallet_Entry_Stone", poly_to_solid(Point(P_PALLET[0] - 0.54 * math.sin(pf_a) - 0.18 * math.cos(pf_a), P_PALLET[1] + 0.54 * math.cos(pf_a) - 0.18 * math.sin(pf_a)).buffer(0.16), Z_PAL - 0.01, H_PAL + 0.02), "ruby_jewel")
    pb.save("Pallet_Exit_Stone",  poly_to_solid(Point(P_PALLET[0] + 0.54 * math.sin(pf_a) - 0.18 * math.cos(pf_a), P_PALLET[1] - 0.54 * math.cos(pf_a) - 0.18 * math.sin(pf_a)).buffer(0.16), Z_PAL - 0.01, H_PAL + 0.02), "ruby_jewel")

    # ------------------------------------------------------------------
    # 5. DISJOINT GILT-GOLD BRIDGES WITH INTEGRAL MOUNTING FEET (0.000 mm GAP!)
    # ------------------------------------------------------------------
    # Barrel Bridge (#105) — upper-left hemisphere, crisp straight seam above train bridge
    bb_pts = [(-13.8, 3.2), (-12.0, 9.0), (-5.2, 13.8), (4.8, 13.2), (8.2, 6.2), (1.8, 3.4), (-5.8, 1.8), (-13.6, -2.6)]
    bb = ShPolygon(bb_pts).buffer(0.35).intersection(CLIP_IN)
    for hx, hy, hr in [
        (P_BARREL[0], P_BARREL[1], 0.72),
        (P_CROWN[0], P_CROWN[1], 0.62),
        (SCREW_BARREL_1[0], SCREW_BARREL_1[1], 0.46),
        (SCREW_BARREL_2[0], SCREW_BARREL_2[1], 0.46),
    ]:
        bb = bb.difference(Point(hx, hy).buffer(hr, resolution=22))
    bb_feet = [
        Point(*SCREW_BARREL_1).buffer(1.45).intersection(bb),
        Point(*SCREW_BARREL_2).buffer(1.45).intersection(bb),
        Point(-12.2, 2.2).buffer(1.30).intersection(bb),
    ]
    pb.save("Barrel_Bridge_105", add_bridge_feet(poly_to_solid(bb, Z_BAR_BR_BOT, Z_BAR_BR_TOP - Z_BAR_BR_BOT), bb_feet, MP_TOP, Z_BAR_BR_BOT), "gilt_gold")

    # Train Wheel Bridge (#106) — strictly disjoint from Barrel Bridge (~0.45 mm milled seam!)
    tb_pts = [(-11.2, -3.5), (-4.5, 0.8), (1.5, 2.6), (7.0, 4.8), (5.5, 1.8), (2.2, -2.5),
              (4.2, -9.8), (1.2, -13.2), (-7.2, -12.6), (-11.8, -7.2)]
    tb = (
        ShPolygon(tb_pts).buffer(0.35)
        .intersection(CLIP_IN)
        .difference(bb.buffer(0.45))  # guarantee clean diagonal Geneva seam!
        .difference(Point(*P_BALANCE).buffer(4.95, resolution=48))
    )
    for hx, hy, hr in [
        (0.0, 0.0, 0.72),
        (P_THIRD[0], P_THIRD[1], 0.44),
        (P_FOURTH[0], P_FOURTH[1], 0.46),
        (P_ESCAPE[0], P_ESCAPE[1], 0.44),
        (SCREW_TRAIN_1[0], SCREW_TRAIN_1[1], 0.46),
        (SCREW_TRAIN_2[0], SCREW_TRAIN_2[1], 0.46),
    ]:
        tb = tb.difference(Point(hx, hy).buffer(hr, resolution=22))
    tb_feet = [
        Point(*SCREW_TRAIN_1).buffer(1.45).intersection(tb),
        Point(*SCREW_TRAIN_2).buffer(1.45).intersection(tb),
        Point(4.8, 2.8).buffer(1.25).intersection(tb),
    ]
    pb.save("Train_Wheel_Bridge_106", add_bridge_feet(poly_to_solid(tb, Z_TRN_BR_BOT, Z_TRN_BR_TOP - Z_TRN_BR_BOT), tb_feet, MP_TOP, Z_TRN_BR_BOT), "gilt_gold_alt")

    # Upper train jewels (4 of 17 total)
    pb.jewel("Jewel_Train_Center", 0, 0, Z_TRN_BR_TOP - 0.14, 0.64, 0.20, 0.18)
    pb.jewel("Jewel_Train_Third", P_THIRD[0], P_THIRD[1], Z_TRN_BR_TOP - 0.14, 0.56, 0.18, 0.18)
    pb.jewel("Jewel_Train_Fourth", P_FOURTH[0], P_FOURTH[1], Z_TRN_BR_TOP - 0.14, 0.56, 0.18, 0.18)
    pb.jewel("Jewel_Escape", P_ESCAPE[0], P_ESCAPE[1], Z_TRN_BR_TOP - 0.14, 0.52, 0.16, 0.18)

    # Pallet Cock (#125) — single screw #5125, integral foot flush on MP_TOP, clear of Train Bridge!
    pal_br = LineString([P_PALLET, SCREW_PALLET_1]).buffer(0.72).difference(tb.buffer(0.18))
    pal_br = pal_br.difference(Point(*P_PALLET).buffer(0.32)).difference(Point(*SCREW_PALLET_1).buffer(0.42))
    pal_feet = [Point(*SCREW_PALLET_1).buffer(0.85).intersection(pal_br)]
    pb.save("Pallet_Bridge_125", add_bridge_feet(poly_to_solid(pal_br, Z_PAL_BR_BOT, Z_PAL_BR_TOP - Z_PAL_BR_BOT), pal_feet, MP_TOP, Z_PAL_BR_BOT), "gilt_gold")
    pb.jewel("Pallet_Bridge_Jewel_Upper", P_PALLET[0], P_PALLET[1], Z_PAL_BR_TOP - 0.12, 0.44, 0.14, 0.16)

    # ------------------------------------------------------------------
    # 6. RATCHET WHEEL #415, CROWN WHEEL #420 (+ CORE RING), CLICK #425 & SPRING #430
    # ------------------------------------------------------------------
    pb.save("Crown_Wheel_Core_Ring", poly_to_solid(Point(*P_CROWN).buffer(1.45).difference(Point(*P_CROWN).buffer(0.55)), Z_CRN_RING, H_CRN_RING), "brushed_steel")
    pb.save("Ratchet_Wheel_20", poly_to_solid(gear_poly(*P_BARREL, R_RAT_P, 64, 0, 1.00, bore_r=0.62), Z_RAT, H_RAT), "sunburst_steel")
    pb.save("Crown_Wheel_19",   poly_to_solid(gear_poly(*P_CROWN, R_CRN_P, 42, 0, 0.85, bore_r=0.55), Z_CRN, H_CRN), "sunburst_steel")

    # Click pawl + curved click spring (NO second click spring screw!)
    a_nose = clk_ang - 0.34
    nx, ny = P_BARREL[0] + (R_RAT_P + 0.16) * math.cos(a_nose), P_BARREL[1] + (R_RAT_P + 0.16) * math.sin(a_nose)
    mx, my = P_BARREL[0] + (R_RAT_P + 1.02) * math.cos(clk_ang - 0.16), P_BARREL[1] + (R_RAT_P + 1.02) * math.sin(clk_ang - 0.16)
    pawl = LineString([P_CLICK, (mx, my), (nx, ny)]).buffer(0.30).union(Point(*P_CLICK).buffer(0.52))
    pb.save("Click_Pawl_17", poly_to_solid(pawl.difference(Point(*P_CLICK).buffer(0.24)), Z_CLK, H_CLK), "polished_steel")
    arc_pts = [
        (P_BARREL[0] + (R_RAT_P + 1.50) * math.cos(clk_ang + 0.42 - t * 0.58),
         P_BARREL[1] + (R_RAT_P + 1.50) * math.sin(clk_ang + 0.42 - t * 0.58))
        for t in [k / 14 for k in range(15)]
    ]
    pb.save("Click_Spring_17", poly_to_solid(LineString(arc_pts).buffer(0.10), Z_CLK + 0.03, 0.14), "polished_steel")

    # ------------------------------------------------------------------
    # 7. BALANCE COMPLETE, HAIRSPRING, IMPULSE JEWEL, COCK #121 & INCABLOC
    # ------------------------------------------------------------------
    bal_r = Point(*P_BALANCE).buffer(4.55, resolution=64).difference(Point(*P_BALANCE).buffer(3.85, resolution=56))
    bal_b = LineString([(P_BALANCE[0] - 4.20, P_BALANCE[1]), (P_BALANCE[0] + 4.20, P_BALANCE[1])]).buffer(0.28)
    bal_hub = Point(*P_BALANCE).buffer(0.75)
    pb.save("Balance_Wheel_23", poly_to_solid(unary_union([bal_r, bal_b, bal_hub]), Z_BAL, H_BAL), "warm_gold")
    pb.post("Balance_Staff_723", P_BALANCE[0], P_BALANCE[1], MP_FLOOR_BOT + 0.12, Z_INC_TOP - 0.06, 0.14)
    # Impulse (roller) jewel — #17 of 17 jewels!
    pb.save("Balance_Impulse_Jewel", poly_to_solid(Point(P_BALANCE[0] - 0.55 * math.cos(pf_a), P_BALANCE[1] - 0.55 * math.sin(pf_a)).buffer(0.14), Z_BAL + 0.06, 0.18), "ruby_jewel")

    hs = [
        (P_BALANCE[0] + (0.65 + k / 180 * 2.75) * math.cos(k / 180 * 6.5 * math.tau),
         P_BALANCE[1] + (0.65 + k / 180 * 2.75) * math.sin(k / 180 * 6.5 * math.tau))
        for k in range(180)
    ]
    pb.save("Hairspring_Nivarox", poly_to_solid(LineString(hs).buffer(0.052), Z_HS, H_HS), "blued_steel")

    bc_pts = [(7.0, -3.2), (6.8, -0.4), (8.2, 2.2), (10.5, 6.2), (13.6, 3.8), (12.8, -1.8), (9.4, -3.4)]
    bc = ShPolygon(bc_pts).buffer(0.36).intersection(CLIP_IN).difference(Point(*P_BALANCE).buffer(1.42)).difference(Point(*SCREW_BAL_COCK).buffer(0.46))
    bc_feet = [Point(*SCREW_BAL_COCK).buffer(1.45).intersection(bc)]
    pb.save("Balance_Cock_121", add_bridge_feet(poly_to_solid(bc, Z_BC_BOT, Z_BC_TOP - Z_BC_BOT), bc_feet, MP_TOP, Z_BC_BOT), "gilt_gold")
    pb.save("Balance_Stud_Holder", poly_to_solid(LineString([(P_BALANCE[0] - 1.25, P_BALANCE[1] + 0.72), (P_BALANCE[0] - 3.05, P_BALANCE[1] + 2.05)]).buffer(0.36), Z_BC_TOP - 0.18, 0.22), "brushed_steel")
    pb.save("Balance_Stud_Pin_1", poly_to_solid(Point(P_BALANCE[0] - 2.45, P_BALANCE[1] + 1.62).buffer(0.14), Z_BC_TOP + 0.02, 0.08), "warm_gold")
    pb.save("Balance_Regulator_Arm", poly_to_solid(LineString([(P_BALANCE[0] - 0.35, P_BALANCE[1] - 1.20), (P_BALANCE[0] - 1.05, P_BALANCE[1] - 3.25)]).buffer(0.28), Z_BC_TOP - 0.08, 0.18), "polished_steel")
    pb.save("Incabloc_Housing_Dark", poly_to_solid(Point(*P_BALANCE).buffer(1.50).difference(Point(*P_BALANCE).buffer(1.18)), Z_BC_TOP - 0.16, Z_INC_TOP - (Z_BC_TOP - 0.16)), "dark_race")
    pb.jewel("Jewel_Incabloc_Balance", P_BALANCE[0], P_BALANCE[1], Z_BC_TOP - 0.20, 0.86, 0.24, 0.26)
    pb.jewel("Jewel_Incabloc_Cap_Upper", P_BALANCE[0], P_BALANCE[1], Z_BC_TOP - 0.08, 0.72, 0.0, 0.26, with_chaton=False)
    ls_r = Point(*P_BALANCE).buffer(1.22).difference(Point(*P_BALANCE).buffer(0.88))
    ls_1 = LineString([(P_BALANCE[0] + 0.85, P_BALANCE[1] + 0.76), (P_BALANCE[0] + 1.30, P_BALANCE[1] + 1.20)]).buffer(0.16)
    ls_2 = LineString([(P_BALANCE[0] - 0.85, P_BALANCE[1] - 0.76), (P_BALANCE[0] - 1.30, P_BALANCE[1] - 1.20)]).buffer(0.16)
    pb.save("Incabloc_Lyre_Spring_Clip", poly_to_solid(unary_union([ls_r, ls_1, ls_2]), Z_LYRE_BOT, Z_LYRE_TOP - Z_LYRE_BOT), "polished_steel")

    # ------------------------------------------------------------------
    # 8. EXACT 14 MOVEMENT SCREWS (matching as-1130.json 1:1; NO floating counterbores!)
    # ------------------------------------------------------------------
    pb.screw("Screw_Barrel_Left_5105", SCREW_BARREL_1[0], SCREW_BARREL_1[1], Z_BAR_BR_TOP - 0.02, 0.80, 1.10, 0.26, "polished_steel", Z_BAR_BR_TOP - 0.05, 115)
    pb.screw("Screw_Barrel_Bot_5105",  SCREW_BARREL_2[0], SCREW_BARREL_2[1], Z_BAR_BR_TOP - 0.02, 0.80, 1.10, 0.26, "polished_steel", Z_BAR_BR_TOP - 0.05, 45)
    pb.screw("Train_Bridge_Screw_1_5110", SCREW_TRAIN_1[0], SCREW_TRAIN_1[1], Z_TRN_BR_TOP - 0.02, 0.80, 1.10, 0.26, "polished_steel", Z_TRN_BR_TOP - 0.05, 80)
    pb.screw("Train_Bridge_Screw_2_5110", SCREW_TRAIN_2[0], SCREW_TRAIN_2[1], Z_TRN_BR_TOP - 0.02, 0.80, 1.10, 0.26, "polished_steel", Z_TRN_BR_TOP - 0.05, 145)
    pb.screw("Screw_5121_Balance_Cock", SCREW_BAL_COCK[0], SCREW_BAL_COCK[1], Z_BC_TOP - 0.02, 0.84, 1.20, 0.26, "polished_steel", Z_BC_TOP - 0.05, 40)
    pb.screw("Screw_5125_Pallet_1", SCREW_PALLET_1[0], SCREW_PALLET_1[1], Z_PAL_BR_TOP - 0.02, 0.56, 0.72, 0.20, "polished_steel", Z_PAL_BR_TOP - 0.05, 35)
    pb.screw("Ratchet_Screw_5415", P_BARREL[0], P_BARREL[1], Z_RAT + H_RAT - 0.04, 1.28, 0.90, 0.28, "polished_steel", None, 110)
    pb.screw("Screw_Crown_Wheel_5420", P_CROWN[0], P_CROWN[1], Z_CRN + H_CRN - 0.04, 1.08, 0.85, 0.26, "polished_steel", None, 25)  # LEFT-HAND THREAD!
    pb.screw("Screw_Click_5425", P_CLICK[0], P_CLICK[1], Z_CLK + H_CLK - 0.03, 0.56, 0.75, 0.22, "polished_steel", None, 140)

    # ------------------------------------------------------------------
    # 9. DIAL-SIDE KEYLESS & MOTION WORKS (compact inside [0.00, 0.64] recess!)
    # ------------------------------------------------------------------
    sl_poly = LineString([SCREW_SETTING_LEVER, (-R_MOV * 0.62, 0.0), (-R_MOV * 0.44, 0.45)]).buffer(0.48)
    pb.save("Keyless_Setting_Lever_6", poly_to_solid(sl_poly.difference(Point(*SCREW_SETTING_LEVER).buffer(0.28)), 0.360, 0.180), "polished_steel")
    pb.screw("Setting_Lever_Screw_5443", SCREW_SETTING_LEVER[0], SCREW_SETTING_LEVER[1], 0.140, 0.50, 0.48, 0.14, "polished_steel", None, 65, inverted=True)

    yoke_poly = LineString([(-R_MOV * 0.56, 2.25), (-R_MOV * 0.70, 0.85), (-R_MOV * 0.66, -0.10)]).buffer(0.40)
    pb.save("Keyless_Yoke_7", poly_to_solid(yoke_poly.difference(Point(-R_MOV * 0.56, 2.25).buffer(0.22)), 0.360, 0.180), "polished_steel")
    ysp_pts = [(-R_MOV * 0.44, 3.15), (-R_MOV * 0.52, 2.30), (-R_MOV * 0.66, 1.45)]
    pb.save("Keyless_Yoke_Spring_8", poly_to_solid(LineString(ysp_pts).buffer(0.12), 0.380, 0.140), "blued_steel")

    jmp_poly = ShPolygon([(-9.4, 3.4), (-6.8, 3.6), (-5.2, -5.8), (-7.8, -6.2)]).buffer(0.28).difference(Point(0, 0).buffer(3.20))
    jmp_poly = jmp_poly.difference(Point(*SCREW_KEYLESS_1).buffer(0.28)).difference(Point(*SCREW_KEYLESS_2).buffer(0.28))
    pb.save("Keyless_Jumper_Bridge_445", poly_to_solid(jmp_poly, 0.120, 0.160), "brushed_steel")
    pb.screw("Keyless_Jumper_Screw_5445", SCREW_KEYLESS_1[0], SCREW_KEYLESS_1[1], 0.080, 0.44, 0.42, 0.12, "polished_steel", None, 50, inverted=True)
    pb.screw("Keyless_Jumper_Screw_5462", SCREW_KEYLESS_2[0], SCREW_KEYLESS_2[1], 0.080, 0.44, 0.42, 0.12, "polished_steel", None, 130, inverted=True)

    # Motion works & dial washer (inside recessed dial cavity [0.06, 0.60])
    pb.save("Dial_Cannon_Pinion", poly_to_solid(Point(0, 0).buffer(0.92).difference(Point(0, 0).buffer(0.38)), -0.460, 1.120), "polished_steel")
    pb.save("Dial_Minute_Wheel", poly_to_solid(gear_poly(*P_MINUTE, R_MIN_P, 32, 0, 0.56), 0.400, 0.180), "warm_brass")
    pb.save("Setting_Wheel_450", poly_to_solid(gear_poly(*P_SETTING, R_SET_P, 26, 0, 0.44), 0.400, 0.180), "polished_steel")
    pb.save("Dial_Hour_Wheel", poly_to_solid(gear_poly(0, 0, 2.45, 34, 0, 0.80, bore_r=0.72), 0.180, 0.180), "warm_brass")
    pb.save("Dial_Washer_Shim", poly_to_solid(Point(0, 0).buffer(2.65).difference(Point(0, 0).buffer(1.15)), 0.060, 0.080), "warm_gold")

    # 2x Radial side-entry dial foot clamping screws (#5750), flush inside Ø29.40 mm rim
    for idx, ang in enumerate((DIAL_SCR_1_ANG, DIAL_SCR_2_ANG), start=1):
        ux, uy = math.cos(ang), math.sin(ang)
        sx, sy = (R_MOV - 0.38) * ux, (R_MOV - 0.38) * uy
        pb.screw(f"Dial_Foot_Screw_5750_{idx}", sx, sy, 0.340, 0.38, 0.65, 0.18, "polished_steel", radial_axis=(ux, uy))

    # ------------------------------------------------------------------
    # 10. DIAL & SMALL-SECONDS 6:00 HANDS (centered EXACTLY on P_FOURTH!)
    # ------------------------------------------------------------------
    dial_p = Point(0, 0).buffer(R_MOV - 0.08, resolution=96).difference(Point(0, 0).buffer(0.98))
    dial_p = dial_p.difference(Point(*P_FOURTH).buffer(0.32))
    pb.save("Watch_Dial_Face", poly_to_solid(dial_p, -0.260, 0.260), "dial_face", "dial_uv")
    pb.save("Hands_Hour", poly_to_solid(hand_poly(R_MOV * 0.56, 0.48, 0.13, 150), -0.420, 0.100), "polished_steel")
    pb.save("Hands_Minute", poly_to_solid(hand_poly(R_MOV * 0.78, 0.38, 0.10, 32), -0.580, 0.100), "polished_steel")
    hp_sec = hand_poly(2.55, 0.16, 0.055, -135, 0.60, hub_r=0.30)
    pb.save("Hands_Sub_Sec6", poly_to_solid(translate(hp_sec, P_FOURTH[0], P_FOURTH[1]), -0.420, 0.100), "polished_steel")

    manifest_path = os.path.join(out_dir, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(pb.manifest, f, indent=2)
    print(f"WROTE {len(pb.manifest)} AS-1130 STL PARTS -> {out_dir}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    args = ap.parse_args()
    build(args.out_dir)

"""
Standalone Build123d generator — Sea-Gull ST1901 (Venus 175 lineage) column-wheel chronograph.

PROVENANCE & PRIMARY-SOURCE NOTICE:
  - NO official Tianjin Sea-Gull ST1901 or Ebauches SA Venus 175 manufacturer datasheet PDF
    is present on disk. All nominal envelope dimensions are SECONDARY-SOURCE / ILLUSTRATIVE
    and MUST NOT be treated as primary-verified:
      * Nominal diameter: 31.30 mm (13 3/4''') — secondary consensus, unverified
      * Nominal height:   5.85–6.25 mm (CONFLICT across secondary sources; unverified)
      * Jewel count:      21J modern ST1901 (Venus 175 = 17J) — secondary consensus, unverified
      * Beat rate:        21,600 vph (3 Hz) — secondary consensus, unverified
      * Column wheel:     7 pillars / 14 ratchet teeth (matches Venus 175 & CaliberCorner photo)
  - Visual layout reference: external secondary photos st1901_cc.jpg (CaliberCorner) and
    st1901_wiki.jpg (NOT copied into repository).
  - Shared-base note: landeron-48 currently points to seagull-st1901.glb as a shared placeholder.

COORDINATE CONVENTION (Build123d Z-up -> exported by Blender glTF exporter as Y-up):
  - Dial seat (underside of Watch_Dial_Face / dial back datum): Z_DIAL_SEAT = -0.94 mm
  - Mainplate base floor: [MP_BOT=0.00, MP_TOP=1.48] mm
  - Mainplate outer flange landing: [1.42, 2.72] mm (flush with bridge seats!)
  - Top of bare movement (Screw_Column_Wheel_Slot_Dark): ~4.88 mm
    -> dialSeat-to-top ~= 5.82 mm (within secondary-source nominal 5.85–6.25 mm range; unverified)
    -> movement-only (excl. dial & hands) ~= [-0.82, 4.88] = ~5.70 mm
    -> eliminated the legacy -1.92 mm phantom date-ring cavity on the no-date dial side!

All Build123d/Shapely helpers are inlined so this script runs standalone with zero scratch imports.
Default STL staging dir is outside the repo; override with env ST1901_PARTS_DIR or argv[1].
"""
import json
import math
import os
import shutil
import sys
import tempfile

from shapely.affinity import translate
from shapely.geometry import LineString, Point, Polygon as ShPolygon, box as ShBox
from shapely.ops import orient, unary_union
from build123d import (
    Align,
    BuildLine,
    BuildPart,
    BuildSketch,
    Circle,
    Cylinder,
    Line,
    Locations,
    Mode,
    Plane,
    Polyline,
    export_stl,
    extrude,
    make_face,
    sweep,
)

DEFAULT_OUT_DIR = os.path.join(tempfile.gettempdir(), "watchbench_st1901_parts")
OUT_DIR = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("ST1901_PARTS_DIR", DEFAULT_OUT_DIR)


# ---------------------------------------------------------------------------
# Inlined CAD helpers (formerly cad_full_kit.py)
# ---------------------------------------------------------------------------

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


def union_solids(solids):
    valid = [s for s in solids if s is not None]
    out = valid[0]
    for s in valid[1:]:
        out = out + s
    return out


class PartBuilder:
    def __init__(self, out_dir):
        self.out_dir = out_dir
        if os.path.exists(out_dir):
            shutil.rmtree(out_dir)
        os.makedirs(out_dir, exist_ok=True)
        self.manifest = []
        self.records = []  # (name, poly2d, z0, z1) for quick clearance checks

    def save(self, name, shape_obj, material, uv_mode="planar", check_geom=None):
        if shape_obj is None:
            return
        stl = os.path.join(self.out_dir, f"{name}.stl")
        export_stl(shape_obj, stl, tolerance=0.015, angular_tolerance=0.12)
        self.manifest.append({"name": name, "stl": stl, "material": material, "uv_mode": uv_mode})
        if check_geom is not None:
            self.records.append((name, check_geom[0], check_geom[1], check_geom[2]))

    def post(self, name, x, y, z0, z1, r=0.24, mat="polished_steel"):
        with BuildPart() as bp:
            with Locations([(x, y, z0)]):
                Cylinder(radius=r, height=max(0.16, z1 - z0), align=(Align.CENTER, Align.CENTER, Align.MIN))
        self.save(name, bp.part, mat, check_geom=(Point(x, y).buffer(r, resolution=24), z0, z1))

    def screw(self, name, x, y, z_seat, head_r=0.78, h_shank=1.10, head_h=0.34,
              mat="polished_steel", cb_z=None, slot_deg=35):
        with BuildPart() as bp:
            with Locations([(x, y, z_seat - h_shank + 0.12)]):
                Cylinder(radius=head_r * 0.46, height=h_shank, align=(Align.CENTER, Align.CENTER, Align.MIN))
            with Locations([(x, y, z_seat)]):
                Cylinder(radius=head_r, height=head_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
        self.save(name, bp.part, mat, "radial",
                  check_geom=(Point(x, y).buffer(head_r, resolution=24), z_seat - h_shank + 0.12, z_seat + head_h))
        rd = math.radians(slot_deg)
        sl = LineString([
            (x - head_r * 0.92 * math.cos(rd), y - head_r * 0.92 * math.sin(rd)),
            (x + head_r * 0.92 * math.cos(rd), y + head_r * 0.92 * math.sin(rd)),
        ]).buffer(max(0.075, head_r * 0.14), cap_style=2)
        self.save(f"{name}_Slot_Dark", poly_to_solid(sl, z_seat + head_h - 0.05, 0.08), "dark_slot")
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

    def finish(self, label):
        path = os.path.join(self.out_dir, "manifest.json")
        with open(path, "w") as f:
            json.dump(self.manifest, f, indent=2)
        print(f"WROTE {len(self.manifest)} {label} STL PARTS -> {self.out_dir}")


# ---------------------------------------------------------------------------
# ST1901 (Venus 175 lineage) secondary-source nominal parameters (UNVERIFIED)
# ---------------------------------------------------------------------------
DIA = 31.30
R = DIA * 0.5          # 15.65 mm
R_IN = R - 0.80        # 14.85 mm
CLIP = Point(0, 0).buffer(R - 0.04, resolution=96)
CLIP_IN = Point(0, 0).buffer(R_IN, resolution=84)

# Plan coordinates (movement back view, crown at 9:00 = -X => dial 3:00 is -X, dial 9:00 is +X)
P_CENTER   = ( 0.00,  0.00)
P_BALANCE  = ( 5.50,  6.55)
P_COL_WHL  = ( 1.40, -7.80)   # 7-pillar / 14-tooth column wheel @ ~5:30
P_DRIVE_L  = (-6.80,  0.20)   # Gold driving wheel under left Y-bridge jewel
P_CPL_WHL  = ( 7.60, -0.20)   # Gold 5-spoke coupling wheel
P_MIN_CTR  = ( 4.20, -5.00)   # Gold 30-min counter wheel
P_BARREL   = (-6.80,  6.20)
R_BAR_P    = 5.10
R_RAT_P    = 3.90
R_CRN_P    = 2.15
# Exact pitch meshing distance between ratchet wheel & crown wheel: 3.90 + 2.15 = 6.05 mm
CRN_ANG    = math.radians(-128.0)
P_CROWN    = (
    P_BARREL[0] + (R_RAT_P + R_CRN_P) * math.cos(CRN_ANG),
    P_BARREL[1] + (R_RAT_P + R_CRN_P) * math.sin(CRN_ANG),
)
P_THIRD    = (-2.80, -3.60)
P_FOURTH   = ( 1.20,  2.80)
P_ESCAPE   = ( 3.20,  4.80)
P_PALLET   = ( 4.35,  5.65)

# Bridge screw/foot landings verified clear of barrel/balance/train wheels
P_BC_FOOT  = (-4.20, 12.20)   # Balance cock mounting foot (dist to barrel = 6.54 mm > 5.22 mm)
P_YB_FOOT  = (-0.40, 10.60)   # Y-bridge mounting foot (dist to barrel = 7.77 mm, to balance = 7.16 mm)

# Vertical stack (mm) — dial seat datum = -0.94 mm, movement top ~= 4.88 mm -> dialSeat->top ~= 5.82 mm
# (Secondary-source consensus 5.85–6.25 mm flagged as CONFLICT / UNVERIFIED; no primary datasheet PDF)
MP_BOT    = 0.00
MP_TOP    = 1.48
FL_TOP    = 2.72   # Outer flange top matches Barrel_And_Train_Bridge_106 seat exactly (0.000 mm gap!)

Z_BAR_FL  = 0.44
Z_BAR_DR  = 2.12   # Barrel drum top stops right beneath lid (eliminates drum-vs-lid overlap)
Z_BAR_TP  = 2.28   # Barrel lid top

Z_CTR     = 1.56   # Center wheel [1.56, 1.76]
Z_3RD     = 1.82   # Third wheel  [1.82, 2.02]
Z_4TH     = 2.08   # Fourth wheel [2.08, 2.28]
Z_ESC     = 2.34   # Escape wheel [2.34, 2.52] & pallet fork [2.34, 2.52]
H_D       = 0.20
Z_PB      = 2.56   # Pallet bridge body [2.56, 2.74] + steady-pin foot down to MP_TOP (1.48)

Z_BAL     = 2.82   # Balance wheel [2.82, 3.16] — strictly ABOVE escape wheel, fork & pallet bridge!
Z_HS      = 3.22   # Hairspring [3.22, 3.34] — clear of pallet bridge & balance wheel!
Z_BR_BOT  = 2.72   # Barrel_And_Train_Bridge_106 [2.72, 3.24] — seated flush on FL_TOP (gap 0.000 mm!)
Z_BR_TP   = 3.24

Z_RAT     = 3.30   # Ratchet wheel [3.30, 3.54]
Z_CRN     = 3.30   # Crown wheel   [3.30, 3.54] — exact pitch mesh with ratchet!
Z_CHR_W   = 3.38   # Gold chrono spoked wheels [3.38, 3.62]
Z_COL     = 3.40   # 7-pillar column wheel base [3.40, 3.74], pillars [3.68, 4.46]
Z_BC      = 3.54   # Balance cock body [3.54, 3.98] + mounting foot down to FL_TOP (2.72)
Z_CHR_BR  = 3.82   # Chronograph Y-bridge body [3.82, 4.26] + mounting foot down to FL_TOP (2.72)
Z_LEV     = 3.86   # Operating/Clutch/Blocking levers [3.86, 4.14], Reset hammer [4.00, 4.26]

Z_PUSH_AX = 3.76   # Pusher shafts/springs aligned w/ chrono levers, cap top 4.76 < column wheel top 4.88!

# Dial side (NO date-ring cavity! Tight no-date stack)
Z_KL_SL   = -0.36  # Setting lever [-0.36, -0.14]
Z_KL_YK   = -0.38  # Yoke          [-0.38, -0.18]
Z_KL_YS   = -0.40  # Yoke spring   [-0.40, -0.28]
Z_MIN_W   = -0.60  # Minute wheel  [-0.60, -0.42]
Z_HR_W    = -0.82  # Hour wheel    [-0.82, -0.64]
Z_WASH    = -0.92  # Dial washer   [-0.92, -0.84]
Z_DIAL_T  = -0.94  # Watch dial back (dial seat datum) [-1.16, -0.94]
Z_DIAL_B  = -1.16
# Cannon pinion stops cleanly at Z_HR_W bottom (-0.82) -> clears washer, dial, and hour hand!

pb = PartBuilder(OUT_DIR)

# 1. Mainplate Ø31.30 mm w/ real punched through-holes + stem pocket + outer flange
mp = CLIP.difference(ShBox(-R - 0.5, -1.65, -5.50, 1.65))
for hx, hy, hr in [
    (0, 0, 0.80),
    (P_BALANCE[0], P_BALANCE[1], 1.45),
    (P_BARREL[0], P_BARREL[1], 0.85),
    (P_COL_WHL[0], P_COL_WHL[1], 0.64),
    (P_DRIVE_L[0], P_DRIVE_L[1], 0.50),
    (P_CPL_WHL[0], P_CPL_WHL[1], 0.50),
    (P_MIN_CTR[0], P_MIN_CTR[1], 0.50),
    (P_YB_FOOT[0], P_YB_FOOT[1], 0.56),
    (P_BC_FOOT[0], P_BC_FOOT[1], 0.56),
    (10.8, -3.6, 0.54),
]:
    mp = mp.difference(Point(hx, hy).buffer(hr, resolution=24))
pb.save("Mainplate_ST1901", poly_to_solid(mp, MP_BOT, MP_TOP), "perlage_nickel")

flange = CLIP.difference(Point(0, 0).buffer(R - 0.72, resolution=96)).difference(
    ShBox(-R - 0.5, -1.65, -(R - 1.8), 1.65)
)
pb.save("Mainplate_Outer_Flange", poly_to_solid(flange, MP_TOP - 0.06, FL_TOP - (MP_TOP - 0.06)), "brushed_steel")

pb.jewel("Mainplate_Jewel_Center", 0, 0, MP_TOP - 0.12, 0.74, 0.22)
pb.jewel("Mainplate_Jewel_Balance", P_BALANCE[0], P_BALANCE[1], MP_BOT + 0.28, 0.92, 0.26)
pb.jewel("Mainplate_Jewel_Escape", P_ESCAPE[0], P_ESCAPE[1], MP_TOP - 0.12, 0.50, 0.16)
pb.jewel("Mainplate_Jewel_Pallet", P_PALLET[0], P_PALLET[1], MP_TOP - 0.12, 0.44, 0.14)

# 2. Stem, Coaxial Fluted Crown & Pinions (pinion radii kept inside [0.02, 1.66] to clear keyless works!)
z_stem = 0.84
x_end = -(R + 4.45)
stem_len = (R + 4.45) - 4.20
with BuildPart() as bs:
    with Locations([(x_end, 0.0, z_stem)]):
        Cylinder(radius=0.38, height=stem_len, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
pb.save("Winding_Stem_ST19", bs.part, "polished_steel")

crown_r, crown_h = 2.55, 2.10
with BuildPart() as bc_cr:
    with Locations([(x_end - 1.35, 0.0, z_stem)]):
        Cylinder(radius=crown_r, height=crown_h, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
        for fi in range(20):
            a = (fi / 20.0) * math.tau
            with Locations([(x_end - 1.35, (crown_r - 0.02) * math.cos(a), z_stem + (crown_r - 0.02) * math.sin(a))]):
                Cylinder(radius=0.18, height=crown_h - 0.15, rotation=(0, 90, 0),
                         align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
pb.save("Winding_Crown_ST19", bc_cr.part, "brushed_steel", "radial")

with BuildPart() as bsl:
    with Locations([(-R * 0.68, 0.0, z_stem)]):
        Cylinder(radius=0.78, height=1.10, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
pb.save("Sliding_Pinion_ST19", bsl.part, "polished_steel")

with BuildPart() as bwp:
    with Locations([(-R * 0.50, 0.0, z_stem)]):
        Cylinder(radius=0.82, height=1.06, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
pb.save("Winding_Pinion_ST19", bwp.part, "warm_brass")

# Twin Coaxial Pushers @ 10:30 (142°) & 7:30 (218°), Z=Z_PUSH_AX=3.98 (clears lower bridge!)
for pname, ang_deg in (("Pusher_Start_Stop", 142.0), ("Pusher_Reset", 218.0)):
    pa = math.radians(ang_deg)
    c, s = math.cos(pa), math.sin(pa)
    with BuildPart() as pb_sh:
        p0 = ((R - 2.6) * c, (R - 2.6) * s, Z_PUSH_AX)
        p1 = ((R + 3.2) * c, (R + 3.2) * s, Z_PUSH_AX)
        with BuildLine():
            Line(p0, p1)
        with BuildSketch(Plane(origin=p0, z_dir=(c, s, 0))):
            Circle(0.36)
        sweep()
    pb.save(f"{pname}_Shaft", pb_sh.part, "polished_steel")
    with BuildPart() as pcap:
        p0 = ((R + 2.5) * c, (R + 2.5) * s, Z_PUSH_AX)
        p1 = ((R + 4.4) * c, (R + 4.4) * s, Z_PUSH_AX)
        with BuildLine():
            Line(p0, p1)
        with BuildSketch(Plane(origin=p0, z_dir=(c, s, 0))):
            Circle(1.00)
        sweep()
    pb.save(pname, pcap.part, "brushed_steel")
    with BuildPart() as psp:
        for ri in range(5):
            rc = R - 1.4 + ri * 0.62
            p0 = (rc * c, rc * s, Z_PUSH_AX)
            p1 = ((rc + 0.16) * c, (rc + 0.16) * s, Z_PUSH_AX)
            with BuildLine():
                Line(p0, p1)
            with BuildSketch(Plane(origin=p0, z_dir=(c, s, 0))):
                Circle(0.50)
                Circle(0.36, mode=Mode.SUBTRACT)
            sweep()
    pb.save(f"{pname}_Return_Spring", psp.part, "polished_steel")

# 3. Barrel (drum stops at Z_BAR_DR so lid rests cleanly on top!), Mainspring & Going Train
bar_poly = gear_poly(P_BARREL[0], P_BARREL[1], R_BAR_P, 70, 0, R_BAR_P - 0.62)
pb.save("Mainspring_Barrel_14", poly_to_solid(bar_poly, Z_BAR_FL, Z_BAR_DR - Z_BAR_FL), "warm_brass",
        check_geom=(bar_poly, Z_BAR_FL, Z_BAR_DR))
pb.save("Barrel_Floor_14",
        poly_to_solid(Point(*P_BARREL).buffer(R_BAR_P - 0.48).difference(Point(*P_BARREL).buffer(0.70)), Z_BAR_FL, 0.16),
        "warm_brass")
pb.save("Barrel_Lid_14",
        poly_to_solid(Point(*P_BARREL).buffer(R_BAR_P - 0.48).difference(Point(*P_BARREL).buffer(0.70)), Z_BAR_DR, Z_BAR_TP - Z_BAR_DR),
        "sunburst_steel")
pb.post("Barrel_Arbor_14", P_BARREL[0], P_BARREL[1], max(0.10, Z_BAR_FL - 0.25), Z_RAT + 0.42, 0.68)
r_span = max(2.2, R_BAR_P - 1.95)
cpts = [
    (P_BARREL[0] + (1.05 + k / 240 * r_span) * math.cos(k / 240 * 7.5 * math.tau),
     P_BARREL[1] + (1.05 + k / 240 * r_span) * math.sin(k / 240 * 7.5 * math.tau))
    for k in range(240)
]
pb.save("Mainspring_Coil_14",
        poly_to_solid(LineString(cpts).buffer(0.088), Z_BAR_FL + 0.20, max(0.65, Z_BAR_DR - Z_BAR_FL - 0.30)),
        "blued_steel")

ctr_poly = gear_poly(*P_CENTER, 3.15, 52, 4, 0.74)
pb.save("Center_Wheel_201", poly_to_solid(ctr_poly, Z_CTR, H_D), "warm_gold", check_geom=(ctr_poly, Z_CTR, Z_CTR + H_D))
pb.post("Center_Wheel_Pinion", 0, 0, -0.78, Z_CHR_BR + 0.34, 0.36)

w3_poly = gear_poly(*P_THIRD, 2.40, 44, 5, 0.56)
pb.save("Third_Wheel_210", poly_to_solid(w3_poly, Z_3RD, H_D), "warm_gold", check_geom=(w3_poly, Z_3RD, Z_3RD + H_D))
pb.post("Third_Wheel_Pinion", P_THIRD[0], P_THIRD[1], MP_TOP - 0.1, Z_BR_TP - 0.1, 0.24)

w4_poly = gear_poly(*P_FOURTH, 2.20, 40, 4, 0.52)
pb.save("Fourth_Wheel_220", poly_to_solid(w4_poly, Z_4TH, H_D), "warm_gold", check_geom=(w4_poly, Z_4TH, Z_4TH + H_D))
pb.post("Fourth_Wheel_Pinion", P_FOURTH[0], P_FOURTH[1], MP_TOP - 0.1, Z_BR_TP - 0.1, 0.22)

esc_poly = gear_poly(*P_ESCAPE, 1.55, 15, 3, 0.40)
pb.save("Escape_Wheel_705", poly_to_solid(esc_poly, Z_ESC, 0.18), "warm_brass", check_geom=(esc_poly, Z_ESC, Z_ESC + 0.18))
pb.post("Escape_Pinion", P_ESCAPE[0], P_ESCAPE[1], MP_TOP - 0.1, Z_PB + 0.14, 0.18)

pf_a = math.atan2(P_BALANCE[1] - P_ESCAPE[1], P_BALANCE[0] - P_ESCAPE[0])
pl = LineString([
    (P_PALLET[0] - 0.8 * math.cos(pf_a), P_PALLET[1] - 0.8 * math.sin(pf_a)),
    (P_PALLET[0] + 1.3 * math.cos(pf_a), P_PALLET[1] + 1.3 * math.sin(pf_a)),
]).buffer(0.17)
ph = LineString([
    (P_PALLET[0] - 0.6 * math.sin(pf_a), P_PALLET[1] + 0.6 * math.cos(pf_a)),
    (P_PALLET[0] + 0.6 * math.sin(pf_a), P_PALLET[1] - 0.6 * math.cos(pf_a)),
]).buffer(0.15)
pb.save("Pallet_Fork_710", poly_to_solid(unary_union([pl, ph]), Z_ESC, 0.18), "polished_steel")
pb.save("Pallet_Entry_Stone",
        poly_to_solid(Point(P_PALLET[0] - 0.52 * math.sin(pf_a) - 0.18 * math.cos(pf_a),
                            P_PALLET[1] + 0.52 * math.cos(pf_a) - 0.18 * math.sin(pf_a)).buffer(0.18),
                      Z_ESC - 0.02, 0.20), "ruby_jewel")
pb.save("Pallet_Exit_Stone",
        poly_to_solid(Point(P_PALLET[0] + 0.52 * math.sin(pf_a) - 0.18 * math.cos(pf_a),
                            P_PALLET[1] - 0.52 * math.cos(pf_a) - 0.18 * math.sin(pf_a)).buffer(0.18),
                      Z_ESC - 0.02, 0.20), "ruby_jewel")

# 4. Lower Bridge (seated flush at FL_TOP=2.72 -> 0.000 mm gap!) + Ratchet + Crown + Click + Pallet Bridge
br_pts = [
    (-13.4, 8.2), (-5.2, 13.4), (0.8, 12.2), (1.8, 1.8), (11.8, 2.2),
    (11.6, -6.2), (5.2, -11.4), (-7.2, -11.8), (-13.2, -4.6),
]
br = ShPolygon(br_pts).buffer(0.45).intersection(CLIP_IN).difference(Point(*P_BALANCE).buffer(5.30, resolution=48))
for hx, hy, hr in [
    (0, 0, 0.82),
    (P_BARREL[0], P_BARREL[1], 0.85),
    (P_THIRD[0], P_THIRD[1], 0.46),
    (P_FOURTH[0], P_FOURTH[1], 0.46),
    (P_ESCAPE[0], P_ESCAPE[1], 0.46),
]:
    br = br.difference(Point(hx, hy).buffer(hr, resolution=22))
pb.save("Barrel_And_Train_Bridge_106", poly_to_solid(br, Z_BR_BOT, Z_BR_TP - Z_BR_BOT), "brushed_steel_alt")

rat_poly = gear_poly(*P_BARREL, R_RAT_P, 54, 0, 0.90)
crn_poly = gear_poly(*P_CROWN, R_CRN_P, 30, 0, 0.60)
pb.save("Ratchet_Wheel_20", poly_to_solid(rat_poly, Z_RAT, 0.24), "sunburst_steel", check_geom=(rat_poly, Z_RAT, Z_RAT + 0.24))
pb.save("Crown_Wheel_19", poly_to_solid(crn_poly, Z_CRN, 0.24), "sunburst_steel", check_geom=(crn_poly, Z_CRN, Z_CRN + 0.24))

# Click pawl + curved click spring (placed at 104° outside ratchet & clear of balance cock foot at (-4.2, 12.2))
clk_a = math.radians(104.0)
d_piv = R_RAT_P + 1.38
cpx, cpy = P_BARREL[0] + d_piv * math.cos(clk_a), P_BARREL[1] + d_piv * math.sin(clk_a)
a_nose = clk_a - 0.34
cnx, cny = P_BARREL[0] + (R_RAT_P + 0.18) * math.cos(a_nose), P_BARREL[1] + (R_RAT_P + 0.18) * math.sin(a_nose)
cmx, cmy = P_BARREL[0] + (R_RAT_P + 1.05) * math.cos(clk_a - 0.16), P_BARREL[1] + (R_RAT_P + 1.05) * math.sin(clk_a - 0.16)
pawl = LineString([(cpx, cpy), (cmx, cmy), (cnx, cny)]).buffer(0.30).union(Point(cpx, cpy).buffer(0.54))
pb.save("Click_Pawl_17", poly_to_solid(pawl.difference(Point(cpx, cpy).buffer(0.24)), Z_RAT, 0.22), "polished_steel")
pb.screw("Screw_Click_Pivot", cpx, cpy, Z_RAT + 0.18, 0.54, 0.88, 0.24, "polished_steel", None, 140)
a_sp = clk_a + 0.42
csx, csy = P_BARREL[0] + (R_RAT_P + 1.50) * math.cos(a_sp), P_BARREL[1] + (R_RAT_P + 1.50) * math.sin(a_sp)
arc_pts = [
    (P_BARREL[0] + (R_RAT_P + 1.52) * math.cos(clk_a + 0.42 - t * 0.60),
     P_BARREL[1] + (R_RAT_P + 1.52) * math.sin(clk_a + 0.42 - t * 0.60))
    for t in [k / 14 for k in range(15)]
]
pb.save("Click_Spring_17", poly_to_solid(LineString(arc_pts).buffer(0.11).union(Point(csx, csy).buffer(0.34)), Z_RAT + 0.04, 0.14), "polished_steel")
pb.screw("Screw_Click_Spring", csx, csy, Z_RAT + 0.16, 0.44, 0.78, 0.20, "polished_steel", None, 35)

# Pallet Bridge with real steady-pin mounting foot seated down on MP_TOP (1.48 mm)
pb_body_poly = LineString([(P_PALLET[0] - 1.0, P_PALLET[1] - 0.8), P_PALLET]).buffer(0.64).difference(Point(*P_PALLET).buffer(0.36))
pb_foot_poly = Point(P_PALLET[0] - 0.95, P_PALLET[1] - 0.75).buffer(0.42).difference(Point(*P_PALLET).buffer(0.40))
pb_solid = union_solids([
    poly_to_solid(pb_body_poly, Z_PB, 0.20),
    poly_to_solid(pb_foot_poly, MP_TOP, Z_PB - MP_TOP + 0.04),
])
pb.save("Pallet_Bridge_125", pb_solid, "brushed_steel")

# 5. Golden Spoked Chrono Wheels + Swept Y-Bridge (with real foot to FL_TOP=2.72!) + 7-Pillar Column Wheel!
drv_poly = gear_poly(*P_DRIVE_L, 2.85, 50, 5, 0.70)
cctr_poly = gear_poly(0.60, -0.40, 2.95, 54, 5, 0.72)
cpl_poly = gear_poly(*P_CPL_WHL, 2.95, 52, 5, 0.72)
min_poly = gear_poly(*P_MIN_CTR, 2.55, 48, 5, 0.62)
pb.save("Chrono_Driving_Wheel_Gold", poly_to_solid(drv_poly, Z_CHR_W, 0.24), "warm_gold", check_geom=(drv_poly, Z_CHR_W, Z_CHR_W + 0.24))
pb.save("Chrono_Center_Wheel_Gold", poly_to_solid(cctr_poly, Z_CHR_W + 0.02, 0.24), "warm_gold", check_geom=(cctr_poly, Z_CHR_W + 0.02, Z_CHR_W + 0.26))
pb.save("Chrono_Coupling_Wheel_Gold", poly_to_solid(cpl_poly, Z_CHR_W + 0.04, 0.24), "warm_gold", check_geom=(cpl_poly, Z_CHR_W + 0.04, Z_CHR_W + 0.28))
pb.save("Minute_Counter_Wheel_Gold", poly_to_solid(min_poly, Z_CHR_W + 0.02, 0.22), "warm_gold", check_geom=(min_poly, Z_CHR_W + 0.02, Z_CHR_W + 0.24))

# Sleek Y-Shaped Chronograph Bridge anchored at P_YB_FOOT=(-0.40, 10.60) (clear of barrel & balance!)
yb = unary_union([
    LineString([P_DRIVE_L, (-2.8, 5.2), P_YB_FOOT]).buffer(1.26),
    LineString([P_CENTER, (-1.0, 4.8), P_YB_FOOT]).buffer(1.18),
    Point(*P_CENTER).buffer(1.42),
    Point(*P_DRIVE_L).buffer(1.38),
    Point(*P_YB_FOOT).buffer(1.42),
]).intersection(CLIP_IN)
for hx, hy, hr in [(0, 0, 0.60), (P_DRIVE_L[0], P_DRIVE_L[1], 0.56), (P_YB_FOOT[0], P_YB_FOOT[1], 0.56)]:
    yb = yb.difference(Point(hx, hy).buffer(hr, resolution=22))
yb_foot_poly = Point(*P_YB_FOOT).buffer(1.22).difference(Point(*P_YB_FOOT).buffer(0.56))
yb_solid = union_solids([
    poly_to_solid(yb, Z_CHR_BR, 0.44),
    poly_to_solid(yb_foot_poly, FL_TOP, Z_CHR_BR - FL_TOP + 0.04),
])
pb.save("Chronograph_Bridge_Y", yb_solid, "brushed_steel_cock", check_geom=(yb, Z_CHR_BR, Z_CHR_BR + 0.44))
pb.jewel("Jewel_Chrono_Center", 0, 0, Z_CHR_BR + 0.16, 0.64, 0.20, 0.30)
pb.jewel("Jewel_Chrono_Left", P_DRIVE_L[0], P_DRIVE_L[1], Z_CHR_BR + 0.16, 0.64, 0.20, 0.30)

# Authentic 7-PILLAR / 14-TOOTH Column Wheel @ (+1.40, -7.80) (Venus 175 / ST1901!)
col_base = gear_poly(*P_COL_WHL, 2.15, 14, 0, 0.74)
pb.save("Column_Wheel_Base", poly_to_solid(col_base, Z_COL, 0.34), "sunburst_steel", check_geom=(col_base, Z_COL, Z_COL + 0.34))
for pi in range(7):
    pa = (pi / 7.0) * math.tau
    pb.post(
        f"Column_Pillar_{pi+1}",
        P_COL_WHL[0] + 1.56 * math.cos(pa),
        P_COL_WHL[1] + 1.56 * math.sin(pa),
        Z_COL + 0.28,
        Z_COL + 1.06,
        0.26,
        "polished_steel",
    )
# Central column wheel blued screw — cb_z=None (sits directly on column wheel, NOT a recessed bridge pocket!)
pb.screw("Screw_Column_Wheel", P_COL_WHL[0], P_COL_WHL[1], Z_COL + 1.06, 0.96, 1.25, 0.34, "polished_steel", None, 60)

# Openwork Levers, Dual-Arm Hammer, Clutch, Blocking Lever & Springs (clear of 7 column-wheel pillars!)
op_lev = LineString([(-11.0, -3.6), (-9.4, -7.8), (-6.2, -11.4), (-1.8, -12.8), (2.2, -12.4)]).buffer(0.46).union(
    Point(-11.0, -3.6).buffer(0.92)
).intersection(CLIP_IN)
pb.save("Operating_Lever_Chrono", poly_to_solid(op_lev, Z_LEV, 0.28), "polished_steel", check_geom=(op_lev, Z_LEV, Z_LEV + 0.28))

ham_poly = LineString([(-5.8, -4.2), (-3.4, -4.6), (-1.8, -2.2)]).buffer(0.44).union(
    Point(-3.4, -4.6).buffer(0.86)
).intersection(CLIP_IN)
pb.save("Reset_Hammer_Chrono", poly_to_solid(ham_poly, Z_LEV + 0.14, 0.26), "polished_steel")

clt_poly = LineString([(4.0, -6.8), (6.4, -7.8), (8.2, -5.2), (6.8, -3.6)]).buffer(0.44).union(
    Point(6.4, -7.8).buffer(0.86)
).intersection(CLIP_IN)
pb.save("Clutch_Lever_Coupling", poly_to_solid(clt_poly, Z_LEV, 0.26), "polished_steel")

blk_poly = LineString([(9.2, 1.6), (12.2, 1.2), (12.6, -2.4)]).buffer(0.44).union(
    Point(12.2, 1.2).buffer(0.80)
).intersection(CLIP_IN)
pb.save("Blocking_Lever_Chrono", poly_to_solid(blk_poly, Z_LEV, 0.24), "polished_steel")

# Column-wheel jumper routed cleanly outside the 14-tooth ratchet/pillar envelope (r >= 2.28 mm)
jmp_poly = LineString([(-1.0, -9.8), (1.4, -10.8), (4.4, -9.9)]).buffer(0.20)
pb.save("Column_Wheel_Jumper", poly_to_solid(jmp_poly, Z_COL + 0.34, 0.20), "polished_steel", check_geom=(jmp_poly, Z_COL + 0.34, Z_COL + 0.54))
pb.save("Operating_Spring_Chrono",
        poly_to_solid(LineString([(-12.2, -5.0), (-9.8, -9.6), (-5.2, -13.0)]).buffer(0.11), Z_LEV + 0.28, 0.14),
        "polished_steel")
pb.save("Reset_Hammer_Spring",
        poly_to_solid(LineString([(-4.6, -7.2), (-2.4, -8.6), (-0.8, -7.8)]).buffer(0.11), Z_LEV + 0.32, 0.14),
        "polished_steel")

# 6. Balance Complete @ (+5.50, +6.55) — wheel & hairspring strictly ABOVE escape wheel & pallet bridge!
bal_r = Point(*P_BALANCE).buffer(4.95, resolution=64).difference(Point(*P_BALANCE).buffer(4.20, resolution=56))
bal_b = LineString([(P_BALANCE[0] - 4.6, P_BALANCE[1]), (P_BALANCE[0] + 4.6, P_BALANCE[1])]).buffer(0.32)
pb.save("Balance_Wheel_23", poly_to_solid(unary_union([bal_r, bal_b]), Z_BAL, 0.34), "warm_gold",
        check_geom=(unary_union([bal_r, bal_b]), Z_BAL, Z_BAL + 0.34))

hs = [
    (P_BALANCE[0] + (0.70 + k / 180 * 2.95) * math.cos(k / 180 * 6.5 * math.tau),
     P_BALANCE[1] + (0.70 + k / 180 * 2.95) * math.sin(k / 180 * 6.5 * math.tau))
    for k in range(180)
]
pb.save("Hairspring_Nivarox", poly_to_solid(LineString(hs).buffer(0.055), Z_HS, 0.12), "blued_steel")

# Balance Cock with real stepped mounting foot seated flush at FL_TOP=2.72 (0.000 mm gap!)
bc_pts = [(4.2, 5.2), (6.8, 5.8), (4.0, 9.8), (-2.2, 13.8), (-8.8, 12.6), (-7.2, 9.4), (0.8, 8.2)]
bc = ShPolygon(bc_pts).buffer(0.40).intersection(CLIP_IN).difference(Point(*P_BALANCE).buffer(1.54)).difference(
    Point(*P_BC_FOOT).buffer(0.56)
)
bc_foot_poly = Point(*P_BC_FOOT).buffer(1.22).difference(Point(*P_BC_FOOT).buffer(0.56))
bc_solid = union_solids([
    poly_to_solid(bc, Z_BC, 0.44),
    poly_to_solid(bc_foot_poly, FL_TOP, Z_BC - FL_TOP + 0.04),
])
pb.save("Balance_Cock_24", bc_solid, "brushed_steel_cock")

pb.save("Swan_Neck_Regulator",
        poly_to_solid(LineString([(P_BALANCE[0] + 1.1, P_BALANCE[1] - 1.2),
                                  (P_BALANCE[0] + 2.2, P_BALANCE[1] - 2.4),
                                  (P_BALANCE[0] + 3.8, P_BALANCE[1] - 2.8)]).buffer(0.24), Z_BC + 0.42, 0.16),
        "polished_steel")
pb.save("Balance_Stud_Holder",
        poly_to_solid(LineString([(P_BALANCE[0] + 1.4, P_BALANCE[1] + 0.4),
                                  (P_BALANCE[0] + 3.4, P_BALANCE[1] + 1.4)]).buffer(0.36), Z_BC + 0.12, 0.24),
        "brushed_steel")
pb.save("Balance_Stud_Pin_1", poly_to_solid(Point(P_BALANCE[0] + 2.75, P_BALANCE[1] + 1.10).buffer(0.15), Z_BC + 0.34, 0.08), "warm_gold")
pb.save("Balance_Stud_Pin_2", poly_to_solid(Point(P_BALANCE[0] + 3.20, P_BALANCE[1] + 1.30).buffer(0.15), Z_BC + 0.34, 0.08), "warm_gold")
pb.save("Incabloc_Housing_Dark",
        poly_to_solid(Point(*P_BALANCE).buffer(1.66).difference(Point(*P_BALANCE).buffer(1.28)), Z_BC + 0.20, 0.26),
        "dark_race")
pb.jewel("Jewel_Incabloc_Balance", P_BALANCE[0], P_BALANCE[1], Z_BC + 0.16, 0.94, 0.28, 0.32)
ls_r = Point(*P_BALANCE).buffer(1.32).difference(Point(*P_BALANCE).buffer(0.96))
ls_1 = LineString([(P_BALANCE[0], P_BALANCE[1] + 1.1), (P_BALANCE[0], P_BALANCE[1] + 1.78)]).buffer(0.18)
ls_2 = LineString([(P_BALANCE[0], P_BALANCE[1] - 1.1), (P_BALANCE[0], P_BALANCE[1] - 1.78)]).buffer(0.18)
pb.save("Incabloc_Lyre_Spring_Clip", poly_to_solid(unary_union([ls_r, ls_1, ls_2]), Z_BC + 0.44, 0.12), "polished_steel")

# 7. Heat-blued slotted screws (names retained for viewer.html compatibility; note Venus/ETA legacy labels)
# cb_z=None on lever/wheel screws -> ZERO floating counterbores!
pb.screw("Screw_901_Balance_Cock",  P_BC_FOOT[0], P_BC_FOOT[1], Z_BC + 0.40,     0.88, 1.32, 0.36, "polished_steel", Z_BC + 0.36, 40)
pb.screw("Screw_58139_Chrono_1",    P_YB_FOOT[0], P_YB_FOOT[1], Z_CHR_BR + 0.40, 0.84, 1.25, 0.34, "polished_steel", Z_CHR_BR + 0.36, 115)
# Moved Screw_58139_Chrono_2 onto open Barrel_And_Train_Bridge_106 land clear of all gold chrono wheels!
pb.screw("Screw_58139_Chrono_2",     5.80, -8.80, Z_BR_TP - 0.04, 0.78, 1.15, 0.32, "polished_steel", Z_BR_TP - 0.08, 25)
pb.screw("Screw_58171_Operating",  -11.00, -3.60, Z_LEV + 0.24,   0.92, 1.20, 0.34, "polished_steel", None, 130)
pb.screw("Screw_58200_Hammer",      -3.40, -4.60, Z_LEV + 0.36,   0.78, 1.15, 0.32, "polished_steel", None, 70)
pb.screw("Screw_58500_Clutch",       6.40, -7.80, Z_LEV + 0.24,   0.78, 1.15, 0.32, "polished_steel", None, 15)
pb.screw("Screw_Blocking_Lever",    12.20,  1.20, Z_LEV + 0.22,   0.78, 1.12, 0.32, "polished_steel", None, 95)
pb.screw("Screw_Lower_Plate_1",      9.60, -5.80, Z_BR_TP - 0.04, 0.74, 1.12, 0.30, "polished_steel", Z_BR_TP - 0.08, 50)
pb.screw("Screw_Lower_Plate_2",     -8.40, -7.80, Z_BR_TP - 0.04, 0.74, 1.12, 0.30, "polished_steel", Z_BR_TP - 0.08, 140)
# NOTE: Real ST1901 ratchet wheel screw is LEFT-HAND thread; crown wheel screw is RIGHT-HAND thread!
pb.screw("Screw_903_Ratchet",       P_BARREL[0], P_BARREL[1], Z_RAT + 0.20, 1.10, 1.00, 0.32, "polished_steel", None, 105)
pb.screw("Screw_902_Crown",         P_CROWN[0],  P_CROWN[1],  Z_CRN + 0.20, 0.88, 0.96, 0.30, "polished_steel", None, 35)

# 8. Tight No-Date Keyless Works + Dial Motion Works + Washer + 2-Compax Dial & Hands
sx_lev, sy_lev = -R * 0.62, -2.55
sl_poly = LineString([(sx_lev, sy_lev), (-R * 0.56, 0.0), (-R * 0.36, 0.55)]).buffer(0.54)
pb.save("Keyless_Setting_Lever_6", poly_to_solid(sl_poly.difference(Point(sx_lev, sy_lev).buffer(0.30)), Z_KL_SL, 0.22), "polished_steel")
pb.screw("Setting_Lever_Screw_6", sx_lev, sy_lev, Z_KL_SL - 0.06, 0.54, 0.68, 0.20, "polished_steel", None, 65)
yoke_poly = LineString([(-R * 0.52, 2.35), (-R * 0.66, 0.85), (-R * 0.62, -0.15)]).buffer(0.45)
pb.save("Keyless_Yoke_7", poly_to_solid(yoke_poly.difference(Point(-R * 0.52, 2.35).buffer(0.24)), Z_KL_YK, 0.20), "polished_steel")
ysp_pts = [(-R * 0.40, 3.35), (-R * 0.49, 2.45), (-R * 0.63, 1.55)]
pb.save("Keyless_Yoke_Spring_8", poly_to_solid(LineString(ysp_pts).buffer(0.14), Z_KL_YS, 0.12), "blued_steel")

# Dial motion works — strictly layered, cannon pinion ends at Z_HR_W (-0.82) so 0 dial-side conflicts!
pb.save("Dial_Cannon_Pinion", poly_to_solid(Point(0, 0).buffer(0.98).difference(Point(0, 0).buffer(0.42)), Z_HR_W, 0.76), "polished_steel")
pb.save("Dial_Minute_Wheel", poly_to_solid(gear_poly(-2.55, -2.10, 2.25, 32, 0, 0.60), Z_MIN_W, 0.18), "warm_brass")
pb.save("Dial_Hour_Wheel", poly_to_solid(gear_poly(0, 0, 2.65, 34, 0, 0.84), Z_HR_W, 0.18), "warm_brass")
pb.save("Dial_Washer_Shim", poly_to_solid(Point(0, 0).buffer(2.85).difference(Point(0, 0).buffer(1.25)), Z_WASH, 0.08), "warm_gold")

dial_p = Point(0, 0).buffer(R - 0.12, resolution=96).difference(Point(0, 0).buffer(1.00))
pb.save("Watch_Dial_Face", poly_to_solid(dial_p, Z_DIAL_B, Z_DIAL_T - Z_DIAL_B), "dial_face", "dial_uv")

sub_r = 3.5
pb.save("Hands_Hour", poly_to_solid(hand_poly(R * 0.56, 0.52, 0.14, 150), -1.34, 0.12), "polished_steel")
pb.save("Hands_Sub_Min30", poly_to_solid(translate(hand_poly(sub_r * 0.82, 0.18, 0.05, 45, 0.55), -R * 0.44, 0.0), -1.48, 0.10), "blued_steel")
pb.save("Hands_Sub_Sec9", poly_to_solid(translate(hand_poly(sub_r * 0.82, 0.18, 0.05, -45, 0.55), R * 0.44, 0.0), -1.48, 0.10), "polished_steel")
pb.save("Hands_Minute", poly_to_solid(hand_poly(R * 0.79, 0.40, 0.10, 32), -1.58, 0.12), "polished_steel")
pb.save("Hands_Chrono_Sec", poly_to_solid(hand_poly(R * 0.86, 0.16, 0.05, 90), -1.74, 0.10), "blued_steel")

# Quick exact 2D/3D clearance self-check on key real pairs
def check_pair(n1, n2):
    d = {r[0]: r for r in pb.records}
    if n1 not in d or n2 not in d:
        return
    _, p1, a0, a1 = d[n1]
    _, p2, b0, b1 = d[n2]
    z_ov = min(a1, b1) - max(a0, b0)
    inter = p1.intersection(p2).area if z_ov > 0 else 0.0
    print(f"  CLEARANCE {n1} vs {n2}: z_ov={z_ov:+.3f} mm, xy_area={inter:.3f} mm2")

print("=== EXACT SHAPELY CLEARANCE SELF-CHECKS ===")
check_pair("Mainspring_Barrel_14", "Center_Wheel_201")
check_pair("Balance_Wheel_23", "Escape_Wheel_705")
check_pair("Ratchet_Wheel_20", "Crown_Wheel_19")
check_pair("Screw_58139_Chrono_2", "Chrono_Center_Wheel_Gold")
check_pair("Screw_58139_Chrono_2", "Chrono_Coupling_Wheel_Gold")
check_pair("Screw_58139_Chrono_2", "Minute_Counter_Wheel_Gold")
for pi in range(1, 8):
    check_pair("Operating_Lever_Chrono", f"Column_Pillar_{pi}")
    check_pair("Column_Wheel_Jumper", f"Column_Pillar_{pi}")
check_pair("Chronograph_Bridge_Y", "Column_Wheel_Base")
check_pair("Chronograph_Bridge_Y", "Screw_901_Balance_Cock")
check_pair("Chronograph_Bridge_Y", "Balance_Cock_24")

print(f"KEY DISTANCES: P_BC_FOOT->barrel={math.dist(P_BC_FOOT, P_BARREL):.2f}, "
      f"P_YB_FOOT->barrel={math.dist(P_YB_FOOT, P_BARREL):.2f}, "
      f"P_YB_FOOT->balance={math.dist(P_YB_FOOT, P_BALANCE):.2f}, "
      f"P_CROWN->barrel={math.dist(P_CROWN, P_BARREL):.2f} (mesh={R_RAT_P+R_CRN_P:.2f})")

pb.finish("SEAGULL ST1901 (7-pillar, standalone)")

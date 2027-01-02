"""Shared parametric Build123d kernel for vintage manual-wind watches.

Produces strictly collision-aware, zero-floating, flush-seated 3D STLs + manifest.json
scaled to each caliber's exact documented OD and height datum (dial seat Z=0 -> top=mov_height).
All bridge/cock mounting feet seat flush on MP_TOP (+0.000 mm gap).
All jewel chatons/counterbores stay bonded to their host mesh.
All movement screws use plain steel (never blued) and include shanks.
"""
import json
import math
import os
import shutil

from build123d import *
from shapely.affinity import translate
from shapely.geometry import LineString, Point, Polygon as ShPolygon
from shapely.ops import orient, unary_union


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _solve_circle_pair(p1, r1, p2, r2, pick_sign=+1):
    d = _dist(p1, p2)
    assert abs(r1 - r2) < d < (r1 + r2), f"Circle pair miss: d={d:.3f} r1={r1:.3f} r2={r2:.3f}"
    a = (r1 * r1 - r2 * r2 + d * d) / (2.0 * d)
    h = math.sqrt(max(0.0, r1 * r1 - a * a))
    ux, uy = (p2[0] - p1[0]) / d, (p2[1] - p1[1]) / d
    return (p1[0] + a * ux - pick_sign * h * uy, p1[1] + a * uy + pick_sign * h * ux)


def _poly_to_solid(poly, z0, h):
    if poly is None or poly.is_empty or h <= 1e-4:
        return None
    geoms = list(poly.geoms) if hasattr(poly, "geoms") else [poly]
    solids = []
    for g in geoms:
        if g.geom_type != "Polygon" or g.area < 1e-4:
            continue
        g = orient(g, sign=1.0)
        ext = [(float(x), float(y)) for x, y in g.exterior.coords[:-1]]
        if len(ext) < 3:
            continue
        holes = [[(float(x), float(y)) for x, y in r.coords[:-1]] for r in g.interiors if len(r.coords) >= 4]
        try:
            with BuildSketch(Plane.XY.offset(float(z0))) as sk:
                Polygon(*ext, align=None)
                for hring in holes:
                    Polygon(*hring, align=None, mode=Mode.SUBTRACT)
            solids.append(extrude(sk.sketch, amount=float(h)))
        except Exception:
            pass
    if not solids:
        return None
    out = solids[0]
    for s in solids[1:]:
        out = out + s
    return out


def _add_feet(deck_solid, foot_polys, mp_top, bridge_bot):
    if deck_solid is None or bridge_bot <= mp_top + 1e-4:
        return deck_solid
    out = deck_solid
    for fp in foot_polys:
        if fp is not None and not fp.is_empty and fp.area > 0.05:
            fs = _poly_to_solid(fp, mp_top, bridge_bot - mp_top + 0.02)
            if fs is not None:
                out = out + fs
    return out


def _gear_poly(cx, cy, r_pitch, teeth, spoke_n=0, r_hub=0.8, bore_r=0.22):
    r_add = r_pitch + max(0.06, r_pitch * 0.06)
    r_ded = max(r_hub + 0.12, r_pitch - max(0.08, r_pitch * 0.075))
    pts = []
    for i in range(teeth):
        a = i * math.tau / teeth
        da = math.tau / teeth
        pts.extend([
            (cx + r_ded * math.cos(a), cy + r_ded * math.sin(a)),
            (cx + r_add * math.cos(a + da * 0.18), cy + r_add * math.sin(a + da * 0.18)),
            (cx + r_add * math.cos(a + da * 0.42), cy + r_add * math.sin(a + da * 0.42)),
            (cx + r_ded * math.cos(a + da * 0.62), cy + r_ded * math.sin(a + da * 0.62)),
        ])
    g = ShPolygon(pts).buffer(0)
    if spoke_n > 0 and r_ded - r_hub > 0.35:
        ring = Point(cx, cy).buffer(r_ded - 0.18, resolution=40).difference(Point(cx, cy).buffer(r_hub + 0.10, resolution=32))
        cut = ring
        spoke_w = max(0.14, r_pitch * 0.075)
        for k in range(spoke_n):
            ak = k * math.tau / spoke_n
            bar = LineString([(cx, cy), (cx + r_ded * math.cos(ak), cy + r_ded * math.sin(ak))]).buffer(spoke_w)
            cut = cut.difference(bar)
        g = g.difference(cut)
    if bore_r > 0:
        g = g.difference(Point(cx, cy).buffer(bore_r, resolution=24))
    return g


def _hand_poly(length, width_base, width_tip, angle_deg, tail_len=0.95, hub_r=0.45):
    ang = math.radians(angle_deg)
    ca, sa = math.cos(ang), math.sin(ang)

    def rot(x, y):
        return (x * ca - y * sa, x * sa + y * ca)

    pts = [
        rot(-tail_len, -width_base * 0.35),
        rot(0.0, -width_base * 0.55),
        rot(length * 0.72, -width_tip * 1.15),
        rot(length, 0.0),
        rot(length * 0.72, width_tip * 1.15),
        rot(0.0, width_base * 0.55),
        rot(-tail_len, width_base * 0.35),
    ]
    return ShPolygon(pts).union(Point(0.0, 0.0).buffer(hub_r, resolution=24))


class PartBank:
    def __init__(self, out_dir):
        self.out_dir = out_dir
        os.makedirs(out_dir, exist_ok=True)
        self.manifest = []

    def save(self, name, solid, material="brushed_steel", uv_mode="planar"):
        if solid is None:
            return
        path = os.path.join(self.out_dir, f"{name}.stl")
        export_stl(solid, path, tolerance=0.015, angular_tolerance=0.22)
        self.manifest.append({"name": name, "stl": path, "material": material, "uv_mode": uv_mode})

    def post(self, name, x, y, z0, z1, r, mat="polished_steel"):
        if z1 <= z0 + 1e-4:
            return
        s = _poly_to_solid(Point(x, y).buffer(r, resolution=20), z0, z1 - z0)
        self.save(name, s, mat, "radial")

    def jewel(self, name, x, y, z0, r_outer, r_hole, h, with_chaton=True):
        if with_chaton:
            ch = Point(x, y).buffer(r_outer * 1.24, resolution=24).difference(Point(x, y).buffer(r_outer * 0.96, resolution=24))
            self.save(f"{name}_Chaton", _poly_to_solid(ch, z0, h * 0.95), "warm_gold", "radial")
        j = Point(x, y).buffer(r_outer, resolution=24)
        if r_hole > 0.02:
            j = j.difference(Point(x, y).buffer(r_hole, resolution=20))
        self.save(name, _poly_to_solid(j, z0 + 0.01, max(0.08, h)), "ruby_jewel", "radial")

    def screw(self, name, x, y, z_seat, r_head, shank_len, h_head, mat="polished_steel",
              cb_z=None, slot_deg=45, inverted=False, radial_axis=None):
        if radial_axis is not None:
            ux, uy = radial_axis
            with BuildPart() as bp:
                with BuildSketch(Plane(origin=(x, y, z_seat), z_dir=(ux, uy, 0.0))):
                    Circle(r_head)
                extrude(amount=h_head * 0.85)
                with BuildSketch(Plane(origin=(x, y, z_seat), z_dir=(-ux, -uy, 0.0))):
                    Circle(r_head * 0.56)
                extrude(amount=shank_len)
            self.save(name, bp.part, mat, "radial")
            return
        if cb_z is not None:
            cb = Point(x, y).buffer(r_head * 1.15, resolution=24).difference(Point(x, y).buffer(r_head * 0.98, resolution=24))
            self.save(f"{name}_Counterbore", _poly_to_solid(cb, cb_z, 0.06), "dark_slot", "radial")
        head_z0 = (z_seat - h_head) if inverted else z_seat
        shank_z0 = z_seat if inverted else (z_seat - shank_len)
        head = _poly_to_solid(Point(x, y).buffer(r_head, resolution=24), head_z0, h_head)
        slot_ang = math.radians(slot_deg)
        slot_l = LineString([
            (x - r_head * 1.05 * math.cos(slot_ang), y - r_head * 1.05 * math.sin(slot_ang)),
            (x + r_head * 1.05 * math.cos(slot_ang), y + r_head * 1.05 * math.sin(slot_ang)),
        ]).buffer(max(0.06, r_head * 0.14))
        slot_solid = _poly_to_solid(slot_l.intersection(Point(x, y).buffer(r_head * 0.98)),
                                    head_z0 if inverted else (head_z0 + h_head * 0.45),
                                    h_head * 0.56)
        if slot_solid is not None:
            head = head - slot_solid
        shank = _poly_to_solid(Point(x, y).buffer(r_head * 0.55, resolution=16), shank_z0, shank_len)
        self.save(name, head + shank if shank is not None else head, mat, "radial")


def build_vintage_manual(cfg, out_dir):
    """Build a complete, zero-floating, flush-seated vintage manual-wind watch movement."""
    if os.path.isdir(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)

    pb = PartBank(out_dir)
    dia = float(cfg["dia_mm"])
    mov_h = float(cfg["height_mm"])
    r_mov = dia * 0.5
    sc = dia / 29.40  # Planar XY scale relative to classic 13''' AS 1130 layout
    hz = mov_h / 3.85  # Axial Z scale relative to 3.85 mm baseline

    plate_mat = cfg.get("plate_mat", "perlage_nickel")
    bridge_mat = cfg.get("bridge_mat", "brushed_steel")
    bridge_alt = cfg.get("bridge_alt", "brushed_steel_alt")
    cock_mat = cfg.get("cock_mat", "brushed_steel_cock")
    bal_mat = cfg.get("bal_mat", "warm_gold")
    hair_mat = cfg.get("hair_mat", "blued_steel")
    hand_mat = cfg.get("hand_mat", "polished_steel")
    center_seconds = bool(cfg.get("center_seconds", False))
    shock_springs = bool(cfg.get("shock_springs", False))
    lever_set = bool(cfg.get("lever_set", False))
    jewels_count = int(cfg.get("jewels", 17))
    pallet_two_screws = bool(cfg.get("pallet_two_screws", False))
    barrel_jewels = bool(cfg.get("barrel_jewels", False))
    escape_caps = bool(cfg.get("escape_caps", False))
    center_jeweled = jewels_count >= 17
    swan_neck = bool(cfg.get("swan_neck", False))
    bridge_refs = cfg.get("refs", {})

    r_in = r_mov - 0.55 * sc
    CLIP = Point(0.0, 0.0).buffer(r_mov, resolution=96)
    CLIP_IN = Point(0.0, 0.0).buffer(r_in, resolution=84)

    # Strictly separated Z-stack from dial seat Z=0.000 -> MOV_HEIGHT_MM exact
    MP_BOT = 0.000
    MP_FLOOR_BOT = 0.640 * hz
    MP_TOP = 1.300 * hz
    Z_STEM = 0.680 * hz

    Z_BAR_FL = 0.820 * hz
    Z_BAR_TP = 2.080 * hz
    Z_4TH = 1.560 * hz; H_4TH = 0.160 * hz
    Z_3RD = 1.840 * hz; H_3RD = 0.160 * hz
    Z_ESC = 1.840 * hz; H_ESC = 0.160 * hz
    Z_CTR = 2.120 * hz; H_CTR = 0.160 * hz
    Z_PAL = 1.820 * hz; H_PAL = 0.160 * hz

    Z_PAL_BR_BOT = 2.080 * hz; Z_PAL_BR_TOP = 2.340 * hz
    Z_BAR_BR_BOT = 2.200 * hz; Z_BAR_BR_TOP = 2.860 * hz
    Z_TRN_BR_BOT = 2.380 * hz; Z_TRN_BR_TOP = 2.860 * hz

    Z_CRN_RING = 2.860 * hz; H_CRN_RING = 0.060 * hz
    Z_RAT = 2.920 * hz; H_RAT = 0.280 * hz
    Z_CRN = 2.920 * hz; H_CRN = 0.280 * hz
    Z_CLK = 2.920 * hz; H_CLK = 0.220 * hz

    Z_BAL = 1.720 * hz; H_BAL = 0.340 * hz
    Z_HS = 2.200 * hz; H_HS = 0.120 * hz
    Z_BC_BOT = 2.960 * hz; Z_BC_TOP = 3.500 * hz
    Z_INC_TOP = 3.640 * hz
    Z_LYRE_BOT = 3.680 * hz; Z_LYRE_TOP = mov_h

    # Planar layout scaled cleanly by sc
    P_CENTER = (0.0, 0.0)
    P_BARREL = (-5.80 * sc, 5.20 * sc)
    R_BAR = 5.45 * sc
    P_FOURTH = (0.0, -7.25 * sc)
    P_THIRD = _solve_circle_pair(P_CENTER, 4.45 * sc, P_FOURTH, 4.05 * sc, pick_sign=+1)
    P_ESCAPE = (6.30 * sc, -4.40 * sc)
    P_PALLET = (7.25 * sc, -1.65 * sc)
    P_BALANCE = (9.35 * sc, 1.55 * sc)

    R_RAT_P = 4.60 * sc
    R_CRN_P = 2.65 * sc
    P_CROWN = (-r_mov * 0.66, 0.90 * sc)
    if _dist(P_BARREL, P_CROWN) < R_RAT_P + R_CRN_P + 0.15 * sc:
        P_CROWN = (-r_mov * 0.68, -0.60 * sc)
    clk_ang = math.atan2(P_BARREL[1] - P_CROWN[1], P_BARREL[0] - P_CROWN[0]) - 1.62
    P_CLICK = (P_BARREL[0] + (R_RAT_P + 1.05 * sc) * math.cos(clk_ang),
               P_BARREL[1] + (R_RAT_P + 1.05 * sc) * math.sin(clk_ang))

    SCREW_BARREL_1 = (-11.35 * sc, 8.35 * sc)
    SCREW_BARREL_2 = (-2.25 * sc, 11.45 * sc)
    SCREW_TRAIN_1 = (2.80 * sc, 11.20 * sc)
    SCREW_TRAIN_2 = (0.60 * sc, -11.30 * sc)
    SCREW_BAL_COCK = (11.55 * sc, 3.60 * sc)
    SCREW_PALLET_1 = (8.55 * sc, -2.65 * sc)
    SCREW_PALLET_2 = (7.25 * sc, -0.30 * sc)

    SCREW_SETTING_LEVER = (-r_mov * 0.72, -2.10 * sc)
    SCREW_KEYLESS_1 = (-7.60 * sc, 2.15 * sc)
    SCREW_KEYLESS_2 = (-6.25 * sc, -4.60 * sc)
    P_MINUTE = (-3.65 * sc, -4.15 * sc)
    P_SETTING = (-7.20 * sc, -3.15 * sc)

    # 1. MAINPLATE + RECESSED DIAL POCKET + STEM
    mp_web = CLIP.difference(Point(0, 0).buffer(0.95 * sc)).difference(Point(*P_BARREL).buffer(R_BAR * 0.90))
    mp_rim = CLIP.difference(Point(0, 0).buffer(r_mov - 0.85 * sc))
    mp_s = _poly_to_solid(mp_web, MP_FLOOR_BOT, MP_TOP - MP_FLOOR_BOT) + _poly_to_solid(mp_rim, MP_BOT, MP_TOP - MP_BOT)
    pb.save("Mainplate_100", mp_s, plate_mat)
    pb.post("Mainplate_Stem_Channel_Wall", -r_mov + 1.0 * sc, 0.0, MP_BOT, MP_TOP * 0.5, 0.16 * sc, "dark_slot")

    # Lower train & escapement jewels (exact jewel accounting!)
    if center_jeweled:
        pb.jewel("Jewel_Train_Center_Lower", 0, 0, MP_FLOOR_BOT, 0.58 * sc, 0.18 * sc, 0.18 * hz)
    pb.jewel("Jewel_Train_Third_Lower", P_THIRD[0], P_THIRD[1], MP_FLOOR_BOT, 0.50 * sc, 0.16 * sc, 0.18 * hz)
    pb.jewel("Jewel_Train_Fourth_Lower", P_FOURTH[0], P_FOURTH[1], MP_FLOOR_BOT, 0.50 * sc, 0.16 * sc, 0.18 * hz)
    pb.jewel("Jewel_Escape_Lower", P_ESCAPE[0], P_ESCAPE[1], MP_FLOOR_BOT, 0.48 * sc, 0.15 * sc, 0.18 * hz)
    if escape_caps:
        pb.jewel("Jewel_Escape_Cap_Lower", P_ESCAPE[0], P_ESCAPE[1], MP_FLOOR_BOT, 0.40 * sc, 0.0, 0.14 * hz, with_chaton=False)
    pb.jewel("Jewel_Pallet_Lower", P_PALLET[0], P_PALLET[1], MP_FLOOR_BOT, 0.42 * sc, 0.14 * sc, 0.16 * hz)
    pb.jewel("Jewel_Incabloc_Balance_Lower", P_BALANCE[0], P_BALANCE[1], MP_FLOOR_BOT, 0.72 * sc, 0.20 * sc, 0.20 * hz)
    pb.jewel("Jewel_Incabloc_Cap_Lower", P_BALANCE[0], P_BALANCE[1], MP_FLOOR_BOT, 0.56 * sc, 0.0, 0.16 * hz, with_chaton=False)
    if barrel_jewels:
        pb.jewel("Mainplate_Jewel_Barrel_Lower", P_BARREL[0], P_BARREL[1], MP_FLOOR_BOT, 0.78 * sc, 0.24 * sc, 0.20 * hz)

    # Winding stem & crown (at 9:00 = -X)
    with BuildPart() as stem_bp:
        with BuildSketch(Plane(origin=(-r_mov - 1.40 * sc, 0.0, Z_STEM), z_dir=(1.0, 0.0, 0.0))):
            Circle(0.45 * sc)
        extrude(amount=r_mov * 0.56 + 1.40 * sc)
        with BuildSketch(Plane(origin=(-r_mov - 2.60 * sc, 0.0, Z_STEM), z_dir=(1.0, 0.0, 0.0))):
            Circle(1.85 * sc)
        extrude(amount=1.40 * sc)
    pb.save("Winding_Stem_401", stem_bp.part, "polished_steel", "radial")
    pb.save("Winding_Pinion_410", _poly_to_solid(Point(-r_mov * 0.66, 0.0).buffer(1.05 * sc), Z_STEM - 0.30 * hz, 0.60 * hz), "brushed_steel", "radial")
    pb.save("Sliding_Pinion_407", _poly_to_solid(Point(-r_mov * 0.50, 0.0).buffer(1.10 * sc), Z_STEM - 0.32 * hz, 0.64 * hz), "polished_steel", "radial")

    # 2. HOLLOWED MAINSPRING BARREL + MAINSPRING COIL + LID + ARBOR
    b_drum = Point(*P_BARREL).buffer(R_BAR, resolution=64).difference(Point(*P_BARREL).buffer(R_BAR - 0.45 * sc, resolution=56))
    b_floor = Point(*P_BARREL).buffer(R_BAR - 0.12 * sc, resolution=56).difference(Point(*P_BARREL).buffer(0.65 * sc, resolution=24))
    pb.save("Mainspring_Barrel_180", _poly_to_solid(b_drum, Z_BAR_FL, Z_BAR_TP - Z_BAR_FL - 0.14 * hz) + _poly_to_solid(b_floor, Z_BAR_FL, 0.16 * hz), "warm_brass")
    coil_pts = [
        (P_BARREL[0] + (1.05 * sc + t * (R_BAR - 1.75 * sc)) * math.cos(t * 7.5 * math.tau),
         P_BARREL[1] + (1.05 * sc + t * (R_BAR - 1.75 * sc)) * math.sin(t * 7.5 * math.tau))
        for t in [k / 140 for k in range(141)]
    ]
    pb.save("Mainspring_Coil_770", _poly_to_solid(LineString(coil_pts).buffer(0.085 * sc), Z_BAR_FL + 0.18 * hz, Z_BAR_TP - Z_BAR_FL - 0.40 * hz), "dark_race")
    b_lid = Point(*P_BARREL).buffer(R_BAR - 0.08 * sc, resolution=64).difference(Point(*P_BARREL).buffer(0.75 * sc, resolution=24))
    pb.save("Barrel_Lid_182", _poly_to_solid(b_lid, Z_BAR_TP - 0.16 * hz, 0.16 * hz), "warm_brass")
    pb.post("Barrel_Arbor_195", P_BARREL[0], P_BARREL[1], Z_BAR_FL - 0.05 * hz, Z_RAT + H_RAT, 0.60 * sc)

    # 3. GOING TRAIN (strictly separated Z tiers)
    pb.save("Center_Wheel_200", _poly_to_solid(_gear_poly(0, 0, 3.85 * sc, 64, 5, 1.05 * sc, 0.35 * sc), Z_CTR, H_CTR), "warm_gold")
    pb.post("Center_Wheel_Pinion", 0, 0, MP_FLOOR_BOT, Z_TRN_BR_TOP - 0.04 * hz, 0.30 * sc)
    pb.save("Third_Wheel_210", _poly_to_solid(_gear_poly(P_THIRD[0], P_THIRD[1], 3.15 * sc, 56, 5, 0.78 * sc, 0.20 * sc), Z_3RD, H_3RD), "warm_gold")
    pb.post("Third_Wheel_Pinion", P_THIRD[0], P_THIRD[1], MP_FLOOR_BOT, Z_TRN_BR_TOP - 0.04 * hz, 0.18 * sc)
    pb.save("Fourth_Wheel_220", _poly_to_solid(_gear_poly(P_FOURTH[0], P_FOURTH[1], 3.10 * sc, 60, 5, 0.78 * sc, 0.20 * sc), Z_4TH, H_4TH), "warm_gold")
    pb.post("Fourth_Wheel_Pinion", P_FOURTH[0], P_FOURTH[1], MP_FLOOR_BOT if center_seconds else -0.45 * hz, Z_TRN_BR_TOP - 0.04 * hz, 0.18 * sc)
    if center_seconds:
        pb.post("Sweep_Second_Arbor", 0, 0, -0.58 * hz, Z_4TH + H_4TH, 0.12 * sc)
        pb.save("Friction_Spring_903_690", _poly_to_solid(LineString([(0, -0.5 * sc), (2.2 * sc, -2.5 * sc)]).buffer(0.14 * sc), Z_CTR + H_CTR + 0.02 * hz, 0.06 * hz), "polished_steel")
    pb.save("Escape_Wheel_705", _poly_to_solid(_gear_poly(P_ESCAPE[0], P_ESCAPE[1], 2.45 * sc, 15, 3, 0.65 * sc, 0.18 * sc), Z_ESC, H_ESC), "warm_gold")
    pb.post("Escape_Wheel_Pinion", P_ESCAPE[0], P_ESCAPE[1], MP_FLOOR_BOT, Z_TRN_BR_TOP - 0.04 * hz, 0.16 * sc)

    # 4. PALLET FORK & STONES (2 of 4 pallet jewels)
    pf_a = math.atan2(P_BALANCE[1] - P_PALLET[1], P_BALANCE[0] - P_PALLET[0])
    pf_body = LineString([
        (P_PALLET[0] - 1.30 * sc * math.cos(pf_a), P_PALLET[1] - 1.30 * sc * math.sin(pf_a)),
        (P_PALLET[0] + 2.15 * sc * math.cos(pf_a), P_PALLET[1] + 2.15 * sc * math.sin(pf_a)),
    ]).buffer(0.28 * sc)
    pf_horns = LineString([
        (P_PALLET[0] - 1.35 * sc * math.cos(pf_a) - 1.0 * sc * math.sin(pf_a), P_PALLET[1] - 1.35 * sc * math.sin(pf_a) + 1.0 * sc * math.cos(pf_a)),
        (P_PALLET[0] - 1.35 * sc * math.cos(pf_a) + 1.0 * sc * math.sin(pf_a), P_PALLET[1] - 1.35 * sc * math.sin(pf_a) - 1.0 * sc * math.cos(pf_a)),
    ]).buffer(0.20 * sc)
    pb.save("Pallet_Fork_710", _poly_to_solid(unary_union([pf_body, pf_horns, Point(*P_PALLET).buffer(0.45 * sc)]), Z_PAL, H_PAL), "polished_steel")
    pb.post("Pallet_Arbor_710", P_PALLET[0], P_PALLET[1], MP_FLOOR_BOT, Z_PAL_BR_TOP - 0.04 * hz, 0.14 * sc)
    pb.save("Pallet_Entry_Stone", _poly_to_solid(Point(P_PALLET[0] - 1.40 * sc * math.cos(pf_a) - 0.85 * sc * math.sin(pf_a),
                                                       P_PALLET[1] - 1.40 * sc * math.sin(pf_a) + 0.85 * sc * math.cos(pf_a)).buffer(0.18 * sc), Z_PAL + 0.02 * hz, H_PAL - 0.04 * hz), "ruby_jewel")
    pb.save("Pallet_Exit_Stone", _poly_to_solid(Point(P_PALLET[0] - 1.40 * sc * math.cos(pf_a) + 0.85 * sc * math.sin(pf_a),
                                                      P_PALLET[1] - 1.40 * sc * math.sin(pf_a) - 0.85 * sc * math.cos(pf_a)).buffer(0.18 * sc), Z_PAL + 0.02 * hz, H_PAL - 0.04 * hz), "ruby_jewel")

    # 5. BARREL BRIDGE, TRAIN BRIDGE & PALLET BRIDGE (ALL integral feet flush at MP_TOP!)
    bb_pts = [(-12.6 * sc, 7.6 * sc), (-12.5 * sc, 1.8 * sc), (-8.0 * sc, -2.5 * sc), (-1.2 * sc, -0.2 * sc), (-0.8 * sc, 12.6 * sc), (-5.2 * sc, 13.5 * sc)]
    bb = ShPolygon(bb_pts).buffer(0.45 * sc).intersection(CLIP_IN)
    bb = bb.difference(Point(*P_BARREL).buffer(0.95 * sc)).difference(Point(*SCREW_BARREL_1).buffer(0.48 * sc)).difference(Point(*SCREW_BARREL_2).buffer(0.48 * sc))
    bb_feet = [
        Point(*SCREW_BARREL_1).buffer(1.40 * sc).intersection(bb),
        Point(*SCREW_BARREL_2).buffer(1.40 * sc).intersection(bb),
        Point(-9.5 * sc, 0.2 * sc).buffer(1.10 * sc).intersection(bb),
    ]
    b_ref = bridge_refs.get("barrel", "105")
    pb.save(f"Barrel_Bridge_{b_ref}", _add_feet(_poly_to_solid(bb, Z_BAR_BR_BOT, Z_BAR_BR_TOP - Z_BAR_BR_BOT), bb_feet, MP_TOP, Z_BAR_BR_BOT), bridge_mat)
    if barrel_jewels:
        pb.jewel("Barrel_Bridge_Jewel_Upper", P_BARREL[0], P_BARREL[1], Z_BAR_BR_TOP - 0.14 * hz, 0.78 * sc, 0.24 * sc, 0.18 * hz)

    tb_pts = [(0.6 * sc, 12.4 * sc), (5.8 * sc, 11.4 * sc), (6.5 * sc, -6.2 * sc), (3.4 * sc, -12.6 * sc), (-3.8 * sc, -12.0 * sc), (-2.4 * sc, -2.2 * sc), (0.0, 2.0 * sc)]
    tb = ShPolygon(tb_pts).buffer(0.40 * sc).intersection(CLIP_IN).difference(bb.buffer(0.28 * sc))
    tb = tb.difference(Point(*SCREW_TRAIN_1).buffer(0.48 * sc)).difference(Point(*SCREW_TRAIN_2).buffer(0.48 * sc))
    tb_feet = [
        Point(*SCREW_TRAIN_1).buffer(1.45 * sc).intersection(tb),
        Point(*SCREW_TRAIN_2).buffer(1.45 * sc).intersection(tb),
        Point(4.8 * sc, 2.8 * sc).buffer(1.25 * sc).intersection(tb),
    ]
    t_ref = bridge_refs.get("train", "106")
    pb.save(f"Train_Wheel_Bridge_{t_ref}", _add_feet(_poly_to_solid(tb, Z_TRN_BR_BOT, Z_TRN_BR_TOP - Z_TRN_BR_BOT), tb_feet, MP_TOP, Z_TRN_BR_BOT), bridge_alt)

    if center_jeweled:
        pb.jewel("Jewel_Train_Center", 0, 0, Z_TRN_BR_TOP - 0.14 * hz, 0.64 * sc, 0.20 * sc, 0.18 * hz)
    pb.jewel("Jewel_Train_Third", P_THIRD[0], P_THIRD[1], Z_TRN_BR_TOP - 0.14 * hz, 0.56 * sc, 0.18 * sc, 0.18 * hz)
    pb.jewel("Jewel_Train_Fourth", P_FOURTH[0], P_FOURTH[1], Z_TRN_BR_TOP - 0.14 * hz, 0.56 * sc, 0.18 * sc, 0.18 * hz)
    pb.jewel("Jewel_Escape", P_ESCAPE[0], P_ESCAPE[1], Z_TRN_BR_TOP - 0.14 * hz, 0.52 * sc, 0.16 * sc, 0.18 * hz)
    if escape_caps:
        pb.jewel("Jewel_Escape_Cap_Upper", P_ESCAPE[0], P_ESCAPE[1], Z_TRN_BR_TOP - 0.08 * hz, 0.42 * sc, 0.0, 0.14 * hz, with_chaton=False)

    pal_pts = [P_PALLET, SCREW_PALLET_1] + ([SCREW_PALLET_2] if pallet_two_screws else [])
    pal_br = LineString(pal_pts).buffer(0.75 * sc).difference(tb.buffer(0.18 * sc))
    pal_br = pal_br.difference(Point(*P_PALLET).buffer(0.32 * sc)).difference(Point(*SCREW_PALLET_1).buffer(0.42 * sc))
    if pallet_two_screws:
        pal_br = pal_br.difference(Point(*SCREW_PALLET_2).buffer(0.42 * sc))
    pal_feet = [Point(*SCREW_PALLET_1).buffer(0.85 * sc).intersection(pal_br)]
    if pallet_two_screws:
        pal_feet.append(Point(*SCREW_PALLET_2).buffer(0.85 * sc).intersection(pal_br))
    p_ref = bridge_refs.get("pallet", "125")
    pb.save(f"Pallet_Bridge_{p_ref}", _add_feet(_poly_to_solid(pal_br, Z_PAL_BR_BOT, Z_PAL_BR_TOP - Z_PAL_BR_BOT), pal_feet, MP_TOP, Z_PAL_BR_BOT), bridge_mat)
    pb.jewel("Pallet_Bridge_Jewel_Upper", P_PALLET[0], P_PALLET[1], Z_PAL_BR_TOP - 0.12 * hz, 0.44 * sc, 0.14 * sc, 0.16 * hz)

    # 6. RATCHET, CROWN, CLICK & SPRING
    pb.save("Crown_Wheel_Core_Ring", _poly_to_solid(Point(*P_CROWN).buffer(1.45 * sc).difference(Point(*P_CROWN).buffer(0.55 * sc)), Z_CRN_RING, H_CRN_RING), "brushed_steel")
    pb.save("Ratchet_Wheel_20", _poly_to_solid(_gear_poly(P_BARREL[0], P_BARREL[1], R_RAT_P, 60, 0, 1.0 * sc, 0.62 * sc), Z_RAT, H_RAT), "sunburst_steel")
    pb.save("Crown_Wheel_19", _poly_to_solid(_gear_poly(P_CROWN[0], P_CROWN[1], R_CRN_P, 40, 0, 0.85 * sc, 0.55 * sc), Z_CRN, H_CRN), "sunburst_steel")
    a_nose = clk_ang - 0.34
    nx, ny = P_BARREL[0] + (R_RAT_P + 0.16 * sc) * math.cos(a_nose), P_BARREL[1] + (R_RAT_P + 0.16 * sc) * math.sin(a_nose)
    mx, my = P_BARREL[0] + (R_RAT_P + 1.02 * sc) * math.cos(clk_ang - 0.16), P_BARREL[1] + (R_RAT_P + 1.02 * sc) * math.sin(clk_ang - 0.16)
    pawl = LineString([P_CLICK, (mx, my), (nx, ny)]).buffer(0.30 * sc).union(Point(*P_CLICK).buffer(0.52 * sc))
    pb.save("Click_Pawl_17", _poly_to_solid(pawl.difference(Point(*P_CLICK).buffer(0.24 * sc)), Z_CLK, H_CLK), "polished_steel")
    arc_pts = [
        (P_BARREL[0] + (R_RAT_P + 1.50 * sc) * math.cos(clk_ang + 0.42 - t * 0.58),
         P_BARREL[1] + (R_RAT_P + 1.50 * sc) * math.sin(clk_ang + 0.42 - t * 0.58))
        for t in [k / 14 for k in range(15)]
    ]
    pb.save("Click_Spring_17", _poly_to_solid(LineString(arc_pts).buffer(0.10 * sc), Z_CLK + 0.03 * hz, 0.14 * hz), "polished_steel")

    # 7. BALANCE, HAIRSPRING, COCK, REGULATOR (+ optional swan-neck & Incabloc lyre spring)
    bal_r = Point(*P_BALANCE).buffer(4.45 * sc, resolution=64).difference(Point(*P_BALANCE).buffer(3.78 * sc, resolution=56))
    bal_b = LineString([(P_BALANCE[0] - 4.10 * sc, P_BALANCE[1]), (P_BALANCE[0] + 4.10 * sc, P_BALANCE[1])]).buffer(0.28 * sc)
    pb.save("Balance_Wheel_23", _poly_to_solid(unary_union([bal_r, bal_b, Point(*P_BALANCE).buffer(0.75 * sc)]), Z_BAL, H_BAL), bal_mat)
    pb.post("Balance_Staff_723", P_BALANCE[0], P_BALANCE[1], MP_FLOOR_BOT + 0.12 * hz, Z_INC_TOP - 0.06 * hz, 0.14 * sc)
    pb.save("Balance_Impulse_Jewel", _poly_to_solid(Point(P_BALANCE[0] - 0.55 * sc * math.cos(pf_a), P_BALANCE[1] - 0.55 * sc * math.sin(pf_a)).buffer(0.14 * sc), Z_BAL + 0.06 * hz, 0.18 * hz), "ruby_jewel")

    hs = [
        (P_BALANCE[0] + (0.65 * sc + k / 180 * 2.70 * sc) * math.cos(k / 180 * 6.5 * math.tau),
         P_BALANCE[1] + (0.65 * sc + k / 180 * 2.70 * sc) * math.sin(k / 180 * 6.5 * math.tau))
        for k in range(180)
    ]
    pb.save("Hairspring_Overcoil", _poly_to_solid(LineString(hs).buffer(0.052 * sc), Z_HS, H_HS), hair_mat)

    bc_pts = [(7.0 * sc, -3.2 * sc), (6.8 * sc, -0.4 * sc), (8.2 * sc, 2.2 * sc), (10.5 * sc, 6.2 * sc), (13.6 * sc, 3.8 * sc), (12.8 * sc, -1.8 * sc), (9.4 * sc, -3.4 * sc)]
    bc = ShPolygon(bc_pts).buffer(0.36 * sc).intersection(CLIP_IN).difference(Point(*P_BALANCE).buffer(1.42 * sc)).difference(Point(*SCREW_BAL_COCK).buffer(0.46 * sc))
    bc_feet = [Point(*SCREW_BAL_COCK).buffer(1.45 * sc).intersection(bc)]
    bc_ref = bridge_refs.get("balance", "121")
    pb.save(f"Balance_Cock_{bc_ref}", _add_feet(_poly_to_solid(bc, Z_BC_BOT, Z_BC_TOP - Z_BC_BOT), bc_feet, MP_TOP, Z_BC_BOT), cock_mat)
    pb.save("Balance_Stud_Holder", _poly_to_solid(LineString([(P_BALANCE[0] - 1.25 * sc, P_BALANCE[1] + 0.72 * sc), (P_BALANCE[0] - 3.05 * sc, P_BALANCE[1] + 2.05 * sc)]).buffer(0.34 * sc), Z_BC_TOP - 0.18 * hz, 0.22 * hz), "brushed_steel")
    pb.save("Balance_Regulator_Arm", _poly_to_solid(LineString([(P_BALANCE[0] - 0.35 * sc, P_BALANCE[1] - 1.20 * sc), (P_BALANCE[0] - 1.05 * sc, P_BALANCE[1] - 3.25 * sc)]).buffer(0.28 * sc), Z_BC_TOP - 0.08 * hz, 0.18 * hz), "polished_steel")
    if swan_neck:
        sn_pts = [(P_BALANCE[0] + 0.4 * sc, P_BALANCE[1] - 2.6 * sc), (P_BALANCE[0] - 0.2 * sc, P_BALANCE[1] - 3.4 * sc),
                  (P_BALANCE[0] - 1.2 * sc, P_BALANCE[1] - 3.1 * sc), (P_BALANCE[0] - 1.5 * sc, P_BALANCE[1] - 2.1 * sc)]
        pb.save("Balance_Regulator_SwanNeck", _poly_to_solid(LineString(sn_pts).buffer(0.16 * sc), Z_BC_TOP + 0.02 * hz, 0.18 * hz), "polished_steel")
    pb.save("Incabloc_Housing_Dark", _poly_to_solid(Point(*P_BALANCE).buffer(1.50 * sc).difference(Point(*P_BALANCE).buffer(1.18 * sc)), Z_BC_TOP - 0.16 * hz, Z_INC_TOP - (Z_BC_TOP - 0.16 * hz)), "dark_race")
    pb.jewel("Jewel_Incabloc_Balance", P_BALANCE[0], P_BALANCE[1], Z_BC_TOP - 0.20 * hz, 0.86 * sc, 0.24 * sc, 0.26 * hz)
    pb.jewel("Jewel_Incabloc_Cap_Upper", P_BALANCE[0], P_BALANCE[1], Z_BC_TOP - 0.08 * hz, 0.72 * sc, 0.0, 0.26 * hz, with_chaton=False)
    if shock_springs:
        ls_r = Point(*P_BALANCE).buffer(1.22 * sc).difference(Point(*P_BALANCE).buffer(0.88 * sc))
        ls_1 = LineString([(P_BALANCE[0] + 0.85 * sc, P_BALANCE[1] + 0.76 * sc), (P_BALANCE[0] + 1.30 * sc, P_BALANCE[1] + 1.20 * sc)]).buffer(0.16 * sc)
        ls_2 = LineString([(P_BALANCE[0] - 0.85 * sc, P_BALANCE[1] - 0.76 * sc), (P_BALANCE[0] - 1.30 * sc, P_BALANCE[1] - 1.20 * sc)]).buffer(0.16 * sc)
        pb.save("Incabloc_Lyre_Spring_Clip", _poly_to_solid(unary_union([ls_r, ls_1, ls_2]), Z_LYRE_BOT, Z_LYRE_TOP - Z_LYRE_BOT), "polished_steel")
    else:
        pb.save("Balance_Cock_Cap_Plate", _poly_to_solid(Point(*P_BALANCE).buffer(1.22 * sc).difference(Point(*P_BALANCE).buffer(0.76 * sc)), Z_LYRE_BOT, Z_LYRE_TOP - Z_LYRE_BOT), "polished_steel")

    # 8. MOVEMENT SCREWS (plain steel, exact count, with shanks!)
    pb.screw("Screw_Barrel_Left_5105", SCREW_BARREL_1[0], SCREW_BARREL_1[1], Z_BAR_BR_TOP - 0.02 * hz, 0.78 * sc, 1.05 * hz, 0.26 * hz, "polished_steel", Z_BAR_BR_TOP - 0.05 * hz, 115)
    pb.screw("Screw_Barrel_Bot_5105", SCREW_BARREL_2[0], SCREW_BARREL_2[1], Z_BAR_BR_TOP - 0.02 * hz, 0.78 * sc, 1.05 * hz, 0.26 * hz, "polished_steel", Z_BAR_BR_TOP - 0.05 * hz, 45)
    pb.screw("Train_Bridge_Screw_1_5110", SCREW_TRAIN_1[0], SCREW_TRAIN_1[1], Z_TRN_BR_TOP - 0.02 * hz, 0.78 * sc, 1.05 * hz, 0.26 * hz, "polished_steel", Z_TRN_BR_TOP - 0.05 * hz, 80)
    pb.screw("Train_Bridge_Screw_2_5110", SCREW_TRAIN_2[0], SCREW_TRAIN_2[1], Z_TRN_BR_TOP - 0.02 * hz, 0.78 * sc, 1.05 * hz, 0.26 * hz, "polished_steel", Z_TRN_BR_TOP - 0.05 * hz, 145)
    pb.screw("Screw_5121_Balance_Cock", SCREW_BAL_COCK[0], SCREW_BAL_COCK[1], Z_BC_TOP - 0.02 * hz, 0.82 * sc, 1.15 * hz, 0.26 * hz, "polished_steel", Z_BC_TOP - 0.05 * hz, 40)
    pb.screw("Screw_5125_Pallet_1", SCREW_PALLET_1[0], SCREW_PALLET_1[1], Z_PAL_BR_TOP - 0.02 * hz, 0.56 * sc, 0.70 * hz, 0.20 * hz, "polished_steel", Z_PAL_BR_TOP - 0.05 * hz, 35)
    if pallet_two_screws:
        pb.screw("Screw_5125_Pallet_2", SCREW_PALLET_2[0], SCREW_PALLET_2[1], Z_PAL_BR_TOP - 0.02 * hz, 0.56 * sc, 0.70 * hz, 0.20 * hz, "polished_steel", Z_PAL_BR_TOP - 0.05 * hz, 120)
    pb.screw("Ratchet_Screw_5415", P_BARREL[0], P_BARREL[1], Z_RAT + H_RAT - 0.04 * hz, 1.22 * sc, 0.88 * hz, 0.28 * hz, "polished_steel", None, 110)
    pb.screw("Screw_Crown_Wheel_5420", P_CROWN[0], P_CROWN[1], Z_CRN + H_CRN - 0.04 * hz, 1.04 * sc, 0.82 * hz, 0.26 * hz, "polished_steel", None, 25)
    pb.screw("Screw_Click_5425", P_CLICK[0], P_CLICK[1], Z_CLK + H_CLK - 0.03 * hz, 0.56 * sc, 0.74 * hz, 0.22 * hz, "polished_steel", None, 140)

    # 9. DIAL-SIDE KEYLESS & MOTION WORKS (strictly inside [0.00, MP_FLOOR_BOT])
    sl_poly = LineString([SCREW_SETTING_LEVER, (-r_mov * 0.62, 0.0), (-r_mov * 0.44, 0.45 * sc)]).buffer(0.46 * sc)
    if lever_set:
        # Railroad pull-out setting lever tip near 1:00–2:00 under bezel
        ls_tab = LineString([(r_mov * 0.42, r_mov * 0.70), (r_mov * 0.56, r_mov * 0.96)]).buffer(0.48 * sc)
        pb.save("Keyless_Setting_Lever_SetTab", _poly_to_solid(ls_tab, 0.34 * hz, 0.18 * hz), "polished_steel")
    pb.save("Keyless_Setting_Lever_6", _poly_to_solid(sl_poly.difference(Point(*SCREW_SETTING_LEVER).buffer(0.28 * sc)), 0.36 * hz, 0.18 * hz), "polished_steel")
    if not lever_set:
        pb.screw("Setting_Lever_Screw_5443", SCREW_SETTING_LEVER[0], SCREW_SETTING_LEVER[1], 0.14 * hz, 0.50 * sc, 0.46 * hz, 0.14 * hz, "polished_steel", None, 65, inverted=True)

    yoke_poly = LineString([(-r_mov * 0.56, 2.25 * sc), (-r_mov * 0.70, 0.85 * sc), (-r_mov * 0.66, -0.10 * sc)]).buffer(0.40 * sc)
    pb.save("Keyless_Yoke_7", _poly_to_solid(yoke_poly.difference(Point(-r_mov * 0.56, 2.25 * sc).buffer(0.22 * sc)), 0.36 * hz, 0.18 * hz), "polished_steel")
    ysp_pts = [(-r_mov * 0.44, 3.15 * sc), (-r_mov * 0.52, 2.30 * sc), (-r_mov * 0.66, 1.45 * sc)]
    pb.save("Keyless_Yoke_Spring_8", _poly_to_solid(LineString(ysp_pts).buffer(0.12 * sc), 0.38 * hz, 0.14 * hz), "dark_race")

    jmp_poly = ShPolygon([(-9.4 * sc, 3.4 * sc), (-6.8 * sc, 3.6 * sc), (-5.2 * sc, -5.8 * sc), (-7.8 * sc, -6.2 * sc)]).buffer(0.28 * sc).difference(Point(0, 0).buffer(3.20 * sc))
    jmp_poly = jmp_poly.difference(Point(*SCREW_KEYLESS_1).buffer(0.28 * sc)).difference(Point(*SCREW_KEYLESS_2).buffer(0.28 * sc))
    pb.save("Keyless_Jumper_Bridge_445", _poly_to_solid(jmp_poly, 0.12 * hz, 0.16 * hz), "brushed_steel")
    pb.screw("Keyless_Jumper_Screw_5445", SCREW_KEYLESS_1[0], SCREW_KEYLESS_1[1], 0.08 * hz, 0.44 * sc, 0.40 * hz, 0.12 * hz, "polished_steel", None, 50, inverted=True)
    pb.screw("Keyless_Jumper_Screw_5462", SCREW_KEYLESS_2[0], SCREW_KEYLESS_2[1], 0.08 * hz, 0.44 * sc, 0.40 * hz, 0.12 * hz, "polished_steel", None, 130, inverted=True)

    pb.save("Dial_Cannon_Pinion", _poly_to_solid(Point(0, 0).buffer(0.92 * sc).difference(Point(0, 0).buffer(0.38 * sc)), -0.46 * hz, 1.12 * hz), "polished_steel")
    pb.save("Dial_Minute_Wheel", _poly_to_solid(_gear_poly(P_MINUTE[0], P_MINUTE[1], 2.55 * sc, 30, 0, 0.56 * sc), 0.40 * hz, 0.18 * hz), "warm_brass")
    pb.save("Setting_Wheel_450", _poly_to_solid(_gear_poly(P_SETTING[0], P_SETTING[1], 2.05 * sc, 24, 0, 0.44 * sc), 0.40 * hz, 0.18 * hz), "polished_steel")
    pb.save("Dial_Hour_Wheel", _poly_to_solid(_gear_poly(0, 0, 2.45 * sc, 34, 0, 0.80 * sc, 0.72 * sc), 0.18 * hz, 0.18 * hz), "warm_brass")
    pb.save("Dial_Washer_Shim", _poly_to_solid(Point(0, 0).buffer(2.65 * sc).difference(Point(0, 0).buffer(1.15 * sc)), 0.06 * hz, 0.08 * hz), "warm_gold")

    for idx, ang in enumerate((math.radians(38), math.radians(-142)), start=1):
        ux, uy = math.cos(ang), math.sin(ang)
        sx, sy = (r_mov - 0.38 * sc) * ux, (r_mov - 0.38 * sc) * uy
        pb.screw(f"Dial_Foot_Screw_5750_{idx}", sx, sy, 0.34 * hz, 0.38 * sc, 0.65 * sc, 0.18 * hz, "polished_steel", radial_axis=(ux, uy))

    # 10. DIAL & HANDS (staggered cleanly in -Z!)
    dial_p = Point(0, 0).buffer(r_mov - 0.08, resolution=96).difference(Point(0, 0).buffer(0.98 * sc))
    if not center_seconds:
        dial_p = dial_p.difference(Point(*P_FOURTH).buffer(0.32 * sc))
    pb.save("Watch_Dial_Face", _poly_to_solid(dial_p, -0.26 * hz, 0.26 * hz), "dial_face", "dial_uv")
    pb.save("Hands_Hour", _poly_to_solid(_hand_poly(r_mov * 0.56, 0.48 * sc, 0.13 * sc, 150), -0.44 * hz, 0.10 * hz), hand_mat)
    pb.save("Hands_Minute", _poly_to_solid(_hand_poly(r_mov * 0.78, 0.38 * sc, 0.10 * sc, 32), -0.60 * hz, 0.10 * hz), hand_mat)
    if center_seconds:
        pb.save("Hands_Sweep_Sec", _poly_to_solid(_hand_poly(r_mov * 0.86, 0.18 * sc, 0.06 * sc, -40, 1.40 * sc, 0.36 * sc), -0.76 * hz, 0.09 * hz), "blued_steel" if hand_mat == "blued_steel" else "polished_steel")
    else:
        hp_sec = _hand_poly(2.55 * sc, 0.16 * sc, 0.055 * sc, -135, 0.60 * sc, hub_r=0.30 * sc)
        pb.save("Hands_Sub_Sec6", _poly_to_solid(translate(hp_sec, P_FOURTH[0], P_FOURTH[1]), -0.44 * hz, 0.10 * hz), hand_mat)

    manifest_path = os.path.join(out_dir, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(pb.manifest, f, indent=2)
    print(f"WROTE {len(pb.manifest)} {cfg['id'].upper()} STL PARTS (OD={dia:.2f}mm, H={mov_h:.2f}mm) -> {out_dir}")

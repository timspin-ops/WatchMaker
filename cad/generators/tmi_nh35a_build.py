"""
Reproducible Build123d generator for TMI NH35A (OD Ø27.40 mm, dial seat -> rotor top = 5.32 mm).

Provenance:
  Consolidated from:
    - build_nh35_v7_official_glb.py (92 base parts)
    - enrich_wave12_clips.py (real keyless/dial/date parts only; removed non-NH35A
      Click_Spring_17, Screw_Click_Spring, and Setting_Lever_Screw_6)
    - patch_date_cover_heights.py (Date_Cover_Plate & screws integrated directly)
  Primary manufacturer reference (kept outside repo):
    - TMI Cal. NH3 Series Technical Guide & Parts Catalogue (tmi_nh3_tg.pdf, rev 25062025)
      * PDF p.2 (printed p.1): OD Ø27.40 mm, casing dia Ø29.36 mm (with spacer 4408 172),
        total height 5.32 mm, 21,600 vph, 53 deg lift angle, 41+ h power reserve.
      * PDF p.6-7 (printed p.5-6): NH35A calendar, motion works, lower Diashock, spacer.
      * PDF p.9-11 (printed p.8-10): rotor, auto bridge, balance, pallet, barrel/train,
        center wheel bridge (0122 302), balance stop lever (0601 183), keyless works, stem (0351 200).
      * PDF p.12 (printed p.11): NH35A-specific part codes (date dial 0878 208, rotor 0509 467/468,
        balance 0310 183, center 0221 183, fourth 0144 184, cannon pinion 0225 425, yoke 0384 183,
        setting lever 0383 185).
      * PDF p.13 (printed p.12): NH35A-specific parts & complete screw table
        (0012 354, 0012 168, 0012 485, 0012 919, 0012 100).

UNVERIFIED / ENGINEERED GEOMETRY NOTE:
  tmi_nh3_tg.pdf does NOT publish:
    - explicit height datum cross-section (convention used: dial seat = -0.90 mm -> rotor top = +4.42 mm = 5.32 mm),
    - individual bridge/wheel/plate thicknesses or axial Z-tier heights,
    - screw head diameters, screw heights, or thread pitches,
    - hand heights (H1/H2/H3), stem height from dial seat, or jewel count (24J).
  XY coordinates follow the traced nh35_rotor_off_grid_9h.png / PDF drawings.
  Internal Z-tiers, radii, and teeth counts are parametric approximations constrained to
  Ø27.40 mm x 5.32 mm with seated bridge pillars (0 mm rest gap on mainplate top) and
  non-overlapping going-train / auto-train / dial-side clearances.

Coordinate frame (matches all WatchBench GLBs after Blender export_yup=True):
  - Crown / winding stem at 9:00 (-X), 12:00 at +Y, caseback = +Z (glTF +Y), dial = -Z (glTF -Y).
  - Real punched through-holes for bearings, pivots, jewels, barrel arbor, and screws.

Run with Build123d venv Python (NOT bare `python` on Windows):
  C:\\Users\\timsp\\.gemini\\antigravity\\plugin_data\\cad\\venv\\Scripts\\python.exe cad/generators/tmi_nh35a_build.py [--out-dir DIR]
"""
import argparse
import json
import math
import os
import shutil

from build123d import *
from shapely.geometry import LineString, Point, Polygon as ShPolygon, box as ShBox
from shapely.ops import orient, unary_union

DEFAULT_OUT_DIR = r"C:\Users\timsp\.gemini\antigravity\brain\dfc78097-7d66-4095-99b9-7efe3818afcc\scratch\nh35a_parts"

# Official TMI NH35A envelope (tmi_nh3_tg.pdf, PDF p.2 / printed p.1)
DIA_MM = 27.40
TOTAL_HEIGHT_MM = 5.32
R_MP = DIA_MM * 0.5          # 13.70 mm
R_LIP = 12.80                # stepped mainplate edge lip (engineered)
CLIP = Point(0.0, 0.0).buffer(R_MP, resolution=128)
CLIP_IN = Point(0.0, 0.0).buffer(R_LIP, resolution=96)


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
# XY COORDINATES (mm, crown 9:00 = -X, 12:00 = +Y)
# Traced from nh35_rotor_off_grid_9h.png / tmi_nh3_tg.pdf drawings (unverified mm)
# ==============================================================================
P_CENTER = (0.00, 0.00)     # Center wheel & sweep-seconds pinion
P_BALANCE = (7.15, -0.35)   # Balance complete (0310 183) + Diashock
P_BARREL = (-0.70, 6.55)    # Barrel complete (0201 083) + Ratchet wheel (0285 051)
P_RED1 = (1.35, -4.55)      # First reduction wheel (0511 010)
P_RED2 = (-3.85, 3.65)      # Second reduction wheel & pinion (0514 183)

# Going train radii (engineered for clean physical clearance inside 27.40 mm)
R_BAR_P = 4.90
R_RATCHET_P = 3.85
R_C_P = 2.45
R_3_PIN = 0.72
R_C_PIN = 0.75
R_4_P = 1.65
R_E_P = 1.38
R_BAL_OUT = 3.65

# Solve Third wheel to mesh Barrel -> 3rd pinion AND 3rd wheel -> Center pinion
P_THIRD = solve_circle_pair(P_BARREL, R_BAR_P + R_3_PIN, P_CENTER, 3.40, pick_sign=-1)
if dist(P_THIRD, P_BALANCE) < R_BAL_OUT + 0.50:
    P_THIRD = solve_circle_pair(P_BARREL, R_BAR_P + R_3_PIN, P_CENTER, 3.40, pick_sign=+1)
R_3_P = dist(P_THIRD, P_CENTER) - R_C_PIN

P_FOURTH = (-3.10, -2.65)
P_ESCAPE = (3.10, -1.65)
R_E_PIN = max(0.55, dist(P_CENTER, P_ESCAPE) - R_C_P)

# Pallet fork along Escape -> Balance line (stones just shy of escape teeth pitch to avoid solid overlap)
u_eb_x = (P_BALANCE[0] - P_ESCAPE[0]) / dist(P_ESCAPE, P_BALANCE)
u_eb_y = (P_BALANCE[1] - P_ESCAPE[1]) / dist(P_ESCAPE, P_BALANCE)
P_PALLET = (P_ESCAPE[0] + u_eb_x * 1.95, P_ESCAPE[1] + u_eb_y * 1.95)

# Verify key clearances
print("NH35A TRAIN CHECK:")
print(f"  Barrel->3rdPin  : P_THIRD=({P_THIRD[0]:.2f},{P_THIRD[1]:.2f}) d={dist(P_BARREL, P_THIRD):.2f} R_BAR={R_BAR_P:.2f} R_3_PIN={R_3_PIN:.2f}")
print(f"  3rd->CtrPin     : d={dist(P_THIRD, P_CENTER):.2f} R_3_P={R_3_P:.2f} R_C_PIN={R_C_PIN:.2f}")
print(f"  3rd->Balance    : d={dist(P_THIRD, P_BALANCE):.2f} (R_BAL={R_BAL_OUT:.2f})")
print(f"  Ctr->EscPin     : d={dist(P_CENTER, P_ESCAPE):.2f} R_C_P={R_C_P:.2f} R_E_PIN={R_E_PIN:.2f}")
print(f"  Esc->Balance    : d={dist(P_ESCAPE, P_BALANCE):.2f} (R_BAL={R_BAL_OUT:.2f})")
print(f"  Esc->Pallet->Bal: d_ep={dist(P_ESCAPE, P_PALLET):.2f} d_pb={dist(P_PALLET, P_BALANCE):.2f}")
assert dist(P_THIRD, P_BALANCE) > R_BAL_OUT + 0.35, "Third wheel pinion collides with balance wheel!"
assert dist(P_ESCAPE, P_BALANCE) > R_BAL_OUT + 0.25, "Escape pinion collides with balance wheel!"

# ==============================================================================
# AXIAL Z-STACK (mm): dial seat = -0.90 mm, rotor cap top = +4.42 mm => 5.320 mm
# Note: mainplate bottom = 0.00, top = 0.90; ALL bridges include integral
# mounting feet/pillars reaching down to MP_TOP = 0.90 (0.000 mm rest gap).
# Internal layer thicknesses are engineered approximations (NOT in PDF).
# ==============================================================================
DIAL_SEAT_Z = -0.90
MOV_TOP_Z = DIAL_SEAT_Z + TOTAL_HEIGHT_MM  # +4.42 mm EXACT

MP_BOT = 0.00
MP_TOP = 0.90

# Barrel recessed into mainplate pocket
Z_BAR_FLOOR = 0.22
Z_BAR_TOP = 1.32

# Non-overlapping going-train wheel tiers (strictly above Barrel_Lid 1.32!)
H_WHEEL = 0.16
Z_CENTER = 1.38   # [1.38, 1.54]
Z_THIRD = 1.60    # [1.60, 1.76]
Z_FOURTH = 1.82   # [1.82, 1.98]
Z_ESCAPE = 2.04   # [2.04, 2.20]
Z_PALLET = 2.05   # [2.05, 2.19]

# Balance & hairspring
Z_BAL_BOT = 1.48  # [1.48, 1.86]
Z_HS_BOT = 1.92   # [1.92, 2.04]

# Center wheel bridge (0122 302)
Z_CB_BOT = 2.02
Z_CB_TOP = 2.22

# Barrel & train wheel bridge (0114 283) — top plate [2.26, 2.64] + feet to MP_TOP (0.90)
Z_BRIDGE_BOT = 2.26
Z_BRIDGE_TOP = 2.64

# Pallet bridge (0161 300) — top plate [2.26, 2.68] (slightly proud of train bridge, XY clear) + feet to MP_TOP
Z_PAL_BR_BOT = 2.26
Z_PAL_BR_TOP = 2.68

# Ratchet wheel (0285 051), one-piece click (0381 004), sliding spring (0363 184)
Z_RATCHET = 2.70      # [2.70, 2.94]
Z_RATCHET_TOP = 2.94
Z_RATCHET_SCR_SEAT = 2.90
Z_RATCHET_SCR_TOP = 3.14

# Balance bridge (0173 353) — top plate [2.74, 3.12] + foot to MP_TOP (0.90)
Z_BAL_COCK = 2.74
Z_BAL_COCK_TOP = 3.12

# Automatic train — strictly ABOVE Balance_Bridge (3.12) and Ratchet screw (3.14)!
Z_AUTO_WH_BOT = 3.20  # [3.20, 3.40]
Z_AUTO_BR_BOT = 3.46  # [3.46, 3.78] + feet to MP_TOP (0.90)
Z_AUTO_BR_TOP = 3.78

# Oscillating weight (0509 467 / 0509 468) — top at MOV_TOP_Z = 4.42 exact!
Z_ROTOR_BOT = 3.90
Z_ROTOR_TOP = 4.38

assert abs((MOV_TOP_Z - DIAL_SEAT_Z) - 5.32) < 1e-6


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    args = parser.parse_args()
    out_dir = args.out_dir
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)

    manifest = []

    def save_part(name, shape_obj, material, uv_mode="planar"):
        if shape_obj is None:
            return
        stl = os.path.join(out_dir, f"{name}.stl")
        export_stl(shape_obj, stl, tolerance=0.015, angular_tolerance=0.12)
        manifest.append({"name": name, "stl": stl, "material": material, "uv_mode": uv_mode})

    def poly_to_solid(sh_poly, z0, h):
        if sh_poly is None or sh_poly.is_empty:
            return None
        parts = [
            g for g in (sh_poly.geoms if hasattr(sh_poly, "geoms") else [sh_poly])
            if g.geom_type == "Polygon" and g.area > 0.008
        ]
        solids = []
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
            solids.append(bp.part)
        if not solids:
            return None
        out = solids[0]
        for s in solids[1:]:
            out = out + s
        return out

    def fuse_shapes(*shapes):
        sols = [s for s in shapes if s is not None]
        out = sols[0]
        for s in sols[1:]:
            out = out + s
        return out

    def make_pillar(x, y, z_bot, z_top, r_out=0.72, r_hole=0.34):
        ring = Point(x, y).buffer(r_out, resolution=24).difference(Point(x, y).buffer(r_hole, resolution=20))
        return poly_to_solid(ring, z_bot, z_top - z_bot)

    def gear_poly(cx, cy, r_pitch, teeth, spoke_n=0, hub_r=0.50):
        m = (2.0 * r_pitch) / teeth
        r_out = r_pitch + 0.85 * m
        r_root = max(hub_r + 0.12, r_pitch - 1.15 * m)
        pts = []
        for i in range(teeth):
            a0 = (i / teeth) * math.tau
            da = math.tau / teeth
            pts.append((cx + r_root * math.cos(a0), cy + r_root * math.sin(a0)))
            pts.append((cx + r_out * math.cos(a0 + da * 0.20), cy + r_out * math.sin(a0 + da * 0.20)))
            pts.append((cx + r_out * math.cos(a0 + da * 0.44), cy + r_out * math.sin(a0 + da * 0.44)))
            pts.append((cx + r_root * math.cos(a0 + da * 0.66), cy + r_root * math.sin(a0 + da * 0.66)))
        p = ShPolygon(pts).buffer(0)
        if spoke_n > 0 and r_root - hub_r > 0.58:
            r_in = hub_r + 0.20
            r_rim = r_root - 0.26
            if r_rim > r_in + 0.18:
                cut_holes = []
                for s in range(spoke_n):
                    sa0 = (s / spoke_n) * math.tau + 0.22
                    sa1 = ((s + 1) / spoke_n) * math.tau - 0.22
                    arc = [(cx + r_in * math.cos(sa0 + (sa1 - sa0) * t / 10), cy + r_in * math.sin(sa0 + (sa1 - sa0) * t / 10)) for t in range(11)]
                    arc += [(cx + r_rim * math.cos(sa1 - (sa1 - sa0) * t / 10), cy + r_rim * math.sin(sa1 - (sa1 - sa0) * t / 10)) for t in range(11)]
                    cut_holes.append(ShPolygon(arc).buffer(0))
                p = p.difference(unary_union(cut_holes))
        p = p.difference(Point(cx, cy).buffer(0.18, resolution=20))
        return p

    def make_screw(name, x, y, z_seat, head_r=0.78, h_shank=0.95, head_h=0.22,
                   mat="polished_steel", cb_z=None, slot_deg=35.0, slot_top_z=None, dial_side=False):
        with BuildPart() as bp:
            if dial_side:
                with Locations([(x, y, z_seat)]):
                    Cylinder(radius=head_r * 0.45, height=h_shank, align=(Align.CENTER, Align.CENTER, Align.MIN))
                with Locations([(x, y, z_seat - head_h + 0.04)]):
                    Cylinder(radius=head_r, height=head_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
            else:
                with Locations([(x, y, z_seat - h_shank + 0.10)]):
                    Cylinder(radius=head_r * 0.45, height=h_shank, align=(Align.CENTER, Align.CENTER, Align.MIN))
                with Locations([(x, y, z_seat)]):
                    Cylinder(radius=head_r, height=head_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
        save_part(name, bp.part, mat, "radial")
        rad = math.radians(slot_deg)
        slot = LineString([
            (x - head_r * 0.90 * math.cos(rad), y - head_r * 0.90 * math.sin(rad)),
            (x + head_r * 0.90 * math.cos(rad), y + head_r * 0.90 * math.sin(rad)),
        ]).buffer(max(0.075, head_r * 0.14), cap_style=2)
        if dial_side:
            sz = z_seat - head_h + 0.01
            save_part(f"{name}_Slot_Dark", poly_to_solid(slot, sz, 0.06), "dark_slot")
        else:
            sz = slot_top_z - 0.05 if slot_top_z is not None else z_seat + head_h - 0.04
            save_part(f"{name}_Slot_Dark", poly_to_solid(slot, sz, 0.05), "dark_slot")
        if cb_z is not None:
            cb = Point(x, y).buffer(head_r + 0.16, resolution=28).difference(Point(x, y).buffer(head_r - 0.02, resolution=24))
            save_part(f"{name}_Counterbore", poly_to_solid(cb, cb_z, 0.08), "dark_race")

    def make_jewel(name, x, y, z0, r_out=0.60, r_hole=0.18, h=0.20, chaton=True):
        j = Point(x, y).buffer(r_out, resolution=28).difference(Point(x, y).buffer(r_hole, resolution=20))
        save_part(name, poly_to_solid(j, z0, h), "ruby_jewel")
        if chaton:
            ch = Point(x, y).buffer(r_out + 0.20, resolution=28).difference(Point(x, y).buffer(r_out - 0.02, resolution=24))
            save_part(f"{name}_Chaton_Gold", poly_to_solid(ch, z0 - 0.02, h * 0.72), "warm_brass")

    def make_pinion_post(name, x, y, z0, z1, r=0.22):
        with BuildPart() as bp:
            with Locations([(x, y, z0)]):
                Cylinder(radius=r, height=max(0.16, z1 - z0), align=(Align.CENTER, Align.CENTER, Align.MIN))
        save_part(name, bp.part, "polished_steel")

    # ==========================================================================
    # 1. MAINPLATE_NH35A (Ø27.40 mm, Z=[0.00, 0.90] with punched through-holes)
    # ==========================================================================
    mp_poly = CLIP
    # Winding stem channel @ 9:00 (-X) and subtle case slot @ 3:00 (+X, keeps max XZ = 27.40!)
    notches = [
        ShBox(-14.2, -0.75, -11.5, 0.75),  # stem slot @ 9:00
        ShBox(12.6, -2.5, 14.0, 2.0),      # outer case slot @ 3:00
    ]
    mp_poly = mp_poly.difference(unary_union(notches))

    HOLES_MP = [
        (0.00, 0.00, 0.72),
        (P_BALANCE[0], P_BALANCE[1], 1.25),
        (P_BARREL[0], P_BARREL[1], 0.78),
        (P_THIRD[0], P_THIRD[1], 0.44),
        (P_FOURTH[0], P_FOURTH[1], 0.44),
        (P_ESCAPE[0], P_ESCAPE[1], 0.42),
        (P_PALLET[0], P_PALLET[1], 0.36),
        (P_RED1[0], P_RED1[1], 0.42),
        (P_RED2[0], P_RED2[1], 0.42),
        # Bridge screw seats
        (-8.35, 2.35, 0.45),
        (-3.20, -4.95, 0.45),
        (2.85, 8.85, 0.45),
        (6.40, -6.50, 0.45),
        (4.80, 7.80, 0.42),
        (4.40, 5.20, 0.42),
        (1.65, -2.35, 0.35),
        (2.40, -3.70, 0.35),
    ]
    for hx, hy, hr in HOLES_MP:
        mp_poly = mp_poly.difference(Point(hx, hy).buffer(hr, resolution=24))
    save_part("Mainplate_NH35A", poly_to_solid(mp_poly, MP_BOT, MP_TOP), "perlage_nickel")

    # Lower mainplate jewels (seated inside mainplate [0.00, 0.90])
    make_jewel("Mainplate_Jewel_Center", 0.00, 0.00, MP_TOP - 0.14, 0.68, 0.22, 0.16, True)
    make_jewel("Mainplate_Jewel_Balance", P_BALANCE[0], P_BALANCE[1], MP_BOT + 0.18, 0.85, 0.22, 0.20, True)
    make_jewel("Mainplate_Jewel_Third", P_THIRD[0], P_THIRD[1], MP_TOP - 0.14, 0.50, 0.16, 0.16, True)
    make_jewel("Mainplate_Jewel_Escape", P_ESCAPE[0], P_ESCAPE[1], MP_TOP - 0.14, 0.48, 0.16, 0.16, True)
    make_jewel("Mainplate_Jewel_Pallet", P_PALLET[0], P_PALLET[1], MP_TOP - 0.14, 0.44, 0.14, 0.16, True)

    # Balance stop lever (hacking lever, 0601 183 — PDF p.11 item 54 & p.15)
    stop_pts = [(-2.2, -9.8), (1.8, -9.4), (5.2, -7.8), (6.6, -4.4)]
    stop_poly = LineString(stop_pts).buffer(0.32).difference(Point(5.2, -7.8).buffer(0.14))
    save_part("Balance_Stop_Lever_0601", poly_to_solid(stop_poly, MP_TOP + 0.02, 0.14), "polished_steel")

    # ==========================================================================
    # 2. WINDING STEM (0351 200), CROWN, SLIDING (0282 183) & WINDING PINIONS (0283 020)
    # Recessed along stem axis Z=0.38 so pinions clear Barrel_And_Train_Bridge pillars (Z>=0.90)
    # ==========================================================================
    with BuildPart() as bp_stem:
        with Locations([(-16.80, 0.0, 0.38)]):
            Cylinder(radius=0.32, height=11.80, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
    save_part("Winding_Stem_0351", bp_stem.part, "polished_steel")

    with BuildPart() as bp_crown:
        with Locations([(-18.25, 0.0, 0.38)]):
            Cylinder(radius=2.20, height=1.90, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
            for fi in range(20):
                ang = (fi / 20.0) * math.tau
                fy = 2.18 * math.cos(ang)
                fz = 0.38 + 2.18 * math.sin(ang)
                with Locations([(-18.25, fy, fz)]):
                    Cylinder(radius=0.18, height=1.75, rotation=(0, 90, 0),
                             align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    save_part("Winding_Crown_0351", bp_crown.part, "brushed_steel", "radial")

    with BuildPart() as bp_sl:
        with Locations([(-9.80, 0.0, 0.38)]):
            Cylinder(radius=0.50, height=1.05, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
    save_part("Sliding_Pinion_0282", bp_sl.part, "polished_steel")

    with BuildPart() as bp_wp:
        with Locations([(-7.60, 0.0, 0.38)]):
            Cylinder(radius=0.51, height=1.00, rotation=(0, 90, 0), align=(Align.CENTER, Align.CENTER, Align.MIN))
    save_part("Winding_Pinion_0283", bp_wp.part, "warm_brass")

    # ==========================================================================
    # 3. MAINSPRING BARREL COMPLETE (0201 083) — recessed inside mainplate!
    # ==========================================================================
    b_ring = gear_poly(P_BARREL[0], P_BARREL[1], R_BAR_P, 72, 0, hub_r=4.35)
    save_part("Mainspring_Barrel_0201", poly_to_solid(b_ring, Z_BAR_FLOOR, Z_BAR_TOP - Z_BAR_FLOOR), "warm_brass")
    b_flr = Point(P_BARREL[0], P_BARREL[1]).buffer(4.50, resolution=48).difference(Point(P_BARREL[0], P_BARREL[1]).buffer(0.70, resolution=24))
    save_part("Barrel_Floor", poly_to_solid(b_flr, Z_BAR_FLOOR, 0.14), "warm_brass")
    b_lid = Point(P_BARREL[0], P_BARREL[1]).buffer(4.50, resolution=48).difference(Point(P_BARREL[0], P_BARREL[1]).buffer(0.70, resolution=24))
    save_part("Barrel_Lid", poly_to_solid(b_lid, Z_BAR_TOP - 0.14, 0.14), "sunburst_steel")
    # Barrel arbor stops inside ratchet wheel bore (Z_RATCHET_TOP - 0.02 = 2.92)
    make_pinion_post("Barrel_Arbor", P_BARREL[0], P_BARREL[1], MP_BOT + 0.10, Z_RATCHET_TOP - 0.04, 0.62)

    coil_pts = []
    for k in range(260):
        th = (k / 260.0) * (8.0 * math.tau)
        rr = 1.08 + (k / 260.0) * 2.95
        coil_pts.append((P_BARREL[0] + rr * math.cos(th), P_BARREL[1] + rr * math.sin(th)))
    save_part("Mainspring_Coil", poly_to_solid(LineString(coil_pts).buffer(0.088, cap_style=2), Z_BAR_FLOOR + 0.18, 0.72), "blued_steel")

    # ==========================================================================
    # 4. GOING TRAIN (Strictly non-overlapping vertical tiers above Barrel 1.32!)
    # ==========================================================================
    save_part("Center_Wheel_0221", poly_to_solid(gear_poly(P_CENTER[0], P_CENTER[1], R_C_P, 54, 4, 0.72), Z_CENTER, H_WHEEL), "warm_gold")
    make_pinion_post("Center_Wheel_Pinion", P_CENTER[0], P_CENTER[1], -0.60, Z_CB_TOP - 0.02, 0.36)

    save_part("Third_Wheel_0231", poly_to_solid(gear_poly(P_THIRD[0], P_THIRD[1], R_3_P, 42, 5, 0.56), Z_THIRD, H_WHEEL), "warm_gold")
    make_pinion_post("Third_Wheel_Pinion", P_THIRD[0], P_THIRD[1], MP_TOP - 0.08, Z_BRIDGE_TOP - 0.06, 0.24)

    save_part("Fourth_Wheel_0241", poly_to_solid(gear_poly(P_FOURTH[0], P_FOURTH[1], R_4_P, 38, 4, 0.50), Z_FOURTH, H_WHEEL), "warm_gold")
    make_pinion_post("Fourth_Wheel_Pinion", P_FOURTH[0], P_FOURTH[1], MP_TOP - 0.08, Z_BRIDGE_TOP - 0.06, 0.22)

    save_part("Escape_Wheel_0251", poly_to_solid(gear_poly(P_ESCAPE[0], P_ESCAPE[1], R_E_P, 15, 3, 0.40), Z_ESCAPE, H_WHEEL), "warm_brass")
    make_pinion_post("Escape_Pinion", P_ESCAPE[0], P_ESCAPE[1], MP_TOP - 0.08, Z_BRIDGE_TOP - 0.06, 0.18)

    # Pallet fork (0301 383 — PDF p.9 item 33) clear of escape teeth AABB
    pf_ang = math.atan2(P_BALANCE[1] - P_ESCAPE[1], P_BALANCE[0] - P_ESCAPE[0])
    pf_line = LineString([
        (P_PALLET[0] - 0.45 * math.cos(pf_ang), P_PALLET[1] - 0.45 * math.sin(pf_ang)),
        (P_PALLET[0] + 1.05 * math.cos(pf_ang), P_PALLET[1] + 1.05 * math.sin(pf_ang)),
    ]).buffer(0.16)
    horns = LineString([
        (P_PALLET[0] - 0.48 * math.sin(pf_ang), P_PALLET[1] + 0.48 * math.cos(pf_ang)),
        (P_PALLET[0] + 0.48 * math.sin(pf_ang), P_PALLET[1] - 0.48 * math.cos(pf_ang)),
    ]).buffer(0.14)
    save_part("Pallet_Fork_0301", poly_to_solid(unary_union([pf_line, horns]), Z_PALLET, 0.14), "polished_steel")
    px_en = P_PALLET[0] - 0.42 * math.sin(pf_ang) - 0.16 * math.cos(pf_ang)
    py_en = P_PALLET[1] + 0.42 * math.cos(pf_ang) - 0.16 * math.sin(pf_ang)
    px_ex = P_PALLET[0] + 0.42 * math.sin(pf_ang) - 0.16 * math.cos(pf_ang)
    py_ex = P_PALLET[1] - 0.42 * math.cos(pf_ang) - 0.16 * math.sin(pf_ang)
    save_part("Pallet_Entry_Stone", poly_to_solid(Point(px_en, py_en).buffer(0.14), Z_PALLET, 0.14), "ruby_jewel")
    save_part("Pallet_Exit_Stone", poly_to_solid(Point(px_ex, py_ex).buffer(0.14), Z_PALLET, 0.14), "ruby_jewel")

    # Center Wheel Bridge (0122 302 — PDF p.11 item 47) + seated pillar + screw 0012 354
    cb_poly = LineString([(0.0, 0.0), (-1.95, -0.95)]).buffer(0.85).difference(Point(0.0, 0.0).buffer(0.50))
    cb_poly = cb_poly.difference(Point(-1.95, -0.95).buffer(0.32))
    cb_solid = fuse_shapes(
        poly_to_solid(cb_poly, Z_CB_BOT, Z_CB_TOP - Z_CB_BOT),
        make_pillar(-1.95, -0.95, MP_TOP, Z_CB_BOT, r_out=0.65, r_hole=0.32),
    )
    save_part("Center_Wheel_Bridge_0122", cb_solid, "brushed_steel_alt")
    make_screw("Screw_0012_354_Center_Bridge", -1.95, -0.95, Z_CB_TOP - 0.02, 0.52, 0.80, 0.18, "polished_steel", Z_CB_TOP - 0.06, 40)

    # ==========================================================================
    # 5. BARREL & TRAIN WHEEL BRIDGE (0114 283) — WITH SEATED PILLARS TO MP_TOP!
    # Cut cleanly away from Balance wheel, Hairspring, and Pallet bridge!
    # ==========================================================================
    bridge_pts = [
        (-9.40, 2.10), (-8.80, 4.30), (-6.30, 6.20), (-2.80, 7.60),
        (1.60, 8.60), (2.85, 9.95), (5.00, 8.90), (5.80, 6.80), (4.90, 4.70),
        (1.40, 2.60), (-0.40, 0.40), (-0.80, -3.50), (-1.40, -6.20),
        (-3.20, -7.20), (-5.80, -5.80), (-7.80, -2.50), (-8.90, 0.20),
    ]
    br_poly = ShPolygon(bridge_pts).buffer(0.45, join_style=1).buffer(-0.14).intersection(CLIP_IN)
    br_poly = br_poly.difference(Point(P_BALANCE[0], P_BALANCE[1]).buffer(R_BAL_OUT + 0.55, resolution=48))
    br_poly = br_poly.difference(Point(P_PALLET[0], P_PALLET[1]).buffer(1.40, resolution=32))
    # Real punched holes
    BR_HOLES = [
        (P_BARREL[0], P_BARREL[1], 0.72),
        (P_CENTER[0], P_CENTER[1], 0.72),
        (P_THIRD[0], P_THIRD[1], 0.42),
        (P_FOURTH[0], P_FOURTH[1], 0.42),
        (-8.35, 2.35, 0.45),
        (-3.20, -4.95, 0.45),
        (2.85, 8.85, 0.45),
    ]
    for hx, hy, hr in BR_HOLES:
        br_poly = br_poly.difference(Point(hx, hy).buffer(hr, resolution=24))
    br_solid = fuse_shapes(
        poly_to_solid(br_poly, Z_BRIDGE_BOT, Z_BRIDGE_TOP - Z_BRIDGE_BOT),
        make_pillar(-8.35, 2.35, MP_TOP, Z_BRIDGE_BOT, r_out=0.88, r_hole=0.45),
        make_pillar(-3.20, -4.95, MP_TOP, Z_BRIDGE_BOT, r_out=0.88, r_hole=0.45),
        make_pillar(2.85, 8.85, MP_TOP, Z_BRIDGE_BOT, r_out=0.82, r_hole=0.45),
    )
    save_part("Barrel_And_Train_Bridge_0114", br_solid, "brushed_steel")
    make_jewel("Jewel_Train_Center", 0.00, 0.00, Z_BRIDGE_TOP - 0.14, 0.65, 0.20, 0.16, True)
    make_jewel("Jewel_Train_Third", P_THIRD[0], P_THIRD[1], Z_BRIDGE_TOP - 0.14, 0.50, 0.16, 0.16, True)

    # Lower plate for barrel and train wheel bridge (0436 166 — PDF p.10 item 40) + seated boss to MP_TOP
    lp_poly = LineString([(-5.2, 2.5), (-3.8, 0.8)]).buffer(0.95).difference(Point(-5.2, 2.5).buffer(0.32))
    lp_solid = fuse_shapes(
        poly_to_solid(lp_poly, Z_BRIDGE_BOT - 0.16, 0.14),
        make_pillar(-5.2, 2.5, MP_TOP, Z_BRIDGE_BOT - 0.16, r_out=0.60, r_hole=0.32),
    )
    save_part("Lower_Plate_Train_Bridge_0436", lp_solid, "brushed_steel_alt")
    make_screw("Screw_0012_354_Lower_Plate", -5.2, 2.5, Z_BRIDGE_BOT - 0.04, 0.48, 0.70, 0.14, "polished_steel", None, 20)

    # ==========================================================================
    # 6. RATCHET WHEEL (0285 051), SLIDING SPRING (0363 184) & ONE-PIECE CLICK (0381 004)
    # Note: NO top-mounted Crown_Wheel_0286 & NO separate Click_Spring_17/Screw_Click_Spring!
    # ==========================================================================
    save_part("Ratchet_Wheel_0285", poly_to_solid(gear_poly(P_BARREL[0], P_BARREL[1], R_RATCHET_P, 54, 0, hub_r=0.82), Z_RATCHET, Z_RATCHET_TOP - Z_RATCHET), "sunburst_steel")
    # Ratchet wheel screw (0012 919 — standard RIGHT-HAND thread on NH35A!)
    make_screw("Screw_0012_919_Ratchet", P_BARREL[0], P_BARREL[1], Z_RATCHET_SCR_SEAT, 1.05, 0.90, 0.24, "polished_steel", Z_RATCHET_SCR_SEAT - 0.02, 60, slot_top_z=Z_RATCHET_SCR_TOP)

    # One-piece Click (0381 004 — PDF p.10 item 44) placed cleanly OUTSIDE ratchet wheel outer radius!
    click_pts = [(-5.4, 9.6), (-4.0, 9.2), (-2.9, 10.6), (-4.4, 11.2)]
    save_part("Click_Pawl_0381", poly_to_solid(ShPolygon(click_pts).buffer(0.16), Z_RATCHET, 0.20), "polished_steel")

    # Ratchet sliding wheel spring (0363 184 — PDF p.10 item 36 & p.16)
    rss_pts = [(-6.8, 3.8), (-5.2, 4.4), (-4.4, 5.8)]
    save_part("Ratchet_Sliding_Spring_0363", poly_to_solid(LineString(rss_pts).buffer(0.18), Z_BRIDGE_TOP + 0.02, 0.12), "polished_steel")

    # ==========================================================================
    # 7. PALLET BRIDGE (0161 300) — WITH SEATED FEET TO MP_TOP & 2x 0012 354!
    # Positioned clear of Barrel_And_Train_Bridge and Balance_Wheel/Hairspring!
    # ==========================================================================
    pb_poly = LineString([(P_PALLET[0], P_PALLET[1]), (1.65, -2.35), (2.40, -3.70)]).buffer(0.62)
    pb_poly = pb_poly.difference(Point(P_PALLET[0], P_PALLET[1]).buffer(0.32))
    pb_poly = pb_poly.difference(Point(1.65, -2.35).buffer(0.35))
    pb_poly = pb_poly.difference(Point(2.40, -3.70).buffer(0.35))
    pb_solid = fuse_shapes(
        poly_to_solid(pb_poly, Z_PAL_BR_BOT, Z_PAL_BR_TOP - Z_PAL_BR_BOT),
        make_pillar(1.65, -2.35, MP_TOP, Z_PAL_BR_BOT, r_out=0.60, r_hole=0.35),
        make_pillar(2.40, -3.70, MP_TOP, Z_PAL_BR_BOT, r_out=0.60, r_hole=0.35),
    )
    save_part("Pallet_Bridge_0161", pb_solid, "brushed_steel_alt")

    # ==========================================================================
    # 8. BALANCE COMPLETE (0310 183) + BALANCE BRIDGE (0173 353) SEATED TO MP_TOP!
    # ==========================================================================
    bal_rim = Point(P_BALANCE[0], P_BALANCE[1]).buffer(R_BAL_OUT, resolution=64).difference(Point(P_BALANCE[0], P_BALANCE[1]).buffer(R_BAL_OUT - 0.56, resolution=56))
    bal_bar = LineString([(P_BALANCE[0] - (R_BAL_OUT - 0.25), P_BALANCE[1]), (P_BALANCE[0] + (R_BAL_OUT - 0.25), P_BALANCE[1])]).buffer(0.28)
    save_part("Balance_Wheel_0310", poly_to_solid(unary_union([bal_rim, bal_bar]), Z_BAL_BOT, 0.38), "warm_gold")

    hs_pts = [
        (P_BALANCE[0] + (0.60 + k / 200 * 2.25) * math.cos(k / 200 * 6.5 * math.tau),
         P_BALANCE[1] + (0.60 + k / 200 * 2.25) * math.sin(k / 200 * 6.5 * math.tau))
        for k in range(200)
    ]
    save_part("Hairspring_0310", poly_to_solid(LineString(hs_pts).buffer(0.052), Z_HS_BOT, 0.12), "polished_steel")

    bc_pts = [
        (P_BALANCE[0] + 0.7, P_BALANCE[1] + 1.4), (P_BALANCE[0] + 2.0, P_BALANCE[1] + 0.3),
        (P_BALANCE[0] + 1.9, P_BALANCE[1] - 2.4), (P_BALANCE[0] + 0.7, P_BALANCE[1] - 5.4),
        (P_BALANCE[0] - 0.7, P_BALANCE[1] - 7.5), (P_BALANCE[0] - 3.6, P_BALANCE[1] - 8.4),
        (P_BALANCE[0] - 4.4, P_BALANCE[1] - 7.0), (P_BALANCE[0] - 2.5, P_BALANCE[1] - 5.0),
        (P_BALANCE[0] - 1.5, P_BALANCE[1] - 2.2), (P_BALANCE[0] - 1.2, P_BALANCE[1] + 1.1),
    ]
    bc_poly = ShPolygon(bc_pts).buffer(0.36).intersection(CLIP_IN)
    bc_poly = bc_poly.difference(Point(P_BALANCE[0], P_BALANCE[1]).buffer(1.38, resolution=32))
    bc_poly = bc_poly.difference(Point(6.40, -6.50).buffer(0.45, resolution=22))
    bc_solid = fuse_shapes(
        poly_to_solid(bc_poly, Z_BAL_COCK, Z_BAL_COCK_TOP - Z_BAL_COCK),
        make_pillar(6.40, -6.50, MP_TOP, Z_BAL_COCK, r_out=0.88, r_hole=0.45),
    )
    save_part("Balance_Bridge_0173", bc_solid, "brushed_steel_cock")
    make_jewel("Jewel_Incabloc_Top", P_BALANCE[0], P_BALANCE[1], Z_BAL_COCK + 0.12, 0.85, 0.24, 0.26, True)
    save_part("Diashock_Lyre_Spring", poly_to_solid(
        Point(P_BALANCE[0], P_BALANCE[1]).buffer(1.22).difference(Point(P_BALANCE[0], P_BALANCE[1]).buffer(0.88)),
        Z_BAL_COCK_TOP, 0.10
    ), "polished_steel")

    # ==========================================================================
    # 9. AUTOMATIC TRAIN (0511 010, 0514 183, 0831 183, 0836 002) & BRIDGE (0191 183)
    # Strictly ABOVE Balance_Bridge (3.12) & Ratchet screw (3.14)!
    # ==========================================================================
    save_part("First_Reduction_Wheel_0511", poly_to_solid(gear_poly(P_RED1[0], P_RED1[1], 2.40, 42, 0, hub_r=0.66), Z_AUTO_WH_BOT, 0.20), "sunburst_steel")
    save_part("Second_Reduction_Wheel_0514", poly_to_solid(gear_poly(P_RED2[0], P_RED2[1], 2.10, 36, 0, hub_r=0.62), Z_AUTO_WH_BOT, 0.20), "sunburst_steel_dark")
    # Reduction wheel holder clip (0836 002 — PDF p.10 item 37)
    rwh_poly = Point(P_RED1[0], P_RED1[1]).buffer(0.55).difference(Point(P_RED1[0], P_RED1[1]).buffer(0.26))
    save_part("Reduction_Wheel_Holder_0836", poly_to_solid(rwh_poly, Z_AUTO_WH_BOT + 0.18, 0.06), "polished_steel")
    # Magic Lever V-pawl fork (0831 183 — PDF p.10 item 38)
    ml_pts = [
        (P_RED1[0] - 0.18, P_RED1[1]), (-1.2, 1.4), (P_BARREL[0] - 2.0, P_BARREL[1] - 1.5),
        (P_BARREL[0] - 1.5, P_BARREL[1] - 1.9), (-0.6, 1.1), (P_RED1[0] + 0.28, P_RED1[1]),
    ]
    save_part("Auto_Magic_Lever_0831", poly_to_solid(ShPolygon(ml_pts).buffer(0.11), Z_AUTO_WH_BOT + 0.02, 0.16), "polished_steel")

    auto_pts = [
        (0.40, 2.50), (2.40, 3.80), (4.60, 4.30), (6.40, 5.80),
        (6.00, 8.60), (3.80, 9.20), (1.90, 7.60), (1.40, 5.20),
        (-0.20, 3.80),
    ]
    auto_poly = ShPolygon(auto_pts).buffer(0.40).intersection(CLIP_IN)
    for hx, hy, hr in [(4.80, 7.80, 0.42), (4.40, 5.20, 0.42)]:
        auto_poly = auto_poly.difference(Point(hx, hy).buffer(hr, resolution=22))
    auto_solid = fuse_shapes(
        poly_to_solid(auto_poly, Z_AUTO_BR_BOT, Z_AUTO_BR_TOP - Z_AUTO_BR_BOT),
        make_pillar(4.80, 7.80, MP_TOP, Z_AUTO_BR_BOT, r_out=0.80, r_hole=0.42),
        make_pillar(4.40, 5.20, MP_TOP, Z_AUTO_BR_BOT, r_out=0.80, r_hole=0.42),
    )
    save_part("Automatic_Train_Bridge_0191", auto_solid, "brushed_steel_alt")

    # ==========================================================================
    # 10. OSCILLATING WEIGHT (0509 467 Japan / 0509 468 Malaysia)
    # Two curved kidney cutouts, crescent on -X side! Top EXACTLY +4.42 mm!
    # ==========================================================================
    rot_angles = [math.radians(a) for a in range(92, 269, 3)]
    r_outer = 12.60
    r_rim_in = 10.65
    r_hub = 3.25
    rot_body_pts = [(r_outer * math.cos(a), r_outer * math.sin(a)) for a in rot_angles]
    rot_body_pts += [(r_hub * math.cos(a), r_hub * math.sin(a)) for a in reversed(rot_angles)]
    rot_body = ShPolygon(rot_body_pts).buffer(0).union(Point(0, 0).buffer(3.30, resolution=48))
    rot_body = rot_body.difference(Point(0, 0).buffer(2.35, resolution=40))
    for sign_y in (1.0, -1.0):
        k_pts = []
        for t in range(13):
            ang = math.radians(180 + sign_y * (22 + t * 3.8))
            rr = 4.60 + math.sin(t / 12.0 * math.pi) * 0.55
            k_pts.append((rr * math.cos(ang), rr * math.sin(ang)))
        rot_body = rot_body.difference(LineString(k_pts).buffer(0.68, cap_style=1))
    rim_arc_pts = [(r_outer * math.cos(a), r_outer * math.sin(a)) for a in rot_angles] + \
                  [(r_rim_in * math.cos(a), r_rim_in * math.sin(a)) for a in reversed(rot_angles)]
    rim_poly = ShPolygon(rim_arc_pts).buffer(0)

    save_part("Oscillating_Weight_Body", poly_to_solid(rot_body.difference(rim_poly), Z_ROTOR_BOT + 0.04, 0.30), "brushed_steel_rotor", "dial_uv")
    save_part("Oscillating_Weight_Rim", poly_to_solid(rim_poly, Z_ROTOR_BOT - 0.04, 0.52), "sunburst_steel_dark", "dial_uv")
    hub_ring = Point(0, 0).buffer(2.55, resolution=40).difference(Point(0, 0).buffer(1.45, resolution=32))
    save_part("Rotor_Bearing_Hub", poly_to_solid(hub_ring, Z_ROTOR_BOT - 0.06, 0.52), "sunburst_steel", "radial")
    balls = unary_union([Point(1.98 * math.cos(i * math.tau / 7), 1.98 * math.sin(i * math.tau / 7)).buffer(0.30, resolution=14) for i in range(7)])
    save_part("Rotor_Bearing_Balls", poly_to_solid(balls, Z_ROTOR_BOT + 0.06, 0.24), "polished_steel")
    save_part("Rotor_Bearing_Race", poly_to_solid(Point(0, 0).buffer(1.48).difference(Point(0, 0).buffer(0.88)), Z_ROTOR_BOT - 0.02, 0.48), "dark_race")

    # Central rotor bearing retainer cap / screw (NOTE: tmi_nh3_tg.pdf lists rotor+bearing as unit 0509 467/468, no separate screw code)
    # NO floating counterbore ring! Slot top = MOV_TOP_Z (4.420 mm exact!)
    make_screw("Rotor_Center_Screw_0012", 0.00, 0.00, Z_ROTOR_TOP - 0.20, 0.92, 0.58, 0.22, "polished_steel", None, 45, slot_top_z=MOV_TOP_Z)

    # ==========================================================================
    # 11. OFFICIAL TMI MOVEMENT-SIDE SCREWS (PDF p.13 screw table!)
    # Note: screw head Ø & heights are engineered (NOT published in tmi_nh3_tg.pdf).
    # ==========================================================================
    # 0012 100 (x4 total: 1 Balance + 3 Barrel/Train bridge!)
    make_screw("Screw_0012_100_Balance", 6.40, -6.50, Z_BAL_COCK_TOP - 0.02, 0.78, 1.00, 0.24, "polished_steel", Z_BAL_COCK_TOP - 0.06, 125)
    make_screw("Screw_0012_100_Train_Left", -8.35, 2.35, Z_BRIDGE_TOP - 0.02, 0.80, 1.05, 0.24, "polished_steel", Z_BRIDGE_TOP - 0.06, 40)
    make_screw("Screw_0012_100_Train_Bot", -3.20, -4.95, Z_BRIDGE_TOP - 0.02, 0.80, 1.05, 0.24, "polished_steel", Z_BRIDGE_TOP - 0.06, 110)
    make_screw("Screw_0012_100_Train_Right", 2.85, 8.85, Z_BRIDGE_TOP - 0.02, 0.76, 1.00, 0.24, "polished_steel", Z_BRIDGE_TOP - 0.06, 155)

    # 0012 354: Pallet bridge (x2), Auto bridge (x2)
    make_screw("Screw_0012_354_Pallet_1", 1.65, -2.35, Z_PAL_BR_TOP - 0.02, 0.56, 0.85, 0.20, "polished_steel", Z_PAL_BR_TOP - 0.06, 25)
    make_screw("Screw_0012_354_Pallet_2", 2.40, -3.70, Z_PAL_BR_TOP - 0.02, 0.56, 0.85, 0.20, "polished_steel", Z_PAL_BR_TOP - 0.06, 105)
    make_screw("Screw_0012_354_Auto_Top", 4.80, 7.80, Z_AUTO_BR_TOP - 0.02, 0.74, 0.90, 0.22, "polished_steel", Z_AUTO_BR_TOP - 0.06, 70)
    make_screw("Screw_0012_354_Auto_Bot", 4.40, 5.20, Z_AUTO_BR_TOP - 0.02, 0.74, 0.90, 0.22, "polished_steel", Z_AUTO_BR_TOP - 0.06, 145)

    # ==========================================================================
    # 12. DIAL SIDE (Z < 0.00): Keyless (NO setting lever screw!), Motion Works,
    #     Date Works (0808 183 maintaining plate + 4x 0012 354), Dial & Hands
    # ==========================================================================
    # Keyless works (PDF p.11: Setting lever 0383 185, Yoke 0384 183, Yoke spring 0388 177, 2x 0012 168)
    sl_poly = LineString([(-8.50, -2.50), (-7.65, 0.00), (-4.90, 0.50)]).buffer(0.46)
    save_part("Keyless_Setting_Lever_6", poly_to_solid(sl_poly.difference(Point(-8.50, -2.50).buffer(0.24)), -0.24, 0.20), "polished_steel")
    yoke_poly = LineString([(-7.10, 2.25), (-9.00, 0.85), (-8.50, -0.15)]).buffer(0.40)
    save_part("Keyless_Yoke_7", poly_to_solid(yoke_poly.difference(Point(-7.10, 2.25).buffer(0.20)), -0.24, 0.18), "polished_steel")
    ysp_pts = [(-5.45, 3.25), (-6.70, 2.40), (-8.60, 1.50)]
    save_part("Keyless_Yoke_Spring_8", poly_to_solid(LineString(ysp_pts).buffer(0.12), -0.22, 0.14), "blued_steel")
    # 2x Yoke spring screw 0012 168 (PDF p.11 item 50 & p.13 table)
    make_screw("Keyless_Yoke_Spring_Screw_0012_168_1", -5.45, 3.25, -0.20, 0.42, 0.40, 0.12, "polished_steel", None, 35, dial_side=True)
    make_screw("Keyless_Yoke_Spring_Screw_0012_168_2", -6.70, 2.40, -0.20, 0.42, 0.40, 0.12, "polished_steel", None, 115, dial_side=True)

    # Dial motion works (Cannon pinion 0225 425, Minute wheel 0261 190, Hour wheel 0273 182, Dial washer 0491 333)
    save_part("Dial_Minute_Wheel", poly_to_solid(gear_poly(-2.55, -2.05, 2.10, 32, 0, 0.56), -0.44, 0.18), "warm_brass")
    save_part("Dial_Hour_Wheel", poly_to_solid(gear_poly(0.0, 0.0, 2.60, 32, 0, 0.82), -0.64, 0.18), "warm_brass")
    save_part("Dial_Washer_Shim", poly_to_solid(Point(0, 0).buffer(2.65).difference(Point(0, 0).buffer(1.22)), -0.86, 0.06), "warm_gold")
    save_part("Dial_Cannon_Pinion", poly_to_solid(Point(0, 0).buffer(1.00).difference(Point(0, 0).buffer(0.42)), -1.48, 1.40), "polished_steel")

    # Date works (0802 183 driving wheel, 0810 333 jumper, 0878 208 date ring, 0808 183 maintaining plate + 4x 0012 354)
    # Date driving wheel moved radially clear of Dial_Washer_Shim (center Y=5.45, R=2.25 => min_y=3.20 > 2.65!)
    save_part("Date_Driving_Wheel", poly_to_solid(gear_poly(0.0, 5.45, 2.25, 32, 0, 0.68), -0.74, 0.16), "warm_brass")
    j_poly = LineString([(2.4, 9.5), (0.8, 11.1), (-1.2, 9.6)]).buffer(0.38)
    save_part("Date_Jumper_Lever", poly_to_solid(j_poly, -0.74, 0.16), "polished_steel")
    save_part("Date_Jumper_Spring", poly_to_solid(LineString([(3.7, 9.3), (2.6, 10.2), (1.3, 10.5)]).buffer(0.11), -0.74, 0.12), "blued_steel")

    dr_p = Point(0, 0).buffer(12.90, resolution=96).difference(Point(0, 0).buffer(8.15, resolution=84))
    save_part("Date_Ring_1_31", poly_to_solid(dr_p, -0.74, 0.18), "date_ring", "dial_uv")

    # Date indicator maintaining plate (0808 183) seated cleanly between dial seat (-0.90) and date ring (-0.74)
    cov = Point(0, 0).buffer(9.20, resolution=72).difference(Point(0, 0).buffer(3.10, resolution=48))
    save_part("Date_Cover_Plate", poly_to_solid(cov, -0.88, 0.10), "brushed_steel")
    # 4x Date indicator maintaining plate screws (0012 354 — PDF p.6 & p.13)
    for idx, (sx, sy, deg) in enumerate([(5.25, 5.25, 30), (-5.25, -5.25, 120), (-5.25, 5.25, 65), (5.25, -5.25, 150)], 1):
        make_screw(f"Date_Cover_Screw_{idx}", sx, sy, -0.80, 0.44, 0.36, 0.10, "polished_steel", None, deg, dial_side=True)

    # Dial face (back face = DIAL_SEAT_Z = -0.90 mm!) with centered date aperture @ 3:00 dial (-X)
    date_win = ShBox(-11.75, -1.28, -9.20, 1.28)
    dial_p = Point(0, 0).buffer(13.55, resolution=96).difference(Point(0, 0).buffer(0.95, resolution=24)).difference(date_win)
    save_part("Watch_Dial_Face", poly_to_solid(dial_p, DIAL_SEAT_Z - 0.28, 0.28), "dial_face", "dial_uv")

    # Hands (external to 5.32 mm bare movement height!)
    def hand_poly(length, w_base, w_tip, ang_deg):
        a = math.radians(ang_deg)
        ca, sa = math.cos(a), math.sin(a)
        pts = [
            (-1.2 * ca + w_base * sa, -1.2 * sa - w_base * ca),
            (length * ca + w_tip * sa, length * sa - w_tip * ca),
            ((length + 0.6) * ca, (length + 0.6) * sa),
            (length * ca - w_tip * sa, length * sa + w_tip * ca),
            (-1.2 * ca - w_base * sa, -1.2 * sa + w_base * ca),
        ]
        return ShPolygon(pts).buffer(0).union(Point(0, 0).buffer(0.65))

    save_part("Hands_Hour", poly_to_solid(hand_poly(7.6, 0.56, 0.16, 150), -1.42, 0.10), "polished_steel")
    save_part("Hands_Minute", poly_to_solid(hand_poly(10.8, 0.44, 0.12, 32), -1.62, 0.10), "polished_steel")
    save_part("Hands_Seconds", poly_to_solid(hand_poly(11.6, 0.20, 0.06, -90), -1.80, 0.08), "warm_brass")

    with open(os.path.join(out_dir, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"WROTE {len(manifest)} REPRODUCIBLE TMI NH35A STL PARTS -> {out_dir}")


if __name__ == "__main__":
    main()

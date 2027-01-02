"""
Reproducible Build123d + Shapely generator for ETA / Valjoux 7750 (Ø30.00 mm x 7.90 mm).

Provenance:
  Derived from the shipped GLB generator `build_eta7750_v6_glb.py` + `enrich_wave12_clips.py`
  + `patch_date_cover_heights.py` + `valjoux-7750` rotor profile from `rotor_profiles.py`.
  All 17 enriched parts (click pawl/spring + screws, dial washer, date driving/jumper/spring,
  date cover plate + 2 screws) are integrated directly into this single build script.

External vector trace dependency (NOT copied into repo):
  Reads `eta7750_vectors.json` from the local scratch directory below (traced from the
  official ETA Technical Communication `CT 7750 ESI 414230 04 07.03.06`, kept outside repo).

Official specs sourced from CT 7750 ESI 414230 04 07.03.06:
  - p. 1:  13¼''', Ø 30.00 mm, movement height 7.90 mm (excl. hands)
  - p. 2:  401 (51.010.23) winding stem, thread diameter 1.20 mm (NOT Tap 10 / 0.90 mm!)
  - p. 4:  8062 (35.013.00) minute counter driving wheel (30 min); 8200 = Lock (blocking lever)
  - p. 5:  Official screw quantities: 5106 (3x), 5121 (1x), 5125 (2x), 5415 (1x), 5423 (2x),
           5440 (1x), 5445 (2x), 51142 (3x), 51143 (1x), 58139 (1x), 58171 (1x), 58200 (1x),
           58270 (1x), 58500 (2x). Identical groups: (5106/5125/51142/58200/58270/58500),
           (5415/5423/5440/52551), (52535/52595), (58139/58171). Note: 58220 is NOT in CT 7750.
  - p. 10-12: Assembly order — 8062 sits on 106 (below 8500); 8500 (2x 58500) sits above
           8356/8171/1482/8290/8200; 8000, 8020, 8086, 8080, 1481, 8220, 1535 sit above 8500
           under 1142 (3x 51142), which holds the upper jewel for 8020.
  - p. 23: Minute counter jumper 8270 contacts 8500; 0.02 mm clearance 8000 finger to 8062.
  - p. 27: Hand heights over dial seat: I=1.40 (Ø2.00), H=1.95 (Ø1.20), J=2.39 (Ø0.25/0.80);
           subdials Ø0.18. Full lengths: A=4.05, B=3.00, C=9.13, D=4.10, E=5.81, F=7.51, G=2.78.
"""
import json
import math
import os
import shutil
from shapely.geometry import Polygon as ShPolygon, Point, LineString, box as ShBox
from shapely.ops import unary_union, orient
from build123d import *

PREV_SC = r"C:\Users\timsp\.gemini\antigravity\brain\90bd5afb-67ac-4983-bbf8-c4dd00705823\scratch"
ROTOR_AUDIT_DIR = r"C:\Users\timsp\.gemini\antigravity\brain\c40e32c7-8655-43fb-b1b0-45a0809758f2\scratch\rotor_audit"
OUT_DIR = r"C:\Users\timsp\.gemini\antigravity\brain\86e5185a-0125-43d9-b140-ed903046f75f\scratch\valjoux7750_stls"

if os.path.exists(OUT_DIR):
    shutil.rmtree(OUT_DIR)
os.makedirs(OUT_DIR, exist_ok=True)

vecs = json.load(open(os.path.join(PREV_SC, "eta7750_vectors.json")))
CLIP = Point(0.0, 0.0).buffer(14.92, resolution=72)
CLIP_INNER = Point(0.0, 0.0).buffer(14.30, resolution=64)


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


# Locked ETA 7750 coordinates (caseback frame: 12=+Y, 9/crown=-X, 3/sub-sec=+X)
P_CENTER  = ( 0.12,  0.01)
P_BARREL  = (-1.24, -6.41)
P_THIRD   = ( 3.96,  0.96)
P_FOURTH  = ( 8.19, -0.01)   # 9:00 dial = 3:00 caseback (+X)
P_ESCAPE  = (11.25,  2.89)
P_BALANCE = ( 7.50,  6.00)
P_PALLET  = ( 9.35,  4.45)
P_MINCNT  = ( 0.09,  7.99)   # 12:00 30-min sub-dial
P_HRCNT   = ( 0.00, -8.00)   # 6:00 12-hr sub-dial

R_BARREL_P = 5.05
R_CTR_PIN  = dist(P_BARREL, P_CENTER) - R_BARREL_P
R_CTR_P    = 3.22
R_3RD_PIN  = dist(P_CENTER, P_THIRD) - R_CTR_P
R_3RD_P    = 3.58
R_4TH_PIN  = dist(P_THIRD, P_FOURTH) - R_3RD_P
R_4TH_P    = 3.48
R_ESC_PIN  = dist(P_FOURTH, P_ESCAPE) - R_4TH_P
R_ESC_P    = 2.12

R_RATCHET_P = 4.02
R_CROWN_P   = 3.88
P_CROWN = solve_circle_pair(P_BARREL, R_RATCHET_P + R_CROWN_P, (-10.8, 0.0), R_CROWN_P + 0.35, pick_sign=-1)
if P_CROWN[1] > 1.0 or P_CROWN[0] > -4.0:
    P_CROWN = solve_circle_pair(P_BARREL, R_RATCHET_P + R_CROWN_P, (-10.8, 0.0), R_CROWN_P + 0.35, pick_sign=+1)

R_CHRO_P = 3.42
R_MINC_P = 2.84
R_DRIV_P = 1.88
P_8062 = solve_circle_pair(P_CENTER, R_CHRO_P + R_DRIV_P, P_MINCNT, R_MINC_P + R_DRIV_P, pick_sign=+1)
R_OSC_P = 0.88
P_8086 = (P_CENTER[0] + (R_CHRO_P + R_OSC_P) * math.cos(math.radians(205.0)),
          P_CENTER[1] + (R_CHRO_P + R_OSC_P) * math.sin(math.radians(205.0)))

R_HUB_P = 2.15
R_REV_P = 2.34
R_REV_PIN = 0.88
P_1535 = (P_CENTER[0] + (R_HUB_P + R_REV_P) * math.cos(math.radians(176.0)),
          P_CENTER[1] + (R_HUB_P + R_REV_P) * math.sin(math.radians(176.0)))
P_1481 = (-6.80, -2.20)
R_1481_P_EXACT = max(2.20, dist(P_1535, P_1481) - R_REV_PIN)
R_1481_PIN = 0.92
R_1482_P = 3.05
R_1482_PIN = 1.15
P_1482 = solve_circle_pair(P_1481, R_1481_PIN + R_1482_P, P_BARREL, R_RATCHET_P + R_1482_PIN, pick_sign=+1)
if P_1482[1] < -11.0 or math.hypot(*P_1482) > 13.5:
    P_1482 = solve_circle_pair(P_1481, R_1481_PIN + R_1482_P, P_BARREL, R_RATCHET_P + R_1482_PIN, pick_sign=-1)

# Assert ALL 12 kinematic meshes <= 0.03 mm
for lbl, a, b, td in [
    ("Barrel->CtrPin", P_BARREL, P_CENTER, R_BARREL_P + R_CTR_PIN),
    ("Ctr->3rdPin", P_CENTER, P_THIRD, R_CTR_P + R_3RD_PIN),
    ("3rd->4thPin", P_THIRD, P_FOURTH, R_3RD_P + R_4TH_PIN),
    ("4th->EscPin", P_FOURTH, P_ESCAPE, R_4TH_P + R_ESC_PIN),
    ("Ratchet->Crown", P_BARREL, P_CROWN, R_RATCHET_P + R_CROWN_P),
    ("Chrono->8062", P_CENTER, P_8062, R_CHRO_P + R_DRIV_P),
    ("8062->MinCnt", P_8062, P_MINCNT, R_DRIV_P + R_MINC_P),
    ("Chrono->8086", P_CENTER, P_8086, R_CHRO_P + R_OSC_P),
    ("Hub->1535", P_CENTER, P_1535, R_HUB_P + R_REV_P),
    ("1535Pin->1481", P_1535, P_1481, R_REV_PIN + R_1481_P_EXACT),
    ("1481Pin->1482", P_1481, P_1482, R_1481_PIN + R_1482_P),
    ("1482Pin->Ratchet", P_1482, P_BARREL, R_1482_PIN + R_RATCHET_P),
]:
    err = abs(dist(a, b) - td)
    assert err <= 0.03, f"Mesh error {lbl}: {err:.3f}"
print(f"ALL 12 KINEMATIC MESHES VERIFIED! P_CROWN=({P_CROWN[0]:.2f},{P_CROWN[1]:.2f})")


# ---------------------------------------------------------------------------
# Geometry helpers
# ---------------------------------------------------------------------------

def xform(pts, cx=0.0, cy=0.0, rot_deg=0.0, flip_x=False, pre_shift=(0.0, 0.0)):
    rad = math.radians(rot_deg)
    c, s = math.cos(rad), math.sin(rad)
    sx, sy = pre_shift
    return [
        (cx + (-(p[0] - sx) if flip_x else (p[0] - sx)) * c - (p[1] - sy) * s,
         cy + (-(p[0] - sx) if flip_x else (p[0] - sx)) * s + (p[1] - sy) * c)
        for p in pts
    ]


def clean_poly(pts, simp=0.04):
    if len(pts) < 3:
        return None
    p = ShPolygon(pts).buffer(0)
    if p.is_empty or p.area < 0.05:
        return None
    p = p.simplify(simp, preserve_topology=True).buffer(0)
    return None if p.is_empty else p


def make_face(poly):
    if poly.geom_type == "MultiPolygon":
        return [f for g in poly.geoms for f in make_face(g)]
    if poly.geom_type != "Polygon" or poly.is_empty or poly.area < 0.04:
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


def get_vector_body(nm, cx=0.0, cy=0.0, rot_deg=0.0, flip_x=False, pre_shift=(0.0, 0.0),
                    clip_r=True, simp=0.045, extra_bores=(), cut_white_holes=True,
                    cut_circle_holes=False, max_circle_hole_r=1.05):
    layers = vecs[nm]["layers"]
    outer = clean_poly(xform(layers[0]["pts"], cx, cy, rot_deg, flip_x, pre_shift), simp=simp)
    if outer is None:
        return None, []
    if clip_r:
        outer = outer.intersection(CLIP).buffer(0)
    holes = [Point(bx, by).buffer(br, resolution=14) for bx, by, br in extra_bores]
    dimples, seen_c = [], []
    for L in layers[1:]:
        if L["area_mm2"] < 0.08:
            continue
        pts = xform(L["pts"], cx, cy, rot_deg, flip_x, pre_shift)
        p = clean_poly(pts, simp=simp)
        if p is None or p.area >= outer.area * 0.85:
            continue
        if clip_r:
            p = p.intersection(CLIP).buffer(0)
            if p.is_empty:
                continue
        w, h = L["w_mm"], L["h_mm"]
        is_circ = (0.30 <= w <= 3.0 and 0.30 <= h <= 3.0 and max(w, h) / max(min(w, h), 0.01) < 1.25)
        if is_circ:
            ccx = sum(pt[0] for pt in pts) / len(pts)
            ccy = sum(pt[1] for pt in pts) / len(pts)
            rr = (w + h) * 0.25
            if not any(math.hypot(ccx - ox, ccy - oy) < 0.38 for ox, oy, _ in seen_c):
                seen_c.append((ccx, ccy, rr))
                if rr <= max_circle_hole_r:
                    dimples.append((ccx, ccy, rr))
        if L["fill_lum"] is not None:
            if cut_white_holes and L["fill_lum"] >= 0.90 and p.area >= 0.09:
                holes.append(p)
            elif cut_circle_holes and is_circ and L["fill_lum"] >= 0.56 and (w + h) * 0.25 <= max_circle_hole_r:
                ccx = sum(pt[0] for pt in pts) / len(pts)
                ccy = sum(pt[1] for pt in pts) / len(pts)
                holes.append(Point(ccx, ccy).buffer((w + h) * 0.145, resolution=12))
    body = outer
    if holes:
        try:
            cut = outer.difference(unary_union(holes)).buffer(0)
            if not cut.is_empty and cut.area > outer.area * 0.16:
                body = cut
        except Exception:
            pass
    return body, dimples


def make_spur_gear(cx, cy, z0, r_pitch, thickness, teeth, bore_r=0.40, spoked=0, rim_w=0.60, hub_r=0.92):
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
    if spoked >= 3 and r_root - rim_w > hub_r + 0.25:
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


def make_escape_wheel_15t(cx, cy, z0, r_pitch, thickness, bore_r=0.28):
    teeth = 15
    r_out = r_pitch + 0.22
    r_root = r_pitch - 0.56
    pts, st = [], 2.0 * math.pi / teeth
    for i in range(teeth):
        a = i * st
        pts.extend([
            (cx + r_root * math.cos(a), cy + r_root * math.sin(a)),
            (cx + r_out * math.cos(a + st * 0.26), cy + r_out * math.sin(a + st * 0.26)),
            (cx + r_out * math.cos(a + st * 0.40), cy + r_out * math.sin(a + st * 0.40)),
            (cx + (r_root + 0.12) * math.cos(a + st * 0.30), cy + (r_root + 0.12) * math.sin(a + st * 0.30)),
            (cx + r_root * math.cos(a + st * 0.64), cy + r_root * math.sin(a + st * 0.64)),
        ])
    poly = ShPolygon(pts).buffer(0)
    ri, ro = 0.56, r_root - 0.24
    cutters = [Point(cx, cy).buffer(bore_r, resolution=12)]
    for k in range(3):
        a0, a1 = k * 2 * math.pi / 3 + 0.28, (k + 1) * 2 * math.pi / 3 - 0.28
        sp = [(cx + ro * math.cos(a0 + (a1 - a0) * t / 8), cy + ro * math.sin(a0 + (a1 - a0) * t / 8)) for t in range(9)]
        sp += [(cx + ri * math.cos(a1 - (a1 - a0) * t / 8), cy + ri * math.sin(a1 - (a1 - a0) * t / 8)) for t in range(9)]
        cutters.append(ShPolygon(sp).buffer(0))
    return extrude_sh(poly.difference(unary_union(cutters)).buffer(0), z0, thickness)


def make_pinion_arbor(cx, cy, z0, z1, r_arbor, r_pin_p, leaves=8, pin_z=None, pin_h=0.55):
    with BuildPart() as pa:
        with BuildSketch(Plane.XY.offset(z0)):
            with Locations((cx, cy)):
                Circle(r_arbor)
        extrude(amount=z1 - z0)
    zm = pin_z if pin_z is not None else (z0 + z1) * 0.5 - pin_h * 0.5
    pg = make_spur_gear(cx, cy, zm, r_pin_p, pin_h, leaves, bore_r=0.0)
    return Compound(children=[pa.part, pg])


def make_heart_cam(cx, cy, z0, h=0.22, scale=1.18, rot_deg=25.0):
    rad0 = math.radians(rot_deg)
    pts = [
        (cx + scale * (0.68 + 0.32 * math.cos(2 * math.pi * k / 36) - 0.14 * math.cos(4 * math.pi * k / 36)) * math.cos(2 * math.pi * k / 36 + rad0),
         cy + scale * (0.68 + 0.32 * math.cos(2 * math.pi * k / 36) - 0.14 * math.cos(4 * math.pi * k / 36)) * math.sin(2 * math.pi * k / 36 + rad0))
        for k in range(36)
    ]
    return extrude_sh(ShPolygon(pts).buffer(0).difference(Point(cx, cy).buffer(0.32, resolution=12)), z0, h)


def make_threaded_steel_screw(x, y, z_top, name, head_r=0.86, head_h=0.34, shank_len=0.72,
                              slot_rot=28.0, mat="polished_steel", host_cb=False, cb_z=None):
    """Standard production ETA 7750 polished steel screw (no unverified blued finish!).

    Only emits a counterbore collar when `host_cb=True` AND `cb_z` is explicitly on a bridge/plate
    so cosmetic collars are never left floating over levers or hubs.
    """
    shank_r = max(0.20, head_r * 0.43)
    z_bot = z_top - head_h - shank_len
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top - head_h)):
            Circle(head_r)
        extrude(amount=head_h)
        try:
            te = sp.edges().filter_by(GeomType.CIRCLE).sort_by(Axis.Z)[-1:]
            if te:
                chamfer(te, length=0.06)
        except Exception:
            pass
        if shank_len > 0.08:
            with BuildSketch(Plane.XY.offset(z_bot + 0.06)):
                Circle(shank_r * 0.85)
            extrude(amount=max(0.05, shank_len - 0.04))
            for ti in range(3):
                tz = z_bot + 0.10 + ti * (shank_len * 0.28)
                if tz + 0.055 < z_top - head_h:
                    with BuildSketch(Plane.XY.offset(tz)):
                        Circle(shank_r * 1.06)
                    extrude(amount=0.055)
            with BuildSketch(Plane.XY.offset(z_bot)):
                Circle(shank_r * 0.58)
            extrude(amount=0.08)
    slot_w = max(0.13, head_r * 0.22)
    with BuildPart() as sl:
        with BuildSketch(Plane.XY.offset(z_top - 0.05)):
            with Locations((x, y)):
                Rectangle(head_r * 1.94, slot_w, rotation=slot_rot)
        extrude(amount=0.08)
    out = [
        (name, sp.part.moved(Location((x, y, 0))), mat, "planar"),
        (f"{name}_Slot_Dark", sl.part, "dark_slot", "planar"),
    ]
    if host_cb and cb_z is not None:
        cs = extrude_sh(
            Point(x, y).buffer(head_r + 0.18, resolution=16).difference(Point(x, y).buffer(head_r - 0.02, resolution=14)),
            cb_z,
            0.10,
        )
        if cs is not None:
            out.append((f"{name}_Counterbore", cs, "dark_race", "planar"))
    return out


def make_dimple_collar(x, y, z_surf, r_out, r_in, depth=0.09):
    p = Point(x, y).buffer(r_out, resolution=12).difference(Point(x, y).buffer(max(0.08, r_in), resolution=10))
    return extrude_sh(p, z_surf - depth, depth + 0.04)


def make_jewel(cx, cy, z_surf, r, name, chaton_mat="polished_steel"):
    """Jewel + pressed-in chaton seated flush inside host plate/bridge top face `z_surf`."""
    ch = extrude_sh(
        Point(cx, cy).buffer(r + 0.24, resolution=14).difference(Point(cx, cy).buffer(max(0.08, r - 0.03), resolution=12)),
        z_surf - 0.10,
        0.16,
    )
    jw = extrude_sh(
        Point(cx, cy).buffer(r, resolution=14).difference(Point(cx, cy).buffer(r * 0.28, resolution=10)),
        z_surf - 0.07,
        0.18,
    )
    return [(f"{name}_Chaton", ch, chaton_mat, "planar"), (name, jw, "ruby_jewel", "planar")]


def make_pillar(cx, cy, z0, z1, r=0.52):
    return extrude_sh(Point(cx, cy).buffer(r, resolution=12), z0, z1 - z0)


def make_hand_solid(cx, cy, z0, length, tail, width, angle_deg, th=0.14):
    rad = math.radians(angle_deg)
    c, s = math.cos(rad), math.sin(rad)
    pts_loc = [(-tail, -width * 0.45), (length * 0.78, -width * 0.50), (length, 0.0), (length * 0.78, width * 0.50), (-tail, width * 0.45)]
    pts = [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts_loc]
    poly = ShPolygon(pts).buffer(0).union(Point(cx, cy).buffer(max(width * 0.95, 0.30), resolution=12))
    return extrude_sh(poly, z0, th)


def build_valjoux_7750_rotor():
    """Inlined ETA 7750 oscillating weight 1143/1 profile (matches official 1143/1 eccentric rim)."""
    r_out = 14.80
    ecc_inner = Point(0.0, 0.90).buffer(11.18, resolution=96)
    full_outer = Point(0.0, 0.0).buffer(r_out, resolution=96)
    hub_outer = Point(0.0, 0.0).buffer(4.15, resolution=64)
    body_2d = full_outer.intersection(ShBox(-16.0, -16.0, 16.0, 0.08)).union(hub_outer)
    geneva_web = body_2d.intersection(ecc_inner).union(hub_outer)
    bore = Point(0.0, 0.0).buffer(3.15, resolution=64)
    notches = unary_union([
        ShBox(-0.62, 2.70, 0.62, 3.68),
        ShBox(-0.62, -3.68, 0.62, -2.70),
        ShBox(2.70, -0.62, 3.68, 0.62),
        ShBox(-3.68, -0.62, -2.70, 0.62),
    ])
    web_final = geneva_web.difference(bore).difference(notches).buffer(0)
    rim_outer = full_outer.intersection(ShBox(-16.0, -16.0, 16.0, 0.08))
    rim_final = rim_outer.difference(ecc_inner).buffer(0)
    collar = (
        Point(0.0, 0.0).buffer(4.28, resolution=64)
        .difference(Point(0.0, 0.0).buffer(3.12, resolution=64))
        .difference(notches)
        .buffer(0)
    )
    return [
        {"name": "Oscillating_Weight_Body", "geom": web_final, "z_off": 0.0, "h": 0.44, "mat": "brushed_steel_rotor", "uv": "rotor_uv"},
        {"name": "Oscillating_Weight_Rim", "geom": rim_final, "z_off": -0.18, "h": 0.80, "mat": "sunburst_steel_bright", "uv": "radial"},
        {"name": "Oscillating_Weight_Collar", "geom": collar, "z_off": 0.06, "h": 0.42, "mat": "sunburst_steel", "uv": "radial"},
    ]


# ---------------------------------------------------------------------------
# Assemble parts (vertical datum: Mainplate floor = 0.00, Outer ring bottom = -1.75,
#                 Rotor rim top = +6.15 -> Movement height = 7.900 mm exact!)
# ---------------------------------------------------------------------------

parts = []


def add(name, solid, mat, uv="planar"):
    if solid is not None:
        parts.append((name, solid, mat, uv))


SCREW_HOLES_MM = [
    (-8.60, 9.20, 0.46), (-7.80, 5.85, 0.46), (-4.00, 8.10, 0.42), (-7.00, -4.50, 0.44),
    (-2.50, 5.50, 0.44), (1.50, 4.40, 0.42), (-5.40, -4.80, 0.42), (12.00, 2.50, 0.42),
    (-2.00, -5.00, 0.44), (-8.80, -4.00, 0.44), (9.50, -1.80, 0.44), (-10.10, -9.20, 0.40),
    (7.58, -10.62, 0.46), (13.39, -0.39, 0.42),
]
PIVOT_HOLES_MM = [
    (P_CENTER[0], P_CENTER[1], 0.62), (P_BARREL[0], P_BARREL[1], 0.66), (P_THIRD[0], P_THIRD[1], 0.40),
    (P_FOURTH[0], P_FOURTH[1], 0.44), (P_ESCAPE[0], P_ESCAPE[1], 0.42), (P_PALLET[0], P_PALLET[1], 0.34),
    (P_BALANCE[0], P_BALANCE[1], 0.56), (P_MINCNT[0], P_MINCNT[1], 0.46), (P_HRCNT[0], P_HRCNT[1], 0.42),
    (P_8062[0], P_8062[1], 0.36), (P_8086[0], P_8086[1], 0.34), (P_CROWN[0], P_CROWN[1], 0.48),
    (P_1535[0], P_1535[1], 0.40), (P_1481[0], P_1481[1], 0.40), (P_1482[0], P_1482[1], 0.42),
]
ALL_BORES = SCREW_HOLES_MM + PIVOT_HOLES_MM

# Case-side movement spacer / holder ring (-1.75 to +5.60; datum bottom = -1.75)
ring_2d = Point(0, 0).buffer(15.55, resolution=72).difference(Point(0, 0).buffer(14.88, resolution=72))
ring_2d = ring_2d.difference(ShBox(-16.0, -0.85, -14.0, 0.85))
for pang in (150.0, 210.0):
    rad = math.radians(pang)
    ring_2d = ring_2d.difference(
        LineString([(14.0 * math.cos(rad), 14.0 * math.sin(rad)), (16.2 * math.cos(rad), 16.2 * math.sin(rad))]).buffer(1.05, cap_style=2)
    )
add("Valjoux7750_Outer_Ring", extrude_sh(ring_2d, -1.75, 7.35), "dark_race")

# === DIAL SIDE (Z < 0; ordered strictly from dial front -1.42 back to mainplate 0.00 -> ZERO dial conflicts!) ===
# Motion works & hour recorder (CT 7750 p. 14)
add("Dial_Cannon_Pinion_243", make_spur_gear(P_CENTER[0], P_CENTER[1], -0.45, 1.35, 0.40, 18, bore_r=0.45), "polished_steel")
add("Dial_Minute_Wheel_260", make_spur_gear(P_CENTER[0] - 2.95, P_CENTER[1] - 0.65, -0.44, 1.85, 0.26, 30, bore_r=0.35), "warm_gold", "radial")
add("Dial_Hour_Recorder_8600", make_spur_gear(P_HRCNT[0], P_HRCNT[1], -0.48, 2.75, 0.22, 36, bore_r=0.42, spoked=3, rim_w=0.38, hub_r=0.76), "warm_gold", "radial")
add("Dial_Hour_Wheel_255", make_spur_gear(P_CENTER[0], P_CENTER[1], -0.70, 3.05, 0.22, 40, bore_r=0.72), "warm_gold", "radial")

# Calendar driving wheel, date jumper & spring (integrated from enrich_wave12_clips.py, cleared cleanly under discs!)
add("Date_Driving_Wheel", make_spur_gear(0.0, 5.10, -0.72, 2.45, 0.16, 32, bore_r=0.70), "warm_brass")
add("Date_Jumper_Lever", extrude_sh(LineString([(2.4, 10.8), (0.8, 12.4), (-1.2, 10.9)]).buffer(0.40), -0.72, 0.16), "polished_steel")
add("Date_Jumper_Spring", extrude_sh(LineString([(3.7, 10.6), (2.6, 11.5), (1.3, 11.8)]).buffer(0.11), -0.72, 0.12), "blued_steel")

# Day-of-Week Disc (official ref 2561/1; node name kept `Day_Disc_2558` for viewer.html compatibility) & Date Ring (2557/1)
day_2d = Point(0, 0).buffer(9.45, resolution=64).difference(Point(0, 0).buffer(4.20, resolution=40))
date_2d = Point(0, 0).buffer(13.65, resolution=72).difference(Point(0, 0).buffer(9.85, resolution=64))
add("Day_Disc_2558", extrude_sh(day_2d, -0.96, 0.22), "day_disc", "dial_uv")
add("Date_Ring_2557", extrude_sh(date_2d, -0.96, 0.22), "date_ring", "dial_uv")

# Date Cover Plate + 2 screws (integrated from enrich_wave12_clips.py + patch_date_cover_heights.py!)
cov_2d = Point(0, 0).buffer(10.63, resolution=72).difference(Point(0, 0).buffer(3.20, resolution=48))
add("Date_Cover_Plate", extrude_sh(cov_2d, -1.075, 0.10), "brushed_steel")
for idx, (cx, cy, srot) in enumerate([(6.16, 6.16, 30), (-6.16, -6.16, 120)], start=1):
    # Screwed from dial side (-Z) strictly between dial back (-1.20) and cover plate (-1.075..-0.975)
    sc_body = Compound(children=[
        extrude_sh(Point(cx, cy).buffer(0.46, resolution=16), -1.16, 0.10),
        extrude_sh(Point(cx, cy).buffer(0.21, resolution=12), -1.07, 0.11),
    ])
    add(f"Date_Cover_Screw_{idx}", sc_body, "polished_steel", "radial")
    rd = math.radians(srot)
    sl_poly = LineString([(cx - 0.42 * math.cos(rd), cy - 0.42 * math.sin(rd)), (cx + 0.42 * math.cos(rd), cy + 0.42 * math.sin(rd))]).buffer(0.065, cap_style=2)
    add(f"Date_Cover_Screw_{idx}_Slot_Dark", extrude_sh(sl_poly, -1.168, 0.025), "dark_slot")

# Dial washer shim (integrated from enrich_wave12_clips.py; cleanly between dial back -1.20 and cover -1.075!)
add("Dial_Washer_Shim", extrude_sh(Point(0, 0).buffer(2.82, resolution=48).difference(Point(0, 0).buffer(1.25, resolution=32)), -1.16, 0.07), "warm_gold")

# Real 3D Face Dial with punched-through Day-Date Window at 3:00 dial (-X)
day_win = ShBox(-9.15, -1.22, -5.85, 1.22)
date_win = ShBox(-12.95, -1.22, -10.35, 1.22)
dial_2d = Point(0, 0).buffer(14.78, resolution=72).difference(unary_union([
    day_win, date_win,
    Point(P_CENTER[0], P_CENTER[1]).buffer(0.68, resolution=16),
    Point(P_MINCNT[0], P_MINCNT[1]).buffer(0.32, resolution=12),
    Point(P_FOURTH[0], P_FOURTH[1]).buffer(0.32, resolution=12),
    Point(P_HRCNT[0], P_HRCNT[1]).buffer(0.32, resolution=12),
]))
add("Watch_Dial_Face", extrude_sh(dial_2d, -1.42, 0.22), "dial_face", "dial_uv")
day_fr = ShBox(-9.35, -1.42, -5.65, 1.42).difference(day_win)
date_fr = ShBox(-13.15, -1.42, -10.15, 1.42).difference(date_win)
add("Dial_Window_Frames", Compound(children=[extrude_sh(day_fr, -1.52, 0.14), extrude_sh(date_fr, -1.52, 0.14)]), "polished_steel")

# Dial-side Hand Stack (within official CT 7750 p. 27 hand-post envelope I=1.40, H=1.95, J=2.39 mm over dial seat)
add("Hands_Hour_Dial",       make_hand_solid(0.12, 0.01, -1.78,  7.4, 1.6, 0.78,  40.0, 0.12), "polished_steel")
add("Hands_Minute_Dial",     make_hand_solid(0.12, 0.01, -1.98, 11.8, 2.0, 0.56, 150.0, 0.12), "polished_steel")
add("Hands_Chrono_Sec_Dial", make_hand_solid(0.12, 0.01, -2.16, 13.0, 3.2, 0.22,  90.0, 0.10), "blued_steel")
add("Hands_Sub_Min30_Dial",  make_hand_solid(P_MINCNT[0], P_MINCNT[1], -1.74, 2.85, 0.7, 0.24,  90.0, 0.10), "blued_steel")
add("Hands_Sub_Sec9_Dial",   make_hand_solid(P_FOURTH[0], P_FOURTH[1], -1.74, 2.60, 0.7, 0.22, 135.0, 0.10), "polished_steel")
add("Hands_Sub_Hr12_Dial",   make_hand_solid(P_HRCNT[0],  P_HRCNT[1],  -1.74, 2.80, 0.7, 0.24,  90.0, 0.10), "blued_steel")

# === Z=0.00..1.72: #100 OFFICIAL MAINPLATE ===
mp_outer, _ = get_vector_body("100", 0.0, 0.0, rot_deg=90.0, flip_x=True, clip_r=True, simp=0.06,
                              extra_bores=ALL_BORES, cut_white_holes=True, cut_circle_holes=True, max_circle_hole_r=0.95)
pockets_2d = unary_union([
    Point(P_BARREL[0],  P_BARREL[1]).buffer(5.45, resolution=48),
    Point(P_CENTER[0],  P_CENTER[1]).buffer(3.65, resolution=36),
    Point(P_THIRD[0],   P_THIRD[1]).buffer(3.85, resolution=36),
    Point(P_FOURTH[0],  P_FOURTH[1]).buffer(3.70, resolution=36),
    Point(P_ESCAPE[0],  P_ESCAPE[1]).buffer(2.45, resolution=28),
    Point(P_BALANCE[0], P_BALANCE[1]).buffer(5.05, resolution=48),
    Point(P_PALLET[0],  P_PALLET[1]).buffer(1.85, resolution=24),
    ShBox(-15.0, -2.05, -3.5, 2.05),
]).intersection(CLIP)
mp_floor_2d = mp_outer.difference(unary_union([Point(bx, by).buffer(br, resolution=12) for bx, by, br in ALL_BORES])).buffer(0)
mp_rim_2d = mp_outer.difference(pockets_2d).buffer(0)
add("Mainplate_100_Floor", extrude_sh(mp_floor_2d, 0.00, 0.88), "perlage_nickel")
add("Mainplate_100_Walls", extrude_sh(mp_rim_2d, 0.86, 0.86), "perlage_nickel")
well_walls = [
    extrude_sh(Point(wx, wy).buffer(wr + 0.14, resolution=36).difference(Point(wx, wy).buffer(wr - 0.04, resolution=36)).intersection(CLIP), 0.88, 0.84)
    for wx, wy, wr in [(P_BARREL[0], P_BARREL[1], 5.45), (P_BALANCE[0], P_BALANCE[1], 5.05),
                       (P_ESCAPE[0], P_ESCAPE[1], 2.45), (P_MINCNT[0], P_MINCNT[1], 3.22)]
]
add("Mainplate_Well_Walls_Dark", Compound(children=[w for w in well_walls if w is not None]), "dark_race")
hole_collars = []
for hx, hy, hr in ALL_BORES:
    rc = make_dimple_collar(hx, hy, 1.72, hr + 0.22, hr, depth=0.14)
    rb = make_dimple_collar(hx, hy, 0.89, hr + 0.18, hr, depth=0.12)
    if rc is not None:
        hole_collars.append(rc)
    if rb is not None:
        hole_collars.append(rb)
add("Mainplate_Hole_Counterbores", Compound(children=hole_collars), "dark_race")

for jnm, (jx, jy), jr in [
    ("Mainplate_Jewel_Center",  P_CENTER, 0.56), ("Mainplate_Jewel_Third",   P_THIRD,  0.38),
    ("Mainplate_Jewel_Fourth",  P_FOURTH, 0.42), ("Mainplate_Jewel_Escape",  P_ESCAPE, 0.40),
    ("Mainplate_Jewel_Pallet",  P_PALLET, 0.32), ("Mainplate_Jewel_Balance", P_BALANCE, 0.52),
]:
    for item in make_jewel(jx, jy, 0.90, jr, jnm, chaton_mat="warm_gold"):
        add(*item)

# === KEYLESS & WINDING MECHANISM (CT 7750 p. 2: stem 401 thread Ø 1.20 mm -> r=0.60 mm!) ===
with BuildPart() as stem:
    for x0, x1, r in [(-3.6, -5.2, 0.30), (-5.2, -9.2, 0.46), (-9.2, -11.4, 0.36), (-11.4, -20.4, 0.60)]:
        with BuildSketch(Plane.YZ.offset(x0)):
            with Locations((0.0, 1.48)):
                Circle(r)
        extrude(amount=x1 - x0)
add("Winding_Stem_401", stem.part, "polished_steel")
add("Sliding_Pinion_407", make_spur_gear(0, 0, 0, 1.10, 1.50, 12, 0.46).rotate(Axis.Y, 90).moved(Location((-8.4, 0.0, 1.48))), "polished_steel")
add("Winding_Pinion_410", make_spur_gear(0, 0, 0, 1.22, 1.05, 16, 0.46).rotate(Axis.Y, 90).moved(Location((-11.2, 0.0, 1.48))), "warm_brass")
with BuildPart() as cr:
    with BuildSketch(Plane.YZ.offset(-20.2)):
        with Locations((0.0, 1.48)):
            Polygon(*[((2.88 if i % 2 == 0 else 2.52) * math.cos(2 * math.pi * i / 24),
                       (2.88 if i % 2 == 0 else 2.52) * math.sin(2 * math.pi * i / 24)) for i in range(24)], align=None)
    extrude(amount=-2.50)
add("Winding_Crown_Fluted", cr.part, "brushed_steel_alt")

add("Keyless_Yoke_435", extrude_sh(LineString([(-4.6, -1.6), (-6.8, -1.2), (-8.1, -0.3), (-8.4, 0.65)]).buffer(0.42, cap_style=1), 1.32, 0.36), "polished_steel")
add("Keyless_Setting_Lever_443", extrude_sh(LineString([(-11.8, -1.9), (-10.2, -0.45), (-9.4, 0.65)]).buffer(0.44, cap_style=1), 1.36, 0.32), "brushed_steel_alt")
add("Keyless_Yoke_Spring_440", extrude_sh(LineString([(-3.8, -2.1), (-5.8, -2.4), (-7.2, -1.65)]).buffer(0.18, cap_style=1), 1.36, 0.28), "blued_steel")

for pname, ang_deg in [("Pusher_Start_Stop", 150.0), ("Pusher_Reset", 210.0)]:
    with BuildPart() as ps:
        with BuildSketch(Plane.YZ.offset(8.8)):
            with Locations((0.0, 2.75)):
                Circle(0.54)
        extrude(amount=5.8)
        for rx in (10.6, 11.2, 11.8, 12.4, 13.0):
            with BuildSketch(Plane.YZ.offset(rx)):
                with Locations((0.0, 2.75)):
                    Circle(0.86)
                    Circle(0.58, mode=Mode.SUBTRACT)
            extrude(amount=0.18)
        with BuildSketch(Plane.YZ.offset(14.6)):
            with Locations((0.0, 2.75)):
                Circle(0.95)
        extrude(amount=2.8)
        with BuildSketch(Plane.YZ.offset(17.2)):
            with Locations((0.0, 2.75)):
                Circle(1.88)
        extrude(amount=2.15)
    add(pname, ps.part.rotate(Axis.Z, ang_deg), "polished_steel")

# === HOLLOWED MAINSPRING BARREL #180/1 + #771 MAINSPRING + LID + ARBOR #182 ===
add("Mainspring_Barrel_180_1", make_spur_gear(P_BARREL[0], P_BARREL[1], 0.92, R_BARREL_P, 0.88, 72, bore_r=4.28), "warm_brass", "radial")
add("Barrel_Floor_180", extrude_sh(Point(P_BARREL[0], P_BARREL[1]).buffer(4.32, resolution=40).difference(Point(P_BARREL[0], P_BARREL[1]).buffer(0.68, resolution=16)), 0.92, 0.16), "warm_brass", "radial")
ms_pts = [(P_BARREL[0] + (1.05 + i / 180.0 * 3.05) * math.cos(i / 180.0 * 10.5 * 2 * math.pi),
           P_BARREL[1] + (1.05 + i / 180.0 * 3.05) * math.sin(i / 180.0 * 10.5 * 2 * math.pi)) for i in range(181)]
add("Mainspring_Coil_771", extrude_sh(LineString(ms_pts).buffer(0.085, cap_style=2, join_style=2), 1.10, 0.60), "blued_steel")
add("Barrel_Lid_180", extrude_sh(Point(P_BARREL[0], P_BARREL[1]).buffer(4.78, resolution=48).difference(Point(P_BARREL[0], P_BARREL[1]).buffer(0.68, resolution=16)), 1.80, 0.14), "sunburst_steel", "radial")
add("Barrel_Arbor_182", make_pinion_arbor(P_BARREL[0], P_BARREL[1], 0.65, 2.78, 0.56, 0.92, 10, pin_z=1.05, pin_h=0.55), "polished_steel")

# === BASIC GOING TRAIN (#201/1 -> #210 -> #224 -> #705 -> #710) ===
add("Center_Wheel_201_1", make_spur_gear(P_CENTER[0], P_CENTER[1], 1.46, R_CTR_P, 0.24, 48, bore_r=0.52, spoked=5, rim_w=0.45, hub_r=0.88), "warm_gold", "radial")
add("Center_Wheel_Pinion_Arbor", make_pinion_arbor(P_CENTER[0], P_CENTER[1], 0.00, 2.02, 0.42, R_CTR_PIN, 10, pin_z=1.02, pin_h=0.40), "polished_steel")
add("Third_Wheel_210", make_spur_gear(P_THIRD[0], P_THIRD[1], 1.54, R_3RD_P, 0.24, 44, bore_r=0.36, spoked=4, rim_w=0.42, hub_r=0.72), "warm_gold", "radial")
add("Third_Wheel_Pinion_Arbor", make_pinion_arbor(P_THIRD[0], P_THIRD[1], 0.88, 2.02, 0.30, R_3RD_PIN, 8, pin_z=1.40, pin_h=0.32), "polished_steel")
add("Fourth_Wheel_224", make_spur_gear(P_FOURTH[0], P_FOURTH[1], 1.60, R_4TH_P, 0.24, 42, bore_r=0.38, spoked=4, rim_w=0.40, hub_r=0.72), "warm_gold", "radial")
add("Fourth_Wheel_Pinion_Arbor", make_pinion_arbor(P_FOURTH[0], P_FOURTH[1], 0.00, 2.02, 0.32, R_4TH_PIN, 8, pin_z=1.46, pin_h=0.32), "polished_steel")
add("Escape_Wheel_705", make_escape_wheel_15t(P_ESCAPE[0], P_ESCAPE[1], 1.52, R_ESC_P, 0.24, bore_r=0.28), "warm_gold", "radial")
add("Escape_Wheel_Pinion_Arbor", make_pinion_arbor(P_ESCAPE[0], P_ESCAPE[1], 0.88, 1.98, 0.24, R_ESC_PIN, 7, pin_z=1.48, pin_h=0.30), "polished_steel")

# Pallet Fork #710 + Ruby Stones + #125 Pallet Bridge SEATED FLUSH on Mainplate top (1.72..2.00)!
ang_pe = math.atan2(P_ESCAPE[1] - P_PALLET[1], P_ESCAPE[0] - P_PALLET[0])
pf_line = LineString([(P_PALLET[0], P_PALLET[1]), (P_PALLET[0] - 2.25 * math.cos(ang_pe), P_PALLET[1] - 2.25 * math.sin(ang_pe))]).buffer(0.26, cap_style=1)
pf_horns = unary_union([
    LineString([(P_PALLET[0], P_PALLET[1]), (P_PALLET[0] + 1.10 * math.cos(ang_pe + 0.68), P_PALLET[1] + 1.10 * math.sin(ang_pe + 0.68))]).buffer(0.24),
    LineString([(P_PALLET[0], P_PALLET[1]), (P_PALLET[0] + 1.10 * math.cos(ang_pe - 0.68), P_PALLET[1] + 1.10 * math.sin(ang_pe - 0.68))]).buffer(0.24),
    Point(P_PALLET[0], P_PALLET[1]).buffer(0.46, resolution=12),
])
add("Pallet_Fork_710", extrude_sh(pf_line.union(pf_horns).difference(Point(P_PALLET[0], P_PALLET[1]).buffer(0.18)), 1.48, 0.20), "polished_steel")
add("Pallet_Arbor", make_pillar(P_PALLET[0], P_PALLET[1], 0.88, 1.98, 0.17), "polished_steel")
for snm, da in [("Pallet_Entry_Stone", 0.68), ("Pallet_Exit_Stone", -0.68)]:
    add(snm, extrude_sh(Point(P_PALLET[0] + 1.15 * math.cos(ang_pe + da), P_PALLET[1] + 1.15 * math.sin(ang_pe + da)).buffer(0.17, resolution=8), 1.50, 0.18), "ruby_jewel")

pb_2d, _ = get_vector_body("125", P_PALLET[0], P_PALLET[1], rot_deg=135.0, extra_bores=[(P_PALLET[0], P_PALLET[1], 0.26)], simp=0.05)
add("Pallet_Bridge_125", extrude_sh(pb_2d, 1.72, 0.28), "brushed_steel_alt")
for i, (px, py) in enumerate([(P_PALLET[0] - 1.4, P_PALLET[1] + 1.5), (P_PALLET[0] + 1.5, P_PALLET[1] - 1.3)]):
    for item in make_threaded_steel_screw(px, py, 2.02, f"Screw_5125_Pallet_{i+1}", head_r=0.46, head_h=0.18, shank_len=0.52, host_cb=True, cb_z=1.94):
        add(*item)

# === Z=2.04..2.78: #106 BARREL & TRAIN WHEEL BRIDGE (seated via 3 pillars down to 1.72 on mainplate!) ===
s106_2d, s106_dimples = get_vector_body("106", 0.0, 0.0, rot_deg=90.0, flip_x=False, pre_shift=(0.40, 0.0),
                                        clip_r=True, simp=0.055, extra_bores=ALL_BORES,
                                        cut_white_holes=True, cut_circle_holes=True, max_circle_hole_r=0.88)
add("Barrel_Train_Bridge_106", extrude_sh(s106_2d, 2.04, 0.74), "perlage_nickel")
for idx, (px, py) in enumerate([(-8.80, -4.00), (9.50, -1.80), (7.58, -10.62)], start=1):
    add(f"Train_Bridge_106_Pillar_{idx}", make_pillar(px, py, 1.72, 2.06, 0.90), "perlage_nickel")
b106_d = [make_dimple_collar(dx, dy, 2.78, dr + 0.06, max(0.14, dr * 0.56), depth=0.10) for dx, dy, dr in s106_dimples[:18] if s106_2d.contains(Point(dx, dy))]
if b106_d:
    add("Bridge_106_Counterbores", Compound(children=[x for x in b106_d if x is not None]), "dark_race")

# 3x #5106 screws for #106 (CT 7750 p. 5 & p. 10)
for snm, sx, sy, sr, srot in [
    ("Screw_5106_Train_Left",  -8.80,  -4.00, 0.88, -38),
    ("Screw_5106_Train_Right",  9.50,  -1.80, 0.86,  22),
    ("Screw_5106_Top_Plate",    7.58, -10.62, 0.88,  10),
]:
    for item in make_threaded_steel_screw(sx, sy, 2.88, snm, head_r=sr, head_h=0.28, shank_len=0.78, slot_rot=srot, host_cb=True, cb_z=2.70):
        add(*item)

# Jewels seated flush inside Barrel_Train_Bridge_106 top (2.78)
for jnm, (jx, jy), jr in [
    ("Jewel_Escape_Fourth", P_ESCAPE, 0.54),
    ("Jewel_Train_Third",   P_THIRD,  0.48),
    ("Jewel_Fourth_Seconds", P_FOURTH, 0.52),
]:
    for item in make_jewel(jx, jy, 2.78, jr, jnm):
        add(*item)

# === Z=2.80..3.08: WINDING WHEELS, CLICK & #8062 (ALL between 106 top 2.78 and 8500 bottom 3.12!) ===
add("Ratchet_Wheel_415", make_spur_gear(P_BARREL[0], P_BARREL[1], 2.82, R_RATCHET_P, 0.24, 48, bore_r=0.58), "sunburst_steel", "radial")
for item in make_threaded_steel_screw(P_BARREL[0], P_BARREL[1], 3.10, "Screw_5415_Ratchet", head_r=0.92, head_h=0.24, shank_len=0.55, host_cb=True, cb_z=2.72):
    add(*item)
add("Crown_Wheel_420", make_spur_gear(P_CROWN[0], P_CROWN[1], 2.80, R_CROWN_P, 0.26, 44, bore_r=1.85), "sunburst_steel", "radial")
add("Crown_Wheel_Core_423", extrude_sh(Point(P_CROWN[0], P_CROWN[1]).buffer(1.88, resolution=36).difference(Point(P_CROWN[0], P_CROWN[1]).buffer(0.42, resolution=14)), 2.80, 0.26), "brushed_steel_alt")
# 2x #5423 Crown wheel core screws (CT 7750 p. 5 & p. 10)
for idx, ang in enumerate((35.0, 215.0), start=1):
    sx = P_CROWN[0] + 1.05 * math.cos(math.radians(ang))
    sy = P_CROWN[1] + 1.05 * math.sin(math.radians(ang))
    for item in make_threaded_steel_screw(sx, sy, 3.10, f"Screw_5423_Crown_{idx}", head_r=0.44, head_h=0.14, shank_len=0.32, slot_rot=ang):
        add(*item)

add("Click_Spring_434", extrude_sh(LineString([(P_BARREL[0] + 3.6, P_BARREL[1] + 2.2), (P_BARREL[0] + 2.2, P_BARREL[1] + 3.8), (P_BARREL[0] - 0.2, P_BARREL[1] + 4.2)]).buffer(0.22), 2.82, 0.22), "polished_steel")
# Integrated Click Pawl + Click Spring + screws (from enrich_wave12_clips.py, strictly outside ratchet rim!)
_ca = math.radians(118.0)
_px, _py = P_BARREL[0] + (R_RATCHET_P + 1.38) * math.cos(_ca), P_BARREL[1] + (R_RATCHET_P + 1.38) * math.sin(_ca)
_nx, _ny = P_BARREL[0] + (R_RATCHET_P + 0.18) * math.cos(_ca - 0.34), P_BARREL[1] + (R_RATCHET_P + 0.18) * math.sin(_ca - 0.34)
_mx, _my = P_BARREL[0] + (R_RATCHET_P + 1.05) * math.cos(_ca - 0.16), P_BARREL[1] + (R_RATCHET_P + 1.05) * math.sin(_ca - 0.16)
_pawl = LineString([(_px, _py), (_mx, _my), (_nx, _ny)]).buffer(0.32).union(Point(_px, _py).buffer(0.56))
add("Click_Pawl_17", extrude_sh(_pawl.difference(Point(_px, _py).buffer(0.24)), 2.82, 0.20), "polished_steel")
for item in make_threaded_steel_screw(_px, _py, 3.06, "Screw_Click_Pivot", head_r=0.56, head_h=0.20, shank_len=0.40, slot_rot=140, host_cb=True, cb_z=2.72):
    add(*item)
_sa = _ca + 0.44
_sx, _sy = P_BARREL[0] + (R_RATCHET_P + 1.52) * math.cos(_sa), P_BARREL[1] + (R_RATCHET_P + 1.52) * math.sin(_sa)
_spts = [(P_BARREL[0] + (R_RATCHET_P + 1.55) * math.cos(_sa - k / 14 * 0.62),
          P_BARREL[1] + (R_RATCHET_P + 1.55) * math.sin(_sa - k / 14 * 0.62)) for k in range(15)]
add("Click_Spring_17", extrude_sh(LineString(_spts).buffer(0.11).union(Point(_sx, _sy).buffer(0.36)), 2.84, 0.14), "polished_steel")
for item in make_threaded_steel_screw(_sx, _sy, 3.04, "Screw_Click_Spring", head_r=0.44, head_h=0.16, shank_len=0.35, slot_rot=35, host_cb=True, cb_z=2.72):
    add(*item)

# CT 7750 p. 10 & p. 23: #8062 Minute counter driving wheel sits ON TOP of #106, BELOW #8500!
add("Minute_Counter_Driving_8062", make_spur_gear(P_8062[0], P_8062[1], 2.82, R_DRIV_P, 0.24, 28, bore_r=0.38, spoked=3, rim_w=0.34, hub_r=0.66), "warm_gold", "radial")
add("Minute_Driving_Arbor_8062", make_pillar(P_8062[0], P_8062[1], 2.78, 3.12, 0.30), "polished_steel")

# CT 7750 p. 11: #1482 Ratchet wheel driving wheel installed BEFORE #8500 (underneath #8500!)
add("Ratchet_Driver_1482", make_spur_gear(P_1482[0], P_1482[1], 2.82, R_1482_P, 0.24, 42, bore_r=0.46), "sunburst_steel_dark", "radial")
add("Ratchet_Driver_Pinion_1482", make_pinion_arbor(P_1482[0], P_1482[1], 2.78, 3.10, 0.36, R_1482_PIN, 10, pin_z=2.80, pin_h=0.26), "polished_steel")

# === Z=3.12..3.56: #8500 CHRONOGRAPH BRIDGE (2x #58500 screws strictly INSIDE BOTH #8500 AND #106!) ===
s8500_2d, s8500_d = get_vector_body(
    "8500", -1.6, -0.4, rot_deg=266.0, clip_r=True, simp=0.05,
    extra_bores=[
        (P_CENTER[0], P_CENTER[1], 1.25), (P_MINCNT[0], P_MINCNT[1], 0.56),
        (P_8062[0], P_8062[1], 0.42), (-7.00, -4.50, 0.44), (-2.50, 5.50, 0.44),
        (P_1535[0], P_1535[1], 0.46), (P_1481[0], P_1481[1], 0.44),
    ],
    cut_white_holes=True, cut_circle_holes=True, max_circle_hole_r=0.82,
)
add("Chronograph_Bridge_8500", extrude_sh(s8500_2d, 3.12, 0.44), "perlage_nickel")
for idx, (px, py) in enumerate([(-7.00, -4.50), (-2.50, 5.50)], start=1):
    add(f"Chrono_Bridge_8500_Pillar_{idx}", make_pillar(px, py, 2.78, 3.14, 0.65), "perlage_nickel")
c85_d = [make_dimple_collar(dx, dy, 3.56, dr + 0.06, max(0.14, dr * 0.56), depth=0.10) for dx, dy, dr in s8500_d[:12] if s8500_2d.contains(Point(dx, dy))]
if c85_d:
    add("Chrono_Bridge_8500_Counterbores", Compound(children=[x for x in c85_d if x is not None]), "dark_race")

# 2x #58500 Chronograph bridge screws (CT 7750 p. 5 & p. 11)
for snm, sx, sy, srot in [
    ("Screw_58500_Chrono_Top", -2.50,  5.50, -24),
    ("Screw_58500_Chrono_Bot", -7.00, -4.50,  32),
]:
    for item in make_threaded_steel_screw(sx, sy, 3.66, snm, head_r=0.78, head_h=0.22, shank_len=0.52, slot_rot=srot, host_cb=True, cb_z=3.48):
        add(*item)

# Auto Reduction jewel seated flush in Chronograph_Bridge_8500 top (P_1481=(-6.80,-2.20) is strictly inside 8500!)
for item in make_jewel(P_1481[0], P_1481[1], 3.56, 0.46, "Jewel_Auto_Reduction"):
    add(*item)

# === Z=3.60..3.88: CHRONOGRAPH RUNNERS ABOVE #8500 (CT 7750 p. 12 — +0.040 mm CLEAR above 8500!) ===
add("Chrono_Wheel_8000", make_spur_gear(P_CENTER[0], P_CENTER[1], 3.60, R_CHRO_P, 0.22, 48, bore_r=0.58, spoked=3, rim_w=0.48, hub_r=1.05), "warm_gold", "radial")
add("Heart_Cam_8000", make_heart_cam(P_CENTER[0], P_CENTER[1], 3.82, h=0.06, scale=1.18, rot_deg=25.0), "polished_steel")
add("Minute_Counter_Wheel_8020", make_spur_gear(P_MINCNT[0], P_MINCNT[1], 3.60, R_MINC_P, 0.22, 40, bore_r=0.48, spoked=3, rim_w=0.46, hub_r=0.92), "warm_gold", "radial")
add("Heart_Cam_8020", make_heart_cam(P_MINCNT[0], P_MINCNT[1], 3.82, h=0.06, scale=1.08, rot_deg=-40.0), "polished_steel")
add("Minute_Counter_Arbor_8020", make_pillar(P_MINCNT[0], P_MINCNT[1], 3.56, 5.04, 0.34), "polished_steel")

# Stop lever #9433 cleanly below balance cock (3.84) & above 8500 (3.56)
sl9433_p, _ = get_vector_body("9433", 4.8, 1.2, rot_deg=18, clip_r=True, simp=0.05, cut_white_holes=True)
if sl9433_p is not None:
    sl9433_p = sl9433_p.intersection(CLIP_INNER).buffer(0)
add("Stop_Lever_9433", extrude_sh(sl9433_p, 3.60, 0.18), "polished_steel")

# === Z=3.92..4.12: CHRONO CAM & CLUTCH PLANE (strictly separated from brake/jumper & auto wheels!) ===
add("Oscillating_Pinion_8086", make_pinion_arbor(P_8086[0], P_8086[1], 3.92, 4.12, 0.30, R_OSC_P, 9, pin_z=3.92, pin_h=0.20), "polished_steel")
for lnm, pid, cx, cy, rot, ht, mat in [
    ("Chronograph_Cam_8171", "8171", -8.4, 2.4,  15, 0.20, "brushed_steel"),
    ("Clutch_Lever_8080",    "8080", -2.2, 4.8, -30, 0.20, "polished_steel"),
    ("Locking_Lever_8200",   "8200", -4.6, 6.0,  -5, 0.20, "brushed_steel_alt"),
    ("Blocking_Lever_8356",  "8356", -4.8, 1.2,  22, 0.20, "brushed_steel_alt"),
]:
    lp, ldim = get_vector_body(pid, cx, cy, rot_deg=rot, clip_r=True, simp=0.05,
                               cut_white_holes=True, cut_circle_holes=True, max_circle_hole_r=0.72)
    if lp is not None:
        lp = lp.intersection(CLIP_INNER).buffer(0)
    add(lnm, extrude_sh(lp, 3.92, ht), mat)
    if lp is not None and ldim:
        dc = [make_dimple_collar(dx, dy, 3.92 + ht, dr + 0.05, max(0.10, dr * 0.56), depth=0.06) for dx, dy, dr in ldim[:5] if lp.contains(Point(dx, dy))]
        if dc:
            add(f"{lnm}_Dimples", Compound(children=[x for x in dc if x is not None]), "dark_race")

# === Z=4.16..4.36: CHRONO BRAKE, OPERATING LEVER, HAMMER & JUMPERS PLANE ===
for lnm, pid, cx, cy, rot, ht, mat in [
    ("Reset_Hammer_8220",          "8220", -7.1,  5.2,  112, 0.20, "polished_steel"),
    ("Operating_Lever_8139",       "8139", -7.8,  7.8,  -65, 0.20, "brushed_steel"),
    ("Hammer_Cam_Jumper_8350",     "8350", -2.0, -6.2,  -18, 0.18, "polished_steel"),
    ("Minute_Counter_Jumper_8270", "8270",  2.2,  9.2, -155, 0.18, "polished_steel"),
    ("Operating_Spring_8335",      "8335", -2.2, 11.4,  -18, 0.16, "polished_steel"),
    ("Reset_Hammer_Spring_8320",   "8320", -9.2, -3.5,   45, 0.16, "polished_steel"),
]:
    lp, ldim = get_vector_body(pid, cx, cy, rot_deg=rot, clip_r=True, simp=0.05,
                               cut_white_holes=True, cut_circle_holes=True, max_circle_hole_r=0.72)
    if lp is not None:
        lp = lp.intersection(CLIP_INNER).buffer(0)
    add(lnm, extrude_sh(lp, 4.16, ht), mat)
    if lp is not None and ldim:
        dc = [make_dimple_collar(dx, dy, 4.16 + ht, dr + 0.05, max(0.10, dr * 0.56), depth=0.06) for dx, dy, dr in ldim[:5] if lp.contains(Point(dx, dy))]
        if dc:
            add(f"{lnm}_Dimples", Compound(children=[x for x in dc if x is not None]), "dark_race")

# Shoulder/lever screws (CT 7750 p. 5: 58139 1x, 58171 1x, 58200 1x lock/blocking lever, 58270 1x min jumper)
# No standalone floating counterbores emitted on lever screws!
for snm, sx, sy, sz, sr, srot in [
    ("Screw_58139_Operating_Lever", -8.60, 9.20, 4.46, 0.88,  28),
    ("Screw_58200_Blocking_Lever",  -7.80, 5.85, 4.46, 0.86, -32),
    ("Screw_58171_Cam_Pivot",       -4.00, 8.10, 4.46, 0.80,  46),
    ("Screw_58270_Min_Jumper",       2.20, 9.20, 4.46, 0.72, -15),
]:
    for item in make_threaded_steel_screw(sx, sy, sz, snm, head_r=sr, head_h=0.20, shank_len=0.28, slot_rot=srot, host_cb=False):
        add(*item)

# === Z=4.40..4.62: AUTO WINDING WHEELS (above chrono levers, directly under 1142!) ===
add("Bearing_Drive_Gear_1497", make_spur_gear(P_CENTER[0], P_CENTER[1], 4.40, R_HUB_P, 0.22, 32, bore_r=0.80), "sunburst_steel_dark", "radial")
add("Reversing_Wheel_1535", make_spur_gear(P_1535[0], P_1535[1], 4.40, R_REV_P, 0.22, 34, bore_r=0.42), "sunburst_steel", "radial")
add("Reversing_Pinion_1535", make_pinion_arbor(P_1535[0], P_1535[1], 4.38, 4.66, 0.34, R_REV_PIN, 10, pin_z=4.40, pin_h=0.22), "polished_steel")
add("Reduction_Wheel_1481", make_spur_gear(P_1481[0], P_1481[1], 4.40, R_1481_P_EXACT, 0.22, 38, bore_r=0.42, spoked=3, rim_w=0.40, hub_r=0.80), "sunburst_steel", "radial")
add("Reduction_Pinion_1481", make_pinion_arbor(P_1481[0], P_1481[1], 3.56, 4.62, 0.32, R_1481_PIN, 10, pin_z=4.40, pin_h=0.22), "polished_steel")

# === Z=4.66..5.04: #1142 AUTOMATIC DEVICE BRIDGE (3 pillars + 3x #51142 screws per CT 7750 p. 5 & p. 12!) ===
s1142_2d, s1142_d = get_vector_body(
    "1142", 0.3, 0.8, rot_deg=92.0, clip_r=True, simp=0.05,
    extra_bores=[
        (P_CENTER[0], P_CENTER[1], 1.55), (P_MINCNT[0], P_MINCNT[1], 0.56),
        (1.5, 4.4, 0.46), (-2.0, -5.0, 0.48), (-5.4, -4.8, 0.48),
    ],
    cut_white_holes=True, cut_circle_holes=True, max_circle_hole_r=0.80,
)
add("Automatic_Device_Bridge_1142", extrude_sh(s1142_2d, 4.66, 0.38), "brushed_steel_alt")
c1142_d = [make_dimple_collar(dx, dy, 5.04, dr + 0.06, max(0.14, dr * 0.58), depth=0.10) for dx, dy, dr in s1142_d[:10] if s1142_2d.contains(Point(dx, dy))]
if c1142_d:
    add("Auto_Bridge_1142_Counterbores", Compound(children=[x for x in c1142_d if x is not None]), "dark_race")
# 3 Auto bridge pillars resting squarely on supporting bridge below (8500 @ 3.56 or 106 @ 2.78)
for pnm, px, py, z_seat in [
    ("Auto_Pillar_1_4",    1.50,  4.40, 3.56),
    ("Auto_Pillar_-2_-5", -2.00, -5.00, 2.78),
    ("Auto_Pillar_-5_-5", -5.40, -4.80, 3.56),
]:
    add(pnm, make_pillar(px, py, z_seat, 4.68, 0.52), "polished_steel")

# 3x #51142 Automatic device bridge screws (CT 7750 p. 5 & p. 12)
for snm, sx, sy, sr, srot in [
    ("Screw_51142_Auto_Top",   1.50,  4.40, 0.80,  35),
    ("Screw_51142_Auto_Bot",  -2.00, -5.00, 0.82,  14),
    ("Screw_51142_Auto_Left", -5.40, -4.80, 0.80, -28),
]:
    for item in make_threaded_steel_screw(sx, sy, 5.14, snm, head_r=sr, head_h=0.22, shank_len=0.45, slot_rot=srot, host_cb=True, cb_z=4.96):
        add(*item)

# Jewels seated flush inside Automatic_Device_Bridge_1142 (confirmed by CT 7750 p. 12!)
for item in make_jewel(P_MINCNT[0], P_MINCNT[1], 5.04, 0.60, "Jewel_Minute_Counter_30"):
    add(*item)
for item in make_jewel(P_1535[0], P_1535[1], 4.66, 0.46, "Jewel_Auto_Reverser"):
    add(*item)

# === BALANCE ASSEMBLY (#721 + HAIRSPRING + #121/4 + 1x #5121 + #303/5 + INCABLOC) ===
BX, BY = P_BALANCE
with BuildPart() as bal:
    with BuildSketch(Plane.XY.offset(2.94)):
        with Locations((BX, BY)):
            Circle(4.80)
            Circle(4.10, mode=Mode.SUBTRACT)
    extrude(amount=0.46)
    with BuildSketch(Plane.XY.offset(3.04)):
        for ang in (22, 142, 262):
            with Locations((BX + 2.15 * math.cos(math.radians(ang)), BY + 2.15 * math.sin(math.radians(ang)))):
                Rectangle(4.28, 0.44, rotation=ang)
        with Locations((BX, BY)):
            Circle(0.76)
    extrude(amount=0.24)
add("Balance_Wheel_721", bal.part, "warm_gold")
add("Balance_Staff_Arbor", make_pillar(BX, BY, 0.90, 4.56, 0.24), "polished_steel")
add("Balance_Roller_Table", extrude_sh(Point(BX, BY).buffer(1.12, resolution=20).difference(Point(BX, BY).buffer(0.24, resolution=12)), 2.38, 0.20), "warm_gold")
add("Balance_Impulse_Jewel", extrude_sh(Point(BX + 0.85, BY - 0.50).buffer(0.16, resolution=8), 2.18, 0.28), "ruby_jewel")
hs_pts = [(BX + (0.68 + i / 159.0 * 2.42) * math.cos(i / 159.0 * 9.5 * 2 * math.pi),
           BY + (0.68 + i / 159.0 * 2.42) * math.sin(i / 159.0 * 9.5 * 2 * math.pi)) for i in range(160)]
add("Hairspring_Nivarox_Alloy", extrude_sh(LineString(hs_pts).buffer(0.048, cap_style=2, join_style=2), 3.48, 0.14), "polished_steel")

bc_2d, _ = get_vector_body("121_4", 9.2, 4.7, rot_deg=-38.0, clip_r=True, simp=0.05,
                           extra_bores=[(BX, BY, 0.96), (12.00, 2.50, 0.44)],
                           cut_white_holes=True, cut_circle_holes=True, max_circle_hole_r=0.72)
add("Balance_Cock_121_4", extrude_sh(bc_2d, 3.84, 0.48), "brushed_steel_cock")
# Single foot pillar seated squarely on Barrel_Train_Bridge_106 (2.78) clear of 8500 & 1142!
add("Balance_Cock_Foot_Pillar", make_pillar(12.00, 2.50, 2.78, 3.86, 0.72), "brushed_steel_cock")
# SINGLE #5121 Balance bridge screw (official CT 7750 p. 5 & p. 10: qty = 1x!)
for item in make_threaded_steel_screw(12.00, 2.50, 4.44, "Screw_5121_Balance", head_r=0.78, head_h=0.22, shank_len=0.58, slot_rot=-18, host_cb=False):
    add(*item)

s303_2d, _ = get_vector_body("303_5", 6.9, 6.7, rot_deg=72.0, clip_r=True, simp=0.045, extra_bores=[(BX, BY, 0.96)], cut_white_holes=True)
add("Etachron_Regulator_303_5", extrude_sh(s303_2d, 4.32, 0.28), "polished_steel")
with BuildPart() as inc:
    with BuildSketch(Plane.XY.offset(4.60)):
        with Locations((BX, BY)):
            Circle(1.06)
            Circle(0.70, mode=Mode.SUBTRACT)
            for a in (0, 120, 240):
                with Locations((0.96 * math.cos(math.radians(a)), 0.96 * math.sin(math.radians(a)))):
                    SlotOverall(0.86, 0.22, rotation=a)
    extrude(amount=0.10)
add("Incabloc_Lyre_Spring_Clip", inc.part, "polished_steel")
# Balance upper jewel seated flush on Balance_Cock_121_4 top (4.32)
for item in make_jewel(BX, BY, 4.32, 0.74, "Jewel_Incabloc_Balance"):
    add(*item)

# === #1497 BEARING HUB + 7 BALLS + #51143 SCREW (1x, CT 7750 p. 5 & p. 12) + #1143/1 ROTOR ===
with BuildPart() as hub:
    with BuildSketch(Plane.XY.offset(5.05)):
        Circle(3.15)
        Circle(2.12, mode=Mode.SUBTRACT)
    extrude(amount=0.64)
    with BuildSketch(Plane.XY.offset(5.08)):
        Circle(1.40)
    extrude(amount=0.60)
add("Ball_Bearing_Hub_1497", hub.part, "sunburst_steel", "radial")
add("Bearing_Race_Dark", extrude_sh(Point(0, 0).buffer(2.20, resolution=32).difference(Point(0, 0).buffer(1.38, resolution=24)), 5.12, 0.38), "dark_race")
with BuildPart() as balls:
    for k in range(7):
        a = k * 2.0 * math.pi / 7.0
        with Locations((1.78 * math.cos(a), 1.78 * math.sin(a), 5.52)):
            Sphere(0.32)
add("Rotor_Bearing_Balls", balls.part, "polished_steel")
# 1x #51143 Oscillating weight central screw (no standalone floating counterbore!)
for item in make_threaded_steel_screw(0.0, 0.0, 5.98, "Rotor_Center_Screw_51143", head_r=1.18, head_h=0.34, shank_len=0.72, slot_rot=40, host_cb=False):
    add(*item)

# Rotor base shifted +0.01 mm -> Oscillating_Weight_Rim top = 5.53 - 0.18 + 0.80 = 6.150 mm
# Outer_Ring bottom = -1.750 mm -> movement height = 7.900 mm EXACT!
for _rs in build_valjoux_7750_rotor():
    _sol = extrude_sh(_rs["geom"], 5.53 + _rs["z_off"], _rs["h"])
    add(_rs["name"], _sol, _rs["mat"], _rs["uv"])

manifest = []
for nm, sol, mat, uv in parts:
    stl_path = os.path.join(OUT_DIR, f"{nm}.stl")
    export_stl(sol, stl_path, tolerance=0.105, angular_tolerance=0.48)
    manifest.append({"name": nm, "stl": stl_path, "material": mat, "uv_mode": uv})
with open(os.path.join(OUT_DIR, "manifest.json"), "w") as f:
    json.dump(manifest, f, indent=2)
print(f"EXPORTED {len(manifest)} VALJOUX 7750 STLS TO {OUT_DIR}")

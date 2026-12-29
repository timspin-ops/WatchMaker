import math
import os
import json
from build123d import *

# Parametric TMI NH35A / 4R35 / 4R36 Family Base v4 — FAITHFUL TO HeroTmiNh35a.png!
# Exports EACH solid as an individually named .stl + manifest.json so Blender preserves
# 100% real semantic horology part names (fixes "SOLID 0" tap label & broken Explode slider!)
# AND assigns semantic material keys for real brushed/perlage/sunburst/ruby PBR maps.
#
# Orientation: Rear movement view, crown at 3 o'clock (+X), Z=0 at dial face bottom.
#   - Escape wheel = 15T (exact 3 Hz lever escapement fact).
#   - Other gear tooth counts are visual approximations.

OUT_DIR = r"C:\Users\timsp\.gemini\antigravity\brain\90bd5afb-67ac-4983-bbf8-c4dd00705823\scratch\nh35a_v4_parts"
os.makedirs(OUT_DIR, exist_ok=True)

# Key physical NH35A dimensions (mm)
R_PLATE = 13.70   # Ø27.40 mm OD (matches real NH35A casing diameter — NO chunky brown plastic wall!)
R_RIM_IN = 12.60
H_MAIN = 1.65     # Mainplate base height (Z: 0.00 .. 1.65)
Z_GEAR = 1.25     # Recessed gear train seat inside machined wells
Z_BBOT = 1.88     # Bridge bottom (clears gear tops with zero overlap!)
H_BRIDGE = 0.88   # Bridge plate thickness -> top Z = 2.76
Z_BTOP = Z_BBOT + H_BRIDGE  # 2.76

# Key coordinates (rear view, +X = 3 o'clock crown)
BX, BY = -6.05, -0.45   # Balance wheel center (~9 o'clock, matching HeroTmiNh35a.png!)
RX, RY =  1.25, -5.85   # Barrel & ratchet wheel (~5–6 o'clock exposed under rotor!)
CWX, CWY = -0.75, 5.15  # Secondary exposed winding/reduction wheel (~11–12 o'clock!)
EX, EY = -3.40, -3.65   # Escape wheel peeking inside bridge aperture!

# Automatic rotor elevations (sits strictly ABOVE all bridges & balance cock -> ZERO Z-fighting!)
Z_COCK_BOT = Z_BTOP + 0.10     # 2.86
H_COCK = 0.56
Z_COCK_TOP = Z_COCK_BOT + H_COCK  # 3.42
Z_HUB_BOT = Z_BTOP + 0.06      # 2.82
Z_ROTOR_BOT = Z_COCK_TOP + 0.24   # 3.66 (clears balance cock + Diashock jewel cleanly!)
H_ROTOR_ARM = 0.44
Z_ROTOR_TOP = Z_ROTOR_BOT + H_ROTOR_ARM  # 4.10
H_ROTOR_RIM = 0.72             # Heavy stepped outer tungsten/steel crescent mass!

manifest = []

def save_part(solid, name, mat_key, group="misc", uv_mode="planar"):
    # Clean filename
    safe = "".join(c if c.isalnum() or c == "_" else "_" for c in name)
    stl_path = os.path.join(OUT_DIR, f"{safe}.stl")
    export_stl(solid, stl_path, tolerance=0.028, angular_tolerance=0.18)
    bb = solid.bounding_box()
    manifest.append({
        "name": name,
        "safe_name": safe,
        "stl": stl_path,
        "material": mat_key,
        "group": group,
        "uv_mode": uv_mode,
        "center_mm": [
            round((bb.min.X + bb.max.X) * 0.5, 3),
            round((bb.min.Y + bb.max.Y) * 0.5, 3),
            round((bb.min.Z + bb.max.Z) * 0.5, 3),
        ],
    })

def make_gear(outer_r, root_r, thickness, n_teeth, bore_r=0.55, spokes=0, rim_w=0.40, hub_r=0.90):
    pts = []
    step = 2.0 * math.pi / n_teeth
    for i in range(n_teeth):
        a0 = i * step
        pts.append((root_r * math.cos(a0), root_r * math.sin(a0)))
        pts.append((root_r * math.cos(a0 + step * 0.22), root_r * math.sin(a0 + step * 0.22)))
        pts.append((outer_r * math.cos(a0 + step * 0.34), outer_r * math.sin(a0 + step * 0.34)))
        pts.append((outer_r * math.cos(a0 + step * 0.56), outer_r * math.sin(a0 + step * 0.56)))
        pts.append((root_r * math.cos(a0 + step * 0.68), root_r * math.sin(a0 + step * 0.68)))
    with BuildPart() as gp:
        with BuildSketch(Plane.XY):
            Polygon(*pts, align=None)
            if bore_r > 0.05:
                Circle(bore_r, mode=Mode.SUBTRACT)
            if spokes > 0 and (root_r - rim_w) > (hub_r + 0.28):
                for s in range(spokes):
                    sa = s * (2.0 * math.pi / spokes)
                    ha = (math.pi / spokes) * 0.68
                    sp_pts = [((root_r - rim_w) * math.cos(sa - ha + 2 * ha * k / 5.0),
                               (root_r - rim_w) * math.sin(sa - ha + 2 * ha * k / 5.0)) for k in range(6)]
                    sp_pts += [(hub_r * math.cos(sa + ha - 2 * ha * k / 5.0),
                                hub_r * math.sin(sa + ha - 2 * ha * k / 5.0)) for k in range(6)]
                    Polygon(*sp_pts, align=None, mode=Mode.SUBTRACT)
        extrude(amount=thickness)
    return gp.part

def make_sector_arc_sketch(r_in, r_out, a_start_deg, a_end_deg, n_pts=48):
    """Creates a clean closed annulus sector polygon in XY."""
    a0 = math.radians(a_start_deg)
    a1 = math.radians(a_end_deg)
    pts = []
    for k in range(n_pts + 1):
        a = a0 + (a1 - a0) * (k / n_pts)
        pts.append((r_out * math.cos(a), r_out * math.sin(a)))
    for k in range(n_pts, -1, -1):
        a = a0 + (a1 - a0) * (k / n_pts)
        pts.append((r_in * math.cos(a), r_in * math.sin(a)))
    return pts

def add_slotted_screw(x, y, z_top, name, head_r=0.92, head_h=0.46, slot_w=0.22, slot_rot=0.0, group="screw"):
    """Machined chamfered slotted steel screw with recessed dark bevel slot."""
    with BuildPart() as sp:
        with BuildSketch(Plane.XY.offset(z_top - head_h)):
            Circle(head_r)
        extrude(amount=head_h)
        # Subtle outer head bevel chamfer
        try:
            top_edges = sp.edges().filter_by(GeomType.CIRCLE).sort_by(Axis.Z)[-1:]
            if top_edges:
                chamfer(top_edges, length=min(0.08, head_h * 0.25))
        except Exception:
            pass
        # Machined straight screw slot
        with BuildSketch(Plane.XY.offset(z_top - 0.19)):
            Rectangle(head_r * 2.18, slot_w, rotation=slot_rot)
        extrude(amount=0.26, mode=Mode.SUBTRACT)
    head = sp.part.moved(Location((x, y, 0)))
    save_part(head, name, "polished_steel", group=group)

    with BuildPart() as sl:
        with BuildSketch(Plane.XY.offset(z_top - 0.18)):
            Rectangle(head_r * 1.94, slot_w * 0.88, rotation=slot_rot)
        extrude(amount=0.14)
    inlay = sl.part.moved(Location((x, y, 0)))
    save_part(inlay, f"{name}_Slot", "dark_slot", group=group)

def add_jewel(x, y, z_top, name, outer_r=0.62, bore_r=0.18, h=0.34, chaton_mat="polished_steel", group="jewel"):
    """Translucent carmine-ruby jewel seated inside a crisp chamfered metallic bezel chaton."""
    with BuildPart() as ring:
        with BuildSketch(Plane.XY.offset(z_top - h)):
            Circle(outer_r + 0.24)
            Circle(outer_r - 0.02, mode=Mode.SUBTRACT)
        extrude(amount=h + 0.04)
        top_edges = ring.edges().filter_by(GeomType.CIRCLE).sort_by(Axis.Z)[-2:]
        if top_edges:
            try:
                chamfer(top_edges, length=0.045)
            except Exception:
                pass
    save_part(ring.part.moved(Location((x, y, 0))), f"{name}_Chaton", chaton_mat, group=group)

    with BuildPart() as jp:
        with BuildSketch(Plane.XY.offset(z_top - h + 0.04)):
            Circle(outer_r)
            if bore_r > 0.04:
                Circle(bore_r, mode=Mode.SUBTRACT)
        extrude(amount=h - 0.03)
    save_part(jp.part.moved(Location((x, y, 0))), name, "ruby_jewel", group=group)

def add_spiral_hairspring(x, y, z_bot, turns=5.5, r_start=1.15, r_end=2.75, ribbon_w=0.07, h=0.16):
    pts_outer = []
    pts_inner = []
    steps = 110
    for i in range(steps + 1):
        t = i / steps
        ang = t * turns * 2.0 * math.pi
        r = r_start + (r_end - r_start) * t
        pts_outer.append(((r + ribbon_w * 0.5) * math.cos(ang), (r + ribbon_w * 0.5) * math.sin(ang)))
        pts_inner.append(((r - ribbon_w * 0.5) * math.cos(ang), (r - ribbon_w * 0.5) * math.sin(ang)))
    poly = pts_outer + list(reversed(pts_inner))
    with BuildPart() as hs:
        with BuildSketch(Plane.XY.offset(z_bot)):
            Polygon(*poly, align=None)
        extrude(amount=h)
    save_part(hs.part.moved(Location((x, y, 0))), "Hairspring_Blued", "blued_steel", group="balance")

# ==============================================================================
# 1. MAINPLATE — Machined perlage nickel base with case-clamp perimeter notches!
#    (Matches HeroTmiNh35a.png — NO chunky brown plastic cylinder!)
# ==============================================================================
with BuildPart() as mp:
    with BuildSketch(Plane.XY):
        Circle(R_PLATE)
        Circle(0.85, mode=Mode.SUBTRACT)
    extrude(amount=H_MAIN)
    # Recessed outer bevel step along perimeter (catches realistic silver rim light)
    with BuildSketch(Plane.XY.offset(H_MAIN - 0.32)):
        Circle(R_PLATE + 0.5)
        Circle(R_PLATE - 0.35, mode=Mode.SUBTRACT)
    extrude(amount=0.45, mode=Mode.SUBTRACT)
    # Subtle side case-clamp notches (matches real NH35A casing lugs in HeroTmiNh35a.png)
    for deg in [14, -14, 152, -148, 72, -76]:
        rad = math.radians(deg)
        nx, ny = (R_PLATE - 0.02) * math.cos(rad), (R_PLATE - 0.02) * math.sin(rad)
        with BuildSketch(Plane.XY.offset(-0.1)):
            with Locations((nx, ny)):
                Rectangle(1.4, 2.2, rotation=deg)
        extrude(amount=H_MAIN + 0.2, mode=Mode.SUBTRACT)
    # Machined wheel wells in mainplate
    for (wx, wy, wr, d) in [
        (BX, BY, 5.25, 0.52),
        (RX, RY, 5.35, 0.52),
        (CWX, CWY, 4.15, 0.44),
        (EX, EY, 2.55, 0.36),
        (0.0, 0.0, 4.20, 0.32),
    ]:
        with BuildSketch(Plane.XY.offset(H_MAIN - d)):
            with Locations((wx, wy)):
                Circle(wr)
        extrude(amount=d + 0.20, mode=Mode.SUBTRACT)
    # Perimeter locating / casing screw dimples (authentic left-edge details in HeroTmiNh35a.png)
    for (dx, dy, dr) in [
        (-11.4, 4.8, 0.72), (-12.0, 1.4, 0.58), (-11.6, -6.2, 0.68), (-5.2, -11.4, 0.62),
        (11.4, 4.6, 0.68), (11.2, -5.2, 0.68), (-2.0, 11.8, 0.58),
    ]:
        with BuildSketch(Plane.XY.offset(H_MAIN - 0.72)):
            with Locations((dx, dy)):
                Circle(dr)
        extrude(amount=0.85, mode=Mode.SUBTRACT)

save_part(mp.part, "Mainplate_Perlage", "perlage_nickel", group="mainplate", uv_mode="planar")

# Subtle thin machined outer flange ring (recessed stainless bezel, NOT tall dark plastic!)
with BuildPart() as flg:
    with BuildSketch(Plane.XY):
        Circle(R_PLATE + 0.14)
        Circle(R_PLATE - 0.28, mode=Mode.SUBTRACT)
    extrude(amount=H_MAIN - 0.32)
save_part(flg.part, "Mainplate_Outer_Flange", "polished_steel", group="mainplate")

# ==============================================================================
# 2. INTERNAL GOING TRAIN & BARREL (peeking cleanly out of curved bridge cutouts!)
# ==============================================================================
barrel = make_gear(5.05, 4.72, 0.90, n_teeth=76, bore_r=1.05).moved(Location((RX, RY, Z_GEAR - 0.08)))
save_part(barrel, "Mainspring_Barrel_Approx", "warm_brass", group="barrel")

center_w = make_gear(4.15, 3.85, 0.36, n_teeth=62, bore_r=0.72, spokes=5, rim_w=0.38, hub_r=1.05).moved(Location((0.0, 0.0, Z_GEAR + 0.12)))
save_part(center_w, "Center_Wheel_Approx", "warm_gold", group="geartrain")

escape_w = make_gear(2.20, 1.82, 0.30, n_teeth=15, bore_r=0.36, spokes=3, rim_w=0.28, hub_r=0.58).moved(Location((EX, EY, Z_GEAR + 0.14)))
save_part(escape_w, "Escape_Wheel_15T", "warm_gold", group="geartrain")

# Subtle recessed bridge well shadow ring under open apertures (gives crisp depth!)
with BuildPart() as shadow_ring:
    with BuildSketch(Plane.XY.offset(H_MAIN - 0.08)):
        with Locations((BX, BY)):
            Circle(5.15)
            Circle(4.85, mode=Mode.SUBTRACT)
    extrude(amount=0.32)
save_part(shadow_ring.part, "Balance_Well_Liner", "dark_race", group="mainplate")

# ==============================================================================
# 3. EXPOSED TOOTHED RATCHET WHEEL & SECONDARY WINDING WHEEL
#    (Matches HeroTmiNh35a.png — machined steel sunburst wheels tucked neatly inside wells!)
# ==============================================================================
ratchet = make_gear(4.78, 4.30, 0.62, n_teeth=56, bore_r=0.88).moved(Location((RX, RY, Z_BBOT + 0.16)))
save_part(ratchet, "Ratchet_Wheel_Sunburst", "sunburst_steel", group="winding", uv_mode="radial")
# Concentric turned recess ring on ratchet face
with BuildPart() as rgr:
    with BuildSketch(Plane.XY.offset(Z_BBOT + 0.77)):
        with Locations((RX, RY)):
            Circle(3.22)
            Circle(3.04, mode=Mode.SUBTRACT)
    extrude(amount=0.05)
save_part(rgr.part, "Ratchet_Turned_Groove", "dark_race", group="winding")
add_slotted_screw(RX, RY, Z_BBOT + 0.88, "Ratchet_Center_Screw", head_r=1.32, head_h=0.44, slot_w=0.28, slot_rot=48.0, group="winding")

# Upper-left winding / reduction wheel (11–12 o'clock)
wind_w = make_gear(3.85, 3.45, 0.56, n_teeth=48, bore_r=0.72).moved(Location((CWX, CWY, Z_BBOT + 0.12)))
save_part(wind_w, "Transmission_Wheel_Approx", "sunburst_steel", group="winding", uv_mode="radial")
with BuildPart() as wgr:
    with BuildSketch(Plane.XY.offset(Z_BBOT + 0.67)):
        with Locations((CWX, CWY)):
            Circle(2.58)
            Circle(2.42, mode=Mode.SUBTRACT)
    extrude(amount=0.04)
save_part(wgr.part, "Transmission_Turned_Groove", "dark_race", group="winding")
add_slotted_screw(CWX, CWY, Z_BBOT + 0.78, "Transmission_Wheel_Screw", head_r=1.02, head_h=0.38, slot_w=0.24, slot_rot=-22.0, group="winding")

# ==============================================================================
# 4. SCULPTED INTERLOCKING TRAIN & BARREL BRIDGE PLATE
#    (Matches HeroTmiNh35a.png's sweeping stepped stainless steel bridge architecture!)
# ==============================================================================
with BuildPart() as tb:
    with BuildSketch(Plane.XY.offset(Z_BBOT)):
        Circle(R_PLATE - 0.82)
        # Wide open Balance Wheel cavity (left / 9 o'clock)
        with Locations((BX, BY)):
            Circle(5.40, mode=Mode.SUBTRACT)
        # Exposed Ratchet Wheel pocket (lower-center / 5–6 o'clock)
        with Locations((RX, RY)):
            Circle(5.00, mode=Mode.SUBTRACT)
        # Exposed Transmission Wheel pocket (upper-center / 11–12 o'clock)
        with Locations((CWX, CWY)):
            Circle(4.06, mode=Mode.SUBTRACT)
        # Outer crescent cutaway along left rim (reveals machined perlage mainplate edge!)
        with Locations((-12.6, 5.2)):
            Circle(4.2, mode=Mode.SUBTRACT)
        with Locations((-12.2, -7.2)):
            Circle(4.0, mode=Mode.SUBTRACT)
        # Subtle right-side stepped cutout
        with Locations((8.2, 1.4)):
            SlotOverall(6.2, 2.2, rotation=72, mode=Mode.SUBTRACT)
    extrude(amount=H_BRIDGE)

    # Countersunk screw pockets on main bridge
    bridge_screws = [
        (-4.8,  8.6,  38.0, "Bridge_Screw_11h"),
        ( 4.6,  6.8, -42.0, "Bridge_Screw_1h"),
        ( 8.6, -2.6,  18.0, "Bridge_Screw_4h"),
        (-4.4, -9.2, -28.0, "Bridge_Screw_7h"),
        (-2.2, -7.4,  62.0, "Bridge_Screw_6h"),
    ]
    for (sx, sy, _, _) in bridge_screws:
        with BuildSketch(Plane.XY.offset(Z_BTOP - 0.34)):
            with Locations((sx, sy)):
                Circle(1.08)
        extrude(amount=0.48, mode=Mode.SUBTRACT)

    # Jewel pockets (deep crisp circular countersinks)
    bridge_jewels = [
        ( 4.1, -1.8, "Train_Jewel_3h"),
        (-1.6, -3.2, "Escapement_Jewel_7h"),
        ( 1.9,  1.2, "Center_Train_Jewel"),
    ]
    for (jx, jy, _) in bridge_jewels:
        with BuildSketch(Plane.XY.offset(Z_BTOP - 0.28)):
            with Locations((jx, jy)):
                Circle(0.86)
        extrude(amount=0.40, mode=Mode.SUBTRACT)

    # Chamfer top bridge silhouette edges for gleaming metallic bevel highlights!
    try:
        top_e = tb.edges().filter_by(Plane.XY.offset(Z_BTOP))
    except Exception:
        top_e = []
    # Select outer top edges cleanly via Z bounding position
    c_edges = [e for e in tb.edges() if abs(e.bounding_box().min.Z - Z_BTOP) < 0.01 and abs(e.bounding_box().max.Z - Z_BTOP) < 0.01]
    if c_edges:
        try:
            chamfer(c_edges, length=0.14)
        except Exception:
            pass

save_part(tb.part, "Sculpted_Train_Bridge", "brushed_steel", group="bridge", uv_mode="planar")

for (sx, sy, rot, nm) in bridge_screws:
    add_slotted_screw(sx, sy, Z_BTOP + 0.04, nm, head_r=0.88, head_h=0.42, slot_w=0.20, slot_rot=rot, group="screw")

for (jx, jy, nm) in bridge_jewels:
    add_jewel(jx, jy, Z_BTOP + 0.03, nm, outer_r=0.52, bore_r=0.16, h=0.30, chaton_mat="polished_steel", group="jewel")

# Elevated secondary curved Magic-Lever / pallet bridge finger (gives real multi-tier depth!)
with BuildPart() as mlb:
    with BuildSketch(Plane.XY.offset(Z_BTOP + 0.04)):
        with Locations((-3.6, -7.8)):
            SlotOverall(8.8, 3.2, rotation=26)
        with Locations((5.8, -1.6)):
            SlotOverall(6.2, 2.5, rotation=-72)
    extrude(amount=0.34)
    c_edges = [e for e in mlb.edges() if abs(e.bounding_box().min.Z - (Z_BTOP + 0.38)) < 0.01]
    if c_edges:
        try:
            chamfer(c_edges, length=0.09)
        except Exception:
            pass
save_part(mlb.part, "Stepped_Magic_Lever_Bridge", "brushed_steel_alt", group="auto_bridge")
# Two crisp retaining screws on the lower stepped bridge foot (matches HeroTmiNh35a.png!)
add_slotted_screw(-6.2, -9.05, Z_BTOP + 0.42, "Magic_Lever_Screw_1", head_r=0.76, head_h=0.38, slot_w=0.18, slot_rot=-22.0, group="auto_bridge")
add_slotted_screw(-1.05, -6.55, Z_BTOP + 0.42, "Magic_Lever_Screw_2", head_r=0.76, head_h=0.38, slot_w=0.18, slot_rot=38.0, group="auto_bridge")

# ==============================================================================
# 5. BALANCE WHEEL, TRUE SPIRAL HAIRSPRING, DIASHOCK & ENGRAVED BALANCE COCK!
# ==============================================================================
with BuildPart() as bw:
    with BuildSketch(Plane.XY.offset(H_MAIN - 0.14)):
        with Locations((BX, BY)):
            Circle(4.82)
            Circle(4.12, mode=Mode.SUBTRACT)
            for s in range(3):
                Rectangle(8.5, 0.44, rotation=s * 120.0 + 18.0)
            Circle(0.95)
    extrude(amount=0.48)
save_part(bw.part, "Balance_Wheel_Gold", "warm_gold", group="balance")

add_spiral_hairspring(BX, BY, H_MAIN + 0.36, turns=5.0, r_start=1.10, r_end=2.68, ribbon_w=0.075, h=0.16)

# Sweeping sculpted Balance Cock arching from ~11 o'clock down to balance center (9 o'clock)!
with BuildPart() as bc:
    with BuildSketch(Plane.XY.offset(Z_COCK_BOT)):
        # Broad upper wing matching HeroTmiNh35a.png (with curved sweep!)
        with Locations((BX + 0.9, BY + 4.4)):
            SlotOverall(10.6, 4.45, rotation=62)
        with Locations((BX, BY)):
            Circle(2.25)
    extrude(amount=H_COCK)
    # Countersunk anchor screw pocket at upper end
    with BuildSketch(Plane.XY.offset(Z_COCK_TOP - 0.30)):
        with Locations((BX + 2.6, BY + 7.5)):
            Circle(1.08)
    extrude(amount=0.40, mode=Mode.SUBTRACT)
    # Chamfer top rim of Balance Cock
    c_edges = [e for e in bc.edges() if abs(e.bounding_box().min.Z - Z_COCK_TOP) < 0.01 and abs(e.bounding_box().max.Z - Z_COCK_TOP) < 0.01]
    if c_edges:
        try:
            chamfer(c_edges, length=0.12)
        except Exception:
            pass
save_part(bc.part, "Balance_Cock_Diashock", "brushed_steel_cock", group="balance_cock", uv_mode="planar")

# Etachron Regulator Index + Stud Carrier Arms (iconic left-side arms in HeroTmiNh35a.png!)
with BuildPart() as reg1:
    with BuildSketch(Plane.XY.offset(Z_COCK_TOP + 0.02)):
        with Locations((BX - 1.55, BY + 0.25)):
            SlotOverall(4.2, 0.78, rotation=-18)
        with Locations((BX - 1.95, BY - 1.35)):
            SlotOverall(3.9, 0.70, rotation=52)
        with Locations((BX, BY)):
            Circle(1.65)
            Circle(1.18, mode=Mode.SUBTRACT)
    extrude(amount=0.22)
save_part(reg1.part, "Regulator_Index_Arms", "polished_steel", group="balance_cock")

# Brass regulator pin & stud dots
with BuildPart() as rpin:
    with BuildSketch(Plane.XY.offset(Z_COCK_TOP + 0.22)):
        with Locations((BX - 3.35, BY + 0.75)):
            Circle(0.28)
        with Locations((BX - 3.05, BY - 2.65)):
            Circle(0.28)
    extrude(amount=0.12)
save_part(rpin.part, "Regulator_Gold_Pins", "warm_gold", group="balance_cock")

# Engraved "+" / "-" & index tick marks on Balance Cock (exact HeroTmiNh35a.png detail!)
with BuildPart() as eng:
    ez = Z_COCK_TOP + 0.01
    # "+" mark near upper wing left
    with BuildSketch(Plane.XY.offset(ez)):
        with Locations((BX - 0.85, BY + 4.35)):
            Rectangle(0.85, 0.14)
            Rectangle(0.14, 0.85)
        # "-" mark slightly right
        with Locations((BX + 0.95, BY + 4.15)):
            Rectangle(0.82, 0.14)
        # 3 fine regulator index ticks along arc
        for ang_deg, r_t in [(108, 3.05), (90, 3.15), (72, 3.05)]:
            rad = math.radians(ang_deg)
            with Locations((BX + r_t * math.cos(rad), BY + r_t * math.sin(rad))):
                Rectangle(0.11, 0.72, rotation=ang_deg - 90)
    extrude(amount=0.05)
save_part(eng.part, "Balance_Cock_Engraving", "dark_slot", group="balance_cock")

# Authentic Diashock ruby + metallic chaton + delicate silver lyre spring!
add_jewel(BX, BY, Z_COCK_TOP + 0.28, "Diashock_Cap_Jewel", outer_r=0.92, bore_r=0.20, h=0.38, chaton_mat="warm_gold", group="balance_cock")
with BuildPart() as lyre:
    with BuildSketch(Plane.XY.offset(Z_COCK_TOP + 0.30)):
        with Locations((BX, BY)):
            Circle(1.24)
            Circle(0.96, mode=Mode.SUBTRACT)
    extrude(amount=0.06)
save_part(lyre.part, "Diashock_Lyre_Spring", "polished_steel", group="balance_cock")
add_slotted_screw(BX + 2.6, BY + 7.5, Z_COCK_TOP + 0.04, "Balance_Cock_Screw", head_r=0.88, head_h=0.40, slot_w=0.20, slot_rot=-35.0, group="balance_cock")

# ==============================================================================
# 6. ICONIC NH35A SKELETONIZED 3-SPOKE AUTOMATIC ROTOR (Right/Top Half!)
#    Unmistakably matches HeroTmiNh35a.png at 0% AND lifts cleanly when exploded!
# ==============================================================================
with BuildPart() as r_hub:
    with BuildSketch(Plane.XY.offset(Z_HUB_BOT)):
        Circle(3.65)
        Circle(1.30, mode=Mode.SUBTRACT)
    extrude(amount=1.34)
    # Recessed ball-bearing groove channel
    with BuildSketch(Plane.XY.offset(Z_HUB_BOT + 0.98)):
        Circle(2.72)
        Circle(1.30, mode=Mode.SUBTRACT)
    extrude(amount=0.44, mode=Mode.SUBTRACT)
save_part(r_hub.part, "Rotor_Ball_Bearing_Hub", "sunburst_steel", group="bearing", uv_mode="radial")

with BuildPart() as r_race:
    with BuildSketch(Plane.XY.offset(Z_HUB_BOT + 0.98)):
        Circle(2.68)
        Circle(2.12, mode=Mode.SUBTRACT)
    extrude(amount=0.24)
save_part(r_race.part, "Rotor_Bearing_Race_Dark", "dark_race", group="bearing")

# 7 gleaming steel bearing balls visible inside the race groove!
with BuildPart() as balls:
    for k in range(7):
        ang = k * (2.0 * math.pi / 7.0)
        with Locations((2.40 * math.cos(ang), 2.40 * math.sin(ang), Z_HUB_BOT + 1.18)):
            Sphere(0.24)
save_part(balls.part, "Rotor_Bearing_Balls", "polished_steel", group="bearing")

# Large proud slotted rotor center retaining screw!
add_slotted_screw(0.0, 0.0, Z_HUB_BOT + 1.38, "Rotor_Center_Screw", head_r=1.88, head_h=0.52, slot_w=0.34, slot_rot=-28.0, group="rotor_screw")

# Skeletonized 3-Spoke Brushed Rotor Frame (full 360° central collar + 3 crisp spokes + right-half crescent!)
with BuildPart() as rot_frame:
    with BuildSketch(Plane.XY.offset(Z_ROTOR_BOT)):
        # Outer crescent band spanning right half (-104° to +104°)
        Polygon(*make_sector_arc_sketch(9.65, 11.45, -104, 104, 56), align=None)
        # Full 360° central collar ring matching HeroTmiNh35a.png!
        Circle(4.92)
        Circle(3.72, mode=Mode.SUBTRACT)
        # 3 crisp radial spokes connecting collar to heavy crescent rim!
        for deg in [-78, 2, 82]:
            rad = math.radians(deg)
            with Locations((7.35 * math.cos(rad), 7.35 * math.sin(rad))):
                Rectangle(5.35, 1.50, rotation=deg)
    extrude(amount=H_ROTOR_ARM)
    # Subtle chamfer on top edges of skeletonized rotor!
    c_edges = [e for e in rot_frame.edges() if abs(e.bounding_box().min.Z - Z_ROTOR_TOP) < 0.01 and abs(e.bounding_box().max.Z - Z_ROTOR_TOP) < 0.01]
    if c_edges:
        try:
            chamfer(c_edges, length=0.09)
        except Exception:
            pass
save_part(rot_frame.part, "Automatic_Rotor_Skeleton", "brushed_steel_rotor", group="rotor", uv_mode="radial")

# Heavy Stepped Outer Tungsten/Steel Counterweight Arc (distinct radially brushed rim matching HeroTmiNh35a.png!)
with BuildPart() as rot_rim:
    with BuildSketch(Plane.XY.offset(Z_ROTOR_BOT - 0.14)):
        Polygon(*make_sector_arc_sketch(11.35, 13.48, -100, 100, 64), align=None)
    extrude(amount=H_ROTOR_RIM)
    c_edges = [e for e in rot_rim.edges() if abs(e.bounding_box().min.Z - (Z_ROTOR_BOT + H_ROTOR_RIM - 0.14)) < 0.01]
    if c_edges:
        try:
            chamfer(c_edges, length=0.14)
        except Exception:
            pass
save_part(rot_rim.part, "Automatic_Rotor_Counterweight", "sunburst_steel_dark", group="rotor", uv_mode="radial")

# ==============================================================================
# 7. WINDING STEM & REAL 18-FLUTE KNURLED STEEL CROWN at 3 o'clock (+X), Z = H_MAIN * 0.52!
# ==============================================================================
Z_STEM = H_MAIN * 0.52
with BuildPart() as st:
    with BuildSketch(Plane.YZ.offset(R_PLATE - 2.6)):
        with Locations((0, Z_STEM)):
            Circle(0.62)
    extrude(amount=6.0)
save_part(st.part, "Winding_Stem", "polished_steel", group="stem")

crown_gear = make_gear(2.58, 2.26, 2.62, n_teeth=18, bore_r=0.42)
crown = crown_gear.moved(Location((R_PLATE + 2.85, 0, Z_STEM), (0, 90, 0)))
save_part(crown, "Winding_Crown_Fluted", "polished_steel", group="crown")

# Write manifest
manifest_path = os.path.join(OUT_DIR, "manifest.json")
with open(manifest_path, "w") as f:
    json.dump(manifest, f, indent=2)

print(f"Exported NH35A v4: {len(manifest)} individually named STL parts + manifest.json")

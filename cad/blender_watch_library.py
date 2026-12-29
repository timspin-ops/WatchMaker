"""
WatchBench — Shared Parametric Horology Micro-Part & Blender PBR Material Library
Reuses genuinely identical parts across movement families to keep total iOS USDZ bundle size tiny (~15-25 MB for all 35 calibers).

Shared Family Bases Planned:
  1. eta-6497-1      -> shared w/ seagull-st3600 (6498-1 gets rotated 6h train)  [DONE: eta-6497-1.usdz]
  2. tmi-nh35a       -> shared w/ nh36a (+day), nh34a (+GMT), 4r36, 6r15, 7s26, 7s36, 6309, orient-f6922
  3. eta-2824-sw200  -> shared w/ pt5000, eta-2836-2 (+day)
  4. eta-2892-a2     -> shared w/ eta-2893-2 (+GMT), soprod-m100 (own base internals)
  5. miyota-8215     -> shared w/ miyota-8205 (+day), miyota-8315 (+hacking)
  6. miyota-9015     -> shared w/ miyota-9039 (no-date), miyota-9075 (+flyer GMT)
  7. valjoux-7750    -> shared w/ sellita-sw500
  8. seagull-st1901  -> bespoke 7-pillar column-wheel chronograph
  9. valjoux-72      -> bespoke 9-pillar column-wheel 3-register chronograph
 10. omega-565       -> bespoke rose-copper pull-crown quick-set auto
"""

import math
from dataclasses import dataclass
from typing import Tuple


@dataclass(frozen=True)
class HorologyFinish:
    name: str
    rgb: Tuple[float, float, float]
    metallic: float = 1.0
    roughness: float = 0.20
    pattern: str | None = None  # "geneva" | "perlage" | "sunburst" | None


# Canonical PBR Horology Materials shared by ALL Blender 5.3+ Cycles exports
SHARED_FINISHES = {
    "rhodium_geneva": HorologyFinish("RhodiumGeneva", (0.76, 0.79, 0.84), 1.0, 0.22, "geneva"),
    "nickel_perlage": HorologyFinish("NickelPerlage", (0.68, 0.64, 0.56), 1.0, 0.28, "perlage"),
    "brushed_steel":  HorologyFinish("BrushedSteel",  (0.82, 0.85, 0.90), 1.0, 0.18, None),
    "yellow_gold":    HorologyFinish("YellowGold18k", (0.96, 0.72, 0.20), 1.0, 0.17, None),
    "rose_copper":    HorologyFinish("RoseCopper",    (0.88, 0.42, 0.18), 1.0, 0.22, None),
    "heat_blued":     HorologyFinish("HeatBluedSteel",(0.04, 0.20, 0.86), 1.0, 0.14, None),
    "matte_polymer":  HorologyFinish("MattePolymer",  (0.14, 0.15, 0.17), 0.0, 0.55, None),
}

# Family -> Base USDZ mapping (only truly shared mechanical architectures!)
CALIBER_FAMILY_MAP = {
    "eta-6497-1": "eta-6497-1",
    "seagull-st3600": "eta-6497-1",
    "eta-6498-1": "eta-6498-1",
    "eta-7001": "eta-7001",
    "as-1130": "as-1130",
    "tmi-nh35a": "tmi-nh35a",
    "tmi-nh36a": "tmi-nh35a",
    "tmi-nh34a": "tmi-nh35a",
    "seiko-4r36": "tmi-nh35a",
    "seiko-6r15": "tmi-nh35a",
    "seiko-7s26": "tmi-nh35a",
    "seiko-7s36": "tmi-nh35a",
    "seiko-6309": "tmi-nh35a",
    "orient-f6922": "tmi-nh35a",
    "eta-2824-sw200": "eta-2824-sw200",
    "eta-2836-2": "eta-2824-sw200",
    "pt5000": "eta-2824-sw200",
    "eta-2892-a2": "eta-2892-a2",
    "eta-2893-2": "eta-2892-a2",
    "miyota-8215": "miyota-8215",
    "miyota-8205": "miyota-8215",
    "miyota-8315": "miyota-8215",
    "miyota-9015": "miyota-9015",
    "miyota-9039": "miyota-9015",
    "miyota-9075": "miyota-9015",
    "valjoux-7750": "valjoux-7750",
    "sellita-sw500": "valjoux-7750",
    "eta-2894-2": "eta-2894-2",
    "seagull-st1901": "seagull-st1901",
    "landeron-48": "landeron-48",
    "valjoux-72": "valjoux-72",
    "omega-565": "omega-565",
    "vostok-2416b": "vostok-2416b",
    "ronda-r150": "ronda-r150",
    "soprod-m100": "soprod-m100",
}


def build_gear_profile_xy(outer_r: float, root_r: float, n_teeth: int):
    """Generates fine watchmaker trapezoidal gear tooth XY coordinates."""
    pts = []
    step = 2.0 * math.pi / n_teeth
    for i in range(n_teeth):
        a0 = i * step
        pts.append((root_r * math.cos(a0), root_r * math.sin(a0)))
        pts.append((root_r * math.cos(a0 + step * 0.22), root_r * math.sin(a0 + step * 0.22)))
        pts.append((outer_r * math.cos(a0 + step * 0.34), outer_r * math.sin(a0 + step * 0.34)))
        pts.append((outer_r * math.cos(a0 + step * 0.56), outer_r * math.sin(a0 + step * 0.56)))
        pts.append((root_r * math.cos(a0 + step * 0.68), root_r * math.sin(a0 + step * 0.68)))
    return pts


def apply_calibrated_blender_studio(bpy_mod, Vector_cls, meshes, samples=64):
    """
    Shared Blender 5.3+ Cycles lighting & camera setup using exact 1/r^2 macro distance calibration
    (prevents clipping past the default 0.1 m near-plane and prevents whiteout overexposure).
    """
    scene = bpy_mod.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.use_denoising = False
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = 0.05

    all_pts = [o.matrix_world @ Vector_cls(c) for o in meshes for c in o.bound_box]
    min_v = Vector_cls((min(p.x for p in all_pts), min(p.y for p in all_pts), min(p.z for p in all_pts)))
    max_v = Vector_cls((max(p.x for p in all_pts), max(p.y for p in all_pts), max(p.z for p in all_pts)))
    center = (min_v + max_v) * 0.5
    span = max(max_v.x - min_v.x, max_v.y - min_v.y)

    for o in list(bpy_mod.data.objects):
        if o.type in ('LIGHT', 'CAMERA'):
            bpy_mod.data.objects.remove(o, do_unlink=True)

    def _area(name, offset, energy, size, color):
        ld = bpy_mod.data.lights.new(name=name, type='AREA')
        ld.energy = energy
        ld.size = size
        ld.color = color
        lo = bpy_mod.data.objects.new(name, ld)
        bpy_mod.context.collection.objects.link(lo)
        lo.location = center + Vector_cls(offset)
        lo.rotation_euler = (center - lo.location).to_track_quat('-Z', 'Y').to_euler()

    _area("KeySoftbox",  (span * 1.1, -span * 0.9, span * 1.8), 0.16, span * 2.0, (1.0, 0.96, 0.90))
    _area("FillSoftbox", (-span * 1.3, span * 0.8, span * 1.6), 0.10, span * 2.2, (0.86, 0.92, 1.0))
    _area("RimStrip",    (0.0, span * 1.4, span * 0.85),        0.13, span * 1.6, (1.0, 0.93, 0.80))

    cd = bpy_mod.data.cameras.new("MacroCam")
    cd.lens = 55.0
    cd.clip_start = 0.0005
    cd.clip_end = 10.0
    cd.dof.use_dof = False
    co = bpy_mod.data.objects.new("MacroCam", cd)
    bpy_mod.context.collection.objects.link(co)
    co.location = center + Vector_cls((span * 0.16, -span * 0.72, span * 2.05))
    co.rotation_euler = (center - co.location).to_track_quat('-Z', 'Y').to_euler()
    scene.camera = co
    return center, span

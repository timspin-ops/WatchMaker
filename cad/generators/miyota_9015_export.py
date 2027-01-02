"""
Reproducible Blender 5.3 exporter for Citizen / Miyota 9015 (Ø26.00 mm × 3.90 mm) -> miyota-9015.glb.

Optional --render-dir outputs three orthographic inspection PNGs:
  1. top_no_rotor.png      (movement side looking -Y with oscillating weight hidden)
  2. dial_side.png         (dial side looking +Y)
  3. cross_section_3h9h.png (horizontal cutaway along 3h-9h X axis)

Run with Blender 5.3:
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" --background --python cad/generators/miyota_9015_export.py -- [--parts-dir DIR] [--glb-out PATH] [--render-dir DIR]
"""
import argparse
import json
import math
import os
import sys

import bpy

DEFAULT_PARTS_DIR = r"C:\Users\timsp\.gemini\antigravity\brain\96b9f9cf-10ba-44e0-8bf6-79b254308c7c\scratch\miyota9015_stls"
DEFAULT_GLB_OUT = r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\miyota-9015.glb"
DIA_M = 0.0260

SOLID_MATS = {
    "perlage_nickel": ("PerlageNickel", (0.60, 0.62, 0.66, 1), 0.88, 0.36),
    "brushed_steel": ("BrushedSteel", (0.66, 0.68, 0.72, 1), 0.90, 0.30),
    "brushed_steel_alt": ("BrushedSteelAlt", (0.58, 0.61, 0.66, 1), 0.90, 0.30),
    "brushed_steel_cock": ("BrushedSteelCock", (0.72, 0.74, 0.78, 1), 0.92, 0.28),
    "brushed_steel_rotor": ("BrushedSteelRotor", (0.66, 0.68, 0.72, 1), 0.90, 0.28),
    "sunburst_steel": ("SunburstSteel", (0.68, 0.70, 0.74, 1), 0.92, 0.26),
    "sunburst_steel_bright": ("SunburstSteelBright", (0.78, 0.80, 0.84, 1), 0.92, 0.24),
    "sunburst_steel_dark": ("SunburstSteelDark", (0.24, 0.26, 0.30, 1), 0.88, 0.34),
    "polished_steel": ("PolishedSteel", (0.74, 0.76, 0.80, 1), 0.96, 0.16),
    "dark_slot": ("DarkOxidizedSlot", (0.02, 0.025, 0.035, 1), 0.30, 0.68),
    "dark_race": ("DarkBearingRace", (0.06, 0.07, 0.09, 1), 0.60, 0.44),
    "warm_gold": ("YellowGold18k", (0.82, 0.58, 0.15, 1), 0.95, 0.20),
    "warm_brass": ("BrushedBrass", (0.66, 0.42, 0.13, 1), 0.92, 0.26),
    "blued_steel": ("HeatBluedSteel", (0.02, 0.11, 0.58, 1), 0.92, 0.18),
    "ruby_jewel": ("SyntheticRuby", (0.52, 0.008, 0.11, 1), 0.06, 0.12),
    "dial_face": ("WatchDialFace", (0.09, 0.11, 0.15, 1), 0.35, 0.36),
    "date_ring": ("PrintedDateRing", (0.94, 0.93, 0.90, 1), 0.05, 0.42),
}


def assign_uvs(obj, uv_mode="planar"):
    mesh = obj.data
    if not mesh.uv_layers:
        mesh.uv_layers.new(name="UVMap")
    uv_layer = mesh.uv_layers.active.data
    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    cx, cy, scale_m = 0.0, 0.0, DIA_M
    if uv_mode == "radial" and xs and ys and abs(max(xs) - min(xs)) < DIA_M * 0.72:
        cx = (min(xs) + max(xs)) * 0.5
        cy = (min(ys) + max(ys)) * 0.5
        scale_m = max(max(xs) - min(xs), max(ys) - min(ys), 0.001) * 1.05
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            v = mesh.vertices[mesh.loops[li].vertex_index].co
            if uv_mode == "dial_uv":
                uv_layer[li].uv = (0.5 - v.x / DIA_M, 0.5 + v.y / DIA_M)
            else:
                uv_layer[li].uv = ((v.x - cx) / scale_m + 0.5, (v.y - cy) / scale_m + 0.5)


def setup_render_scene():
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x = 1024
    sc.render.resolution_y = 1024
    sc.render.image_settings.file_format = "PNG"
    world = bpy.data.worlds.new("W")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.09, 0.11, 0.14, 1.0)
        bg.inputs[1].default_value = 0.85

    def add_sun(name, rot_euler, energy):
        ld = bpy.data.lights.new(name, "SUN")
        ld.energy = energy
        lo = bpy.data.objects.new(name, ld)
        lo.rotation_euler = rot_euler
        sc.collection.objects.link(lo)

    add_sun("KeyLight", (0.55, 0.35, 0.4), 3.0)
    add_sun("FillLight", (-0.65, -0.45, 0.2), 1.6)
    add_sun("BottomLight", (math.pi - 0.5, 0.35, 0.0), 2.8)


def render_ortho_views(objs, render_dir):
    os.makedirs(render_dir, exist_ok=True)
    setup_render_scene()
    sc = bpy.context.scene
    cam_d = bpy.data.cameras.new("OrthoCam")
    cam_d.type = "ORTHO"
    cam_d.clip_start = 0.001
    cam_d.clip_end = 1.0
    cam = bpy.data.objects.new("OrthoCam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    rotor_keys = ("oscillating_weight", "rotor_bearing", "rotor_center_screw")
    # 1. Top view (movement side, +Z in Blender pre-export) WITHOUT rotor
    for o in objs:
        lo = o.name.lower()
        o.hide_render = any(k in lo for k in rotor_keys)
    cam_d.ortho_scale = 0.036
    cam.location = (-0.002, 0.0, 0.045)
    cam.rotation_euler = (0.0, 0.0, 0.0)
    sc.render.filepath = os.path.join(render_dir, "top_no_rotor.png")
    bpy.ops.render.render(write_still=True)

    # 1b. Top view WITH scalloped rotor & 3-screw hub
    for o in objs:
        o.hide_render = False
    sc.render.filepath = os.path.join(render_dir, "top_with_rotor.png")
    bpy.ops.render.render(write_still=True)

    # 2. Dial side (-Z looking up at +Z) — show all including dial & hands
    cam_d.ortho_scale = 0.036
    cam.location = (-0.002, 0.0, -0.045)
    cam.rotation_euler = (math.pi, 0.0, 0.0)
    sc.render.filepath = os.path.join(render_dir, "dial_side.png")
    bpy.ops.render.render(write_still=True)

    # 3. 3h-9h cross section (side ortho along +Y looking at XZ plane, clipping Y < 0)
    cam_d.ortho_scale = 0.038
    cam_d.clip_start = 0.030
    cam_d.clip_end = 0.080
    cam.location = (-0.003, -0.030, 0.0005)
    cam.rotation_euler = (math.pi * 0.5, 0.0, 0.0)
    sc.render.filepath = os.path.join(render_dir, "cross_section_3h9h.png")
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED 4 ortho views -> {render_dir}")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--parts-dir", default=DEFAULT_PARTS_DIR)
    parser.add_argument("--glb-out", default=DEFAULT_GLB_OUT)
    parser.add_argument("--render-dir", default="")
    args = parser.parse_args(argv)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = {}
    for k, (mname, rgba, met, rgh) in SOLID_MATS.items():
        m = bpy.data.materials.new(mname)
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = rgba
        b.inputs["Metallic"].default_value = met
        b.inputs["Roughness"].default_value = rgh
        mats[k] = m

    manifest = json.load(open(os.path.join(args.parts_dir, "manifest.json"), "r"))
    objs = []
    for entry in manifest:
        before = set(bpy.data.objects)
        bpy.ops.wm.stl_import(filepath=entry["stl"], global_scale=0.001)
        added = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
        if not added:
            continue
        obj = added[0]
        obj.name = entry["name"]
        obj.data.name = entry["name"]
        obj.data.materials.clear()
        obj.data.materials.append(mats.get(entry["material"], mats["brushed_steel"]))
        assign_uvs(obj, entry.get("uv_mode", "planar"))
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.shade_smooth()
        mod = obj.modifiers.new(name="EdgeSplit", type="EDGE_SPLIT")
        mod.split_angle = math.radians(34.0)
        mod.use_edge_angle = True
        bpy.ops.object.modifier_apply(modifier="EdgeSplit")
        objs.append(obj)

    os.makedirs(os.path.dirname(args.glb_out), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(
        filepath=args.glb_out,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
        export_image_format="AUTO",
    )
    print(f"EXPORTED {args.glb_out}: {os.path.getsize(args.glb_out):,} bytes ({len(objs)} parts)")

    if args.render_dir:
        render_ortho_views(objs, args.render_dir)


if __name__ == "__main__":
    main()

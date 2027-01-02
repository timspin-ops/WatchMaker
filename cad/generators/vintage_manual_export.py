"""Shared Blender 5.3 exporter + orthographic preview renderer for vintage manual watches.

Usage:
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" --background --python cad/generators/vintage_manual_export.py -- --parts-dir DIR --out-glb PATH --dia-mm MM [--render-png PATH]
"""
import argparse
import bpy
import json
import math
import os
import sys

SOLID_MATS = {
    "perlage_nickel":     ("PerlageNickel",     (0.62, 0.64, 0.68, 1.0), 0.88, 0.34),
    "rose_copper":        ("OmegaRoseCopper",   (0.76, 0.44, 0.30, 1.0), 0.90, 0.28),
    "rose_copper_alt":    ("OmegaRoseCopperAlt",(0.70, 0.39, 0.26, 1.0), 0.90, 0.30),
    "rose_copper_cock":   ("OmegaRoseCopperCk", (0.81, 0.49, 0.34, 1.0), 0.92, 0.26),
    "brushed_steel":      ("BrushedSteel",      (0.66, 0.68, 0.72, 1.0), 0.90, 0.30),
    "brushed_steel_alt":  ("BrushedSteelAlt",   (0.58, 0.61, 0.66, 1.0), 0.90, 0.30),
    "brushed_steel_cock": ("BrushedSteelCock",  (0.72, 0.74, 0.78, 1.0), 0.92, 0.28),
    "sunburst_steel":     ("SunburstSteel",     (0.68, 0.70, 0.74, 1.0), 0.92, 0.26),
    "polished_steel":     ("PolishedSteel",     (0.76, 0.78, 0.82, 1.0), 0.96, 0.16),
    "dark_slot":          ("DarkOxidizedSlot",  (0.02, 0.025, 0.035, 1.0), 0.30, 0.68),
    "dark_race":          ("DarkBearingRace",   (0.06, 0.07, 0.09, 1.0), 0.60, 0.44),
    "warm_gold":          ("YellowGold18k",     (0.82, 0.58, 0.15, 1.0), 0.95, 0.20),
    "warm_brass":         ("BrushedBrass",      (0.66, 0.42, 0.13, 1.0), 0.92, 0.26),
    "gilt_gold":          ("GiltGoldBridge",    (0.86, 0.68, 0.28, 1.0), 0.90, 0.28),
    "gilt_gold_alt":      ("GiltGoldAlt",       (0.80, 0.60, 0.22, 1.0), 0.90, 0.30),
    "blued_steel":        ("HeatBluedSteel",    (0.03, 0.13, 0.62, 1.0), 0.92, 0.18),
    "ruby_jewel":         ("SyntheticRuby",     (0.55, 0.01, 0.12, 1.0), 0.06, 0.12),
    "dial_face":          ("WatchDialFace",     (0.92, 0.90, 0.85, 1.0), 0.10, 0.42),
}


def assign_uvs(obj, dia_m, uv_mode="planar"):
    mesh = obj.data
    if not mesh.uv_layers:
        mesh.uv_layers.new(name="UVMap")
    uv_layer = mesh.uv_layers.active.data
    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    cx, cy, scale_m = 0.0, 0.0, dia_m
    if uv_mode == "radial" and xs and ys and abs(max(xs) - min(xs)) < dia_m * 0.72:
        cx = (min(xs) + max(xs)) * 0.5
        cy = (min(ys) + max(ys)) * 0.5
        scale_m = max(max(xs) - min(xs), max(ys) - min(ys), 0.001) * 1.05
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            v = mesh.vertices[mesh.loops[li].vertex_index].co
            if uv_mode == "dial_uv":
                uv_layer[li].uv = (0.5 - v.x / dia_m, 0.5 + v.y / dia_m)
            else:
                uv_layer[li].uv = ((v.x - cx) / scale_m + 0.5, (v.y - cy) / scale_m + 0.5)


argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--parts-dir", required=True)
ap.add_argument("--out-glb", required=True)
ap.add_argument("--dia-mm", type=float, required=True)
ap.add_argument("--render-png", default=None)
args = ap.parse_args(argv)

dia_m = args.dia_mm * 0.001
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

with open(os.path.join(args.parts_dir, "manifest.json"), "r", encoding="utf-8") as f:
    manifest = json.load(f)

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
    assign_uvs(obj, dia_m, entry.get("uv_mode", "planar"))
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.shade_smooth()
    mod = obj.modifiers.new(name="EdgeSplit", type="EDGE_SPLIT")
    mod.split_angle = math.radians(34.0)
    mod.use_edge_angle = True
    bpy.ops.object.modifier_apply(modifier="EdgeSplit")
    objs.append(obj)

bpy.ops.object.select_all(action="DESELECT")
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.export_scene.gltf(
    filepath=args.out_glb,
    export_format="GLB",
    use_selection=True,
    export_yup=True,
    export_apply=True,
    export_texcoords=True,
    export_normals=True,
    export_materials="EXPORT",
    export_image_format="AUTO",
)
print(f"EXPORTED {args.out_glb}: {os.path.getsize(args.out_glb):,} bytes ({len(objs)} meshes)")

if args.render_png:
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 900
    scene.render.resolution_y = 900
    # Soft studio world + directional key light for crisp metallic contrast
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.14, 0.18, 0.16, 1.0)
    bg.inputs["Strength"].default_value = 1.6
    key_data = bpy.data.lights.new("KeyLight", type="AREA")
    key_data.energy = 60.0 * (dia_m / 0.03) ** 2
    key_data.size = dia_m * 1.5
    key_obj = bpy.data.objects.new("KeyLight", key_data)
    scene.collection.objects.link(key_obj)
    key_obj.location = (dia_m * 0.9, -dia_m * 0.7, dia_m * 1.4)
    key_obj.rotation_euler = (math.radians(32), math.radians(28), 0.0)
    fill_data = bpy.data.lights.new("FillLight", type="AREA")
    fill_data.energy = 28.0 * (dia_m / 0.03) ** 2
    fill_data.size = dia_m * 2.0
    fill_obj = bpy.data.objects.new("FillLight", fill_data)
    scene.collection.objects.link(fill_obj)
    fill_obj.location = (-dia_m * 1.0, dia_m * 0.8, dia_m * 1.1)
    fill_obj.rotation_euler = (math.radians(-30), math.radians(-35), 0.0)
    cam_data = bpy.data.cameras.new("OrthoCam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = dia_m * 1.28
    cam_obj = bpy.data.objects.new("OrthoCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    # Movement-side top view
    cam_obj.location = (0.0, 0.0, 0.06)
    cam_obj.rotation_euler = (0.0, 0.0, 0.0)
    scene.render.filepath = args.render_png
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {args.render_png}")

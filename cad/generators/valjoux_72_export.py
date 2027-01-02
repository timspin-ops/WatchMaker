"""Standalone Blender 5.3 exporter for Valjoux 72 STLs -> valjoux-72.glb (+ optional ortho renders).

Usage:
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" --background --python cad/generators/valjoux_72_export.py -- [--parts-dir DIR] [--out-glb PATH] [--render-dir DIR]
"""
import argparse
import bpy
import json
import math
import os
import sys

DEFAULT_PARTS_DIR = r"C:\Users\timsp\.gemini\antigravity\brain\b20fbcdd-d67d-42e7-970e-1b41c87bfe34\scratch\valjoux72_stls"
DEFAULT_OUT_GLB = r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\valjoux-72.glb"
DIA_M = 0.0295  # 29.50 mm (secondary-source nominal, unverified)

SOLID_MATS = {
    "perlage_nickel":     ("PerlageNickel",     (0.60, 0.62, 0.66, 1.0), 0.88, 0.36),
    "brushed_steel":      ("BrushedSteel",      (0.66, 0.68, 0.72, 1.0), 0.90, 0.30),
    "brushed_steel_alt":  ("BrushedSteelAlt",   (0.58, 0.61, 0.66, 1.0), 0.90, 0.30),
    "brushed_steel_cock": ("BrushedSteelCock",  (0.72, 0.74, 0.78, 1.0), 0.92, 0.28),
    "sunburst_steel":     ("SunburstSteel",     (0.68, 0.70, 0.74, 1.0), 0.92, 0.26),
    "polished_steel":     ("PolishedSteel",     (0.74, 0.76, 0.80, 1.0), 0.96, 0.16),
    "dark_slot":          ("DarkOxidizedSlot",  (0.02, 0.025, 0.035, 1.0), 0.30, 0.68),
    "dark_race":          ("DarkBearingRace",   (0.06, 0.07, 0.09, 1.0), 0.60, 0.44),
    "warm_gold":          ("YellowGold18k",     (0.82, 0.58, 0.15, 1.0), 0.95, 0.20),
    "warm_brass":         ("BrushedBrass",      (0.66, 0.42, 0.13, 1.0), 0.92, 0.26),
    "gilt_gold":          ("GiltGoldBridge",    (0.86, 0.68, 0.28, 1.0), 0.90, 0.28),
    "blued_steel":        ("HeatBluedSteel",    (0.02, 0.11, 0.58, 1.0), 0.92, 0.18),
    "ruby_jewel":         ("SyntheticRuby",     (0.52, 0.008, 0.11, 1.0), 0.06, 0.12),
    "dial_face":          ("WatchDialFace",     (0.09, 0.11, 0.15, 1.0), 0.35, 0.36),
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


def render_ortho_views(render_dir, objs):
    """Renders movement top, dial side, and 3h-9h cross-section ortho views via Workbench."""
    os.makedirs(render_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_cavity = True
    scene.display.shading.show_object_outline = True
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 1200
    scene.render.image_settings.file_format = "PNG"
    scene.world = bpy.data.worlds.new("W")
    scene.world.color = (0.14, 0.15, 0.18)

    cam_data = bpy.data.cameras.new("OrthoCam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 0.044
    cam_data.clip_start = 0.0005
    cam_data.clip_end = 1.0
    cam = bpy.data.objects.new("OrthoCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    # 1. Movement top (+Z looking down)
    cam.location = (-0.0028, 0.0, 0.08)
    cam.rotation_euler = (0.0, 0.0, 0.0)
    scene.render.filepath = os.path.join(render_dir, "valjoux72_movement_top.png")
    bpy.ops.render.render(write_still=True)

    # 2. Dial side (-Z looking up)
    cam.location = (-0.0028, 0.0, -0.08)
    cam.rotation_euler = (math.pi, 0.0, 0.0)
    scene.render.filepath = os.path.join(render_dir, "valjoux72_dial_side.png")
    bpy.ops.render.render(write_still=True)

    # 3. Cross-section 3h-9h (Y = 0 plane, looking from -Y toward +Y with clip_start slicing front half)
    cam_data.ortho_scale = 0.044
    cam.location = (-0.0028, -0.04, 0.0024)
    cam.rotation_euler = (math.pi * 0.5, 0.0, 0.0)
    cam_data.clip_start = 0.04  # Cuts right through Y = 0.000 (3h-9h center axis!)
    scene.render.filepath = os.path.join(render_dir, "valjoux72_cross_section_3h_9h.png")
    bpy.ops.render.render(write_still=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--parts-dir", default=DEFAULT_PARTS_DIR)
    ap.add_argument("--out-glb", default=DEFAULT_OUT_GLB)
    ap.add_argument("--render-dir", default=None)
    args = ap.parse_args(argv)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = {}
    for k, (mname, rgba, met, rgh) in SOLID_MATS.items():
        m = bpy.data.materials.new(mname)
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = rgba
        b.inputs["Metallic"].default_value = met
        b.inputs["Roughness"].default_value = rgh
        m.diffuse_color = rgba
        m.metallic = met
        m.roughness = rgh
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

    if args.render_dir:
        render_ortho_views(args.render_dir, objs)
        print(f"RENDERED ORTHO VIEWS -> {args.render_dir}")


if __name__ == "__main__":
    main()

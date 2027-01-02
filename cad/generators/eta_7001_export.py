"""
Reproducible Blender 5.3 exporter for ETA / Peseux 7001 GLB (Ø23.30 x 2.50 mm extra-flat manual wind).

Usage:
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" --background ^
      --python cad/generators/eta_7001_export.py -- [--parts-dir DIR] [--out-glb PATH] [--render-dir DIR]
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

DEFAULT_PARTS_DIR = r"C:\Users\timsp\.gemini\antigravity\brain\b20fbcdd-d67d-42e7-970e-1b41c87bfe34\scratch\eta7001_stls"
DEFAULT_OUT_GLB = r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\eta-7001.glb"
DIA_M = 0.0233

SOLID_MATS = {
    "perlage_nickel":     ("PerlageNickel",    (0.60, 0.62, 0.66, 1.0), 0.88, 0.36),
    "brushed_steel":      ("BrushedSteel",     (0.66, 0.68, 0.72, 1.0), 0.90, 0.30),
    "brushed_steel_alt":  ("BrushedSteelAlt",  (0.58, 0.61, 0.66, 1.0), 0.90, 0.30),
    "brushed_steel_cock": ("BrushedSteelCock", (0.72, 0.74, 0.78, 1.0), 0.92, 0.28),
    "sunburst_steel":     ("SunburstSteel",    (0.68, 0.70, 0.74, 1.0), 0.92, 0.26),
    "polished_steel":     ("PolishedSteel",    (0.76, 0.78, 0.82, 1.0), 0.96, 0.16),
    "dark_slot":          ("DarkOxidizedSlot", (0.02, 0.025, 0.035, 1.0), 0.30, 0.68),
    "dark_race":          ("DarkBearingRace",  (0.06, 0.07, 0.09, 1.0), 0.60, 0.44),
    "warm_gold":          ("YellowGold18k",    (0.82, 0.58, 0.15, 1.0), 0.95, 0.20),
    "warm_brass":         ("BrushedBrass",     (0.66, 0.42, 0.13, 1.0), 0.92, 0.26),
    "blued_steel":        ("HeatBluedSteel",   (0.02, 0.11, 0.58, 1.0), 0.92, 0.18),
    "ruby_jewel":         ("SyntheticRuby",    (0.32, 0.006, 0.055, 1.0), 0.06, 0.08),
    "dial_face":          ("WatchDialFace",    (0.11, 0.10, 0.08, 1.0), 0.32, 0.36),
}


def parse_args():
    parts_dir = DEFAULT_PARTS_DIR
    out_glb = DEFAULT_OUT_GLB
    render_dir = None
    if "--" in sys.argv:
        argv = sys.argv[sys.argv.index("--") + 1:]
        i = 0
        while i < len(argv):
            if argv[i] == "--parts-dir" and i + 1 < len(argv):
                parts_dir = argv[i + 1]
                i += 2
            elif argv[i] == "--out-glb" and i + 1 < len(argv):
                out_glb = argv[i + 1]
                i += 2
            elif argv[i] == "--render-dir" and i + 1 < len(argv):
                render_dir = argv[i + 1]
                i += 2
            else:
                i += 1
    return parts_dir, out_glb, render_dir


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


def setup_render_lighting():
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 900
    scene.render.resolution_y = 680
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    if not scene.world:
        scene.world = bpy.data.worlds.new("World")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.14, 0.15, 0.18, 1.0)
        bg.inputs["Strength"].default_value = 0.85

    def add_light(name, loc, rot_euler, energy, size):
        ld = bpy.data.lights.new(name=name, type='AREA')
        ld.energy = energy
        ld.size = size
        lo = bpy.data.objects.new(name=name, object_data=ld)
        lo.location = loc
        lo.rotation_euler = rot_euler
        bpy.context.collection.objects.link(lo)

    add_light("KeyTop", (0.015, 0.015, 0.045), (0.3, -0.3, 0.0), 0.012, 0.04)
    add_light("FillBot", (-0.015, -0.015, -0.045), (math.pi - 0.3, 0.3, 0.0), 0.012, 0.04)
    add_light("RimSide", (0.035, -0.01, 0.012), (math.radians(75), 0.0, math.radians(105)), 0.008, 0.03)
    add_light("CrossFront", (-0.002, -0.045, 0.003), (math.radians(88), 0.0, 0.0), 0.025, 0.05)
    bpy.data.lights["CrossFront"].use_shadow = False


def render_ortho_views(render_dir, objs):
    os.makedirs(render_dir, exist_ok=True)
    setup_render_lighting()
    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new("OrthoCam")
    cam_data.type = 'ORTHO'
    cam_data.clip_start = 0.0001
    cam_data.clip_end = 1.0
    cam_obj = bpy.data.objects.new("OrthoCam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # 1. Movement Top (bridge side, looking -Z from +Z)
    cam_data.ortho_scale = 0.036
    cam_obj.location = (-0.001, 0.0, 0.03)
    cam_obj.rotation_euler = (0.0, 0.0, 0.0)
    scene.render.filepath = os.path.join(render_dir, "eta7001_top.png")
    bpy.ops.render.render(write_still=True)

    # 2. Dial Side (natural orientation: 12h UP, 6h small seconds DOWN, crown 3h RIGHT)
    cam_data.ortho_scale = 0.036
    cam_obj.location = (0.001, 0.0, -0.03)
    cam_obj.rotation_euler = (math.pi, 0.0, math.pi)
    scene.render.filepath = os.path.join(render_dir, "eta7001_dial_with_face.png")
    bpy.ops.render.render(write_still=True)

    dial_obj = bpy.data.objects.get("Watch_Dial_Face")
    if dial_obj:
        dial_obj.hide_render = True
    scene.render.filepath = os.path.join(render_dir, "eta7001_dial_bare.png")
    bpy.ops.render.render(write_still=True)
    if dial_obj:
        dial_obj.hide_render = False

    # 3. Cross-section 3h-9h (true slice along Y=0 using temporary camera clip_start!)
    cam_data.ortho_scale = 0.030
    cam_obj.location = (-0.002, -0.030, 0.0006)
    cam_obj.rotation_euler = (math.radians(90), 0.0, 0.0)
    cam_data.clip_start = 0.030
    scene.render.filepath = os.path.join(render_dir, "eta7001_cross_3h_9h.png")
    bpy.ops.render.render(write_still=True)
    cam_data.clip_start = 0.0001

    # 4. Full side elevation 3h-9h (no slice)
    cam_data.ortho_scale = 0.034
    cam_obj.location = (-0.002, -0.035, 0.0006)
    cam_obj.rotation_euler = (math.radians(90), 0.0, 0.0)
    scene.render.filepath = os.path.join(render_dir, "eta7001_side_3h_9h.png")
    bpy.ops.render.render(write_still=True)


def main():
    parts_dir, out_glb, render_dir = parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = {}
    for k, (mname, rgba, met, rgh) in SOLID_MATS.items():
        m = bpy.data.materials.new(mname)
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = met
        bsdf.inputs["Roughness"].default_value = rgh
        mats[k] = m

    manifest = json.load(open(os.path.join(parts_dir, "manifest.json"), "r", encoding="utf-8"))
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
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.shade_smooth()
        mod = obj.modifiers.new(name="EdgeSplit", type='EDGE_SPLIT')
        mod.split_angle = math.radians(34.0)
        mod.use_edge_angle = True
        bpy.ops.object.modifier_apply(modifier="EdgeSplit")
        objs.append(obj)

    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    os.makedirs(os.path.dirname(out_glb), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=out_glb,
        export_format='GLB',
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_texcoords=True,
        export_normals=True,
        export_materials='EXPORT',
        export_image_format='AUTO',
    )
    print(f"EXPORTED {out_glb}: {os.path.getsize(out_glb):,} bytes ({len(objs)} parts)")

    if render_dir:
        render_ortho_views(render_dir, objs)
        print(f"RENDERED ortho views to {render_dir}")


if __name__ == "__main__":
    main()

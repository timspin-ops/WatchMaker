"""
Standalone Reproducible Blender 5.3 Exporter & Ortho Renderer for Miyota 8215.

Usage:
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" --background --python cad/generators/miyota_8215_export.py -- [--parts-dir DIR] [--out-glb PATH] [--render-dir DIR]
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

DEFAULT_PARTS_DIR = r"C:\Users\timsp\.gemini\antigravity\brain\cb512f0c-996c-43e5-8efc-16e4e45c18a4\scratch\miyota8215_parts"
DEFAULT_OUT_GLB = r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\miyota-8215.glb"
DIA_MM = 26.00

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


def render_ortho_views(objs, render_dir):
    os.makedirs(render_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 1200
    scene.render.image_settings.file_format = "PNG"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_cavity = True
    scene.display.shading.show_object_outline = True
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new("World")
    scene.world.color = (0.12, 0.14, 0.17)

    cam_data = bpy.data.cameras.new("OrthoCam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 0.036
    cam_data.clip_start = 0.001
    cam_data.clip_end = 1.0
    cam = bpy.data.objects.new("OrthoCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    def point_cam(pos, target, up=(0, 1, 0), scale=0.036):
        cam.location = Vector(pos)
        cam_data.ortho_scale = scale
        direction = Vector(target) - Vector(pos)
        cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    # 1. Movement top (caseback view) WITH rotor hidden
    rotor_objs = [o for o in objs if any(k in o.name.lower() for k in ("oscillating_weight", "rotor_bearing", "rotor_center_screw"))]
    for o in rotor_objs:
        o.hide_render = True
    point_cam((-0.001, 0.0, 0.040), (-0.001, 0.0, 0.002), scale=0.035)
    scene.render.filepath = os.path.join(render_dir, "miyota8215_top_no_rotor.png")
    bpy.ops.render.render(write_still=True)

    # 2. Movement top WITH rotor visible
    for o in rotor_objs:
        o.hide_render = False
    point_cam((-0.001, 0.0, 0.040), (-0.001, 0.0, 0.002), scale=0.035)
    scene.render.filepath = os.path.join(render_dir, "miyota8215_top_with_rotor.png")
    bpy.ops.render.render(write_still=True)

    # 3. Dial side (looking up from -Z toward +Z)
    point_cam((-0.001, 0.0, -0.040), (-0.001, 0.0, 0.000), scale=0.035)
    scene.render.filepath = os.path.join(render_dir, "miyota8215_dial_side.png")
    bpy.ops.render.render(write_still=True)

    # 4. Cross-section / side profile 3H-9H (looking from -Y toward +Y with true slice plane at Y=0)
    scene.render.resolution_y = 600
    cam_data.ortho_scale = 0.038
    cam_data.clip_start = 0.040
    cam_data.clip_end = 0.12
    point_cam((-0.001, -0.040, 0.0018), (-0.001, 0.0, 0.0018), scale=0.038)
    scene.render.filepath = os.path.join(render_dir, "miyota8215_xsec_3h_9h.png")
    bpy.ops.render.render(write_still=True)


def main():
    parts_dir, out_glb, render_dir = parse_args()
    dia_m = DIA_MM * 0.001

    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = {}
    for k, (mname, rgba, met, rgh) in SOLID_MATS.items():
        m = bpy.data.materials.new(mname)
        m.use_nodes = True
        m.diffuse_color = rgba
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = rgba
        b.inputs["Metallic"].default_value = met
        b.inputs["Roughness"].default_value = rgh
        mats[k] = m

    with open(os.path.join(parts_dir, "manifest.json"), "r") as f:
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
        filepath=out_glb,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
        export_image_format="AUTO",
    )
    print(f"EXPORTED {out_glb}: {os.path.getsize(out_glb):,} bytes ({len(objs)} parts)")

    if render_dir:
        render_ortho_views(objs, render_dir)
        print(f"RENDERED ORTHO VIEWS -> {render_dir}")


if __name__ == "__main__":
    main()

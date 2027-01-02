"""Standalone Blender 5.3 exporter & optional ortho renderer for Omega Cal. 565.

Usage:
  blender --background --python cad/generators/omega_565_export.py -- \\
    --parts-dir <stl_dir> \\
    --out-glb PalletAndPinion/Resources/Web3D/omega-565.glb \\
    [--render-dir <png_dir>]
"""
import argparse
import json
import math
import os
import sys
import tempfile

import bpy
from mathutils import Vector


DIA_M = 27.90 * 0.001

SOLID_MATS = {
    "perlage_nickel": ("PerlageNickel", (0.60, 0.62, 0.66, 1), 0.88, 0.36),
    "brushed_steel": ("BrushedSteel", (0.66, 0.68, 0.72, 1), 0.90, 0.30),
    "sunburst_steel": ("SunburstSteel", (0.68, 0.70, 0.74, 1), 0.92, 0.26),
    "polished_steel": ("PolishedSteel", (0.74, 0.76, 0.80, 1), 0.96, 0.16),
    "dark_slot": ("DarkOxidizedSlot", (0.02, 0.025, 0.035, 1), 0.30, 0.68),
    "dark_race": ("DarkBearingRace", (0.06, 0.07, 0.09, 1), 0.60, 0.44),
    "warm_gold": ("YellowGold18k", (0.82, 0.58, 0.15, 1), 0.95, 0.20),
    "warm_brass": ("BrushedBrass", (0.66, 0.42, 0.13, 1), 0.92, 0.26),
    "rose_copper": ("RoseCopper", (0.84, 0.50, 0.34, 1), 0.90, 0.28),
    "red_reverser": ("RedTeflonReverser", (0.58, 0.09, 0.07, 1), 0.38, 0.34),
    "blued_steel": ("HeatBluedSteel", (0.02, 0.11, 0.58, 1), 0.92, 0.18),
    "ruby_jewel": ("SyntheticRuby", (0.52, 0.008, 0.11, 1), 0.06, 0.12),
    "dial_face": ("WatchDialFace", (0.09, 0.11, 0.15, 1), 0.35, 0.36),
    "date_ring": ("PrintedDateRing", (0.94, 0.93, 0.90, 1), 0.05, 0.42),
}


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--parts-dir", default=os.path.join(tempfile.gettempdir(), "watchmaker_omega_565_parts"))
    ap.add_argument("--out-glb", default=os.path.join("PalletAndPinion", "Resources", "Web3D", "omega-565.glb"))
    ap.add_argument("--render-dir", default="")
    return ap.parse_args(argv)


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
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'MATERIAL'
    scene.display.shading.show_object_outline = True
    scene.display.shading.object_outline_color = (0.08, 0.08, 0.10)
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 1024
    scene.render.image_settings.file_format = 'PNG'
    if not scene.world:
        scene.world = bpy.data.worlds.new("W")
    scene.world.color = (0.94, 0.94, 0.95)
    # Give each material a viewport diffuse_color matching Base Color
    for m in bpy.data.materials:
        b = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
        if b:
            m.diffuse_color = tuple(b.inputs["Base Color"].default_value)
            m.metallic = b.inputs["Metallic"].default_value
            m.roughness = b.inputs["Roughness"].default_value


def render_ortho_views(objs, render_dir):
    os.makedirs(render_dir, exist_ok=True)
    setup_render_scene()
    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new("OrthoCam")
    cam_data.type = 'ORTHO'
    cam_obj = bpy.data.objects.new("OrthoCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    def look_at(pos, target, up_z=False):
        cam_obj.location = Vector(pos)
        direction = Vector(target) - Vector(pos)
        rot_quat = direction.to_track_quat('-Z', 'Y' if not up_z else 'Z')
        cam_obj.rotation_euler = rot_quat.to_euler()

    rotor_names = {"Oscillating_Weight_Body", "Oscillating_Weight_Rim", "Rotor_Bearing_Hub", "Rotor_Gib_1451", "Rotor_Center_Screw_565", "Rotor_Center_Screw_565_Slot_Dark"}
    # 1. Movement top WITH rotor
    cam_data.ortho_scale = 0.038
    cam_data.clip_start = 0.001
    cam_data.clip_end = 1.000
    look_at((-0.002, 0.0, 0.05), (-0.002, 0.0, 0.002))
    scene.render.filepath = os.path.join(render_dir, "omega565_top_with_rotor.png")
    bpy.ops.render.render(write_still=True)

    # 2. Movement top WITHOUT rotor
    for o in objs:
        o.hide_render = o.name in rotor_names
    scene.render.filepath = os.path.join(render_dir, "omega565_top_no_rotor.png")
    bpy.ops.render.render(write_still=True)

    # 3. Dial side (show all, hide watch dial face & hands? Render dial side with dial/hands hidden to inspect keyless/calendar!)
    dial_hide = {"Watch_Dial_Face", "Hands_Hour", "Hands_Minute", "Hands_Seconds"}
    for o in objs:
        o.hide_render = o.name in dial_hide
    cam_data.ortho_scale = 0.038
    look_at((-0.002, 0.0, -0.05), (-0.002, 0.0, 0.001))
    scene.render.filepath = os.path.join(render_dir, "omega565_dial_side_open.png")
    bpy.ops.render.render(write_still=True)

    # 4. Cross-section 3H-9H (slice at Y = 0 in Blender using camera clip_start!)
    for o in objs:
        o.hide_render = False
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 640
    cam_data.ortho_scale = 0.042
    cam_data.clip_start = 0.050  # camera at Y = -0.050 -> slices right at Y = 0.000!
    cam_data.clip_end = 0.200
    look_at((-0.003, -0.050, 0.0022), (-0.003, 0.0, 0.0022))
    scene.render.filepath = os.path.join(render_dir, "omega565_cross_section_3h9h.png")
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED 4 ORTHO VIEWS -> {render_dir}")


def main():
    args = parse_args()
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

    manifest_path = os.path.join(args.parts_dir, "manifest.json")
    manifest = json.load(open(manifest_path, "r"))
    objs = []
    for entry in manifest:
        before = set(bpy.data.objects)
        bpy.ops.wm.stl_import(filepath=entry["stl"], global_scale=0.001)
        added = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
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

    out_glb = os.path.abspath(args.out_glb)
    os.makedirs(os.path.dirname(out_glb), exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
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
    print(f"EXPORTED {os.path.basename(out_glb)} (standalone v9): {os.path.getsize(out_glb):,} bytes ({len(objs)} parts)")

    if args.render_dir:
        render_ortho_views(objs, args.render_dir)


if __name__ == "__main__":
    main()

"""
Reproducible Blender 5.3 exporter for TMI NH35A GLB.

Usage:
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" --background --python cad/generators/tmi_nh35a_export.py -- [--parts-dir DIR] [--out-glb PATH]
"""
import json
import math
import os
import sys

import bpy

DEFAULT_PARTS_DIR = r"C:\Users\timsp\.gemini\antigravity\brain\dfc78097-7d66-4095-99b9-7efe3818afcc\scratch\nh35a_parts"
DEFAULT_OUT_GLB = r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D\tmi-nh35a.glb"
DIA_MM = 27.40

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
    "rose_copper": ("RoseCopper", (0.84, 0.50, 0.34, 1), 0.90, 0.28),
    "red_reverser": ("RedTeflonReverser", (0.58, 0.09, 0.07, 1), 0.38, 0.34),
    "gilt_gold": ("GiltGoldBridge", (0.86, 0.68, 0.28, 1), 0.90, 0.28),
    "gilt_gold_alt": ("GiltGoldAlt", (0.80, 0.60, 0.22, 1), 0.90, 0.30),
    "blued_steel": ("HeatBluedSteel", (0.02, 0.11, 0.58, 1), 0.92, 0.18),
    "ruby_jewel": ("SyntheticRuby", (0.52, 0.008, 0.11, 1), 0.06, 0.12),
    "dial_face": ("WatchDialFace", (0.09, 0.11, 0.15, 1), 0.35, 0.36),
    "date_ring": ("PrintedDateRing", (0.94, 0.93, 0.90, 1), 0.05, 0.42),
}


def parse_args():
    parts_dir = DEFAULT_PARTS_DIR
    out_glb = DEFAULT_OUT_GLB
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
            else:
                i += 1
    return parts_dir, out_glb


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


def main():
    parts_dir, out_glb = parse_args()
    dia_m = DIA_MM * 0.001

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


if __name__ == "__main__":
    main()

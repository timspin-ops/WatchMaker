"""Exports reproducible Valjoux 7750 STLs (from valjoux_7750_build.py) to valjoux-7750.glb via Blender 5.3."""
import bpy
import json
import math
import os

OUT_WEB3D = r"C:\Users\timsp\OneDrive\Desktop\WatchMaker\PalletAndPinion\Resources\Web3D"
PARTS_DIR = r"C:\Users\timsp\.gemini\antigravity\brain\86e5185a-0125-43d9-b140-ed903046f75f\scratch\valjoux7750_stls"

SOLID_MATS = {
    "perlage_nickel":        ("PerlageNickel",       (0.60, 0.62, 0.66, 1.0), 0.88, 0.36),
    "brushed_steel":         ("BrushedSteel",        (0.66, 0.68, 0.72, 1.0), 0.90, 0.30),
    "brushed_steel_alt":     ("BrushedSteelAlt",     (0.58, 0.61, 0.66, 1.0), 0.90, 0.30),
    "brushed_steel_cock":    ("BrushedSteelCock",    (0.72, 0.74, 0.78, 1.0), 0.92, 0.28),
    "brushed_steel_rotor":   ("BrushedSteelRotor",   (0.66, 0.68, 0.72, 1.0), 0.90, 0.28),
    "sunburst_steel":        ("SunburstSteel",       (0.68, 0.70, 0.74, 1.0), 0.92, 0.26),
    "sunburst_steel_bright": ("SunburstSteelBright", (0.78, 0.80, 0.84, 1.0), 0.92, 0.24),
    "sunburst_steel_dark":   ("SunburstSteelDark",   (0.24, 0.26, 0.30, 1.0), 0.88, 0.34),
    "polished_steel":        ("PolishedSteel",       (0.74, 0.76, 0.80, 1.0), 0.96, 0.16),
    "dark_slot":             ("DarkOxidizedSlot",    (0.02, 0.025, 0.035, 1.0), 0.30, 0.68),
    "dark_race":             ("DarkBearingRace",     (0.06, 0.07, 0.09, 1.0), 0.60, 0.44),
    "warm_gold":             ("YellowGold18k",       (0.82, 0.58, 0.15, 1.0), 0.95, 0.20),
    "warm_brass":            ("BrushedBrass",        (0.66, 0.42, 0.13, 1.0), 0.92, 0.26),
    "rose_copper":           ("RoseCopper",          (0.82, 0.48, 0.32, 1.0), 0.92, 0.28),
    "red_reverser":          ("RedTeflonReverser",   (0.58, 0.09, 0.07, 1.0), 0.38, 0.34),
    "blued_steel":           ("HeatBluedSteel",      (0.02, 0.11, 0.58, 1.0), 0.92, 0.18),
    "ruby_jewel":            ("SyntheticRuby",       (0.32, 0.006, 0.055, 1.0), 0.06, 0.08),
    "dial_face":             ("WatchDialFace",       (0.09, 0.11, 0.15, 1.0), 0.35, 0.36),
    "date_ring":             ("PrintedDateRing",     (0.94, 0.93, 0.90, 1.0), 0.05, 0.42),
    "day_disc":              ("PrintedDayDisc",      (0.94, 0.93, 0.90, 1.0), 0.05, 0.42),
}


def assign_uvs(obj, uv_mode="planar"):
    mesh = obj.data
    if not mesh.uv_layers:
        mesh.uv_layers.new(name="UVMap")
    uv_layer = mesh.uv_layers.active.data
    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    cx, cy, scale_m = 0.0, 0.0, 0.030
    if uv_mode == "radial" and xs and ys and abs(max(xs) - min(xs)) < 0.022:
        cx = (min(xs) + max(xs)) * 0.5
        cy = (min(ys) + max(ys)) * 0.5
        scale_m = max(max(xs) - min(xs), max(ys) - min(ys), 0.001) * 1.05
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            v = mesh.vertices[mesh.loops[li].vertex_index].co
            if uv_mode == "dial_uv":
                uv_layer[li].uv = (0.5 - v.x / 0.030, 0.5 + v.y / 0.030)
            else:
                uv_layer[li].uv = ((v.x - cx) / scale_m + 0.5, (v.y - cy) / scale_m + 0.5)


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

manifest = json.load(open(os.path.join(PARTS_DIR, "manifest.json"), "r"))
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

glb_out = os.path.join(OUT_WEB3D, "valjoux-7750.glb")
bpy.ops.object.select_all(action="DESELECT")
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.export_scene.gltf(
    filepath=glb_out,
    export_format="GLB",
    use_selection=True,
    export_yup=True,
    export_apply=True,
    export_texcoords=True,
    export_normals=True,
    export_materials="EXPORT",
    export_image_format="AUTO",
)
print(f"EXPORTED valjoux-7750.glb: {os.path.getsize(glb_out):,} bytes ({len(objs)} parts)")

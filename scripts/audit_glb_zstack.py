#!/usr/bin/env python3
"""GLB Z-Stack, Jewel Seating & Teardown-Order Clearance Auditor for WatchMaker.

Uses only the Python standard library so it runs anywhere without extra installs.

Checks:
  (a) Overall movement diameter (mm) and total height (mm) along vertical Y axis.
  (b) Vertical stack clearance/overlap between Chronograph_Bridge_8500 and
      chrono runner wheels (Chrono_Wheel_8000, Minute_Counter_Wheel_8020,
      Minute_Counter_Driving_8062).
  (c) Floating jewels, chatons, and counterbores detached from their parent
      bridge or mainplate (e.g., Jewel_Minute_Counter_30).
  (d) Pairs of 3D-overlapping meshes whose teardown dependency order conflicts
      with physical extraction along removal vector (0, +dY, 0).

Mapping logic mirrors:
  - PalletAndPinion/Resources/Web3D/viewer.html (pieceKeysForMesh)
  - PalletAndPinion/Views/WatchmakerSceneBuilder.swift (MovementPieceID.blockers)
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib
import struct
import sys
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple

GLB_MAGIC = 0x46546C67  # b"glTF"
GLB_CHUNK_JSON = 0x4E4F534A  # b"JSON"

ROTOR_KEYS = (
    "oscillating_weight",
    "rotor_bearing",
    "rotor_center_screw",
    "rotor_mount_screw",
    "rotor_hub",
    "rotor_blade",
    "rotor_rim",
    "rotor_arc",
    "ball_bearing_hub",
    "bearing_race",
)


# ---------------------------------------------------------------------------
# Minimal 4x4 affine math (row-major) using pure stdlib
# ---------------------------------------------------------------------------

def mat4_identity() -> List[List[float]]:
    return [
        [1.0, 0.0, 0.0, 0.0],
        [0.0, 1.0, 0.0, 0.0],
        [0.0, 0.0, 1.0, 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ]


def mat4_mul(a: List[List[float]], b: List[List[float]]) -> List[List[float]]:
    out = [[0.0] * 4 for _ in range(4)]
    for i in range(4):
        ai0, ai1, ai2, ai3 = a[i]
        for j in range(4):
            out[i][j] = ai0 * b[0][j] + ai1 * b[1][j] + ai2 * b[2][j] + ai3 * b[3][j]
    return out


def mat4_from_node(node: dict) -> List[List[float]]:
    if "matrix" in node:
        m = node["matrix"]
        # glTF stores column-major 16 floats
        return [
            [m[0], m[4], m[8], m[12]],
            [m[1], m[5], m[9], m[13]],
            [m[2], m[6], m[10], m[14]],
            [m[3], m[7], m[11], m[15]],
        ]

    tx, ty, tz = node.get("translation", [0.0, 0.0, 0.0])
    qx, qy, qz, qw = node.get("rotation", [0.0, 0.0, 0.0, 1.0])
    sx, sy, sz = node.get("scale", [1.0, 1.0, 1.0])

    # Quaternion to 3x3 rotation matrix
    norm = math.sqrt(qx * qx + qy * qy + qz * qz + qw * qw)
    if norm > 0.0:
        qx, qy, qz, qw = qx / norm, qy / norm, qz / norm, qw / norm

    xx, yy, zz = qx * qx, qy * qy, qz * qz
    xy, xz, yz = qx * qy, qx * qz, qy * qz
    wx, wy, wz = qw * qx, qw * qy, qw * qz

    return [
        [(1.0 - 2.0 * (yy + zz)) * sx, 2.0 * (xy - wz) * sy, 2.0 * (xz + wy) * sz, tx],
        [2.0 * (xy + wz) * sx, (1.0 - 2.0 * (xx + zz)) * sy, 2.0 * (yz - wx) * sz, ty],
        [2.0 * (xz - wy) * sx, 2.0 * (yz + wx) * sy, (1.0 - 2.0 * (xx + yy)) * sz, tz],
        [0.0, 0.0, 0.0, 1.0],
    ]


def mat4_transform_point(m: List[List[float]], p: Tuple[float, float, float]) -> Tuple[float, float, float]:
    x, y, z = p
    return (
        m[0][0] * x + m[0][1] * y + m[0][2] * z + m[0][3],
        m[1][0] * x + m[1][1] * y + m[1][2] * z + m[1][3],
        m[2][0] * x + m[2][1] * y + m[2][2] * z + m[2][3],
    )


# ---------------------------------------------------------------------------
# AABB utilities
# ---------------------------------------------------------------------------

@dataclass
class MeshBox:
    name: str
    node_index: int
    mesh_index: int
    min_pt: Tuple[float, float, float]
    max_pt: Tuple[float, float, float]
    piece_keys: List[str]

    @property
    def min_x(self) -> float: return self.min_pt[0]
    @property
    def min_y(self) -> float: return self.min_pt[1]
    @property
    def min_z(self) -> float: return self.min_pt[2]
    @property
    def max_x(self) -> float: return self.max_pt[0]
    @property
    def max_y(self) -> float: return self.max_pt[1]
    @property
    def max_z(self) -> float: return self.max_pt[2]

    @property
    def size(self) -> Tuple[float, float, float]:
        return (self.max_x - self.min_x, self.max_y - self.min_y, self.max_z - self.min_z)

    @property
    def center(self) -> Tuple[float, float, float]:
        return (
            0.5 * (self.min_x + self.max_x),
            0.5 * (self.min_y + self.max_y),
            0.5 * (self.min_z + self.max_z),
        )


def axis_overlap(a0: float, a1: float, b0: float, b1: float) -> float:
    """Positive = overlap magnitude; negative = gap distance."""
    return min(a1, b1) - max(a0, b0)


def aabb_distance_3d(a: MeshBox, b: MeshBox) -> float:
    dx = max(0.0, a.min_x - b.max_x, b.min_x - a.max_x)
    dy = max(0.0, a.min_y - b.max_y, b.min_y - a.max_y)
    dz = max(0.0, a.min_z - b.max_z, b.min_z - a.max_z)
    return math.sqrt(dx * dx + dy * dy + dz * dz)


def aabb_overlap_xyz(a: MeshBox, b: MeshBox) -> Tuple[float, float, float]:
    return (
        axis_overlap(a.min_x, a.max_x, b.min_x, b.max_x),
        axis_overlap(a.min_y, a.max_y, b.min_y, b.max_y),
        axis_overlap(a.min_z, a.max_z, b.min_z, b.max_z),
    )


def union_boxes(boxes: List[MeshBox]) -> Tuple[Tuple[float, float, float], Tuple[float, float, float]]:
    return (
        (min(b.min_x for b in boxes), min(b.min_y for b in boxes), min(b.min_z for b in boxes)),
        (max(b.max_x for b in boxes), max(b.max_y for b in boxes), max(b.max_z for b in boxes)),
    )


# ---------------------------------------------------------------------------
# Mapping logic from viewer.html and teardown order from WatchmakerSceneBuilder.swift
# ---------------------------------------------------------------------------

def is_rotor_part(name: str) -> bool:
    lo = name.lower()
    return any(k in lo for k in ROTOR_KEYS) or ("rotor" in lo and "bridge" not in lo)


def piece_keys_for_mesh(raw_name: str) -> List[str]:
    """Direct port of pieceKeysForMesh() in PalletAndPinion/Resources/Web3D/viewer.html."""
    lo = (raw_name or "").lower()
    if "watchcase_backplate" in lo: return ["caseBackPlate"]
    if "watchcase_gasket" in lo: return ["casebackGasket"]
    if "watchcase_holderring" in lo or "watchcase_clamp" in lo or "outer_ring" in lo: return ["movementHolderRing"]
    if any(k in lo for k in ("watchcase_midcase", "watchcase_lug", "watchcase_crowntube", "watchcase_pushertube", "watchcase_bezel", "watchcase_frontcrystal")):
        return ["frontCrystal"]
    if "mainplate_" in lo or lo == "mainplate": return ["mainplate"]
    if "5125_pallet_1" in lo or "pallet_bridge_screw_1" in lo or "0012_354_pallet_1" in lo or "901_pallet_1" in lo or "906_pallet_1" in lo: return ["palletBridgeScrew1"]
    if "5125_pallet_2" in lo or "pallet_bridge_screw_2" in lo or "0012_354_pallet_2" in lo or "901_pallet_2" in lo or "906_pallet_2" in lo: return ["palletBridgeScrew2"]
    if any(k in lo for k in ("pallet_bridge_screw", "5125", "906_pallet", "0012_354_pallet", "923_600_pallet", "922_820_pallet")):
        return ["palletBridgeScrew1", "palletBridgeScrew2"]
    if any(k in lo for k in ("rotor_center_screw", "rotor_mount_screw", "rotor_screw", "51143", "51497", "906_rotor")):
        return ["rotorScrew"]
    if is_rotor_part(lo): return ["rotor"]
    if any(k in lo for k in ("51142_auto_top", "904_auto", "51134_auto_left", "auto_bridge_screw_1", "0012_354_auto_top", "screw_auto_bridge_1")):
        return ["autoBridgeScrew1"]
    if any(k in lo for k in ("51142_auto_bot", "905_auto", "51134_auto_right", "51141", "auto_bridge_screw_2", "0012_354_auto_bot", "screw_auto_bridge_2")):
        return ["autoBridgeScrew2"]
    if any(k in lo for k in ("51142", "51134", "auto_bridge_screw")):
        return ["autoBridgeScrew1", "autoBridgeScrew2"]
    if any(k in lo for k in ("auto_magic_lever", "pawl_winding", "reduction_wheel", "reduction_pinion", "reversing_wheel", "reversing_pinion", "reversing_arbor", "ratchet_driver", "bearing_drive", "auto_drive_wheel", "auto_drive_cap")):
        return ["autoWindingWheels"]
    if any(k in lo for k in ("automatic_device_bridge", "auto_device_framework", "auto_lower_bridge", "automatic_train_bridge", "auto_bridge", "auto_pillar", "jewel_reverser", "jewel_auto")):
        return ["autoBridge"]
    if "pusher" in lo: return ["chronoPushers", "pusherSpringsAndClips"]
    if any(k in lo for k in ("58139", "58171", "58200", "58270", "58500", "screw_column_wheel", "screw_blocking")):
        return ["chronoShoulderScrews"]
    if any(k in lo for k in ("chrono_bridge", "chronograph_bridge", "minute_counter_bridge", "jewel_chrono_")):
        return ["chronoBridge"]
    if any(k in lo for k in ("operating_lever", "operating_spring", "reset_hammer", "hammer_cam_jumper", "minute_counter_jumper", "column_wheel_jumper")):
        return ["chronoBrakeAndJumper"]
    if "balance_stop_lever" in lo: return ["yokeAndYokeSpring"]
    if any(k in lo for k in ("chronograph_cam", "column_wheel", "column_pillar", "shuttle_cam", "clutch_lever", "oscillating_pinion", "blocking_lever", "locking_lever", "stop_lever")):
        return ["chronoCamAndClutch"]
    if any(k in lo for k in ("chrono_wheel", "chrono_center_wheel", "chrono_coupling_wheel", "chrono_driving_wheel", "minute_counter", "minute_driving", "heart_cam")):
        return ["chronoRunners"]
    if any(k in lo for k in ("lyre_spring", "shock_spring", "cap_jewel_spring", "parashock_wire_spring")):
        return ["shockLyreSpring"]
    if any(k in lo for k in ("5121", "901_balance", "902_balance", "0012_100_balance", "924_460_balance", "923_998_balance", "balance_cock_screw", "balance_bridge_screw")):
        return ["balanceCockScrew"]
    if any(k in lo for k in ("balance_wheel", "balance_cock", "balance_bridge", "balance_staff", "balance_roller", "balance_stud", "balance_pendulum", "impulse_jewel", "etachron", "hairspring", "regulator", "timing_screw", "jewel_incabloc", "chaton_incabloc", "incabloc_housing", "parashock_housing", "920_010_stud", "927_020_stud")):
        return ["balanceComplete"]
    if any(k in lo for k in ("pallet_bridge_screw", "5125", "906_pallet")):
        return ["palletBridgeScrew1", "palletBridgeScrew2"]
    if "pallet_bridge" in lo or "jewel_pallet" in lo: return ["palletBridge"]
    if any(k in lo for k in ("pallet_fork", "pallet_entry", "pallet_exit", "pallet_arbor")):
        return ["palletFork"]
    if any(k in lo for k in ("5106_top", "901_train_right", "902_train_upper", "train_bridge_screw_1", "0012_100_train_left", "924_460_train_right", "923_998_train_right", "923_998_center_bridge", "901_train_topl", "screw_lower_plate_1", "5110_train_upper")):
        return ["trainBridgeScrew1"]
    if any(k in lo for k in ("5106_train_left", "901_train_bot", "902_train_lower", "train_bridge_screw_2", "0012_100_train_bot", "924_460_train_bot", "923_998_train_top", "923_998_train_bottomright", "901_train_topr", "screw_lower_plate_2", "5110_train_lower")):
        return ["trainBridgeScrew2"]
    if any(k in lo for k in ("5106_train_right", "train_bridge_screw_3", "0012_100_train_right", "923_600_train_top", "923_998_train_left", "923_998_train_bottomleft", "924_460_train_top")):
        return ["trainBridgeScrew3"]
    if any(k in lo for k in ("5106", "5110", "901_train", "902_train", "train_bridge_screw")):
        return ["trainBridgeScrew1", "trainBridgeScrew2", "trainBridgeScrew3"]
    if any(k in lo for k in ("901_barrel_left", "902_barrel_top", "screw_barrel_left", "5105_barrel_top")):
        return ["barrelBridgeScrew1"]
    if any(k in lo for k in ("901_barrel_mid", "901_barrel_bot", "902_barrel_bot", "902_barrel_right", "screw_barrel_bot", "5105_barrel_bot", "5105_barrel_right")):
        return ["barrelBridgeScrew2"]
    if "901_barrel" in lo or "902_barrel" in lo or "5105" in lo:
        return ["barrelBridgeScrew1", "barrelBridgeScrew2"]
    if any(k in lo for k in ("train_wheel_bridge", "barrel_train_bridge", "barrel_and_train_bridge", "lower_plate_train_bridge", "0012_354_lower_plate", "ratchet_sliding_spring", "bridge_106", "full_bridge", "full_chrono_bridge", "jewel_train_center", "jewel_train_third", "jewel_train_fourth", "jewel_bridge_lower")):
        return ["trainBridge"]
    if "barrel_bridge" in lo: return ["barrelBridge"]
    if any(k in lo for k in ("ratchet_screw", "screw_ratchet_wheel", "903_ratchet", "905_ratchet", "5415", "0012_919_ratchet", "923_600_ratchet", "923_998_ratchet")):
        return ["ratchetScrew"]
    if "ratchet_wheel" in lo: return ["ratchetWheel"]
    if any(k in lo for k in ("crown_screw", "902_crown", "903_crown", "5423", "screw_crown_wheel")):
        return ["crownScrew"]
    if "crown_wheel" in lo: return ["crownWheel"]
    if any(k in lo for k in ("click_spring_screw", "click_pivot_screw", "click_screw", "screw_click_", "923_600_click_spring", "5511", "5425", "904_click", "0012_168_click", "924_460_click", "922_820_click")):
        return ["clickScrew"]
    if "click_spring" in lo: return ["clickReturnSpring"]
    if "click_pawl" in lo or "click_plate" in lo: return ["clickPawl"]
    if any(k in lo for k in ("escape_wheel", "escape_pinion", "jewel_escape")):
        return ["escapeWheel"]
    if any(k in lo for k in ("fourth_wheel", "second_wheel_12", "second_wheel_pinion", "jewel_fourth", "sweep_second_", "friction_spring_903_690")):
        return ["fourthWheel"]
    if "third_wheel" in lo:
        return ["thirdWheel"]
    if any(k in lo for k in ("center_wheel", "0012_354_center_bridge", "923_600_center_cock", "intermediate_wheel_10", "intermediate_pinion")):
        return ["centerWheel"]
    if any(k in lo for k in ("dial_foot_screw", "dial_fix_screw", "5750", "929_610_dial", "929_808")): return ["dialFootScrews"]
    if "hands_" in lo: return ["handsStack"]
    if "watch_dial" in lo or "dial_window" in lo: return ["watchDial"]
    if any(k in lo for k in ("date_cover_screw", "52595", "52536")): return ["dateCoverScrews"]
    if "date_cover_plate" in lo: return ["dateCoverPlate"]
    if any(k in lo for k in ("date_jumper", "date_driving", "date_ring", "intermediate_date_wheel")):
        return ["dateRing"]
    if "dial_washer" in lo: return ["dialWasher"]
    if "day_disc" in lo: return ["dayWheelCClip"]
    if any(k in lo for k in ("dial_cannon", "dial_minute", "dial_hour", "dial_24hour_wheel", "dial_seconds_post", "dial_setting_wheel", "minute_train_bridge", "907_minute", "minute_wheel_guard", "923_630_minute_guard", "intermediate_wheel_087")):
        return ["cannonPinionAndMinute"]
    if "setting_wheel" in lo: return ["cannonPinionAndMinute"]
    if "923_640_yoke" in lo or "923_640_setting_lever_spring" in lo: return ["yokeAndYokeSpring"]
    if any(k in lo for k in ("setting_lever", "900_setting", "901_setting")): return ["settingLeverScrew"]
    if "keyless_" in lo or "corrector_lever" in lo: return ["yokeAndYokeSpring"]
    if "barrel_lid" in lo: return ["barrelLidAndMainspring"]
    if any(k in lo for k in ("mainspring_barrel", "barrel_floor", "barrel_arbor", "mainspring_coil")):
        return ["mainspringBarrel"]
    if any(k in lo for k in ("winding_stem", "winding_crown", "sliding_pinion", "winding_pinion")):
        return ["windingStem"]
    if "setting_lever" in lo: return ["settingLeverScrew"]
    return ["mainplate"]


def build_teardown_blockers(
    has_rotor: bool,
    has_calendar: bool,
    has_day_wheel: bool,
    has_chronograph: bool,
) -> Dict[str, List[str]]:
    """Direct port of MovementPieceID.blockers() in WatchmakerSceneBuilder.swift."""
    yoke_blockers = (
        ["dayWheelCClip"] if has_day_wheel else (["dateRing"] if has_calendar else ["cannonPinionAndMinute"])
    )
    chrono_top_blockers = ["autoWindingWheels"] if has_rotor else ["yokeAndYokeSpring"]
    if has_chronograph:
        balance_screw_blockers = ["chronoRunners"]
    elif has_rotor:
        balance_screw_blockers = ["autoWindingWheels"]
    else:
        balance_screw_blockers = ["yokeAndYokeSpring"]

    return {
        "caseBackPlate": [],
        "casebackGasket": ["caseBackPlate"],
        "settingLeverScrew": ["casebackGasket"],
        "windingStem": ["settingLeverScrew"],
        "chronoPushers": ["windingStem"] if has_chronograph else [],
        "pusherSpringsAndClips": ["chronoPushers"] if has_chronograph else [],
        "movementHolderRing": ["windingStem", "chronoPushers"] if has_chronograph else ["windingStem"],
        "frontCrystal": ["movementHolderRing"],
        "handsStack": ["frontCrystal"],
        "dialFootScrews": ["handsStack"],
        "watchDial": ["dialFootScrews"],
        "dialWasher": ["watchDial"],
        "cannonPinionAndMinute": ["dialWasher"],
        "dateCoverScrews": ["cannonPinionAndMinute"] if has_calendar else [],
        "dateCoverPlate": ["dateCoverScrews"] if has_calendar else [],
        "dateRing": ["dateCoverPlate"] if has_calendar else [],
        "dayWheelCClip": ["dateRing"] if has_day_wheel else [],
        "yokeAndYokeSpring": yoke_blockers,
        "rotorScrew": ["yokeAndYokeSpring"] if has_rotor else [],
        "rotor": ["rotorScrew"] if has_rotor else [],
        "autoBridgeScrew1": ["rotor"] if has_rotor else [],
        "autoBridgeScrew2": ["rotor"] if has_rotor else [],
        "autoBridge": ["autoBridgeScrew1", "autoBridgeScrew2"] if has_rotor else [],
        "autoWindingWheels": ["autoBridge"] if has_rotor else [],
        "chronoShoulderScrews": chrono_top_blockers if has_chronograph else [],
        "chronoBrakeAndJumper": ["chronoShoulderScrews"] if has_chronograph else [],
        "chronoCamAndClutch": ["chronoBrakeAndJumper"] if has_chronograph else [],
        "chronoBridge": ["chronoCamAndClutch"] if has_chronograph else [],
        "chronoRunners": ["chronoBridge"] if has_chronograph else [],
        "balanceCockScrew": balance_screw_blockers,
        "balanceComplete": ["balanceCockScrew"],
        "palletBridgeScrew1": ["balanceComplete"],
        "palletBridgeScrew2": ["balanceComplete"],
        "palletBridge": ["palletBridgeScrew1", "palletBridgeScrew2"],
        "palletFork": ["palletBridge"],
        "ratchetScrew": ["palletFork"],
        "ratchetWheel": ["ratchetScrew"],
        "crownScrew": ["ratchetWheel"],
        "crownWheel": ["crownScrew"],
        "clickScrew": ["ratchetWheel"],
        "clickPawl": ["clickScrew"],
        "clickReturnSpring": ["clickPawl"],
        "trainBridgeScrew1": ["ratchetWheel", "crownWheel", "clickReturnSpring"],
        "trainBridgeScrew2": ["ratchetWheel", "crownWheel", "clickReturnSpring"],
        "trainBridgeScrew3": ["ratchetWheel", "crownWheel", "clickReturnSpring"],
        "trainBridge": ["trainBridgeScrew1", "trainBridgeScrew2", "trainBridgeScrew3"],
        "barrelBridgeScrew1": ["ratchetWheel", "crownWheel", "clickReturnSpring"],
        "barrelBridgeScrew2": ["ratchetWheel", "crownWheel", "clickReturnSpring"],
        "barrelBridge": ["barrelBridgeScrew1", "barrelBridgeScrew2"],
        "escapeWheel": ["trainBridge", "barrelBridge"],
        "fourthWheel": ["trainBridge", "barrelBridge"],
        "thirdWheel": ["trainBridge", "barrelBridge"],
        "centerWheel": ["trainBridge", "barrelBridge"],
        "mainspringBarrel": ["barrelBridge", "trainBridge"],
        "mainplate": ["mainspringBarrel", "escapeWheel", "fourthWheel", "thirdWheel", "centerWheel"],
        "shockLyreSpring": ["mainplate"],
        "capJewelEndstone": ["shockLyreSpring"],
        "barrelLidAndMainspring": ["mainplate"],
    }


def teardown_order_index(blockers: Dict[str, List[str]]) -> Dict[str, int]:
    """Compute a deterministic topological removal index (0 = removed first)."""
    order: Dict[str, int] = {}
    visiting: Set[str] = set()
    seq: List[str] = []

    def visit(k: str) -> None:
        if k in order or k in visiting:
            return
        visiting.add(k)
        for dep in blockers.get(k, []):
            visit(dep)
        visiting.remove(k)
        order[k] = len(seq)
        seq.append(k)

    for key in blockers:
        visit(key)
    return order


# ---------------------------------------------------------------------------
# GLB parser
# ---------------------------------------------------------------------------

def load_glb_json(path: pathlib.Path) -> dict:
    with path.open("rb") as f:
        header = f.read(12)
        if len(header) < 12:
            raise ValueError(f"Not a valid GLB file (too short): {path}")
        magic, version, _length = struct.unpack("<III", header)
        if magic != GLB_MAGIC:
            raise ValueError(f"Invalid GLB magic 0x{magic:08x} in {path}")
        if version != 2:
            raise ValueError(f"Unsupported glTF version {version} in {path}")
        chunk_header = f.read(8)
        if len(chunk_header) < 8:
            raise ValueError(f"Missing JSON chunk header in {path}")
        chunk_len, chunk_type = struct.unpack("<II", chunk_header)
        if chunk_type != GLB_CHUNK_JSON:
            raise ValueError(f"First chunk is not JSON (0x{chunk_type:08x}) in {path}")
        raw = f.read(chunk_len)
        return json.loads(raw.decode("utf-8"))


def extract_mesh_boxes(gltf: dict, unit_scale: Optional[float] = None) -> Tuple[List[MeshBox], float, str]:
    nodes = gltf.get("nodes", [])
    meshes = gltf.get("meshes", [])
    accessors = gltf.get("accessors", [])
    scenes = gltf.get("scenes", [])
    default_scene = gltf.get("scene", 0)

    if scenes and 0 <= default_scene < len(scenes):
        root_indices = scenes[default_scene].get("nodes", [])
    else:
        referenced = {c for n in nodes for c in n.get("children", [])}
        root_indices = [i for i in range(len(nodes)) if i not in referenced]

    raw_boxes: List[MeshBox] = []

    def walk(node_idx: int, parent_mat: List[List[float]]) -> None:
        node = nodes[node_idx]
        world_mat = mat4_mul(parent_mat, mat4_from_node(node))
        if "mesh" in node:
            mesh_idx = node["mesh"]
            mesh = meshes[mesh_idx]
            name = node.get("name") or mesh.get("name") or f"node_{node_idx}"
            pts: List[Tuple[float, float, float]] = []
            for prim in mesh.get("primitives", []):
                pos_idx = prim.get("attributes", {}).get("POSITION")
                if pos_idx is None:
                    continue
                acc = accessors[pos_idx]
                lo = acc.get("min")
                hi = acc.get("max")
                if not lo or not hi:
                    continue
                for x in (lo[0], hi[0]):
                    for y in (lo[1], hi[1]):
                        for z in (lo[2], hi[2]):
                            pts.append(mat4_transform_point(world_mat, (x, y, z)))
            if pts:
                mn = (min(p[0] for p in pts), min(p[1] for p in pts), min(p[2] for p in pts))
                mx = (max(p[0] for p in pts), max(p[1] for p in pts), max(p[2] for p in pts))
                raw_boxes.append(
                    MeshBox(
                        name=name,
                        node_index=node_idx,
                        mesh_index=mesh_idx,
                        min_pt=mn,
                        max_pt=mx,
                        piece_keys=piece_keys_for_mesh(name),
                    )
                )
        for child_idx in node.get("children", []):
            walk(child_idx, world_mat)

    ident = mat4_identity()
    for root_idx in root_indices:
        walk(root_idx, ident)

    if not raw_boxes:
        return [], 1.0, "mm (no meshes)"

    gmin, gmax = union_boxes(raw_boxes)
    span = max(gmax[0] - gmin[0], gmax[1] - gmin[1], gmax[2] - gmin[2])

    if unit_scale is None:
        if span < 0.5:
            scale = 1000.0
            note = "auto: meters -> mm (x1000)"
        else:
            scale = 1.0
            note = "auto: native mm (x1)"
    else:
        scale = unit_scale
        note = f"manual scale x{scale:g}"

    if scale != 1.0:
        scaled: List[MeshBox] = []
        for b in raw_boxes:
            scaled.append(
                MeshBox(
                    name=b.name,
                    node_index=b.node_index,
                    mesh_index=b.mesh_index,
                    min_pt=(b.min_x * scale, b.min_y * scale, b.min_z * scale),
                    max_pt=(b.max_x * scale, b.max_y * scale, b.max_z * scale),
                    piece_keys=b.piece_keys,
                )
            )
        return scaled, scale, note
    return raw_boxes, scale, note


# ---------------------------------------------------------------------------
# Audit routines
# ---------------------------------------------------------------------------

def is_parent_plate_or_bridge(name: str) -> bool:
    lo = name.lower()
    if any(skip in lo for skip in ("jewel", "chaton", "counterbore", "screw", "slot_dark", "well_walls")):
        return False
    return any(k in lo for k in (
        "mainplate_100_floor", "mainplate_100_walls", "mainplate", "bridge", "cock",
        "auto_device_framework", "ball_bearing_hub", "crown_wheel_core", "ratchet_wheel",
        "setting_lever_jumper",
    ))


def run_audit(
    glb_path: pathlib.Path,
    unit_scale: Optional[float] = None,
    float_tol: float = 0.05,
    overlap_tol: float = 0.005,
    has_rotor: Optional[bool] = None,
    has_calendar: Optional[bool] = None,
    has_day_wheel: Optional[bool] = None,
    has_chronograph: Optional[bool] = None,
) -> dict:
    gltf = load_glb_json(glb_path)
    boxes, scale, scale_note = extract_mesh_boxes(gltf, unit_scale=unit_scale)
    by_name: Dict[str, MeshBox] = {b.name: b for b in boxes}

    # Auto-detect module flags from mesh names if not overridden
    all_keys = {k for b in boxes for k in b.piece_keys}
    if has_rotor is None:
        has_rotor = ("rotor" in all_keys) or ("autoBridge" in all_keys)
    if has_calendar is None:
        has_calendar = ("dateRing" in all_keys) or ("dateCoverPlate" in all_keys)
    if has_day_wheel is None:
        has_day_wheel = "dayWheelCClip" in all_keys
    if has_chronograph is None:
        has_chronograph = ("chronoBridge" in all_keys) or ("chronoRunners" in all_keys)

    # (a) Overall movement dimensions
    gmin, gmax = union_boxes(boxes)
    overall_dx = gmax[0] - gmin[0]
    overall_dy = gmax[1] - gmin[1]
    overall_dz = gmax[2] - gmin[2]

    mainplate_boxes = [b for b in boxes if b.name.lower() in ("mainplate_100_floor", "mainplate_100_walls", "mainplate")]
    if not mainplate_boxes:
        mainplate_boxes = [b for b in boxes if "mainplate" in b.name.lower() and "jewel" not in b.name.lower() and "counterbore" not in b.name.lower()]
    if mainplate_boxes:
        mp_min, mp_max = union_boxes(mainplate_boxes)
        mp_dx = mp_max[0] - mp_min[0]
        mp_dz = mp_max[2] - mp_min[2]
        movement_dia = max(mp_dx, mp_dz)
        mp_y_range = (mp_min[1], mp_max[1])
    else:
        mp_dx = overall_dx
        mp_dz = overall_dz
        movement_dia = max(overall_dx, overall_dz)
        mp_y_range = (gmin[1], gmax[1])

    # (b) Chronograph_Bridge_8500 vs chrono runner wheels
    chrono_bridge = by_name.get("Chronograph_Bridge_8500")
    runner_targets = [
        "Chrono_Wheel_8000",
        "Minute_Counter_Wheel_8020",
        "Minute_Counter_Driving_8062",
    ]
    chrono_checks = []
    if chrono_bridge:
        for rname in runner_targets:
            rbox = by_name.get(rname)
            if not rbox:
                chrono_checks.append({"wheel": rname, "status": "MISSING"})
                continue
            ox, oy, oz = aabb_overlap_xyz(chrono_bridge, rbox)
            # vertical gap = -oy (positive gap means clear; negative means overlap)
            y_gap = -oy
            xz_overlaps = ox > 0.0 and oz > 0.0
            if oy > overlap_tol and xz_overlaps:
                status = "OVERLAP"
            elif abs(y_gap) <= 0.01 and xz_overlaps:
                status = "TOUCHING/FLUSH"
            else:
                status = "CLEAR"
            chrono_checks.append({
                "wheel": rname,
                "bridge_y": [chrono_bridge.min_y, chrono_bridge.max_y],
                "wheel_y": [rbox.min_y, rbox.max_y],
                "y_gap_mm": y_gap,
                "xz_overlap_mm": [max(0.0, ox), max(0.0, oz)],
                "xz_overlaps": xz_overlaps,
                "status": status,
            })

    # (c) Floating jewels / chatons / counterbores
    parents = [b for b in boxes if is_parent_plate_or_bridge(b.name)]
    floating_checks = []
    for b in boxes:
        lo = b.name.lower()
        if not any(tok in lo for tok in ("jewel", "chaton", "counterbore")):
            continue
        # Skip balance impulse jewel on roller table (not bridge/plate seated)
        nearest_parent = None
        min_gap_3d = float("inf")
        min_gap_y = 0.0
        for p in parents:
            if p.name == b.name:
                continue
            d3 = aabb_distance_3d(b, p)
            if d3 < min_gap_3d:
                min_gap_3d = d3
                nearest_parent = p
                oy = axis_overlap(b.min_y, b.max_y, p.min_y, p.max_y)
                min_gap_y = max(0.0, -oy)
        is_floating = min_gap_3d > float_tol
        floating_checks.append({
            "name": b.name,
            "piece_keys": b.piece_keys,
            "y_range": [b.min_y, b.max_y],
            "nearest_parent": nearest_parent.name if nearest_parent else "NONE",
            "nearest_parent_y": [nearest_parent.min_y, nearest_parent.max_y] if nearest_parent else None,
            "gap_3d_mm": min_gap_3d,
            "gap_y_mm": min_gap_y,
            "status": "FLOATING" if is_floating else "SEATED",
        })
    floating_checks.sort(key=lambda r: (-r["gap_3d_mm"], r["name"]))

    # (d) Teardown order conflicts for 3D-overlapping meshes along (0, +dY, 0)
    blockers = build_teardown_blockers(
        has_rotor=has_rotor,
        has_calendar=has_calendar,
        has_day_wheel=has_day_wheel,
        has_chronograph=has_chronograph,
    )
    order_idx = teardown_order_index(blockers)

    def piece_order(keys: List[str]) -> int:
        vals = [order_idx.get(k, 999) for k in keys]
        return min(vals) if vals else 999

    def is_decorative_or_embedded(name: str) -> bool:
        lo = name.lower()
        return any(tok in lo for tok in ("slot_dark", "well_walls", "counterbore"))

    conflicts = []
    n = len(boxes)
    for i in range(n):
        a = boxes[i]
        for j in range(i + 1, n):
            b = boxes[j]
            if set(a.piece_keys) == set(b.piece_keys):
                continue
            ox, oy, oz = aabb_overlap_xyz(a, b)
            if ox <= overlap_tol or oy <= overlap_tol or oz <= overlap_tol:
                continue
            ord_a = piece_order(a.piece_keys)
            ord_b = piece_order(b.piece_keys)
            if ord_a == ord_b:
                continue
            # Determine which mesh sits higher along +dY (extraction vector)
            if a.max_y >= b.max_y:
                upper, lower = a, b
                ord_u, ord_l = ord_a, ord_b
            else:
                upper, lower = b, a
                ord_u, ord_l = ord_b, ord_a

            # Conflict: lower mesh is scheduled to be removed BEFORE upper mesh that sits over/above it
            if ord_l < ord_u:
                # Classify dial-side (below mainplate bottom) vs movement-side (+dY)
                dial_side = upper.max_y <= mp_y_range[0] + 0.05
                vol = ox * oy * oz
                conflicts.append({
                    "lower": lower.name,
                    "lower_key": "/".join(lower.piece_keys),
                    "lower_order": ord_l,
                    "lower_y": [lower.min_y, lower.max_y],
                    "upper": upper.name,
                    "upper_key": "/".join(upper.piece_keys),
                    "upper_order": ord_u,
                    "upper_y": [upper.min_y, upper.max_y],
                    "overlap_mm": [ox, oy, oz],
                    "overlap_vol_mm3": vol,
                    "side": "dial-side" if dial_side else "movement-side",
                    "decorative": is_decorative_or_embedded(a.name) or is_decorative_or_embedded(b.name),
                })

    # Sort movement-side non-decorative first, then by overlap volume descending
    conflicts.sort(key=lambda c: (c["decorative"], c["side"] == "dial-side", -c["overlap_vol_mm3"]))

    # Also build summary of unmapped meshes falling back to mainplate
    unmapped = [
        b.name
        for b in boxes
        if b.piece_keys == ["mainplate"] and "mainplate" not in b.name.lower()
    ]

    return {
        "glb_path": str(glb_path),
        "mesh_count": len(boxes),
        "unit_scale": scale,
        "unit_note": scale_note,
        "module_flags": {
            "has_rotor": has_rotor,
            "has_calendar": has_calendar,
            "has_day_wheel": has_day_wheel,
            "has_chronograph": has_chronograph,
        },
        "thresholds": {
            "float_tol_mm": float_tol,
            "overlap_tol_mm": overlap_tol,
        },
        "envelope": {
            "movement_dia_mm": movement_dia,
            "mainplate_xz_mm": [mp_dx, mp_dz],
            "mainplate_y_mm": list(mp_y_range),
            "overall_xz_mm": [overall_dx, overall_dz],
            "overall_y_mm": [gmin[1], gmax[1]],
            "total_height_mm": overall_dy,
        },
        "chrono_checks": chrono_checks,
        "floating_checks": floating_checks,
        "conflicts": conflicts,
        "unmapped_to_mainplate": unmapped,
    }


# ---------------------------------------------------------------------------
# Report formatting
# ---------------------------------------------------------------------------

def fmt_report_text(res: dict) -> str:
    env = res["envelope"]
    lines = [
        f"=== GLB Z-Stack & Clearance Audit: {pathlib.Path(res['glb_path']).name} ===",
        f"Meshes: {res['mesh_count']} | Units: {res['unit_note']}",
        f"Modules: rotor={res['module_flags']['has_rotor']}, calendar={res['module_flags']['has_calendar']}, "
        f"day={res['module_flags']['has_day_wheel']}, chrono={res['module_flags']['has_chronograph']}",
        "",
        "(a) Overall Movement Envelope (mm):",
        f"  Mainplate Ø: {env['movement_dia_mm']:.3f} mm (X={env['mainplate_xz_mm'][0]:.3f}, Z={env['mainplate_xz_mm'][1]:.3f})",
        f"  Mainplate Y: [{env['mainplate_y_mm'][0]:.3f}, {env['mainplate_y_mm'][1]:.3f}] mm",
        f"  Overall XZ:  {env['overall_xz_mm'][0]:.3f} x {env['overall_xz_mm'][1]:.3f} mm",
        f"  Overall Y:   [{env['overall_y_mm'][0]:.3f}, {env['overall_y_mm'][1]:.3f}] mm -> Total Height: {env['total_height_mm']:.3f} mm",
        "",
        "(b) Chronograph_Bridge_8500 vs. Chrono Runner Wheels:",
    ]
    if not res["chrono_checks"]:
        lines.append("  [N/A] Chronograph_Bridge_8500 not found in this GLB.")
    else:
        for c in res["chrono_checks"]:
            if c["status"] == "MISSING":
                lines.append(f"  - {c['wheel']}: MISSING")
            else:
                lines.append(
                    f"  - {c['wheel']}: {c['status']} | bridge Y=[{c['bridge_y'][0]:.3f}, {c['bridge_y'][1]:.3f}] "
                    f"wheel Y=[{c['wheel_y'][0]:.3f}, {c['wheel_y'][1]:.3f}] | "
                    f"Y gap={c['y_gap_mm']:+.3f} mm | XZ overlap={c['xz_overlap_mm'][0]:.2f}x{c['xz_overlap_mm'][1]:.2f} mm"
                )

    floating = [f for f in res["floating_checks"] if f["status"] == "FLOATING"]
    lines += [
        "",
        f"(c) Floating Jewels / Chatons / Counterbores (tol > {res['thresholds']['float_tol_mm']:.3f} mm): "
        f"{len(floating)} floating / {len(res['floating_checks'])} checked",
    ]
    for f in floating[:20]:
        lines.append(
            f"  - {f['name']}: Y=[{f['y_range'][0]:.3f}, {f['y_range'][1]:.3f}] | "
            f"nearest={f['nearest_parent']} Y={f['nearest_parent_y']} | "
            f"gap3D={f['gap_3d_mm']:.3f} mm (gapY={f['gap_y_mm']:.3f} mm)"
        )
    if not floating:
        lines.append("  None floating above threshold.")

    mv_conflicts = [c for c in res["conflicts"] if not c["decorative"] and c["side"] == "movement-side"]
    mv_internal = [
        c for c in mv_conflicts
        if "outer_ring" not in c["upper"].lower()
        and "outer_ring" not in c["lower"].lower()
        and "mainplate_100_walls" not in c["upper"].lower()
    ]
    dial_conflicts = [c for c in res["conflicts"] if not c["decorative"] and c["side"] == "dial-side"]
    dec_conflicts = [c for c in res["conflicts"] if c["decorative"]]
    lines += [
        "",
        f"(d) Teardown Order Conflicts along (0, +dY, 0) (overlap > {res['thresholds']['overlap_tol_mm']:.3f} mm):",
        f"  Movement-side structural: {len(mv_conflicts)} | Dial-side: {len(dial_conflicts)} | Counterbore/decorative: {len(dec_conflicts)}",
    ]
    for c in mv_conflicts[:20]:
        lines.append(
            f"  - [{c['lower_order']:>2}] {c['lower']} ({c['lower_key']}) Y=[{c['lower_y'][0]:.2f},{c['lower_y'][1]:.2f}] "
            f"under [{c['upper_order']:>2}] {c['upper']} ({c['upper_key']}) Y=[{c['upper_y'][0]:.2f},{c['upper_y'][1]:.2f}] | "
            f"overlap={c['overlap_mm'][0]:.2f}x{c['overlap_mm'][1]:.2f}x{c['overlap_mm'][2]:.2f} mm ({c['overlap_vol_mm3']:.3f} mm³)"
        )
    if res["unmapped_to_mainplate"]:
        lines += [
            "",
            f"Unmapped meshes defaulting to 'mainplate' ({len(res['unmapped_to_mainplate'])}): "
            + ", ".join(res["unmapped_to_mainplate"][:15])
            + (" ..." if len(res["unmapped_to_mainplate"]) > 15 else ""),
        ]
    return "\n".join(lines) + "\n"


def fmt_report_md(res: dict) -> str:
    env = res["envelope"]
    name = pathlib.Path(res["glb_path"]).name
    floating = [f for f in res["floating_checks"] if f["status"] == "FLOATING"]
    mv_conflicts = [c for c in res["conflicts"] if not c["decorative"] and c["side"] == "movement-side"]
    mv_internal = [
        c for c in mv_conflicts
        if "outer_ring" not in c["upper"].lower()
        and "outer_ring" not in c["lower"].lower()
        and "mainplate_100_walls" not in c["upper"].lower()
    ]
    dial_conflicts = [c for c in res["conflicts"] if not c["decorative"] and c["side"] == "dial-side"]
    dec_conflicts = [c for c in res["conflicts"] if c["decorative"]]

    lines = [
        f"# GLB Z-Stack & Clearance Audit: `{name}`",
        "",
        f"- **File:** `{res['glb_path']}`",
        f"- **Mesh Nodes:** {res['mesh_count']}",
        f"- **Unit Scaling:** {res['unit_note']}",
        f"- **Detected Modules:** `rotor={res['module_flags']['has_rotor']}`, "
        f"`calendar={res['module_flags']['has_calendar']}`, "
        f"`dayWheel={res['module_flags']['has_day_wheel']}`, "
        f"`chronograph={res['module_flags']['has_chronograph']}`",
        f"- **Thresholds:** `float_tol={res['thresholds']['float_tol_mm']:.3f} mm`, "
        f"`overlap_tol={res['thresholds']['overlap_tol_mm']:.3f} mm`",
        "",
        "## (a) Overall Movement Envelope",
        "",
        "| Metric | Value |",
        "| :--- | ---: |",
        f"| Mainplate Ø (max XZ) | `{env['movement_dia_mm']:.3f} mm` |",
        f"| Mainplate X × Z | `{env['mainplate_xz_mm'][0]:.3f} × {env['mainplate_xz_mm'][1]:.3f} mm` |",
        f"| Mainplate Y Range | `[{env['mainplate_y_mm'][0]:.3f}, {env['mainplate_y_mm'][1]:.3f}] mm` |",
        f"| Overall Assembly X × Z | `{env['overall_xz_mm'][0]:.3f} × {env['overall_xz_mm'][1]:.3f} mm` |",
        f"| Overall Y Range | `[{env['overall_y_mm'][0]:.3f}, {env['overall_y_mm'][1]:.3f}] mm` |",
        f"| Total Height (ΔY) | `{env['total_height_mm']:.3f} mm` |",
        "",
        "## (b) `Chronograph_Bridge_8500` vs. Chrono Runner Wheels",
        "",
    ]
    if not res["chrono_checks"]:
        lines.append("_`Chronograph_Bridge_8500` not found in this GLB._")
    else:
        lines += [
            "| Wheel | Status | Bridge Y (mm) | Wheel Y (mm) | Y Gap (mm) | XZ Overlap (mm) |",
            "| :--- | :--- | :---: | :---: | ---: | :---: |",
        ]
        for c in res["chrono_checks"]:
            if c["status"] == "MISSING":
                lines.append(f"| `{c['wheel']}` | MISSING | — | — | — | — |")
            else:
                lines.append(
                    f"| `{c['wheel']}` | **{c['status']}** | "
                    f"`[{c['bridge_y'][0]:.3f}, {c['bridge_y'][1]:.3f}]` | "
                    f"`[{c['wheel_y'][0]:.3f}, {c['wheel_y'][1]:.3f}]` | "
                    f"`{c['y_gap_mm']:+.3f}` | "
                    f"`{c['xz_overlap_mm'][0]:.2f} × {c['xz_overlap_mm'][1]:.2f}` |"
                )

    lines += [
        "",
        f"## (c) Floating Jewels, Chatons & Counterbores ({len(floating)} floating / {len(res['floating_checks'])} checked)",
        "",
    ]
    if not floating:
        lines.append("_No jewels, chatons, or counterbores exceed the float tolerance._")
    else:
        lines += [
            "| Mesh | Piece Key | Y Range (mm) | Nearest Plate/Bridge | Parent Y (mm) | 3D Gap (mm) | Y Gap (mm) |",
            "| :--- | :--- | :---: | :--- | :---: | ---: | ---: |",
        ]
        for f in floating:
            py = f"`[{f['nearest_parent_y'][0]:.3f}, {f['nearest_parent_y'][1]:.3f}]`" if f["nearest_parent_y"] else "—"
            lines.append(
                f"| `{f['name']}` | `{', '.join(f['piece_keys'])}` | "
                f"`[{f['y_range'][0]:.3f}, {f['y_range'][1]:.3f}]` | "
                f"`{f['nearest_parent']}` | {py} | "
                f"`{f['gap_3d_mm']:.3f}` | `{f['gap_y_mm']:.3f}` |"
            )

    lines += [
        "",
        "## (d) Teardown Order Conflicts Along `(0, +ΔY, 0)`",
        "",
        f"- **Movement-side structural conflicts:** {len(mv_conflicts)} ({len(mv_internal)} excluding outer ring / mainplate walls)",
        f"- **Dial-side conflicts (below mainplate bottom):** {len(dial_conflicts)}",
        f"- **Counterbore/dark-slot/decorative overlaps:** {len(dec_conflicts)}",
        "",
    ]
    if mv_internal:
        lines += [
            "### Internal Movement-Side Conflicts (Excl. Outer Ring & Mainplate Walls — Top 25 by Volume)",
            "",
            "| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |",
            "| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |",
        ]
        for c in mv_internal[:25]:
            lines.append(
                f"| `{c['lower']}` | {c['lower_order']} | `{c['lower_key']}` | "
                f"`{c['upper']}` | {c['upper_order']} | `{c['upper_key']}` | "
                f"`{c['overlap_mm'][0]:.2f}×{c['overlap_mm'][1]:.2f}×{c['overlap_mm'][2]:.2f}` | "
                f"`{c['overlap_vol_mm3']:.3f}` |"
            )
    elif mv_conflicts:
        lines += [
            "### Movement-Side Structural Conflicts (Top 30 by Overlap Volume)",
            "",
            "| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |",
            "| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |",
        ]
        for c in mv_conflicts[:30]:
            lines.append(
                f"| `{c['lower']}` | {c['lower_order']} | `{c['lower_key']}` | "
                f"`{c['upper']}` | {c['upper_order']} | `{c['upper_key']}` | "
                f"`{c['overlap_mm'][0]:.2f}×{c['overlap_mm'][1]:.2f}×{c['overlap_mm'][2]:.2f}` | "
                f"`{c['overlap_vol_mm3']:.3f}` |"
            )
    else:
        lines.append("_No movement-side structural teardown conflicts found._")

    if dial_conflicts:
        lines += [
            "",
            "### Dial-Side Conflicts (Top 15 by Overlap Volume)",
            "",
            "| Lower (Removed First) | Order | Key | Upper (Blocking +ΔY) | Order | Key | Overlap X×Y×Z (mm) | Vol (mm³) |",
            "| :--- | ---: | :--- | :--- | ---: | :--- | :---: | ---: |",
        ]
        for c in dial_conflicts[:15]:
            lines.append(
                f"| `{c['lower']}` | {c['lower_order']} | `{c['lower_key']}` | "
                f"`{c['upper']}` | {c['upper_order']} | `{c['upper_key']}` | "
                f"`{c['overlap_mm'][0]:.2f}×{c['overlap_mm'][1]:.2f}×{c['overlap_mm'][2]:.2f}` | "
                f"`{c['overlap_vol_mm3']:.3f}` |"
            )

    if res["unmapped_to_mainplate"]:
        lines += [
            "",
            f"## Note: Unmapped Meshes Defaulting to `mainplate` ({len(res['unmapped_to_mainplate'])})",
            "",
            "These meshes did not match any explicit rule in `pieceKeysForMesh()` and fell through to `['mainplate']`:",
            "",
            ", ".join(f"`{u}`" for u in res["unmapped_to_mainplate"]),
        ]

    lines.append("")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Audit GLB Z-stack clearances, floating jewels, and teardown conflicts.")
    parser.add_argument("glb", type=pathlib.Path, help="Path to input .glb file")
    parser.add_argument("--out-md", type=pathlib.Path, default=None, help="Optional path to write Markdown report")
    parser.add_argument("--unit-scale", type=float, default=None, help="Multiply GLB world units by this factor to get mm")
    parser.add_argument("--float-tol", type=float, default=0.05, help="3D gap threshold (mm) to flag floating jewels/counterbores")
    parser.add_argument("--overlap-tol", type=float, default=0.005, help="Axis overlap threshold (mm) to flag 3D collisions")
    parser.add_argument("--has-rotor", type=int, choices=[0, 1], default=None, help="Override auto-detected rotor flag")
    parser.add_argument("--has-calendar", type=int, choices=[0, 1], default=None, help="Override auto-detected calendar flag")
    parser.add_argument("--has-day-wheel", type=int, choices=[0, 1], default=None, help="Override auto-detected day-wheel flag")
    parser.add_argument("--has-chronograph", type=int, choices=[0, 1], default=None, help="Override auto-detected chronograph flag")
    args = parser.parse_args(argv)

    if not args.glb.exists():
        print(f"Error: GLB file not found: {args.glb}", file=sys.stderr)
        return 1

    res = run_audit(
        glb_path=args.glb,
        unit_scale=args.unit_scale,
        float_tol=args.float_tol,
        overlap_tol=args.overlap_tol,
        has_rotor=None if args.has_rotor is None else bool(args.has_rotor),
        has_calendar=None if args.has_calendar is None else bool(args.has_calendar),
        has_day_wheel=None if args.has_day_wheel is None else bool(args.has_day_wheel),
        has_chronograph=None if args.has_chronograph is None else bool(args.has_chronograph),
    )

    print(fmt_report_text(res))

    if args.out_md is not None:
        args.out_md.parent.mkdir(parents=True, exist_ok=True)
        args.out_md.write_text(fmt_report_md(res), encoding="utf-8")
        print(f"Wrote Markdown report: {args.out_md}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

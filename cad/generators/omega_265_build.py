"""Reproducible Build123d generator for Omega Cal. 265 / 30T2 (13''', 15J, sub-seconds).
Primary source: Published Omega 260/265 family sheets (30.50 mm, 4.05 mm height).
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from vintage_manual_core import build_vintage_manual

CFG = {
    "id": "omega-265",
    "dia_mm": 30.50,
    "height_mm": 4.05,
    "jewels": 15,
    "center_seconds": False,
    "shock_springs": False,
    "lever_set": False,
    "pallet_two_screws": False,
    "barrel_jewels": False,
    "escape_caps": False,
    "swan_neck": False,
    "plate_mat": "rose_copper",
    "bridge_mat": "rose_copper",
    "bridge_alt": "rose_copper_alt",
    "cock_mat": "rose_copper_cock",
    "bal_mat": "warm_gold",
    "hair_mat": "blued_steel",
    "hand_mat": "polished_steel",
    "refs": {"barrel": "1001", "train": "1003", "pallet": "1005", "balance": "1006"},
}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    build_vintage_manual(CFG, args.out_dir)

"""Reproducible Build123d generator for Omega Cal. 601 (12.5''', 17J, sweep seconds).
Primary source: Published Omega TG-19-C-103 specs (27.90 mm casing, 3.35 mm height).
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from vintage_manual_core import build_vintage_manual

CFG = {
    "id": "omega-601",
    "dia_mm": 27.90,
    "height_mm": 3.35,
    "jewels": 17,
    "center_seconds": True,
    "shock_springs": True,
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
    "refs": {"barrel": "105", "train": "106", "pallet": "125", "balance": "121"},
}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    build_vintage_manual(CFG, args.out_dir)

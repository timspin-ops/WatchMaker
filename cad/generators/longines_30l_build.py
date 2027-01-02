"""Reproducible Build123d generator for Longines Cal. 30L (13.25''', 17J, sub-seconds).
Primary source: Published Longines 30L/30LS spare-parts list (30.00 mm, 4.00 mm height).
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from vintage_manual_core import build_vintage_manual

CFG = {
    "id": "longines-30l",
    "dia_mm": 30.00,
    "height_mm": 4.00,
    "jewels": 17,
    "center_seconds": False,
    "shock_springs": True,
    "lever_set": False,
    "pallet_two_screws": False,
    "barrel_jewels": False,
    "escape_caps": False,
    "swan_neck": False,
    "plate_mat": "perlage_nickel",
    "bridge_mat": "brushed_steel",
    "bridge_alt": "brushed_steel_alt",
    "cock_mat": "brushed_steel_cock",
    "bal_mat": "warm_gold",
    "hair_mat": "blued_steel",
    "hand_mat": "polished_steel",
    "refs": {"barrel": "121", "train": "125", "pallet": "125", "balance": "110"},
}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    build_vintage_manual(CFG, args.out_dir)

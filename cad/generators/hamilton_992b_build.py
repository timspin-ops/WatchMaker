"""Reproducible Build123d generator for Hamilton Grade 992B (16s, 21J, lever-set).
Primary source: Public-domain U.S. War Dept. TM 9-1575 (April 1945), Ch. 2 Sec. II.
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from vintage_manual_core import build_vintage_manual

CFG = {
    "id": "hamilton-992b",
    "dia_mm": 43.18,
    "height_mm": 7.80,
    "jewels": 21,
    "center_seconds": False,
    "shock_springs": False,
    "lever_set": True,
    "pallet_two_screws": True,
    "barrel_jewels": True,
    "escape_caps": True,
    "swan_neck": True,
    "plate_mat": "perlage_nickel",
    "bridge_mat": "brushed_steel",
    "bridge_alt": "brushed_steel_alt",
    "cock_mat": "brushed_steel_cock",
    "bal_mat": "warm_gold",
    "hair_mat": "blued_steel",
    "hand_mat": "blued_steel",
    "refs": {"barrel": "105", "train": "106", "pallet": "125", "balance": "121"},
}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    build_vintage_manual(CFG, args.out_dir)

"""Reproducible Build123d generator for Bulova Cal. 10AK (10.5''', 15J, sub-seconds).
Primary source: Public-domain U.S. War Dept. TM 9-1575 (April 1945), Ch. 2 Sec. VIII.
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from vintage_manual_core import build_vintage_manual

CFG = {
    "id": "bulova-10ak",
    "dia_mm": 23.80,
    "height_mm": 4.20,
    "jewels": 15,
    "center_seconds": False,
    "shock_springs": False,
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
    "refs": {"barrel": "105", "train": "106", "pallet": "125", "balance": "121"},
}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    build_vintage_manual(CFG, args.out_dir)

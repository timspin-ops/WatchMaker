"""Reproducible Build123d generator for Hermle 130 (8-day floating-balance mantel clock)."""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from vintage_clock_core import build_vintage_clock

CFG = {
    "id": "hermle-130", "shape": "round", "width_mm": 90.0, "height_mm": 90.0, "depth_mm": 30.0,
    "plate_t": 2.2, "plate_mat": "gilt_gold", "gear_mat": "warm_gold",
    "drive": "barrels", "escapement": "platform_balance", "strike": "bell_hammer",
}
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out-dir", required=True)
    build_vintage_clock(CFG, ap.parse_args().out_dir)

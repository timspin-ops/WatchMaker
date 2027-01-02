"""Reproducible Build123d generator for Regula 34 (8-day two-weight Black Forest cuckoo clock)."""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from vintage_clock_core import build_vintage_clock

CFG = {
    "id": "regula-34", "shape": "rect", "width_mm": 85.0, "height_mm": 76.0, "depth_mm": 28.0,
    "plate_t": 2.0, "plate_mat": "warm_brass", "gear_mat": "warm_gold",
    "drive": "weights", "escapement": "verge_pendulum", "strike": "cuckoo_bellows",
}
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out-dir", required=True)
    build_vintage_clock(CFG, ap.parse_args().out_dir)

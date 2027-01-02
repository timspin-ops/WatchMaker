"""Reproducible Build123d generator for Seth Thomas #89 (American 8-day brass mantel clock)."""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from vintage_clock_core import build_vintage_clock

CFG = {
    "id": "seth-thomas-89", "shape": "rect", "width_mm": 100.0, "height_mm": 100.0, "depth_mm": 34.34,
    "plate_t": 2.4, "plate_mat": "warm_brass", "gear_mat": "warm_gold",
    "drive": "open_springs", "escapement": "recoil_pendulum", "strike": "gong_coil",
}
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out-dir", required=True)
    build_vintage_clock(CFG, ap.parse_args().out_dir)

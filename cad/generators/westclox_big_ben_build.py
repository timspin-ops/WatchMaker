"""Reproducible Build123d generator for Westclox Big Ben (Style 5/6/7 wind-up alarm clock)."""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from vintage_clock_core import build_vintage_clock

CFG = {
    "id": "westclox-big-ben", "shape": "round", "width_mm": 73.0, "height_mm": 73.0, "depth_mm": 31.8,
    "plate_t": 1.6, "plate_mat": "brushed_steel", "gear_mat": "warm_brass",
    "drive": "alarm_springs", "escapement": "pin_pallet", "strike": "alarm_bell",
}
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out-dir", required=True)
    build_vintage_clock(CFG, ap.parse_args().out_dir)

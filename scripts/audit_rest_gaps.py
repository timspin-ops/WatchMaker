"""Rest-state ("unexploded") gap check: do bridges/cocks sit on the mainplate at explode=0?
Usage: python3.13 scripts/audit_rest_gaps.py [glb ...]   (default: all Web3D GLBs)
A real bridge seats on mainplate pillars, so its lowest face should be ~0 mm above the mainplate top
(or on a named pillar). Large gaps mean the model looks slightly exploded even at 0%.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from audit_glb_zstack import load_glb_json, extract_mesh_boxes

WEB = pathlib.Path(__file__).resolve().parents[1] / "PalletAndPinion/Resources/Web3D"
SKIP = ("jewel", "chaton", "counterbore", "screw", "slot_dark", "well_walls", "watchcase", "outer_ring", "spacer")

def main(paths):
    for p in paths:
        boxes, scale, _ = extract_mesh_boxes(load_glb_json(p))
        plates = [b for b in boxes if "mainplate" in b.name.lower() and not any(s in b.name.lower() for s in SKIP)]
        if not plates:
            print(f"{p.stem}: no mainplate found"); continue
        top = max(b.max_y for b in plates)
        rows = []
        for b in boxes:
            lo = b.name.lower()
            if any(s in lo for s in SKIP): continue
            if ("bridge" in lo or "cock" in lo) and "pillar" not in lo:
                rows.append((b.min_y - top, b.name, b.min_y))
        rows.sort(reverse=True)
        print(f"\n== {p.stem}: mainplate top Y={top:.3f} mm ==")
        for gap, name, miny in rows:
            flag = "GAP" if gap > 0.05 else "ok"
            print(f"  {flag:3} {gap:+7.3f} mm  {name}  (bottom Y={miny:.3f})")

if __name__ == "__main__":
    args = [pathlib.Path(a) for a in sys.argv[1:]] or sorted(WEB.glob("*.glb"))
    main(args)

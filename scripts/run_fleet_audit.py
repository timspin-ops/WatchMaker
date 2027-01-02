#!/usr/bin/env python3
"""Fleet Z-stack audit: runs audit_glb_zstack.run_audit on every Web3D GLB.

Outputs (under cad/audits/): <caliber>_zstack_report.md, fleet_summary.json, fleet_summary.md
Modes: --write-baseline, --baseline fleet_summary.json (exit 1 on regression). Stdlib only.
"""
from __future__ import annotations
import argparse, importlib.util, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
GLB_DIR = ROOT / "PalletAndPinion" / "Resources" / "Web3D"
OUT_DIR = ROOT / "cad" / "audits"
METRICS = ("floating", "internal_conflicts", "dial_conflicts", "unmapped")


def load_auditor():
    spec = importlib.util.spec_from_file_location("audit_glb_zstack", ROOT / "scripts" / "audit_glb_zstack.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["audit_glb_zstack"] = mod
    spec.loader.exec_module(mod)
    return mod


def summarize(res: dict) -> dict:
    conf = res["conflicts"]
    internal = [c for c in conf if c["side"] == "movement-side"]
    dial = [c for c in conf if c["side"] == "dial-side"]
    return {
        "meshes": res["mesh_count"],
        "total_height_mm": round(res["envelope"]["total_height_mm"], 4),
        "floating": sum(1 for f in res["floating_checks"] if f["status"] == "FLOATING"),
        "internal_conflicts": len(internal),
        "internal_conflicts_nondecorative": sum(1 for c in internal if not c["decorative"]),
        "dial_conflicts": len(dial),
        "unmapped": len(res["unmapped_to_mainplate"]),
    }


def build_md(fleet: dict) -> str:
    rows = sorted(fleet.items(), key=lambda kv: (-(kv[1]["floating"] + kv[1]["internal_conflicts"] + kv[1]["dial_conflicts"]), kv[0]))
    L = ["# Fleet Z-Stack Audit Summary", "",
         "Leaderboard, worst first (floating + internal + dial conflicts).", "",
         "| # | Caliber | Meshes | Height mm | Floating | Internal conflicts | Dial conflicts | Unmapped |",
         "|---|---------|-------:|----------:|---------:|-------------------:|---------------:|---------:|"]
    for i, (k, v) in enumerate(rows, 1):
        L.append(f"| {i} | {k} | {v['meshes']} | {v['total_height_mm']:.3f} | {v['floating']} | "
                 f"{v['internal_conflicts']} | {v['dial_conflicts']} | {v['unmapped']} |")
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--baseline", type=pathlib.Path, help="fleet_summary.json to compare against; exit 1 on regression")
    p.add_argument("--write-baseline", action="store_true", help="write result as cad/audits/fleet_baseline.json")
    p.add_argument("--glb-dir", type=pathlib.Path, default=GLB_DIR)
    p.add_argument("--out-dir", type=pathlib.Path, default=OUT_DIR)
    a = p.parse_args(argv)

    aud = load_auditor()
    a.out_dir.mkdir(parents=True, exist_ok=True)
    fleet = {}
    for glb in sorted(a.glb_dir.glob("*.glb")):
        res = aud.run_audit(glb)
        (a.out_dir / f"{glb.stem}_zstack_report.md").write_text(aud.fmt_report_md(res), encoding="utf-8")
        fleet[glb.stem] = summarize(res)
    doc = {"calibers": fleet}
    (a.out_dir / "fleet_summary.json").write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (a.out_dir / "fleet_summary.md").write_text(build_md(fleet), encoding="utf-8")
    print(build_md(fleet))

    if a.write_baseline:
        bp = a.out_dir / "fleet_baseline.json"
        bp.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"Wrote baseline: {bp}")

    if a.baseline:
        base = json.loads(a.baseline.read_text(encoding="utf-8")).get("calibers", {})
        bad = []
        for cid, b in base.items():
            cur = fleet.get(cid)
            if cur is None:
                bad.append(f"{cid}: missing from current audit")
                continue
            for m in METRICS:
                if cur[m] > b.get(m, 0):
                    bad.append(f"{cid}: {m} {b.get(m, 0)} -> {cur[m]}")
        if bad:
            print("REGRESSIONS:\n  " + "\n  ".join(bad))
            return 1
        print("No regressions vs baseline.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

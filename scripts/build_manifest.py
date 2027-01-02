#!/usr/bin/env python3
"""Regenerate cad/qa/verification_manifest.json. G1 from fleet_summary.json; others stay not_run
(existing non-not_run gate values and tiers are preserved, never invented)."""
import json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
cal = json.loads((ROOT / "PalletAndPinion/Resources/calibers.json").read_text(encoding="utf-8"))
fleet = json.loads((ROOT / "cad/audits/fleet_summary.json").read_text(encoding="utf-8"))["calibers"]
swift = (ROOT / "PalletAndPinion/Views/WatchGLBViewer.swift").read_text(encoding="utf-8")
block = re.search(r"familyBaseMap: \[String: String\] = \[(.*?)\n    \]", swift, re.S).group(1)
fmap = dict(re.findall(r'"([^"]+)":\s*"([^"]+)"', block))
out_path = ROOT / "cad/qa/verification_manifest.json"
old = {}
if out_path.exists():
    old = {e["id"]: e for e in json.loads(out_path.read_text(encoding="utf-8"))["calibers"]}
NR = {"status": "not_run", "notes": ""}
entries = []
for c in cal:
    cid = c["id"]
    own = (ROOT / f"PalletAndPinion/Resources/Web3D/{cid}.glb").exists()
    src = cid if own else fmap.get(cid)
    assert src in fleet, f"no GLB audit for {cid} -> {src}"
    f = fleet[src]
    ok = f["floating"] == 0 and f["internal_conflicts"] == 0
    shared = src != cid
    g1 = {"status": "pass" if ok else "fail",
          "notes": f"audit of {src}.glb" + (" (shared base, not this caliber's own geometry)" if shared else "") +
                   f": floating={f['floating']}, internal_conflicts={f['internal_conflicts']} "
                   f"(non-decorative {f['internal_conflicts_nondecorative']}), dial_conflicts={f['dial_conflicts']}"}
    gates = {"G1_zstack": g1}
    prev = old.get(cid, {}).get("gates", {})
    for g in ("G2_techsheet_overlay", "G3_caliper", "G4_watchmaker_signoff"):
        gates[g] = prev.get(g, dict(NR))
    entries.append({"id": cid, "glbSource": src, "sharedBase": shared, "gates": gates,
                    "tier": old.get(cid, {}).get("tier", "illustrativeCAD")})
out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(json.dumps({"schema": 1, "calibers": entries}, indent=2) + "\n", encoding="utf-8")
print(f"wrote {len(entries)} entries")

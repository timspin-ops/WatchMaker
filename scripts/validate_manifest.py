#!/usr/bin/env python3
"""Validate cad/qa/verification_manifest.json against calibers.json; print a table; exit 1 on errors."""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
GATES = ("G1_zstack", "G2_techsheet_overlay", "G3_caliper", "G4_watchmaker_signoff")
STATES = {"not_run", "fail", "pass"}
REQ = {"illustrativeCAD": (), "techSheetChecked": GATES[:2], "caliperVerified": GATES[:3], "watchmakerReviewed": GATES}


def main() -> int:
    cal = json.loads((ROOT / "PalletAndPinion/Resources/calibers.json").read_text(encoding="utf-8"))
    man = json.loads((ROOT / "cad/qa/verification_manifest.json").read_text(encoding="utf-8"))["calibers"]
    ids = [c["id"] for c in cal]
    by = {e.get("id"): e for e in man}
    errs = []
    if len(by) != len(man):
        errs.append("duplicate ids in manifest")
    for i in ids:
        if i not in by: errs.append(f"{i}: missing from manifest")
    for i in by:
        if i not in ids: errs.append(f"{i}: not in calibers.json")
    glbs = {p.stem for p in (ROOT / "PalletAndPinion/Resources/Web3D").glob("*.glb")}
    print(f"{'id':<18}{'glbSource':<18}{'shared':<7}{'G1':<8}{'G2':<8}{'G3':<8}{'G4':<8}tier")
    for i in ids:
        e = by.get(i)
        if not e: continue
        g = e.get("gates", {})
        st = []
        for n in GATES:
            s = g.get(n, {}).get("status")
            if s not in STATES: errs.append(f"{i}: gate {n} invalid status {s!r}")
            st.append(s or "?")
        if e.get("glbSource") not in glbs: errs.append(f"{i}: glbSource {e.get('glbSource')!r} has no GLB")
        if e.get("sharedBase") != (e.get("glbSource") != i): errs.append(f"{i}: sharedBase inconsistent with glbSource")
        t = e.get("tier")
        if t not in REQ: errs.append(f"{i}: unknown tier {t!r}")
        else:
            miss = [n for n in REQ[t] if g.get(n, {}).get("status") != "pass"]
            if miss: errs.append(f"{i}: tier {t} requires pass on {', '.join(miss)}")
        print(f"{i:<18}{str(e.get('glbSource')):<18}{str(e.get('sharedBase')):<7}" + "".join(f"{s:<8}" for s in st) + str(t))
    print(f"\n{len(man)} entries, {len(ids)} calibers, {len(errs)} error(s)")
    for x in errs: print("ERROR:", x)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())

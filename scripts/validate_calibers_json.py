"""CI guard: verifies PalletAndPinion/Resources/calibers.json matches HorologyModels.swift Codable types strictly."""
import json, pathlib, sys

path = pathlib.Path("PalletAndPinion/Resources/calibers.json")
cals = json.loads(path.read_text(encoding="utf-8"))
assert isinstance(cals, list) and len(cals) >= 35, f"Expected >=35 calibers, got {len(cals)}"

def check_type(errs, where, obj, spec):
    for k, typ, opt in spec:
        if k not in obj or obj[k] is None:
            if not opt:
                errs.append(f"{where}: MISSING/NULL '{k}'")
            continue
        v = obj[k]
        if typ == "int" and (not isinstance(v, int) or isinstance(v, bool)):
            errs.append(f"{where}.{k}: expected int, got {type(v).__name__}")
        elif typ == "float" and (not isinstance(v, (int, float)) or isinstance(v, bool)):
            errs.append(f"{where}.{k}: expected float, got {type(v).__name__}")
        elif typ == "bool" and not isinstance(v, bool):
            errs.append(f"{where}.{k}: expected bool, got {type(v).__name__}")
        elif typ == "str" and not isinstance(v, str):
            errs.append(f"{where}.{k}: expected str, got {type(v).__name__}")
        elif typ == "strlist" and (not isinstance(v, list) or not all(isinstance(x, str) for x in v)):
            errs.append(f"{where}.{k}: expected [str], got {type(v).__name__}")

CAL_SPEC = [("id","str",False),("name","str",False),("compatibilityNote","str",False),("summary","str",False),("windingType","str",False),("complications","strlist",False),("difficulty","str",False)]
SPECS_SPEC = [("diameterMM","str",False),("heightMM","str",False),("jewels","int",False),("vph","int",False),("frequencyHz","str",False),("powerReserveHours","str",False),("liftAngleDeg","int",False),("stemTap","str",False),("screwCountApprox","int",False),("hacking","bool",False),("handWinding","bool",False)]
L3D_SPEC = [("hasRotor","bool",False),("hasChronograph","bool",False),("hasCalendar","bool",False),("hasDayWheel","bool",False),("hasGMTHand","bool",False),("radiusScale","float",False),("thicknessScale","float",False),("finish","str",False)]
PART_SPEC = [("id","str",False),("name","str",False),("subAssembly","str",False),("quantity","int",False),("referenceCode","str",False),("dimensions","str",True),("imageName","str",False),("cleaningRule","str",False),("oilType","str",False),("benchTip","str",False)]
STEP_SPEC = [("id","str",False),("order","int",False),("title","str",False),("subAssembly","str",False),("instruction","str",False),("hints","strlist",False),("caution","str",True),("tools","strlist",False),("recommendedTray","str",False),("recommendedBasket","str",False),("rebuildOilCue","str",False),("rebuildCheck","str",False)]
TS_SPEC = [("id","str",False),("symptom","str",False),("causeAndFix","str",False),("relatedSubAssembly","str",False)]

VALID_CLEANING = {"Ultrasonic Safe", "Fine Mesh Basket", "Hand Clean Only — No Ultrasonic!"}
VALID_BASKET = {"Case / Rotor", "Plates & Bridges", "Wheels & Pinions", "Hand-Clean Only"}
VALID_SUB = {"rotor", "balance", "pallet", "geartrain", "mainplate", "keylessCalendar", "chronograph"}
VALID_WIND = {"Automatic", "Manual", "Chronograph"}
VALID_DIFF = {"Beginner", "Intermediate", "Advanced"}

errs = []
seen_c = set()
for c in cals:
    cid = c.get("id", "?")
    if cid in seen_c: errs.append(f"DUP CALIBER: {cid}")
    seen_c.add(cid)
    check_type(errs, cid, c, CAL_SPEC)
    if c.get("windingType") not in VALID_WIND: errs.append(f"{cid}: bad windingType")
    if c.get("difficulty") not in VALID_DIFF: errs.append(f"{cid}: bad difficulty")
    check_type(errs, f"{cid}.specs", c.get("specs", {}), SPECS_SPEC)
    check_type(errs, f"{cid}.layer3D", c.get("layer3D", {}), L3D_SPEC)
    seen_p = set()
    for pt in c.get("parts", []):
        pid = pt.get("id", "?")
        if pid in seen_p: errs.append(f"{cid}: DUP PART {pid}")
        seen_p.add(pid)
        check_type(errs, f"{cid}.part[{pid}]", pt, PART_SPEC)
        if pt.get("cleaningRule") not in VALID_CLEANING: errs.append(f"{cid}.part[{pid}]: bad cleaningRule")
        if pt.get("subAssembly") not in VALID_SUB: errs.append(f"{cid}.part[{pid}]: bad subAssembly")
    seen_s = set()
    for idx, st in enumerate(c.get("steps", []), 1):
        sid = st.get("id", "?")
        if sid in seen_s: errs.append(f"{cid}: DUP STEP {sid}")
        seen_s.add(sid)
        if st.get("order") != idx: errs.append(f"{cid}.step[{sid}]: order {st.get('order')} != {idx}")
        check_type(errs, f"{cid}.step[{sid}]", st, STEP_SPEC)
        if st.get("recommendedBasket") not in VALID_BASKET: errs.append(f"{cid}.step[{sid}]: bad basket")
        if st.get("subAssembly") not in VALID_SUB: errs.append(f"{cid}.step[{sid}]: bad subAssembly")
    for ts in c.get("troubleshooting", []):
        check_type(errs, f"{cid}.ts[{ts.get('id')}]", ts, TS_SPEC)
        if ts.get("relatedSubAssembly") not in VALID_SUB: errs.append(f"{cid}.ts[{ts.get('id')}]: bad subAssembly")

if errs:
    print(f"CALIBER JSON VALIDATION FAILED ({len(errs)} errors):", file=sys.stderr)
    for e in errs[:40]:
        print(" ", e, file=sys.stderr)
    sys.exit(1)

print(f"OK: {len(cals)} calibers ({sum(len(c['parts']) for c in cals)} parts, {sum(len(c['steps']) for c in cals)} steps, {sum(len(c['troubleshooting']) for c in cals)} ts) passed strict Swift Codable validation.")

# -*- coding: utf-8 -*-
import json, os
ROOT = r"G:\workplace\westlake\yungu_blend_project\audit_iter11"
fp = json.load(open(os.path.join(ROOT, "data", "fingerprints.json"), encoding="utf-8"))
tags = ["baseline_iter8", "fix01", "fix02", "final"]
out = {"final_changed": [], "steps": [], "g_group_untouched": {}, "counts": {}}
G = ["30 Stadium", "12 Academic Hall", "13 Library", "14 Pen Tower | 108 m", "28 East | annex",
     "04 Bridges | 01", "04 Bridges | 02", "04 Bridges | 03", "04 Bridges | 05"]
for t in ["original", "baseline_iter6", "baseline_iter8", "fix01", "fix02", "final"]:
    c = fp[t]["counts"]
    out["counts"][t] = {"objects": c["objects"], "materials": c["materials"], "collections": c["collections"], "images": c["images"],
                        "materials_same_as_original": fp[t]["materials"] == fp["original"]["materials"],
                        "collections_same_as_original": fp[t]["collections"] == fp["original"]["collections"],
                        "images_same_as_original": fp[t]["images"] == fp["original"]["images"]}
for i in range(1, len(tags)):
    a, b = fp[tags[i - 1]], fp[tags[i]]
    ch = []
    for n in sorted(set(a["objects"]) | set(b["objects"])):
        ea, eb = a["objects"].get(n), b["objects"].get(n)
        if ea != eb:
            f = sorted(k for k in set((ea or {}).keys()) | set((eb or {}).keys()) if (ea or {}).get(k) != (eb or {}).get(k))
            ch.append({"object": n, "fields": f, "verts_before": (ea or {}).get("verts"), "verts_after": (eb or {}).get("verts"),
                       "bbox_before": (ea or {}).get("bbox"), "bbox_after": (eb or {}).get("bbox")})
    out["steps"].append({"from": tags[i - 1], "to": tags[i], "changed": ch})
a, b = fp["baseline_iter8"], fp["final"]
for n in sorted(a["objects"]):
    ea, eb = a["objects"][n], b["objects"][n]
    if ea != eb:
        out["final_changed"].append({"object": n, "fields": sorted(k for k in set(ea) | set(eb) if ea.get(k) != eb.get(k)),
                                     "verts_before": ea.get("verts"), "verts_after": eb.get("verts"),
                                     "bbox_before": ea.get("bbox"), "bbox_after": eb.get("bbox")})
for n in G:
    ea, eb = a["objects"][n], b["objects"][n]
    out["g_group_untouched"][n] = all(ea.get(k) == eb.get(k) for k in ("co_hash", "w_hash", "mat_hash", "normal_hash", "matrix", "bbox", "verts", "slots"))
for t in ["baseline_iter6", "baseline_iter8"]:
    d = []
    for n in sorted(fp["original"]["objects"]):
        if fp["original"]["objects"][n] != fp[t]["objects"].get(n):
            d.append(n)
    out["vs_original_" + t] = d
json.dump(out, open(os.path.join(ROOT, "data", "chain_diff.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("final changed:", [c["object"] for c in out["final_changed"]])
print("G untouched:", out["g_group_untouched"])
for s in out["steps"]:
    print(s["to"], [(c["object"], c["fields"], c["verts_before"], c["verts_after"]) for c in s["changed"]])
print("counts:", out["counts"])
print("vs original (baseline_iter6):", out["vs_original_baseline_iter6"])
print("vs original (baseline_iter8):", out["vs_original_baseline_iter8"])

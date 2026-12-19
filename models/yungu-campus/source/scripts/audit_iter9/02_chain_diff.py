# -*- coding: utf-8 -*-
import json, os
ROOT = r"G:\workplace\westlake\yungu_blend_project\audit_iter9"
fp = json.load(open(os.path.join(ROOT, "data", "fingerprints.json"), encoding="utf-8"))
tags = list(fp.keys())
out = {"counts": {}, "steps": [], "final_changed": [], "g_group_untouched": {}}
G = ["30 Stadium", "12 Academic Hall", "13 Library", "14 Pen Tower | 108 m", "28 East | annex",
     "04 Bridges | 01", "04 Bridges | 02", "04 Bridges | 03", "04 Bridges | 05"]
for t in tags:
    c = fp[t]["counts"]
    out["counts"][t] = {"objects": c["objects"], "meshes": c["meshes"], "materials": c["materials"], "collections": c["collections"],
                        "images": c["images"], "node_groups": c["node_groups"],
                        "materials_same_as_original": fp[t]["materials"] == fp["original"]["materials"],
                        "collections_same_as_original": fp[t]["collections"] == fp["original"]["collections"],
                        "images_same_as_original": fp[t]["images"] == fp["original"]["images"]}
for i in range(2, len(tags)):
    a, b = fp[tags[i - 1]], fp[tags[i]]
    ch = []
    for n in sorted(set(a["objects"]) | set(b["objects"])):
        ea, eb = a["objects"].get(n), b["objects"].get(n)
        if ea != eb:
            f = sorted(k for k in set((ea or {}).keys()) | set((eb or {}).keys()) if (ea or {}).get(k) != (eb or {}).get(k))
            ch.append({"object": n, "fields": f, "verts_before": (ea or {}).get("verts"), "verts_after": (eb or {}).get("verts"),
                       "bbox_before": (ea or {}).get("bbox"), "bbox_after": (eb or {}).get("bbox"),
                       "slots_before": (ea or {}).get("slots"), "slots_after": (eb or {}).get("slots")})
    out["steps"].append({"from": tags[i - 1], "to": tags[i], "changed": ch})
a, b = fp["baseline_iter6"], fp["final"]
for n in sorted(a["objects"]):
    ea, eb = a["objects"][n], b["objects"][n]
    if ea != eb:
        out["final_changed"].append({"object": n, "fields": sorted(k for k in set(ea) | set(eb) if ea.get(k) != eb.get(k)),
                                     "verts_before": ea.get("verts"), "verts_after": eb.get("verts"),
                                     "bbox_before": ea.get("bbox"), "bbox_after": eb.get("bbox"),
                                     "slots_before": ea.get("slots"), "slots_after": eb.get("slots")})
for n in G:
    ea, eb = a["objects"][n], b["objects"][n]
    out["g_group_untouched"][n] = all(ea.get(k) == eb.get(k) for k in ("co_hash", "w_hash", "mat_hash", "normal_hash", "matrix", "bbox", "verts", "slots"))
json.dump(out, open(os.path.join(ROOT, "data", "chain_diff.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("final changed:", [c["object"] for c in out["final_changed"]])
print("G untouched:", out["g_group_untouched"])
for s in out["steps"]:
    print(s["to"], [(c["object"], c["fields"]) for c in s["changed"]])
print("counts:", {t: (v["objects"], v["materials"], v["collections"], v["images"]) for t, v in out["counts"].items()})
print("mats same:", all(v["materials_same_as_original"] for v in out["counts"].values()), "coll same:", all(v["collections_same_as_original"] for v in out["counts"].values()))

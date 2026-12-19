# -*- coding: utf-8 -*-
import json, os
ROOT = r"G:\workplace\westlake\yungu_blend_project\audit_iter5"
fp = json.load(open(os.path.join(ROOT, "data", "fingerprints.json"), encoding="utf-8"))
tags = ["original", "step19"] + ["fix%02d" % i for i in range(1, 10)] + ["final"]
G_GROUP = ["30 Stadium", "12 Academic Hall", "13 Library", "14 Pen Tower | 108 m", "28 East | annex",
           "04 Bridges | 01", "04 Bridges | 02", "04 Bridges | 03", "04 Bridges | 05"]
out = {"counts": {}, "steps": [], "final_changed": [], "g_group_untouched": {}}
for t in tags:
    c = fp[t]["counts"]
    out["counts"][t] = {"objects": c["objects"], "meshes": c["meshes"], "materials": c["materials"],
                        "collections": c["collections"], "images": c["images"], "node_groups": c["node_groups"],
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
                       "bbox_before": (ea or {}).get("bbox"), "bbox_after": (eb or {}).get("bbox")})
    out["steps"].append({"from": tags[i - 1], "to": tags[i], "changed": ch})
a, b = fp["step19"], fp["final"]
for n in sorted(a["objects"]):
    ea, eb = a["objects"][n], b["objects"][n]
    if ea != eb:
        f = sorted(k for k in set(ea) | set(eb) if ea.get(k) != eb.get(k))
        out["final_changed"].append({"object": n, "fields": f, "verts_before": ea.get("verts"), "verts_after": eb.get("verts"),
                                     "slots_before": ea.get("slots"), "slots_after": eb.get("slots")})
for n in G_GROUP:
    ea, eb = a["objects"][n], b["objects"][n]
    out["g_group_untouched"][n] = all(ea.get(k) == eb.get(k) for k in ("co_hash", "w_hash", "mat_hash", "normal_hash", "matrix", "bbox", "verts", "slots"))
json.dump(out, open(os.path.join(ROOT, "data", "chain_diff.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("final changed objects:", [c["object"] for c in out["final_changed"]])
print("G group untouched:", out["g_group_untouched"])
for s in out["steps"]:
    print(s["to"], [c["object"] for c in s["changed"]])
print("counts stable:", all(v["objects"] == 71 and v["materials"] == 29 and v["collections"] == 10 for v in out["counts"].values()),
      "mats same:", all(v["materials_same_as_original"] for v in out["counts"].values()),
      "collections same:", all(v["collections_same_as_original"] for v in out["counts"].values()))
# step19 vs original (should match step13..19 changes only, i.e. unchanged for G group etc)
print("step19 vs original changed:", sorted(n for n in fp["original"]["objects"] if fp["original"]["objects"][n] != fp["step19"]["objects"].get(n)))

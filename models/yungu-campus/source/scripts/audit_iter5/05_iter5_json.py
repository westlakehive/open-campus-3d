# -*- coding: utf-8 -*-
import json, os
from PIL import Image, ImageDraw

ROOT = r"G:\workplace\westlake\yungu_blend_project"
D4 = os.path.join(ROOT, "audit_iter4", "data")
D5 = os.path.join(ROOT, "audit_iter5", "data")
OUTDIR = os.path.join(ROOT, "audit_iter5", "overlays")

V4 = {b["bridge"]: b for b in json.load(open(os.path.join(D4, "vertical_audit.json"), encoding="utf-8"))}
V5 = {b["bridge"]: b for b in json.load(open(os.path.join(D5, "vertical_audit.json"), encoding="utf-8"))}
OR4 = json.load(open(os.path.join(D4, "deck_orientation.json"), encoding="utf-8"))
OR5 = json.load(open(os.path.join(D5, "deck_orientation.json"), encoding="utf-8"))
C5 = json.load(open(os.path.join(D5, "iter5_checks.json"), encoding="utf-8"))
CH = json.load(open(os.path.join(D5, "chain_diff.json"), encoding="utf-8"))
FP = json.load(open(os.path.join(D5, "fingerprints.json"), encoding="utf-8"))
R4 = json.load(open(os.path.join(D4, "metrics_roads.json"), encoding="utf-8"))
R5 = json.load(open(os.path.join(D5, "metrics_roads.json"), encoding="utf-8"))
G4 = json.load(open(os.path.join(D4, "metrics_roads_followup.json"), encoding="utf-8"))
G5 = json.load(open(os.path.join(D5, "metrics_roads_followup.json"), encoding="utf-8"))
M5 = {b["id"]: b for b in json.load(open(os.path.join(D5, "metrics_bridges.json"), encoding="utf-8"))}
M4 = {b["id"]: b for b in json.load(open(os.path.join(D4, "metrics_bridges.json"), encoding="utf-8"))}
A5 = json.load(open(os.path.join(D5, "aprons.json"), encoding="utf-8")) if os.path.exists(os.path.join(D5, "aprons.json")) else C5.get("aprons", {})


def ends(v):
    e = {x["end"]: x for x in v["ends"]}
    return e


n_items = []
# N01
a4, b4 = ends(V4[24]), ends(V5[24])
n_items.append({"id": "N01", "status": "已解决", "object": "04 Bridges | 24 + 03 Streets/markings",
                "before": "桥面盒 %.1f° / 长轴 %.1f°；bbox y -249.8..-232.2；台阶 西 +%.3f 东 +%.3f；石缘顶 0.88；桥面法线朝下" % (
                    OR4["24"]["deck_box_deg"], OR4["24"]["long_axis_bearing"], ends(V4[24])["A"]["step_m"], ends(V4[24])["B"]["step_m"]),
                "after": "桥面盒 %.1f° / 长轴 %.1f°；bbox 167.2..203.2 × -246.8..-235.5；台阶 西 +%.3f 东 +%.3f；石缘 0.657；中心最高面 nz %+.2f" % (
                    OR5["24"]["deck_box_deg"], OR5["24"]["long_axis_bearing"], a4["A"]["step_m"] if False else ends(V5[24])["A"]["step_m"], ends(V5[24])["B"]["step_m"],
                    C5["normals_iter5"]["24"]["centre_top_nz"]),
                "note": "cov A 0.68（斜交桥台口径）B 1.0；桥-路重叠 40.9→6.6 m²；几何回原 bbox；渲染同角度见 compare_user_vs_after.jpg"})
# N02
n_items.append({"id": "N02", "status": "已解决", "object": "04 Bridges | 11 西端（+03 Streets）",
                "before": "台阶 +%.3f，cov %.2f，road %.2f" % (ends(V4[11])["B"]["step_m"], ends(V4[11])["B"]["end_face_road_cov"], ends(V4[11])["B"]["road_z"]),
                "after": "台阶 +%.3f，cov %.2f，road %.2f" % (ends(V5[11])["B"]["step_m"], ends(V5[11])["B"]["end_face_road_cov"], ends(V5[11])["B"]["road_z"]),
                "note": "8 级 paving 台阶下到红步道（render_b11_after_west.png）"})
# N03
n_items.append({"id": "N03", "status": "已解决", "object": "04 Bridges | 14 y=-88 端（+03 Streets）",
                "before": "台阶 +%.3f，cov %.2f" % (ends(V4[14])["B"]["step_m"], ends(V4[14])["B"]["end_face_road_cov"]),
                "after": "台阶 +%.3f，cov %.2f" % (ends(V5[14])["B"]["step_m"], ends(V5[14])["B"]["end_face_road_cov"]),
                "note": "4 段台阶（landing + 3 级）下到红步道"})
# N04
n_items.append({"id": "N04", "status": "已解决", "object": "04 Bridges | 04 东端（+03 Streets）",
                "before": "cov %.2f，台阶 +%.3f" % (ends(V4[4])["A"]["end_face_road_cov"], ends(V4[4])["A"]["step_m"]),
                "after": "cov %.2f，台阶 +%.3f" % (ends(V5[4])["A"]["end_face_road_cov"], ends(V5[4])["A"]["step_m"]),
                "note": "补 2.6 m asphalt 引道板（x 317.62..320.2, y 19.2..27）"})
# N05
n_items.append({"id": "N05", "status": "已解决", "object": "04 Bridges | 03 两端（+03 Streets）",
                "before": "台阶 +%.3f / +%.3f" % (ends(V4[3])["A"]["step_m"], ends(V4[3])["B"]["step_m"]),
                "after": "台阶 +%.3f / +%.3f" % (ends(V5[3])["A"]["step_m"], ends(V5[3])["B"]["step_m"]),
                "note": "两端 4 m 顺坡抬路 0.10→0.27"})
# N06
cov5 = {i: {e["end"]: e["end_face_road_cov"] for e in V5[i]["ends"]} for i in V5}
low5 = [(i, k, v) for i in cov5 for k, v in cov5[i].items() if v < 0.9]
n_items.append({"id": "N06", "status": "已解决", "object": "12 个端面桥头板（03 Streets）",
                "before": "cov<0.9：b02 0.74/0.68、b06 0.79/0.79、b07 0.84/0.84、b12 B 0.37、b13 A 0.74/B 0.42、b14 A 0.89、b15 0.47/0.47、b24 A 0.68",
                "after": "仍在 <0.9 的端面：%s（b24 A 为斜交端口径；其余全部 1.0）" % (", ".join("b%02d %s %.2f" % (i, k, v) for i, k, v in low5) or "无"),
                "note": "step08 新增 48 面 / 96 顶点 / %.1f m² 桥头板；桥头板∩水 %.1f m²；∩楼 0；∩桥面 1.5–4.9 m²/桥（侧搭）" % (C5["aprons"].get("area_m2", 0), C5["aprons"].get("overlap_water_m2", 0))})
# N07
n_items.append({"id": "N07", "status": "已解决", "object": "桥 05、13–24 桥面法线",
                "before": "中心最高面 nz=−1 的 13 座；朝下 deck 面：05 216 / 13 720 / 14 88 / 15 72 / 16 152 / 17 164 / 18 264 / 19 136 / 20 260 / 21 392 / 22 196 / 23 256 / 24 552",
                "after": "中心最高面全部 +1；朝下剩：05 108（桥底）/ 13–23 0 / 24 460（桥底）；几何哈希未变"})
# N08 / N09
n_items.append({"id": "N08", "status": "已解决", "object": "21 North / G2 西缘（03 Streets）",
                "before": "36.9 m²（沥青 28.6 + 石缘 12.9）", "after": "5.6 m²（簇 2.8 @-299.6,465.4 + 2.5 @-299.5,475.9 + 薄带）",
                "note": "Boolean DIFFERENCE（G2 轮廓）"})
n_items.append({"id": "N09", "status": "已解决", "object": "24 West | residences 北缘（03 Streets）",
                "before": "113.1 m²（北缘 7.5+5.5 等）", "after": "51.9 m²（北缘 7.5+5.5 簇消失；余 46.0 m² 另一簇 @-395.5,-198.5 保留）",
                "note": "框内删 53 面；余 3.4+0.8+0.8 贴墙薄带"})
n_items.append({"id": "N10", "status": "待用户拍板（未动）", "object": "F16 南墙断头路 98.5 m²",
                "before": "98.5 m² 断头 @(-300.2,186.7)", "after": "未变（step09 无几何改动）", "note": "两方案见 report §4"})

n10 = {
    "option_A": "删除断头路头（98.5 m²，y≈180–192.7 段）。工作量：删面/裁切 1 次，~10 分钟；无新增几何；副作用：剩余南北路止于 y≈180 的开敞地（仍是断头，短 12.7 m）。",
    "option_B": "东侧绕行接回北侧：stub 头 (x≈-300,y≈192.7) → 沿 F16 南墙东行至 x≈-293（7 m）→ 沿东墙北行至 y≈212（19.5 m）→ 西行回接北侧路（x -300..-297,y 212..）（7 m）：新铺 ~33.5 m × 3 m ≈ 100 m²（2 个转角）；工作量：新建三段折线铺装 + 2 转角收口，~1 小时；副作用：需保证与北侧路 z 一致（0.0 附近），避开 F16 东墙 (−295.75) 留 2 m 余量。",
    "evidence": "n10_analysis.json：stub 在 x≈-300; 东侧路 x -285..-283 到 y≈200 为止; 北侧路 x -300..-297 从 y≈212 起; OSM 该处无路（最近 footway 1467716364 在 x≈-227）。",
    "recommend": "若保留底图路网连续性选 B（~100 m² 新铺，1 h）；若认为该路是底图遗留（OSM 无）选 A（删 98.5 m²，10 min）。两者都便宜；按语义 A 更保守（不新增路），B 更接近原底图意图。",
}

doc = {"meta": {"baseline": "fix_iter4/final_all_fixes_iter4.blend", "sha256": "B0F113C6EC0970FA0CC0A9281B06D24EB98A05FDFFB33F8A545EED87C75EBE2B",
                "sha_equals_step09": True, "snapshot_baseline_sha": "635450CFBE28712EFD8B0CB236B5767450703AE9DC45A470D1560F905009D4BA",
                "snapshot_unchanged": True, "date": "2026-12-19"},
       "ship_items": n_items, "n10": n10,
       "chain": CH["steps"], "final_changed": CH["final_changed"], "g_group_untouched": CH["g_group_untouched"],
       "checks": C5, "counts": CH["counts"]["final"]}
json.dump(doc, open(os.path.join(ROOT, "audit_iter5", "iter5.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# comparison image user vs after render
try:
    u = Image.open(os.path.join(ROOT, "user_screenshot_floating_bridge.png")).convert("RGB")
    r = Image.open(os.path.join(OUTDIR, "render_b24_after_camB.png")).convert("RGB")
    h = 640
    u = u.resize((int(u.width * h / u.height), h), Image.LANCZOS)
    r = r.resize((int(r.width * h / r.height), h), Image.LANCZOS)
    comp = Image.new("RGB", (u.width + r.width + 8, h + 30), (20, 20, 20))
    comp.paste(u, (0, 30)); comp.paste(r, (u.width + 8, 30))
    d = ImageDraw.Draw(comp)
    d.text((8, 8), "USER SCREENSHOT (before): left bridge = 04 Bridges | 24 (rotated, stepped)", fill=(255, 255, 255))
    d.text((u.width + 16, 8), "AFTER fix_iter4 (cam 170,-265,12 -> 178,-215,1): bridge 24 E-W, flush with road", fill=(255, 255, 255))
    comp.save(os.path.join(OUTDIR, "compare_user_vs_after.jpg"), quality=90)
except Exception as e:
    print("compare fail", e)
print("wrote iter5.json")

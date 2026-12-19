# -*- coding: utf-8 -*-
import json, os
ROOT = r"G:\workplace\westlake\yungu_blend_project\audit_iter7"
D6 = r"G:\workplace\westlake\yungu_blend_project\audit_iter6\data"
D = os.path.join(ROOT, "data")
TA7 = json.load(open(os.path.join(D, "terrain_audit.json"), encoding="utf-8"))
TA6 = json.load(open(os.path.join(D6, "terrain_audit.json"), encoding="utf-8"))
CH = json.load(open(os.path.join(D, "chain_diff.json"), encoding="utf-8"))
CK = json.load(open(os.path.join(D, "iter7_checks.json"), encoding="utf-8"))
RF = json.load(open(os.path.join(D, "refine_checks.json"), encoding="utf-8"))
MC = json.load(open(os.path.join(D, "more_checks.json"), encoding="utf-8"))

err6 = {r["id"]: r for r in TA6["levels"]}
err7 = {r["id"]: r for r in TA7["levels"]}
items = []
M01_08 = [("M01", 61), ("M02", 63), ("M03", 40), ("M04", 17), ("M05", 87), ("M06", 55), ("M07", 75), ("M08", 45)]
STATUS = {"M01": ("未改（影像为准）", "影像为水，模型 −2.77 保留"), "M02": ("已解决", "−1.00→−3.20"), "M03": ("已解决", "−0.17→−1.88（网格插值）"),
          "M04": ("未改（影像陆地）", "保持 +1.71"), "M05": ("未改（影像铺装）", "保持 −1.26（review 点）"), "M06": ("已解决", "−0.95→−2.20"),
          "M07": ("已解决", "−0.97→−2.20"), "M08": ("已解决", "−2.43→−3.20")}
for mid, rid in M01_08:
    a = err6.get(rid); b = err7.get(rid)
    st, note = STATUS[mid]
    items.append({"id": mid, "status": st, "object": "02 Terrain / 01 Water（标高表 id %d %s）" % (rid, b["role"] if b else ""),
                  "before": None if a is None else a["diff_m"], "after": None if b is None else b["diff_m"],
                  "note": note})
nxt = 9

def add(mid, status, obj, before, after, note):
    items.append({"id": mid, "status": status, "object": obj, "before": before, "after": after, "note": note})

add("M09", "未改（复核确认）", "Terrain 陡坎 4 处", "3765 cells (>0.9m/格)", "3843 cells（+78 来自 5 处下挖）", "fixer 采样确认 4 处为河岸收边；保留")
add("M10", "未修（判定度量伪差）", "01 Water 西北河湾 vs OSM", "p99 6.52 / 29 远点", "未变", "fixer：OSM natural=water 在该 34×34 m 盒内 0 像素 → 上轮远点为相邻多边形采样伪差；接受")
add("M11", "已解决", "04 Bridges | 22 桥下步道", "min 1.83 / p05 1.83 / median 2.09", "min 2.11 / p05 2.11 / median 2.37", "步道下沉 0.28 m（67 顶点）；本轮 16 采样复算 ≥2.11")
mv = {m["tag"]: m for m in CK["moved_buildings"]}
add("M12", "部分（4/5，H1 有新路压）", "20NE H1 / 23NW F2 / 26 West#8 / 27 Dining#2 / 21N #7",
    "IoU 0.543 / 0.661 / 0.489 / 0.455 / 0.524",
    "0.874 / 0.849 / 0.660 / 0.520 / 0.524；anom 6.38→1.13 / 7.06→4.97 / 5.80→2.32 / 6.44→2.01；H1 +4,+6 新压铺装 ~74 m²（bbox 85.7→159.9，簇 159.8 @391.1,324.4）",
    "H1/F2/West#8/Dining#2 平移到 OSM；21N#7 未动；Dining#2 仍 0.52")
add("M13", "已解决（轻量）", "27 Dining halls / C17 学生食堂", "1500 面盒体", "1640 面（+3.5 m 挑檐+8 柱+12 格栅+3 级台阶+3 玻璃带）；road 0 / bldg 0 / 0 零面积", "比照片更接近；挑檐 z10.0–10.4 在 3F 顶，柱/格栅/台阶贴南立面")
add("M14", "已解决（轻量）", "21 North / H5 活动中心", "1916 面盒体", "东侧 3 级退台（z2.4/1.2/0.4，x315.25..326.25，y256..296）；面积 2436→4031；road 16.6（改前已有）/ bldg 0", "轻量退台，不含照片中的廊道/大台阶细部")
add("M15", "已解决（轻量）", "G2/G1/F16/F17 重建 4 栋", "无开窗/雨棚", "各 +3 玻璃带（132 面）+4 雨棚；tris 21N 10472→10750、27D 10822→11172；G2 area 2405→2424、F17 3255→3275；IoU 0.99/0.994；road 5.6（G2 原有）", "近景改善，仍为简化体")
add("M16", "未动（按计划）", "N10/N11/N12/R01/NF03/J1", "—", "—", "待拍板/低优先")
add("M17", "未动（按计划）", "N10 F16 断头 98.5 m²", "98.5 m²", "98.5 m²", "A 删 10 min / B 绕行 ~100 m² 1 h，待拍板")

regs = [
    {"id": "R01", "sev": "P1", "object": "03 Streets and paths / 新水面片（M08、M02）",
     "what": "5 片 7 m 水盘 + 下挖后：M08（-233.2,-150.9）沥青路 z −1.87 vs 新地形/水 −3.20（路悬 1.33 m，水∩路 asphalt 85.6 + stone 15.6 m²）；M02（-174.3,-233.6）红步道 z −0.94..−1.0 vs −3.20（悬 2.2 m，red 36.7 m²）；M06/M07 红步道 z −2.2 与地形 −2.2 持平但新水盘在 −3.2 被地形掩埋不可见",
     "evidence": "iter7_checks.json water（new 761.4 m²；∩road 180.1）、03b_details、road/terrain z 采样",
     "fix": "M08/M02：把水盘边缘/下挖范围避开路面，或在被覆盖路段的桥状悬空处补支撑/改线；M06/M07：把水盘下移到地形以下或继续下挖到 −3.2 使水可见"},
    {"id": "R02", "sev": "P1", "object": "20 NE | colleges / H1（M12 平移连带）",
     "what": "H1 平移 (+4,+6) 后压入既有人行铺装：H1 bbox 内 路∩楼 85.7→159.9 m²（+74.2；簇 159.8 @391.1,324.4，均为 03 Streets 铺装）",
     "evidence": "03b_details、iter7_checks.json moved_buildings（H1 road 159.9）", "fix": "将 H1 南缘/西缘切 0.5–1 m 或把该段铺装裁回；或在 ±8 m 内重新取最优（IoU 0.874 的增益 vs 74 m² 路压）"},
    {"id": "R03", "sev": "信息", "object": "Terrain 陡坎", "what": "cliff cells 3765→3843（+78，来自 5 处 7/13 m 下挖边缘）", "evidence": "terrain_audit.json cliffs", "fix": "可接受"},
]

doc = {"meta": {"baseline": "fix_iter4/final_all_fixes_iter4.blend (B0F113C6…)", "final": "fix_iter6/final_all_fixes_iter6.blend",
                "sha256": "29B23E5BBC7C6A8C9FFEF396F5E299B56BD78A2C659890AD260AD3C9E0C900AA", "sha_equals_step07": True,
                "baseline_sha": "B0F113C6EC0970FA0CC0A9281B06D24EB98A05FDFFB33F8A545EED87C75EBE2B",
                "snapshot_sha": "635450CFBE28712EFD8B0CB236B5767450703AE9DC45A470D1560F905009D4BA",
                "snapshot_unchanged": True, "date": "2026-12-19"},
       "ship_items": items, "regressions": regs,
       "terrain_summary": {"iter6": TA6["summary"], "iter7": TA7["summary"]},
       "terrain_points": {"fixed": ["M02", "M03", "M06", "M07", "M08"], "unchanged_by_design": ["M01", "M04", "M05"]},
       "water": CK["water"], "road_water": CK["road_water_totals"],
       "clearance_b22": [u for u in RF["unpass"] if u["bridge"] == 22],
       "moved_buildings": CK["moved_buildings"], "mesh_stats": CK["mesh_stats"],
       "chain_steps": CH["steps"], "g_group_untouched": CH["g_group_untouched"], "counts": CH["counts"]["final"]}
json.dump(doc, open(os.path.join(ROOT, "iter7.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote iter7.json")

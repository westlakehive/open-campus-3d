# -*- coding: utf-8 -*-
import json, os, sys
sys.path.insert(0, r"G:\workplace\westlake\yungu_blend_project\audit_iter6\scripts")
from geo_common import DATA, fit_affine, blend_to_lonlat

ROOT = r"G:\workplace\westlake\yungu_blend_project\audit_iter6"
D = os.path.join(ROOT, "data")
fit = fit_affine()
TA = json.load(open(os.path.join(D, "terrain_audit.json"), encoding="utf-8"))
MC = json.load(open(os.path.join(D, "more_checks.json"), encoding="utf-8"))
RF = json.load(open(os.path.join(D, "refine_checks.json"), encoding="utf-8"))


def ll(x, y):
    lo, la = blend_to_lonlat(x, y, fit)
    return [round(float(lo), 6), round(float(la), 6)]


def worst_levels():
    rows = [r for r in TA["levels"] if r["role"] in ("bank", "water", "approach", "review") and abs(r["diff_m"]) > 0.25]
    rows.sort(key=lambda r: -abs(r["diff_m"]))
    out = []
    for r in rows:
        out.append({"id": r["id"], "role": r["role"], "blend": [r["x"], r["y"]], "lon_lat": ll(r["x"], r["y"]),
                    "expected_z": r["expected_z"], "terrain_z": r["terrain_z"], "diff_m": r["diff_m"],
                    "in_water": any(p[1] == r["x"] and p[2] == r["y"] and p[4] for p in RF["bank_water_points"])})
    return out


items = []
wl = worst_levels()
for i, r in enumerate(wl[:8], 1):
    items.append({"id": "M%02d" % i, "priority": "P1" if abs(r["diff_m"]) > 1.0 else "P2", "group": "竖向/岸线",
                  "object": "02 Terrain / 01 Water（标高表 %s 点 id %d）" % (r["role"], r["id"]),
                  "position": {"blend": r["blend"], "lon_lat": r["lon_lat"]},
                  "current": "terrain z=%.2f（%s blend 水面）" % (r["terrain_z"], "在" if r["in_water"] else "不在"),
                  "reference": "yungu_levels.csv：设计标高 %.2f m → 期望 z=%.2f" % (r["expected_z"] + 5.70, r["expected_z"]),
                  "delta_m": r["diff_m"],
                  "evidence": "yungu_levels.csv id %d（plan_x/y）；blend 02 Terrain 顶 z；01 Water water mask" % r["id"],
                  "confidence": "中", "fix": "该处河道/岸坡按附图7+影像复核：把水面/岸坡下调到设计标高（或按现状影像确认后记录为已知差）",
                  "action": "需拍板（设计 vs 影像）"})
nxt = len(items) + 1

items.append({"id": "M%02d" % nxt, "priority": "P1", "group": "竖向/地形",
              "object": "02 Terrain（cliff/陡坎）", "position": {"blend": [196.4, -241.4], "lon_lat": ll(196.4, -241.4)},
              "current": "3765 cells（0.25 m 格）|Δz|>0.9 m（>74°）；top 簇：196.4,-241.4 (159) / 209.6,-210.2 (85) / 202.5,-213.7 (64) / 455.1,60.0 (72) / 517.9,31.6 (72) / -112.6,432.1 (62) / 237.9,260.0 (40) / 209.6,-189.9 (54)",
              "reference": "正常岸坡/桥台边坡应连续（坡度 < 1:1.5）", "delta_m": ">0.9 m/格（局部）",
              "evidence": "terrain_audit.json cliffs（02 Terrain 顶 z 逐格梯度）", "confidence": "低-中",
              "fix": "桥上/桥台处多为设计收边可保留；455,60 / 518,32 / 238,260 / -113,432 四处逐点看是否坡面断裂或接缝",
              "action": "先目视确认"})
nxt += 1

sh = MC["shoreline"]
items.append({"id": "M%02d" % nxt, "priority": "P2", "group": "水岸/景观",
              "object": "01 Water 边界 vs OSM 水体边界", "position": {"blend": [-375.0, 285.0], "lon_lat": ll(-375.0, 285.0)},
              "current": "OSM 岸线点距 blend 水边 median 1.06 m / p90 2.19 / p99 6.52 m；>5 m 占 1.7%；最差簇 30 m 格 (-390..-360, 270..300) n=29",
              "reference": "OSM natural=water 多边形", "delta_m": "p99 6.5 m（局部）",
              "evidence": "more_checks.json shoreline；full_z19_blend_osm（audit 轮）", "confidence": "中",
              "fix": "低优先：按影像/OSM 修该段岸线（西北河湾）", "action": "可修（低）"})
nxt += 1

items.append({"id": "M%02d" % nxt, "priority": "P2", "group": "桥/路",
              "object": "桥下净空（01/02/03/09/20/22 等）", "position": {"blend": [-2.8, 287.8], "lon_lat": ll(-2.8, 287.8)},
              "current": "跨下步道净空 p05：b01 2.61 / b02 2.80 / b03 3.16 / b09 2.04 / b20 2.26 / b22 1.83 m",
              "reference": "步行净空建议 ≥2.2 m（上一轮记录 2.66–3.21）", "delta_m": "b22 p05 1.83 m（低 0.4）",
              "evidence": "refine_checks.json unpass（桥面投影内、距端 >5 m 的道路像素）", "confidence": "中",
              "fix": "b22 需复核（是否为真穿行）；其余满足", "action": "仅 b22 复核"})
nxt += 1

pa = MC["plan_anom"]
items.append({"id": "M%02d" % nxt, "priority": "P1", "group": "对象级平面",
              "object": "平面 anom>5 m 的建筑岛（38 锚点场扣除后）",
              "position": {"blend": [164.1, -277.1], "lon_lat": ll(164.1, -277.1)},
              "current": "；".join("%s#%d (%.0f,%.0f) anom %.2f IoU %s" % (a["object"].split(" |")[0], a["island"], a["center"][0], a["center"][1], a["anom_m"], a["iou"]) for a in pa[:8]),
              "reference": "OSM building / 锚点残差场 field", "delta_m": "anom 5.2–7.4 m（除东附楼/图书馆/塔的已知项）",
              "evidence": "metrics_buildings.json field/anom（本轮基线）", "confidence": "中",
              "fix": "优先 27 Dining halls#2（(164.1,-277.1) IoU 0.455）、20 NE H1（0.543）、23 NW F2（0.661）、26 West court#8（0.489）、21 North#7（0.524）：按 OSM/影像重对轮廓；E1/学术环 IoU 0.77/0.78 属形体差，低优先",
              "action": "可修"})
nxt += 1

items.append({"id": "M%02d" % nxt, "priority": "P2", "group": "建筑-照片",
              "object": "27 Dining halls / 学生食堂 C17（-156.8,-283.4）", "position": {"blend": [-156.8, -283.4], "lon_lat": ll(-156.8, -283.4)},
              "current": "三层玻璃-钢条带盒体（1500 面；glass/steel/stone/copper/roof/silver；z -0.94..15.5），无挑檐/柱廊",
              "reference": "yungu/07_学生食堂/01_学生食堂.jpg：大挑檐平屋顶 + 细柱柱廊 + 橙色竖向格栅 + 外台阶（约 2 层）",
              "delta_m": "形态（缺挑檐/柱廊/外梯）",
              "evidence": "照片 07_学生食堂/01_学生食堂.jpg；模型 27 Dining halls 该岛面/材质统计；渲染 overlays/render_c17_canteen.png",
              "confidence": "中（照片楼栋对应需核对）", "fix": "按照片补深挑檐（外挑约 3–4 m）、柱列、外台阶；或确认该照片为另一食堂", "action": "可修（需确认）"})
nxt += 1

items.append({"id": "M%02d" % nxt, "priority": "P2", "group": "建筑-照片",
              "object": "21 North | colleges / 学生活动中心 H5（292.2,276.0）", "position": {"blend": [292.2, 276.0], "lon_lat": ll(292.2, 276.0)},
              "current": "玻璃-钢盒体（1912 面；z 19.84），未见大型退台/阶梯平台",
              "reference": "yungu/09_学生活动中心/01_活动中心.jpg：右侧大退台/阶梯、平台与廊道、跨河步桥带坡道",
              "delta_m": "形态（缺退台/大阶梯）",
              "evidence": "照片 09_学生活动中心/01_活动中心.jpg（2024/25 实景）", "confidence": "中",
              "fix": "补 H5 东侧大退台与阶梯（约 2–3 级平台）；核对前景步桥位置", "action": "可修"})
nxt += 1

items.append({"id": "M%02d" % nxt, "priority": "P2", "group": "建筑-简化",
              "object": "重建 4 栋（G2/G1/F16/F17）", "position": {"blend": [-275.2, 452.2], "lon_lat": ll(-275.2, 452.2)},
              "current": "棱柱体（各 14–32 面；仅 roof/steel/stone），无开窗带/入口雨棚",
              "reference": "周边建筑均有玻璃带/钢构/屋顶设备（照片/模型）", "delta_m": "细节缺失（非位移）",
              "evidence": "iter4/5 rebuild；mesh_quality/材质统计", "confidence": "高",
              "fix": "补立面玻璃条带/入口（可按周边同型建筑风格）；低优先", "action": "可修（精细）"})
nxt += 1

items.append({"id": "M%02d" % nxt, "priority": "P2", "group": "遗留（上一轮）",
              "object": "上轮遗留汇总", "position": {"blend": [185.2, -241.0], "lon_lat": ll(185.2, -241.0)},
              "current": "b24 A 端 cov 0.68（斜交端口径，非缺口）；桥头板侧搭 1.5–4.9 m²；桥-路重叠 +0.6–4.1 m²；R01 2.9 m²；NF03 5.94 m²；E4 斜翼；图书中心 0.919 / 入口 0.93；N10 F16 断头 98.5 m²",
              "reference": "上轮 iter5 报告", "delta_m": "均为栅格/薄带/形态级", "evidence": "audit_iter5", "confidence": "高",
              "fix": "b24 A 不改；其余低优先；N10 两方案待拍板（A 删 98.5 m² / B 绕行 ~100 m²）", "action": "多数接受，N10 待定"})
nxt += 1

items.append({"id": "M%02d" % nxt, "priority": "P2", "group": "遗留-路网",
              "object": "F16 南墙断头路（N10）98.5 m² 与其余路网因子", "position": {"blend": [-300.2, 186.7], "lon_lat": ll(-300.2, 186.7)},
              "current": "断头 98.5 m²；道路∩OSM 水 1062.9 m²（南池 326、-191.6/181 205、380.5/88 121、-468/-109 96、-231/353 90、-148.6/246 80 等）",
              "reference": "iter5/n10_analysis", "delta_m": "—", "evidence": "n10_analysis.json；metrics_roads.json", "confidence": "高",
              "fix": "N10：A 删（10 min）/ B 东侧绕（33.5 m × 3 m ≈100 m²，1 h）；其余剩余路∩水为改前既有低位岸线，优先级低", "action": "待拍板"})

doc = {"meta": {"baseline": "fix_iter4/final_all_fixes_iter4.blend", "sha256": "B0F113C6EC0970FA0CC0A9281B06D24EB98A05FDFFB33F8A545EED87C75EBE2B",
                "date": "2026-12-19", "method": "0.25 m 栅格：terrain 顶 z（上表面）、level table (134)、桥下净空、OSM 岸线距离、锚点场 anom、照片对照"},
       "summary": {"levels": TA["summary"], "water_obj": TA["water_obj"], "decimals_note": "blend z = 设计标高 − 5.70"},
       "items": items, "terrain_levels": TA["levels"], "cliffs": TA["cliffs"], "shoreline": sh,
       "clearance": MC["clearance"], "unpass": RF["unpass"], "plan_anom": MC["plan_anom"],
       "C17": RF["C17"], "H5": RF["H5"], "J1": RF["J1"]}
json.dump(doc, open(os.path.join(ROOT, "iter6.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote iter6.json", len(items), "items")

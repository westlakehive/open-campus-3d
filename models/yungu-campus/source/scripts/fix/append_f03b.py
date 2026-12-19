# -*- coding: utf-8 -*-
"""Append step14 (F03b) to fix_log.json and FIX_REPORT.md."""
import json, os

ROOT = r"G:\workplace\westlake\yungu_blend_project"
FIX = os.path.join(ROOT, "fix")
W = os.path.join(FIX, "work")
log = json.load(open(os.path.join(FIX, "fix_log.json"), encoding="utf-8"))
m13 = json.load(open(os.path.join(W, "metrics_final.json"), encoding="utf-8"))
m14 = json.load(open(os.path.join(W, "metrics_step14.json"), encoding="utf-8"))
b13 = m13["bridges"]["13"]; b14 = m14["bridges"]["13"]

rec = {
    "step": "14", "finding": ["F03b"], "status": "成功",
    "object": "03 Streets and paths（桥13 北侧引道）；04 Bridges | 13 桥体未动",
    "file": os.path.join(FIX, "step14_F03b_bridge13_north_approach.blend"),
    "overlays": [os.path.join(FIX, "overlays", n) for n in (
        "step14_F03b_north_before.png", "step14_F03b_north_after.png",
        "step14_F03b_full_before.png", "step14_F03b_full_after.png",
        "step14_mats_north_before.png", "step14_mats_north_after.png")],
    "before": {
        "bridge13_center": b13["center"], "bridge13_bbox": b13["bbox"],
        "north_band_x": [349.0, 356.4], "north_band_center": 352.7,
        "bridge_endA_road_dist_m": b13["endA_road_dist_m"], "bridge_endB_road_dist_m": b13["endB_road_dist_m"],
        "south_kerb_under_deck_faces": 69,
        "osm_route_inside_frac": b13["osm_route_inside_frac"], "angle_diff_deg": b13["angle_diff_deg"],
        "roads_osm_water_m2": m13["roads"]["total_m2"],
    },
    "after": {
        "bridge13_center": b14["center"], "bridge13_bbox": b14["bbox"],
        "north_band_x": [356.3, 363.1], "north_band_center": 359.7,
        "bridge_endA_road_dist_m": b14["endA_road_dist_m"], "bridge_endB_road_dist_m": b14["endB_road_dist_m"],
        "south_kerb_under_deck_faces": 0,
        "osm_route_inside_frac": b14["osm_route_inside_frac"], "angle_diff_deg": b14["angle_diff_deg"],
        "roads_osm_water_m2": m14["roads"]["total_m2"],
        "other_bridges_changed": [], "buildings_changed": [],
    },
    "method": [
        "03 Streets and paths 北侧引道（y 124..196，x 330..385 的东岸路带：asphalt 6.8 m 带 + 两侧 stone 路缘 + 东侧 paving 支路）整体东移：dx = 6.9 × wy(y) × wx(x)",
        "Δ=6.9：路带全宽 349.0..356.4（中心 352.7）→ 356.3..363.1（中心 359.7），与桥13 北端中心线 359.62 重合（差 0.08 m）；y 131..168 全量，y 168..194 smoothstep 渐收回原走廊（北侧 y≥199 路口不动）",
        "横断面渐变：西侧弯道 x 334..349 权重 0→1、东侧 paving 支路 x 356.6..375 权重 1→0，使两条支路随路带一起拉伸并保持与原路网连接",
        "删除压在桥13 桥面下的东侧石缘线（stone，x 356.0..356.4，y 102.5..131.1，共 69 个面）；该缘线自 y 131 起随路带东移到 x≈362.9..363.3，落在桥端东缘（364.25）内侧",
        "桥13 本体（matrix_world、几何、宽度 8.75 m）未改，未加宽；未动其他桥/建筑",
    ],
    "verification": "桥13 北端端面中心距路 3.25 → 0.00 m，南端 0.00 m；北引道带中心 359.7 vs 桥中心 359.62；桥体中心 (359.62,89.88)、OSM 覆盖 0.924、角差 0.3° 不变；桥面下石缘线重叠 69→0 面；其余 11 座桥指标逐项比对一致，21 North / 27 Dining / 10 E4 全部子岛一致；roads∩OSM 水面 1146.3→1141.6 m²",
}
log["steps"] = [s for s in log["steps"] if s["step"] != "14"]
log["steps"].append(rec)
log["steps"].sort(key=lambda s: s["step"])
log["final_blend"] = rec["file"]
log["executed_order"] = log.get("executed_order", []) + ["14"] if "14" not in log.get("executed_order", []) else log["executed_order"]
log["final_metrics"]["roads_osm_water_total_m2"] = m14["roads"]["total_m2"]
log["final_metrics"]["bridges"]["13"] = b14
log["notes_f03b"] = {
    "lead_correction": "桥13 不加宽：z18 亮带实测约 9 m 与模型 8.75 m 基本相符；上一轮 12–15 m 估计偏高",
    "known_leftover": "桥13 东侧红色步道 island 135（x 356.8..473.4, y 63.7..114.9）西端约 7.5 m 位于桥面下（step03 东移后产生，y 101..114 共 33 个 red 面）；属既有步道被桥面遮盖，非本次范围，未删除",
    "width": "未改桥宽（8.75 m）",
}
json.dump(log, open(os.path.join(FIX, "fix_log.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---- report ----
rp = os.path.join(FIX, "FIX_REPORT.md")
s = open(rp, encoding="utf-8").read()
row = ("| 14 | F03b | 03 Streets and paths（桥13 北侧引道） | 北引道带 349.0–356.4（中心 352.7）；北端距路 3.25 m；桥下石缘线 69 面 "
       "| 北引道带 356.3–363.1（中心 359.7=桥中心 359.62）；北端距路 0.00 m、南端 0.00 m；石缘线 0 面 | 成功 | `step14_F03b_bridge13_north_approach.blend` |")
marker = "\n> 桥：覆盖"
if "| 14 | F03b |" not in s:
    s = s.replace(marker, "\n" + row + marker, 1)
    # strip the now-stale notes about F03 north approach in the 未做 section, and add F03b details
    s = s.replace("- **F03 桥13 加宽**：卫星桥面亮带约 12–15 m，模型桥宽 8.75 m。未加宽：桥体是含桥台/栏板/桩基的完整结构体，横向加宽需同步改引桥、桥台与两侧引道（现引道仅 7 m 宽），作为单独项记录，不在本轮做。",
                  "- **F03 桥13 加宽**：**不做**（用户更正：审计复审 z18 亮带实测约 9 m，与模型 8.75 m 基本相符；此前 12–15 m估计偏高）。桥面/栏杆/桥台均未改。")
    s = s.replace("- **F03 桥13 引道北段**：东岸南北向路带 x 349.6..356 保持在原模型走廊（全长 100 m 以上，牵动南北校园路网），未整体东移；桥头端边搭接 0.75 m，端面中心距路 3.25 m。",
                  "- **F03 桥13 引道北段**：已在 **step14（F03b）** 修复：y 124..196 的东岸路带（含石缘线、东西支路）东移 6.9 m，y 168..194 渐收回原走廊；见下文 F03b。")
    s = s.replace("- **发现但未在清单内的连带项**：桥 14 移位后，桥头不再需要原南北坡道；桥 13 北端东侧石缘线（x 356..356.4, y 102..203）与桥面西缘有局部重叠（桥东移后进入桥面下方），不影响指标，记录待查。",
                  "- **发现但未在清单内的连带项**：桥 13 北端东侧石缘线（x 356..356.4）压在桥面下——已在 step14 删除（69 面）；桥13 东侧红色步道 island 135（x 356.8..473.4, y 63.7..114.9）西端约 7.5 m 仍在桥面下（step03 东移的连带结果，y 101..114 共 33 个 red 面），属既有步道被桥面遮盖，未删，记录待查。")
    add = """
## 追加：step14 · F03b · 桥13 北侧引道归位与端头搭接

- **版本文件**：`step14_F03b_bridge13_north_approach.blend`（基于 `final_all_fixes.blend`，原文件与 step01–13 均未覆盖）
- **问题**：step03 把桥13 东移 8.81 m 后，北端桥面（x 355.25..364.25）与北侧引道带（x 349.0..356.4，中心 352.7）错开，端面中心距路 3.25 m、仅搭接 0.75 m；且东侧石缘线（x 356.0..356.4）压在桥面下。
- **修改**：
  - `03 Streets and paths` 北侧引道（y 124..196，x 330..385）：`dx = 6.9 × wy(y) × wx(x)`；y 131..168 全量、y 168..194 smoothstep 收回（y≥199 北路口不动）；西侧弯道 x 334..349 与东侧 paving 支路 x 356.6..375 做横断面渐变，支路随带拉伸并保持连接。
  - 删除桥下东侧石缘线 69 个 stone 面；缘线自 y 131 起随带东移到 x≈362.9..363.3（桥端东缘 364.25 内侧）。
  - 桥13 本体未动（中心 359.62,89.88；宽 8.75 m；覆盖 0.924；角差 0.3°）；未加宽；未动其他桥/建筑。
- **复核**：北端距路 3.25 → 0.00 m；南端 0.00 m；北引道带中心 359.7 vs 桥中心 359.62（差 0.08 m）；桥面亮带（z18 y80..115）x≈354–366 中心≈360 与桥中心吻合；其余 11 座桥与三栋建筑全部子岛逐项比对一致；roads∩OSM 水面 1146.3 → 1141.6 m²。
- **叠加图**：`step14_F03b_north_{before,after}.png`（y122–206）、`step14_F03b_full_{before,after}.png`（整桥）、`step14_mats_north_{before,after}.png`（路带材质网格）。
- **遗留**：桥13 东侧红色步道 island 135 西端约 7.5 m 在桥面下（33 个 red 面，y 101..114），为既有步道被桥面遮盖，未删。
"""
    s = s + add
    open(rp, "w", encoding="utf-8").write(s)
print("updated fix_log.json + FIX_REPORT.md")

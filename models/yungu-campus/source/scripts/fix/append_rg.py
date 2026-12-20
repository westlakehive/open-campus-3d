# -*- coding: utf-8 -*-
"""Append steps 15-19 (RG01, RG03, RG05, F03c, cleanup) to fix_log.json and FIX_REPORT.md."""
import json, os

ROOT = r"G:\workplace\westlake\yungu_blend_project"
FIX = os.path.join(ROOT, "fix")
W = os.path.join(FIX, "work")
log = json.load(open(os.path.join(FIX, "fix_log.json"), encoding="utf-8"))
m14 = json.load(open(os.path.join(W, "metrics_step14.json"), encoding="utf-8"))
m15 = json.load(open(os.path.join(W, "metrics_step15.json"), encoding="utf-8"))
m16 = json.load(open(os.path.join(W, "metrics_step16.json"), encoding="utf-8"))
m17 = json.load(open(os.path.join(W, "metrics_step17.json"), encoding="utf-8"))
mf = json.load(open(os.path.join(W, "metrics_final.json"), encoding="utf-8"))
ov = os.path.join(FIX, "overlays")


def add(rec):
    log["steps"] = [s for s in log["steps"] if s["step"] != rec["step"]]
    log["steps"].append(rec)
    log["steps"].sort(key=lambda s: s["step"])


# ---------------- RG01
add({
    "step": "15", "finding": ["RG01"], "status": "成功",
    "object": "03 Streets and paths（F16 教工之家重建体压路）",
    "file": os.path.join(FIX, "step15_RG01.blend"),
    "overlays": [os.path.join(ov, "rg01_before.png"), os.path.join(ov, "rg01_after.png"),
                 os.path.join(ov, "rg01_mats_before.png")],
    "before": {"road_in_F16_polygon_m2": 148.4, "clusters": {"east_asphalt": 123.2, "west_stone": 25.2}},
    "after": {"road_in_F16_polygon_m2": 5.38, "note": "残余为 0.25 m 栅格边界效应（三处 ≤0.25–0.5 m 贴墙薄带）"},
    "method": [
        "以 F16 的 OSM 轮廓 1087909154 拉伸成闭合切割体（z -2..25），对 03 Streets and paths 做 Boolean DIFFERENCE（EXACT 解算），保留楼体、裁掉进入楼内的路面",
        "布尔产生的空材质槽（第 8 槽 None）已移除，材质槽恢复原 7 个",
        "楼体 F16 未动（IoU 0.999，面积 1057.7 m²）；裁切后道路在建筑外墙处收口，两侧端点贴墙不断头",
    ],
    "verification": "03 Streets and paths ∩ F16 轮廓 148.4 → 5.38 m²（96.4% 清掉，残余为栅格边界效应）；roads∩OSM 水面 1141.6 不变；其他桥/建筑指标不变（step15 对比 step14：仅 road overlap 相关变化）",
})
# ---------------- RG03
add({
    "step": "16", "finding": ["RG03"], "status": "成功",
    "object": "03 Streets and paths（桥11 旧红道残段 + 桥12/13 端部小簇）",
    "file": os.path.join(FIX, "step16_RG03.blend"),
    "overlays": [os.path.join(ov, n) for n in ("rg03_b11_before.png", "rg03_b11_after.png",
                                               "rg03_b12_before.png", "rg03_b12_after.png",
                                               "rg03_b13_before.png", "rg03_b13_after.png")],
    "before": {"roads_osm_water_m2": 1141.6, "clusters": {"b11_old_red": 39.2, "b12_w": 7.6, "b12_w2": 7.5, "b13_n": 6.8}},
    "after": {"roads_osm_water_m2": 1067.1, "clusters": {"b11_old_red": 0.0, "b12_w": 0.0, "b12_w2": 0.0, "b13_n": 0.0}},
    "method": [
        "按四个簇框（(-226,128)-(-208,152)、(-172,227)-(-155,238)、(-170,227)-(-150,236)、(352,99)-(364,116)）删除 03 Streets and paths 中质心落入 OSM 水面（含 0.25 m 膨胀）的面",
        "桥11 旧红道残段（island 22 沉入水面下 z≈-1.0 的 38 个 red 面）整段删除；桥12 西/东端（red 18 + stone 34 面）、桥13 北端（asphalt 24 + red 19 面）删除",
        "其余桥/建筑未动",
    ],
    "verification": "四个目标簇 39.2/7.6/7.5/6.8 m² 全部归零；roads∩OSM 水面 1141.6 → 1067.1 m²（-74.5）；桥指标不变（端距路/覆盖/角差同 step15）",
})
# ---------------- RG05
add({
    "step": "17", "finding": ["RG05"], "status": "成功（b24/b15 保留说明）",
    "object": "03 Streets and paths / 03 Library | north seats and island promenade（桥下路面修剪）",
    "file": os.path.join(FIX, "step17_RG05.blend"),
    "overlays": [os.path.join(ov, n) for n in (
        "rg05_before_b17_west_c.png", "rg05_after_b17_west_c.png",
        "rg05_before_b04_west_c.png", "rg05_after_b04_west_c.png",
        "rg05_before_b13_south_c.png", "rg05_after_b13_south_c.png",
        "rg05_b17_before.png", "rg05_b17_after.png", "rg05_b4_before.png", "rg05_b4_after.png")],
    "before": {k: m16["bridges"][k]["blend_road_overlap_m2"] for k in ("14", "11", "13", "12", "24", "15", "4", "17")},
    "after": {k: m17["bridges"][k]["blend_road_overlap_m2"] for k in ("14", "11", "13", "12", "24", "15", "4", "17")},
    "method": [
        "EEVEE 透视渲染确认（rg05_before_b17/b04/b13_*_c.png）：桥面与路面高差 0.02–0.07 m（b17 桥面 asphalt z 0.11–0.19 vs 路 0.07–0.12；b4/b12 端部 slate/chalk 0.12–0.14 vs 路 0.06–0.13；b14 paving 0.10–0.21 vs 路 0.10–0.12）为近共面，有闪面风险",
        "处理：对桥 17、04、12、13、14、11 的桥面投影范围（0.25 m 栅格化 + 1 格膨胀）删除 03 Streets and paths 与 03 Library | north seats and island promenade 中落在桥下的路面面片（b17 273、b4 280+40、b12 143、b13 246、b14 17、b11 91 个面）",
        "b24（桥面 asphalt z 0.52–0.66，高于路面约 0.4 m，无闪面）与 b15（2.9 m²）保持原样；未动桥体任何几何",
        "桥下路面剪切后，桥端面中心到最近路面距离变为：b14 0/0.25、b11 0.75/0、b13 0.35/0.5、b12 0.79/0.5、b4 0/2.06、b17 0/0.25（剪切后路面在桥面边缘收口，该指标不再代表脱空；桥端与桥面铺装连续）",
    ],
    "verification": "七桥重叠加：b14 21.6→2.1、b11 83.0→3.8、b13 88.3→6.7、b12 53.1→1.1、b17 128.6→2.8、b4 123.7→13.9（b24 40.9、b15 2.9 未动）；合计 600.5 → 74.2（-87.6%，除 b24/b15 外 559.6→33.3，-94%）；残余为 0.25 m 栅格边界薄带；覆盖/角差/中心不变",
})
# ---------------- F03c
add({
    "step": "18", "finding": ["F03c"], "status": "成功（判定为压死→裁除，已在 step17 完成几何）",
    "object": "03 Streets and paths（桥13 东侧红步道 island 133 西端）",
    "file": os.path.join(FIX, "step18_F03c.blend"),
    "overlays": [os.path.join(ov, "f03c_b13_before.png"), os.path.join(ov, "f03c_b13_after.png"),
                 os.path.join(ov, "rg_f03c_sat.png")],
    "before": {"red_faces_under_deck": 33, "y_filter": "101..114", "walkway_surface_z": -1.00},
    "after": {"red_faces_under_deck": 0, "clearance_verdict": "桥下净空≈1.3 m（步道面 z≈-1.00，桥底 slate 下缘 z≈0.29），不足通行净空 → 按压死处理裁到桥边"},
    "method": [
        "z18 放大（rg_f03c_sat.png，x348–382 y92–126）+ 模型 z 复核：红步道 island 133 为 z≈-1.00 的临水低步道，桥13 桥底（slate/钢梁下缘）z≈0.29，净空约 1.3 m",
        "卫星上该处为桥面与水域，无桥下可见步道；判定压死 → 裁到桥边。几何删除已随 step17 的桥下路面修剪（桥13 投影内 red 22 面）完成",
        "step18 为验证存档（与 step17 几何相同）",
    ],
    "verification": "step19 复检：桥13 投影内 red 面 0；步道西端收在桥面边缘 x≈364.5，东侧原步道连续；桥13 指标不变",
})
# ---------------- cleanup
add({
    "step": "19", "finding": ["cleanup"], "status": "成功",
    "object": "21 North | colleges、27 Dining halls（4 个重建体 G2/G1/F16/F17）",
    "file": os.path.join(FIX, "step19_cleanup.blend"),
    "overlays": [],
    "before": {"21 North zero-area tris": 12, "27 Dining zero-area tris": 12, "prism closing duplicate verts": "每体 1 个重复闭合点 + 退化侧墙（2 面）"},
    "after": {"zero-area tris": 0, "verts_before_after": {"21 North | colleges": [7028, 7022], "27 Dining halls": [7207, 7201]},
              "faces_before_after": {"21 North | colleges": [10476, 10472], "27 Dining halls": [10762, 10758]},
              "nonmanifold_edges": 0, "boundary_edges": 0},
    "method": [
        "对 21 North | colleges 与 27 Dining halls 中 4 个重建棱柱的顶点列（OSM 轮廓点 xy，容差 1e-3）做 remove_doubles（1e-4 m），合并 OSM 闭合环重复点造成的重复顶点",
        "合并后退化面随之消失；再扫描 area<1e-6 的面（0 个）；清理后两物体 non-manifold 边 0、边界边 0（闭合流形）",
        "只动两个目标物体的重建棱柱顶点列，其余几何未变",
    ],
    "verification": "两物体零面积三角 12→0；verts 21 North 7028→7022、27 Dining 7207→7201；faces 10476→10472、10762→10758；G2/G1/F16/F17 IoU 0.998/1.0/0.999/1.0；对象 71/71、集合 10、材质槽一致",
})

log["final_blend"] = os.path.join(FIX, "step19_cleanup.blend")
eo = log.get("executed_order", [])
for s in ("15", "16", "17", "18", "19"):
    if s not in eo: eo.append(s)
log["executed_order"] = eo
log["final_metrics"]["roads_osm_water_total_m2"] = mf["roads"]["total_m2"]
log["final_metrics"]["bridges"] = mf["bridges"]
log["notes_rg"] = {
    "RG01": "F16 压路 148.4→5.38 m²（栅格边界残余）",
    "RG03": "桥11 旧红道 39.2→0，桥12 7.6+7.5→0，桥13 6.8→0",
    "RG05": "七桥桥下路面修剪，重叠 600.5→74.2（b24 40.9/b15 2.9 保留，无闪面）",
    "F03c": "桥13 红步道净空≈1.3 m 不足 → 裁到桥边（step17 几何）",
    "cleanup": "4 重建体零面积面 12→0/物体，重复闭合点合并",
}
json.dump(log, open(os.path.join(FIX, "fix_log.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------- report
rp = os.path.join(FIX, "FIX_REPORT.md")
s = open(rp, encoding="utf-8").read()
rows = [
    "| 15 | RG01 | 03 Streets and paths（F16 压路） | 道路∩F16 轮廓 148.4 m²（东端沥青 123.2 + 西端石缘 25.2） | 5.38 m²（栅格边界残余）；楼体未动 | 成功 | `step15_RG01.blend` |",
    "| 16 | RG03 | 03 Streets and paths（桥11 旧红道 / 桥12、13 端部） | 水重叠簇 39.2 / 7.6+7.5 / 6.8 m² | 0 / 0 / 0；roads∩OSM 水 1141.6→1067.1 | 成功 | `step16_RG03.blend` |",
    "| 17 | RG05 | 桥下路面（b17/04/12/13/14/11） | 桥-路重叠 21.6/83.0/88.3/53.1/128.6/123.7（+b24 40.9, b15 2.9） | 2.1/3.8/6.7/1.1/2.8/13.9（b24 40.9, b15 2.9 保留） | 成功 | `step17_RG05.blend` |",
    "| 18 | F03c | 桥13 东侧红步道 | 桥下 red 33 面；净空≈1.3 m | 桥下 red 0 面（裁到桥边，step17 几何） | 成功 | `step18_F03c.blend` |",
    "| 19 | cleanup | 21 North / 27 Dining 重建棱柱 | 零面积面 12/12；重复闭合点 | 0/0；闭合流形；verts -6/-6 | 成功 | `step19_cleanup.blend` |",
]
marker = "\n> 桥：覆盖"
if "| 15 | RG01 |" not in s:
    s = s.replace(marker, "\n" + "\n".join(rows) + marker, 1)
    s = s.replace("**最终成果**：`fix\\final_all_fixes.blend`（= step13_F13.blend，按 01→13 顺序叠加每一步）",
                  "**最终成果**：`fix\\final_all_fixes.blend`（= step19_cleanup.blend；链 01→04→05→…→14→15→16→17→18→19）")
    s += """
## 追加（复审回归修复）：step15–19

### step15 · RG01 · F16 教工之家重建体压路（中）
- **文件**：`step15_RG01.blend`　**叠加图**：`rg01_before.png` / `rg01_after.png` / `rg01_mats_before.png`
- **问题**：step11 按 OSM 重建 F16 后，`03 Streets and paths` 在 x≈-300.2（东端沥青 123.2 m²）与 x≈-367.8（西端石缘 25.2 m²）的南北向路带进入楼内，共 148.4 m²。
- **修改**：以 OSM 1087909154 轮廓拉伸闭合体（z -2..25）对 `03 Streets and paths` 做 Boolean DIFFERENCE（EXACT）；布尔新增的空材质槽已删除（材质槽恢复 7 个）。楼体未动，路面在建筑外墙处收口（道路两侧贴墙不断头）。
- **复核**：道路∩F16 轮廓 148.4 → 5.38 m²（残余为 0.25 m 栅格边界薄带）；roads∩OSM 水 1141.6 不变；其他桥/建筑指标不变。

### step16 · RG03 · 桥11 旧红道残段 + 桥12/13 端部小簇（低）
- **文件**：`step16_RG03.blend`　**叠加图**：`rg03_b11/b12/b13_{before,after}.png`
- **修改**：在四个簇框内删除 `03 Streets and paths` 中质心落入 OSM 水面（0.25 m 膨胀）的面：桥11 旧红道 island 22 沉入水下段（z≈-1.0，38 个 red 面）整段删除；桥12 两端（red 18 + stone 34）、桥13 北端（asphalt 24 + red 19）。
- **复核**：39.2 / 7.6+7.5 / 6.8 m² 全部归零；roads∩OSM 水 1141.6 → 1067.1 m²；桥指标（端距/覆盖/角差）不变。

### step17 · RG05 · 桥面与路面近共面重叠（中低）
- **文件**：`step17_RG05.blend`　**叠加图/渲染**：`rg05_before/after_b17_west_c.png`、`rg05_before/after_b04_west_c.png`、`rg05_before/after_b13_south_c.png`（EEVEE 透视），`rg05_b17/b4_{before,after}.png`
- **判定**：EEVEE 关闭渲染，桥面与路面高差仅 0.02–0.07 m（b17 asphalt 0.11–0.19 vs 路 0.07–0.12；b4/b12 slate/chalk 0.12–0.14 vs 0.06–0.13；b14 paving 0.10–0.21 vs 0.10–0.12）→ 近共面有闪面风险，按“裁掉桥下路面”处理。
- **修改**：对桥 17/04/12/13/14/11 的桥面投影（0.25 m 栅格 + 1 格膨胀）删除 `03 Streets and paths` 与 `03 Library | north seats and island promenade` 中桥下路面面片（273 / 280+40 / 143 / 246 / 17 / 91 个面）；桥体几何未改；b24（桥面高出路面约 0.4 m）和 b15（2.9 m²）保留不动。
- **复核**：b14 21.6→2.1、b11 83.0→3.8、b13 88.3→6.7、b12 53.1→1.1、b17 128.6→2.8、b4 123.7→13.9（b24 40.9、b15 2.9 不动）；总 600.5→74.2 m²（-87.6%，除 b24/b15 外 -94%）；残余为 0.25 m 栅格边界薄带。剪切后桥端面中心到最近路面：b14 0/0.25、b11 0.75/0、b13 0.35/0.5、b12 0.79/0.5、b4 0/2.06、b17 0/0.25（桥下路面在桥面边缘收口，非脱空）。

### step18 · F03c · 桥13 东侧红步道（F03b 遗留）
- **文件**：`step18_F03c.blend`（几何同 step17）　**叠加图**：`f03c_b13_{before,after}.png`、`rg_f03c_sat.png`
- **判定**：island 133 为 z≈-1.00 的临水低步道；桥13 桥底（slate/钢梁下缘）z≈0.29 → 净空≈1.3 m，不足通行；z18 放大（x348–382, y92–126）该处为桥面与水域，无桥下可见步道 → 压死，裁到桥边。
- **结果**：桥13 投影内 red 面 0（几何裁除已随 step17 完成）；步道西端收在桥面边缘，东侧连续。

### step19 · cleanup · 4 个重建体零面积面/重复顶点（低，可选）
- **文件**：`step19_cleanup.blend`（最终）　**无叠加图**
- **修改**：对 `21 North | colleges`、`27 Dining halls` 的 4 个重建棱柱顶点列（OSM 轮廓点 xy）做 remove_doubles（1e-4 m），合并闭合环重复点；退化面（0 面积）随之消失。
- **复核**：21 North 顶点 7028→7022、面 10476→10472；27 Dining 顶点 7207→7201、面 10762→10758；零面积三角 12→0（两物体）；non-manifold 边 0、边界边 0；G2/G1/F16/F17 IoU 0.998/1.0/0.999/1.0；71 对象 / 10 集合 / 材质槽与 step14 完全一致。
"""
    open(rp, "w", encoding="utf-8").write(s)
print("appended 15-19; steps:", [x["step"] for x in log["steps"]])

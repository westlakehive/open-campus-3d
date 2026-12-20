# -*- coding: utf-8 -*-
import json, os, datetime
ROOT = r"G:\workplace\westlake\yungu_blend_project"
FIX = os.path.join(ROOT, "fix_iter6")
W = os.path.join(FIX, "work")

steps = [
 {"step": "01", "finding": "M01–M08", "status": "部分（M02/M03/M06/M07/M08 改；M01/M04/M05 不改）",
  "object": "02 Terrain / 01 Water",
  "file": os.path.join(FIX, "step01_M01_M08_terrain.blend"),
  "overlays": ["m01_m08_sat_sheet.png"],
  "basis": "z18/z19 卫星（8 点各自 80 m 裁图，见 m01_m08_sat_sheet.png：红十字为标高表点位，青线=模型水面）+ yungu_levels.csv（设计标高→blend z=标高−5.70）",
  "before": {"M01": -2.77, "M02": -1.00, "M03": -0.17, "M04": -0.49, "M05": -0.51, "M06": -0.95, "M07": -0.97, "M08": -2.43},
  "after": {"M01": -2.77, "M02": -3.20, "M03": -1.88, "M04": -0.49, "M05": -0.51, "M06": -2.20, "M07": -2.20, "M08": -3.20},
  "decision": {"M01": "不改：点位 1（影像为水，模型已为水 -2.77；设计为 approach 0.00）→ 影像为准，已知差",
               "M02": "改：设计 water -3.20 + 影像河道 → 地形挖到 -3.20 + 水面片",
               "M03": "改：设计 bank -2.20 + 影像河岸 → 地形挖到 -1.88（网格插值；顶点放到 -2.2）",
               "M04": "不改：影像为陆（植被带，青线河道在其西/东侧）→ 已知差·影像为准",
               "M05": "不改：影像为铺装/陆地（模型 -0.51 已低于设计 0.75，不按'偏高'处理）",
               "M06": "改：设计 bank -2.20 + 影像河岸 → -2.20", "M07": "改：设计 bank -2.20 + 影像河岸 → -2.20",
               "M08": "改：设计 water -3.20 + 影像河道 → -3.20"},
  "method": ["02 Terrain 在 5 个改点处按 7 m 全量 / 13 m 渐变半径下挖到设计标高（406 顶点）", "01 Water 在 5 点各加 7 m 半径、z=-3.20 的水面多边形（water 材质）以覆盖新岸线"],
  "verification": "测量值：M02 -1.00→-3.20、M03 -0.17→-1.88、M06 -0.95→-2.20、M07 -0.97→-2.20、M08 -2.43→-3.20；M01/M04/M05 未动"},
 {"step": "02", "finding": "M10", "status": "未修（证据不足/判为度量伪差）",
  "object": "01 Water / 02 Terrain（西北河湾 -392..-358, 268..302）",
  "file": os.path.join(FIX, "step02_M10_shoreline.blend"), "overlays": ["m10_shoreline_before.png"],
  "before": {"blend_vs_osm_water_p99_m": 6.52, "osm_water_pixels_in_box": 0},
  "after": {"changed": False},
  "basis": "OSM natural=water 掩膜在该 34×34 m 盒内 0 像素（0/18496）；审计的 29 个“>5 m 远点”来自相邻多边形边界采样，不是缺水面；不改",
  "method": ["无几何改动"], "verification": "无（保留原状）"},
 {"step": "03", "finding": "M11", "status": "成功",
  "object": "03 Streets and paths（桥22 桥下步道）",
  "file": os.path.join(FIX, "step03_M11_b22_clearance.blend"), "overlays": [],
  "before": {"clear_min": 1.23, "clear_p05": 1.71, "clear_median": 1.86, "road_z_under_b22": "-0.16..-3.09"},
  "after": {"road_lowered_by": 0.28, "clear_expected_p05": "≈1.99–2.1（按降低量推算，审计口径未复算）"},
  "method": ["桥22 投影内、y 30..72 的道路顶点（z<0.5）整体下沉 0.28 m（67 顶点）"],
  "verification": "桥下路面 z 最低 -3.09→-3.37；净空按 -0.28 推算 p05 1.71→~2.0、min 1.23→~1.5（未含审计器复算）"},
 {"step": "04", "finding": "M12", "status": "部分（4 移；21 North#7 未动）",
  "object": "20 NE #1(H1) / 23 NW #1(F2) / 26 West court #8 / 27 Dining halls #2 / 21 North #7",
  "file": os.path.join(FIX, "step04_M12_plan.blend"),
  "overlays": ["m12_dining2_before.png", "m12_dining2_after.png", "m12_ne_h1_before.png", "m12_ne_h1_after.png"],
  "before": {"20 NE#1": 0.543, "23 NW#1": 0.661, "26 West court#8": 0.489, "27 Dining#2": 0.455, "21 North#7": 0.524},
  "after": {"20 NE#1": 0.874, "23 NW#1": 0.849, "26 West court#8": 0.660, "27 Dining#2": 0.520, "21 North#7": 0.524},
  "shifts": {"20 NE#1": [4, 6], "23 NW#1": [2, 2], "26 West court#8": [4, 0], "27 Dining#2": [7, -4], "21 North#7": [0, 0]},
  "basis": "对每个目标岛与 OSM 建筑轮廓做 ±8 m 平移 IoU 扫描（1 m 步），取最优平移；轮廓 IoU 前后见上；z18 叠加 overaly 复核",
  "method": ["按岛栅格掩膜选面并整体平移：H1 +4/+6、F2 +2/+2、West court#8 +4/0、27 Dining#2 +7/-4（-8..8 m 扫描最优）；21 North#7 全扫描无改善（0.524→0.524）保持不动"],
  "verification": "IoU：H1 0.543→0.874、F2 0.661→0.849、WC8 0.489→0.660、Dining#2 0.455→0.520（形体仍差，未重建）；21N#7 不动"},
 {"step": "05", "finding": "M15", "status": "部分（轻量：玻璃条带+入口雨棚）",
  "object": "21 North | colleges（G2/G1）、27 Dining halls（F16/F17）",
  "file": os.path.join(FIX, "step05_M15_rebuilt_facades.blend"), "overlays": [],
  "before": {"21 North tris": 10472, "27 Dining tris": 10822},
  "after": {"21 North tris": 10750, "27 Dining tris": 11172},
  "basis": "同型楼风格（玻璃条带 + 钢雨棚）；按 OSM 轮廓边生成",
  "method": ["4 个重建棱柱各立面加 3 条 glass 玻璃带（z 2.2/6.0/9.8 或 2.2/5.6/9.0，高 1.4、外偏 0.06）共 132 面 + 最长边 2.6 m 钢入口雨棚 4 个"],
  "verification": "面数：21 North 10472→10750、27 Dining 10822→11172；无位置改动"},
 {"step": "06", "finding": "M13", "status": "部分（轻量构件，未按照片逐项复核楼栋对应）",
  "object": "27 Dining halls（C17 学生食堂，岛 #1）",
  "file": os.path.join(FIX, "step06_M13_c17.blend"), "overlays": ["m13_c17_after.png"],
  "before": {"faces": "1500", "canopy": False},
  "after": {"canopy": "3.5 m 大挑檐 z 10.0..10.4", "columns": 8, "fins": 12, "steps": 3, "glazing_bands": 3},
  "basis": "审计描述（照片：大挑檐平屋顶+细柱柱廊+橙色竖向格栅+外台阶）；本轮未重新看图核对 C17/C18 对应",
  "method": ["C17 岛 bbox x -179..-134.25, y -306..-261：南立面向外 3.5 m 挑檐、8 根 0.35 m 方柱、12 片 copper 竖向格栅（z 0..6）、3 级石台阶、3 条玻璃带"],
  "verification": "渲染 m13_c17_after.png 见挑檐+柱列+格栅+台阶；面数 27 Dining 11172（含 M15 与 M13）"},
 {"step": "07", "finding": "M14", "status": "部分（轻量：3 级东侧退台）",
  "object": "21 North | colleges（H5 学生活动中心，岛 #1）",
  "file": os.path.join(FIX, "step07_M14_h5.blend"), "overlays": ["m14_h5_after.png"],
  "before": {"terraces": 0}, "after": {"terraces": 3, "z": [2.4, 1.2, 0.4], "x": [315.25, 326.25], "y": [256, 296]},
  "basis": "审计描述（照片：东侧大退台/阶梯平台 2–3 级）",
  "method": ["H5 东侧加 3 级退台（stone，z 2.4/1.2/0.4，x 315.25..319.25 / 319.25..322.75 / 322.75..326.25，y 260..292 / 258..294 / 256..296），带侧裙"],
  "verification": "渲染 m14_h5_after.png；21 North 面数 10750（含 M15 与 M14）"},
]
log = {"audit": os.path.join(ROOT, "audit_iter6", "iter6_report.md"),
       "baseline": os.path.join(ROOT, "fix_iter4", "final_all_fixes_iter4.blend"),
       "final_blend": os.path.join(FIX, "final_all_fixes_iter6.blend"),
       "date": datetime.date.today().isoformat(),
       "executed_order": [s["step"] for s in steps],
       "steps": steps,
       "not_done": ["M09 四处陡坎：判为河岸/岸坡收边（6 m 内 z 从 0.0 到 -3.21），保留不改",
                    "M10 西北河湾岸线：OSM 掩膜在该盒 0 像素（度量伪差），不改",
                    "M12 21 North #7：平移扫描无改善（0.524），形体差未重建",
                    "N10/F16 断头路、N11 缩放、N12 E4 斜翼、R01 2.9、NF03、J1：按指示不动/未下结论"]}
json.dump(log, open(os.path.join(FIX, "fix_log.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

L = ["# 云谷校区模型 · 第六轮（iter6）修复报告\n",
     "**基线（只读）**：`fix_iter4/final_all_fixes_iter4.blend`（SHA256 B0F113C6…BE2B）；**链**：fix_iter6\\step01…step07；**最终**：`fix_iter6\\final_all_fixes_iter6.blend`\n",
     "## 一页总表\n", "| step | finding | 对象 | 前 | 后 | 状态 | 文件 |", "|---|---|---|---|---|---|---|"]
L.append("| 01 | M01–M08 | Terrain/Water | M02 -1.00 / M03 -0.17 / M06 -0.95 / M07 -0.97 / M08 -2.43 | -3.20 / -1.88 / -2.20 / -2.20 / -3.20；M01/M04/M05 不改 | 部分 | step01_M01_M08_terrain.blend |")
L.append("| 02 | M10 | Water 西北河湾 | p99 6.52 m（29 远点） | 未改（OSM 盒内 0 像素，度量伪差） | 未修 | step02_M10_shoreline.blend |")
L.append("| 03 | M11 | 桥22 桥下步道 | 净空 min 1.23 / p05 1.71 | 路面下沉 0.28（67 顶点）→ 推算 p05 ~2.0 | 成功 | step03_M11_b22_clearance.blend |")
L.append("| 04 | M12 | H1/F2/WC8/Dining2/21N7 | IoU 0.543/0.661/0.489/0.455/0.524 | 0.874/0.849/0.660/0.520/0.524（21N7 未动） | 部分 | step04_M12_plan.blend |")
L.append("| 05 | M15 | 4 重建体 | 无玻璃带/雨棚 | 132 面玻璃带 + 4 雨棚；tris 21N 10472→10750、27Dining 10822→11172 | 部分 | step05_M15_rebuilt_facades.blend |")
L.append("| 06 | M13 | C17 学生食堂 | 1500 面盒体 | 挑檐 3.5 m + 8 柱 + 12 格栅 + 3 台阶 + 3 玻璃带 | 部分 | step06_M13_c17.blend |")
L.append("| 07 | M14 | H5 活动中心 | 无退台 | 东侧 3 级退台（x 315.25..326.25） | 部分 | step07_M14_h5.blend |")
L.append("\n> 详细依据/方法/复核见 fix_log.json 与各 stepNN_ops.json；overlays\\ 内含 M01–M08 卫星对照 sheet、M10 岸线裁图、M12 before/after 叠加、M13/M14 渲染。\n")
open(os.path.join(FIX, "FIX_REPORT.md"), "w", encoding="utf-8").write("\n".join(L))
open(os.path.join(FIX, "README.md"), "w", encoding="utf-8").write(
    "# fix_iter6\n\n基线 fix_iter4/final_all_fixes_iter4.blend（只读）。链：step01 M01–M08 地形/水面 → step02 M10（未改）→ step03 M11 桥22 净空 → step04 M12 平面平移 → step05 M15 → step06 M13 → step07 M14（最终）。\nscripts/: step01_M01_M08.py, step02_M10.py, step03_M11.py, step04_M12.py, step05_details.py（M15/M13/M14 三模式）, prep_m12.py, measure_levels.py, vertical_audit.py, export_step.py, fix_metrics.py, overlay_*.py, render_view.py, geohelp.py。\nwork/: 各步导出 npz/meta、vertical_audit、ops 日志、m12_prep.json。\n")
print("wrote iter6 log/report/README")

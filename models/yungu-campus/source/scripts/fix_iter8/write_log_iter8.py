# -*- coding: utf-8 -*-
import json, os, datetime
ROOT = r"G:\workplace\westlake\yungu_blend_project"
FIX = os.path.join(ROOT, "fix_iter8")
steps = [
 {"step": "01", "finding": "R01", "status": "成功",
  "object": "01 Water | design pool and revetments + 03 Streets and paths（M02/M06/M07/M08 水盘）",
  "file": os.path.join(FIX, "step01_R01_water_fix.blend"),
  "overlays": ["r01_m02_before.png", "r01_m02_after.png", "r01_m08_before.png", "r01_m08_after.png"],
  "before": {"road_and_blend_water_m2": 213.2, "note": "iter6 新增 5 片 r=7 的 z=-3.20 水面盘（M02/M03/M06/M07/M08）"},
  "after": {"road_and_blend_water_m2": 46.6, "water_cells": {"M02": 103, "M03": "octagon", "M06": 0, "M07": 0, "M08": 55}, "slabs": {"M02": True, "M08": True}},
  "method": [
    "删除 iter6 step01 的 5 片八边形水面盘（01 Water 的 5 个 water 面）",
    "M06/M07：不再放水盘（bank 地形保持 -2.20；原水盘埋在 -2.2 地形下不可见 → 删）",
    "M03：照旧放回 r=7 八边形水面（z=-3.20，该处无路压水）",
    "M02/M08：改为 1 m 单元水面（z=-3.20），单元中心 0.5 m 内（2 格膨胀）有任一 02 道路与广场对象的路面/铺装单元则剔除 → 水只在无路处；M02 103 格、M08 55 格",
    "M02/M08 路面跨水处加石板+4 根角柱：M02 slab x -177.8..-167.8 y -236.0..-231.8 z -1.59..-1.09（红步道 -0.94 下 0.5 m 板）；M08 slab x -237.5..-229.4 y -158.0..-145.8 z -2.75..-2.25；柱 0.4 m 见方下到 -3.20（stone 材质，03 Streets and paths）",
  ],
  "verification": "路∩blend 水：213.2 → 46.6 m²（低于基线）；标高：M02 -3.20、M03 -1.88、M06 -2.20、M07 -2.20、M08 -3.20（与 iter6 一致，均合格）；跨水路面有 0.5 m 板+4 柱支承（板底距水 1.6–1.8 m）"},
 {"step": "02", "finding": "R02", "status": "成功",
  "object": "03 Streets and paths（H1 轮廓内铺装）",
  "file": os.path.join(FIX, "step02_R02_H1.blend"),
  "overlays": ["r02_h1_before.png", "r02_h1_after.png"],
  "before": {"road_in_H1_osm_polygon_m2": 167.6, "road_in_H1_building_mask_m2": 159.8},
  "after": {"road_in_H1_osm_polygon_m2": 2.2, "road_in_H1_building_mask_m2": 0.0},
  "method": ["以 H1 的 OSM 轮廓 1086146163（11 点，bbox 372.0..452.3 / 313.5..378.9）拉伸闭合体对 03 Streets and paths 做 Boolean DIFFERENCE（EXACT）；H1 保持 OSM 位置不动（IoU 0.874）；空材质槽移除"],
  "verification": "路∩H1 OSM 轮廓 167.6→2.2 m²（残余为 0.25 m 栅格边界薄带）；路∩H1 建筑掩膜 159.8→0.0 m²；H1 位置/IoU 不变"},
 {"step": "03", "finding": "P2 形体差（27 Dining#2 / 21 North#7）", "status": "不改·记录",
  "object": "27 Dining halls #2 (164.1,-277.1) / 21 North #7 (-416.8,470.1)",
  "file": os.path.join(FIX, "step02_R02_H1.blend"),
  "overlays": [],
  "before": {"27 Dining#2_iou": 0.520, "21 North#7_iou": 0.524},
  "after": {"27 Dining#2_iou": 0.520, "21 North#7_iou": 0.524},
  "method": ["iter6 的 ±8 m 平移扫描已无改善（27 Dining#2 0.455→0.520 后饱和；21 North#7 0.524→0.524）；两者面积与 OSM 轮廓差异大（1852 vs 1311 m²、410 vs 350 m²），判为形体差，未按 OSM 重画"],
  "verification": "标注“形体差·接受”；不盲从 OSM"},
]
log = {"audit": os.path.join(ROOT, "audit_iter7", "iter7_report.md"),
       "baseline": os.path.join(ROOT, "fix_iter6", "final_all_fixes_iter6.blend"),
       "final_blend": os.path.join(FIX, "final_all_fixes_iter8.blend"),
       "date": datetime.date.today().isoformat(), "steps": steps,
       "not_done": ["R03 cliff cells +78（信息项，不修）", "N10/F16 断头路（待用户拍板）", "N11/N12/R01 2.9/NF03/J1（不动）",
                    "27 Dining#2 / 21 North#7 形体差（接受）"]}
json.dump(log, open(os.path.join(FIX, "fix_log.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
L = ["# iter8 修复报告（第七轮复审回归修复）\n",
     "**基线**：fix_iter6/final_all_fixes_iter6.blend（SHA 29B23E5B…）；**最终**：fix_iter8/final_all_fixes_iter8.blend\n",
     "| step | finding | 前 | 后 | 文件 |", "|---|---|---|---|---|",
     "| 01 | R01 | 路∩blend 水 213.2 m²；水盘压路/埋没 | 路∩blend 水 46.6 m²；M06/M07 删水盘；M02/M08 单元水面避路 + 0.5 m 板+4 柱；标高 M02 -3.20/M06 -2.20/M07 -2.20/M08 -3.20 | step01_R01_water_fix.blend |",
     "| 02 | R02 | 路∩H1 轮廓 167.6 / 路∩H1 掩膜 159.8 | 2.2 / 0.0（H1 保持 IoU 0.874） | step02_R02_H1.blend |",
     "| 03 | P2 | 27 Dining#2 0.520 / 21 North#7 0.524 | 不变（形体差·接受） | step02_R02_H1.blend |",
     "\n## 说明\n- R01：iter6 的 5 片八边形水盘（r=7,z=-3.20）按 01 Water 顶点识别并删除；M02/M08 用 1 m 单元重铺，2 格（0.5 m）膨胀的路面掩膜内单元剔除；跨水步道/车道下加 0.5 m 石板 + 4 角柱（下到 -3.20）。M06/M07 水盘取消（bank -2.20 维持）。\n- R02：H1 的 OSM 轮廓 1086146163 布尔差集切掉 03 Streets and paths 内铺装，楼不动。\n- 叠加图：overlays\\r01_m02_{before,after}.png、r01_m08_{before,after}.png、r02_h1_{before,after}.png\n- 未做：R03 信息项；N10 待拍板；N11/N12/R01 2.9/NF03/J1 不动；27 Dining#2、21 North#7 形体差接受。\n"]
open(os.path.join(FIX, "FIX_REPORT.md"), "w", encoding="utf-8").write("\n".join(L))
open(os.path.join(FIX, "README.md"), "w", encoding="utf-8").write(
    "# fix_iter8\n\n基线 fix_iter6/final_all_fixes_iter6.blend（只读）。链：step01 R01（水面重铺/支撑）→ step02 R02（H1 铺装裁剪）= final。\nscripts/: step01_R01.py, step02_R02.py, export_step.py, fix_metrics.py, overlay_region.py, overlay_bldg.py, measure_levels.py, geohelp.py, geo_common.py。\nwork/: base/step01/step02 导出 npz+meta、road_mask.npy、h1_poly.json、ops 日志。\n")
print("wrote iter8 log/report/README")

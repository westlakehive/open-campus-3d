# -*- coding: utf-8 -*-
import json, os, datetime
ROOT = r"G:\workplace\westlake\yungu_blend_project"
FIX = os.path.join(ROOT, "fix_iter10")
steps = [
 {"step": "01", "finding": "M02 slab top", "status": "成功",
  "object": "03 Streets and paths（M02 石板/柱顶）",
  "file": os.path.join(FIX, "step01_M02_slab_top.blend"),
  "overlays": ["m02_slab_before.png", "m02_slab_after.png"],
  "before": {"slab_top": -1.09, "slab_bottom": -1.59, "post_bottom": -3.20, "road_z_range": [-1.02, -0.27]},
  "after": {"slab_top_range": [-1.04, -0.29], "slab_bottom": -1.59, "post_top": -1.59, "post_bottom": -3.20, "gap_to_road_m": 0.02},
  "method": ["在 iter8 石板顶（-1.09）上叠加随坡楔形顶面：0.6 m 网格 18×8 节点，节点 z = 红步道 ztop 栅格（0.25 m）− 0.02；无效节点取最近有效值，且不低于 -1.09；边界裙边下到 -1.09；三角面 stone 材质；面内零面积三角已清理",
             "板底/柱顶（-1.59）与柱底（-3.20）不变 → 柱仍与板底相接并落地"],
  "verification": "板顶跟着红道 z（-1.04..-0.29），与路面下沿差 0.02；路∩blend 水 46.6→49.4 m²（+2.8，板体进入原水面格）；零面积三角 0"},
 {"step": "02", "finding": "M08 slab top", "status": "成功",
  "object": "03 Streets and paths（M08 石板/柱顶）",
  "file": os.path.join(FIX, "step02_M08_slab_top.blend"),
  "overlays": ["m08_slab_before.png", "m08_slab_after.png"],
  "before": {"slab_top": -2.25, "slab_bottom": -2.75, "post_bottom": -3.20, "road_z_range": [-2.81, -0.46]},
  "after": {"slab_top_range": [-2.25, -0.50], "slab_bottom": -2.75, "post_top": -2.75, "post_bottom": -3.20, "gap_to_road_m": 0.02},
  "method": ["在 iter8 石板顶（-2.25）上叠加随沥青坡的楔形顶面：0.8 m 网格 11×16 节点，节点 z = 沥青 ztop 栅格 − 0.02（低于 -2.25 处保持 -2.25）；边界裙边下到 -2.25；triangulate 后删除 3 个零面积面",
             "板底/柱顶（-2.75）与柱底（-3.20）不变"],
  "verification": "板顶 -2.25..-0.50 随沥青坡，与路面差 0.02（低端 0）；路∩blend 水 49.4（与 step01 同）；零面积三角 0；柱与板底相接、柱底 -3.20"},
 {"step": "03", "finding": "水格平滑 / 其它", "status": "记录未做",
  "object": "01 Water（M02/M08 1 m 水格锯齿边）",
  "file": os.path.join(FIX, "step02_M08_slab_top.blend"),
  "overlays": [],
  "before": {"jagged_water_cells": True}, "after": {"unchanged": True},
  "method": ["水边平滑需按路缘重新生成多边形，时间不足 → 记“外观低优先”"],
  "verification": "未改；Dining#2/21N#7 形体差·接受、R03、N10 待拍板、N11/N12/R01 2.9/NF03/J1 不动"},
]
log = {"audit": os.path.join(ROOT, "audit_iter9", "iter9_report.md"),
       "baseline": os.path.join(ROOT, "fix_iter8", "final_all_fixes_iter8.blend"),
       "final_blend": os.path.join(FIX, "final_all_fixes_iter10.blend"),
       "date": datetime.date.today().isoformat(), "steps": steps,
       "metrics": {"road_and_blend_water_m2": {"base": 46.6, "step01": 49.4, "step02": 49.4}, "zero_area_tris": {"base": 0, "final": 0}}}
json.dump(log, open(os.path.join(FIX, "fix_log.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
L = ["# iter10 修复报告（第九轮复审 P2 小项）\n",
     "**基线**：fix_iter8/final_all_fixes_iter8.blend；**最终**：fix_iter10/final_all_fixes_iter10.blend\n",
     "| step | 项 | 前 | 后 | 文件 |", "|---|---|---|---|---|",
     "| 01 | M02 石板顶 | 顶 -1.09 / 底 -1.59；红道 -1.02..-0.27（差 0.09–0.44） | 随坡楔形顶 -1.04..-0.29（与路面差 0.02）；底/柱顶 -1.59、柱底 -3.20 不变 | step01_M02_slab_top.blend |",
     "| 02 | M08 石板顶 | 顶 -2.25 / 底 -2.75；沥青 -2.81..-0.46（低端 0、高端差 1.49） | 随沥青坡楔形顶 -2.25..-0.50（差 0.02）；底/柱顶 -2.75、柱底 -3.20 不变 | step02_M08_slab_top.blend |",
     "| 03 | 水格平滑 | 1 m 水格锯齿 | 未做（外观低优先） | — |",
     "\n## 指标\n- 路∩blend 水：46.6 → 49.4 m²（+2.8：楔形板体进入原水面格；仍远低于 iter6 基线 213.2 / 审计 79 目标线）\n- 零面积三角：0 → 0（step02 删除 3 个 + 裙边跳过几乎为零的高度）\n- 板与柱接合：板底=柱顶（M02 -1.59、M08 -2.75）、柱底 -3.20 落地（不变）\n- 渲染：overlays/m02_slab_{before,after}.png、m08_slab_{before,after}.png\n"]
open(os.path.join(FIX, "FIX_REPORT.md"), "w", encoding="utf-8").write("\n".join(L))
open(os.path.join(FIX, "README.md"), "w", encoding="utf-8").write(
    "# fix_iter10\n\n基线 fix_iter8/final_all_fixes_iter8.blend（只读）。step01 M02 石板顶随坡（0.6 m 网格楔形，红道 ztop-0.02）；step02 M08 石板顶随沥青坡（0.8 m 网格楔形）→ final。\nscripts/: fix_slab_top.py（M02/M08 两模式）, export_step.py, fix_metrics.py, render_view.py, geohelp.py。work/: base/step01/step02 导出 + road_ztop_M02/M08.npy + ops。\n")
print("wrote iter10 log")

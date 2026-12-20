# -*- coding: utf-8 -*-
import json, os, datetime
ROOT = r"G:\workplace\westlake\yungu_blend_project"
FIX = os.path.join(ROOT, "fix_iter14")
LOG = {"audit": os.path.join(ROOT, "audit_iter14", "iter14_report.md"),
       "baseline": os.path.join(ROOT, "fix_iter12", "final_all_fixes_iter12.blend"),
       "final_blend": os.path.join(FIX, "final_all_fixes_iter14.blend"),
       "date": datetime.date.today().isoformat(),
       "steps": [
         {"step": "01", "finding": "X01/X02", "status": "成功（锯齿三角清理，渲染复核）",
          "object": "02 Terrain（图书馆岛西/北岸 + 桥15东端岸坡）",
          "file": os.path.join(FIX, "step01_X01_X02_terrain_teeth.blend"),
          "overlays": ["x01_before.png", "x01_after.png"],
          "before": {"X01_zr_gt_0.8_tris": 116, "X01_area_m2": 151.2, "X02_zr_gt_0.8_tris": 518, "X02_area_m2": 1253.3, "terrain_verts": 108596, "terrain_tris": 212476},
          "after": {"X01_zr_gt_0.8_tris": 0, "X01_area_m2": 0.0, "X02_zr_gt_0.8_tris": 0, "X02_area_m2": 0.0, "terrain_verts": 109747, "terrain_tris": 214753,
                    "teeth_raised": 18, "steep_tris_subdivided": 558},
          "method": ["在岛区 (−200..−10, 150..330) 内迭代 4 遍：凡 z-range>0.8 且同一三角内同时含平台顶顶点(z≥−1.75)与水底顶点(z≤−3.1)的三角形，把其水底顶点抬到坡中 −2.45（共 18 个）→ 消除 0.5–1 m 内 1.5 m 直坠的锯齿",
                     "随后对 z-range>0.8 的岸坡三角形做 1 级线性细分（保持曲面不变，单三角形落差减半），迭代至 0 个（共细分 558 个，pass 1:65、pass 2:1）",
                     "平台顶 −1.71、水底 −3.20/3.21 标高未动，岸线平面未挪位；只改 02 Terrain"],
          "verification": "X01（(−140..−100, 264..296)）：zr>0.8 三角 116/151.2 m² → 0；X02（(−200..−10, 150..330)）：518/1253.3 m² → 0；地形 108596→109747 顶点、212476→214753 三角；同机位渲染 cam(−135,340,24)→(−98,252,0) lens30 见 overlays/x01_before.png / x01_after.png"},
         {"step": "02", "finding": "X06", "status": "未做（记录）",
          "object": "01 Water（M02/M08 1 m 水格锯齿边）",
          "file": os.path.join(FIX, "final_all_fixes_iter14.blend"),
          "overlays": [],
          "before": {"jagged_water_cells": True}, "after": {"unchanged": True},
          "method": ["外观低优先项，本轮只做 X01/X02 岸坡；水格仍为 1 m 单元（iter8）"],
          "verification": "未改动水面；无新冲突"},
         {"step": "03", "finding": "复核", "status": "记录",
          "object": "—", "file": os.path.join(FIX, "final_all_fixes_iter14.blend"), "overlays": [],
          "before": {}, "after": {"note": "桥 15/桥 12 本体未动；路∩水未变；N10 断头路保留观察不动"},
          "method": ["链：base(fix_iter12) → step01 → final"], "verification": "对象 71 / 集合 10 / 材质槽不变；只改 02 Terrain"}],
       "not_done": ["X06 水格平滑（外观低优先，未做）", "桥 15/12、24 桥、路网、建筑、N10 均未动"]}
json.dump(LOG, open(os.path.join(FIX, "fix_log.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
L = ["# iter14 修复报告（岸坡锯齿 X01/X02）\n",
     "**基线**：fix_iter12/final_all_fixes_iter12.blend；**最终**：fix_iter14/final_all_fixes_iter14.blend\n",
     "| step | 项 | 前 | 后 | 文件 |","|---|---|---|---|---|",
     "| 01 | X01/X02 岸坡锯齿 | X01 zr>0.8 三角 116 / 151.2 m²；X02 518 / 1253.3 m²；18 个水底齿顶点与平台顶同三角 | 0 / 0 m²；齿顶点抬到 −2.45（18 个）；558 个陡三角 1 级细分至 0 个 zr>0.8；顶点 108596→109747、三角 212476→214753 | step01_X01_X02_terrain_teeth.blend |",
     "| 02 | X06 水格锯齿 | 1 m 水格 | 未做（外观低优先） | — |",
     "\n## 说明\n- 方法：迭代 4 遍，抬齿（同三角含 −1.71 与 −3.21 时把 −3.21 顶点抬到坡中 −2.45）+ 对 zr>0.8 岸坡三角做线性细分（曲面不变、落差减半）。\n- 标高设计未动：平台 −1.71、水底 −3.20/3.21；岸线平面未挪位；只改 02 Terrain。\n- 同机位渲染：overlays/x01_before.png、x01_after.png（cam(−135,340,24)→(−98,252,0) lens30）。\n- 未动：桥 15/12、其余桥、路网、建筑、N10（保留观察）、X06 未做。\n"]
open(os.path.join(FIX, "FIX_REPORT.md"), "w", encoding="utf-8").write("\n".join(L))
open(os.path.join(FIX, "README.md"), "w", encoding="utf-8").write(
    "# fix_iter14\n\n基线 fix_iter12/final_all_fixes_iter12.blend。step01 X01/X02 岸坡锯齿（抬齿 18 + 陡三角细分 558）→ final。\nscripts/: step01_teeth.py, dry_teeth.py, export_step.py, fix_metrics.py, render_view.py, geohelp.py。work/: base/step01 导出。overlays/: x01_before/after.png。\n")
print("wrote iter14 log")

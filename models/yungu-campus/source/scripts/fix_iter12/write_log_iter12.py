# -*- coding: utf-8 -*-
import json, os, datetime
ROOT = r"G:\workplace\westlake\yungu_blend_project"
FIX = os.path.join(ROOT, "fix_iter12")
steps = [
 {"step": "01", "finding": "M02 楔顶精确化", "status": "成功（边界节点残余）",
  "object": "03 Streets and paths（M02 石板顶）", "file": os.path.join(FIX, "step01_M02_slab_top.blend"),
  "overlays": ["m02_slab_before.png", "m02_slab_after.png"],
  "before": {"top_range": [-1.04, -0.29], "diff_median": 0.020, "within_0.03_pct": 55.7, "gt_0.05": 51, "lt_minus_0.05": 16},
  "after": {"top_range": [-1.090, -0.392], "diff_median": 0.020, "diff_min": -0.210, "diff_max": 0.094,
            "within_0.03_pct": 94.7, "gt_0.05": 5, "lt_minus_0.05": 2},
  "method": ["删除 iter10 楔顶/裙边/旧板顶（stone, bbox 内 z>-1.589，342 面）；按 0.5 m 网格（18×8 节点）重建顶面：节点用红道水平三角面做点在三角形内的重心插值 z=路面顶−0.02；无三角覆盖的边界节点取最近三角面最近点 z−0.02；边界裙边回接板底 −1.59；triangulate+零面积清理（0）",
             "板底/柱顶 −1.59、柱底 −3.20 不动"],
  "verification": "顶点差（路顶−楔顶）：median +0.020，|差|≤0.03 由 55.7%→94.7%；超出 ±0.05 仅 5+2 个（均在网格边界、道路三角未覆盖的节点）"},
 {"step": "02", "finding": "M08 楔顶精确化（去 −2.25 clamp）", "status": "成功（边界节点残余）",
  "object": "03 Streets and paths（M08 石板顶）", "file": os.path.join(FIX, "step02_M08_slab_top.blend"),
  "overlays": ["m08_slab_before.png", "m08_slab_after.png"],
  "before": {"top_range": [-2.25, -0.50], "diff_median": -0.010, "within_0.03_pct": 32.6, "gt_0.05": 49, "lt_minus_0.05": 75},
  "after": {"top_range": [-2.850, -0.500], "diff_median": 0.020, "diff_min": -0.245, "diff_max": 0.330,
            "within_0.03_pct": 91.6, "gt_0.05": 8, "lt_minus_0.05": 16},
  "method": ["删除 iter10 楔顶/裙边/旧板顶（stone, bbox 内 z>-2.749，423 面）；0.5 m 网格（11×16 节点）重建顶面：沥青水平三角面重心插值 z=路面顶−0.02，去掉 −2.25 clamp，最低到 −2.85；无覆盖边界节点取最近点；裙边回接板底 −2.75；零面积清理（0）",
             "板底/柱顶 −2.75、柱底 −3.20 不动"],
  "verification": "顶点差：median +0.020，|差|≤0.03 由 32.6%→91.6%；超差 8+16 个（边界无路面三角覆盖的节点）；路∩blend 水 49.4 m² 不变；零面积三角 0"},
 {"step": "03", "finding": "复核", "status": "记录",
  "object": "—", "file": os.path.join(FIX, "final_all_fixes_iter12.blend"), "overlays": [],
  "before": {"road_and_water_m2": 49.4}, "after": {"road_and_water_m2": 49.4, "zero_area": 0},
  "method": ["路∩blend 水 49.4 不变；零面积 0；板底/柱顶/柱底未动（M02 −1.59/−1.59/−3.20，M08 −2.75/−2.75/−3.20）"],
  "verification": "水格锯齿边平滑仍未做（外观低优先，未在本轮要求内）"},
]
log = {"audit": os.path.join(ROOT, "audit_iter11", "iter11_report.md"),
       "baseline": os.path.join(ROOT, "fix_iter10", "final_all_fixes_iter10.blend"),
       "final_blend": os.path.join(FIX, "final_all_fixes_iter12.blend"),
       "date": datetime.date.today().isoformat(), "steps": steps}
json.dump(log, open(os.path.join(FIX, "fix_log.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
L = ["# iter12 修复报告（楔顶精确插值）\n",
     "**基线**：fix_iter10/final_all_fixes_iter10.blend；**最终**：fix_iter12/final_all_fixes_iter12.blend\n",
     "| step | 项 | 前 | 后 | 文件 |", "|---|---|---|---|---|",
     "| 01 | M02 楔顶 | 顶 −1.04..−0.29；median +0.020；≤0.03 55.7%；>0.05 51 / <−0.05 16 | 顶 −1.090..−0.392；median +0.020；≤0.03 94.7%；>0.05 5 / <−0.05 2 | step01_M02_slab_top.blend |",
     "| 02 | M08 楔顶 | 顶 −2.25..−0.50（clamp）；median −0.010；≤0.03 32.6%；>0.05 49 / <−0.05 75 | 顶 −2.850..−0.500（无 clamp）；median +0.020；≤0.03 91.6%；>0.05 8 / <−0.05 16 | step02_M08_slab_top.blend |",
     "\n## 方法\n- 删除 iter10 的楔顶/裙边与旧板顶（stone，bbox 内 z>板底），按 0.5 m 网格重建：节点 z = 路面三角面内重心插值 − 0.02（M02 红道 / M08 沥青）；无三角覆盖的边界节点取最近三角面最近点 z−0.02；裙边回接板底；triangulate 后零面积面删除。\n- 板底/柱顶/柱底未动：M02 −1.59（柱底 −3.20）、M08 −2.75（柱底 −3.20）。\n- 残余超差节点都在网格边界（道路三角未覆盖处），其“路面顶”只能取最近点；若审计用 0.25 m 栅格 ztop 作为路顶，边界处会有定义差。\n- 路∩blend 水 49.4 m² 不变；零面积三角 0；渲染 overlays\\m02_slab_{before,after}.png、m08_slab_{before,after}.png。\n"]
open(os.path.join(FIX, "FIX_REPORT.md"), "w", encoding="utf-8").write("\n".join(L))
open(os.path.join(FIX, "README.md"), "w", encoding="utf-8").write(
    "# fix_iter12\n\n基线 fix_iter10/final_all_fixes_iter10.blend。step01 M02 板顶按红道三角精确插值（0.5 m 网格）；step02 M08 板顶按沥青三角精确插值（去 −2.25 clamp）→ final。\nscripts/: fix_slab_top2.py, check_wedge.py, export_step.py, fix_metrics.py, render_view.py, geohelp.py。work/: base/step01/step02 导出 + ops。overlays/: m02/m08 slab before/after 渲染。\n")
print("wrote iter12 log")

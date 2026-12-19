# iter16 报告 — 02 Terrain 零面积三角清理
基线：fix_iter14/final_all_fixes_iter14.blend（0AD73A38…）；最终：fix_iter16/final_all_fixes_iter16.blend
步骤 step01（step01_zeroarea_clean.blend）：
- 仅对 02 Terrain：dissolve_degenerate(dist 1e-6) → 以双精度三角面积判据（<1e-6）反复 collapse 最短边/删除退化 → 全三角化并终结。
- 前后：导出三角面积 <1e-6：17 → 0；<1e-9：7 → 0（Blender bmesh 内 12→0）。顶点 109747→109729（−18）；三角 214753→214717（−36）；zmin −3.21 / zmax 1.91 不变；非流形 0→0；边界边 4799→4799（无新增开口）。
- 形状不变：123 标高点 base vs step01 mean|Δz| = 0.000000；地形 vs 设计 mean|Δ| 0.0957（同前，审计 0.097 口径近似）。
- 其他对象未动：objects 71 / collections 10 不变；路∩blend 水 49.4 m² 不变。
脚本：scripts/step01_clean.py、export_step.py、fix_metrics.py。work/: base/step01 导出 + step01_ops.json。

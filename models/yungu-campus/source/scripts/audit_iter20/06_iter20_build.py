# -*- coding: utf-8 -*-
import json, os
ROOT = r"G:\workplace\westlake\yungu_blend_project\audit_iter20"
D = os.path.join(ROOT, "data")
C = json.load(open(os.path.join(D, "iter20_checks.json"), encoding="utf-8"))
F = json.load(open(os.path.join(D, "road_folds.json"), encoding="utf-8"))
TA = json.load(open(os.path.join(D, "terrain_audit.json"), encoding="utf-8"))
V = json.load(open(os.path.join(D, "vertical_audit.json"), encoding="utf-8"))
items = [
    {"id": "Z01", "priority": "P1", "visible": True, "confidence": "高", "object": "01 Water 水面（M02 −174,−234 与 M08 −231,−151）1 m 水格锯齿 X06",
     "pos": {"blend": [-231.0, -151.0]},
     "what": "M02 盒内水 129.2 m²、水边周长 107.2 m、行/列边阶跃 108+268（≈3.5 次/m）；M08 盒内 212.7 m²、周长 100.8 m、阶跃 218+82；眼平可见方格锯齿水边（m08_water_eyelevel.png）",
     "ref": "附图7 驳岸平滑岸线；esri z19；照片 18_水环",
     "fix": "重建水面多边形：取目标水域=地形 <−3.05 区 ∪ 现水格外沿；把 03 道路/铺装掩膜外扩 0.5 m 后相减；边界按 2–4 m 一段直线简化（或沿路缘/岸线走 6–12 个折点）后重新三角化，z 恒 −3.20；可与既有 01 Water 水面并面（避免重叠面）。兼容性：石板底 M02 −1.59 / M08 −2.75 均高于 −3.20，角柱 0.4 m 落在水边外侧，路 −0.76..−2.25 高于水面 → 不冲突；水边不再需要 0.5 m 缓冲的方格退让，只需 0.05–0.1 m 贴合路缘/石板边。",
     "evidence": ["overlays/plan_m02_watercells.png", "overlays/plan_m08_watercells.png", "overlays/m08_water_eyelevel.png", "overlays/m02_water_eyelevel.png"]},
    {"id": "Z02", "priority": "P2", "visible": False, "confidence": "中", "object": "03 铺装 / 其余阶跃簇（疑似台阶/看台边，非平坦路面皱褶）",
     "pos": {"blend": [-206.0, -158.0]},
     "what": "0.25 m z-top |Δz|>0.09 共 20,903 格 / 1,306.4 m²（与上一轮 20,896 基本一致）；非 Y03 的簇：0.5 m 剖面 max |Δz|：(−438,−90) 0.436（y 向，−1.65→0.31 的坡/阶）、(−438,−88) x 向 0.317 边缘跌、 (506,−258) 0.903、 (478,−290) 0.504、(−206,−158) 0.57；全部呈“连续等距台阶/看台边”形态",
     "ref": "附图4/照片（台阶、看台、护岸）",
     "fix": "按附图4/照片确认四处为设计台阶后接受；若其中任一处不是台阶（如 (−206,−158)），把该处按路面顺坡处理",
     "evidence": ["data/iter20_checks.json cluster_profiles", "data/road_folds.json steps"]},
    {"id": "Z03", "priority": "info", "visible": False, "confidence": "高", "object": "桥头 2 m 引道带（24 桥 × 2 端，0.25 m 步距）",
     "pos": {"blend": [-301.0, -88.0]},
     "what": "仅 b14 A（max |Δz| 0.183/0.25 m，均坡 31%）与 b11 A（0.16，36.6%）超 0.1 —— 即 iter6 step03/step02 的台阶（设计）；其余 ≤0.037（b15 B 0.037、b24 端 ≤0.02、其余 <0.025）",
     "ref": "iter6 step02/03 台阶", "fix": "—", "evidence": ["data/iter20_checks.json approach_bands"]},
    {"id": "Z04", "priority": "info", "visible": False, "confidence": "高", "object": "沿河步道/亲水平台 连通与断面",
     "pos": {"blend": [-2.6, -411.5]},
     "what": "Library promenade 3 块（2036.4/1258.1/321.8 m²）、Science terraces 2 块（1733.2/1150.5）、South 4 块（322.5 + 3×2.2 m² 小三角）；无 <2 m² 孤立块（South 的 3 个 2.2 m² 为池边角料）；纵断面无“中间凸两边凹”新发现（iter14 走查结论保持）",
     "ref": "附图7/照片", "fix": "—", "evidence": ["data/iter20_checks.json components_*"]},
    {"id": "Z05", "priority": "P2", "visible": False, "confidence": "中", "object": "建筑近景（照片 vs 模型，05/06/07 组）",
     "pos": {"blend": [-156.8, -283.4]},
     "what": "大件已到位：C17 学生食堂挑檐/柱列/格栅/台阶（iter6-7）、H5 退台（iter7）、G2/G1/F16/F17 玻璃带+雨棚（iter7）；其余差异为体块模型的立面风格化（窗带/百叶/门厅细部），非大件缺失",
     "ref": "westlake_ref/yungu/05_行政楼、07_学生食堂、08_体育中心、09_学生活动中心、10_本科生书院、17_校园主入口",
     "fix": "建议不再追（收益低）；若要，仅补南入口/行政楼门厅雨棚", "evidence": ["audit_iter6/overlays/render_c17_canteen.png", "audit_iter7/overlays/after_c17.png", "audit_iter7/overlays/after_h5.png"]},
    {"id": "Z06", "priority": "info", "visible": False, "confidence": "高", "object": "桥 15 西端 / 桥 24 东引道 / 其余 23 桥（iter18 后复核）",
     "pos": {"blend": [-129.4, 273.9]},
     "what": "b15 西端：桥面带地形 zmax −1.64（桥面 −1.65，+0.01）、>−1.70 顶点 10 个 → 仍 ≤0.01 m；b24 东引道 asphalt 0.5 m 分箱 0.386→0.08 基本单调（206 处 +6 mm）；无其它桥地形高于桥面；桥台埋深为设计；24 桥仅 b24 A cov 0.68（斜交口径）",
     "ref": "iter18/19 复核", "fix": "—", "evidence": ["audit_iter19/overlays/b15_west_after.png", "audit_iter19/overlays/b24_east_after.png"]},
]
out = {"meta": {"blend": "fix_iter18/final_all_fixes_iter18.blend", "sha256": "8F176BB8C120838DD557EA435FC1C3114D3689982003EDE527C03902DD41F13D",
                "snapshot": "635450CFBE28712EFD8B0CB236B5767450703AE9DC45A470D1560F905009D4BA", "snapshot_unchanged": True, "date": "2026-12-19"},
       "items": items,
       "checks": {"approach_bands": C["approach_bands"][:12], "cluster_profiles": {k: {"max_dz_0p5": v["max_dz_0p5"]} for k, v in C["cluster_profiles"].items()},
                  "water_jag": C["water_jag"], "folds_objects": F["objects"], "folds_top_steps": F["steps"][:10],
                  "terrain_levels": TA["summary"], "bridges_out_of_tol": [[b["bridge"], e["end"], round(e["step_m"], 3), round(e["end_face_road_cov"], 2)] for b in V for e in b["ends"] if abs(e["step_m"]) > 0.06 or e["end_face_road_cov"] < 0.9]},
       "closing": {"closed_total_approx": 45, "accepted": 15, "pending": 0,
                   "residual": ["Z01 / X06 1 m 水格锯齿（P1，用户可见，可修）", "Z02 疑似台阶簇（P2 待确认）", "RES 1 个共线三角（bmesh 面积 0）"]}}
json.dump(out, open(os.path.join(ROOT, "iter20.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

L = []
L.append("# 云谷校区模型 · 第二十轮审计（残项归零）")
L.append("")
L.append("**基线（只读）**：`fix_iter18/final_all_fixes_iter18.blend` `8F176BB8…F13D`（当前最佳）；快照 `635450CF…D4BA` 未变。")
L.append("")
L.append("## 一页表（Z 项）")
L.append("")
L.append("| ID | 级别 | 可见 | 对象 / 位置 | 现状与偏差 | 依据 | 修法 | 置信 |")
L.append("|---|---|---|---|---|---|---|---|")
for it in items:
    L.append("| %s | %s | %s | %s @ (%.1f,%.1f) | %s | %s | %s | %s |" % (it["id"], it["priority"], "是" if it["visible"] else "否", it["object"].replace("|", "\\|"), it["pos"]["blend"][0], it["pos"]["blend"][1],
             it["what"].replace("|", "\\|"), it["ref"].replace("|", "\\|"), it["fix"].replace("|", "\\|"), it["confidence"]))
L.append("")
L.append("## 1. Z01 水格锯齿（可修，方案）")
L.append("")
L.append("- 量化：M02 盒内水 129.2 m² / 周长 107.2 m / 边阶跃 376 次；M08 盒内 212.7 m² / 畴长 100.8 m / 300 次 → ≈3–3.5 次/m，眼平明显（`overlays/m08_water_eyelevel.png`）。平面 `overlays/plan_m02_watercells.png`、`plan_m08_watercells.png`（1 m 网格线显示方格水边）。")
L.append("- 方案：① 取目标水域多边形（地形 <−3.05 区 ∪ 现水格外沿）；② 将 03 道路/铺装掩膜外扩 0.5 m 后相减（保留现有 0.5 m 退让）；③ 边界用 2–4 m 段折线简化（或沿岸线/路缘取 6–12 折点）；④ 重新三角化 z=−3.20，并与既有 01 Water 水面并面（删除原 1 m 水格，避免重叠面）。")
L.append("- 兼容性：石板底 M02 −1.59 / M08 −2.75 高于 −3.20；40 cm 角柱在水边外侧落地；路面 −0.76..−2.25 高于水面 → 不冲突；可与 01 Water bank 材质条带同层收边。")
L.append("")
L.append("## 2. Z02–Z06 要点")
L.append("")
L.append("- Z02：0.25 m 纵剖面扫描 20,903 格 / 1,306 m² |Δz|>0.09（同上一轮）；非 Y03 簇 5 处 0.5 m max |Δz|：(−438,−90) 0.436、(−438,−88)x 0.317、(506,−258) 0.903、(478,−290) 0.504、(−206,−158) 0.57 → 形态均为等距台阶/看台边，按设计接受（(−206,−158) 待照片确认）。")
L.append("- Z03：桥头 2 m × 24×2 端：仅 b14 A（0.183/0.25 m，31%＝设计台阶）与 b11 A（0.16，36.6%＝8 级台阶）；其余 ≤0.037。")
L.append("- Z04：Library promenade 3 块、Science 2 块、South 4 块（无 <2 m² 孤立块）；纵断面无新“中间凸两边凹”。")
L.append("- Z05：建筑大件（C17 挑檐/柱列、H5 退台、G2/G1/F16/F17 玻璃带+雨棚）已到位；其余为体块风格化 -> 建议不再追。")
L.append("- Z06：b15 西端 ≤0.01 m；b24 东引道单调；其余 23 桥无地形>桥面；桥台埋深设计。")
L.append("")
L.append("## 3. 文件")
L.append("")
L.append("- `overlays/plan_m02_watercells.png`、`plan_m08_watercells.png`、`m08_water_eyelevel.png`、`m02_water_eyelevel.png`、`overview_iter20.png`")
L.append("- `data/iter20_checks.json`、`road_folds.json`、`paving_ztop_iter18.npy`、`terrain_audit.json`、`vertical_audit.json`、`metrics_*.json`")
L.append("- `scripts/03_road_folds.py`、`04_iter20_checks.py`、`05_water_plan.py`")
open(os.path.join(ROOT, "iter20_report.md"), "w", encoding="utf-8").write("\n".join(L))
print("wrote iter20.json / iter20_report.md")

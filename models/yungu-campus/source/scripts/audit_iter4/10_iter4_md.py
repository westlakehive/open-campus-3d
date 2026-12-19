# -*- coding: utf-8 -*-
import json, os
ROOT = r"G:\workplace\westlake\yungu_blend_project\audit_iter4"
d = json.load(open(os.path.join(ROOT, "iter4.json"), encoding="utf-8"))
ORI = json.load(open(os.path.join(ROOT, "data", "deck_orientation.json"), encoding="utf-8"))
L = []


def esc(s):
    return str(s).replace("|", "\\|")


def f(x, n=2):
    return "—" if x is None else ("%." + str(n) + "f") % x


L.append("# 云谷校区模型 · 第四轮对位审计（含竖向）")
L.append("")
L.append("**基线（只读）**：`fix\\final_all_fixes.blend` = `step19_cleanup.blend`，SHA256 `635450CF…D4BA`（已核）　**日期**：2026-12-19")
L.append("**路径**：`audit_iter4\\iter4_report.md` / `iter4.json` / `overlays\\`（图索引见 `overlays\\index.md`）")
L.append("")
L.append("**方法**：沿用 0.25 m/px 栅格 + 38 锚点仿射 + OSM/卫星；**新增竖向**：桥面顶 = 桥对象 walk 材质（asphalt/paving/slate/stone/chalk/red）水平面 z-top（法线正负均计），在距端面 0.4 m 内、中央 70% 宽取中位；道路顶 = 5 个 `02 道路与广场` 对象水平面 z-top；端面覆盖 = 端面宽 90% 采样点在端外 0.5 m 内是否有路；桥台 zmin = 端部 2.5 m 带内任意三角最低点；桥面朝向 = 桥面材质水平面的最小外接盒。")
L.append("")
L.append("---")
L.append("")
L.append("## 一页结论")
L.append("")
L.append("### 1) 用户截图“浮空桥” = `04 Bridges | 24`（工学院/篮球场河湾、桥 05 西侧的短桥）")
L.append("")
L.append("- **定位**：截图左桥 = 桥 24（37.5 m × 11 m 的东西向短桥），右桥 = 桥 05（N-S，引道与路口相接），背景 = `10 E4 | Engineering`。Blender 同角度渲染 `overlays\\render_b24_attemptB.png` 与用户截图构图一致（见 `compare_user_vs_render.jpg`、`user_shot_annotated.jpg`）。")
L.append("- **根因 A（朝向，主因）**：step06 把桥 24 绕中心 (185.2,−241.0) 旋转了 **+18.2°**，依据是首轮 F06 的“角差 18.2°”。**首轮 F06 是误测**：原模型桥面 asphalt 最小外接盒为 **0.0°（东西向）**，斜的是两端桥台（设计交角 122° 的斜交端面）；首轮把“斜端对角线 106.8°”当成了桥轴。旋转后桥面盒变为 **18.0°**、长轴方位 **72.0°**（路轴 88.6° → 差 **16.6°**），端角伸出路带约 3 m（`overlays\\key_iter4_b24.jpg`，对比 `audit\\overlays\\bridge_24_z18.jpg` 原版）。")
L.append("- **根因 B（竖向）**：桥面端顶 **z=0.657**，而西引道 **0.483**、东引道 **0.29** → 台阶 **+0.17 m / +0.37 m**；白色石缘顶 z≈**0.88**（比桥面高 0.22 m、比东路面高 0.59 m）绕端一圈 → 视觉上就是“一块抬起的板子”。")
L.append("- **不是缺支承**：两端 2.5 m 带内桥体最低 z = **−5.70**（入地），全桥 zmin −5.70；桥-建筑 0、桥-桥 0、端到路 0.25 m（平面），所以是“错转 + 错台”，不是桥台悬空。")
L.append("- **修正方案**（可执行）：① `04 Bridges | 24` 绕 (185.2,−241.0) **反向旋转 −18.2°**（恢复长轴东西向、端面斜交，桥面盒回 0°）；② 引道抬/顺坡到 0.657：西端 x≈150→166 现为 0.03→0.46，末 4–6 m 续抬 +0.17；东端 x=204 处 0.657，8–10 m 内降回 0.08（≈6% 坡，或桥端顺坡 −0.37）；③ 端部石缘降平/改坡（不要 0.2 m 高白边围端）；④ 同时把桥面顶面法线翻正（见 N07）。")
L.append("")
L.append("### 2) 竖向审计（24 座桥）")
L.append("")
L.append("- **台阶 > 0.3 m：3 座** —— 桥 11 西端 **+1.15 m**（桥面 0.14 vs 西岸路 −1.01）、桥 14 南端 **+0.55 m**（桥面 0.10 vs 南岸路 −0.45）、桥 24 东端 **+0.37 m**（另西端 +0.17）。")
L.append("- **0.1–0.3 m：1 座** —— 桥 03 两端 +0.17 m。其余 20 座 ≤0.06 m。")
L.append("- **端面覆盖率 <0.5**：04 东 0.26、12 西 0.37、13 南 0.42、15 两端 0.47；0.5–0.85：02、06、07 等（多为展宽桥头/弯桥 vs 较窄引道）。")
L.append("- **支承**：24 座桥端部带 zmin 全部 ≤ −0.74（全部入地接地），无缺失桥台/桥墩；中跨有墩者 zmin ≤ −0.1，纯一跨者中跨只到桥底（正常）。")
L.append("")
L.append("### 3) 上轮遗留")
L.append("")
L.append("| ID | 事项 | 现状 | 建议 |")
L.append("|---|---|---|---|")
for x in d["leftovers"]:
    L.append("| %s | %s | %s：%s | %s |" % (x["id"], esc(x["item"]), esc(x["status"]), esc(x["metric"]), esc(x["verdict"])))
L.append("")
L.append("### 4) 下一轮候选（按严重度）")
L.append("")
L.append("| ID | 级别 | 对象 | 问题 | 依据 | 动作 |")
L.append("|---|---|---|---|---|---|")
for c in d["candidates"]:
    L.append("| %s | %s | %s | %s | %s | %s |" % (c["id"], c["sev"], esc(c["object"]), esc(c["issue"]), esc(c["basis"]), esc(c["action"])))
L.append("")
L.append("---")
L.append("")
L.append("## 1. 截图桥定位细节（证据）")
L.append("")
L.append("| 证据 | 内容 |")
L.append("|---|---|")
L.append("| 用户截图 | `user_screenshot_floating_bridge.png`（1259×668）；左侧短桥近端在路口、远端在草坡；右侧桥带引道。`user_shot_annotated.jpg` 已标注 24/05 |")
L.append("| 同角度渲染 | `render_b24_attemptB.png`（cam 170,−265,12 → 178,−215,1）；`compare_user_vs_render.jpg` 左右并排；`render_engbend_from_south.png` 更远视角 |")
L.append("| 朝向（现） | 桥面 asphalt 最小外接盒 **18.0°**（34.4×9.0 m），长轴方位 72.0°；全 footprint 盒 18.0°（35.9×11.3）；OSM 桥轴 88.6° |")
L.append("| 朝向（原版） | 桥面 asphalt 盒 **0.0°**（33.8×8.0 m），footprint 盒 0.0°（35.8×11.0）；即原版即东西向、斜端面 |")
L.append("| 平面 | `key_iter4_b24.jpg`：红色桥面框 18° 斜跨；黄色路带/OSM 绿线水平穿中；红框四角越出 11 m 路带 |")
L.append("| 竖向 | 桥面 0.657；路剖面 y=−241：x150 −0.03 → x166 0.463 → x172 0.52（西端 0.483） → x204 0.29 → x206 0.167 → x210 0.08（东端） |")
L.append("| 石缘 | stone 面 0.21–0.88 m（顶 0.88）；端面白边比桥面高 0.22 m |")
L.append("| 桥台 | 两端带 zmin −5.70（接地）；桥-建筑 0；桥-桥 0 |")
L.append("")
L.append("**修正步骤（交给 fixer）**：")
L.append("")
L.append("1. `04 Bridges | 24`：绕 (185.2, −241.0) 旋转 −18.2°（x东y北上为顺时针，即撤销 step06）；验收：桥面 asphalt 盒 0.0°±0.5°、长轴方位 90°/270°±1°、footprint bbox y 回到 −246.7..−235.7（11.0 m 宽），x 167.2..203.0。")
L.append("2. 竖向：把 `03 Streets and paths` 两端引道在桥头 4–10 m 内抬到 0.657：西 x150–166.5 斜坡（0.03→0.657，约 6%），东 x204–212 斜坡（0.657→0.08，约 6–7%）；或桥端顺坡降低 0.17/0.37（会改变设计 6.451 拱顶，不推荐）。验收：端面覆盖 1.0、step ≤0.05 m。")
L.append("3. 桥端石缘：把端部 1.5 m 的石缘顶从 0.88 降到 0.66 并与路面齐平（或改斜坡），消除“白边围板”效果。")
L.append("4. 法线：翻正桥面顶面法线（05/13–24 等 13 座桥中心最高面 nz=−1，见 N07）。")
L.append("")
L.append("## 2. 全部 24 座桥竖向表")
L.append("")
L.append("| 桥 | 端A：中心 / deck / road / step / gap / cov | 端B：中心 / deck / road / step / gap / cov | 端部 zmin | 中跨 zmin | 桥面盒° / 路轴差° |")
L.append("|---|---|---|---|---|---|")
for r in d["vertical_rows"]:
    a, b = r["endA"], r["endB"]
    o = ORI.get(str(r["bridge"])) or {}
    os_ = ("%s / %s" % (o.get("deck_box_deg", "—"), o.get("angle_diff_to_route_deg", "—"))) if o else "—"
    L.append("| %02d | (%.1f,%.1f) %.2f/%.2f/**%s**/%.2f/%.2f | (%.1f,%.1f) %.2f/%.2f/**%s**/%.2f/%.2f | %.2f | %s | %s |" % (
        r["bridge"], a["centre"][0], a["centre"][1], a["deck_z"] or 0, a["road_z"] if a["road_z"] is not None else -99, f(a["step_m"]), a["road_gap_m"] if a["road_gap_m"] is not None else -1, a["end_face_road_cov"],
        b["centre"][0], b["centre"][1], b["deck_z"] or 0, b["road_z"] if b["road_z"] is not None else -99, f(b["step_m"]), b["road_gap_m"] if b["road_gap_m"] is not None else -1, b["end_face_road_cov"],
        min(a["abut_zmin"], b["abut_zmin"]), f(r["mid_zmin"]), os_))
L.append("")
L.append("说明：`deck` = 桥面端顶（walk 材质 z-top）；`road` = 端外 0.25–5 m 内最近道路 z-top；`step` = deck − road；`gap` = 端外最近路距端面投影（0.25 m 为 1 格）；`cov` = 端面宽 90% 采样点 0.5 m 内是否有路；`端部 zmin` 取两端 2.5 m 带最低点（全部为负 → 入地）；中跨 zmin 为跨中 ±1.5 m 带最低点（负值表示有水下墩/梁底）。")
L.append("")
L.append("## 3. 文件与图")
L.append("")
L.append("- `overlays\\user_shot_annotated.jpg` / `compare_user_vs_render.jpg` —— 截图桥标注与渲染对照")
L.append("- `overlays\\render_b24_attemptB.png` / `render_engbend_from_south.png` / `render_b11_from_west.png` / `render_b14_from_north.png` —— 3D 复核")
L.append("- `overlays\\key_iter4_b24.jpg`、`key_iter4_b11_west.jpg`、`key_iter4_b14.jpg`、`key_iter4_b13_north.jpg`、`key_iter4_b04.jpg` —— 平面 after 叠加")
L.append("- `data\\vertical_audit.json`、`deck_orientation.json`、`detail_checks.json`、`metrics_*.json`、`road_ztop.npy`、`terrain_ztop.npy`")
L.append("- `scripts\\00_copy_and_patch.py`、`01_export_blend.py`、`03_metrics.py`、`04_bridge_crops.py`、`05_vertical_probe.py`、`06_vertical_audit.py`、`06_key_crops.py`、`07_roads.py`、`07b_roads_followup.py`、`07_detail_checks.py`、`08_deck_orientation.py`、`09_iter4_json.py`、`10_iter4_md.py`")
L.append("- 未做：竖向未对每座桥对照附图 6 纵断面（只看模型内部一致与影像）；屋顶细部/入口台阶未逐栋审；照片/视频未逐帧。")
open(os.path.join(ROOT, "iter4_report.md"), "w", encoding="utf-8").write("\n".join(L))
print("wrote iter4_report.md", len(L), "lines")

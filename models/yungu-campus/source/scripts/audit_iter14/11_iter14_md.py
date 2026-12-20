# -*- coding: utf-8 -*-
import json, os
ROOT = r"G:\workplace\westlake\yungu_blend_project\audit_iter14"
d = json.load(open(os.path.join(ROOT, "iter14.json"), encoding="utf-8"))
L = []


def esc(s):
    return str(s).replace("|", "\\|")


L.append("# 云谷校区模型 · 第十四轮审计（用户截图桥头缺口 + 走查）")
L.append("")
L.append("**基线（只读）**：`fix_iter12/final_all_fixes_iter12.blend` `04CC870B…23B1`（当前最佳）；快照 `635450CF…D4BA`、`fix_iter10` `A2EAC587…` 均未变。")
L.append("**输入**：① 用户对 N10 拍板 → **用户决定保留·观察**（F16 南墙断头路 98.5 m² 先留着，不再列待拍板）。② `user_screenshot_iter14_library_bridge.png`（1187×837）：“还有你这个错位了”。")
L.append("")
L.append("## 截图定位")
L.append("")
L.append("- 画面：`13 Library`（三本叠书，x −129.5..−23.5, y 145.5..228.5）+ `14 Pen Tower`（左=东，x −33.9,y 206.7）+ 大台阶（03 Library | north seats and island promenade）+ 水面。")
L.append("- **前景桥 = `04 Bridges | 15`**：中心 (−119.6, 276.2)，东西向（端 A −131.12,275.62 / 端 B −107.88,276.63），长 23.1 m，桥面 −1.65；**右侧远处桥 = `04 Bridges | 12`**（−150.1,232.25）；右侧红道 = `03 Streets and paths` red。")
L.append("- 机位：图书馆北侧看南偏东（塔在左/东）；同视角渲染 cam (−135,340,24)→(−98,252,0) lens30 = `overlays/render_iter14_try2.png`，并排见 `overlays/compare_user_vs_render_iter14.jpg`。")
L.append("- **截图里的锯齿缺口 = 桥 15 东端（左端）岸坡地形锯齿**（X01）：地形顶点在 −3.21（水底）与 −1.71（平台顶）交错，齿间露出 −3.20 水面；黄色描边是 02 Terrain 选中轮廓。**桥 15 本体无错位**（step −0.004、cov 1.0、桥台 −3.33 接地）。")
L.append("")
L.append("## 一页表（X 项）")
L.append("")
L.append("| ID | 级别 | 对象 | 位置 (blend) | 现状/偏差 | 根因 | 修法 | 置信 |")
L.append("|---|---|---|---|---|---|---|---|")
for x in d["items"]:
    p = x["position"]["blend"]
    L.append("| %s | %s | %s | (%.1f,%.1f) | %s | %s | %s | %s |" % (x["id"], x["priority"], esc(x["object"]), p[0], p[1], esc(x["what"]), esc(x["cause"]), esc(x["fix"]), x["confidence"]))
L.append("")
L.append("## 1. X01 详（截图缺口）")
L.append("")
x = d["items"][0]
L.append("- 位置：blend (−108.0, 277.0) / lon %.5f, lat %.5f。" % (x["position"]["lon_lat"][0], x["position"]["lon_lat"][1]))
L.append("- 数据：" + x["data"] + "。")
L.append("- 参照：" + x["reference"] + "。")
L.append("- 判断：**是错位/形态错**（非真实形态）——护岸应为连续斜面/挡墙（附图7、护岸断面 01–07），航拍岸线平顺；模型岸坡顶点交错成锯齿。")
L.append("- 根因：" + x["cause"] + "。")
L.append("- 修法：" + x["fix"] + "。")
L.append("- 证据：" + "、".join(x["evidence"]) + "。")
L.append("")
L.append("## 2. 走查（“自己走一遍”）")
L.append("")
w = d["walk"]
L.append("- **方法**：取 `03 Streets and paths`（red）、`03 Library | north seats and island promenade`（paving/red）、`03 Science | waterside terraces`（paving/red/stone）三角面心，按 3 m 网格抽样 → 最近邻串段（步长 >12 m 断开）→ 33 段；每段 22 m 取一个眼平机位（路面上 1.6 m，前视 12 m，lens 26）。**共 307 帧**，EEVEE 384×256，`overlays/walk/w_000..306.png` + 11 张拼图 `walk_sheet_00..10.jpg`。机位/朝向记录 `data/walk_cams.json`（每帧：seg、坐标、z、目标点）。")
L.append("- **① 通到水里的路**：over-water 铺装面 94 面 **12.8 m²**，全部为 M02/M08 楔形石板与小碎角（设计）；z<−3.05 的铺装 41 面 8.5 m²（梯台最下级）；红道/promenade 窄端触水检出 **0** 处 → 未见明显“路伸进水面/在水里断掉”。低到 −3.20 的铺装为 `03 Science | waterside terraces` 阶梯（设计）。")
L.append("- **② 24 桥复扫**：全部桥端 step ≤0.06（b24 0.013）、端面 cov 全 1.0（b24 A 0.68 斜交口径）；桥 15、桥 12 见 X03；桥 22 净空 2.11/2.37（iter13 实测）；24 桥朝向 min-box 已 0°（上轮）；桥-桥 0、桥-建筑 0。")
L.append("- **③ 沿河步道纵断面**：33 段 z 范围记录于 `walk_cams.json`；未见非设计“中间凸、两边凹”——起伏均来自 03 Science 梯台（多级台阶，z −3.12..−0.85）与桥 08 南端引道（seg10 #104 (−195.1,−227.7) z 0.06 再回落 −0.78/−1.0，设计）。若需更细可 2–3 m 步距剖面（本轮 22 m）。")
L.append("- **④** 截图缺口 → X01；**⑤** 其余未见新增错位项（X06 水格锯齿为旧接受项）。")
L.append("")
L.append("## 3. 下一轮候选")
L.append("")
L.append("1. **X01/X02（P1）**：岸坡重排（图书馆岛北/西岸线），最优一次做；用同一截图视角验收。")
L.append("2. **X06（P2）**：1 m 水格锯齿平滑。")
L.append("3. N10 已由用户决定保留·观察（非待拍板）。其他旧低优先项不变。")
L.append("")
L.append("## 4. 图 / 文件")
L.append("")
L.append("- `overlays/compare_user_vs_render_iter14.jpg`（截图 vs 同视角渲染）、`render_iter14_try2.png`、`notch_b15_closeup.png`")
L.append("- `overlays/plan_b15_b12.png`（平面：绿=地形、蓝=水、白=桥 15、蓝灰=桥 12、黄=地形 −3.2..−2.2 低带=锯齿带）、`shot_notch.png`（截图局部 2×）")
L.append("- `overlays/walk/`（307 帧++`walk_sheet_00..10.jpg`）；`walk_index.md`（逐帧/拼图索引，含相机/朝向）")
L.append("- `data/`：scan_water.json、walk_cams.json、walk_waypoints.npy、terrain_ztop_iter14.npy、blend_meshes.npz、blend_meta.json、metrics_*.json")
L.append("- `scripts/`：00_copy_and_patch.py、01_b15_inspect.py、02_shot_crops.py、03_zone_objects.py、04_teeth.py、05_scan_water_walk.py、06_walk_cams.py、07_render_walk.py、08_walk_sheets.py、09_summary_checks.py、10_iter14_json.py、11_iter14_md.py")
open(os.path.join(ROOT, "iter14_report.md"), "w", encoding="utf-8").write("\n".join(L))
print("wrote iter14_report.md", len(L), "lines")

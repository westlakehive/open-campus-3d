# -*- coding: utf-8 -*-
import json, os
ROOT = r"G:\workplace\westlake\yungu_blend_project\audit_iter6"
d = json.load(open(os.path.join(ROOT, "iter6.json"), encoding="utf-8"))
L = []


def esc(s):
    return str(s).replace("|", "\\|")


L.append("# 云谷校区模型 · 第六轮审计（航拍/素材视角的下一批可修清单）")
L.append("")
L.append("**基线（只读）**：`fix_iter4\\final_all_fixes_iter4.blend`，SHA256 `B0F113C6…BE2B`（与 iter5 复审同版）。")
L.append("**参照**：esri z18/z19 + OSM；`westlake_ref\\docs\\engineering`（附图5 竖向设计图、附图4 平面布置图、附图7 河道驳岸、护岸断面 01–07）；`yungu/` 照片（重点 07 学生食堂、08 体育中心、09 学生活动中心、10 本科生书院、05 行政楼）；`yungu_levels.csv`（134 个标高点，设计标高 → blend z = 标高 − 5.70）。")
L.append("**方法**：0.25 m 栅格 terrain 顶 z、water mask、桥下净空（桥面投影内、距端 >5 m 的道路像素 vs 桥底下表面）、OSM 岸线点到 blend 水边距离、38 锚点场 anom、逐栋材质/面数统计与照片对照。")
L.append("")
L.append("## 一页清单（按严重度）")
L.append("")
L.append("| ID | 级别 | 组 | 对象 / 位置 | 现状 vs 参照 | 偏差 | 置信 | 修法 / 动作 |")
L.append("|---|---|---|---|---|---|---|---|")
for it in d["items"]:
    p = it["position"]
    L.append("| %s | %s | %s | %s @ (%.1f, %.1f) / %.4fE, %.4fN | %s | %s | %s | %s — %s |" % (
        it["id"], it["priority"], esc(it["group"]), esc(it["object"]), p["blend"][0], p["blend"][1], p["lon_lat"][0], p["lon_lat"][1],
        esc(it["current"]), esc(it["delta_m"]), it["confidence"], esc(it["fix"]), esc(it["action"])))
L.append("")
L.append("## 1. 竖向 / 地形（对标高表）")
L.append("")
L.append("- `yungu_levels.csv` 134 点中 %d 点可采样：**mean|Δ| %.3f m，max %.2f m，|Δ|>0.2 m %d 点，>0.5 m %d 点**。" % (
    d["summary"]["levels"]["levels_n"], d["summary"]["levels"]["mean_abs"], d["summary"]["levels"]["max_abs"],
    d["summary"]["levels"]["gt_0p2"], d["summary"]["levels"]["gt_0p5"]))
L.append("- **ground 93 点 mean 0.004 / max 0.063；hall 4 点 0.000；path 2 点 0.04；terrace 2 点 0.19** → 主要平台/校园地坪与标高表吻合。")
L.append("- **bank 7 点 mean 1.03 / max 2.03；water 4 点 mean 1.10 / max 2.20；review 4 点 mean 0.78；approach 6 点 mean 0.61 / max 2.77** → 偏差集中在岸线/河坡与 1 个桥头（见 M 表）。")
L.append("- 这些 bank/water 标高点**全部不在 blend 水面内**（模型为陆地，terrain 比设计岸/水高 0.9–2.2 m）→ 属“模型岸线比设计窄/偏”一类，与上轮记录‘部分标记距现有河道约 7.6 m’一致；需按附图7 与影像拍板。")
L.append("- `01 Water` 的 water 材质 z 恒 **−3.20**（=设计 2.50 − 5.70），bank −5.70..−1.87 → 与设计常水位一致。")
L.append("- **岸线地形**：水边 23,145 格中 46.8% 的 terrain 顶 > −3.0、4.2% > −2.0（p95 −2.33）→ 岸坡多在 −3.0..−2.3，属岸边收坡（正常）。")
L.append("- **陡坎/断裂**：|Δz|>0.9 m/格（>74°）共 3,765 格；最大簇在桥 24（196.4,−241.4，159 格）、桥 05（209.6,−210.2，85；202.5,−213.7，64）等桥台/岸坡收边；另有 455.1,60.0（72）、517.9,31.6（72）、−112.6,432.1（62）、237.9,260.0（40）需逐点目视——**列 M 项、置信低-中**。")
L.append("")
L.append("## 2. 桥 / 路 / 水（复核项）")
L.append("")
L.append("- **桥下净空**（桥面投影内、距端 >5 m 的道路像素，p05/median）：b01 2.61/2.71、b02 2.80/2.86、b03 3.16/3.47、b09 2.04/3.52、b20 2.26/2.77、b22 1.83/2.09 m。除 **b22 的 1.83 m** 需复核是否有真穿行外，其余 ≥2.0 m 与上一轮记录一致（无压红道）。")
L.append("- 桥头板侧搭 1.5–4.9 m²/桥、桥-路重叠 +0.6–4.1 m²（桥头板边）为 4 mm 级不显；b24 A 0.68 为斜交端口径（非缺口）——**本轮不再列为问题**。")
L.append("- **OSM 岸线**：blend 水边到 OSM 水边 median 1.06 m、p90 2.19、p99 6.52；>5 m 占 1.7%，最差只在西北河湾一格（−390..−360, 270..300，29 点）→ 低优先。")
L.append("- **剩余路∩水/楼**：OSM 水 1062.9 m² 大簇为改前既有（南池 326、(−191.6,181) 205、桥13 东 121、(−468,−109) 96、(−231,353) 90、(−148.6,246) 80 等）；路∩楼大簇为改前既有（张贴墙薄带）。")
L.append("- **死端/断头**：除 N10 F16 断头（98.5 m²）外，N10 分析：stub 在 x≈−300 至 y=192.7；东侧路 x −285..−283 到 y≈200；北侧路 x −300..−297 从 y≈212 起；OSM 该处无路。方案 A 删 98.5 m²（10 min）/ B 东侧绕 33.5 m×3 m ≈100 m²（1 h）。")
L.append("")
L.append("## 3. 建筑（照片/视频能看出的错或缺）")
L.append("")
L.append("- **学生食堂 C17**（27 Dining halls，−156.8,−283.4）：照片（`yungu/07_学生食堂/01_学生食堂.jpg`）是大挑檐平屋顶 + 细柱柱廊 + 橙色竖向格栅 + 外台阶；模型为三层玻璃条带盒（1500 面，无挑檐/柱廊/外梯，`render_c17_canteen.png`）→ 形态不符（对应楼栋需核对）。")
L.append("- **学生活动中心 H5**（292.2,276.0）：照片（`yungu/09_学生活动中心/01_活动中心.jpg`）右侧有大退台/阶梯平台；模型 1912 面玻璃-钢盒体无大型退台。")
L.append("- **重建 4 栋**（G2/G1/F16/F17）：棱柱体（14–32 面，仅 roof/steel/stone）无开窗带/入口雨棚 —— 近景明显简化。")
L.append("- 体育中心 J1（30 Stadium）：5496 面（glass/stone/steel/roof/silver/slate，z 31.5）；`yungu/08_体育中心/01_体育馆.jpg` 远处可见拱形立面+阶梯半穹顶（该照片主体为会堂/塔视角，对应关系未确认）→ 未下结论。")
L.append("- 未做：237 张照片/62 视频未逐张翻完（本轮抽看 08/07/09 等 3 张）；入口门厅/台阶/雨棚未逐栋量测。")
L.append("")
L.append("## 4. 对象级平面（38 锚点场 anom>5 m 的岛）")
L.append("")
L.append("| 对象 | 岛 | 中心 | 面积 m² | anom m | 偏移 m | IoU | 备注 |")
L.append("|---|---|---|---|---|---|---|---|")
for a in d["plan_anom"]:
    L.append("| %s | %d | (%.1f,%.1f) | %.0f | %.2f | %.2f | %s | %s |" % (esc(a["object"]), a["island"], a["center"][0], a["center"][1], a["area"],
             a["anom_m"], a["offset_m"], a["iou"] if a["iou"] is not None else "—", esc(a["best"] or "")))
L.append("")
L.append("> 28 East annex（OSM 过时）、13 Library（0.919 缩放）、14 Pen Tower（OSM 无塔）、10 E4 北翼（OSM 缺翼）、G2（场外推，OSM 已对齐 0 m）为已知/非错；**真候选**：27 Dining#2、20 NE H1、23 NW F2、26 West court#8、21 North#7、10 E1、11 Academic Loop。")
L.append("")
L.append("## 5. 文件 / 图")
L.append("")
L.append("- `overlays\\terrain_levels_map.jpg`（z18 校园 + 134 标高点色圈：红 |Δ|>0.5 / 橙>0.2）、`terrain_levels_bank_crop.jpg`")
L.append("- `overlays\\render_c17_canteen.png`（C17 模型渲染，对照 `yungu/07_学生食堂/01_学生食堂.jpg`）、`render_j1_stadium.png`")
L.append("- `data\\terrain_audit.json`、`more_checks.json`、`refine_checks.json`、`iter6.json`、`road_ztop_iter6.npy`、`terrain_ztop_terrain.npy`")
L.append("- `scripts\\01_terrain_audit.py`、`02_more_checks.py`、`03_refine.py`、`04_overlays.py`、`05_iter6_json.py`、`06_iter6_md.py`")
open(os.path.join(ROOT, "iter6_report.md"), "w", encoding="utf-8").write("\n".join(L))
print("wrote iter6_report.md", len(L), "lines")

# -*- coding: utf-8 -*-
"""Render misalignment_report.md from misalignment.json."""
import json, os
AUDIT = r"G:\workplace\westlake\yungu_blend_project\audit"
doc = json.load(open(os.path.join(AUDIT, "misalignment.json"), encoding="utf-8"))
G = doc["global_fit"]
F = doc["findings"]
BR = doc["bridges_all"]
BLD = doc["buildings_all"]

L = []


def esc(s):
    return str(s).replace("|", "\\|")


def off_text(f):
    if f["category"] == "路/广场" and "m²" in f["direction"]:
        return "%.1f m² 重叠" % f["offset_m"]
    if f["id"] == "G01":
        return "RMS %.2f m" % f["offset_m"]
    if f["id"] == "G03":
        return "各向 1–5 m"
    return "%.1f m，%s" % (f["offset_m"], f["direction"])


L.append("# 云谷校区三维模型 · 对位审计报告")
L.append("")
L.append("**对象**：`云谷校区_工学院与篮球场河湾双桥.blend`（只读，未保存）　**日期**：2026-12-18　**单位**：米")
L.append("")
L.append("**坐标**：Blender x 向东（游戏 X）、y 向北（= −游戏 Z）、z 向上。经纬度由 38 锚点仿射反算。")
L.append("")
L.append("**资料**：Esri z18/z19 卫星（`westlake_ref\\gis`）、OSM `osm_campus_features.json`（107 栋建筑、310 条路、8 个水体多边形）、")
L.append("`yungu_alignment.csv`（38 锚点）、`yungu_assets.md`（上一轮配准记录）、`docs\\engineering\\附图4/5/6/7`（仅作背景，未逐图栅格化）。")
L.append("")
L.append("---")
L.append("")
L.append("## 一页总览（按严重度）")
L.append("")
L.append("| ID | 严重度 | 类别 | Blender 对象 | 中心 (x, y) | 偏移 / 方向 | 置信度 | 摘要 |")
L.append("|---|---|---|---|---|---|---|---|")
for f in F:
    c = f["center"]["blend"]
    L.append("| %s | %s | %s | %s | (%.1f, %.1f) | %s | %s | %s |" % (
        f["id"], f["severity"], f["category"], esc(f["object"]), c[0], c[1],
        esc(off_text(f)), f["confidence"], esc(f["summary"])))
L.append("")
L.append("> 判读顺序：先看 G 组（全局底图残差，是“参照系”问题）→ 再看 F01–F13（对象级错位，建议修）→ F14–F18 与 R 组为低优先/说明。")
L.append("")
L.append("---")
L.append("")
L.append("## 1. 坐标配准与全局误差（先读这一节）")
L.append("")
L.append("38 个建筑锚点（`yungu_alignment.csv`：OSM 楼心 ↔ 游戏坐标）最小二乘拟合：")
L.append("")
L.append("```")
L.append("blend_x = %.6f * dlon_m + (%.6f) * dlat_m + %.3f" % (G["bx_dlon"], G["bx_dlat"], G["bx_c"]))
L.append("blend_y = %.6f * dlon_m + %.6f * dlat_m + (%.3f)" % (G["by_dlon"], G["by_dlat"], G["by_c"]))
L.append("dlon_m = (lon - 120.03182) * 96150 ; dlat_m = -(lat - 30.33612) * 110860")
L.append("```")
L.append("")
L.append("- 东向比例 **0.929**、北向比例 **0.924**（相对经纬度米制）→ 整份模型比 OSM 地面尺度小约 **7.5%**。")
L.append("- 锚点残差 RMS **%.2f m**、均值 2.49 m、最大 **%.2f m**（%s）。" % (G["rms_m"], G["max_m"], G["max_building"]))
L.append("- 残差不是纯随机：存在 ±9 m 的**非均匀残差场**（东区体育馆 +9.5 m、西北 G3 −7.5 m、C16 +5.5 m、F1 +5.6 m），")
L.append("  因此本报告给每个对象同时列出 `field`（该处锚点残差场的 IDW 估计）与 `anom`（扣除场后的异常）。")
L.append("- **判定规则**：anom ≲ 2 m → 视为全局配准偏差；anom 5 m 以上且有卫星/OSM 双方证据 → 对象级错位。")
L.append("- 已记录的局部缩放（不是本轮新错）：图书中心 + 塔 **0.919**（塔轴锚定）；入口两楼 **0.93**（间距 183.12 vs OSM ~199 m）。")
L.append("")
L.append("---")
L.append("")
L.append("## 2. 逐条详情")
L.append("")
for f in F:
    c = f["center"]
    L.append("### %s · %s（%s，置信度 %s）" % (f["id"], f["object"], f["severity"], f["confidence"]))
    L.append("")
    L.append("- **类别**：%s　**组**：%s" % (f["category"], "对象级" if f["group"] == "object" else "全局/参照系"))
    L.append("- **中心**：blend (%.1f, %.1f)　=　%.6f°E, %.6f°N" % (c["blend"][0], c["blend"][1], c["lon"], c["lat"]))
    L.append("- **偏移**：%s" % off_text(f))
    L.append("- **摘要**：%s" % f["summary"])
    L.append("- **证据**：")
    for e in f["evidence"]:
        L.append("  - %s" % e)
    L.append("- **建议修正**：%s" % f["fix"])
    if f.get("overlays"):
        L.append("- **叠加图**：%s" % "、".join("`overlays/%s`" % o for o in f["overlays"]))
    L.append("")
L.append("---")
L.append("")
L.append("## 3. 24 座桥逐座对照（数据表）")
L.append("")
L.append("列说明：`OSM覆盖` = 对应 OSM bridge=yes 路线采样点落入 blend 桥面的比例；`横向偏移` = 桥面相对 OSM 桥轴（负/正两侧的最近边距离，m）；")
L.append("`OSM水面` = 桥面面积落在 OSM 水体多边形内的比例；`端A/B距路` = 桥面南北（或两端）极点距最近 blend 路面/铺装的最近像素距离；`角差` = 桥轴与 OSM 桥轴方位角差。")
L.append("")
L.append("| 桥 | 中心 (x,y) | 长 m | 方位° | OSM覆盖 | 横向区间 m | OSM水面 | 端A距路 | 端B距路 | 角差° | 备注 |")
L.append("|---|---|---|---|---|---|---|---|---|---|---|")
finding_bridge = {}
for f in F:
    import re
    m = re.search(r"04 Bridges \| (\d+)", f["object"])
    if m:
        finding_bridge[int(m.group(1))] = f["id"] + "/" + f["severity"]
for b in BR:
    lat = b.get("route_lateral") or {}
    lat_s = "—" if not lat else "%.2f..%.2f" % (lat.get("lo_median", 0), lat.get("hi_median", 0))
    note = finding_bridge.get(b["id"], "OK")
    L.append("| %02d | (%.1f, %.1f) | %.1f | %.1f | %s | %s | %.2f | %s | %s | %s | %s |" % (
        b["id"], b["center"][0], b["center"][1], b["axis_len_m"], b["bearing"],
        "—" if b["osm_route_inside_frac"] is None else "%.2f" % b["osm_route_inside_frac"],
        lat_s, b["osm_water_frac"], b["endA_road_dist_m"], b["endB_road_dist_m"],
        "—" if b["angle_diff_deg"] is None else "%.1f" % b["angle_diff_deg"], note))
L.append("")
L.append("说明：`05`、`24` 是上一版最后改的两座桥 —— 05 实测与 OSM/影像吻合（覆盖 1.00、角差 0.8°、横向 −6..+5 m 居中）→ 不改；")
L.append("24 中心吻合但桥轴转 18.2°，列为 F06。`01/02/03` 与影像吻合，OSM 有 1–3.5 m 底图差 → 不改（G06）。")
L.append("24 座桥的端点距路均为 0（桥面与引道在栅格上接触），**没有发现桥头悬空**；上表“端A/B距路”仅对 04/15/17 等长度不足的桥有意义。")
L.append("")
L.append("注：`23` 的角差 86.5° 是 OSM 两条平行单行线（1246212998/1246213000）拼接产生的假角度，18/23 均按双幅合并建模，不据此判角差；")
L.append("`09/20` 的 OSM 覆盖 <1 是桥面对象不含引道（桥轴点距桥面 ≤1.75 m），不列为错位。")
L.append("")
L.append("---")
L.append("")
L.append("## 4. 建筑对照（重点子楼）")
L.append("")
L.append("全量 107 个子楼的 `offset / IoU / field / anom` 见 `misalignment.json` 的 `buildings_all`。下表列出中心偏移 ≥ 3 m 或 并集 IoU < 0.6 的子楼（已剔除 F/G 组重复项后保留作量化底账）：")
L.append("")
L.append("| 对象 | 子楼 | 面积 m² | 中心 (x,y) | OSM 并集 IoU | 偏移 m (方向) | field (dx,dy) | anom m | 面积比 |")
L.append("|---|---|---|---|---|---|---|---|---|")
rows = [r for r in BLD if r["offset_m"] is not None and (r["offset_m"] >= 3.0 or (r["union_iou"] is not None and r["union_iou"] < 0.6))]
rows.sort(key=lambda r: -(r["anom_m"] or 0))
for r in rows:
    L.append("| %s | #%d | %.0f | (%.1f, %.1f) | %s | %.1f (%s) | (%.1f, %.1f) | %s | %s |" % (
        esc(r["object"]), r["island"], r["area_m2"], r["center"][0], r["center"][1],
        "—" if r["union_iou"] is None else "%.2f" % r["union_iou"], r["offset_m"], esc(r["offset_dir"] or ""),
        r["field_dx"], r["field_dy"], "—" if r["anom_m"] is None else "%.1f" % r["anom_m"],
        "—" if r["area_ratio"] is None else "%.2f" % r["area_ratio"]))
L.append("")
L.append("**已核对为“不是错位”的大偏移**：`30 Stadium`（+8.9 m 东，field +9.5 → anom 0.6）、`12 Academic Hall`（3.2 m 西，anom 0.3）、")
L.append("`13 Library`（12.3 m 东北，已记录 0.919 缩放）、`28 East annex`（OSM 过时，卫星与 blend 吻合）、`14 Pen Tower`（OSM 无塔轮廓，卫星一致）。")
L.append("")
L.append("**没有桥体/建筑穿插**：24 座桥与 blend 建筑面重叠均为 0（`blend_bldg_overlap_m2=0`）。")
L.append("")
L.append("---")
L.append("")
L.append("## 5. 路 / 广场")
L.append("")
L.append("- `03 Streets and paths` 总面积 331,229 m²；与 **blend 自身水面** 重叠仅 **33.7 m²**（0.01%）→ 当前版本没有“道路伸入模型水面”。")
L.append("- 与 **OSM 水体多边形** 重叠 1,415.2 m²（0.43%），成簇在：桥 14 引道 (-420.3,-113.8) 273 m²、桥 13 引道 (377.9,90.8) 141 m²、")
L.append("  桥 12 引道 (-148.6,246.0) 80 m²、桥 20 北端 (-231.0,353.4) 90 m²、桥 18 东端 (-468.4,-108.9) 96 m²、南入口池区 (-1.6,-408.7) 326 m²。")
L.append("- 与 OSM highway 对照：校内 12,484 采样点 84.7% ≤10 m（中位 0.75 m）；远点集中在西南生活区步道（OSM 有、blend 缺）及校区外，属**覆盖缺口**而非位移。")
L.append("- 旧版记录的“X≈257 直路、Z≈103/292 伸水铺装”在现版已不存在（blend 水面重叠 33.7 m² 可证）。")
L.append("- `03 Library | north seats and island promenade` 与 OSM 水重叠 70 m²（310.1,60.5 与 -65.5,260.8 两小簇）→ 亲水挑台边界差，忽略。")
L.append("")
L.append("---")
L.append("")
L.append("## 6. 方法、置信度与局限")
L.append("")
L.append("1. **只读**：Blender `--background --factory-startup` 打开后仅导出，不保存；`data/blend_meshes.npz` 为全部 71 个 mesh 的三角面（含材质索引）。")
L.append("2. **栅格**：0.25 m/px 校区栅格（x −490..530, y −470..530）；桥/楼面积、IoU、重叠、端点距路均在此栅格统计，面积误差约 ±0.1 m²。")
L.append("3. **OSM 使用**：`building` 107 栋、`water` 仅取 `natural=water`（8 个多边形；`waterway=stream/canal` 是线要素不参与填充）、`road` 310 条按 2 m 采样。")
L.append("4. **OSM 局限**：① 学术环等多环建筑的 OSM 多边形未含洞，建筑-铺装重叠统计不用于判定“穿楼”；② 东南附属楼群 OSM 未更新；")
L.append("   ③ 塔无 OSM 轮廓；④ OSM 与 Esri 影像间本身有 1–2 m 级局部差。凡两者冲突处以影像为准并降置信度。")
L.append("5. **置信度**：高 = OSM 与影像同向且量化差异 > 5 m；中 = 两者同向但 3–5 m 或其中一个证据较弱；低 = 仅单源或 3 m 级。")
L.append("6. **未做**：未读 `附图6` 各桥纵断面的高程；未把 237 张照片/62 个视频逐帧再核（仅在上一轮记录基础上引用）；未检查竖向（z）错位；未改任何几何。")
L.append("")
L.append("---")
L.append("")
L.append("## 7. 文件清单")
L.append("")
L.append("- `audit\\misalignment_report.md`（本文）　`audit\\misalignment.json`（机器可读，含全部 findings + bridges_all + buildings_all + roads）")
L.append("- `audit\\overlays\\`：全域/局部叠加图，`index.md` 有每张图的范围与读法")
L.append("- `audit\\scripts\\`：01 导出 → 02/02b/02c 叠加 → 03 桥 → 05 楼 → 06 关键放大 → 07/07b 路 → 08/09 报告")
L.append("- `audit\\data\\`：`blend_meta.json`、`blend_meshes.npz`、`affine_fit.json`、`metrics_*.json`、各 log")
L.append("")

open(os.path.join(AUDIT, "misalignment_report.md"), "w", encoding="utf-8").write("\n".join(L))
print("wrote report", len(L), "lines")

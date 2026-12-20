# -*- coding: utf-8 -*-
import json, os
ROOT = r"G:\workplace\westlake\yungu_blend_project\audit_iter7"
d = json.load(open(os.path.join(ROOT, "iter7.json"), encoding="utf-8"))
L = []


def esc(s):
    return str(s).replace("|", "\\|")


L.append("# 云谷校区模型 · 第七轮复审（iter6 修复链）")
L.append("")
L.append("**最终（只读）**：`fix_iter6\\final_all_fixes_iter6.blend` = `step07_M14_h5.blend`，SHA256 `29B23E5B…00AA`（与自报一致）；**基线** `fix_iter4/final` = `B0F113C6…BE2B`、**快照** baseline = `635450CF…D4BA` → 均未变。71 对象 / 29 材质 / 10 集合 / 0 图片，材质名与集合成员与原始一致；**G 组几何全等**。")
L.append("**方法**：同前 0.25 m 栅格（terrain 顶 z、water mask、road z-top、桥下净空、锚点场 anom、OSM/照片）；新增：逐版指纹（几何/法线/材质哈希）、新水盘与新地形统计、新水/路/楼/桥重叠、被移动建筑的路/水/楼重叠、零面积面检查。")
L.append("")
L.append("## 一页结论")
L.append("")
L.append("**M01–M17：已解决 9（M02、M03、M06、M07、M08、M11；M13/M14/M15 为轻量）；未改/接受 5（M01、M04、M05 依据影像保留，M09 复核确认，M10 判度量伪差）；部分 1（M12 4/5，且 H1 新压路）；未动 2（M16、M17）。**")
L.append("**新回归 2 条（P1）**：R01 新水面片盖住/悬空 M08 沥青路（路 −1.87 vs 水 −3.20，水∩路 101 m²）与 M02 红步道（路 −0.94 vs −3.20，36.7 m²）；R02 H1 平移后新压铺装 ~74 m²（bbox 85.7→159.9）。")
L.append("")
L.append("| ID | 状态 | 对象 | 前 → 后 | 备注 |")
L.append("|---|---|---|---|---|")
for it in d["ship_items"]:
    b = "—" if it["before"] is None else ("%+.2f" % it["before"] if isinstance(it["before"], (int, float)) else str(it["before"]))
    a = "—" if it["after"] is None else ("%+.2f" % it["after"] if isinstance(it["after"], (int, float)) else str(it["after"]))
    L.append("| %s | **%s** | %s | %s → %s | %s |" % (it["id"], it["status"], esc(it["object"]), esc(b), esc(a), esc(it["note"])))
L.append("")
L.append("## 1. M01–M08：标高表复算")
L.append("")
s6, s7 = d["terrain_summary"]["iter6"], d["terrain_summary"]["iter7"]
L.append("- 123 点：**mean|Δ| %.3f→%.3f m；|Δ|>0.2 m %d→%d；>0.5 m %d→%d；max %.2f→%.2f m**。" % (
    s6["mean_abs"], s7["mean_abs"], s6["gt_0p2"], s7["gt_0p2"], s6["gt_0p5"], s7["gt_0p5"], s6["max_abs"], s7["max_abs"]))
L.append("- 分角色：ground mean %.3f→%.3f；bank %.3f→%.3f；water %.3f→%.3f；review %.3f→%.3f；approach %.3f→%.3f；path %.3f；terrace %.3f。" % (
    s6["by_role"]["ground"]["mean_abs"], s7["by_role"]["ground"]["mean_abs"], s6["by_role"]["bank"]["mean_abs"], s7["by_role"]["bank"]["mean_abs"],
    s6["by_role"]["water"]["mean_abs"], s7["by_role"]["water"]["mean_abs"], s6["by_role"]["review"]["mean_abs"], s7["by_role"]["review"]["mean_abs"],
    s6["by_role"]["approach"]["mean_abs"], s7["by_role"]["approach"]["mean_abs"], s7["by_role"]["path"]["mean_abs"], s7["by_role"]["terrace"]["mean_abs"]))
L.append("- 剩余 >0.5 m：id61 approach −2.77（M01）、id17 bank +1.71（M04）、id87 review −1.26（M05）、id18 water +0.96（与 M04 同处）、id88 review −0.89、id122 bank −0.89（原已存在）。")
L.append("- 改动合理性：5 处 12 m 半径内 terrain 最低 −3.05..−3.21（**无小 < −3.21 的尖坑**；全局 terrain min −3.21），最高 0.0..0.25（渐变正常）；水盘 5 片共新增水面 **%.1f m²**，无建筑/桥重叠。**问题在路**：见 §3 R01。" % d["water"]["new_m2"])
L.append("- 陡坎：3765→3843 格（+78 来自下挖边缘）。")
L.append("")
L.append("## 2. M11–M15 复核")
L.append("")
c22 = d["clearance_b22"][0]
L.append("- **M11 桥 22**：p05 1.83→**%.2f**、min→**%.2f**、median %.2f→%.2f（16 采样）→ ≥2.0，已解决。" % (c22["clear_p05"], c22["clear_min"], 2.09, c22["clear_median"]))
L.append("- **M12 四栋平移**：")
for m in d["moved_buildings"]:
    if m["tag"] in ("H1", "F2", "West#8", "Dining#2", "H5", "F17", "G2", "C17"):
        r6, r7 = m["r6"], m["r7"]
        if r6 is None: continue
        L.append("  - %s：IoU %.3f→%.3f，中心偏移 %.2f→%.2f m，anom %.2f→%.2f，面积 %.0f→%.0f，路重叠 %.1f m² / 水 %.1f / 邻楼 %.1f" % (
            m["tag"], r6["iou"], r7["iou"], r6["off"], r7["off"], r6["anom"], r7["anom"], r6["area"], r7["area"],
            m["road_overlap_m2"], m["water_overlap_m2"], m["other_bldg_overlap_m2"]))
L.append("- **M13 C17**：+3.5 m 挑檐（z10.0–10.4）+8 柱 +12 copper 格栅 +3 级石台阶 +3 玻璃带；面 1500→1640、面积 2013.8→2119.7、IoU 0.888→0.844（挑檐出 OSM 轮廓所致），路/水/邻楼重叠均 0；渲染 `overlays/after_c17.png` 对照 `yungu/07_学生食堂/01_学生食堂.jpg`（挑檐/柱列/格栅/台阶方向一致，仍比照片简化）。")
L.append("- **M14 H5**：东侧 3 级退台 z2.4/1.2/0.4（x315.25..326.25, y256..296）；面积 2436→4031；road 16.6（= 改前，非新增）/水 0/邻楼 0；渲染 `after_h5.png`。")
L.append("- **M15**：4 栋各 +3 玻璃带（132 面）+4 雨棚；21N tris 10472→10750、27D 10822→11172；G2 area 2405→2424、IoU 0.99；F17 3255→3275、IoU 0.994；road 5.6（G2 原有）。渲染 `after_g2_g1.png`。")
L.append("- 零面积三角：全部变更对象 0（27 Dining、21 North、20 NE、23 NW、26 West court、Terrain、Water）；法线哈希变化仅 04 Bridges|05（上一轮遗留，非本轮）。")
L.append("")
L.append("## 3. 新回归")
L.append("")
for r in d["regressions"]:
    L.append("- **%s [%s] %s**：%s。证据：%s。修法：%s" % (r["id"], r["sev"], esc(r["object"]), esc(r["what"]), esc(r["evidence"]), esc(r["fix"])))
L.append("")
L.append("## 4. 链式 / 完整性 / 快照")
L.append("")
L.append("- 各步改动：" + "；".join("%s: %s" % (s["to"], "、".join(c["object"] for c in s["changed"]) or "（无）") for s in d["chain_steps"]) + "。")
L.append("- 全版 71 对象 / 29 材质 / 10 集合；材质名、集合成员、图片列表与原版一致；无 UV/色彩属性新增。")
L.append("- 快照 baseline 635450CF…、fix_iter4 B0F113C6… 未变。")
L.append("")
L.append("## 5. 下一轮候选")
L.append("")
L.append("1. **R01（P1）**：M08 沥青路/M02 红步道悬于新水面 → 水盘避开路或补支撑；M06/M07 水盘被地形掩埋（原地形 −2.2、水 −3.2）→ 要么下挖到 −3.2 要么删水盘。")
L.append("2. **R02（P1）**：H1 南/西缘压铺装 74 m² → 切边或裁铺装。")
L.append("3. **M12 余项**：Dining#2 仍 0.52、21 North#7 0.524 未动 → 重建/重定位。")
L.append("4. **M16/M17**：N10 F16 断头（98.5 m²）待拍板（A 删/ B 绕）；N11 图书中心 0.919、N12 E4 斜翼、R01 2.9、NF03 5.94 低优先。")
L.append("5. **照片进一步**：C17 挑檐深度/位置、H5 廊道与大台阶、J1 立面（未确认）→ 如需可继续按照片细化。")
L.append("")
L.append("## 6. 图 / 文件")
L.append("")
L.append("- `overlays\\terrain_levels_map_after.jpg`（修后 134 标高点：红 6 / 橙 7）、`m02_after.jpg`、`m08_after.jpg`、`m03_after.jpg`")
L.append("- `overlays\\after_c17.png`（对照 iter6 `render_c17_canteen.png` 与照片 `07_学生食堂/01`）、`after_h5.png`、`after_g2_g1.png`")
L.append("- `data\\terrain_audit.json`、`more_checks.json`、`refine_checks.json`、`iter7_checks.json`、`fingerprints.json`、`chain_diff.json`、`metrics_*.json`、`road_ztop_iter6.npy`、`terrain_ztop_terrain.npy`")
L.append("- `scripts\\00_copy_and_patch.py`、`01_fingerprints.py`、`02_chain_diff.py`、`03_metrics.py`、`05_buildings.py`、`06_vertical_audit.py`、`07_roads.py`、`07b_roads_followup.py`、`01_terrain_audit.py`、`02_more_checks.py`、`03_refine.py`、`03_iter7_checks.py`、`03b_details.py`、`04_overlays.py`、`05_iter7_json.py`、`06_iter7_md.py`")
open(os.path.join(ROOT, "iter7_report.md"), "w", encoding="utf-8").write("\n".join(L))
print("wrote iter7_report.md", len(L), "lines")

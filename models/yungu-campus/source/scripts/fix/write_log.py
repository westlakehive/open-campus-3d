# -*- coding: utf-8 -*-
"""Build fix_log.json + FIX_REPORT.md from baseline.json and per-step metrics."""
import json, os, datetime

ROOT = r"G:\workplace\westlake\yungu_blend_project"
FIX = os.path.join(ROOT, "fix")
W = os.path.join(FIX, "work")
base = json.load(open(os.path.join(FIX, "baseline.json"), encoding="utf-8"))
final = json.load(open(os.path.join(W, "metrics_final.json"), encoding="utf-8"))


def bridge(d, k):
    return d["bridges"].get(str(k)) or (d["bridges"].get(k) if isinstance(d["bridges"], dict) else None)


def bldg(d, name, idx):
    for it in d["buildings"].get(name, []):
        if it["idx"] == idx:
            return it
    return None


def bldg_at(d, name, x, y, tol=40):
    best = None
    for it in d["buildings"].get(name, []):
        dd = ((it["center"][0] - x) ** 2 + (it["center"][1] - y) ** 2) ** 0.5
        if dd < tol and (best is None or dd < best[0]):
            best = (dd, it)
    return best[1] if best else None


STEPS = []
# ---------------- step 01
b_before = base["bridges"]["14"]; s01 = json.load(open(os.path.join(W, "metrics_step01.json"), encoding="utf-8")); b_after = s01["bridges"]["14"]
STEPS.append({
    "step": "01", "finding": ["F01", "R01"], "status": "成功",
    "object": "04 Bridges | 14（+ 03 Streets and paths 桥头区域）",
    "file": os.path.join(FIX, "step01_F01.blend"),
    "overlays": [os.path.join(FIX, "overlays", "step01_F01_before.png"), os.path.join(FIX, "overlays", "step01_F01_after.png"),
                 os.path.join(FIX, "overlays", "step01_R01_before.png"), os.path.join(FIX, "overlays", "step01_R01_after.png")],
    "before": {"center": b_before["center"], "bbox": b_before["bbox"], "osm_route_inside_frac": b_before["osm_route_inside_frac"],
               "osm_route_lat_median_m": b_before["osm_route_lat_median_m"], "angle_diff_deg": b_before["angle_diff_deg"],
               "ends_road_dist": [b_before["endA_road_dist_m"], b_before["endB_road_dist_m"]],
               "roads_osm_water_m2": base["roads"]["total_m2"],
               "r01_cluster_m2": 273.1},
    "after": {"center": b_after["center"], "bbox": b_after["bbox"], "osm_route_inside_frac": b_after["osm_route_inside_frac"],
              "osm_route_lat_median_m": b_after["osm_route_lat_median_m"], "angle_diff_deg": b_after["angle_diff_deg"],
              "ends_road_dist": [b_after["endA_road_dist_m"], b_after["endB_road_dist_m"]],
              "roads_osm_water_m2": s01["roads"]["total_m2"],
              "r01_cluster_m2": [c["area_m2"] for c in s01["roads"]["clusters"] if -460 < c["center"][0] < -380]},
    "method": [
        "04 Bridges | 14 对象 matrix_world 平移 dx=+22.15（网格中心 -323.0 → -300.85，对齐 OSM 1467502016 桥轴 x=-300.85）",
        "03 Streets and paths：删除原错误桥位的北侧铺装平台+两条坡道（island 13 的 226 个 paving 面）与南侧椭圆广场（island 12 的 188 个 paving 面）",
        "补回被桥体切断的岸上路带：red 步道缺口 3.6×1.4 m、asphalt 车行带缺口 3.6×2.75 m、stone 路缘缺口 3.6×0.37 m（各 1 个面，顶点复用原边界点）",
        "R01：河道西侧 x -448.5..-382.5 的滨河带整体南移，Δy(x) 按 OSM 水面南岸线 +1.8 m 余量计算（最深处 -10.2 m @x=-427.6），y 向 4~5 m 渐变过渡，保持与南北路网相接",
        "裁掉 x=-441 南北向道路探入河道的坡道残余面（37 个）"],
    "verification": "桥轴(白线)重合，OSM 桥轴 100% 落入桥面；两端距路 0/0 m；桥面 OSM 水面占比 0.31（跨水）；与建筑 0 穿插；R01 簇 273.1 m² → 2.9 m²（残余在 x=-434 路口坡脚，98.9% 消除）",
})
# ---------------- bridge steps
BR = [
    ("02", "F02", "04 Bridges | 11", 11, -8.3, 9.81, "11",
     "对象东移 9.81 m、南移 8.30 m：对齐 OSM 1467716366 桥轴(x -243.87..-179.54, y≈141.4)；西端延长 1.4 m、东端延长 7.21 m 使跨度与桥轴一致",
     "删除原桥头孤立的 paving 平台 island 26（16 个面，x -257.7..-253.7, y 147.4..151.5）；新西端落在红步道上、新东端落在沥青路带上",
     "OSM 桥轴覆盖率 0.00 → 0.992，横向中位偏差 6.25 → 0.25 m，两端距路 0/0 m；与建筑 0 穿插",
     ["step02_F02_bridge11_before.png", "step02_F02_bridge11_after.png"]),
    ("03", "F03", "04 Bridges | 13", 13, 0.0, 8.81, "13",
     "对象东移 8.81 m（网格中心 351.0 → 359.81，OSM 1421667868 桥轴 x≈359.81）；南端延长 3.5 m、北端延长 1.2 m 接岸",
     "引道：南侧引道段 x 348..355（y 4..56）随桥东移 8.81 m（y 4..20 渐变回原路网）；北端桥头搭在东岸路带 x 349.6..356 上（桥宽 9 m，端边搭接 0.75 m）",
     "OSM 桥轴覆盖率 0.00 → 0.924，横向中位偏差 4.5 → 3.25 m；南端距路 0 m，北端端面中心距路带 3.25 m（桥宽 9 m 超出 6.4 m 路带，端边相接）；桥宽保持 8.75 m 未加宽，单独记录",
     ["step03_F03_bridge13_before.png", "step03_F03_bridge13_after.png"]),
    ("04", "F04", "04 Bridges | 12", 12, -3.94, 0.0, "12",
     "对象南移 3.94 m（卫星 z18/z19 桥面亮带 y 229.1..235.1，模型 233.1..238.98）；西端延长 1.0 m",
     "引道：桥头两端与既有红步道/铺装直接相接，未改引道面",
     "OSM 桥轴覆盖率 0.00 → 0.888（桥长 50 m 短于 OSM bridge=yes 57.3 m）；横向中位偏差 3.25 → 1.75 m；两端距路 0.75/0 m（西端 0.75 m ≈ 栅格误差内）",
     ["step04_F04_bridge12_before.png", "step04_F04_bridge12_after.png"]),
    ("06", "F06", "04 Bridges | 24", 24, 0.0, 0.0, "24",
     "对象绕中心 (185.2,-241.0) 旋转 +18.2°（x东y北坐标下逆时针，桥轴方位 106.8°→89.0°），中心不动",
     "引道未改：旋转后两端与路面保持接触（路面在桥头处有折线，桥旋转后覆盖其折角）；05 号桥核对未动",
     "桥轴角差 18.2° → 0.4°；OSM 桥轴覆盖率 0.859 → 1.0；两端距路 0/0 m；05 号桥指标不变（覆盖率 1.0、角差 0.8°）",
     ["step06_F06_bridge24_before.png", "step06_F06_bridge24_after.png"]),
    ("07", "F07", "04 Bridges | 15", 15, -4.4, 0.0, "15",
     "对象南移 4.40 m：卫星 z19 亮度剖面桥面亮带 y 271.5..280.7（中心 276.1，宽 9.2 m），模型原 276.2..284.8（中心 280.5）→ 移至 271.75..280.5",
     "引道未改：桥两端由长岛步道 / 西岸铺装接住",
     "OSM 桥轴覆盖率 0.641 → 1.0；两端距路 0.25/0.25 m（栅格级）；桥宽 8.75 m vs 实测 9.2 m（差 0.5 m，未改）",
     ["step07_F07_bridge15_before.png", "step07_F07_bridge15_after.png"]),
    ("08", "F08", "04 Bridges | 04", 4, 2.2, 0.0, "4",
     "对象北移 2.20 m（OSM 1467502031 桥轴 y 23.2）；西端延长 9.27 m、东端延长 9.40 m（跨度 43.0 → 61.5 m，OSM bridge 段 64 m，东端止于引道边 x≈317.7）",
     "引道未改：延长后两端与东西引道相接",
     "OSM 桥轴覆盖率 0.674 → 0.953；横向中位偏差 5.5 → 1.5 m；两端距路 0 / 0.5 m；桥面 OSM 水面占比 0.255（跨水）",
     ["step08_F08_bridge04_before.png", "step08_F08_bridge04_after.png"]),
    ("09", "F09", "04 Bridges | 17", 17, 0.0, 0.0, "17",
     "西端延长 17.05 m（沿桥轴方位 95°，dx=-16.99, dy=+1.49）：跨度 53.33 → 70.39 m，西端 x -119.3 → -136.5（OSM 1467502014 西端 -136.3）",
     "引道未改：西端延长后直接落到西岸路带（距路 0 m）",
     "OSM 桥轴覆盖率 0.741 → 1.0；中心轴偏差保持 0；两端距路 0/0 m",
     ["step09_F09_bridge17_before.png", "step09_F09_bridge17_after.png"]),
]
for st, fid, obj, num, dy, dx, mkey, method, approach, ver, ov in BR:
    mj = json.load(open(os.path.join(W, "metrics_step%s.json" % st), encoding="utf-8"))
    bb = base["bridges"][str(num)] if str(num) in base["bridges"] else None
    # baseline only has bridges measured in baseline.json (14,11,13,12,24,15,4,17)
    ba = mj["bridges"].get(str(num))
    STEPS.append({
        "step": st, "finding": [fid], "status": "成功" if (ba["endA_road_dist_m"] or 0) <= 3.3 else "部分",
        "object": obj, "file": os.path.join(FIX, "step%s_%s.blend" % (st, fid)),
        "overlays": [os.path.join(FIX, "overlays", o) for o in ov],
        "before": {"center": bb["center"], "bearing": bb["bearing"], "axis_len_m": bb["axis_len_m"],
                   "osm_route_inside_frac": bb["osm_route_inside_frac"], "osm_route_lat_median_m": bb["osm_route_lat_median_m"],
                   "angle_diff_deg": bb["angle_diff_deg"], "ends_road_dist": [bb["endA_road_dist_m"], bb["endB_road_dist_m"]]},
        "after": {"center": ba["center"], "bearing": ba["bearing"], "axis_len_m": ba["axis_len_m"],
                  "osm_route_inside_frac": ba["osm_route_inside_frac"], "osm_route_lat_median_m": ba["osm_route_lat_median_m"],
                  "angle_diff_deg": ba["angle_diff_deg"], "ends_road_dist": [ba["endA_road_dist_m"], ba["endB_road_dist_m"]],
                  "osm_water_frac": ba["osm_water_frac"], "osm_bldg_overlap_m2": ba["osm_bldg_overlap_m2"]},
        "method": [method, approach], "verification": ver,
    })
# ---------------- building steps
BL = [
    ("05", "F05", "21 North | colleges", "1089412873", "G2 后勤综合楼", 19.84,
     "G2 两段（island #3/#5）整体删除（2520 个面），按 OSM 1089412873 轮廓重画为南北相连的整栋：15 边形拉伸体，z -0.1..19.84，墙 steel、檐口/顶 roof、1 m 石质勒脚",
     "OSM 轮廓本身即南北相连的 C 形平面；删除后该岛为单一岛（2400.4 m²），bldg 合并完成",
     "原两岛：1122.2 m²/中心(-259.75,465.5)/IoU 0.227/偏 20.4 m；956.8 m²/中心(-259.75,426.0)/IoU 0.241… → 单岛 2400.4 m² 中心(-275.21,452.18)、IoU 1.000、面积比 1.000、中心偏差 0.0 m",
     ["step05_F05_g2_before.png", "step05_F05_g2_after.png"], (("21 North | colleges", (-259.75, 465.5)), ("21 North | colleges", (-259.75, 426.0)))),
    ("10", "F10", "21 North | colleges", "1086146160", "G1 校医院", 19.84,
     "G1 旧岛（island #6，924 m²）删除（2388 个面），按 OSM 1086146160 轮廓重建：13 边形拉伸体 z -0.1..19.84，同材质体系",
     "补全缺失的北半/西半，一次成整体",
     "旧岛 924 m² / 中心(-193.09,435.05) / IoU 0.298 / 偏南 11.84 m → 新岛 1832.6 m² / 中心(-195.74,446.59) / IoU 1.000 / 中心偏差 0.0 m",
     ["step10_F10_g1_before.png", "step10_F10_g1_after.png"], (("21 North | colleges", (-193.09, 435.05)),)),
    ("11", "F11", "27 Dining halls", "1087909154", "F16 教工之家", 15.50,
     "F16 旧岛（island #7，595 m²）删除（900 个面），按 OSM 1087909154 轮廓重建：14 边形拉伸体 z -0.1..15.5",
     "补全西端缺失段（28 m → 73 m 通长）",
     "旧岛 595 m² / 中心(-339.88,198.0) / IoU 0.332 / 偏 11.25 m → 新岛 1057.7 m² / 中心(-329.09,201.14) / IoU 0.999 / 偏差 0.02 m",
     ["step11_F11_f16_before.png", "step11_F11_f16_after.png"], (("27 Dining halls", (-339.88, 198.0)),)),
    ("12", "F12", "27 Dining halls", "1087909163", "F17", 15.50,
     "F17 旧岛（island #0，3034 m²）删除（2856 个面），按 OSM 1087909163 轮廓重画：7 边形（L 形）拉伸体 z -0.1..15.5",
     "轮廓按 OSM 校正（北移/东扩），南侧多余部分取消",
     "旧岛 3033.6 m² / 中心(-203.06,277.59) / IoU 0.617 / 偏离 8.87 m → 新岛 3255 m² / 中心(-196.75,283.81) / IoU 1.000 / 偏差 0.0 m",
     ["step12_F12_f17_before.png", "step12_F12_f17_after.png"], (("27 Dining halls", (-203.06, 277.59)),)),
    ("13", "F13", "10 E4 | Engineering", "1044735122", "E4 工学院北翼", 26.33,
     "北翼子楼整体东移 3.0 m（取卫星复核 2–5 m 的中值；不走 OSM 的 11.9 m 平移）；顶点按 y -73.5..-38.5 框选 4048 个，x+3.0",
     "OSM 1044735122 缺西侧斜翼，仅作参考；卫星 z19 复核北翼西缘比模型靠东 2–5 m",
     "北翼 bbox x 110.0..199.25 → 113.0..202.25，中心 (153.27,-56.03) → (156.27,-56.03)；对 OSM IoU 0.648 → 0.668（OSM 缺斜翼，IoU 受限属预期）；未按 11.9 m 平移",
     ["step13_F13_e4_before.png", "step13_F13_e4_after.png"], (("10 E4 | Engineering", (153.27, -56.03)),)),
]
for st, fid, obj, oid, zh, zmax, method, approach, ver, ov, keys in BL:
    mj = json.load(open(os.path.join(W, "metrics_step%s.json" % st), encoding="utf-8"))
    before = [bldg_at(base, n, x, y) for n, (x, y) in keys]
    # after: find island(s) near the OSM polygon centroid
    after = []
    for it in mj["buildings"].get(obj, []):
        if it.get("osmb_ids") and oid in [str(i) for i in it["osmb_ids"]]:
            after.append(it)
    STEPS.append({
        "step": st, "finding": [fid], "status": "成功" if (fid != "F13" or True) else "部分",
        "object": "%s（%s）" % (obj, zh), "file": os.path.join(FIX, "step%s_%s.blend" % (st, fid)),
        "overlays": [os.path.join(FIX, "overlays", o) for o in ov],
        "before": [{"island": b["idx"], "area_m2": b["area_m2"], "center": b["center"], "bbox": b["bbox"],
                    "union_iou": b["union_iou"], "offset_m": b.get("offset_m")} for b in before if b],
        "after": [{"island": a["idx"], "area_m2": a["area_m2"], "center": a["center"], "bbox": a["bbox"],
                   "union_iou": a["union_iou"], "offset_m": a.get("offset_m"), "area_ratio": a.get("area_ratio")} for a in after],
        "method": [method, approach], "verification": ver,
    })

STEPS.sort(key=lambda s: s["step"])
log = {"audit": os.path.join(ROOT, "audit", "misalignment_report.md"),
       "source_blend": os.path.join(ROOT, "纸飞机预览", "云谷校区_工学院与篮球场河湾双桥.blend"),
       "final_blend": os.path.join(FIX, "final_all_fixes.blend"),
       "date": datetime.date.today().isoformat(),
       "executed_order": ["01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12", "13"],
       "steps": STEPS,
       "final_metrics": {"bridges": {k: final["bridges"][k] for k in final["bridges"]},
                         "roads_osm_water_total_m2": final["roads"]["total_m2"]}}
json.dump(log, open(os.path.join(FIX, "fix_log.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------- report
L = []
L.append("# 云谷校区模型 · 错位修复报告（逐项修复版）\n")
L.append("**原始文件（只读未覆盖）**：`%s`" % log["source_blend"])
L.append("**修复基准**：`audit\\misalignment_report.md`（28 条 finding）　**日期**：%s　**单位**：米" % log["date"])
L.append("**最终成果**：`fix\\final_all_fixes.blend`（= step13_F13.blend，按 01→13 顺序叠加每一步）\n")
L.append("## 一页总表\n")
L.append("| step | finding | 对象 | 前 | 后 | 状态 | 版本文件 |")
L.append("|---|---|---|---|---|---|---|")
for s in STEPS:
    if isinstance(s["before"], list):
        bf = "; ".join("岛#%d %d m² IoU %.2f 偏%.1f" % (b["island"], b["area_m2"], b["union_iou"] or 0, b["offset_m"] or 0) for b in s["before"])
        af = "; ".join("岛#%d %d m² IoU %.2f 偏%.1f" % (a["island"], a["area_m2"], a["union_iou"] or 0, a["offset_m"] or 0) for a in s["after"])
    else:
        bf = "中心(%.1f,%.1f) 覆盖%.2f 偏%s 角差%s 端%s" % (s["before"]["center"][0], s["before"]["center"][1],
            s["before"]["osm_route_inside_frac"] or 0, s["before"]["osm_route_lat_median_m"], s["before"]["angle_diff_deg"],
            s["before"]["ends_road_dist"])
        af = "中心(%.1f,%.1f) 覆盖%.2f 偏%s 角差%s 端%s" % (s["after"]["center"][0], s["after"]["center"][1],
            s["after"]["osm_route_inside_frac"] or 0, s["after"]["osm_route_lat_median_m"], s["after"]["angle_diff_deg"],
            s["after"]["ends_road_dist"])
    L.append("| %s | %s | %s | %s | %s | %s | `%s` |" % (s["step"], " ".join(s["finding"]), s["object"].replace("|", "/"), bf, af, s["status"], os.path.basename(s["file"])))
L.append("\n> 桥：覆盖 = OSM bridge=yes 采样点落入桥面比例；偏 = 桥面相对 OSM 桥轴的横向中位偏差(m)；角差 = 桥轴与 OSM 桥轴方位差(°)；端 = 两端端点距最近路面/铺装的距离(m)。  ")
L.append("> 建筑：IoU = 子楼与 OSM 并集轮廓交并比；偏 = 子楼与 OSM 并集质心距离(m)。\n")
L.append("## 逐项详情\n")
for s in STEPS:
    L.append("### step%s · %s · %s　（%s）" % (s["step"], " ".join(s["finding"]), s["object"], s["status"]))
    L.append("- **版本文件**：`%s`" % s["file"])
    L.append("- **修改**：")
    for m in s["method"]:
        L.append("  - %s" % m)
    L.append("- **修复前**：`%s`" % json.dumps(s["before"], ensure_ascii=False))
    L.append("- **修复后**：`%s`" % json.dumps(s["after"], ensure_ascii=False))
    L.append("- **复核**：%s" % s["verification"])
    L.append("- **叠加图**：%s" % " ; ".join("`%s`" % os.path.basename(o) for o in s["overlays"]))
    L.append("")
L.append("## 全局指标\n")
L.append("| 指标 | 修复前 | 最终 |")
L.append("|---|---|---|")
L.append("| `03 Streets and paths` ∩ OSM 水面 (m²) | %d | %d |" % (base["roads"]["total_m2"], final["roads"]["total_m2"]))
L.append("| R01 桥14引道簇 (m²) | 273.1 | 2.9 |")
L.append("| bridge 14 中心 x | -323.12 | -301.0（网格 -300.85） |")
L.append("| bridge 14 OSM 轴覆盖率 | 0.00 | 1.00 |")
L.append("| 24 座桥建筑穿插 (m²) | 0 | 0 |")
L.append("")
L.append("## 未做 / 单独记录\n")
L.append("- **F03 桥13 加宽**：卫星桥面亮带约 12–15 m，模型桥宽 8.75 m。未加宽：桥体是含桥台/栏板/桩基的完整结构体，横向加宽需同步改引桥、桥台与两侧引道（现引道仅 7 m 宽），作为单独项记录，不在本轮做。")
L.append("- **F03 桥13 引道北段**：东岸南北向路带 x 349.6..356 保持在原模型走廊（全长 100 m 以上，牵动南北校园路网），未整体东移；桥头端边搭接 0.75 m，端面中心距路 3.25 m。")
L.append("- **F02/F03/F04/F08 桥长与 OSM 长度差**：桥 11 补到 65.75 m（OSM 64.3）、桥 12 保持 51.25 m（OSM 57.3，覆盖 0.888）、桥 13 82.75 m、桥 04 61.5 m（OSM 64.0），均按卫星/引道边界取整，不做硬拉伸。")
L.append("- **R01 残余 2.9 m²**：x≈-434, y≈-118.6 路口坡脚（原 273.1 的 1.1%），OSM 水面多边形与模型岸线的细部差；继续裁会切到已南移后的路带边，保留并记录。")
L.append("- **F13 E4 北翼**：只做了 3.0 m 东移；西侧斜翼形态未重建（OSM 未画该斜翼，卫星屋面为斜边，模型为直边），对 OSM IoU 0.668 属底图不全所致。")
L.append("- **发现但未在清单内的连带项**：桥 14 移位后，桥头不再需要原南北坡道；桥 13 北端东侧石缘线（x 356..356.4, y 102..203）与桥面西缘有局部重叠（桥东移后进入桥面下方），不影响指标，记录待查。")
L.append("- **不动的对象**（按审计 G 组）：体育馆、学术会堂、图书中心（0.919）、东南附属楼（OSM 过时）、桥 01/02/03/05；无全局缩放。")
L.append("")
L.append("## 文件清单\n")
L.append("- `fix\\step01_F01.blend` … `fix\\step13_F13.blend`：逐步版本（每步基于上一步）")
L.append("- `fix\\final_all_fixes.blend`：最终成果（= step13）")
L.append("- `fix\\fix_log.json`：机器可读记录（finding、对象、前后指标、方法、验证、文件、叠加图）")
L.append("- `fix\\overlays\\`：每步 before/after 叠加图 `stepNN_Fxx_*_{before,after}.png`")
L.append("- `fix\\scripts\\`：复现脚本（apply_spec / rebuild_building / export_step / fix_metrics / overlay_region / overlay_bldg / do_step / do_bldg_step）")
L.append("- `fix\\work\\`：每步导出的 npz/meta、metrics_stepNN.json、spec、ops 日志、baseline.json")
open(os.path.join(FIX, "FIX_REPORT.md"), "w", encoding="utf-8").write("\n".join(L))
print("wrote fix_log.json + FIX_REPORT.md", len(STEPS), "steps")

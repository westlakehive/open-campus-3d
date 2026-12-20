# -*- coding: utf-8 -*-
"""Write fix_iter4/fix_log.json and FIX_REPORT.md from the step results."""
import json, os, datetime

ROOT = r"G:\workplace\westlake\yungu_blend_project"
FIX = os.path.join(ROOT, "fix_iter4")
W = os.path.join(FIX, "work")
base_v = json.load(open(os.path.join(W, "baseline_vertical.json"), encoding="utf-8"))
v01 = json.load(open(os.path.join(W, "vertical_step01.json"), encoding="utf-8"))
v02 = json.load(open(os.path.join(W, "vertical_step02.json"), encoding="utf-8"))
v03 = json.load(open(os.path.join(W, "vertical_step03.json"), encoding="utf-8"))
v04 = json.load(open(os.path.join(W, "vertical_step04.json"), encoding="utf-8"))
v05 = json.load(open(os.path.join(W, "vertical_step05.json"), encoding="utf-8"))
v07 = json.load(open(os.path.join(W, "vertical_step07.json"), encoding="utf-8"))
v08 = json.load(open(os.path.join(W, "vertical_step08.json"), encoding="utf-8"))


def row(rows, num):
    for r in rows:
        if r["bridge"] == num:
            return r


def ends_txt(r):
    return " | ".join("%s: deck %s road %s step %s cov %s gap %s" % (e["end"], e["deck_z"], e["road_z"], e["step_m"], e["end_face_road_cov"], e["road_gap_m"]) for e in r["ends"])


steps = []
steps.append({
    "step": "01", "finding": "N01", "status": "成功",
    "object": "04 Bridges | 24 + 03 Streets and paths（西/东引道）+ 03 Street markings",
    "file": os.path.join(FIX, "step01_N01_bridge24.blend"),
    "overlays": ["r01_before.png", "r01_after.png", "n01_b24_before.png", "n01_b24_after.png"],
    "before": {"deck_box_deg": row(base_v, 24)["deck_box_deg"], "deck_long_bearing": row(base_v, 24)["deck_long_bearing"],
               "bbox": row(base_v, 24)["bbox"], "ends": ends_txt(row(base_v, 24))},
    "after": {"deck_box_deg": row(v01, 24)["deck_box_deg"], "deck_long_bearing": row(v01, 24)["deck_long_bearing"],
              "bbox": row(v01, 24)["bbox"], "ends": ends_txt(row(v01, 24))},
    "method": [
        "04 Bridges | 24 绕 (185.2,-241.0) 反向旋转 -18.2°（撤销 step06 的错误旋转）：桥面 asphalt 最小外接盒 18.0°→0.0°，长轴方位 72.0°→90.0°，bbox 回到 x 167.47..203.13 / y -246.68..-235.68",
        "端部 1.6 m 带内石缘顶（stone，z>0.657）降到 0.657（10 个顶点），消除“白色石缘围端”效果",
        "桥面 asphalt 水平面法线翻正（92 面，nz -1→+1）",
        "引道改高程（03 Streets and paths 的 asphalt+stone，y -246.9..-235）：西端 x≤167.47 抬到 0.657（4% 坡，189 顶点）；东端 x≥203.13 从 0.657 降到 0.08（6.5% 坡，174 顶点）；03 Street markings 东端同步（149 顶点）",
    ],
    "verification": "端面台阶：西 +0.173→+0.013、东 +0.367→+0.013（≤0.05）；桥面盒 0.0°、长轴 90.0°；同角度 EEVEE 渲染（r01_before/after）桥面与引道平顺、无抬板；端面覆盖 A 1.0→0.68（斜交桥台：端面带仅 0.48 m 宽，属度量口径）、B 1.0",
})
steps.append({
    "step": "02", "finding": "N02", "status": "成功",
    "object": "03 Streets and paths（桥11 西端台阶）",
    "file": os.path.join(FIX, "step02_N02_bridge11west.blend"),
    "overlays": ["n02_b11west_before.png", "n02_b11west_after.png", "n02_b11_west_before.png", "n02_b11_west_after.png"],
    "before": {"b11": ends_txt(row(base_v, 11))},
    "after": {"b11": ends_txt(row(v02, 11))},
    "method": [
        "桥11 西端面（x=-245.27，y 139.05..143.4，桥面 0.14）下方无上层路，只有低步道（red，z=-1.01）；加一段 8 级台阶（paving，landing 0.6 m + 7 级 0.42 m 踏步 / 0.17 m 级高，宽 y 138.85..143.6）从 0.12 下到 -1.00，落在临水红步道/地形上",
    ],
    "verification": "西端 road -1.01→0.12、step 1.15→0.02、端面覆盖 0.16→1.0；东端不变（0.05/1.0）；3D 渲染 n02_b11_west_after 见台阶下到红步道",
})
steps.append({
    "step": "03", "finding": "N03", "status": "成功",
    "object": "03 Streets and paths（桥14 y=-88 端台阶）",
    "file": os.path.join(FIX, "step03_N03_bridge14.blend"),
    "overlays": ["n03_b14north_before.png", "n03_b14north_after.png"],
    "before": {"b14": ends_txt(row(base_v, 14))},
    "after": {"b14": ends_txt(row(v03, 14))},
    "method": [
        "问题端为 y=-88.1（审计 B 端，桥面 0.10 vs 下方红步道 -0.45，+0.55）：加 4 段台阶（paving，x -302.9..-298.85，y -88.0 起向北 landing 0.22 + 3 级踏步 0.28/级高 0.19）从 0.10 下到 -0.45，落在红步道上（红步道带 y -89..-87）",
    ],
    "verification": "该端 step 0.55→0.0、端面覆盖 1.0；另一端（y=-116，step 0.023）不变",
})
steps.append({
    "step": "04", "finding": "N04", "status": "成功",
    "object": "03 Streets and paths（桥04 东端引道板）",
    "file": os.path.join(FIX, "step04_N04_bridge04.blend"),
    "overlays": ["n04_b04east_before.png", "n04_b04east_after.png"],
    "before": {"b04": ends_txt(row(base_v, 4))},
    "after": {"b04": ends_txt(row(v04, 4))},
    "method": [
        "桥04 东端（x=317.62，桥面 y 19.25..27.0，桥面 0.14）以东道路实际在 y 17.5..20.6（桥轴南侧），端面覆盖仅 0.26：补一块 asphalt 引道板 x 317.62..320.2、y 19.2..27.0，z 0.13→0.085，板下加北侧/东侧封边，与既有道路（x 318..326, y 17.5..20.6, z 0.08-0.09）搭接",
    ],
    "verification": "东端端面覆盖 0.26→1.0；step 0.06 不变（≤0.1）；西端 1.0 不变",
})
steps.append({
    "step": "05", "finding": "N05", "status": "成功",
    "object": "03 Streets and paths（桥03 两端引道顺坡）",
    "file": os.path.join(FIX, "step05_N05_bridge03.blend"),
    "overlays": ["n05_b03endA_before.png", "n05_b03endA_after.png"],
    "before": {"b03": ends_txt(row(base_v, 3))},
    "after": {"b03": ends_txt(row(v05, 3))},
    "method": [
        "桥03 两端（(191.32,174.42) 与 (312.30,196.03)）引道在端外 4 m 内抬升成顺坡：Δz=0.17×(1-d/4)，d 为沿桥轴向外距离（03 Streets and paths，非 red，113 个顶点；z≤0.16 的低路面才抬）",
    ],
    "verification": "两端 step 0.17→0.0（road 0.10→0.27）；端面覆盖 0.95 / 1.0 不变",
})
steps.append({
    "step": "06", "finding": "N07", "status": "成功",
    "object": "04 Bridges | 05, 13..23（桥面顶面法线）",
    "file": os.path.join(FIX, "step06_N07_normals.blend"),
    "overlays": [],
    "before": {"deck-material horizontal faces facing down": {"05": 216, "13": 720, "14": 88, "15": 72, "16": 152, "17": 164, "18": 396, "19": 136, "20": 260, "21": 588, "22": 196, "23": 384, "24": 92}},
    "after": {"flipped": {"05": 108, "13": 720, "14": 88, "15": 72, "16": 152, "17": 164, "18": 396, "19": 136, "20": 260, "21": 588, "22": 196, "23": 384, "24": 92},
              "deck-material horizontal faces facing down after": {"05": 108, "13": 0, "14": 0, "15": 0, "16": 0, "17": 0, "18": 0, "19": 0, "20": 0, "21": 0, "22": 0, "23": 0}},
    "method": [
        "对桥 05、13..23 的桥面材质（asphalt/paving/slate）水平面，按 0.5 m 栅格取每处最高面，把位于顶面且 nz<0 的面翻正（按三角形索引翻转，几何不动）：共 3264 面（24 号桥 92 面已在 step01 翻正）；桥05 只翻顶面 108 面，其余 108 个朝下面为桥底（钢梁下缘）保持",
    ],
    "verification": "13 座桥（05、13–24）桥面材质水平面朝下数：13–23 全部 0；05 由 216 降到 108（余为桥底，非桥面）",
})
steps.append({
    "step": "07", "finding": ["N08", "N09"], "status": "成功（N09 另一簇保留）",
    "object": "03 Streets and paths（G2 西缘 / West residences 北缘）",
    "file": os.path.join(FIX, "step07_N08_N09.blend"),
    "overlays": ["n08_g2_before.png", "n08_g2_after.png", "n09_westres_before.png", "n09_westres_after.png"],
    "before": {"road_in_G2_polygon_m2": 36.9, "road_vs_West_residences_m2": 113.1, "north_edge_cluster_m2": 67.1},
    "after": {"road_in_G2_polygon_m2": 5.56, "road_vs_West_residences_m2": 51.9, "north_edge_cluster_m2": "7.5/5.5 簇已裁（残 0.8/0.8），另 3.4 贴角；(-395.5,-198.5) 46.0 m² 另一簇未动"},
    "method": [
        "N08：用 G2 OSM 轮廓 1089412873 拉伸体对 03 Streets and paths 做 Boolean DIFFERENCE（EXACT），删掉进入 G2 西缘的路面，空材质槽移除；楼体未动",
        "N09：在 x -430..-388、y -142..-120 框内删除质心落入 '24 West | residences' 掩膜（0.25 m 栅格 +1 格膨胀）的路面 53 个面（让出住宅北缘）",
    ],
    "verification": "G2：路∩G2 轮廓 36.9→5.56 m²（栅格边界残余）；West residences：路∩楼 113.1→51.9 m²（北缘 67.1 簇裁掉，余 3.4+0.8+0.8 贴墙薄带与原 46.0 另一簇）",
})
steps.append({
    "step": "08", "finding": "N06", "status": "成功（b24 A 端说明）",
    "object": "03 Streets and paths（桥头引道板补齐）",
    "file": os.path.join(FIX, "step08_N06_aprons.blend"),
    "overlays": [],
    "before": {"cov<0.9 ends": {"b02 A": 0.74, "b02 B": 0.68, "b06 A": 0.79, "b06 B": 0.79, "b07 A": 0.84, "b07 B": 0.84,
                                 "b12 B": 0.37, "b13 A": 0.74, "b13 B": 0.42, "b14 A": 0.89, "b15 A": 0.47, "b15 B": 0.47, "b24 A": 0.68}},
    "after": {"cov<0.9 ends": {"b24 A": 0.68}, "note": "b24 A 端面为斜交桥台，度量“端面带”仅 0.48 m 宽（极值带），覆盖 0.68 属口径；桥端与路面步差 0.013 m"},
    "method": [
        "对上方 12 个 cov<0.9 的端面各加一块 paving 桥头引道板（沿桥轴外伸 1.2 m，宽 = 端面宽度 + 0.8 m，z = max(deck,road)+0.004，外缘下翻 0.25 m 封边）：b02 A/B、b06 A/B、b07 A/B、b12 B、b13 A/B、b14 A、b15 A/B",
    ],
    "verification": "端面覆盖：b02 0.74/0.68→1.0/1.0、b06 0.79→1.0、b07 0.84→1.0、b12 B 0.37→1.0、b13 0.74/0.42→1.0、b14 A 0.89→1.0、b15 0.47→1.0；全桥 step≤0.06",
})
steps.append({
    "step": "09", "finding": "N10", "status": "待用户拍板（只出图/方案，无几何改动）",
    "object": "03 Streets and paths / F16 南墙断头路（98.5 m² @ -300.2,186.7）",
    "file": os.path.join(FIX, "step09_N10_pending.blend"),
    "overlays": ["n10_plan.png"],
    "before": {"stub_area_m2": 98.5, "note": "x≈-300 南北向路头在 F16 南墙 y≈192.7 处结束（RG01 布尔裁切后）"},
    "after": {"unchanged": True},
    "method": ["方案 A：删除 x≈-300 的断头路头（y 186.7..192.7，98.5 m²），南端路头收在 F16 南墙；方案 B：绕 F16 东/西侧把该南北路接回北侧路网（需新增约 70-100 m 铺装，牵动路网，本轮不动）"],
    "verification": "只出叠加图 n10_plan.png，未改几何；等用户拍板后再做",
})

log = {"audit": os.path.join(ROOT, "audit_iter4", "iter4_report.md"),
       "baseline": os.path.join(ROOT, "snapshots", "20261219_0004_baseline_step19", "final_all_fixes_step19.baseline.blend"),
       "final_blend": os.path.join(FIX, "final_all_fixes_iter4.blend"),
       "date": datetime.date.today().isoformat(),
       "executed_order": ["01", "02", "03", "04", "05", "06", "07", "08", "09"],
       "steps": steps,
       "pending_user": ["N10 F16 断头路（删/绕）", "N11 图书中心 0.919 / 入口 0.93（本轮不动）", "N12 E4 西斜翼（本轮不动）"],
       "final_vertical_snapshot": {"ends": {str(r["bridge"]): ends_txt(r) for r in v08}},
      }
json.dump(log, open(os.path.join(FIX, "fix_log.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

L = []
L.append("# 云谷校区模型 · 第四轮（iter4）修复报告\n")
L.append("**只读基线**：`snapshots\\20261219_0004_baseline_step19\\final_all_fixes_step19.baseline.blend`　**日期**：%s" % log["date"])
L.append("**最终成果**：`fix_iter4\\final_all_fixes_iter4.blend`（= step09_N10_pending.blend，链 01→09）\n")
L.append("## 一页总表\n")
L.append("| step | finding | 对象 | 前 | 后 | 状态 | 文件 |")
L.append("|---|---|---|---|---|---|---|")
L.append("| 01 | N01 | 桥24 + 引道 | 桥面盒 18.0°/长轴 72.0°；台阶 西+0.173 东+0.367；石缘 0.88 | 盒 0.0°/长轴 90.0°；台阶 +0.013/+0.013；石缘降到 0.657；法线翻正 92 面 | 成功 | step01_N01_bridge24.blend |")
L.append("| 02 | N02 | 桥11 西端 | 台阶 +1.15；cov 0.16 | 台阶 +0.02；cov 1.0（8 级台阶下到红步道 -1.0） | 成功 | step02_N02_bridge11west.blend |")
L.append("| 03 | N03 | 桥14 y=-88 端 | 台阶 +0.55；cov 1.0 | 台阶 0.0；cov 1.0（台阶下到红步道 -0.45） | 成功 | step03_N03_bridge14.blend |")
L.append("| 04 | N04 | 桥04 东端 | cov 0.26；step +0.06 | cov 1.0；step +0.06（补 2.6 m 引道板） | 成功 | step04_N04_bridge04.blend |")
L.append("| 05 | N05 | 桥03 两端 | 台阶 +0.17 / +0.17 | 0.0 / 0.0（4 m 顺坡） | 成功 | step05_N05_bridge03.blend |")
L.append("| 06 | N07 | 桥 05,13–23 法线 | 桥面材质水平面朝下 216/720/88/72/152/164/396/136/260/588/196/384 | 翻正 3264 面（+24 号 92 面在 step01）；13–23 朝下面 0；05 顶面 108 翻正 | 成功 | step06_N07_normals.blend |")
L.append("| 07 | N08 N09 | 路 vs G2 / West residences | 36.9 m²；113.1 m²（北缘簇 67.1） | 5.56 m²（栅格残）；51.9 m²（北缘簇裁掉，余 46.0 另一簇） | 成功 | step07_N08_N09.blend |")
L.append("| 08 | N06 | 12 个端面 cov<0.9 | 0.37–0.89 | 全部 1.0（b24 A 0.68 斜交端点口径） | 成功 | step08_N06_aprons.blend |")
L.append("| 09 | N10 | F16 断头路 98.5 m² | — | 未改，只出图/方案 | 待拍板 | step09_N10_pending.blend |")
L.append("")
L.append("## 逐项详情\n")
for s in steps:
    L.append("### step%s · %s · %s（%s）" % (s["step"], "+".join(s["finding"]), s["object"], s["status"]))
    L.append("- 文件：`%s`" % os.path.basename(s["file"]))
    if s["overlays"]:
        L.append("- 图：" + "、".join("`%s`" % o for o in s["overlays"]))
    L.append("- 前：" + json.dumps(s["before"], ensure_ascii=False)[:600])
    L.append("- 后：" + json.dumps(s["after"], ensure_ascii=False)[:600])
    for m in s["method"]:
        L.append("- 方法：%s" % m)
    L.append("- 复核：%s" % s["verification"])
    L.append("")
L.append("## 未动 / 待用户拍板\n")
L.append("- F13 西斜翼、R01 2.9 m²、NF03 5.94 m²、图书中心 0.919 / 入口 0.93、G 组既有位置：未动。")
L.append("- N10 F16 断头路 98.5 m²：见 `overlays\\n10_plan.png`；方案 A 删路头 / 方案 B 绕楼接回，待拍板。")
L.append("- N11（图书中心/入口缩放）与 N12（E4 西斜翼）按指示本轮不动。")
L.append("- N09 的 (-395.5,-198.5) 46.0 m² 簇（West residences 的另一处路-楼重叠）不在本轮 N09 北缘范围内，保留并记录。")
L.append("")
L.append("## 文件\n")
L.append("- `fix_iter4\\step01_N01_bridge24.blend` … `step09_N10_pending.blend`、`final_all_fixes_iter4.blend`、`versions\\`")
L.append("- `fix_iter4\\fix_log.json`、`fix_iter4\\FIX_REPORT.md`、`fix_iter4\\overlays\\`、`fix_iter4\\scripts\\`（step01..step08 脚本、vertical_audit.py、prep_n07.py、geohelp.py、render_view.py 等）")
L.append("- `fix_iter4\\work\\`：每步导出的 npz/meta 与 vertical_stepNN.json、baseline_vertical.json、ops 日志")
open(os.path.join(FIX, "FIX_REPORT.md"), "w", encoding="utf-8").write("\n".join(L))
print("wrote fix_iter4 log + report", len(steps))

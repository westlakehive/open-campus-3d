# -*- coding: utf-8 -*-
import json, os, sys
sys.path.insert(0, r"G:\workplace\westlake\yungu_blend_project\audit_iter14\scripts")
from geo_common import fit_affine, blend_to_lonlat
ROOT = r"G:\workplace\westlake\yungu_blend_project\audit_iter14"
D = os.path.join(ROOT, "data")
fit = fit_affine()


def ll(x, y):
    lo, la = blend_to_lonlat(x, y, fit)
    return [round(float(lo), 6), round(float(la), 6)]


V13 = json.load(open(r"G:\workplace\westlake\yungu_blend_project\audit_iter13\data\vertical_audit.json", encoding="utf-8"))
scan = json.load(open(os.path.join(D, "scan_water.json"), encoding="utf-8"))
cams = json.load(open(os.path.join(D, "walk_cams.json"), encoding="utf-8"))["cams"]

X = [
    {"id": "X01", "priority": "P1", "confidence": "高", "object": "02 Terrain（图书馆北岛岸坡；桥 15 东端）",
     "position": {"blend": [-108.0, 277.0], "lon_lat": ll(-108.0, 277.0)},
     "what": "岸坡三角剖分锯齿：岸线处地形顶点交错落在平台顶 z=−1.71 与水底 z=−3.21（相邻顶点水平 0.5–1 m、竖向跳 1.5 m），沿边形成 2–3 m 的锯齿缺口，桥 15 东端正好贴在锯齿上 → 用户截图的“黄色描边锯齿缺口/水岸切进桥头”",
     "data": "区段 (−114..−100, 270..284)：202 顶点中 40 个 z=−3.21、162 个 z=−1.71；z-range>0.8 m 的三角 115 个 / 149.8 m²（bbox −139.8..−104, 264..296）；水面 z=−3.20 从齿缝露出；桥 15 deck −1.65、桥端 road −1.646（step −0.004、cov 1.0、桥台 zmin −3.33 接地）→ 非桥端脱空",
     "reference": "附图7 河道驳岸设计图 + 护岸断面 01–07（岸坡为连续斜面/挡墙）；esri z18/z19 岸线平顺；yungu/18_水环与滨水空间 照片",
     "cause": "原始地形（snapshot original）岸坡三角剖分即如此：低顶点（水底 −3.21）与顶顶点（−1.71）交错；基线 step19 的 02 Terrain 与原始同哈希；iter6 step01 只改 M02–M08 五处（离此 >100 m）→ 非任何修复引入",
     "fix": "沿岛岸线重排岸坡带：顶环 = promenade 外缘 z −1.71，底环 = 水底 z −3.20（外扩 1.5–2.0 m），两环间连续斜带；删掉现有交错低顶点/锯齿三角；或用 01 Water 的 bank 材质带覆盖接缝。修完用同一截图视角复核。",
     "evidence": ["overlays/plan_b15_b12.png", "overlays/shot_notch.png", "overlays/compare_user_vs_render_iter14.jpg", "overlays/notch_b15_closeup.png"]},
    {"id": "X02", "priority": "P2", "confidence": "高", "object": "02 Terrain（图书馆岛西/北岸其余段）",
     "position": {"blend": [-136.0, 264.0], "lon_lat": ll(-136.0, 264.0)},
     "what": "与 X01 同型的岸坡锯齿沿岛西/北岸多处（同根因）",
     "data": "岛区 (−200..−10, 150..330)：z-range>0.8 m 三角 518 个 / 1,253.3 m²；簇 (−128,240) 28 / (−136,264) 22 / (−136,232) 21 / (−136,288) 21 / (−128,232) 19 / (−136,224) 19 / (−112,280) 15 / (−136,280) 15 / (−128,272) 13 / (−144,248) 13 / (−40,248) 13",
     "reference": "同 X01", "cause": "同 X01", "fix": "与 X01 一次处理（按岸线重排坡带）", "evidence": ["overlays/plan_b15_b12.png"]},
    {"id": "X03", "priority": "info", "confidence": "高", "object": "04 Bridges | 15、04 Bridges | 12（截图内两桥复核）",
     "position": {"blend": [-119.6, 276.2], "lon_lat": ll(-119.6, 276.2)},
     "what": "两桥本身未错位：b15 deck −1.65 / road −1.646 / step −0.004 / cov 1.0、桥台 −3.33 接地；b12 deck 0.14 / step 0.053 与 −0.004 / cov 1.0。截图缺口来自 X01 地形锯齿贴桥，不是桥端脱接",
     "data": "iter13 vertical_audit：b15 A(−131.12,275.62) step −0.004 cov 1.0；B(−107.88,276.63) step −0.004 cov 1.0；b12 A(−124.38,232.12) step 0.053 cov 1.0；B(−175.62,232.12) step −0.004 cov 1.0",
     "reference": "—", "cause": "—", "fix": "无需修（修 X01 即可）", "evidence": ["overlays/compare_user_vs_render_iter14.jpg"]},
    {"id": "X04", "priority": "P2", "confidence": "中", "object": "走查 307 帧（红道 + 图书馆 promenade + Science 梯台；33 段，22 m 步距）总体",
     "position": {"blend": [-24.7, -294.4], "lon_lat": ll(-24.7, -294.4)},
     "what": "未发现明显“路面/铺装伸进水面、掉河、在水里断掉”：over-water 铺装面 12.8 m² 全为 M02/M08 楔形石板与小碎角（设计）；z 到 −3.20 的铺装为 03 Science 梯台（设计阶梯下降到水面）；红道/promenade 窄端触水检出 0 处。桥 24 座复扫 step 全 ≤0.06（b24 0.013）、cov 全 1.0（b24 A 0.68 斜交口径）",
     "data": "scan_water.json：over_water 94 面 12.8 m²（cell −174,−234 4.4 stone / −180,−240 4.0 / −240,−156 1.1 …）；under_water(<-3.05) 41 面 8.5 m²；走查图 307 张（overlays/walk/）+ 11 张拼图 walk_sheet_00..10.jpg",
     "reference": "附图7 / 附图4；照片 18_水环与滨水空间", "cause": "—", "fix": "无需修；1 m 水格锯齿（iter8 遗留）与 M02/M08 石板属已接受项，若余力可平滑", "evidence": ["overlays/walk_sheet_00.jpg … walk_sheet_10.jpg", "overlays/walk/w_000..306.png"]},
    {"id": "X05", "priority": "P2", "confidence": "中", "object": "沿河步道纵断面（走查 z 剖面）",
     "position": {"blend": [-195.1, -227.7], "lon_lat": ll(-195.1, -227.7)},
     "what": "未发现非设计的“中间凸两边凹”：z 剖面中的大起伏均在设计构筑（03 Science 梯台下降至 −3.20；桥 08 南端引道爬升到 0.06 再回落 −0.78/−1.0）；seg10 #104（−195.1,−227.7, 0.06）为桥 08 引道；seg22 锯齿状 z 为梯台多级台阶（设计）",
     "data": "walk_cams.json：33 段 z 范围（seg2 −2.33..0.06；seg3 −2.79..−1.65；seg8 −2.2..0.06；seg10 −3.16..0.06；seg22 −3.17..−0.85；seg24 −2.2..−1.0；其余 −1.1..0.3）",
     "reference": "附图5 / 附图7；照片 18_水环与滨水空间", "cause": "—", "fix": "无需修。18 段中未见异常局部鼓包；若需更精细需 2–3 m 步距剖面（本轮 22 m 步距）", "evidence": ["overlays/walk_sheet_06.jpg", "overlays/walk_sheet_07.jpg"]},
    {"id": "X06", "priority": "P2", "confidence": "高", "object": "01 Water / 03 Streets（M02/M08）1 m 水格锯齿轮",
     "position": {"blend": [-231.3, -151.0], "lon_lat": ll(-231.3, -151.0)},
     "what": "iter8 的 1 m 单元水面边缘呈方格锯齿（iter13 已验证板顶贴合、白斑消除；水边仍可见方格状）",
     "data": "water 68,260.9 m²；M02 103 格 / M08 55 格（1 m）",
     "reference": "—", "cause": "iter8 修 R01 用 1 m 单元格拼水面", "fix": "外观低优先：可沿现有水边线重铺连续水面（或增补岸线三角）", "evidence": ["audit_iter13/overlays/after_m08_slab.png"]},
]

out = {"meta": {"blend": "fix_iter12/final_all_fixes_iter12.blend", "sha256": "04CC870B7F69A0BEC786A77AB5B7A58A4C0FF65A0A4F82D53E21C4320D3523B1",
                "snapshot": "635450CFBE28712EFD8B0CB236B5767450703AE9DC45A470D1560F905009D4BA", "snapshot_unchanged": True,
                "fix_iter10_sha": "A2EAC587EF1FF125B0A2AB9D4951B5FCC8ECB17ED72AADA80DD343A8B1643C55", "date": "2026-12-19"},
       "screenshot": {"file": "user_screenshot_iter14_library_bridge.png", "size": [1187, 837],
                      "view": "图书馆北面（三本叠书 + 标志塔在左 = 东）+ 大台阶 + 水面；前景桥 = 04 Bridges | 15（东西向，y≈276）；右侧远处桥 = 04 Bridges | 12（x −176..−124, y 232）；右侧红道 = 03 Streets red",
                      "notch": "桥 15 东端/左端（x≈−108, y≈277）岸坡锯齿 → X01"},
       "items": X,
       "n10": {"status": "用户决定保留·观察", "note": "用户：F16 南墙断头路先留着，不动；以后自己看再定删不删。98.5 m² 断头保留，不再列待拍板"},
       "walk": {"frames": len(cams), "spacing_m": 22, "sheets": 11, "dir": "overlays/walk", "segments": 33,
                "cam_json": "data/walk_cams.json"},
       "scan": {"over_water_m2": round(sum(r["area"] for r in scan["over_water"]), 1), "over_water_clusters": scan["over_water_clusters"][:8],
                "under_water_m2": round(sum(r["area"] for r in scan["under_water"]), 1)},
       "bridges": [{"bridge": b["bridge"], "ends": [{"end": e["end"], "step": round(e["step_m"], 3), "cov": round(e["end_face_road_cov"], 2)} for e in b["ends"]]} for b in V13]}
json.dump(out, open(os.path.join(ROOT, "iter14.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote iter14.json")

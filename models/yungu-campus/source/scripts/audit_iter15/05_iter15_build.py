# -*- coding: utf-8 -*-
import json, os, sys
sys.path.insert(0, r"G:\workplace\westlake\yungu_blend_project\audit_iter15\scripts")
from geo_common import fit_affine, blend_to_lonlat
ROOT = r"G:\workplace\westlake\yungu_blend_project\audit_iter15"
D = os.path.join(ROOT, "data")
T = json.load(open(os.path.join(D, "iter15_terrain.json"), encoding="utf-8"))
TA = json.load(open(os.path.join(D, "terrain_audit.json"), encoding="utf-8"))
R = json.load(open(os.path.join(D, "metrics_roads.json"), encoding="utf-8"))["objects"]
V = json.load(open(os.path.join(D, "vertical_audit.json"), encoding="utf-8"))
fit = fit_affine()


def ll(x, y):
    lo, la = blend_to_lonlat(x, y, fit)
    return [round(float(lo), 6), round(float(la), 6)]


items = [
    {"id": "X01", "status": "已解决", "object": "02 Terrain（桥 15 东端岸坡锯齿）", "position": {"blend": [-108.0, 277.0], "lon_lat": ll(-108.0, 277.0)},
     "before": "z-range>0.8 tri 115 个 / 149.8 m²（桥 15 周边）；域内 −3.21 顶点 15 个、−1.71 102 个交错",
     "after": "z-range>0.8 tri 0 / 0 m²；域内 −3.21 12 个、−2.45 3 个（抬到坡中）、−1.71 102 个（未动）；zmin −3.21、zmax −1.71（顶/底守住）",
     "note": "同机位渲染 after_x01_same_view.png 岸坡为连续斜面、锯齿缺口消失；桥 15 step −0.004、cov 1.0 不变", "confidence": "高", "fix": "—", "action": "关闭"},
    {"id": "X02", "status": "已解决", "object": "02 Terrain（图书馆岛西/北岸其余段）", "position": {"blend": [-136.0, 264.0], "lon_lat": ll(-136.0, 264.0)},
     "before": "岛区 z-range>0.8 tri 518 个 / 1,253.3 m²", "after": "0 / 0 m²；全库 teeth 7802→7286（减少 516，剩下为非岛区既有岸坡）；zmin −3.21、zmax 1.91 不变",
     "note": "岸线平面位置未挪：低顶点(<−3.0) 4256→4258，最近距离 median 0 / p95 0 / max 0.27 m；无 >0.5 m 位移", "confidence": "高", "fix": "—", "action": "关闭"},
    {"id": "RES", "status": "新残项（P2，轻微）", "object": "02 Terrain 零面积三角 7 个", "position": {"blend": [-132.5, 287.2], "lon_lat": ll(-132.5, 287.2)},
     "before": "0", "after": "7 个零面积三角（<1e-9；<1e-6 共 17），中心在 (−188.2,213.1)/(−132.5,287.2)/(−154.2,309.5)/(−62.0,319.5)/(−145.9,240.2)/(−30.0,320.0)/(−39.9,247.1)：线性细分在收尖处产生退化三角",
     "note": "不影响渲染，但属网格卫生；建议 weld/删除退化三角", "confidence": "高", "fix": "合并/删除 7 个零面积三角（Mesh > Clean up > Degenerate Dissolve）", "action": "P2 可修"},
    {"id": "X06", "status": "未做（接受）", "object": "01 Water M02/M08 1 m 水格锯齿", "position": {"blend": [-231.3, -151.0], "lon_lat": ll(-231.3, -151.0)},
     "before": "—", "after": "未变", "note": "外观低优先，接受", "confidence": "高", "fix": "—", "action": "接受"},
]

final_chain = [
    {"stage": "原始（snapshot/original）", "sha256": "7475AB4995B9B8AD09EACAC681FC5F695CA45379581753B8C36DFE693795093E"},
    {"stage": "fix/ step01..step19 → snapshot baseline（step19）", "sha256": "635450CFBE28712EFD8B0CB236B5767450703AE9DC45A470D1560F905009D4BA"},
    {"stage": "fix_iter4/final_all_fixes_iter4.blend（9 步）", "sha256": "B0F113C6EC0970FA0CC0A9281B06D24EB98A05FDFFB33F8A545EED87C75EBE2B"},
    {"stage": "fix_iter6/final_all_fixes_iter6.blend（7 步）", "sha256": "29B23E5BBC7C6A8C9FFEF396F5E299B56BD78A2C659890AD260AD3C9E0C900AA"},
    {"stage": "fix_iter8/final_all_fixes_iter8.blend（2 步）", "sha256": "FBB98BE2B0407211392286ED81E2BAF9E8F1C2A5D32FE8B7DF7B7061C8630504"},
    {"stage": "fix_iter10/final_all_fixes_iter10.blend（2 步）", "sha256": "A2EAC587EF1FF125B0A2AB9D4951B5FCC8ECB17ED72AADA80DD343A8B1643C55"},
    {"stage": "fix_iter12/final_all_fixes_iter12.blend（2 步）", "sha256": "04CC870B7F69A0BEC786A77AB5B7A58A4C0FF65A0A4F82D53E21C4320D3523B1"},
    {"stage": "fix_iter14/final_all_fixes_iter14.blend（1 步 X01/X02）← 当前最佳", "sha256": "0AD73A3848843A1A9FF9B4FA51CAC46F74C4E1D50FDC2960584B97686E1CEC38"},
]

closing = {"closed_total_approx": 43, "accepted": 12, "pending": [],
           "pending_note": "N10 = 用户决定保留·观察（F16 南墙断头路 98.5 m² 保留）",
           "partial": ["X06 1 m 水格锯齿（外观）", "RES 7 个零面积三角（P2）"]}

out = {"meta": {"final": "fix_iter14/final_all_fixes_iter14.blend", "sha256": "0AD73A3848843A1A9FF9B4FA51CAC46F74C4E1D50FDC2960584B97686E1CEC38",
                "baseline_iter12": "04CC870B7F69A0BEC786A77AB5B7A58A4C0FF65A0A4F82D53E21C4320D3523B1",
                "snapshot": "635450CFBE28712EFD8B0CB236B5767450703AE9DC45A470D1560F905009D4BA", "snapshot_unchanged": True, "date": "2026-12-19"},
       "items": items, "terrain": T, "terrain_levels": TA["summary"], "roads": {k: R["03 Streets and paths"][k] for k in ("area_m2", "water_blend_m2", "water_osm_m2", "bldg_blend_m2")},
       "bridges_out_of_tol": [[b["bridge"], e["end"], round(e["step_m"], 3), round(e["end_face_road_cov"], 2)] for b in V for e in b["ends"] if abs(e["step_m"]) > 0.06 or e["end_face_road_cov"] < 0.9],
       "final_chain": final_chain, "closing": closing}
json.dump(out, open(os.path.join(ROOT, "iter15.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

L = []
L.append("# 云谷校区模型 · 第十五轮复审（X01/X02 岸坡锯齿修复）")
L.append("")
L.append("**最终（只读）**：`fix_iter14\\final_all_fixes_iter14.blend` = `step01_X01_X02_terrain_teeth.blend` SHA256 `0AD73A38…EC38`（与自报一致）→ **当前最佳**。")
L.append("**基线** `fix_iter12/final` `04CC870B…23B1`、快照 `635450CF…D4BA` 未变。71 对象 / 29 材质 / 10 集合 / 0 图片；材质名/集合同原版；**G 组几何全等**；仅 `02 Terrain` 变化（verts 108,596→109,747、tris 212,476→214,753）。")
L.append("")
L.append("## 一页结论")
L.append("")
L.append("**X01：已解决**（桥 15 周边 z-range>0.8 tri **115→0**、149.8→0 m²；域内 −3.21 顶点 15→12、−2.45 3 个；顶 −1.71/底 −3.21 守住）。**X02：已解决**（岛区 518→**0**、1,253.3→0 m²；岸线平面未挪：低顶点最近距离 median 0 / p95 0 / max 0.27 m）。新残项：**02 Terrain 零面积三角 7 个**（P2，细分收尖处退化）。X06 水格锯齿未做（接受）。")
L.append("")
L.append("| ID | 状态 | 对象 | 前 → 后 | 备注 |")
L.append("|---|---|---|---|---|")
for it in items:
    L.append("| %s | **%s** | %s | %s → %s | %s |" % (it["id"], it["status"], it["object"].replace("|", "\\|"), it["before"].replace("|", "\\|"), it["after"].replace("|", "\\|"), it["note"].replace("|", "\\|")))
L.append("")
L.append("## 1. 同机位渲染（cam −135,340,24 → −98,252,0, lens30）")
L.append("")
L.append("- `overlays\\after_x01_same_view.png` 与用户截图并排：`overlays\\compare_user_vs_after.jpg`。岸坡现为连续斜面（细分渐近平滑），桥 15 东端无锯齿缺口、桥面接岸正常。")
L.append("- 近景：`overlays\\after_x01_closeup.png`（cam −100,292,2.2 → −109,277,−1.9, lens32）。")
L.append("- 平面：`overlays\\plan_b15_b12_after.png`（黄色低带锯齿已消失——原 plan 见 audit_iter14/overlays/plan_b15_b12.png）。")
L.append("")
L.append("## 2. 回归 / 完整性")
L.append("")
L.append("- 仅 02 Terrain 改变；对象 71 / 材质 29 / 集合 10 / 图片 0；材质/集合/图片同原版；G 组全等；零面积：Terrain **7**（新，见 RES）、Water 0、Streets 0。")
L.append("- **terrain 123 点**：mean|Δ| 0.097、>0.2 13、>0.5 6（与 iter7/9/11/13 相同）；分角色同前。zmin −3.21 / zmax 1.91 不变。")
L.append("- **桥**：24 座端部只有 b24 A cov 0.68（斜交口径），其余 step ≤0.06 且 cov 1.0；b15 step −0.004/cov 1.0 不变；桥 22 净空 2.11/2.37 几何未动。")
L.append("- **路**：03 Streets area 330,203.9、∩blend 水 49.4、∩OSM 水 1,073.1、∩blend 楼 88,697.5 — 与 iter13/14 相同。")
L.append("- 桥-桥 0 对、桥-建筑 0（几何未动）；法线仅 02 Terrain 重算（哈希变），其余同前。")
L.append("")
L.append("## 3. 总收尾表（首轮 → iter14）")
L.append("")
L.append("- **已关闭（含轻量）≈ 43 项**：首轮对齐 F01–F12 12 + 回归 RG01–RG07 7 + NF01 1 + iter4 N01–N09 9 + iter6 M 项 9（含 M13/M14/M15 轻量） + R02 1 + M02/M08 板顶 2 + X01/X02 2。")
L.append("- **接受 12 项**：F13 E4 西斜翼、R01 2.9 m²、NF03 5.94 m²、M01/M04/M05（影像为准）、M09 陡坎、M10 岸线度量伪差、N11 图书中心 0.919/入口 0.93、N12、N13、Dining#2/21N#7 形体差、J1 立面、1 m 水格锯齿。")
L.append("- **待拍板 0 项**：N10 已由用户决定「保留·观察」（F16 南墙断头 98.5 m² 保留）。")
L.append("- **部分/残项 2 项**：X06 1 m 水格锯齿（外观）、RES 7 个零面积三角（P2，网格卫生）。")
L.append("")
L.append("## 4. 最终文件链（SHA256）")
L.append("")
for c in final_chain:
    L.append("- %s：`%s`" % (c["stage"], c["sha256"]))
L.append("")
L.append("**当前最佳 = `fix_iter14\\final_all_fixes_iter14.blend`（`0AD73A38…EC38`）**；只读基线快照 `635450CF…D4BA` 未动。")
L.append("")
L.append("## 5. 下一轮候选")
L.append("")
L.append("1. RES（P2）：删 7 个零面积三角（Degenerate Dissolve）。")
L.append("2. X06（P2）：1 m 水格锯齿平滑。")
L.append("3. 低优先：Dining#2 0.520 / 21N#7 0.524 按 OSM 重画；N11/N12；R01 2.9；NF03 5.94；J1 立面。")
L.append("")
L.append("## 6. 文件")
L.append("")
L.append("- `overlays\\compare_user_vs_after.jpg`、`after_x01_same_view.png`、`after_x01_closeup.png`、`plan_b15_b12_after.png`、`index.md`")
L.append("- `data\\iter15_terrain.json`、`terrain_audit.json`、`vertical_audit.json`、`metrics_buildings.json`、`metrics_bridges.json`、`metrics_roads.json`、`fingerprints.json`、`blend_meshes.npz`")
L.append("- `scripts\\00_copy_and_patch.py`、`01_fingerprints.py`、`01_export_blend.py`、`02_teeth_check.py`、`01_terrain_audit.py`、`03_metrics.py`、`06_vertical_audit.py`、`07_roads.py`、`05_buildings.py`、`01_b15_inspect.py`、`04_teeth.py`")
open(os.path.join(ROOT, "iter15_report.md"), "w", encoding="utf-8").write("\n".join(L))
print("wrote iter15.json / iter15_report.md")

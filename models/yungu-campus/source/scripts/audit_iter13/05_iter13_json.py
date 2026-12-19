# -*- coding: utf-8 -*-
import json, os, sys
sys.path.insert(0, r"G:\workplace\westlake\yungu_blend_project\audit_iter13\scripts")
from geo_common import fit_affine, blend_to_lonlat
ROOT = r"G:\workplace\westlake\yungu_blend_project\audit_iter13"
D = os.path.join(ROOT, "data")
WE = json.load(open(os.path.join(D, "wedge_exact.json"), encoding="utf-8"))
WC = json.load(open(os.path.join(D, "wedge_centroid.json"), encoding="utf-8"))
CH = json.load(open(os.path.join(D, "chain_diff.json"), encoding="utf-8"))
TA = json.load(open(os.path.join(D, "terrain_audit.json"), encoding="utf-8"))
R = json.load(open(os.path.join(D, "metrics_roads.json"), encoding="utf-8"))["objects"]
CK = json.load(open(os.path.join(D, "iter11_checks.json"), encoding="utf-8"))
V = json.load(open(os.path.join(D, "vertical_audit.json"), encoding="utf-8"))
fit = fit_affine()
v = {b["bridge"]: b for b in V}


def ll(x, y):
    lo, la = blend_to_lonlat(x, y, fit)
    return [round(float(lo), 6), round(float(la), 6)]


items = [
    {"id": "M02", "status": "已解决（残 1 底层/边界面；水格锯齿另计）", "object": "03 Streets and paths / M02 楔顶（0.5 m 网格，红道三角重心插值）",
     "position": {"blend": [-174.1, -234.2], "lon_lat": ll(-174.1, -234.2)},
     "before": "楔顶 median −0.020、≤0.03 72.6%、>0.05 48 顶点（max +0.142）",
     "after": "顶点对路三角面：n=587，min −0.020 / median −0.020 / max −0.020，≤0.03 **100%**，>0.05 **0**；面板重心：n=194（123 面在路面外/边界），median −0.020，≤0.03 95.9%，max **+0.024**，>0.05 0，<−0.05 1（min −0.051）；板底/柱底 −1.59/−3.20 不变",
     "note": "残留只在边界/路面外（无路可对）", "confidence": "高", "fix": "—", "action": "关闭"},
    {"id": "M08", "status": "已解决（残 4 面底差；水格锯齿另计）", "object": "03 Streets and paths / M08 楔顶（0.5 m 网格，沥青三角重心插值，去 clamp）",
     "position": {"blend": [-231.3, -151.0], "lon_lat": ll(-231.3, -151.0)},
     "before": "楔顶 median −0.003、≤0.03 26.8%、>0.05 247 顶点（max +0.545）",
     "after": "顶点对路：n=1741，min −0.023 / median −0.020 / max +0.030，≤0.03 **100%**，>0.05 **0**；顶点范围 −2.850..−0.500（去 clamp）；面板重心：n=629（139 面在路外），median −0.020，≤0.03 89.7%，max **+0.026**，>0.05 0，<−0.05 4（min −0.068）；板底/柱底 −2.75/−3.20 不变",
     "note": "渲染 after_m08_slab.png 白面消除；板下水格 1 m 锯齿仍在（外观）", "confidence": "高", "fix": "—", "action": "关闭"}
]

final_chain = [
    {"stage": "原始（snapshot/original）", "sha256": "7475AB4995B9B8AD09EACAC681FC5F695CA45379581753B8C36DFE693795093E"},
    {"stage": "fix/ step01..step19 → snapshot baseline（step19）", "sha256": "635450CFBE28712EFD8B0CB236B5767450703AE9DC45A470D1560F905009D4BA"},
    {"stage": "fix_iter4/final_all_fixes_iter4.blend（9 步）", "sha256": "B0F113C6EC0970FA0CC0A9281B06D24EB98A05FDFFB33F8A545EED87C75EBE2B"},
    {"stage": "fix_iter6/final_all_fixes_iter6.blend（7 步）", "sha256": "29B23E5BBC7C6A8C9FFEF396F5E299B56BD78A2C659890AD260AD3C9E0C900AA"},
    {"stage": "fix_iter8/final_all_fixes_iter8.blend（2 步）", "sha256": "FBB98BE2B0407211392286ED81E2BAF9E8F1C2A5D32FE8B7DF7B7061C8630504"},
    {"stage": "fix_iter10/final_all_fixes_iter10.blend（2 步）", "sha256": "A2EAC587EF1FF125B0A2AB9D4951B5FCC8ECB17ED72AADA80DD343A8B1643C55"},
    {"stage": "fix_iter12/final_all_fixes_iter12.blend（2 步）← 当前最佳", "sha256": "04CC870B7F69A0BEC786A77AB5B7A58A4C0FF65A0A4F82D53E21C4320D3523B1"},
]

closing = {
    "closed_total_approx": 41,
    "breakdown": [
        {"round": "轮1–3 对齐 F01–F12", "closed": 12, "note": "F13 另计（接受）"},
        {"round": "轮1–3 回归 RG01–RG07", "closed": 7, "note": "RG02/RG07 于 iter4 修（N08/N09）；RG08 信息"},
        {"round": "轮1–3 新发现 NF01", "closed": 1, "note": "iter4 N04 修；NF02→N10 待拍板；NF03 接受；NF04/NF05 信息"},
        {"round": "iter4 清单 N01–N09", "closed": 9, "note": "N10 待拍板；N11–N13 接受/低"},
        {"round": "iter6 清单 M 项（含轻量）", "closed": 9, "note": "M02/M03/M06/M07/M08/M11 + M13/M14/M15；M01/M04/M05/M09/M10 接受；M12 部分（4 栋平移）"},
        {"round": "iter7 R01/R02 → iter8", "closed": 1, "note": "R02 解决；R01 基本解决（后续 M02/M08 板顶再修）"},
        {"round": "iter9/11 M02/M08 板顶 → iter10 → iter12", "closed": 2, "note": "iter10 去掉板顶悬差（部分，局部穿入）；iter12 精确三角插值后 M02/M08 均 100% 顶点 ≤0.03、max +0.024/+0.030"},
    ],
    "accepted": ["F13 E4 西斜翼形体", "R01 2.9 m²", "NF03 5.94 m²", "M01/M04/M05 标高表点（影像为准）", "M09 陡坎",
                 "M10 岸线度量伪差", "N11 图书中心 0.919 / 入口 0.93", "N12 E4 斜翼（=F13）", "N13 残差", "27 Dining#2 / 21N#7 形体差", "J1 立面（照片对应未确认）", "1 m 水格锯齿（外观）"],
    "pending": ["N10 = NF02：F16 南墙断头路 98.5 m²（A 删 10 min / B 东侧绕 ~100 m², 1 h）"],
    "partial": ["1 m 水格锯齿（外观，P2，可接受）", "边界/路面外楔面节点无路可对（设计允许）"]
}

out = {"meta": {"final": "fix_iter12/final_all_fixes_iter12.blend", "sha256": "04CC870B7F69A0BEC786A77AB5B7A58A4C0FF65A0A4F82D53E21C4320D3523B1",
                "sha_equals_step02": True, "baseline_iter10": "A2EAC587EF1FF125B0A2AB9D4951B5FCC8ECB17ED72AADA80DD343A8B1643C55",
                "baseline_iter8": "FBB98BE2B0407211392286ED81E2BAF9E8F1C2A5D32FE8B7DF7B7061C8630504",
                "snapshot": "635450CFBE28712EFD8B0CB236B5767450703AE9DC45A470D1560F905009D4BA", "snapshot_unchanged": True, "date": "2026-12-19"},
       "items": items, "final_chain": final_chain, "closing": closing,
       "checks": {"wedge_exact": WE, "wedge_centroid": WC, "new_geom": CK["new_geom"], "zero_area": CK["zero_area"],
                  "streets_area": R["03 Streets and paths"]["area_m2"], "streets_blwater": R["03 Streets and paths"]["water_blend_m2"],
                  "streets_osmw": R["03 Streets and paths"]["water_osm_m2"], "streets_bldg": R["03 Streets and paths"]["bldg_blend_m2"],
                  "terrain": TA["summary"], "b22": [e["step_m"] for e in v[22]["ends"]], "b24": [(e["step_m"], e["end_face_road_cov"]) for e in v[24]["ends"]]},
       "chain_steps": CH["steps"], "g_group_untouched": CH["g_group_untouched"], "counts": CH["counts"]["final"]}
json.dump(out, open(os.path.join(ROOT, "iter13.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote iter13.json")

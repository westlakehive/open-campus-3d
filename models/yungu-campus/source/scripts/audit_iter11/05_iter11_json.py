# -*- coding: utf-8 -*-
import json, os, sys
sys.path.insert(0, r"G:\workplace\westlake\yungu_blend_project\audit_iter11\scripts")
from geo_common import fit_affine, blend_to_lonlat
ROOT = r"G:\workplace\westlake\yungu_blend_project\audit_iter11"
D = os.path.join(ROOT, "data")
CK = json.load(open(os.path.join(D, "iter11_checks.json"), encoding="utf-8"))
WE = json.load(open(os.path.join(D, "wedge_exact.json"), encoding="utf-8"))
CH = json.load(open(os.path.join(D, "chain_diff.json"), encoding="utf-8"))
TA = json.load(open(os.path.join(D, "terrain_audit.json"), encoding="utf-8"))
R = json.load(open(os.path.join(D, "metrics_roads.json"), encoding="utf-8"))["objects"]
fit = fit_affine()


def ll(x, y):
    lo, la = blend_to_lonlat(x, y, fit)
    return [round(float(lo), 6), round(float(la), 6)]


items = [
    {"id": "M02", "status": "部分（板顶对路 median −0.02，但局部高出）", "object": "03 Streets and paths / M02 石板楔形",
     "position": {"blend": [-174.1, -234.2], "lon_lat": ll(-174.1, -234.2)},
     "before": "平顶 −1.09（红道 −0.65..−1.00，缝 0.09–0.44）",
     "after": "楔形顶 −1.04..−0.29（节点 = 红道 ztop −0.02）；median −0.020；72.6% 顶点差 ≤0.03 m；48 顶点高出路面 >0.05（最大 +0.142 @(−176.62,−232.4)）；18 顶点低于 −0.05（最大 −0.084）",
     "note": "板底 −1.59 / 柱底 −3.20 不变；渲染 after_m02_slab.png 可见白色楔面在红道路面上露出斑块",
     "confidence": "高", "fix": "楔面节点取 min(路面 z −0.02)（含路面边缘/跨三角正确插值），或整体再降 0.05–0.15 m 并在边界加裙边", "action": "P2 可修"},
    {"id": "M08", "status": "部分（低端 clamp 穿入路面）", "object": "03 Streets and paths / M08 石板楔形",
     "position": {"blend": [-231.3, -151.0], "lon_lat": ll(-231.3, -151.0)},
     "before": "平顶 −2.25（沥青 −0.76..−2.80，缝 0–1.49）",
     "after": "楔形顶 −2.25..−0.50（节点 = 沥青 ztop −0.02，< −2.25 处 clamp −2.25）；median −0.003；仅 26.8% 顶点差 ≤0.03；247 顶点高出 >0.05（最大 +0.545 @(−230.21,−145.8)）；177 顶点低于 −0.05（最大 −0.293）",
     "note": "根因：路面在低端实际低到 −2.80（不是 −2.25），clamp 使石板顶高出路面 → 白色石面在沥青上成片露出（after_m08_slab.png）；板底 −2.75 / 柱底 −3.20 不变",
     "confidence": "高", "fix": "取消 −2.25 clamp，楔面节点一律取路面 z −0.02（低端随之到 −2.82）", "action": "P2 可修"},
    {"id": "MISC", "status": "未做（接受/低优先）", "object": "水格锯齿 / Dining#2 / 21N#7 / R03 / N10 / N11 / N12 / R01 2.9 / NF03 / J1",
     "position": {"blend": [-300.2, 186.7], "lon_lat": ll(-300.2, 186.7)},
     "before": "—", "after": "水格 1 m 锯齿未平滑；Dining#2 0.520、21N#7 0.524 按形体差；其余未动", "note": "均低优先/待拍板",
     "confidence": "高", "fix": "—", "action": "接受/低优先"}
]

final_chain = [
    {"stage": "原始（snapshot/original）", "sha256": "7475AB4995B9B8AD09EACAC681FC5F695CA45379581753B8C36DFE693795093E"},
    {"stage": "修复链 fix/ step01..step19 → snapshot baseline step19", "sha256": "635450CFBE28712EFD8B0CB236B5767450703AE9DC45A470D1560F905009D4BA"},
    {"stage": "fix_iter4（iter4 修复：N01–N09，9 步）final_all_fixes_iter4.blend", "sha256": "B0F113C6EC0970FA0CC0A9281B06D24EB98A05FDFFB33F8A545EED87C75EBE2B"},
    {"stage": "fix_iter6（iter6 修复：M 项+法线/立面，7 步）final_all_fixes_iter6.blend", "sha256": "29B23E5BBC7C6A8C9FFEF396F5E299B56BD78A2C659890AD260AD3C9E0C900AA"},
    {"stage": "fix_iter8（R01 水/板柱 + R02 H1，2 步）final_all_fixes_iter8.blend", "sha256": "FBB98BE2B0407211392286ED81E2BAF9E8F1C2A5D32FE8B7DF7B7061C8630504"},
    {"stage": "fix_iter10（M02/M08 板顶楔形，2 步）final_all_fixes_iter10.blend ← **当前最佳**", "sha256": "A2EAC587EF1FF125B0A2AB9D4951B5FCC8ECB17ED72AADA80DD343A8B1643C55"},
]

closing = {
    "closed_total_approx": 39,
    "breakdown": [
        {"round": "轮1–3 对齐 F01–F12", "closed": 12, "accepted": 0, "note": "F13 另计"},
        {"round": "轮1–3 回归 RG01–RG07", "closed": 7, "accepted": 0, "note": "RG02/RG07 于 iter4 修（N08/N09）；RG08 信息"},
        {"round": "轮1–3 新发现 NF01", "closed": 1, "accepted": 0, "note": "iter4 N04 修；NF02→N10 待拍板；NF03 接受；NF04/NF05 信息"},
        {"round": "iter4 清单 N01–N09", "closed": 9, "accepted": 0, "note": "N10 待拍板；N11–N13 接受/低"},
        {"round": "iter6 清单 M 项（含轻量）", "closed": 9, "accepted": 5, "note": "M02/M03/M06/M07/M08/M11 + M13/M14/M15（轻量）；M01/M04/M05/M09/M10 接受；M12 部分（4 平移）"},
        {"round": "iter7 R01/R02 → iter8", "closed": 1, "accepted": 0, "note": "R02 解决；R01 基本解决（2 小残）"},
        {"round": "iter9/iter10 板顶楔形", "closed": 0, "accepted": 0, "note": "部分：median −0.02，但 M02 +0.142 / M08 +0.545 穿入路面；水格锯齿未平滑"},
    ],
    "accepted": ["F13 E4 西斜翼形体", "R01 2.9 m²", "NF03 5.94 m²", "M01/M04/M05 标高表点（影像为准）", "M09 陡坎",
                 "M10 岸线度量伪差", "N11 图书中心 0.919 / 入口 0.93", "N12 E4 斜翼（=F13）", "N13 残差", "27 Dining#2 / 21N#7 形体差", "J1 立面（照片对应未确认）", "1 m 水格锯齿（外观）"],
    "pending": ["N10 = NF02：F16 南墙断头路 98.5 m²（A 删 10 min / B 东侧绕 ~100 m², 1 h）"],
    "partial": ["M02/M08 板顶楔形局部穿入路面（P2）", "水格锯齿（P2 外观）"],
}

out = {"meta": {"final": "fix_iter10/final_all_fixes_iter10.blend", "sha256": "A2EAC587EF1FF125B0A2AB9D4951B5FCC8ECB17ED72AADA80DD343A8B1643C55",
                "sha_equals_step02": True, "baseline_iter8": "FBB98BE2B0407211392286ED81E2BAF9E8F1C2A5D32FE8B7DF7B7061C8630504",
                "baseline_iter6": "29B23E5BBC7C6A8C9FFEF396F5E299B56BD78A2C659890AD260AD3C9E0C900AA",
                "snapshot": "635450CFBE28712EFD8B0CB236B5767450703AE9DC45A470D1560F905009D4BA", "snapshot_unchanged": True, "date": "2026-12-19"},
       "items": items, "final_chain": final_chain, "closing": closing,
       "checks": {"new_geom": CK["new_geom"], "M02": CK.get("M02_new"), "M08": CK.get("M08_new"),
                  "zero_area": CK["zero_area"], "wedge_exact": WE,
                  "streets_area": R["03 Streets and paths"]["area_m2"], "streets_blwater": R["03 Streets and paths"]["water_blend_m2"],
                  "streets_osmw": R["03 Streets and paths"]["water_osm_m2"], "streets_bldg": R["03 Streets and paths"]["bldg_blend_m2"],
                  "road_water_union": 95.2, "terrain": TA["summary"]},
       "chain_steps": CH["steps"], "g_group_untouched": CH["g_group_untouched"], "counts": CH["counts"]["final"]}
json.dump(out, open(os.path.join(ROOT, "iter11.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote iter11.json")

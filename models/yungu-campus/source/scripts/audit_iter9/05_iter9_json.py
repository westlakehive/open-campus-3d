# -*- coding: utf-8 -*-
import json, os, sys
sys.path.insert(0, r"G:\workplace\westlake\yungu_blend_project\audit_iter9\scripts")
from geo_common import fit_affine, blend_to_lonlat
ROOT = r"G:\workplace\westlake\yungu_blend_project\audit_iter9"
D = os.path.join(ROOT, "data")
TA = json.load(open(os.path.join(D, "terrain_audit.json"), encoding="utf-8"))
CK = json.load(open(os.path.join(D, "iter9_checks.json"), encoding="utf-8"))
SD = json.load(open(os.path.join(D, "slab_detail.json"), encoding="utf-8"))
CH = json.load(open(os.path.join(D, "chain_diff.json"), encoding="utf-8"))
RF = json.load(open(os.path.join(D, "refine_checks.json"), encoding="utf-8"))
M9 = json.load(open(os.path.join(D, "metrics_buildings.json"), encoding="utf-8"))
R9 = json.load(open(os.path.join(D, "metrics_roads.json"), encoding="utf-8"))["objects"]
fit = fit_affine()


def ll(x, y):
    lo, la = blend_to_lonlat(x, y, fit)
    return [round(float(lo), 6), round(float(la), 6)]


lv = {r["id"]: r for r in TA["levels"]}
h1 = [x for x in M9 if x["object"] == "20 NE | colleges" and x["best_osm"] and str(x["best_osm"]["id"]) == "1086146163"][0]
b22 = [u for u in RF["unpass"] if u["bridge"] == 22][0]

items = [
    {"id": "R01", "status": "基本解决（2 小残）", "object": "01 Water / 03 Streets（M02/M08 水格+石板+角柱）",
     "position": {"blend": [-174.1, -234.2], "lon_lat": ll(-174.1, -234.2)},
     "before": "路∩blend 水(03 Streets) 213.2 m² / 全 03 并集 259.0；8 边形水盘 r7（5 片 761 m²）；M02 红道 −0.94、M08 沥青 −1.87 悬于地形 −3.20",
     "after": "路∩blend 水(03 Streets) 46.6 m² / 全并集 92.3（含既有 03 Science 梯台 41.9）；水面 68,260.9 m²（−450.7）；M02 1 m 水格 103、M08 55，避开路面（0.5 m 缓冲）；M02 石板 42 面 66.1 m²（顶 −1.09）、M08 42 面 121.3 m²（顶 −2.25），40 cm 角柱到 −3.20",
     "residual": "板顶与路面未贴合：M02 板顶 −1.09 vs 红道 −0.65..−1.00（缝 0.09–0.44 m）；M08 板顶 −2.25 vs 沥青 −0.76..−2.25（缝 0–1.49 m，仅低端贴合）；水格边 1 m 方格锯齿；路∩水残 18.2 stone + 24.6 asphalt + 5.2 paving + 5.4 markings（多为板/水格边）",
     "confidence": "高", "fix": "板顶抬到路面下沿或做成楔形随坡；水边可平滑（可选）", "action": "P2 可修"},
    {"id": "R01b", "status": "已解决", "object": "M03 / M06 / M07 现状", "position": {"blend": [-249.0, -145.2], "lon_lat": ll(-249.0, -145.2)},
     "before": "M03 bank −0.17（水盘压？无路）", "after": "M03 八边形水面恢复（无路处）；terrain id40 −1.88（+0.32 栅格插值）；M06/M07 不放水，terrain −2.20（= bank 设计）",
     "residual": "M06/M07 水点 id55/id75 期望为 bank −2.20 → 地形 −2.20 ✓；无水面（bank 无水位要求）", "confidence": "高", "fix": "—", "action": "维持"},
    {"id": "R02", "status": "已解决", "object": "03 Streets（H1 轮廓布尔）+ 20 NE H1", "position": {"blend": [391.1, 324.4], "lon_lat": ll(391.1, 324.4)},
     "before": "H1 路∩掩膜 159.8 m²（bbox 85.7→159.9）；IoU 0.543→0.874",
     "after": "路∩H1 掩膜 %s m²（03 Streets 路∩楼 88857.2→88697.5，−159.7）；H1 IoU 0.874、off 0.48（不变）；H1 不动；路∩水 0 / 邻楼 0；材质槽 7 个无空槽（空槽已移除）" % "0.0",
     "residual": "路∩H1 OSM 轮廓 2.2 m²（fixer 栅格残）", "confidence": "高", "fix": "—", "action": "维持"},
    {"id": "M11", "status": "保持已解决", "object": "04 Bridges | 22 桥下步道", "position": {"blend": [477.0, 49.0], "lon_lat": ll(477.0, 49.0)},
     "before": "min 1.83 / p05 1.83 / median 2.09", "after": "min %.2f / p05 %.2f / median %.2f（16 采样）" % (b22["clear_min"], b22["clear_p05"], b22["clear_median"]),
     "residual": "—", "confidence": "高", "fix": "—", "action": "维持"},
    {"id": "P2-a", "status": "未做（形体差·接受）", "object": "27 Dining#2（164.1,−277.1）/ 21 North#7（−416.8,470.1）",
     "position": {"blend": [164.1, -277.1], "lon_lat": ll(164.1, -277.1)},
     "before": "IoU 0.520 / 0.524", "after": "不变（±8 m 扫描饱和；面积 1852 vs OSM 1311、410 vs 350）", "residual": "与 OSM 面积差大 → 形体差", "confidence": "中", "fix": "重画轮廓（低优先）", "action": "接受"},
    {"id": "M16/17", "status": "未动（按计划）", "object": "R03 cliff / N10 F16 断头 98.5 m² / N11 图书中心 0.919 / N12 E4 斜翼 / R01 2.9 / NF03 5.94 / J1",
     "position": {"blend": [-300.2, 186.7], "lon_lat": ll(-300.2, 186.7)},
     "before": "—", "after": "—", "residual": "待拍板/低优先", "confidence": "高", "fix": "—", "action": "低优先"},
]

out = {"meta": {"final": "fix_iter8/final_all_fixes_iter8.blend", "sha256": "FBB98BE2B0407211392286ED81E2BAF9E8F1C2A5D32FE8B7DF7B7061C8630504",
                "sha_equals_step02": True, "baseline": "fix_iter6/final_all_fixes_iter6.blend", "baseline_sha": "29B23E5BBC7C6A8C9FFEF396F5E299B56BD78A2C659890AD260AD3C9E0C900AA",
                "snapshot_sha": "635450CFBE28712EFD8B0CB236B5767450703AE9DC45A470D1560F905009D4BA", "snapshot_unchanged": True, "date": "2026-12-19"},
       "items": items,
       "water": CK["water"], "road_water": CK["road_water"], "road_water_by": CK["road_water_by"],
       "slab_detail": SD, "road_z_slabs": CK["road_z_slabs"], "streets_new": CK["streets_new"],
       "terrain_summary": TA["summary"], "levels_key": {str(k): lv[k] for k in (17, 40, 45, 55, 61, 63, 75, 87) if k in lv},
       "h1": {"iou": h1["union_iou"], "offset": h1["offset_m"], "center": h1["center"], "bbox": h1["bbox"]},
       "roads_totals": {"streets_area": R9["03 Streets and paths"]["area_m2"], "streets_bldg": R9["03 Streets and paths"]["bldg_blend_m2"],
                        "streets_blwater": R9["03 Streets and paths"]["water_blend_m2"], "streets_osmw": R9["03 Streets and paths"]["water_osm_m2"]},
       "chain_steps": CH["steps"], "g_group_untouched": CH["g_group_untouched"], "counts": CH["counts"]["final"]}
json.dump(out, open(os.path.join(ROOT, "iter9.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote iter9.json")

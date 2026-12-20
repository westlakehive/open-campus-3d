# -*- coding: utf-8 -*-
import json, os
ROOT = r"G:\workplace\westlake\yungu_blend_project\audit_iter17"
D = os.path.join(ROOT, "data")
BM = json.load(open(os.path.join(D, "bmesh_check.json"), encoding="utf-8"))
TT = json.load(open(os.path.join(D, "iter15_terrain.json"), encoding="utf-8"))
TA = json.load(open(os.path.join(D, "terrain_audit.json"), encoding="utf-8"))
R = json.load(open(os.path.join(D, "metrics_roads.json"), encoding="utf-8"))["objects"]["03 Streets and paths"]
V = json.load(open(os.path.join(D, "vertical_audit.json"), encoding="utf-8"))

TINY = {"area": 0.0, "verts": [[-148.39, 237.7, -2.55], [-149.235, 236.85, -2.565], [-150.08, 236.0, -2.58]], "bmesh_lt1e-9": BM["final"]["degen_lt1e-9"], "bmesh_lt1e-6": BM["final"]["degen_lt1e-6"]}
items = [
    {"id": "RES", "status": "基本关闭（剩 1 个共线三角，P2）", "object": "02 Terrain 零面积三角",
     "before": {"bmesh_lt1e-9": BM["baseline_iter14"]["degen_lt1e-9"], "bmesh_lt1e-6": BM["baseline_iter14"]["degen_lt1e-6"], "numpy_lt1e-9": 7, "numpy_lt1e-6": 17, "verts": 109747, "tris": 214753},
     "after": {"bmesh_lt1e-9": BM["final"]["degen_lt1e-9"], "bmesh_lt1e-6": BM["final"]["degen_lt1e-6"], "numpy_lt1e-9": 0, "numpy_lt1e-6": 0, "min_area": 0.0000042, "numpy_lt1e-5": 4, "verts": 109729, "tris": 214717, "edges": 324475},
     "note": "剩 1 个共线三角（bmesh 面积 0.0；三点 (−148.39,237.7,−2.55)/(−149.235,236.85,−2.565)/(−150.08,236.0,−2.58)）；numpy 导出口径 0（min 4.2e-6）；非流形 4799 = 边界边 4799（不变）、wire 0；zmin −3.21 / zmax 1.91；顶点相对 iter14 位移 0（仅删 18 顶点并重三角化 36 面）"},
    {"id": "X01/X02", "status": "保持已解决", "object": "02 Terrain 岸坡锯齿（桥 15 东端 / 岛区）",
     "before": {"b15_near_teeth": 115, "island_teeth": 518},
     "after": {"b15_near_teeth": 0, "island_teeth": 7, "island_teeth_area": 15.5, "note": "岛区 zr>0.8 由 0→7：全为 0.81–0.82 m 的边缘坡面三角（≥0.8 阈值抖动；位置 (−136,229)/(−26,321)/(−193,187)，非原 1.5 m 锯齿）；b15 周边仍 0"},
     "note": "全局 teeth 7286→7293（+7）"},
]

chain = [
    {"stage": "原始（snapshot/original）", "sha256": "7475AB4995B9B8AD09EACAC681FC5F695CA45379581753B8C36DFE693795093E"},
    {"stage": "fix/ step01..step19 → snapshot baseline（step19）", "sha256": "635450CFBE28712EFD8B0CB236B5767450703AE9DC45A470D1560F905009D4BA"},
    {"stage": "fix_iter4/final_all_fixes_iter4.blend（9 步）", "sha256": "B0F113C6EC0970FA0CC0A9281B06D24EB98A05FDFFB33F8A545EED87C75EBE2B"},
    {"stage": "fix_iter6/final_all_fixes_iter6.blend（7 步）", "sha256": "29B23E5BBC7C6A8C9FFEF396F5E299B56BD78A2C659890AD260AD3C9E0C900AA"},
    {"stage": "fix_iter8/final_all_fixes_iter8.blend（2 步）", "sha256": "FBB98BE2B0407211392286ED81E2BAF9E8F1C2A5D32FE8B7DF7B7061C8630504"},
    {"stage": "fix_iter10/final_all_fixes_iter10.blend（2 步）", "sha256": "A2EAC587EF1FF125B0A2AB9D4951B5FCC8ECB17ED72AADA80DD343A8B1643C55"},
    {"stage": "fix_iter12/final_all_fixes_iter12.blend（2 步）", "sha256": "04CC870B7F69A0BEC786A77AB5B7A58A4C0FF65A0A4F82D53E21C4320D3523B1"},
    {"stage": "fix_iter14/final_all_fixes_iter14.blend（1 步 X01/X02）", "sha256": "0AD73A3848843A1A9FF9B4FA51CAC46F74C4E1D50FDC2960584B97686E1CEC38"},
    {"stage": "fix_iter16/final_all_fixes_iter16.blend（1 步 零面积清理）← 当前最佳", "sha256": "DB0C1F8A29E5A0F8D6A08070F876BFB1FAFA248B3DBCB7261E046AF50E04B403"},
]

closing = {"closed_total_approx": 43, "accepted": 12, "pending": 0,
           "pending_note": "N10 = 用户决定保留·观察（F16 南墙断头路 98.5 m²）",
           "residual": ["X06 1 m 水格锯齿（外观，接受）", "RES 剩 1 个共线三角（bmesh 面积 0；P2 可删）"]}

out = {"meta": {"final": "fix_iter16/final_all_fixes_iter16.blend", "sha256": "DB0C1F8A29E5A0F8D6A08070F876BFB1FAFA248B3DBCB7261E046AF50E04B403",
                "baseline_iter14": "0AD73A3848843A1A9FF9B4FA51CAC46F74C4E1D50FDC2960584B97686E1CEC38",
                "baseline_iter12": "04CC870B7F69A0BEC786A77AB5B7A58A4C0FF65A0A4F82D53E21C4320D3523B1",
                "snapshot": "635450CFBE28712EFD8B0CB236B5767450703AE9DC45A470D1560F905009D4BA", "snapshot_unchanged": True, "date": "2026-12-19"},
       "items": items, "tiny_face": TINY, "bmesh": BM, "terrain": TT,
       "terrain_levels": TA["summary"], "roads": {k: R[k] for k in ("area_m2", "water_blend_m2", "water_osm_m2", "bldg_blend_m2")},
       "bridges_out_of_tol": [[b["bridge"], e["end"], round(e["step_m"], 3), round(e["end_face_road_cov"], 2)] for b in V for e in b["ends"] if abs(e["step_m"]) > 0.06 or e["end_face_road_cov"] < 0.9],
       "chain": chain, "closing": closing}
json.dump(out, open(os.path.join(ROOT, "iter17.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote iter17.json")

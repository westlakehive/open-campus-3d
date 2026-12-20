# -*- coding: utf-8 -*-
import json, os
from PIL import Image, ImageDraw

ROOT = r"G:\workplace\westlake\yungu_blend_project\audit_iter18"
D = os.path.join(ROOT, "data"); O = os.path.join(ROOT, "overlays")
bp = json.load(open(os.path.join(D, "bridge_penetration.json"), encoding="utf-8"))
det = json.load(open(os.path.join(D, "b15_b24_detail.json"), encoding="utf-8"))
folds = json.load(open(os.path.join(D, "road_folds.json"), encoding="utf-8"))
pen = {r["bridge"]: r for r in bp}

items = [
    {"id": "Y01", "priority": "P1", "confidence": "高", "object": "04 Bridges | 15 西端 + 02 Terrain（图书馆北岛岸坡）",
     "pos": {"blend": [-129.4, 273.9]},
     "what": "桥西端 A(−131.1, 275.6) 处地形（草坡）在桥面投影内高出桥面：9.1 m²，最高 +0.42 m（地形 −1.23 vs 桥面 −1.65；promenade −1.646）；范围 (−130.9..−127.9, 271.9..275.9) → 桥端嵌入岸坡/草坡压住桥面西北角",
     "ref": "附图7 河道驳岸 + 护岸断面（岸坡应连续下到水位/挡墙，不应高出桥面）；照片 18_水环与滨水空间",
     "cause": "西端岸坡地形（−1.23）未随桥头切片下压；iter15 X01/X02 只消除了锯齿（z-range），未改这一处绝对高程",
     "fix": "在桥 15 西端 footprint 内（外扩 0.5 m）把地形压到 ≤ −1.70（与 promenade −1.71 衔接），或该端桥面抬 0.42 m 齐岸；修后同机位复核",
     "evidence": ["b15_b24_detail.json b15", "overlays/b15_west_end_eyelevel.png", "overlays/b15_east_after_eyelevel.png"]},
    {"id": "Y02", "priority": "P1", "confidence": "高", "object": "03 Streets and paths（桥 24 东引道）",
     "pos": {"blend": [204.3, -241.0]},
     "what": "东引道纵坡折痕：y=−241 时 x 203.5=0.42 → x 204.0=0.499（+0.08 凸点）→ x 204.5=0.345 → x 205.0=0.235（1 m 内 −0.264 m，约 26% 局部）；x=204 同位置 y −238=0.263 / y −244=0.577（无凸点）→ 横断面中部鼓起（褶皱）；设计东引道 0.657→0.08、约 6.5%",
     "ref": "附图5 竖向（道路 ≤ 6–8%）；iter4 N01 东引道 6.5% 设计",
     "cause": "iter4 step01 抬/降东引道时 0.657→0.08 在 x 203.13 处与现状路搭接的节点未平顺（x=204 中线节点高 0.08）",
     "fix": "重排 x 203.4..206.0 段纵坡节点（单调下降，x 204 ≤ 0.42），并统一 y 向横断面；验收 0.5 m 步距 |Δz| ≤ 0.045（6.5%×0.5 m+0.01）",
     "evidence": ["b15_b24_detail.json b24_profile_east_y-241", "overlays/b24_east_approach_eyelevel.png"]},
    {"id": "Y03", "priority": "P2", "confidence": "中", "object": "03 Streets / 桥 09 西引道（−286..−278, −114..−116）",
     "pos": {"blend": [-282.0, -114.0]},
     "what": "路面 z-top 阶跃簇：|Δz|>0.09/0.25 m 共 ~20 m²（簇 (−286,−114) 6.9 m² max 0.83、(−282,−114) 6.7 max 0.93、(−278,−114) 6.4 max 0.76）；(−294..−291, −116.6) 路面 z 0.113–0.12 后到桥头无路面；疑似引道/岸坡交接断差",
     "ref": "附图5/附图7；照片 18 水环", "cause": "待确认（可能为引道端与桥头板/岸坡的搭接）",
     "fix": "目视确认后：把引道端与桥头板 z 连续（0.5 m 内 ≤0.05 m）", "evidence": ["road_folds.json steps", "road_folds.json objects"]},
    {"id": "Y04", "priority": "P2", "confidence": "中", "object": "03 Streets / Library promenade / Science terraces / South / markings 铺装",
     "pos": {"blend": [-80.0, 248.0]},
     "what": "长条 sliver（边比 >18）：Streets 6,582 面、Library promenade 401、Science 260、South 64、markings 513；朝下铺装面：Streets 30 / Library 84 / Science 96 / South 44；z-top 阶跃簇 20,896 格（1,306 m²）|Δz|>0.09/0.25 m（含设计台阶/坡道）；top 簇 (−438,−90) 9.9 m² max 0.16、(−234,−162..−166) ~0.96、(−138,286) 0.6 等",
     "ref": "附图5 道路纵坡 ≤ 8%；台阶除外", "cause": "台阶踏步/板边细分为高长宽比三角；部分混合着桥头搭接",
     "fix": "多为设计台阶（踏步 sliver 正常）；建议只处理非台阶处的阶跃簇（Y02/Y03 已列）；其余可接受", "evidence": ["road_folds.json slivers/normals/steps"]},
    {"id": "Y05", "priority": "info", "confidence": "高", "object": "桥 24 西引道（x 167.5..169.5, y −241）",
     "pos": {"blend": [168.8, -241.0]},
     "what": "小凹：x 167.5=0.51、168.0=0.51、168.5=0.50、169.0=0.50、169.5=0.52 → 0.02–0.05 m 的下凹（轻微）",
     "ref": "附图5", "cause": "抬路搭接处", "fix": "可顺手抹平（≤0.03 m 误差）", "evidence": ["b15_b24_detail.json b24_profile_west_y-241"]},
    {"id": "Y06", "priority": "info", "confidence": "高", "object": "桥 15 东端（iter15 修复后复核）",
     "pos": {"blend": [-107.9, 276.6]},
     "what": "东端正常：zr>0.8 三角 0、step −0.004、cov 1.0；地形锯齿已消", "ref": "iter15 对比图", "cause": "—", "fix": "—", "evidence": ["overlays/b15_east_after_eyelevel.png"]},
]

# bridges interpenetration summary (24)
inter = []
for i in range(1, 25):
    r = pen.get(i, {})
    inter.append({"bridge": i, "deck": r.get("deck_z"), "T_max_in_footprint": r.get("T_max"), "T_gt_deck_m2": r.get("T_gt_deck_m2"),
                  "T_gt_deck_max": r.get("T_gt_deck_max_over"), "span_terrain_above_soffit_m2": r.get("span_pen_m2"), "abutment_end_deck_minus_T_max": r.get("end_zone_deck_minus_T_max")})

# profile chart (b24 east at 3 y rows)
px_ = []; 
RZ = __import__("numpy").load(os.path.join(D, "streets_ztop_iter18.npy"))
import numpy as _np
RES = 0.25; GX0 = -490.0; GY1 = 530.0
def q(x, y):
    ix = int((x - GX0) / RES); iy = int((GY1 - y) / RES); v = float(RZ[iy, ix]); return None if v < -100 else round(v, 3)
W, H = 1000, 360
img = Image.new("RGB", (W, H), (20, 20, 20)); d = ImageDraw.Draw(img)
xs = list(_np.arange(202.5, 210.0, 0.25))
def to_px(x, z):
    return 60 + (x - 202.5) * (W - 120) / 7.5, H - 50 - (z - 0.0) * (H - 110) / 0.7
for j, (y, col) in enumerate(((-238.0, (255, 180, 60)), (-241.0, (255, 60, 60)), (-244.0, (120, 200, 255)))):
    pts = [(x, q(x, y)) for x in xs]
    pts = [(x, z) for x, z in pts if z is not None]
    d.line([to_px(x, z) for x, z in pts], fill=col, width=3)
    d.text((20, 20 + j * 18), "y=%.0f %s" % (y, "red" if y == -241 else ("yellow" if y == -238 else "blue")), fill=col)
d.line([(60, H - 50), (W - 60, H - 50)], fill=(200, 200, 200), width=1); d.line([(60, 60), (60, H - 50)], fill=(200, 200, 200), width=1)
d.text((60, H - 40), "x 202.5 .. 210.0 m (bridge 24 east approach, z 0..0.7)", fill=(220, 220, 220))
for zt in (0.0, 0.2, 0.4, 0.6):
    yy = to_px(202.5, zt)[1]; d.text((20, yy - 6), "%.1f" % zt, fill=(180, 180, 180))
img.save(os.path.join(O, "profile_b24_east.png"))

doc = {"meta": {"blend": "fix_iter16/final_all_fixes_iter16.blend", "sha256": "DB0C1F8A29E5A0F8D6A08070F876BFB1FAFA248B3DBCB7261E046AF50E04B403",
                "snapshot": "635450CFBE28712EFD8B0CB236B5767450703AE9DC45A470D1560F905009D4BA", "snapshot_unchanged": True,
                "iter14_sha": "0AD73A3848843A1A9FF9B4FA51CAC46F74C4E1D50FDC2960584B97686E1CEC38", "date": "2026-12-19"},
       "items": items, "bridge_penetration": inter,
       "b15_detail": det.get("b15"), "b24_detail": det.get("b24"),
       "profiles": {k: det[k] for k in ("b24_profile_west_y-241", "b24_profile_east_y-241")},
       "folds": {"objects": folds["objects"], "top_steps": folds["steps"][:10]}}
json.dump(doc, open(os.path.join(ROOT, "iter18.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote iter18.json")

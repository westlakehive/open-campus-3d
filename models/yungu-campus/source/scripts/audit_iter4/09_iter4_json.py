# -*- coding: utf-8 -*-
"""Assemble audit_iter4/iter4.json + iter4_report.md + overlays/index.md."""
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw

ROOT = r"G:\workplace\westlake\yungu_blend_project"
D = os.path.join(ROOT, "audit_iter4", "data")
O = os.path.join(ROOT, "audit_iter4", "overlays")

V = json.load(open(os.path.join(D, "vertical_audit.json"), encoding="utf-8"))
ORI = json.load(open(os.path.join(D, "deck_orientation.json"), encoding="utf-8"))
DET = json.load(open(os.path.join(D, "detail_checks.json"), encoding="utf-8"))
M = {b["id"]: b for b in json.load(open(os.path.join(D, "metrics_bridges.json"), encoding="utf-8"))}
RD = json.load(open(os.path.join(D, "metrics_roads.json"), encoding="utf-8"))
RF = json.load(open(os.path.join(D, "metrics_roads_followup.json"), encoding="utf-8"))
BLD = json.load(open(os.path.join(D, "metrics_buildings.json"), encoding="utf-8"))

# --- comparison overlay: user screenshot vs render (side by side) ---
try:
    u = Image.open(os.path.join(ROOT, "user_screenshot_floating_bridge.png")).convert("RGB")
    r = Image.open(os.path.join(O, "render_b24_attemptB.png")).convert("RGB")
    h = 640
    u = u.resize((int(u.width * h / u.height), h), Image.LANCZOS)
    r = r.resize((int(r.width * h / r.height), h), Image.LANCZOS)
    comp = Image.new("RGB", (u.width + r.width + 8, h + 30), (20, 20, 20))
    comp.paste(u, (0, 30)); comp.paste(r, (u.width + 8, 30))
    d = ImageDraw.Draw(comp)
    d.text((8, 8), "USER SCREENSHOT (left bridge = 04 Bridges | 24, right = 05)", fill=(255, 255, 255))
    d.text((u.width + 16, 8), "BLENDER RENDER: cam (170,-265,12) -> (178,-215,1), final_all_fixes.blend", fill=(255, 255, 255))
    comp.save(os.path.join(O, "compare_user_vs_render.jpg"), quality=90)
except Exception as e:
    print("compare overlay fail", e)

# --- annotated screenshot ---
try:
    u = Image.open(os.path.join(ROOT, "user_screenshot_floating_bridge.png")).convert("RGB")
    d = ImageDraw.Draw(u)
    d.rectangle([330, 400, 640, 530], outline=(255, 0, 0), width=4)
    d.text((336, 384), "Bridge 24 (rotated 18.2deg, deck +0.17/+0.37m vs road)", fill=(255, 255, 0))
    d.rectangle([700, 380, 1000, 470], outline=(0, 200, 255), width=3)
    d.text((706, 364), "Bridge 05 (reference, aligned)", fill=(0, 255, 255))
    u.save(os.path.join(O, "user_shot_annotated.jpg"), quality=92)
except Exception as e:
    print("annot fail", e)


def f(x, n=2):
    if x is None:
        return "—"
    return ("%." + str(n) + "f") % x


rows = []
for b in V:
    e = {x["end"]: x for x in b["ends"]}
    a, bb = e["A"], e["B"]
    rows.append({"bridge": b["bridge"], "axis": b["axis"], "zmin_all": b["zmin_all"], "mid_zmin": b["mid_zmin"],
                 "endA": a, "endB": bb})

# --- leftovers ---
L = DET["leftovers"]
leftovers = [
    {"id": "F13", "item": "E4 工学院北翼西斜翼形态（直边 vs 卫星斜边）", "status": "未动/仍部分",
     "metric": "对 OSM 1044735122 中心偏 8.92 m、IoU 0.668（OSM 缺西斜翼）；卫星贴合",
     "verdict": "可接受为已知形体遗留（非位移）；如做需按卫星屋面斜边重建西端轮廓"},
    {"id": "R01", "item": "桥 14 引道河湾路带残 2.9 m² 入 OSM 水", "status": "仍在",
     "metric": "簇 2.9 m² @ (-434.2,-118.6)；全路∩OSM 水 1062.9 m²（原 1415.2）",
     "verdict": "可接受（0.25 m 栅格级）"},
    {"id": "RG02", "item": "G2 重建体西缘压路带 36.9 m²", "status": "仍在",
     "metric": "沥青 28.6 + 石缘 12.9（簇 -299.0,470.4）", "verdict": "需修（低）：G2 西缘退 0.4–0.6 m 或路缘外移"},
    {"id": "RG07", "item": "step01 河湾带压西侧住宅北缘 13.0 m²", "status": "仍在",
     "metric": "7.5 @(-417.9,-123.8) + 5.5 @(-402.4,-123.6) 沥青", "verdict": "需修（低）：路带北缘让 0.3 m"},
    {"id": "NF01", "item": "桥 04 东端面中心距路 2.06 m、端面覆盖 0.26", "status": "仍在",
     "metric": "端距 2.06 m；端面覆盖 0.26；桥-路重叠 13.9 m²", "verdict": "需修（中低）：东端引道向桥轴对中/补 1.5–2 m 路头"},
    {"id": "NF02", "item": "F16 重建后原南北向路（x≈-300）断头 98.5 m²", "status": "仍在",
     "metric": "断头段 98.5 m²（中心 -300.2,186.7，止于 F16 南墙 y≈192.7）", "verdict": "需决定（低）：保留则绕楼重排，否则删路头"},
    {"id": "NF03", "item": "桥 13 桥面投影内 red 步道边缘 5.94 m²", "status": "仍在",
     "metric": "x 362.5–364.0，y 50–53 与 y≈103；石缘 0.06 m²", "verdict": "可接受（1–1.5 m 窄带搭接）"},
]

# --- candidates next iteration ---
cands = [
    {"id": "N01", "sev": "P0", "object": "04 Bridges | 24（+03 Streets and paths）",
     "issue": "本应东西向、斜交桥台的桥在 step06 被错误整体旋转 +18.2°（现长轴 72°，与路轴 88.6° 差 16.6°，端角伸出路带 3 m）；桥面 0.657 高于西引道 0.483 / 东引道 0.29 → +0.17 / +0.37 m 台阶；白色石缘顶 0.88 → 视觉“浮空”",
     "basis": "本轮竖向/朝向审计 + 用户截图 + 原版(deg 0) vs 现版(deg 18) 桥面 asphalt 盒 + 路面 z 剖面",
     "action": "① 绕 (185.2,-241.0) 反向旋转 −18.2°（恢复原设计：长轴 E→W、端面斜交 18°）；② 引道：西端 x150–166 现有 0.03→0.46，后 4 m 续抬到 0.657；东端 x204 处 0.657 后 8–10 m 降回 0.08（约 6%）；③ 端部石缘降平或做坡道"},
    {"id": "N02", "sev": "P0", "object": "04 Bridges | 11 西端（+03 Streets and paths）",
     "issue": "桥面 0.14 vs 西岸路 −1.01（低步道）→ 1.15 m 台阶；端面覆盖 0.16；3D 渲染见西端断头、悬在草坡上",
     "basis": "vertical_audit 11/B；07_detail_checks 剖面（x −246..−240 无上层路）；render_b11_from_west.png",
     "action": "从西端上层地面（≈0.10）补一段坡道/台阶接下层红步道（−1.0），或把西端路头接回上层步道（OSM 1467716359 一系）"},
    {"id": "N03", "sev": "P1", "object": "04 Bridges | 14 南端（y≈-116）",
     "issue": "桥面 0.10 vs 南岸路 −0.45（低步道）→ 0.55 m 台阶；北端 0.02",
     "basis": "vertical_audit 14/B；render_b14_from_north.png",
     "action": "南端加 0.55 m 坡道/两步台阶接低步道（或把南端降 0.45 m）"},
    {"id": "N04", "sev": "P1", "object": "04 Bridges | 04 东端",
     "issue": "端面中心距东引道 2.06 m、端面覆盖 0.26（NF01），东端弯道收口",
     "basis": "vertical_audit 04/A cov 0.26；plan metrics endB 2.06",
     "action": "东引道向桥头对中（补 1.5–2 m 路头）或把桥东端切角吻合弯道"},
    {"id": "N05", "sev": "P1", "object": "04 Bridges | 03 两端",
     "issue": "桥面 0.27 vs 道路 0.10 → 0.17 m 台阶（两端）",
     "basis": "vertical_audit 03",
     "action": "加 3–4 m 顺坡或降桥头 0.17 m"},
    {"id": "N06", "sev": "P2", "object": "多座桥端头展宽 vs 引道宽度",
     "issue": "端面覆盖率低：13 南 0.42、12 西 0.37、15 0.47、02 0.68/0.74、06/07 0.79/0.84（曲线桥头展宽、引道较窄，端面部分无路）",
     "basis": "vertical_audit end_face_road_cov",
     "action": "低优先：桥头展宽段与引道间加过渡铺装，或把引道加宽到桥头宽"},
    {"id": "N07", "sev": "P2", "object": "13 座桥的桥面顶面三角法线朝下（05/13/14/15/16/17/18/19/20/21/22/23/24）",
     "issue": "桥面中心最高面 nz=−1（asphalt/paving/slate）；若目标引擎/导出开背面剔除，桥面顶面从上方不可见，仅剩栏杆与石缘 → 更像“浮空”",
     "basis": "本轮法线抽查（各桥中心最高水平面符号）",
     "action": "统一 flip 桥面顶面法线（或确认引擎双面）；与 N01 一起做"},
    {"id": "N08", "sev": "P2", "object": "21 North / G2 西缘（RG02）", "issue": "36.9 m² 压路带（沥青 28.6 + 石缘 12.9）",
     "basis": "07b 簇 -299.0,470.4", "action": "西缘退 0.4–0.6 m 或路缘外移"},
    {"id": "N09", "sev": "P2", "object": "03 Streets and paths / 河湾带（RG07）", "issue": "压西侧住宅北缘 13.0 m²（7.5+5.5）",
     "basis": "07b 簇 (-417.9,-123.8)/(-402.4,-123.6)", "action": "路带北缘让 0.3 m"},
    {"id": "N10", "sev": "P2", "object": "03 Streets and paths / F16（NF02）", "issue": "F16 南墙断头路 98.5 m²",
     "basis": "final_checks / 局部连通", "action": "决定是否保留该南北路；保留则绕 F16 重排"},
    {"id": "N11", "sev": "P2", "object": "13 Library / 17 South portal（已知缩放）", "issue": "图书中心 0.919 缩放（对 OSM 中心 12.32 m 东北、IoU 0.684）；入口楼 0.93（间距 183.12 vs ~199 m）",
     "basis": "首轮 G04/上一轮记录", "action": "维持或按塔轴 1.087 放大；与入口楼间距一起决策"},
    {"id": "N12", "sev": "P2", "object": "10 E4 北翼（F13）", "issue": "西斜翼直边未重建（形态，非位移）",
     "basis": "key_recheck_e4_north.jpg", "action": "按卫星屋面斜边重建西端"},
    {"id": "N13", "sev": "P2", "object": "R01 2.9 m² / NF03 5.94 m²", "issue": "栅格/窄带残余", "basis": "detail_checks", "action": "可接受，不修"},
]

doc = {"audit": {"baseline": os.path.join(ROOT, "fix", "final_all_fixes.blend"),
                 "sha256": "635450CFBE28712EFD8B0CB236B5767450703AE9DC45A470D1560F905009D4BA",
                 "sha_equal_step19": True, "date": "2026-12-19",
                 "method": "Blender 5.3 只读导出 + 0.25 m 栅格；桥面顶（walk 材质水平面 z-top）逐端采样 0.4 m 内、中央 70% 宽；道路 z-top 取 5 个 03 对象水平面；端面覆盖 = 端面宽 90% 采样点 0.5 m 内是否有路；桥台 zmin = 端部 2.5 m 带内任意桥面三角最低点；朝向 = 桥面材质水平面最小外接盒"},
       "summary": {"screenshot_bridge": 24,
                   "vertical": {"bridges": 24, "step_gt_0p3": [24, 11, 14], "step_0p1_to_0p3": [3],
                                "step_le_0p1": 20, "max_step": 1.15, "all_abutments_grounded": True,
                                "end_face_cov_below_0p5": ["04-A", "12-B", "13-B", "15-A", "15-B"]},
                   "leftovers": len(leftovers), "candidates": len(cands)},
       "screenshot": {"bridge": 24, "name": "04 Bridges | 24", "view": "engineering bend from south-east; left short bridge = 24, right bridge = 05, background = 10 E4 Engineering",
                      "deck_box_deg_now": 18.0, "deck_box_deg_original": 0.0, "route_bearing": 88.6,
                      "deck_long_bearing_now": 72.0,
                      "deck_z": 0.657, "road_z_west": 0.483, "road_z_east": 0.29,
                      "step_west": 0.173, "step_east": 0.367, "kerb_top_z": 0.88,
                      "abut_zmin": -5.7, "root_cause": "step06 rotated 24 by +18.2 deg based on a mis-measured round-1 bearing (106.8 was the skewed-end diagonal; original deck box was 0 deg E-W); plus +0.17/+0.37 m vertical step of deck over approach roads and a 0.67 m white stone kerb",
                      "evidence": ["user_screenshot_floating_bridge.png", "compare_user_vs_render.jpg", "user_shot_annotated.jpg",
                                   "key_iter4_b24.jpg", "render_b24_attemptB.png", "audit\\overlays\\bridge_24_z18.jpg (original E-W)",
                                   "audit_recheck\\overlays\\bridge_24_z18.jpg (rotated)"]},
       "vertical_rows": rows, "leftovers": leftovers, "candidates": cands}
json.dump(doc, open(os.path.join(ROOT, "audit_iter4", "iter4.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote iter4.json")

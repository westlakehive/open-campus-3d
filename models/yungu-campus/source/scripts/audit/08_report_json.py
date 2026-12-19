# -*- coding: utf-8 -*-
"""Assemble misalignment.json + misalignment_report.md from the metrics files."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA, fit_affine, blend_to_lonlat

fit = fit_affine()
B = {b["id"]: b for b in json.load(open(os.path.join(DATA, "metrics_bridges.json"), encoding="utf-8"))}
BLD = json.load(open(os.path.join(DATA, "metrics_buildings.json"), encoding="utf-8"))
RD = json.load(open(os.path.join(DATA, "metrics_roads.json"), encoding="utf-8"))
RDF = json.load(open(os.path.join(DATA, "metrics_roads_followup.json"), encoding="utf-8"))


def rec(x, y):
    lon, lat = blend_to_lonlat(x, y, fit)
    return {"blend": [round(x, 1), round(y, 1)], "lon": round(float(lon), 6), "lat": round(float(lat), 6)}


def bld_rec(obj, island):
    for r in BLD:
        if r["object"] == obj and r["island"] == island:
            return r
    raise KeyError((obj, island))


findings = []

# ---------------- object-level ----------------
def add(**kw):
    findings.append(kw)

add(id="F01", severity="高", category="桥梁", group="object",
    object="04 Bridges | 14", center=rec(-323.1, -102.0),
    offset_m=22.4, direction="向西（桥面最近边缘距 OSM 桥轴 20.5 m）", confidence="高",
    summary="桥位整体偏西约 22 m，落在开阔水面上；实际步桥在 OSM 1467502016 处（卫星可见）",
    evidence=["OSM 桥轴 1467502016：x≈-300.9，y=-115.9..-91.4；blend 桥中心 (-323.1,-102.0)，x 范围 -324.8..-321.2",
              "OSM 桥轴采样点 0% 落入 blend 桥面（最近 20.5 m；桥面法向区间 -24.25..-20.5 m，全部在桥轴西侧）",
              "Esri z19 裁图（key_bridge14_tight.jpg）：实际步桥为红褐色桥面，位于 OSM 绿线下方；blend 红框处仅水面",
              "03 Streets and paths 的黄线引道被弯折到该错误桥位，OSM 水面重叠簇 (-420.3,-113.8) 273 m² 与之对应"],
    fix="整桥东移 22.4 m 至 x≈-300.7（OSM/影像桥轴），引道恢复原岸线接口，复核对中净空与纵坡",
    overlays=["key_bridge14_tight.jpg", "bridge_14_z19.jpg"])

add(id="F02", severity="高", category="桥梁", group="object",
    object="04 Bridges | 11", center=rec(-225.2, 149.6),
    offset_m=8.4, direction="向北（桥面南缘距 OSM 桥轴 6.25 m）", confidence="高",
    summary="桥位偏北约 6–8 m，实际步桥在 OSM 1467716366（y≈141.5）",
    evidence=["OSM 1467716366：x=-243.9..-179.5，y≈141.5；blend 11：x=-253.7..-196.6，y=147.4..151.7",
              "OSM 桥轴 0% 落入桥面；法向区间 -10.5..-6.25 m（全部在北侧）",
              "Esri z19（bridge_11_z19.jpg / key_bridge11_tight.jpg）：实际步桥与 OSM 线重合，blend 红框在其北侧草地/岸坡上"],
    fix="南移 6.25–8.4 m 至 y≈141.5（桥面以 OSM 线居中），重接两端引道",
    overlays=["bridge_11_z19.jpg", "key_bridge11_tight.jpg"])

add(id="F03", severity="高", category="桥梁", group="object",
    object="04 Bridges | 13", center=rec(350.9, 91.0),
    offset_m=8.9, direction="向西（桥面东缘距 OSM 桥轴 4.5 m）", confidence="高",
    summary="桥位偏西约 5–9 m；实际桥在 OSM 1421667868（x≈359.8）",
    evidence=["OSM 1421667868：x=359.6..360.1，y=59.3..137.1；blend 13：x=346.6..355.4，y=52.0..130.0",
              "OSM 桥轴 0% 落入桥面；法向 +4.5..+13.25 m（全在西侧）；route 覆盖率 0",
              "Esri z18（bridge_13_z18.jpg）：实际桥面（亮色宽带）中心在 OSM 绿线上，blend 红框整体在其西侧",
              "卫星桥面宽约 15 m，blend 桥宽中位 8.75 m，另疑偏窄"],
    fix="东移 4.5–8.9 m 至 OSM/影像桥轴；按影像复核桥宽（是否双向四车道）",
    overlays=["bridge_13_z18.jpg"])

add(id="F04", severity="高", category="桥梁", group="object",
    object="04 Bridges | 12", center=rec(-149.6, 236.1),
    offset_m=5.9, direction="向北（桥面南缘距 OSM 桥轴 3.25 m）", confidence="高",
    summary="桥位偏北约 3–6 m；实际桥在 OSM 1467716332（y≈230.3）",
    evidence=["OSM 1467716332：x=-178.6..-121.4，y≈230.3；blend 12：x=-174.7..-124.3，y=233.1..239.0",
              "OSM 桥轴 0% 落入桥面，法向 -8.75..-3.0 m；Esri z19（bridge_12_z19.jpg）实际桥面在 OSM 线上"],
    fix="南移 3.25–5.9 m 至 y≈230.3，重接两端",
    overlays=["bridge_12_z19.jpg"])

add(id="F05", severity="高", category="建筑", group="object",
    object="21 North | colleges（子楼 #3 / #5）", center=rec(-259.8, 445.8),
    offset_m=15.5, direction="向东", confidence="高",
    summary="后勤综合楼 G2 两块整体偏东约 15 m，且被拆成两块（实际为连续楼体）",
    evidence=["blend 两子块 bbox：x=-283.25..-236.0，y=415.75..477.25；OSM G2 (1089412873) bbox：x=-299.6..-249.6，y=423.0..480.5，中心 (-274.6,451.7)",
              "子块 #3 中心 (-259.8,465.5) 距 OSM 并集质心 20.4 m 东北；#5 中心 (-259.8,426.0) 30.4 m 东南；IoU 0.23/0.14，面积比 0.47/0.40",
              "Esri z18（key_g2_g3_northwest.jpg）：blend 蓝框明显在真实屋顶（橙框/卫星亮色屋面）东侧约 15 m；真实楼体南北两块相连，blend 中间断开",
              "附近锚点场 (1.5,-3.0)m，扣除后异常 27 m 量级 → 不是全局配准残差"],
    fix="两子块一起西移 15.5 m 至 x≈-275，按 OSM/影像重画为南北相连的整栋（含中间连廊）",
    overlays=["key_g2_g3_northwest.jpg"])

add(id="F06", severity="中", category="桥梁", group="object",
    object="04 Bridges | 24", center=rec(185.2, -241.0),
    offset_m=5.5, direction="桥轴顺时针旋转 18.2°（西端北偏、东端南偏约 5.5 m）", confidence="中",
    summary="桥轴方位 106.8°，OSM/影像桥轴 88.5°（东西向）；中心与 OSM 桥位吻合",
    evidence=["OSM 1421667861：(172.5,-241.6)→(204.0,-240.8)，方位角 ≈88.5°，桥段长 31.5 m；blend 24 中心 (185.2,-241.0) 正落在该线上",
              "blend 桥面最小外接矩形长轴方位 106.8°，差 18.2°；OSM 桥轴 85.9% 落入桥面，最近横向边距 1.95 m",
              "Esri z18（bridge_24_z18.jpg）：真实路口西路呈东西向；blend 黄线道路在桥两端折弯以接斜桥面",
              "上一轮记录引用 附图6 交角 122°：若为桥台斜交（而非桥轴旋转），则建模取错；需对图复核"],
    fix="中心 (185.2,-241.0) 不变，桥面绕中心顺时针转 18.2° 对齐 88.5°；若图纸确为斜交，应桥台斜交、桥轴顺路",
    overlays=["bridge_24_z18.jpg", "zoom_eng_05_24_osmwater.jpg"])

add(id="F07", severity="中", category="桥梁", group="object",
    object="04 Bridges | 15", center=rec(-119.6, 280.6),
    offset_m=3.9, direction="向北", confidence="中",
    summary="桥面整体偏北 ~4 m（OSM 桥轴落在桥面南缘），实际步桥更宽",
    evidence=["OSM 1467716354：x=-130.5..-111.8，y=276.0..277.4；blend 15：x=-131.2..-107.8，y=276.2..284.8",
              "法向区间 -7.75..0 m：桥面只在 OSM 线北侧；OSM 桥轴覆盖率 0.64",
              "Esri z19（bridge_15_z19.jpg）：实际步桥桥面（亮色）横跨南北两岸，blend 红框落在其北半部，南缘与 OSM 线重合"],
    fix="南移约 3.5–4 m 并加宽至实际桥面宽度，复核长岛端步道/挡墙接线",
    overlays=["bridge_15_z19.jpg"])

add(id="F08", severity="中", category="桥梁", group="object",
    object="04 Bridges | 04", center=rec(286.8, 21.1),
    offset_m=2.1, direction="向南；另两端各短 9–12 m", confidence="中",
    summary="桥轴偏南 ~2 m；桥面长 43 m，OSM 桥段 64 m，两端各缺 9–12 m",
    evidence=["OSM 1467502031：x=256.2..320.1，y≈23；blend 04：x=265.4..308.3，y=17.2..24.8（长 43 m）",
              "OSM 桥轴 67.4% 落入桥面；法向 -1.75..+6.0 m（桥轴贴近桥面北缘）；最近端距 5.5 m",
              "Esri z18（bridge_04_z18.jpg）：真实桥面亮色带比红框长，两端约各多 10 m"],
    fix="桥轴北移 ~2.1 m；桥面/桥台两端各延长 ~10 m 或把引桥并入 bridge 对象",
    overlays=["bridge_04_z18.jpg"])

add(id="F09", severity="中", category="桥梁", group="object",
    object="04 Bridges | 17", center=rec(-92.6, 476.6),
    offset_m=17.0, direction="西端（桥面长不足，中心轴已对齐）", confidence="中",
    summary="桥面西端短 17 m：OSM 桥轴 x=-136.3..-70.2，blend 17 只覆盖 -119.3..-65.7",
    evidence=["OSM 1467502014：x=-136.3..-70.2，y=475.0..480.2；blend 17：x=-119.3..-65.7，y=470.5..482.4",
              "OSM 桥轴 74.1% 落入桥面，未覆盖部分最远 17.05 m；法向区间 -3.75..+3.5 m（居中良好）",
              "Esri z18（bridge_17_z18.jpg）：红框位于实际桥面中段，西侧桥面/引桥未纳入"],
    fix="桥面西端延长 17 m 至 x≈-136，或确认上一轮把西段划给路面对象并核对接缝",
    overlays=["bridge_17_z18.jpg"])

add(id="F10", severity="中", category="建筑", group="object",
    object="21 North | colleges（子楼 #6，校医院 G1）", center=rec(-193.1, 435.1),
    offset_m=11.8, direction="向南", confidence="中",
    summary="校医院 G1 中心偏南 ~12 m，面积仅 OSM 的 50%（只建了东南半）",
    evidence=["blend 子块 bbox：x=-207.5..-174.5，y=415.75..453.75，面积 924 m²；OSM 1086146160 (G1)：x=-216.7..-169.9，y=419.3..468.4",
              "对面 OSM 中心 (-195.7,446.6) 偏南 11.8 m；IoU 0.30，面积比 0.50；扣除场后异常 8.9 m",
              "Esri z18（key_g1_hospital.jpg）：实际/橙框为完整大院（含南北两条屋面带），蓝框只覆盖其东南角"],
    fix="按 OSM/影像重建完整 G1 轮廓（约 47×49 m），中心北移 ~9–12 m",
    overlays=["key_g1_hospital.jpg"])

add(id="F11", severity="中", category="建筑", group="object",
    object="27 Dining halls（子楼 #7，F16 教工之家）", center=rec(-339.9, 198.0),
    offset_m=11.3, direction="向西；面积仅 OSM 的 56%", confidence="中",
    summary="F16 只建了东段：长 28 m（OSM 73 m），中心偏西 11 m",
    evidence=["blend 子块 bbox：x=-353.75..-325.75，y=187.25..208.5（28×21 m），面积 595 m²；OSM 1087909154：x=-369.1..-296.0，y=192.9..210.2（73×17 m）",
              "IoU 0.33，面积比 0.56，中心偏西 11.25 m；扣除场后异常 12.6 m",
              "Esri z19（key_f16_f17.jpg 左下）：卫星为一条横向长楼（约 72 m），橙框完整，蓝框明显只在其东段"],
    fix="按 OSM/影像重建 F16 完整长条（西端延伸 ~17 m），中心西移 11 m",
    overlays=["key_f16_f17.jpg"])

add(id="F12", severity="中", category="建筑", group="object",
    object="27 Dining halls（子楼 #0，F17）", center=rec(-203.1, 277.6),
    offset_m=8.9, direction="西南", confidence="中",
    summary="F17 轮廓比 OSM 偏西南 ~9 m（IoU 0.62），南侧多出约 12 m、北/东侧内缩",
    evidence=["blend bbox：x=-232.75..-171.25，y=245.25..307.5，面积 3034 m²；OSM 1087909163：x=-229.9..-166.5，y=257.8..312.1",
              "IoU 0.62，面积比 0.93，中心偏西南 8.87 m；扣除场后异常 8.57 m",
              "Esri z19（key_f16_f17.jpg 右上）：blend 蓝框在橙框/卫星的东、北侧内缩，南侧多出"],
    fix="按 OSM/影像重画 F17（北移 ~5 m、东扩 ~5 m），核对长岛西端步道与桥 15 的衔接",
    overlays=["key_f16_f17.jpg"])

add(id="F13", severity="中", category="建筑", group="object",
    object="10 E4 | Engineering（子楼 #1，北翼）", center=rec(153.3, -56.0),
    offset_m=11.9, direction="相对 OSM 向西（对卫星约 2–5 m 向西）", confidence="中",
    summary="北翼 bbox 110..199 vs OSM 125..200：OSM 少画西侧斜翼，卫星显示约 2–5 m 偏西",
    evidence=["blend 子块 bbox：x=110.0..199.25，y=-72.5..-39.25，面积 2882 m²；OSM 1044735122：x=125.1..199.8，y=-70.1..-37.2",
              "对 OSM 中心偏西 11.88 m、IoU 0.65、面积比 1.36；扣除场后异常 10.1 m",
              "Esri z19（key_e4_engineering.jpg）：卫星北翼含西侧斜翼，约 x=115..200；blend 110..199 → 约 2–5 m 偏西；OSM 橙框缺斜翼"],
    fix="以卫星为准把北翼东移 2–5 m 并补齐/修正西侧斜翼；OSM 轮廓不完整，不可按 11.9 m 直接平移",
    overlays=["key_e4_engineering.jpg"])

add(id="F14", severity="中低", category="建筑", group="object",
    object="10 E1 | Medicine", center=rec(-175.3, 4.4),
    offset_m=4.4, direction="东南（扣除场后异常 6.7 m）", confidence="低-中",
    summary="与 OSM 并集对照偏 4.4 m 东南、面积 1.20×；卫星上可见蓝框在连廊处外扩（形体差异为主）",
    evidence=["blend 面积 7420 m² vs OSM 1044735124+1044735123 并集；IoU 并集 0.77，面积比 1.20",
              "中心偏东南 4.4 m（OSM 并集质心 -178.8,7.1）；场 (-1.0,+2.2) → 异常 6.7 m",
              "Esri z19（key_e1_e2_medicine.jpg）：蓝框是两翼+连接体的整体轮廓，橙框是两条分楼；条带位置基本重合，蓝框在中间连廊处更宽"],
    fix="低优先：核对是否把连廊/裙房错误并入主体；若以分楼为准，仅保留两翼主体轮廓",
    overlays=["key_e1_e2_medicine.jpg"])

add(id="F15", severity="中低", category="建筑", group="object",
    object="10 E2 | Life Sciences", center=rec(-131.0, -107.0),
    offset_m=4.3, direction="东（扣除场后异常 4.6 m）", confidence="低-中",
    summary="与 E1 同类：与 OSM 并集对照偏 4.3 m 东、面积 1.21×，形体差异为主",
    evidence=["blend 面积 8327 m²；IoU 并集 0.76，面积比 1.21；中心偏东 4.26 m；场 (-0.3,+1.6) → 异常 4.6 m",
              "Esri z19（key_e1_e2_medicine.jpg）：两翼条带位置基本重合，蓝框在连廊处外扩"],
    fix="低优先：核实连廊/裙房并集；同 E1",
    overlays=["key_e1_e2_medicine.jpg"])

add(id="F16", severity="低", category="建筑", group="object",
    object="20 NE | colleges（子楼 #1 H1 / #2 H2）", center=rec(401.9, 347.8),
    offset_m=6.9, direction="H1 西南 6.9 m；H2 西南 4.7 m（H3/H4 正常）", confidence="低-中",
    summary="H1/H2 比 OSM 偏西南 5–7 m；H3/H4 仅 0–1 m，疑局部偏差或 OSM 轮廓差异",
    evidence=["H1 子块中心 (401.9,347.8)、os m 并集质心偏移 (-4.1,-5.5)，IoU 0.54；H2 (439.9,275.2) 偏 (-2.2,-4.2)，IoU 0.65",
              "H3 偏 1.1 m（IoU 0.86）、H4 偏 4.1 m 西（扣场后异常 0.3 m）→ 仅 H1/H2 有 5 m 级异常",
              "Esri z18（key_ne_colleges.jpg）：卫星上 H1/H2 的蓝框整体略偏南/偏西，但 5 m 级在此缩放下不易分辨",
              "OSM H1（1086146163）与 H2（1086146164）轮廓形态与卫星接近，未见明显缺边"],
    fix="低优先级：以 z19 影像核对 H1/H2 北缘和东缘后，整体北移/东移 4–6 m",
    overlays=["key_ne_colleges.jpg"])

add(id="F17", severity="低", category="建筑", group="object",
    object="23 NW | housing（子楼 #1，F2）", center=rec(-331.6, 98.4),
    offset_m=3.2, direction="西南（扣除锚点场后异常 7.1 m 向南）", confidence="低",
    summary="F2 本身偏离 OSM 3.2 m 西南，但与邻近 F1 的残差（+5.6 m 北）相反，扣场后异常 7 m 南",
    evidence=["F2 中心偏 (-1.5,-2.9)；OSM 1087909143；IoU 0.66；场 (0.0,+4.0) → 异常 (-1.5,-6.9)=7.06 m",
              "邻楼 F1（子楼 #0）偏北 5.27 m 且与场一致（异常 0.35 m）→ F2 相对邻楼低 ~7 m",
              "Esri z19（zoom_west_living 局部）：F2 蓝框相对卫星略靠南；像素级判断受限于 z19 分辨率"],
    fix="低优先级：以高频影像/现场核对 F2 北侧道路边线后，整体北移 ~5–7 m",
    overlays=["zoom_west_living_z19_osm.jpg"])

add(id="F18", severity="低", category="建筑", group="object",
    object="27 Dining halls（子楼 #6，J2 配套综合用房）", center=rec(375.8, -287.6),
    offset_m=5.3, direction="向东（扣除场后异常 4.8 m）", confidence="低",
    summary="J2 中心偏东 5.3 m、IoU 0.68、面积 0.92×",
    evidence=["OSM 1087634246：x=327.9..413.7，y=-292.6..-279.9；blend 子块 bbox x=340.0..411.75，y=-294.25..-281.25",
              "IoU 0.68，面积比 0.92，中心偏东 5.28 m；场 (9.5,0.5) → 异常 (-4.4,-2.0) 4.84 m"],
    fix="低优先级：西端补 ~8 m，中心西移 4–5 m",
    overlays=[])

# ---------------- global / registration group ----------------
add(id="G01", severity="全局底图", category="配准", group="global",
    object="全校区（38 锚点仿射）", center={"blend": [0.0, 0.0], "lon": 120.03182, "lat": 30.33612},
    offset_m=3.15, direction="RMS（锚点拟合残差）", confidence="高",
    summary="OSM→blend 仿射：东向比例 0.929、北向比例 0.924（相对经纬度米制），锚点 RMS 3.15 m / 最大 8.86 m（J1）",
    evidence=["38 锚点最小二乘：blend_x = 0.928977*dlon_m + (-0.003433)*dlat_m + 3.810；blend_y = 0.000283*dlon_m + 0.923647*dlat_m - 0.836",
              "残差 RMS 3.15 m、均值 2.49 m、最大 8.86 m（综合体育馆 J1）；大于 4 m 的锚点：J1 8.86、G3 8.35、C16 5.47、F1 5.21、E3 东翼 4.70、H4 4.10、E3 西翼 3.88、服务中心 3.82",
              "即整体模型相对 OSM 的地面尺度缩小约 7.5%，且存在 ±9 m 的非均匀残差场；任何对象级判断都须先扣除这一场",
              "δ=实测的局部缩放：图书中心 0.919（塔轴锚定）、入口两楼 0.93（间距 183.12 vs OSM ~199 m）"],
    fix="全局：不要整体缩放模型去追 OSM 底图（上一轮已决定保留游戏控制点）；局部：按锚点残差场对账，只改超出场 >5 m 的对象",
    overlays=["full_z18_blend_osm.jpg", "full_z19_blend_osm.jpg"])

add(id="G02", severity="全局底图", category="配准", group="global",
    object="30 Stadium（综合体育馆 J1）", center=rec(408.1, -46.9),
    offset_m=8.89, direction="向东", confidence="高",
    summary="相对 OSM 偏东 8.89 m，但局部锚点场即 +9.5 m → 属全局/端点残差，非对象错位",
    evidence=["blend 30 Stadium 中心 (408.1,-46.9) vs OSM 1084290001 质心：偏东 8.89 m；IoU 0.83，面积比 1.07",
              "局部锚点残差场 field=(+9.5,+0.5) → 异常仅 0.59 m",
              "Esri z19（key_stadium_area.jpg）：橙框（OSM）贴合卫星屋顶，蓝框整体偏东约 9 m —— 与锚点表一致"],
    fix="维持；若要贴合卫星，则应整区（东区）校正而不是单移体育馆",
    overlays=["key_stadium_area.jpg"])

add(id="G03", severity="全局底图", category="配准", group="global",
    object="其他被锚点场解释的对象（学术会堂/行政楼/服务中心/F1/G3/H4/H5/H6/C1/C5/C16/C17/C18/C19）", center={"blend": [0.0, 0.0], "lon": 120.03182, "lat": 30.33612},
    offset_m=3.0, direction="各向", confidence="高",
    summary="这些对象的 OSM 偏移与局部锚点场一致（扣除后 <2 m），归为全局残差",
    evidence=["学术会堂 3.18 m 西（场 -3.5，异常 0.33）；行政楼 3.84 m 东南（异常 1.89）；服务中心 4.62 m 西南（异常 1.80）",
              "F1 5.27 m 北（异常 0.35）；G3 8.39 m 东南（异常 0.73）；H4 4.06 m 西（异常 0.32）；H5 3.16 m 西（异常 0.33）；H6 2.47 m 东（异常 0.06）",
              "C1 3.09 m 南（0.26）；C5 3.50 m 西南（0.27）；C16 4.35 m 东北（1.81）；C17 1.87 m 南（0.05）；C18 1.63 m 南（0.12）；C19 1.54 m 东（0.20）"],
    fix="维持现状（保留游戏平面锚点）",
    overlays=[])

add(id="G04", severity="全局底图", category="配准", group="global",
    object="13 Library（图书中心，已知 0.919 缩放）", center=rec(-82.4, 188.0),
    offset_m=12.32, direction="东北（相对 OSM 单楼轮廓）", confidence="中",
    summary="中心偏东北 12.3 m、IoU 0.68；卫星上轮廓整体内缩约 4–8 m，属已记录的 0.919 缩放",
    evidence=["OSM 1087909084 (图书中心E12) 并集质心 (-93.8,183.2)；blend 中心 (-82.4,188.0)，偏 (11.4,4.8)=12.32 m；IoU 0.68，面积比 1.23（blend 面积 7053 m²）",
              "Esri z19（key_library_tower.jpg）：蓝框在卫星屋顶内缘，西/北边各内缩约 4–8 m",
              "上一轮记录：图书中心与塔以塔轴为共同锚点缩放 0.919；本表按 OSM 直接比较会放大为 12 m 的质心偏移",
              "14 Pen Tower 无对应 OSM 轮廓（OSM 1087909094 为裙房、1087909092 为南侧圆顶），不可用于塔位判定；卫星上塔轴与模型圆 (~2–4 m) 一致，不另列错位"],
    fix="维持 0.919 策略或整体按 1/0.919 放大并以塔轴为锚点；不要单移塔",
    overlays=["key_library_tower.jpg"])

add(id="G05", severity="信息", category="配准", group="global",
    object="28 East | annex（东南附属楼群）", center=rec(353.6, -381.6),
    offset_m=11.0, direction="相对 OSM 西（OSM 过时）", confidence="高",
    summary="OSM 轮廓过时：卫星上 blend 蓝框贴合现状建筑，OSM 橙框是旧楼 → 非错位",
    evidence=["blend 子楼 #1/#2/#3：中心 (353.6,-381.6)/(353.5,-421.1)/(426.4,-390.5)，对 OSM 1086861444/1086861446 偏 17–25 m、IoU 0.17–0.36",
              "Esri z18（key_east_annex.jpg）：卫星现状 5 栋（含右侧三排）与蓝框吻合；橙框为旧布局/单栋，缺 NW 楼",
              "→ 不用 OSM 校此区"],
    fix="不改；以卫星/竣工图为准，必要时补 OSM 更新",
    overlays=["key_east_annex.jpg"])

add(id="G06", severity="信息", category="桥梁", group="global",
    object="04 Bridges | 01 / 02 / 03 / 05（重点复核）", center=rec(-2.8, 287.8),
    offset_m=3.5, direction="OSM 桥轴在桥面中线以东 3.5 m（01）", confidence="高",
    summary="这四座桥与卫星一致，OSM 轴线/中心的差异属底图偏差",
    evidence=["01：OSM 1467716347 x≈0.9，blend 桥面中心 x=-2.8（差 3.5 m，场 -3.5）；Esri z19 桥面与蓝框吻合（bridge_01_z19.jpg）",
              "02：OSM 1421667864+863 轴 (172.8,225.4)→(181.3,256.8)→(174.3,287.8)，100% 落入桥面，中位居中偏移 -1.25 m；卫星吻合（bridge_02_z19.jpg）",
              "03：OSM 1421667866+1089412877 覆盖 1.0、角差 2.7°、中位偏移 +0.56 m；卫星吻合（bridge_03_z18.jpg）",
              "05：OSM 1421667856 覆盖 1.0、角差 0.8°、横向 -6.0..+5.0 m；卫星吻合（bridge_05_z19.jpg）"],
    fix="无需修正",
    overlays=["bridge_01_z19.jpg", "bridge_02_z19.jpg", "bridge_03_z18.jpg", "bridge_05_z19.jpg"])

# ---------------- road items ----------------
add(id="R01", severity="中", category="路/广场", group="object",
    object="03 Streets and paths（桥头引道）", center=rec(-420.3, -113.8),
    offset_m=273.1, direction="OSM 水面重叠面积 m²（由 F01 桥 14 偏位引起）", confidence="高",
    summary="桥 14 的引道被弯到错误桥位，铺装伸入 OSM 水面 273 m²",
    evidence=["03 Streets and paths 与 OSM water(natural=water 多边形) 共 1415.2 m² 重叠；最大簇 (-420.3,-113.8) 273.1 m²",
              "同批簇：(377.9,90.8) 140.6 m²（桥 13）、(-148.6,246.0) 79.6 m²（桥 12）、(-231.0,353.4) 89.7 m²（桥 20 北端）、(-468.4,-108.9) 95.9 m²（桥 18）",
              "blend 自身水面（01 Water 的 water 材质）重叠仅 33.7 m² → 问题不在“模型内进水”，而在“桥位偏→引道随桥偏”"],
    fix="随对应桥梁平移后重接引道；无需单独改路网全局",
    overlays=["key_bridge14_tight.jpg"])

add(id="R02", severity="低", category="路/广场", group="object",
    object="03 South | reflecting pool and square / 03 Streets and paths", center=rec(-1.6, -408.7),
    offset_m=326.0, direction="南入口反光池区域与 OSM basin 重叠 326 m²", confidence="低",
    summary="南入口反光池带（水+驳岸）与 OSM basin 重合但铺装在池区重叠 326 m²；可能只是池体图层叠加",
    evidence=["03 South 对象：water 283.5 m²、bank 322.5 m²，与 OSM basin (1383215796) 重合 246+265 m²（basin 多边形含池缘）",
              "03 Streets and paths 在 (-1.6,-408.7) 与 OSM water 重叠 326 m²（≈池面积）；blend 自身水面重叠 0",
              "Esri z18（key_south_gate_area.jpg）：卫星反光池清晰，池边铺装与水面关系正常"],
    fix="低优先：确认 03 South 的 pool 与 Streets 的铺装是否存在重叠面（z-fighting），必要时裁切",
    overlays=["key_south_gate_area.jpg"])

add(id="R03", severity="信息", category="路/广场", group="object",
    object="03 Streets and paths（整体）", center={"blend": [0.0, 0.0], "lon": 120.03182, "lat": 30.33612},
    offset_m=0.75, direction="OSM highway 采样点到 blend 路网的距离中位数", confidence="高",
    summary="路网 vs OSM highway：校内 84.7% 采样点 ≤10 m（中位 0.75 m）；远点集中在西南生活区步道（OSM 有、blend 无）",
    evidence=["校内 12,484 个 OSM highway 采样点：≤10 m 占 84.7%，中位 0.75 m",
              "远点簇（中位距离）：(-222.5,-303.8) 40.4 m；( -252.8,-301.8) 25.8；( -184.7,-309.9) 39.2；(103.1,98.1) 23.2；(-416.0,179.5) 22.5；(-255.8,-348.9) 24.5",
              "Esri z18（key_sw_living.jpg）：该区 OSM 绿色步道（弯道）在 blend 黄线中缺失/未建——属覆盖缺口，不是位移",
              "旧版 X≈257 直路、Z≈103/292 伸水铺装：blend 自身水面重叠仅 33.7 m²，当前版本不存在这些旧错"],
    fix="低优先：如需对齐 OSM，把西南生活区的步行支路补入；否则记录为已知覆盖差异",
    overlays=["key_sw_living.jpg"])

add(id="R04", severity="低", category="路/广场", group="object",
    object="03 Streets and paths（asphalt）", center=rec(-412.0, 148.1),
    offset_m=931.0, direction="与 blend 建筑轮廓重叠总面积（小簇 80–225 m²）", confidence="低",
    summary="asphalt 与 blend 建筑轮廓有 931 m² 小簇重叠（最大 224 m² @ -412,148），多为路缘贴楼/穿角",
    evidence=["asphalt∩BLEND_BLDG = 931.0 m²，簇：(-412.0,148.1) 224.3、(-300.4,239.2) 107.9、(-300.2,158.7) 102.4、(-284.4,-234.6) 99.1、(-368.9,239.1) 81.9",
              "asphalt∩OSM_BLDG = 2272.7 m²，簇：(-74.5,142.2) 634.9、(-324.4,149.6) 402.6、(-283.6,-328.7) 236.6",
              "paving 与建筑重叠 8.8 万 m² 系环形平台/裙房按设计压在建筑下，不计为错"],
    fix="低优先：逐簇看是否为路口转角穿楼角，必要时裁 0.5–1 m",
    overlays=[])


def severity_rank(s):
    return {"高": 0, "中": 1, "中低": 2, "低": 3, "全局底图": 4, "信息": 5}.get(s, 6)


findings.sort(key=lambda f: severity_rank(f["severity"]))

doc = {
    "audit": {
        "blend": r"G:\workplace\westlake\yungu_blend_project\纸飞机预览\云谷校区_工学院与篮球场河湾双桥.blend",
        "read_only": True,
        "date": "2026-12-18",
        "method": ["Blender 5.3 只读导出 71 个 mesh 的世界坐标 (data/blend_meshes.npz, blend_meta.json)",
                   "OSM→blend 仿射：38 锚点 yungu_alignment.csv 最小二乘（data/affine_fit.json）",
                   "0.25 m/px 平面栅格：blend 对象投影 mask、OSM building/water mask、OSM highway 采样",
                   "Esri z18/z19 卫星叠加 + 逐桥/逐栋 close-up 目视复核（overlays/）"],
        "coordinate": "blend x=东(游戏X), y=北(-游戏Z), z=上；单位 m；经度/纬度由仿射反算",
        "key_assets": ["esri_z18.jpg", "esri_z19_core.jpg", "osm_campus_features.json",
                       "yungu_alignment.csv", "yungu_assets.md (上一轮配准记录)"],
    },
    "global_fit": fit,
    "findings": findings,
    "bridges_all": [{
        "id": b["id"], "name": b["name"], "center": b["center"], "lon_lat": b["lon_lat"],
        "axis_len_m": b["axis_len_m"], "bearing": b["bearing"], "area_m2": b["area_m2"],
        "osm_route_ids": [r["id"] for r in b["osm_routes"]],
        "osm_route_inside_frac": b["osm_route_inside_frac"], "osm_route_lat_median_m": b["osm_route_lat_median_m"],
        "osm_route_lat_max_m": b["osm_route_lat_max_m"], "angle_diff_deg": b["angle_diff_deg"],
        "route_lateral": b["route_lateral"], "osm_water_frac": b["osm_water_frac"], "blend_water_frac": b["blend_water_frac"],
        "axis_water_runs_osm_m": b["axis_water_runs_osm_m"], "endA_road_dist_m": b["endA_road_dist_m"],
        "endB_road_dist_m": b["endB_road_dist_m"], "bridge_to_road_min_dist_m": b["bridge_to_road_min_dist_m"],
        "osm_bldg_overlap_m2": b["osm_bldg_overlap_m2"], "blend_bldg_overlap_m2": b["blend_bldg_overlap_m2"],
        "field": b["field"],
    } for b in [B[k] for k in sorted(B)]],
    "buildings_all": [{
        "object": r["object"], "island": r["island"], "area_m2": r["area_m2"], "center": r["center"],
        "lon_lat": r["lon_lat"], "best_osm": r["best_osm"], "best_iou": r["best_iou"],
        "union_iou": r["union_iou"], "osm_union": r["osm_union"], "offset_dx": r["offset_dx"],
        "offset_dy": r["offset_dy"], "offset_m": r["offset_m"], "offset_bearing": r["offset_bearing"],
        "offset_dir": r["offset_dir"], "field_dx": r["field_dx"], "field_dy": r["field_dy"],
        "anom_dx": r["anom_dx"], "anom_dy": r["anom_dy"], "anom_m": r["anom_m"], "area_ratio": r["area_ratio"],
    } for r in BLD],
    "roads": RD,
    "roads_followup": RDF,
}
json.dump(doc, open(os.path.join(DATA, "..", "misalignment.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("wrote misalignment.json with", len(findings), "findings")

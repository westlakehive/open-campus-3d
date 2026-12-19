# 云谷校区模型 · 第十七轮（最终确认）

**最终（只读）**：`fix_iter16\final_all_fixes_iter16.blend` = `step01_zeroarea_clean.blend`，SHA256 `DB0C1F8A…04B403`（与自报一致）→ **当前最佳 / 最终版**。
**基线** `fix_iter14/final` `0AD73A38…EC38`、`fix_iter12/final` `04CC870B…23B1`、快照 `635450CF…D4BA` → 均未变。
**链**：仅 `02 Terrain` 变：verts 109,747→**109,729**（−18）、tris 214,753→**214,717**（−36）、edges 324,529→324,475；71 对象 / 29 材质 / 10 集合 / 0 图片；材质/集合/图片同原版；**G 组几何全等**；bbox 与 zmin −3.21 / zmax 1.91 不变。

## 一页结论

**零面积三角：numpy 导出口径 `<1e-9`、`<1e-6` 均 0（min 4.2e-6，另 4 个 <1e-5）；bmesh 口径 7→1（<1e-9 与 <1e-6 各 1 个共线三角，面积 0.0，位置 (−148.39,237.7,−2.55)/(−149.235,236.85,−2.565)/(−150.08,236.0,−2.58)）。非流形 4799 = 边界边 4799（与 iter14 相同，无新增开口）、wire 0。** 顶点相对 iter14 零位移（最近距离 median/p95/max=0）。

## ① 零面积 / 拓扑 / 地形

| 项 | iter14（前） | iter16（后） |
|---|---|---|
| bmesh 三角 | 214753 | 214717 |
| verts / edges | 109747 / 324529 | 109729 / 324475 |
| 零面积 bmesh <1e-9 | 7 | **1** |
| 零面积 bmesh <1e-6 | 12 | **1** |
| 非流形 / 边界边 / wire | 4799 / 4799 / 0 | 4799 / 4799 / 0 |
| numpy 面积 <1e-9 / <1e-6 | 7 / 17 | **0 / 0**（min 4.2e-6） |
| zmin / zmax | −3.21 / 1.91 | −3.21 / 1.91 |
| 123 标高点 mean\|Δ\| | 0.097 | 0.097（>0.2 13、>0.5 6，同前） |

- 形状差异：仅删除 18 个顶点并重三角化 36 个面（顶点位移 0、bbox 不变）→ 形状与 iter14 一致。

## ② 全量回归

- **X01/X02**：桥 15 周边 zr>0.8 三角 **0**（iter14 → iter16 均 0）；岛区 zr>0.8 由 0→**7**（0.81–0.82 m 的边缘坡面三角、共 15.5 m²，位置 (−136,229)/(−26,321)/(−193,187)，为 ≥0.8 阈值抖动；非原 1.5 m 锯齿）；全库 teeth 7286→7293。
- **桥 24 座**：仅 b24 A cov 0.68（斜交端面口径）超 0.9；其余 step ≤0.06 且 cov 1.0。b22 净空 2.11/2.37（iter13 实测，几何未动）；b24 台阶 0.013/0.013。
- **路**：03 Streets area 330,203.9、∩blend 水 **49.4**、∩OSM 水 1,073.1、∩blend 楼 88,697.5（同前）。桥-桥 0 对 / 桥-建筑 0（几何未动）。
- 材质/集合/图片同原版；UV 层与 color attributes 仍为无；零面积 Streets/Water 0。

## ③ 最终总表（首轮 → iter16）

| 阶段 | 已关闭 | 说明 |
|---|---|---|
| 轮1–3 对齐 F01–F12 | 12 | F13 接受 |
| 轮1–3 回归 RG01–RG07 | 7 | RG08 信息 |
| 轮1–3 新发现 NF01 | 1 | NF02→N10；NF03 接受；NF04/NF05 信息 |
| iter4 清单 N01–N09 | 9 | N10 保留·观察；N11–N13 接受/低 |
| iter6 清单 M 项（含轻量） | 9 | M12 4/5 平移；21N#7 接受 |
| iter7 R01/R02 → iter8 | 1 | R02 解决 |
| iter9/11 板顶 → iter10/iter12 | 2 | M02/M08 楔顶 100% 顶点 ≤0.03 |
| iter14 X01/X02 → iter15（fix_iter14） | 2 | 岛区/桥 15 锯齿 0 |

- **已关闭合计（含轻量）≈ 43 项**；**接受 12 项**：F13 E4 西斜翼、R01 2.9 m²、NF03 5.94 m²、M01/M04/M05（影像为准）、M09 陡坎、M10 岸线度量伪差、N11 图书中心 0.919/入口 0.93、N12、N13、Dining#2/21N#7 形体差、J1 立面、1 m 水格锯齿。
- **待拍板 0 项**：N10 已由用户决定「保留·观察」（F16 南墙断头 98.5 m² 保留）。
- **残项 2 项**：X06 1 m 水格锯齿（外观，接受）；RES 剩 1 个共线三角（bmesh 面积 0；numpy 口径 0；P2 可删）。

## ④ 最终链（SHA256）

- 原始（snapshot/original）：`7475AB4995B9B8AD09EACAC681FC5F695CA45379581753B8C36DFE693795093E`
- fix/ step01..step19 → snapshot baseline（step19）：`635450CFBE28712EFD8B0CB236B5767450703AE9DC45A470D1560F905009D4BA`
- fix_iter4/final_all_fixes_iter4.blend（9 步）：`B0F113C6EC0970FA0CC0A9281B06D24EB98A05FDFFB33F8A545EED87C75EBE2B`
- fix_iter6/final_all_fixes_iter6.blend（7 步）：`29B23E5BBC7C6A8C9FFEF396F5E299B56BD78A2C659890AD260AD3C9E0C900AA`
- fix_iter8/final_all_fixes_iter8.blend（2 步）：`FBB98BE2B0407211392286ED81E2BAF9E8F1C2A5D32FE8B7DF7B7061C8630504`
- fix_iter10/final_all_fixes_iter10.blend（2 步）：`A2EAC587EF1FF125B0A2AB9D4951B5FCC8ECB17ED72AADA80DD343A8B1643C55`
- fix_iter12/final_all_fixes_iter12.blend（2 步）：`04CC870B7F69A0BEC786A77AB5B7A58A4C0FF65A0A4F82D53E21C4320D3523B1`
- fix_iter14/final_all_fixes_iter14.blend（1 步 X01/X02）：`0AD73A3848843A1A9FF9B4FA51CAC46F74C4E1D50FDC2960584B97686E1CEC38`
- fix_iter16/final_all_fixes_iter16.blend（1 步 零面积清理）← 当前最佳：`DB0C1F8A29E5A0F8D6A08070F876BFB1FAFA248B3DBCB7261E046AF50E04B403`

**当前最佳 = 最终版 = `fix_iter16\final_all_fixes_iter16.blend`（`DB0C1F8A…04B403`）**；只读基线快照 `635450CF…D4BA` 未动。

## ⑤ 图 / 文件

- `overlays\overview_final_iter16.png`（总览 cam −640,−640,300 → 0,40,0）
- `overlays\library_north_iter16.png`（图书馆北/桥 15 同机位 cam −135,340,24 → −98,252,0 lens30）
- `data\bmesh_check.json`、`iter15_terrain.json`、`terrain_audit.json`、`vertical_audit.json`、`metrics_bridges.json`、`metrics_roads.json`、`fingerprints.json`、`blend_meshes.npz`
- `scripts\00_copy_and_patch.py`、`01_fingerprints.py`、`01_export_blend.py`、`02_bmesh_check.py`、`01_terrain_audit.py`、`03_metrics.py`、`06_vertical_audit.py`、`07_roads.py`、`02_teeth_check.py`、`05_iter17_json.py`、`06_iter17_md.py`
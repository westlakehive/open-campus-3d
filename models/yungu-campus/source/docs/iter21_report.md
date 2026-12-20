# 云谷校区模型 · 第二十一轮复审（Z01 水格锯齿修复）

**最终（只读）**：`fix_iter20\final_all_fixes_iter20.blend` = `step01_Z01_water_polys.blend`，SHA256 `FD5858DC…A1C6`（与自报一致）→ **当前最佳**。
**基线** `fix_iter18/final` `8F176BB8…F13D`、快照 `635450CF…D4BA` 未变。
**改动**：仅 `01 Water | design pool and revetments`：verts 9,444→8,857、tris 10,050→9,771；water 材质三角 1,620→1,341；其余对象几何不变（G 组全等）。

## 一页结论

**Z01：已解决。** 水边：角点 420/235→35/32、周长 526.4/353.3→245.7/246.9 m（fixer）；本轮 0.25 栅格复核边界阶跃 M02 404→336、M08 326→301（栅格化后直线仍呈台阶，但几何边已为折线）；眼平 `m08_after_eyelevel.png` 水边平顺、无方格锯齿。

| 项 | iter18 | iter20 final |
|---|---|---|
| water verts | 9444 | 8857 |
| water tris | 10050 | 9771 |
| water water_tris | 1620 | 1341 |
| water water_area_m2 | 143764.8 | 144449.3 |
| water water_z_min | -3.2 | -3.2 |
| water water_z_max | -3.2 | -3.2 |
| water water_down_faces | 2 | 0 |
| water water_zero_area | 0 | 0 |

## 1. 覆盖 / 兼容检查

- 水 z 恒 **−3.20**（min=max）；朝下水面 2→**0**；零面积 0。
- 水∩路（全 03 并集）**85.6 m²**（含设计临水梯台 41.9；03 Streets 对象 **39.8** m²，原 49.4）；水∩石板边 **11.5 m²**（石板侧搭，小）；水∩建筑 **0**；路∩OSM 水 1,073.1（不变）。
- 水面积 143,764.8→**144,449.3 m²**（+684.5；fixer 自报 +842，口径差）；0.25 栅格新水 91.6 / 失水 20.6 m²。是否侵入 OSM 岸线：OSM 水交叠面 1,073.1 未变（路侧）；水对象对 OSM 岸线无新冲突报告。
- 石板底 M02 −1.59 / M08 −2.75 仍高于 −3.20，角柱落地；无悬空（水在 −3.20，贴合岸坡/地形）。

## 2. 全量回归

- 对象 71 / 材质 29 / 集合 10；材质/集合/图片同原版；G 组几何全等；仅 01 Water 变化。
- terrain 123 点：mean|Δ| 0.097、>0.2 13、>0.5 6（同前）。
- 桥 24 座：仅 b24 A cov 0.68（斜交口径）超限；其余 step ≤0.06/cov 1.0；b15 −0.004、b24 0.013；b22 净空 2.11/2.37（几何未动）。
- 路：area 330,203.9、∩blend 水 49.4→**39.8**、∩OSM 水 1,073.1、∩blend 楼 88,697.5；桥-桥 0 对、桥-建筑 0；X01/X02 仍 0；b15/b24 复核同 iter19。

## 3. 最终总表与最终链

- 已关闭 ≈ **46 项**（+Z01）；接受 15 项；待拍板 **0**；残项：RES 1 共线三角（bmesh 面积 0）、水∩石板边 11.5 m²（搭接，接受）、Z02 台阶簇（按设计）。

- 原始：`7475AB4995B9B8AD09EACAC681FC5F695CA45379581753B8C36DFE693795093E`
- step19 baseline：`635450CFBE28712EFD8B0CB236B5767450703AE9DC45A470D1560F905009D4BA`
- fix_iter4：`B0F113C6EC0970FA0CC0A9281B06D24EB98A05FDFFB33F8A545EED87C75EBE2B`
- fix_iter6：`29B23E5BBC7C6A8C9FFEF396F5E299B56BD78A2C659890AD260AD3C9E0C900AA`
- fix_iter8：`FBB98BE2B0407211392286ED81E2BAF9E8F1C2A5D32FE8B7DF7B7061C8630504`
- fix_iter10：`A2EAC587EF1FF125B0A2AB9D4951B5FCC8ECB17ED72AADA80DD343A8B1643C55`
- fix_iter12：`04CC870B7F69A0BEC786A77AB5B7A58A4C0FF65A0A4F82D53E21C4320D3523B1`
- fix_iter14：`0AD73A3848843A1A9FF9B4FA51CAC46F74C4E1D50FDC2960584B97686E1CEC38`
- fix_iter16：`DB0C1F8A29E5A0F8D6A08070F876BFB1FAFA248B3DBCB7261E046AF50E04B403`
- fix_iter18：`8F176BB8C120838DD557EA435FC1C3114D3689982003EDE527C03902DD41F13D`
- **fix_iter20 ← 当前最佳**：`FD5858DCFD5D012883F1C68B9FB09D1CE5ECBB68FA4D5AB6146F7CEFE804A1C6`

## 4. 图 / 文件

- `overlays/m08_after_eyelevel.png`、`m02_after_eyelevel.png`、`plan_m02_watercells.png`、`plan_m08_watercells.png`、`overview_iter21.png`（对照 audit_iter20/overlays 同名 before 图）
- `data/iter21_checks.json`、`metrics_roads.json`、`vertical_audit.json`、`terrain_audit.json`、`blend_meshes.npz`
- `scripts/04_iter21_checks.py`、`05_water_plan.py`、`01_export_blend.py`、`06_vertical_audit.py`、`01_terrain_audit.py`、`03_metrics.py`、`07_roads.py`
# 云谷校区模型 · 第十九轮（用户反馈收尾确认）

**最终（只读）**：`fix_iter18\final_all_fixes_iter18.blend` = `step02_Y02_b24_east.blend`，SHA256 `8F176BB8…F13D`（与自报一致）→ **当前最佳/最终版**。
**基线** `fix_iter16` `DB0C1F8A…0403`、`fix_iter14` `0AD73A38…`、快照 `635450CF…D4BA` 未变。
**改动**（坐标哈希）：仅 `02 Terrain`（109,729 顶点）与 `03 Streets and paths`（95,251 顶点）；顶点/面计数不变；71 对象 / 29 材质 / 10 集合；G 组几何全等。

## 一页结论

- **Y01 · 已解决（残 ≤0.01 m）**（02 Terrain / 桥 15 西端）
  - 前：桥面投影内地形高出桥面 9.1 m²、最高 +0.42 m（−1.23 vs 桥面 −1.65）
  - 后：地形>桥面(+0.02) 0 m²；桥面带 (x −131.2..−107.8, y 273..279.5) 127 顶点 zmax −1.64（+0.01 vs 桥面 −1.65），>−1.70 的 10 个；外接框 185 顶点 zmax −1.52、>−1.70 20 个；promenade −1.71 台阶 0.01；无新陡坎（岛区 zr>0.8=7，同 iter16 阈值抖动项；桥 15 周边 0）
- **Y02 · 已解决（road 面单调；x 204 节点残 +0.10 vs 拟合面）**（03 Streets / 桥 24 东引道）
  - 前：y−241：x 203.5 0.42 → 204.0 0.499 → 205.0 0.235（1 m −0.264）；0.25 m 最大 |Δz| 0.125
  - 后：asphalt 0.5 m 分箱 z：203 0.386 / 203.5 0.349 / 204 0.347 / 204.5 0.289 / 205 0.264 / 205.5 0.242 / 206 0.248(+6 mm) / 206.5 0.163 / 207 0.12 / 207.5 0.101 / 208 0.08 → 基本单调；全对象 z-top 0.25 m 最大 |Δz| 0.125→0.111（含桥头石缘/板边混合）；x=204 处节点 z 0.33–0.375（fixer 平面残差 rms 0.042 / max 0.130）；桥 24 step 0.013、cov 0.68/1.0 不变
- **Y03 · 接受（设计台阶/护岸坡，未改）**（桥 09 西引道 (−286..−278,−114) 等四处）
  - 前：阶跃簇 ~20 m²（max 0.76–0.93）；另 (−234,−162..−166)、(–202,−170)、(−138,286)
  - 后：剖面与 iter16 完全一致（未改）：b09 西 0.103→0.12 后到桥头无路面；(−234,−162..−168) −0.507→0.05 缓坡；(−202..−197,−170) −2.05→−0.147 阶跃；(−138,288..292) −0.32→−1.013
- **Y04 · 接受（低优先，未改）**（铺装 sliver / 朝下面（台阶踏步、板边））
  - 前：Streets 6,582 / Library 401 / Science 260 / South 64 / markings 513 面；朝下面 Streets 30 / Library 84 / Science 96 / South 44
  - 后：未改（本轮 03 Streets 仅重排 Y02 的 80 顶点）
- **Y05 · 未改（小凹 0.02–0.05 m，info）**（桥 24 西引道 x 167.5–169.5）
  - 前：0.51/0.51/0.50/0.50/0.52
  - 后：未改

## 全量回归

- **terrain 123 点**：mean|Δ| 0.097、>0.2 13、>0.5 6（同前）；ground 0.004、hall 0、path 0.04、terrace 0.19。
- **零面积**：Terrain <1e-9 / <1e-6 = **0 / 0**；zmin −3.21 / zmax 1.91 不变；岛区 zr>0.8 = 7（iter16 同值：0.81–0.82 阈值抖动项）；桥 15 周边 zr>0.8 = 0（X01/X02 仍 0）。
- **桥 24 座**：仅 b24 A cov 0.68（斜交端面口径）超 0.9；b15 step −0.004/−0.004、cov 1.0/1.0；b24 step 0.013/0.013；b22 净空 2.11/2.37（几何未动）；桥-桥 0 对、桥-建筑 0。
- **路**：03 Streets area 330,203.9、∩blend 水 **49.4**、∩OSM 水 1,073.1、∩blend 楼 88,697.5（同前）；桥 24 桥-路重叠 6.6、桥 15 4.2（未变）。

## 最终总表（首轮 → iter18）

| 阶段 | 已关闭 | 说明 |
|---|---|---|
| 轮1–3 对齐 F01–F12 | 12 | F13 接受 |
| 轮1–3 回归 RG01–RG07 | 7 | RG08 信息 |
| 轮1–3 新发现 NF01 | 1 | NF02→N10；NF03 接受 |
| iter4 清单 N01–N09 | 9 | N10 保留·观察 |
| iter6 清单 M 项（含轻量） | 9 | M12 4/5 |
| iter7 R01/R02 → iter8 | 1 | R02 解决 |
| iter9/11 板顶 → iter10/iter12 | 2 | M02/M08 楔顶 ≤0.03 |
| iter14 X01/X02 → iter15(fix_iter14) | 2 | 岛区/桥 15 锯齿 0 |
| iter18 Y01/Y02 → fix_iter18 | 2 | 桥 15 西端 +0.42→0；桥 24 东引道单调 |

- **已关闭 ≈ 45 项（含轻量）**；**接受 15 项**（原 12 + Y03 设计台阶、Y04 台阶 sliver、Y05 小凹）；**待拍板 0**（N10 保留·观察）；**残项**：X06 水格锯齿（外观）、RES 1 共线三角（bmesh 面积 0）。

## 最终链（SHA256）

- 原始（snapshot/original）：`7475AB4995B9B8AD09EACAC681FC5F695CA45379581753B8C36DFE693795093E`
- fix/ step01..step19 → snapshot baseline（step19）：`635450CFBE28712EFD8B0CB236B5767450703AE9DC45A470D1560F905009D4BA`
- fix_iter4/final_all_fixes_iter4.blend（9 步）：`B0F113C6EC0970FA0CC0A9281B06D24EB98A05FDFFB33F8A545EED87C75EBE2B`
- fix_iter6/final_all_fixes_iter6.blend（7 步）：`29B23E5BBC7C6A8C9FFEF396F5E299B56BD78A2C659890AD260AD3C9E0C900AA`
- fix_iter8/final_all_fixes_iter8.blend（2 步）：`FBB98BE2B0407211392286ED81E2BAF9E8F1C2A5D32FE8B7DF7B7061C8630504`
- fix_iter10/final_all_fixes_iter10.blend（2 步）：`A2EAC587EF1FF125B0A2AB9D4951B5FCC8ECB17ED72AADA80DD343A8B1643C55`
- fix_iter12/final_all_fixes_iter12.blend（2 步）：`04CC870B7F69A0BEC786A77AB5B7A58A4C0FF65A0A4F82D53E21C4320D3523B1`
- fix_iter14/final_all_fixes_iter14.blend（1 步 X01/X02）：`0AD73A3848843A1A9FF9B4FA51CAC46F74C4E1D50FDC2960584B97686E1CEC38`
- fix_iter16/final_all_fixes_iter16.blend（1 步 零面积清理）：`DB0C1F8A29E5A0F8D6A08070F876BFB1FAFA248B3DBCB7261E046AF50E04B403`
- fix_iter18/final_all_fixes_iter18.blend（2 步 Y01/Y02）← 当前最佳/最终版：`8F176BB8C120838DD557EA435FC1C3114D3689982003EDE527C03902DD41F13D`

**当前最佳 = 最终版 = `fix_iter18\final_all_fixes_iter18.blend`（`8F176BB8…F13D`）**；快照 `635450CF…D4BA` 未动。

## 图 / 文件

- `overlays/b15_west_after.png`（与 iter18 `audit_iter18/overlays/b15_west_end_eyelevel.png` 同机位）、`b24_east_after.png`、`overview_iter18.png`
- `data/iter19_checks.json`、`terrain_audit.json`、`vertical_audit.json`、`bridge_penetration.json`、`metrics_*.json`、`blend_meshes.npz`
- `scripts/04_iter19_checks.py`、`02_bridge_penetration.py`、`02b_b15_24.py`、`01_export_blend.py`、`06_vertical_audit.py`、`01_terrain_audit.py`、`03_metrics.py`、`07_roads.py`
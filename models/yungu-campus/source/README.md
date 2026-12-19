# 西湖大学云谷校区 · 三维校园模型（非官方）

云谷校区的 Blender 三维模型，含地形、水系、24 座桥、主要建筑体量、道路铺装、体育馆/运动场、远景等。建模基于公开资料（航拍/卫星影像、OSM、官方新闻照片、工程附图、公开视频），并通过多轮「审计 → 修复 → 复审」迭代校准。

> 非官方项目，与西湖大学无隶属或授权关系。精度不足以用于测绘、导航或施工。

## 模型

- 文件：`model/westlake_yungu_campus_final.blend`（Blender 5.3.1 打开）
- 单位：米；Blender 坐标 x 东、y 北、z 上（z = 设计标高 − 5.70；主地坪约 z=0，常水位 z=−3.20）
- 71 个 mesh 对象 / 10 个集合 / 29 个材质 / 约 77.8 万顶点、122.8 万面；无贴图、无 UV
- 集合：`00 地形·裸地表`、`01 水系与挡墙`、`02 道路与广场`、`03 桥梁`(24 座 `04 Bridges | 01..24`)、`04 学术区`、`05 入口与公共建筑`、`06 生活区`、`07 运动设施`、`08 路灯与街具`、`09 周边与远景`

## 预览

| 总览 | 桥 15 西端（修复前→后） |
|---|---|
| ![overview](previews/overview.png) | ![b15](previews/bridge15_west_before.png) ![b15 after](previews/bridge15_west_after.png) |

| 桥 24 东引道（修复前） | 桥 24 纵剖面 |
|---|---|
| ![b24](previews/bridge24_east_before.png) | ![profile](previews/bridge24_east_profile.png) |

## 目录

- `model/` 最终模型
- `docs/` 审计与修复报告（iter14–iter18）
- `previews/` 预览图
- `scripts/` 各轮审计（audit_*）与修复（fix_*）用的 Blender/Python 脚本（脚本里写的是原工作机绝对路径，按需改路径复用）

## 使用

1. Blender 5.3.1 打开 `.blend`
2. 需要可编辑的分栋/分桥操作时，按集合或对象名（`04 Bridges | 01..24`、`10 E1..E4`、`02 Terrain`、`03 Streets and paths` 等）选择
3. 导出其他格式：在 Blender 内按需选择对象后导出（GLB/FBX/OBJ）

## 许可与来源

- **模型文件、报告、预览图**：CC BY-SA 4.0（见 `LICENSE`）
- **脚本**：MIT（见 `LICENSE-SCRIPTS`）
- 部分建筑网格（行政楼、师生服务中心、图书中心、标志塔）改编自 [woxing2023/westlake-yungu](https://github.com/woxing2023/westlake-yungu) v0.6.0（CC BY-SA 4.0）——按许可要求本仓库整体沿用 CC BY-SA 4.0，详见 `NOTICE.md`
- 参考底图：© OpenStreetMap contributors（ODbL）；Esri World Imagery、西湖大学官网及官方新闻、HENN 海茵建筑、浙江大学建筑设计研究院（UAD）、WES LandschaftsArchitektur、gooood、ArchDaily、Archina、哔哩哔哩视频——**仅作参考，未打包进仓库**
- 公开工程文件（水土保持方案报告书等）仅作参考

## 已知残余

- N10：F16 南墙断头路约 98.5 m²，按决定保留观察
- X06：M02/M08 附近 1 m 水格锯齿边（外观）
- 地形有 1 个共线三角（bmesh 判定，不影响渲染）
- 多处为照片/卫星拟合，非竣工测绘；入口楼/图书中心存在已知局部缩放

## 迭代记录

共 18 轮 audit/fix 迭代：原始 `7475AB49…` → step19 `635450CF…` → iter4 `B0F113C6…` → iter6 `29B23E5B…` → iter8 `FBB98BE2…` → iter10 `A2EAC587…` → iter12 `04CC870B…` → iter14 `0AD73A38…` → iter16 `DB0C1F8A…` → iter18 `8F176BB8C120838DD557EA435FC1C3114D3689982003EDE527C03902DD41F13D`（本仓库所附）。

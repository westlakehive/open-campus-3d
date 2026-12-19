# 西湖大学云谷校区 · 全校三维模型（yungu-campus）

非官方项目，与西湖大学无隶属或授权关系。精度不足以用于测绘、导航或施工。

## 内容

- `model.glb` — 查看器用 GLB（由 `source/westlake_yungu_campus_final.blend` 导出，glTF 2.0，Y 轴向上，米制）
- `source/westlake_yungu_campus_final.blend` — 最终 Blender 5.3.1 源文件（iter20，SHA256 `FD5858DCFD5D012883F1C68B9FB09D1CE5ECBB68FA4D5AB6146F7CEFE804A1C6`）
- `source/README.md` — 模型范围、坐标约定、残余问题、迭代记录
- `source/docs/` — 各轮审计/修复报告（iter14–iter19）
- `source/scripts/` — 审计、修复使用的 Blender/Python 脚本（路径为原工作机绝对路径，按需修改）
- `previews/` — 预览图
- `references/SOURCES.md` — 参考来源与授权说明

## 模型规模

71 个 mesh 对象 / 10 个集合 / 29 个材质 / 约 77.8 万顶点、122.8 万面；无贴图、无 UV。
集合：`00 地形·裸地表`、`01 水系与挡墙`、`02 道路与广场`、`03 桥梁`（24 座）、`04 学术区`、`05 入口与公共建筑`、`06 生活区`、`07 运动设施`、`08 路灯与街具`、`09 周边与远景`。

## 坐标

Blender：x 东、y 北、z 上，单位米；z = 设计标高 − 5.70（主地坪约 z=0，常水位 z=−3.20）。glTF 导出为 Y 轴向上。

## 许可

模型、报告、预览图：CC BY-SA 4.0（见 `source/NOTICE.md`）。脚本：MIT。
部分建筑网格（行政楼、师生服务中心、图书中心、标志塔）改编自 woxing2023/westlake-yungu v0.6.0（CC BY-SA 4.0）。
参考底图：© OpenStreetMap contributors（ODbL）。照片/视频/图纸等参考素材未分发。


## GLB 说明

GLB 与源 .blend 内容一致（含 09 周边与远景），未做任何简化或减面。约 61.9 MB（GitHub 单文件上限 100 MB；仓库 asset-guide 的 50 MB 是加载性能建议，非硬性限制）。



# 参数化建筑格式

`open-campus-3d` 推荐用纯文本 YAML 描述建筑，再由编译器生成 `model.glb`。这比多人直接改二进制 GLB 更容易 review、diff 和合并；查看器仍然加载统一编译出来的 GLB。

## 目录结构

```text
models/<slug>/
  building.yaml          # 建筑元数据、材质、部件清单
  parts/
    massing.yaml         # 主楼体块、翼楼、入口等
    roof.yaml            # 屋顶
    facade.yaml          # 窗带、立面细节
  preview.webp           # 可选
  source/                # 可选：额外脚本、参考工程
  references/            # 可选：参考素材与来源
```

`model.glb` 可以不提交到仓库，由 GitHub Actions 或本地编译生成。也可以继续直接提交 `model.glb`；如果同一目录同时存在 `building.yaml` 和 `model.glb`，构建时会以 `building.yaml` 为准并重新编译。

## 坐标与单位

- 单位：米。
- 朝向：glTF 标准的 **Y 轴向上**，地面为 `y = 0`。
- `position: [x, y, z]` 使用世界坐标；`box` 和 `cylinder` 的 `position` 是几何中心。
- `rotation: [rx, ry, rz]` 可选，单位为度，按 X → Y → Z 顺序作用。
- 不需要关心具体坐标原点：查看器打开模型后会自动居中并调整相机。

## building.yaml

```yaml
name: 图书馆
name_en: Library
description: 校园图书馆外观低模，包含主立面与入口广场。
authors: ["@your-handle"]
status: blockout
tags: [building, landmark]
license: CC-BY-SA-4.0
materials:
  wall:
    color: "#d9d4c7"
    roughness: 0.82
  glass:
    color: "#274c5e"
    roughness: 0.25
    metallic: 0.15
  roof:
    color: "#333638"
    roughness: 0.7
parts:
  - parts/massing.yaml
  - parts/roof.yaml
  - parts/facade.yaml
```

`name`、`name_en`、`description`、`authors`、`status`、`tags`、`license` 都可选。`materials` 定义 PBR 颜色材质；颜色支持 `#rgb`、`#rrggbb`。如果某部件没写 `material`，使用 `default`；没有定义 `default` 时自动使用浅灰色。

## 部件文件

部件文件可以包含 `parts` 列表，也可以直接是一组部件对象。每个部件支持以下 primitive：

### box

```yaml
- id: main-block
  primitive: box
  size: [32, 13, 18]        # x 宽、y 高、z 深
  position: [0, 6.5, 0]     # 中心点
  material: wall
```

### cylinder

```yaml
- id: corner-tower
  primitive: cylinder
  radius: 3.5
  height: 16
  segments: 24
  position: [-18, 8, -12]
  material: wall
```

### extrude

把 XY 平面上的简单多边形沿本地 Z 轴挤出，适合山墙、坡屋顶、异形体块。

```yaml
- id: main-gable-roof
  primitive: extrude
  profile: [[-17, 13.8], [17, 13.8], [0, 16.2]]
  depth: 20
  position: [0, 0, 0]
  material: roof
```

### array

沿一个方向重复子部件，适合柱列、窗带和重复立面模块。

```yaml
- id: entrance-columns
  primitive: array
  count: 4
  step: [3, 0, 0]
  position: [-4.5, 2, 11.2]
  child:
    primitive: box
    size: [0.45, 4, 0.45]
    material: wall
```

`child` 可以有自己的 `position`、`rotation` 和 `material`；如果没写材质，会继承 `array` 的 `material`。

## 编译与本地查看

```bash
python3 scripts/compile_model.py models/<slug>
python3 scripts/build_site.py --out _site
python3 -m http.server 8000 -d _site
```

`compile_model.py` 默认把结果写到 `models/<slug>/model.glb`，也可以 `--out` 指定临时路径。`build_site.py --check` 会在临时目录里检查所有文本模型并编译，不会改动仓库。

## 直接提交 GLB

如果不方便写参数，仍然可以直接提交 `models/<slug>/model.glb` 和可选 `metadata.json`。这种方式适合手工建模或复杂模型；但同一栋楼多人协作时，优先使用 `building.yaml + parts/*.yaml`，这样 Git 才能正常合并和 review。

## mesh：保留高细节 GLB 子部件

参数描述不了复杂装饰、曲面或贴图材质时，把一个或多个 GLB 文件放在模型目录的 `source/details/` 下，再用 `primitive: mesh` 引用：

```yaml
- id: entrance-detail
  primitive: mesh
  file: source/details/entrance.glb
  position: [0, 0, 9]
  rotation: [0, 90, 0]
  # nodes 可选：只导入指定节点（节点名或节点序号）
  nodes: [entrance-roof, decorated-door]
```

编译规则：

- 保留 `mesh` 文件中的原始几何、法线、UV、材质和内嵌 PNG/JPEG 贴图；
- `position` 和 `rotation` 会叠加到该 GLB 的节点世界变换上；
- `nodes` 可以过滤只导入某些节点；不写则导入该文件所有 mesh 节点；
- `mesh` 也可以放在 `array.child` 中重复，例如重复的装饰窗或柱头；
- 目前不支持 Draco/KTX2 压缩、外部 URI 贴图、skinning 或 morph targets；遇到这些情况请先在 Blender 中重新导出为普通内嵌 GLB。

推荐混合模式：

```text
parts/massing.yaml    # 体块用 box/extrude
parts/facade.yaml     # 规则窗带用 array
parts/details.yaml    # 复杂细节用 mesh 引用 source/details/*.glb
```

## 部件级协作字段

每个 part 可以额外写不被编译器消费的协作字段，例如 `owner`、`reviewer`、`notes`，方便 Issue/PR 中明确负责人：

```yaml
- id: roof
  owner: "@alice"
  reviewer: "@bob"
  primitive: extrude
  profile: [[-17, 13.8], [17, 13.8], [0, 16.2]]
  depth: 20
  material: roof
```

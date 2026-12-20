# YAML 校园模型原型（无损源 + 程序化图元）

思路：把模型拆成「文本 YAML 描述 + 无损网格部件（.npz）」，YAML 管元数据、归属、变换、材质、组件清单；网格数据以无损方式放在 `parts/`。可以逐步把要参数化的楼改成 YAML 图元（box / prism / cylinder），不丢的细节继续用无损 mesh 部件保存。

## 结构

```
yaml_proto/
  campus/
    campus.yaml          # 71 个对象的清单
    materials.yaml       # 29 个材质（颜色/金属度/粗糙度/自发光）
    objects/<slug>.yaml  # 每个对象一个：id、原名、集合、transform(4x4)、材质槽、parts
    parts/<slug>.npz     # 无损网格：verts float32、face_sizes、face_verts、mat_idx
  compile.py             # 读 YAML -> 解析成 JSON -> 调 Blender 构建
  blender_build.py       # Blender 端：建材质、网格、集合、变换；支持 mesh 部件与图元
  verify_roundtrip.py    # 回编译后与源 blend 逐对象比对
```

## 用法

```powershell
# 1) 反编译：当前 iter20 最终 blend → YAML + parts（已执行）
blender --background --factory-startup --python export_yaml.py
# 2) 编译
python compile.py compiled_campus.blend
#   带 GLB：
python compile.py compiled_campus.blend compiled_campus.glb
# 3) 往返校验
blender --background --factory-startup --python verify_roundtrip.py -- compiled_campus.blend
```

## 校验结果（iter20 基线）

`VERIFY ok 71 bad 0 src 71 dst 71` —— 71 个对象全部逐顶点/逐面/材质槽/变换一致（777,795 顶点、1,227,691 面、29 材质）。
GLB 导出尺寸 61.9 MB（含周边远景），与 blend 导出同量级。

## 原生图元（给新建筑 blockout 用）

```yaml
parts:
  - kind: primitives
primitives:
  - id: main-block
    primitive: box
    size: [32, 18, 13]
    position: [0, 0, 6.5]
    material: wall
  - id: tower
    primitive: cylinder
    radius: 4
    height: 28
    segments: 24
    position: [12, 6, 13]
    material: glass
  - id: wing
    primitive: prism
    profile: [[-10, 0], [10, 0], [14, 6], [-6, 6]]
    height: 8
    position: [-18, 0, 0]
    material: glass
```

`demo_primitives.glb` 是这段 YAML 生成的示例（box + cylinder + prism 三个图元，一个对象）。

## 不丢细节的做法

- 既有 71 个对象全部当作无损 mesh 部件存进 `parts/*.npz`（float32 顶点、面顶点序列、材质索引），YAML 里按对象引用，没有任何简化/减面/合并。
- 之后哪个楼想参数化，就把它的部分或全部替换为 `primitives` 列表（box/prism/cylinder…），或者新加 `loft`/`array` 等图元；没替换的仍按原 mesh 保真。
- 源 .blend 不动；所有 YAML/parts 是派生物，可随时从源重新导出。

## 许可

沿用模型本体：CC BY-SA 4.0（详见 `../github_repo/LICENSE` 与 `../github_repo/NOTICE.md`）。

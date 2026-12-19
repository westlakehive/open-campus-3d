# 建模与文件规范

这份文档给想提交模型的同学一个省心的默认做法。推荐**参数化文本优先**：用 `building.yaml + parts/*.yaml` 描述建筑，编译成 GLB；也允许直接提交 `model.glb`。

## 目录与命名

```text
models/<slug>/
  building.yaml          # 推荐：元数据、材质、部件清单
  parts/
    massing.yaml         # 体块
    roof.yaml            # 屋顶
    facade.yaml          # 立面、窗带
    entrance.yaml        # 入口
  model.glb              # 可选的直接提交或编译产物
  metadata.json          # 直接提交 GLB 时的可选元数据
  preview.webp           # 推荐：模型卡片预览
  source/                # 可选：prompt、脚本、.blend
  references/            # 可选：素材来源与授权说明
```

- `<slug>` 建议使用小写英文、数字和连字符，例如 `library`、`student-center`、`main-gate`。
- 以 `_` 开头的目录会被构建脚本忽略，`models/_template` 和 `models/_example` 是模板/示例。
- 多个同学做同一栋楼时，优先每人负责一个 `parts/<part>.yaml` 文件。

## 参数化模型

完整语法见 [parameter-format.md](./parameter-format.md)。最小示例：

```yaml
# building.yaml
name: 图书馆
name_en: Library
materials:
  wall: { color: "#d9d4c7", roughness: 0.82 }
  roof: { color: "#333638", roughness: 0.7 }
parts:
  - parts/massing.yaml
```

```yaml
# parts/massing.yaml
parts:
  - id: main-block
    primitive: box
    size: [32, 13, 18]
    position: [0, 6.5, 0]
    material: wall
  - id: roof-slab
    primitive: box
    size: [34, 0.8, 20]
    position: [0, 13.4, 0]
    material: roof
```

约定：

- 单位米制，Y 轴向上，地面 `y = 0`。
- `box` / `cylinder` 的 `position` 是几何中心；`rotation` 为度数、XYZ 顺序。
- 可用 primitive：`box`、`cylinder`、`extrude`、`array`、`mesh`。
- `array` 用于柱列、窗带、重复立面，减少重复 YAML。
- `mesh` 用于保留复杂细节的 GLB 子部件，例如入口装饰、雕塑、贴图材质；保留原几何、UV 和贴图。
- 编译器生成标准 glTF 2.0 `model.glb`，查看器加载它；`model.glb` 可以只作为构建产物，不必提交。

## 直接提交 GLB

```text
models/<slug>/
  model.glb
  metadata.json
  preview.webp
```

- `model.glb` 必须是 glTF 2.0 二进制。
- 推荐米制、Y 轴向上、真实比例；查看器会自动居中并适配相机，不强制原点。
- 没有 `metadata.json` 也可以；标题使用目录名。
- 单个 `.glb` 建议控制在 50 MB 以内，优先压缩贴图、合并冗余节点；不会硬性拦截。
- 以公开可查的建筑外观、公共空间和场地关系为主；不要包含内部平面图、安防布置、个人隐私或未授权素材。

### metadata.json 字段

```json
{
  "name": "图书馆",
  "name_en": "Library",
  "description": "校园图书馆外观低模，包含主立面与入口广场。",
  "authors": ["@your-handle"],
  "status": "blockout",
  "tags": ["building", "landmark"],
  "license": "CC-BY-SA-4.0"
}
```

所有字段可选。`authors` 可以是字符串或数组，`tags` 可以是字符串或数组。

## 参考素材与授权

- 只使用你有权分享的图片、截图、图纸和资料。
- 在 `references/` 中附 `SOURCES.md`，写清来源与授权。
- 不能按 CC BY-SA 4.0 再分发的素材不要放进仓库，只记录链接和说明。
- 不要提交个人身份信息或非公开的校园内部资料。

## 本地检查

```bash
python3 -m pip install -r requirements.txt
python3 scripts/build_site.py --check
python3 scripts/build_site.py --out _site
python3 -m http.server 8000 -d _site
```

`--check` 会编译所有 `building.yaml` 模型，并检查直接提交的 `model.glb` 文件头；不会强制特定坐标原点、面数或建模工具。

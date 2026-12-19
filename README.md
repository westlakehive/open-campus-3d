# Open Campus 3D

由 [WestlakeHive](https://github.com/westlakehive) 社区发起的开源 3D 校园建模项目。我们想用 GPT、Blender 和任何顺手的工具，把西湖大学校园里的建筑、公共空间和景观做成一组可在线浏览、可继续修改、可共同维护的开放 3D 作品。

- 在线预览：<https://westlakehive.github.io/open-campus-3d/>
- 参与贡献：[CONTRIBUTING.md](./CONTRIBUTING.md)
- 参数化建筑格式：[docs/parameter-format.md](./docs/parameter-format.md)
- 建模与素材规范：[docs/asset-guide.md](./docs/asset-guide.md)
- GPT 建模流程：[docs/gpt-workflow.md](./docs/gpt-workflow.md)
- GLB 反向参数化：[docs/reverse-engineering.md](./docs/reverse-engineering.md)
- 认领一栋建筑：<https://github.com/westlakehive/open-campus-3d/issues/new?template=claim-building.yml>

项目还在早期搭建阶段。查看器、参数化编译器、贡献流程和模板已经准备好，正在等待第一批校园模型。

## 推荐协作方式：纯文本参数编译 GLB

多人可能同时做同一栋楼。直接改二进制 GLB 很难合并，所以我们推荐把建筑拆成可 review 的 YAML 参数，由 GitHub Actions 自动编译成 GLB：

```text
models/library/
  building.yaml          # 元数据、材质、部件清单
  parts/
    massing.yaml         # 主楼、翼楼、入口等体块
    roof.yaml            # 屋顶
    facade.yaml          # 窗带、柱列、立面细节
  preview.webp           # 可选
  source/                # 可选：额外脚本、参考工程
  references/            # 可选：参考素材与来源
```

`building.yaml` 示例：

```yaml
name: 图书馆
name_en: Library
description: 校园图书馆外观低模，包含主立面与入口广场。
authors: ["@your-handle"]
status: blockout
tags: [building, landmark]
materials:
  wall: { color: "#d9d4c7", roughness: 0.82 }
  glass: { color: "#274c5e", roughness: 0.25, metallic: 0.15 }
  roof: { color: "#333638", roughness: 0.7 }
parts:
  - parts/massing.yaml
  - parts/roof.yaml
  - parts/facade.yaml
```

`parts/massing.yaml` 示例：

```yaml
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

支持的 primitive：`box`、`cylinder`、`extrude`、`array`、`mesh`。其中 `mesh` 可以引用保留高细节的 GLB 子部件（保留原几何、UV、材质和内嵌贴图）；坐标使用米制、Y 轴向上，详细说明见 [docs/parameter-format.md](./docs/parameter-format.md)。仓库里还有可直接复制的 [models/_example](./models/_example/) 示例。

编译和本地查看：

```bash
python3 -m pip install -r requirements.txt
python3 scripts/compile_model.py models/library
python3 scripts/build_site.py --out _site
python3 -m http.server 8000 -d _site
```

打开 <http://127.0.0.1:8000/>。`python3 scripts/build_site.py --check` 会编译并检查所有文本模型，但不会写入仓库。

## 也可以直接提交 GLB

不想写参数也可以继续提交：

```text
models/<slug>/
  model.glb              # glTF 2.0 二进制
  metadata.json          # 可选：标题、作者、简介、状态、标签
  preview.webp           # 推荐：卡片预览图
  source/                # 可选
  references/            # 可选
```

查看器会直接加载 `model.glb`。如果同一目录同时有 `building.yaml`，构建时会以文本参数为准重新编译。

已有 GLB 想要迁移到参数格式，可以用半自动工具生成混合草稿：规则方块转成 `box` 参数，复杂几何/贴图节点原样保留为 `mesh` 子部件，并复制原 GLB 到 `source/original.glb`：

```bash
python3 scripts/glb_to_params.py input.glb --out models/library --name "图书馆"
```

这样既能参数化主体、方便多人合并，又不会在自动转换时把细节降级成盒子。详见 [docs/reverse-engineering.md](./docs/reverse-engineering.md)。

## 多人做同一栋楼怎么协作

1. 在 Issue 认领到“楼 + 部件”，例如 `[Model] 图书馆 / 屋顶`、`[Model] 图书馆 / 主立面`。
2. 不同人分别修改 `parts/roof.yaml`、`parts/facade.yaml`，Git 正常 diff 和合并。
3. 一个 PR 只改一个部件或一次装配清单。
4. 如果两个人做了整栋楼的竞争方案，先比较；更好的局部可以拆成部件合并进主方案。
5. 共用的材质、坐标和部件列表放在 `building.yaml`，由认领该楼的维护者定期整合。

## 项目约定

- 模型以建筑外观、公共空间和场地关系为主；请不要提交内部平面图、安防细节、个人隐私，或未取得授权的图片、图纸与模型素材。
- 参考素材放在 `references/` 并记录来源，不确定能否再分发的文件只放链接。
- 单个 GLB 建议尽量控制在 50 MB 以内，贴图优先压缩；不会在 CI 中硬性拦截。
- 参数文件、脚本、文档和素材都使用 Git 正常提交，不需要把 `.blend` 或贴图塞进单个二进制里。

## 目录结构

```text
.github/          Issue / PR 模板与 GitHub Actions
docs/             参数格式、资产规范、GPT 工作流和 GLB 反向转换说明
models/           所有模型条目与 _example 示例
scripts/          compile_model.py、build_site.py、glb_to_params.py
site/             Three.js 静态查看器
templates/        Blender 起步脚本与 GPT prompt 模板
```

## 许可与署名

- 模型、预览图和文档：CC BY-SA 4.0（见 [LICENSES/CC-BY-SA-4.0.txt](./LICENSES/CC-BY-SA-4.0.txt)）
- 脚本与查看器代码：Apache-2.0（见 [LICENSES/Apache-2.0.txt](./LICENSES/Apache-2.0.txt)）

提交贡献即表示你同意按上述许可发布自己的作品。参考图片、图纸和第三方素材请注明来源与授权；不要上传无权再分发的文件。

---

## English overview

**Open Campus 3D** is an open-source, community-driven 3D campus modeling project by [WestlakeHive](https://github.com/westlakehive). The recommended collaboration format is text-first: describe buildings in `building.yaml` and `parts/*.yaml`, then compile them to glTF 2.0 GLB via `python3 scripts/compile_model.py models/<slug>`. Direct `model.glb` submissions are still supported.

- Live preview: <https://westlakehive.github.io/open-campus-3d/>
- Contribution guide: [CONTRIBUTING.md](./CONTRIBUTING.md)
- Parameter format: [docs/parameter-format.md](./docs/parameter-format.md)
- Asset guide: [docs/asset-guide.md](./docs/asset-guide.md)
- GPT workflow: [docs/gpt-workflow.md](./docs/gpt-workflow.md)
- GLB to parameters: [docs/reverse-engineering.md](./docs/reverse-engineering.md)

Models, previews, and docs are licensed under CC BY-SA 4.0; scripts and viewer code are licensed under Apache-2.0.

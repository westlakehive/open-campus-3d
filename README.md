# Open Campus 3D

由 [WestlakeHive](https://github.com/westlakehive) 社区发起的开源 3D 校园建模项目。我们想用 GPT、Blender 和任何顺手的工具，把西湖大学校园里的建筑、公共空间和景观做成一组可在线浏览、可继续修改、可共同维护的开放 3D 作品。

- 在线预览：<https://westlakehive.github.io/open-campus-3d/>
- 参与贡献：[CONTRIBUTING.md](./CONTRIBUTING.md)
- 建模与文件规范：[docs/asset-guide.md](./docs/asset-guide.md)
- GPT 建模流程：[docs/gpt-workflow.md](./docs/gpt-workflow.md)
- 认领一栋建筑：<https://github.com/westlakehive/open-campus-3d/issues/new?template=claim-building.yml>

项目还在早期搭建阶段。查看器、贡献流程和模板已经准备好，正在等待第一批建筑与场地模型。

## 我们在做什么

- 用低门槛的方式制作可公开浏览的校园 3D 模型。
- 鼓励用 GPT 生成或修改 Blender Python 脚本，也欢迎纯手工建模、其他 AI 工具和任意导出流程。
- 每个模型按建筑/场地独立存放，方便认领、迭代、复用和在线加载。
- 统一通过一个轻量静态查看器展示，不要求贡献者部署自己的网站。

模型以建筑外观、公共空间和场地关系为主。请不要提交内部平面图、安防细节、个人隐私，或没有授权的图片、图纸与模型素材。

## 怎么参与

1. 在 Issue 里认领一栋建筑或场地，也可以直接提交 PR。
2. 收集公开可用的参考图、尺寸或文字描述。
3. 用 GPT + Blender、手工建模或其他工具完成模型，并导出为 GLB。
4. 把模型放进 `models/<slug>/`，可以附加预览图、元数据、生成脚本和参考素材。
5. 运行 `python3 scripts/build_site.py --check`，然后提交 PR。

查看器会自动读取模型目录并生成首页目录，不需要改前端代码。

## 模型目录

```text
models/
  <slug>/
    model.glb          # 必需：导出的 3D 模型
    metadata.json      # 推荐：名称、作者、简介等
    preview.webp       # 可选：卡片预览图
    source/            # 可选：GPT prompt、Blender 脚本、.blend、源工程
    references/        # 可选：你有权使用的公开参考素材或来源说明
```

- `<slug>` 建议使用小写英文、数字和连字符，例如 `library`、`main-gate`。
- 只有一个 `model.glb` 也能被查看器加载；没有 `metadata.json` 时，标题会暂时使用目录名。
- GLB 推荐使用 glTF 2.0、米制、真实比例、Y 轴向上；查看器会自动居中和调整视角，不强制固定坐标原点。
- 单个模型建议尽量控制在 50 MB 以内，贴图优先压缩；这只是性能建议，不会硬性拦截。
- 复制 `models/_template/` 可以快速开始一个新条目。

`metadata.json` 示例：

```json
{
  "name": "图书馆",
  "name_en": "Library",
  "description": "校园图书馆外观低模，包含主立面与入口广场。",
  "authors": ["@your-handle"],
  "status": "blockout",
  "tags": ["building", "landmark"],
  "source": "source/build_model.py",
  "license": "CC-BY-SA-4.0"
}
```

所有字段都可以按需要增减。查看器会读取 `name`、`name_en`、`description`、`authors`、`status`、`tags` 和 `source`，未填写的字段使用默认值。

## 本地预览

仓库使用无构建依赖的静态查看器，只需要 Python 3：

```bash
python3 scripts/build_site.py --out _site
python3 -m http.server 8000 -d _site
```

打开 <http://127.0.0.1:8000/>。`python3 scripts/build_site.py --check` 只做文件检查，不会生成站点。

## 目录结构

```text
.github/          Issue / PR 模板与 GitHub Actions
docs/             资产规范、GPT 工作流和参考素材说明
models/           所有模型条目
scripts/          生成目录和站点、检查模型文件
site/             Three.js 静态查看器
templates/        Blender 起步脚本与 GPT prompt 模板
```

## 许可与署名

- 模型、预览图和文档：CC BY-SA 4.0（见 [LICENSES/CC-BY-SA-4.0.txt](./LICENSES/CC-BY-SA-4.0.txt)）
- 脚本与查看器代码：Apache-2.0（见 [LICENSES/Apache-2.0.txt](./LICENSES/Apache-2.0.txt)）

提交贡献即表示你同意按上述许可发布自己的作品。参考图片、图纸和第三方素材请注明来源与授权；不要上传无权再分发的文件。

---

## English overview

**Open Campus 3D** is an open-source, community-driven 3D campus modeling project by [WestlakeHive](https://github.com/westlakehive). We want to build a shared, browsable collection of Westlake University buildings, public spaces, and landscape using GPT, Blender, or any other modeling workflow.

Everyone is welcome to contribute. Add a GLB file under `models/<slug>/model.glb` (and optionally `metadata.json`, a preview image, source scripts, or references), run `python3 scripts/build_site.py --check`, and open a pull request. A minimal Three.js viewer automatically discovers models and publishes to GitHub Pages.

- Live preview: <https://westlakehive.github.io/open-campus-3d/>
- Contribution guide: [CONTRIBUTING.md](./CONTRIBUTING.md)
- Asset guide: [docs/asset-guide.md](./docs/asset-guide.md)
- GPT workflow: [docs/gpt-workflow.md](./docs/gpt-workflow.md)

Models, previews, and docs are licensed under CC BY-SA 4.0; scripts and viewer code are licensed under Apache-2.0.

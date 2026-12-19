# 参与 Open Campus 3D

欢迎任何形式的贡献：建筑参数、完整 GLB、预览图、GPT prompt、脚本、文档或查看器改进。推荐先用文本参数协作，也允许直接提交 `model.glb`。

## 方式 A：提交参数化建筑（推荐）

适合多人协作、GPT 改动和长期维护。

1. 在 Issue 认领一栋建筑或一个部件；也可以直接开 PR。
2. 复制 `models/_example/` 或 `models/_template/` 到 `models/<slug>/`。
3. 修改 `building.yaml`，把几何体放在 `parts/*.yaml`：
   - 坐标使用米制、Y 轴向上；
   - 可用 `box`、`cylinder`、`extrude`、`array`；复杂/带贴图的细节用 `mesh` 引用 `source/details/*.glb`，保留原几何和贴图；
   - 多人做同一栋楼时，按 `roof.yaml`、`facade.yaml`、`entrance.yaml` 拆分。
4. 在本地编译和检查：

   ```bash
   python3 -m pip install -r requirements.txt
   python3 scripts/compile_model.py models/<slug>
   python3 scripts/build_site.py --check
   python3 scripts/build_site.py --out _site
   python3 -m http.server 8000 -d _site
   ```

5. 提 PR。CI 会用固定流程重新编译并检查所有模型。

参数格式和所有 field 的说明见 [docs/parameter-format.md](./docs/parameter-format.md)。

## 方式 B：直接提交 GLB

适合手工 Blender、其他 AI 3D 工具，或参数暂时描述不了的复杂模型。

```text
models/<slug>/
  model.glb
  metadata.json    # 可选
  preview.webp     # 推荐
  source/          # 可选
  references/      # 可选
```

要求很宽松：

- `model.glb` 为 glTF 2.0 二进制文件即可；建议米制、Y 轴向上、真实比例，但查看器会自动居中适配。
- 没有 `metadata.json` 也能显示，标题先用目录名。
- 建议写 `name`、`authors`、`description`，并补一张预览图。
- 如果以后想改成参数化协作，可以用 `python3 scripts/glb_to_params.py` 生成混合草稿：规则方块转成参数，复杂细节自动保留为 `mesh` 子部件。

## 同楼多人协作建议

- Issue 细分到“楼 + 部件”，例如 `[Model] 图书馆 / 屋顶`。
- 不同人改不同 `parts/*.yaml` 文件，合并冲突最小。
- 一个 PR 只做一个部件或一次装配修改；共用坐标和材质放在 `building.yaml`。
- 两个人做了同楼的完整方案时，先在 PR/Issue 中对比，再把好的局部拆成 part 合入主方案。

## 素材与隐私

- 参考素材请使用自己有权限分享的内容，并在 `references/SOURCES.md` 中写明来源。
- 不要提交内部平面图、安防细节、个人隐私或未授权的图片、图纸和模型。
- 无法再分发的素材只记录链接，不要把原文件放进仓库。

## 修改查看器与脚本

查看器在 `site/`，脚本在 `scripts/`。修改后请运行：

```bash
python3 scripts/build_site.py --check
python3 scripts/build_site.py --out _site
```

GitHub Actions 会检查模型编译、GLB 文件头和静态站点构建。查看器通过 CDN 加载 Three.js，不需要 Node 构建。

## 许可

- 模型、预览图、文档与参考说明：CC BY-SA 4.0
- 脚本与查看器代码：Apache-2.0

提交 PR 即表示你同意按仓库中的许可发布贡献内容。

---

## English summary

Contributions are welcome as parameterized YAML (`building.yaml` + `parts/*.yaml`) or direct `model.glb` files. For multi-person work on the same building, split the work into separate part files and claim the building and part in an Issue.

Run `python3 scripts/build_site.py --check` before opening a PR. Use only reference material you have the right to share; do not submit internal floor plans, security details, or private data.

Models, previews, and docs are licensed under CC BY-SA 4.0; scripts and viewer code are licensed under Apache-2.0.

# 参与 Open Campus 3D

欢迎任何形式的贡献：一栋完整的建筑、一个场地体块、一张更准确的预览图、一段 GPT prompt、一个 Blender 脚本，或者对查看器和文档的改进。

流程保持轻量。你可以先在 Issue 里认领，也可以直接提交 PR；没有贡献过 3D 模型也没关系。

## 提交一个模型

1. 在 Issue 里说明想做哪栋建筑或场地。模板：[认领建筑](https://github.com/westlakehive/open-campus-3d/issues/new?template=claim-building.yml)。
2. 新建目录 `models/<slug>/`，`<slug>` 建议是小写英文、数字和连字符，例如 `library`。
3. 放入 `model.glb`。可以额外放入：
   - `metadata.json`：标题、作者、简介、状态、标签等；
   - `preview.webp`（或 `preview.png` / `preview.jpg`）：卡片预览图；
   - `source/`：Blender Python、`.blend`、prompt 或其他源文件；
   - `references/`：参考图、链接、尺寸笔记和素材授权说明。
4. 在本地运行检查：

   ```bash
   python3 scripts/build_site.py --check
   python3 scripts/build_site.py --out _site
   python3 -m http.server 8000 -d _site
   ```

   打开 <http://127.0.0.1:8000/> 确认模型能显示。

5. 提交 PR。PR 模板会提醒你检查文件是否完整、素材是否有授权。

## 模型与素材约定

- 最终统一使用 glTF 2.0 的 `.glb` 文件，方便查看器直接加载。
- 推荐米制、真实比例、Y 轴向上，但不会因为坐标约定不同拒绝模型；查看器会自动适配大小和位置。
- 没有 `metadata.json` 也可以提交；查看器会先用目录名作为标题。建议至少写上 `name`、`authors` 和一句 `description`。
- 参考素材请使用自己有权限使用的内容，并在 `references/` 或 PR 描述中说明来源。不要提交内部平面图、安防细节、个人隐私或未授权文件。
- 模型尺寸和外观可以逐步迭代，不必第一次就做到很精细。

## 修改查看器与脚本

查看器在 `site/`，站点生成与检查脚本在 `scripts/build_site.py`。修改后请运行：

```bash
python3 scripts/build_site.py --check
python3 scripts/build_site.py --out _site
```

GitHub Actions 会在 PR 中检查所有模型的 `model.glb` 是否存在、是否为合法 GLB 文件，并验证静态站点能否正常生成。查看器使用 Three.js CDN，不需要 Node 构建。

## 许可

- 模型、预览图、文档与参考说明：CC BY-SA 4.0
- 脚本与查看器代码：Apache-2.0

提交 PR 即表示你同意按仓库中的许可发布贡献内容。

---

## English summary

Contributions are welcome in any form: a building or site model, preview image, GPT prompt, Blender script, or a viewer/documentation improvement.

Add `models/<slug>/model.glb` (optionally with `metadata.json`, `preview.*`, `source/`, and `references/`), run `python3 scripts/build_site.py --check`, then open a pull request. A minimal `metadata.json` is optional; the viewer falls back to the directory name. Only use reference material you have the right to share, and do not submit internal floor plans, security details, or private data.

Models, previews, and documentation are licensed under CC BY-SA 4.0; scripts and viewer code are licensed under Apache-2.0.

# 建模与文件规范

这份文档给想提交模型的同学一个省心的默认做法。规范尽量宽松：查看器最重要的输入只有一个合法的 `model.glb`，其他文件都是为了让模型更容易被找到、理解和继续迭代。

## 目录与命名

每个建筑或场地一个目录：

```text
models/<slug>/
  model.glb
  metadata.json
  preview.webp
  source/
  references/
```

- `<slug>` 建议使用小写英文、数字和连字符，例如 `library`、`student-center`、`main-gate`。
- 以 `_` 开头的目录会被脚本忽略，`models/_template/` 是复制用的模板。
- 不在 `models/` 顶层直接堆放 `.glb` 文件。

## 必需文件与可选文件

| 文件 | 是否必需 | 说明 |
| --- | --- | --- |
| `model.glb` | 必需 | glTF 2.0 二进制文件，查看器直接加载。 |
| `metadata.json` | 可选 | 不提供时，标题使用目录名，其他字段使用默认值。 |
| `preview.webp` / `preview.png` / `preview.jpg` | 可选 | 模型列表卡片使用；建议横版 1200×800 左右，首张发现即可。 |
| `source/` | 可选 | 推荐放 GPT prompt、Blender Python、`.blend` 或其他生成工程。 |
| `references/` | 可选 | 参考照片、截图、来源链接、尺寸笔记和授权说明。 |

不要求一定用 GPT 或 Blender。手工建模、程序化生成、其他 AI 3D 工具都可以，只要最终导出的 GLB 可以被查看器读取。

## 模型约定

以下是推荐做法，不是硬性拦截条件：

- 格式：glTF 2.0 的 `.glb`，单文件自包含纹理最省事。
- 单位：米制，真实比例；可以在 `metadata.json` 的 `units` 字段说明。
- 朝向：推荐 Y 轴向上（glTF 默认），但查看器会自动居中与调整相机。
- 原点：不强制；查看器会自动把模型底部放到地面网格上。
- 大小：建议单个 `.glb` 控制在 50 MB 以内，优先合并冗余节点、压缩贴图。超过限制不会让 CI 失败，但会影响在线加载速度。
- 外观：以公开可查的建筑外观、公共空间和场地关系为主；不要包含内部平面图、安防布置、个人隐私或未授权的素材。

## metadata.json 字段

所有字段都是可选的，只写你知道的部分即可。

```json
{
  "name": "图书馆",
  "name_en": "Library",
  "description": "校园图书馆外观低模，包含主立面与入口广场。",
  "authors": ["@your-handle"],
  "status": "blockout",
  "tags": ["building", "landmark"],
  "source": "source/build_model.py",
  "license": "CC-BY-SA-4.0",
  "units": "meters",
  "up_axis": "Y",
  "notes": "使用公开照片估算比例，未建模室内。"
}
```

| 字段 | 说明 |
| --- | --- |
| `name` | 卡片显示名称，支持中文或英文。 |
| `name_en` | 可选英文名称，查看器会作为副标题显示。 |
| `description` | 一句到几句话的简介。 |
| `authors` | 作者 GitHub 用户名或署名，字符串或数组均可。 |
| `status` | 建议值：`idea`、`blockout`、`review`、`stable`。 |
| `tags` | 标签字符串或数组，例如 `building`、`landscape`、`landmark`。 |
| `source` | 源文件路径或链接，例如 `source/build_model.py`。 |
| `license` | 默认 `CC-BY-SA-4.0`，如有特殊情况请写明。 |
| `units` / `up_axis` | 单位和朝向说明。 |
| `notes` | 其他备注。 |

## 参考素材与授权

- 只使用你有权分享的图片、截图、图纸和资料。
- 在 `references/` 中附一个 `SOURCES.md` 或链接列表，写清楚来源与授权。
- 如果参考素材本身不能按 CC BY-SA 4.0 再分发，请不要把它放进仓库，只记录链接和说明。
- 不要提交可以识别个人身份的数据，也不要提交非公开的校园内部资料。

## 本地检查

```bash
python3 scripts/build_site.py --check
python3 scripts/build_site.py --out _site
python3 -m http.server 8000 -d _site
```

`--check` 会确认每个条目都有 `model.glb`、GLB 文件头合法、`metadata.json` 是合法 JSON。它不会限制你的建模方式、面数或坐标原点。

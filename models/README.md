# Models

每个建筑或场地一个子目录。构建脚本会忽略 `_template`、`_example` 等以下划线开头的目录。

推荐：参数化文本

```text
models/my-building/
  building.yaml
  parts/
    massing.yaml
    roof.yaml
    facade.yaml
  preview.webp          # 可选
  source/               # 可选
  references/           # 可选
```

也支持直接提交 GLB：

```text
models/my-building/
  model.glb
  metadata.json         # 可选
  preview.webp          # 可选
```

复制模板快速开始：

```bash
cp -R models/_template models/<slug>
```

完整说明见 [docs/parameter-format.md](../docs/parameter-format.md) 和 [docs/asset-guide.md](../docs/asset-guide.md)。

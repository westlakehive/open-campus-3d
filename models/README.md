# Models

每个建筑或场地一个子目录。查看器会忽略 `_template` 等以下划线开头的目录。

最小可用条目：

```text
models/my-building/
  model.glb
```

推荐包含：

```text
models/my-building/
  model.glb
  metadata.json
  preview.webp
  source/
  references/
```

复制 `_template` 开始新条目：

```bash
cp -R models/_template models/<slug>
```

详见 [docs/asset-guide.md](../docs/asset-guide.md)。

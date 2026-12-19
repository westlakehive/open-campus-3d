# 模型条目模板

复制这个目录并改名为 `<slug>`：

```bash
cp -R models/_template models/my-building
```

参数化方式（推荐）：

1. 修改 `building.yaml` 的名称、作者和部件列表；
2. 修改 `parts/massing.yaml`，可以继续拆出 `roof.yaml`、`facade.yaml`、`entrance.yaml`；
3. 运行 `python3 scripts/build_site.py --check` 编译检查；
4. 可选添加 `preview.webp`、`source/`、`references/`。

如果直接提交 `model.glb`，可以把 `building.yaml` 删掉并参考 `metadata.json` 补充元数据。

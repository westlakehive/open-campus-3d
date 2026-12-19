# 把已有 GLB 反向转成参数草稿

仓库提供一个半自动的**混合反向工具**：

```bash
python3 scripts/glb_to_params.py input.glb \
  --out models/<slug> \
  --name "图书馆" \
  --author "@your-handle"
```

它不会把 22MB 模型全部粗暴压成盒子，而是按节点判断：

- 轴对齐、无贴图、恰好为长方体的简单节点 → 转成 `box` 参数；
- 旋转节点、非箱体（坡屋顶、阵列、窗户细节等）、带贴图材质或复杂几何 → 原样保留为 `primitive: mesh`；
- 原始 GLB 复制到 `source/original.glb`，复杂节点直接引用它，保留原几何、UV、材质和内嵌贴图。

生成结果：

```text
models/<slug>/
  building.yaml
  parts/
    imported.yaml       # 已参数化的 box（如果有）
    details.yaml        # 保留的细节 mesh 引用
  source/
    original.glb        # 原模型，供 details.yaml 引用
  conversion-report.md
```

示例 `parts/details.yaml`：

```yaml
parts:
  - id: preserved-details
    primitive: mesh
    file: source/original.glb
    nodes: [main-gable-roof, window-row-low, entrance-detail]
```

## 后续编辑

- 规则体块继续在 `parts/imported.yaml` 或拆出的 `parts/massing.yaml` 中改参数；
- 复杂节点保留细节，不会丢贴图或变成粗糙盒子；
- 如果后续想把某个复杂节点参数化，可以单独复制/拆出该节点，转成 `box`、`extrude` 或 `array`，再替换 `details.yaml` 中的引用；
- 文件名/节点重命名后需同步更新 `building.yaml` 和 `details.yaml`。

如果目标目录已有 `building.yaml`、`parts/imported.yaml` 或 `parts/details.yaml`，工具会拒绝覆盖；确认要重做时加 `--force`。

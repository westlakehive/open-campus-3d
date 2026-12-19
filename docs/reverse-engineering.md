# 把已有 GLB 反向转成参数草稿

仓库提供一个半自动工具，把现有 GLB 的每个 mesh primitive 用世界坐标包围盒近似成 `box`，并生成可编辑的 YAML 草稿：

```bash
python3 scripts/glb_to_params.py input.glb \
  --out models/<slug> \
  --name "图书馆" \
  --author "@your-handle"
```

会生成：

```text
models/<slug>/
  building.yaml
  parts/imported.yaml
  conversion-report.md
```

如果目标目录里已有 `building.yaml` 或 `parts/imported.yaml`，工具默认拒绝覆盖；确认要重做时加 `--force`。

## 它的能力与边界

- 能从 glTF 2.0 GLB 中读取节点层级、世界变换、POSITION 包围盒和 PBR 基础材质。
- 生成的 YAML 可以直接用 `scripts/compile_model.py` 正向编译成 GLB。
- **它不会精确还原原始几何**：旋转、曲面、窗带阵列、重复构件和贴图细节都会退化成包围盒或占位颜色。`conversion-report.md` 会列出风险。
- 它适合作为“从手工 GLB 迁移到参数化仓库”的起点：先自动生成体块，再由人或 GPT 拆成 `box`、`cylinder`、`extrude` 和 `array`。

## 推荐的半自动流程

1. 把原始 GLB 放到 `source/original.glb` 留档（如需要）。
2. 运行 `glb_to_params.py` 生成参数草稿。
3. 打开 `conversion-report.md`，查看哪些部件被粗略合并。
4. 对照原始模型和照片，手动把大的包围盒拆成准确的部件/阵列。
5. 运行 `python3 scripts/compile_model.py models/<slug>`，再本地查看效果。
6. 逐步把 `parts/imported.yaml` 改成有语义的 `parts/massing.yaml`、`roof.yaml`、`facade.yaml`。

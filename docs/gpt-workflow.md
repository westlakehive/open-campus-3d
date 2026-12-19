# 用 GPT 做 3D 建模：一个省心工作流

GPT 很适合帮忙设计参数、生成或修改 Blender Python、拆分建筑部件、检查导出结果。不要把 GPT 给出的未知尺寸当成精确测量；由人结合公开参考确认真实外观和比例。

## 推荐流程：参数优先

1. **确定范围**  
   一次只做一栋建筑或一个部件。写下要保留的主要特征：体块、层数、屋顶、入口、主要材质和周边关系。

2. **收集公开参考**  
   把公开可用的照片、截图、文字描述或自己拍的照片放进 `references/`，并在 `SOURCES.md` 中记录来源。

3. **先写体块参数**  
   复制 `models/_example/` 或 `models/_template/`，先写 `building.yaml` 和 `parts/massing.yaml`。用 `box` 快速确定体块比例，不需要先做细节。

4. **让 GPT 修改 YAML**  
   可以把当前 `building.yaml`、`parts/*.yaml`、参考描述和渲染结果一起交给 GPT，让它只修改指定部件。例如：

   ```text
   你是 Open Campus 3D 的参数化建模助手。请根据下面的 building.yaml 和参考信息，
   只修改 parts/roof.yaml，把主楼平屋顶改成沿 Z 轴方向的山墙屋顶。
   保持其余部件、材质名和坐标不变。请输出完整 YAML，并说明假设的尺寸。
   ```

5. **编译并查看**  
   ```bash
   python3 scripts/compile_model.py models/<slug>
   python3 scripts/build_site.py --out _site
   python3 -m http.server 8000 -d _site
   ```
   也可以使用 Blender 手工打开编译出的 `model.glb` 检查细节。

6. **复杂细节用 `mesh` 子部件保留**  
   参数 YAML 表达不了的曲面、装饰或带贴图的细节，可以先导出成单独的 GLB，放到 `source/details/`，然后在 `parts/details.yaml` 用 `primitive: mesh` 引用。这样主体参数仍可合并，复杂细节也不会被降级成盒子。

7. **提 PR**  
   PR 里贴预览图或说明改动。CI 会重新编译并检查所有模型。

## 用 Blender Python 起步

仓库自带一个简单的 Blender Python 模板，也可以不用：

```bash
blender --background --python templates/blender/build_model.py
```

可复制的 prompt 模板：

- [templates/prompts/building-blockout.md](../templates/prompts/building-blockout.md)
- [templates/prompts/refine-and-export.md](../templates/prompts/refine-and-export.md)

## 从已有 GLB 转参数

```bash
python3 scripts/glb_to_params.py input.glb --out models/<slug> --name "图书馆"
```

它会生成 YAML 草稿和 `conversion-report.md`。结果是包围盒近似，需要人工/GPT 继续拆分，见 [reverse-engineering.md](./reverse-engineering.md)。

## 注意

- 不要让 GPT 伪造精确测量、内部布局或未公开资料。
- 参考照片若由他人拍摄，请确认是否允许放入仓库；不确定时只记录链接。
- 生成内容发 PR 前，实际运行一次编译并在查看器打开 `model.glb`。

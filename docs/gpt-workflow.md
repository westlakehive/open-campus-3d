# 用 GPT 做 3D 建模：一个省心工作流

GPT 很适合帮忙写 Blender Python、组织建模步骤、分析参考照片和检查导出结果，但不要把它给出的未知尺寸当成精确测量。建议把 GPT 当作“建模助手 + 代码助手 + 审阅者”，由人确认真实外观和比例。

## 推荐流程

1. **确定范围**  
   一次只做一栋建筑或一个场地。写下要保留的主要特征：体块、层数、屋顶、入口、主要材质和周边关系。不要一次追求完整细节。

2. **收集公开参考**  
   把公开可用的照片、截图、文字描述或自己拍的照片放进 `references/`，并在 `SOURCES.md` 中记录来源。未知尺寸用相对比例表示。

3. **先做体块**  
   让 GPT 输出一个可重复运行的 Blender Python 脚本，先用简单几何体验证体块和比例。可以直接从 [templates/prompts/building-blockout.md](../templates/prompts/building-blockout.md) 开始。

4. **渲染对照再迭代**  
   在 Blender 里从正面、侧面、俯视和透视角度渲染截图，把截图或观察结果交给 GPT，让它修改脚本。每轮只解决一到两个问题，例如屋顶形状、窗带比例或入口位置。

5. **细节和材质**  
   使用简单材质、基础贴图或纯色先完成可读版本。不要依赖未授权的贴图素材；模型尽量保持轻量。

6. **导出并放入仓库**  
   导出 `model.glb` 到 `models/<slug>/`，补上 `metadata.json` 和可选预览图，运行：

   ```bash
   python3 scripts/build_site.py --check
   python3 scripts/build_site.py --out _site
   ```

7. **提 PR**  
   如果使用了生成脚本，把它放在 `source/`，方便别人继续改。不是强制要求，但很有帮助。

## 可直接使用的 Blender 起步脚本

仓库自带一个简单的 Blender Python 模板：

```bash
blender --background --python templates/blender/build_model.py
```

它会在脚本旁生成一个示例 `model.glb`，可以作为起点修改，也可以完全忽略它。

## 给 GPT 的提示词要点

- 明确 Blender 版本和“只使用 Python API 和内置模块”。
- 说明单位、模型范围、需要保留的主要体块和已知尺寸。
- 要求脚本可重复运行、运行前清理场景、输出固定文件路径。
- 要求每次修改后打印关键尺寸，并说明哪些尺寸是假设。
- 先让 GPT 给计划，再让它输出完整脚本；出错时把 Blender 报错原样贴回去。

可复制的 prompt 模板见：

- [templates/prompts/building-blockout.md](../templates/prompts/building-blockout.md)
- [templates/prompts/refine-and-export.md](../templates/prompts/refine-and-export.md)

## 注意

- 不要让 GPT 伪造精确测量、内部布局或未公开资料。
- 参考照片若由他人拍摄，请确认是否允许放入仓库；不确定时只记录链接。
- 生成内容发 PR 前，用 Blender 或查看器实际打开一次 `model.glb`。

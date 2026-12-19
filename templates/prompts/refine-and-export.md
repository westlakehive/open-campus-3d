# Prompt：修改参数并重新编译

把当前 `building.yaml`、目标部件 YAML 和渲染观察发给 GPT。一次只改一到两个问题。

```text
这是 Open Campus 3D 的建筑参数。请只修改 [parts/roof.yaml] 中的以下问题：
1. [例如：屋顶改成沿 Z 轴方向的山墙屋顶]
2. [例如：入口雨棚降低到 4.0 米]

要求：
- 不要修改其他部件文件和材质名；
- 保持米制、Y-up 和已有坐标原点；
- 输出完整可替换的 YAML，并说明你的尺寸假设。

修改后我会运行：
python3 scripts/compile_model.py models/<slug>
python3 scripts/build_site.py --out _site
```

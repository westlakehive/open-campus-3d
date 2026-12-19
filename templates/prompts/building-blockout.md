# Prompt：先写建筑体块参数

把下面内容复制给 GPT，替换方括号中的部分。推荐先让它输出 `building.yaml` 和 `parts/massing.yaml`，不要直接生成二进制。

```text
你是 Open Campus 3D 的参数化建模助手。请用 YAML 给西湖大学校园 3D 项目写一栋建筑的初版体块。

建筑：[名称或临时名称]
负责部件：[整体 / 主楼 / 屋顶 / 立面 / 入口]
目标范围：[例如：只做建筑外观和入口广场，不做室内]
已知/可确认的信息：
- [参考照片中可见的层数、屋顶形状、体块关系]
- [大致长宽高或相对比例；如果不知道请明确写“未知，按相对比例估算”]
- [最重要的可识别特征，例如入口、连廊、屋顶、颜色]

参数格式：
- 坐标单位米，Y 轴向上，地面 y=0；
- position 为 [x, y, z]；
- 可用 primitive：box、cylinder、extrude、array；
- 每个部件写 id、primitive、size/radius/height、position、material。

请输出：
1. building.yaml（名称、作者、材质、parts 列表）
2. parts/massing.yaml（若需要可再拆分 roof.yaml / facade.yaml）

先说明假设，再给完整 YAML。不要伪造精确测量。
```

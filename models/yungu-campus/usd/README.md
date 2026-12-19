# USD 分层（Universal Scene Description layers）

由 iter20 最终 `.blend` 导出（Blender 5.3.1，UsdPreviewSurface 材质），**每个对象一层**，共 71 层 `.usdc`，由根层 `yungu-campus.usda` 用 `subLayers` 合成一个 stage：

```
usd/
  yungu-campus.usda        # 根层：subLayers 列出 71 层；metersPerUnit=1, upAxis=Z, defaultPrim=/YunguCampus
  layers/<slug>.usdc       # 71 个对象各一层（地形、水系、道路、24 座桥、建筑、运动设施、街具、远景）
  manifest.json            # 层 → 原 Blender 对象名 的映射（_manifest.json 拷入改名）
  README.md
```

## 校验

- 用 USD Python (pxr) 打开 `yungu-campus.usda`：532 prims / 71 meshes / **777,795 points**（与源 blend 的 777,795 顶点一致）
- defaultPrim = `/YunguCampus`；单位米、Z 向上
- 各层可直接单独打开编辑；改某一层不会动其它层

## 用法

```python
from pxr import Usd
st = Usd.Stage.Open("yungu-campus.usda")
```

或在 Blender 里用 `File > Import > Universal Scene Description (.usd*)` 导入根层（Blender 会解析 subLayers）。Omniverse / Unreal / Houdini / usdview 同理。

## 命名与层级

每个层由 Blender 的 `root_prim_path=/YunguCampus` 导出，对象 prim 路径形如：
`/YunguCampus/_10_E1___Medicine/_10_E1___Medicine`（对象名里的非法字符被替换为下划线），
层文件名在 `manifest.json` 里对应回原对象名。

## 许可

沿用模型本体：CC BY-SA 4.0（见 `../source/NOTICE.md`、`../../LICENSE`、`LICENSES/CC-BY-SA-4.0.txt`）。

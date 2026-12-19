#!/usr/bin/env python3
"""Convert an existing GLB into an editable parameter draft (building.yaml).

This is a best-effort reverse pass: every glTF mesh primitive is approximated as
an axis-aligned box using its world-space bounding box and PBR material. The
result is a starting point for human/AI refinement, not a perfect reconstruction.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import struct
import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError as exc:  # pragma: no cover
    raise SystemExit("PyYAML is required: pip install -r requirements.txt") from exc


def read_glb(path: Path) -> tuple[dict[str, Any], bytes]:
    data = path.read_bytes()
    if len(data) < 20:
        raise ValueError("文件太短，不是有效 GLB")
    magic, version, total = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF" or version != 2:
        raise ValueError("不是 glTF 2.0 GLB 文件")
    if total != len(data):
        raise ValueError(f"GLB 长度不匹配: 头部 {total}, 实际 {len(data)}")
    offset = 12
    json_doc: dict[str, Any] | None = None
    binary = b""
    while offset + 8 <= len(data):
        chunk_len, chunk_type = struct.unpack_from("<II", data, offset)
        offset += 8
        chunk = data[offset:offset + chunk_len]
        offset += chunk_len
        if chunk_type == 0x4E4F534A:  # JSON
            json_doc = json.loads(chunk.decode("utf-8"))
        elif chunk_type == 0x004E4942:  # BIN
            binary = chunk
    if json_doc is None:
        raise ValueError("GLB 缺少 JSON chunk")
    return json_doc, binary


def mat_identity() -> list[list[float]]:
    return [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]


def mat_mul(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def mat_point(m: list[list[float]], p: list[float]) -> tuple[float, float, float]:
    x, y, z = p
    return (
        m[0][0] * x + m[0][1] * y + m[0][2] * z + m[0][3],
        m[1][0] * x + m[1][1] * y + m[1][2] * z + m[1][3],
        m[2][0] * x + m[2][1] * y + m[2][2] * z + m[2][3],
    )


def local_matrix(node: dict[str, Any]) -> list[list[float]]:
    if "matrix" in node:
        values = node["matrix"]
        if len(values) != 16:
            raise ValueError("node.matrix 长度不是 16")
        return [[float(values[col * 4 + row]) for col in range(4)] for row in range(4)]

    tx, ty, tz = (float(v) for v in node.get("translation", [0.0, 0.0, 0.0]))
    qx, qy, qz, qw = (float(v) for v in node.get("rotation", [0.0, 0.0, 0.0, 1.0]))
    sx, sy, sz = (float(v) for v in node.get("scale", [1.0, 1.0, 1.0]))

    xx, yy, zz = qx * qx, qy * qy, qz * qz
    xy, xz, yz = qx * qy, qx * qz, qy * qz
    wx, wy, wz = qw * qx, qw * qy, qw * qz
    rot = [
        [1 - 2 * (yy + zz), 2 * (xy - wz), 2 * (xz + wy)],
        [2 * (xy + wz), 1 - 2 * (xx + zz), 2 * (yz - wx)],
        [2 * (xz - wy), 2 * (yz + wx), 1 - 2 * (xx + yy)],
    ]
    return [
        [rot[0][0] * sx, rot[0][1] * sy, rot[0][2] * sz, tx],
        [rot[1][0] * sx, rot[1][1] * sy, rot[1][2] * sz, ty],
        [rot[2][0] * sx, rot[2][1] * sy, rot[2][2] * sz, tz],
        [0.0, 0.0, 0.0, 1.0],
    ]


def accessor_bounds(gltf: dict[str, Any], binary: bytes, accessor_index: int) -> tuple[list[float], list[float]]:
    accessor = gltf["accessors"][accessor_index]
    if "min" in accessor and "max" in accessor:
        return [float(v) for v in accessor["min"]], [float(v) for v in accessor["max"]]
    if accessor.get("type") != "VEC3" or accessor.get("componentType") != 5126:
        raise ValueError("POSITION accessor 缺少 min/max，且不是 float VEC3")
    view = gltf["bufferViews"][accessor["bufferView"]]
    if view.get("buffer", 0) != 0:
        raise ValueError("仅支持 GLB 内嵌 buffer 的 POSITION accessor")
    stride = int(view.get("byteStride", 12))
    base = int(view.get("byteOffset", 0)) + int(accessor.get("byteOffset", 0))
    count = int(accessor["count"])
    mins = [math.inf, math.inf, math.inf]
    maxs = [-math.inf, -math.inf, -math.inf]
    for index in range(count):
        pos = base + index * stride
        x, y, z = struct.unpack_from("<3f", binary, pos)
        for i, value in enumerate((x, y, z)):
            mins[i] = min(mins[i], value)
            maxs[i] = max(maxs[i], value)
    return mins, maxs


def linear_to_srgb(c: float) -> float:
    c = max(0.0, min(1.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1 / 2.4)) - 0.055


def linear_rgb_to_hex(rgb: list[float]) -> str:
    channels = [round(linear_to_srgb(float(c)) * 255) for c in rgb[:3]]
    return "#" + "".join(f"{max(0, min(255, c)):02x}" for c in channels)


def slugify(value: str, fallback: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower()).strip("-")
    return cleaned or fallback


def num(value: float) -> float:
    rounded = round(float(value), 4)
    return 0.0 if abs(rounded) < 0.00005 else rounded


def vec(values: list[float]) -> list[float]:
    return [num(v) for v in values]


def collect_nodes(gltf: dict[str, Any]) -> list[int]:
    nodes = gltf.get("nodes", [])
    if not nodes:
        return []
    scene_index = int(gltf.get("scene", 0))
    scenes = gltf.get("scenes", [])
    if scenes and scene_index < len(scenes):
        return list(scenes[scene_index].get("nodes", []))
    children: set[int] = set()
    for node in nodes:
        children.update(node.get("children", []))
    return [i for i in range(len(nodes)) if i not in children]


def convert(input_path: Path, out_dir: Path, name: str, author: str | None,
            description: str | None, force: bool) -> dict[str, Any]:
    gltf, binary = read_glb(input_path)
    nodes = gltf.get("nodes", [])
    meshes = gltf.get("meshes", [])
    materials_gltf = gltf.get("materials", [])
    if not nodes or not meshes:
        raise ValueError("GLB 中没有可转换的 mesh node")

    out_dir.mkdir(parents=True, exist_ok=True)
    building_yaml = out_dir / "building.yaml"
    parts_yaml = out_dir / "parts" / "imported.yaml"
    if not force and (building_yaml.exists() or parts_yaml.exists()):
        raise FileExistsError(f"{building_yaml} 或 {parts_yaml} 已存在；使用 --force 覆盖")
    (out_dir / "parts").mkdir(parents=True, exist_ok=True)

    material_map: dict[int, str] = {}
    materials_yaml: dict[str, dict[str, Any]] = {}
    warnings: list[str] = []

    for index, material in enumerate(materials_gltf):
        raw_name = str(material.get("name") or f"material-{index + 1}")
        name_key = slugify(raw_name, f"material-{index + 1}")
        base = name_key
        suffix = 2
        while name_key in materials_yaml:
            name_key = f"{base}-{suffix}"
            suffix += 1
        material_map[index] = name_key
        pbr = material.get("pbrMetallicRoughness", {}) or {}
        if "baseColorTexture" in pbr:
            warnings.append(f"材质 {raw_name} 使用了贴图；已暂用 #cccccc 占位，贴图不会进入参数文件。")
            color = "#cccccc"
        else:
            factor = pbr.get("baseColorFactor", [1.0, 1.0, 1.0, 1.0])
            color = linear_rgb_to_hex(factor)
        materials_yaml[name_key] = {
            "color": color,
            "roughness": num(pbr.get("roughnessFactor", 1.0)),
            "metallic": num(pbr.get("metallicFactor", 1.0)),
        }

    boxes: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    traversed = 0
    rotation_seen = False

    def walk(node_index: int, parent_matrix: list[list[float]]) -> None:
        nonlocal traversed, rotation_seen
        node = nodes[node_index]
        if any(key in node for key in ("rotation", "matrix")) or any(abs(float(v) - 1.0) > 1e-6 for v in node.get("scale", [1, 1, 1])):
            rotation_seen = True
        world = mat_mul(parent_matrix, local_matrix(node))
        mesh_index = node.get("mesh")
        if mesh_index is not None:
            mesh = meshes[mesh_index]
            node_name = str(node.get("name") or f"mesh-{mesh_index + 1}")
            for primitive_index, primitive in enumerate(mesh.get("primitives", [])):
                traversed += 1
                pos_index = (primitive.get("attributes") or {}).get("POSITION")
                if pos_index is None:
                    continue
                mins, maxs = accessor_bounds(gltf, binary, int(pos_index))
                corners = [(x, y, z) for x in (mins[0], maxs[0]) for y in (mins[1], maxs[1]) for z in (mins[2], maxs[2])]
                world_corners = [mat_point(world, list(corner)) for corner in corners]
                wmin = [min(c[i] for c in world_corners) for i in range(3)]
                wmax = [max(c[i] for c in world_corners) for i in range(3)]
                size = [max(wmax[i] - wmin[i], 0.001) for i in range(3)]
                center = [(wmin[i] + wmax[i]) / 2 for i in range(3)]
                material_index = primitive.get("material")
                if material_index is None:
                    material_name = "default"
                    materials_yaml.setdefault("default", {"color": "#cccccc", "roughness": 0.8, "metallic": 0.0})
                else:
                    material_name = material_map.get(int(material_index), "default")
                base_id = slugify(node_name, f"part-{len(boxes) + 1}")
                part_id = base_id if primitive_index == 0 else f"{base_id}-{primitive_index + 1}"
                candidate = part_id
                suffix = 2
                while candidate in seen_ids:
                    candidate = f"{part_id}-{suffix}"
                    suffix += 1
                seen_ids.add(candidate)
                boxes.append({
                    "id": candidate,
                    "primitive": "box",
                    "size": vec(size),
                    "position": vec(center),
                    "material": material_name,
                })
        for child in node.get("children", []):
            walk(int(child), world)

    for root in collect_nodes(gltf):
        walk(int(root), mat_identity())

    if not boxes:
        raise ValueError("未找到可转换的几何体")

    # Emit YAML with flow-style vectors for compact, readable parameters.
    class FlowList(list):
        pass

    class Dumper(yaml.SafeDumper):
        pass

    def represent_flow_list(dumper: yaml.Dumper, data: FlowList) -> yaml.Node:
        return dumper.represent_sequence("tag:yaml.org,2002:seq", list(data), flow_style=True)

    Dumper.add_representer(FlowList, represent_flow_list)

    authors = FlowList([author]) if author else FlowList([])
    building_doc = {
        "name": name,
        "description": description or "由 glb_to_params.py 自动生成的参数化草稿，请人工检查并完善。",
        "authors": authors,
        "status": "draft",
        "tags": FlowList(["imported", "needs-review"]),
        "license": "CC-BY-SA-4.0",
        "units": "meters",
        "up_axis": "Y",
        "materials": materials_yaml,
        "parts": FlowList(["parts/imported.yaml"]),
    }
    building_yaml.write_text(
        yaml.dump(building_doc, Dumper=Dumper, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )
    compact_boxes = []
    for box in boxes:
        compact_boxes.append({
            "id": box["id"],
            "primitive": box["primitive"],
            "size": FlowList(box["size"]),
            "position": FlowList(box["position"]),
            "material": box["material"],
        })
    parts_doc = {"parts": compact_boxes}
    parts_yaml.write_text(
        yaml.dump(parts_doc, Dumper=Dumper, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )

    notes = [
        "# GLB 反向参数化报告",
        "",
        f"- 输入文件：`{input_path}`",
        f"- 生成参数：`parts/imported.yaml`（{len(boxes)} 个 box）",
        f"- 生成材质：`building.yaml`（{len(materials_yaml)} 个）",
        f"- 遍历的 mesh primitive：{traversed}",
        "",
        "## 需要人工检查",
        "",
        "- 每个 mesh primitive 被近似成世界坐标包围盒（box）。旋转、曲面、窗户阵列和细部会丢失，"
        "需要在 YAML 中手工拆成更准确的 primitive 或保留原始模型。",
        "- 这是参数化草稿，不是精确逆向工程。请结合原始 GLB/参考照片逐项校对尺寸和位置。",
    ]
    if rotation_seen:
        notes.append("- 检测到节点旋转/矩阵/缩放；包围盒已转换到世界坐标，旋转本身不会保留。")
    for warning in warnings:
        notes.append(f"- {warning}")
    notes.extend([
        "",
        "## 下一步",
        "",
        "1. 打开生成的 `building.yaml` 和 `parts/imported.yaml` 修改尺寸、材质与部件拆分。",
        "2. 运行 `python3 scripts/compile_model.py <模型目录>` 重新编译 `model.glb`。",
        "3. 如需保留原始模型，请自行把原 GLB 放到 `source/` 中作参考。",
        "",
    ])
    (out_dir / "conversion-report.md").write_text("\n".join(notes), encoding="utf-8")

    return {"boxes": len(boxes), "materials": len(materials_yaml), "warnings": warnings}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb", help="输入 GLB 文件")
    parser.add_argument("--out", required=True, help="输出模型目录（生成 building.yaml / parts/imported.yaml）")
    parser.add_argument("--name", default=None, help="模型名称（默认使用文件名）")
    parser.add_argument("--author", default=None, help="作者 GitHub handle/署名")
    parser.add_argument("--description", default=None, help="简介")
    parser.add_argument("--force", action="store_true", help="覆盖已有 building.yaml / parts/imported.yaml")
    args = parser.parse_args()

    input_path = Path(args.glb).resolve()
    out_dir = Path(args.out).resolve()
    name = args.name or input_path.stem
    try:
        result = convert(input_path, out_dir, name, args.author, args.description, args.force)
    except (ValueError, FileExistsError, KeyError, IndexError, OSError) as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 1
    print(f"Converted {input_path} -> {out_dir} ({result['boxes']} boxes, {result['materials']} materials)")
    for warning in result["warnings"]:
        print(f"WARN  {warning}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

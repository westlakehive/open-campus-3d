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
import shutil
import struct
import sys
from collections import Counter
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


def read_vec3_positions(gltf: dict[str, Any], binary: bytes, accessor_index: int) -> list[tuple[float, float, float]]:
    accessor = gltf["accessors"][accessor_index]
    if accessor.get("componentType") != 5126 or accessor.get("type") != "VEC3":
        raise ValueError("POSITION 不是 float VEC3")
    if "bufferView" not in accessor:
        raise ValueError("POSITION accessor 缺少 bufferView")
    view = gltf["bufferViews"][int(accessor["bufferView"])]
    if int(view.get("buffer", 0)) != 0:
        raise ValueError("POSITION 使用外部 buffer")
    stride = int(view.get("byteStride", 12))
    base = int(view.get("byteOffset", 0)) + int(accessor.get("byteOffset", 0))
    count = int(accessor["count"])
    values: list[tuple[float, float, float]] = []
    for index in range(count):
        offset = base + index * stride
        if offset + 12 > len(binary):
            raise ValueError("POSITION 数据越界")
        values.append(struct.unpack_from("<3f", binary, offset))
    return values


def material_has_texture(material: dict[str, Any] | None) -> bool:
    if not material:
        return False

    def walk(value: Any) -> bool:
        if isinstance(value, dict):
            for key, child in value.items():
                if key.lower().endswith("texture") and isinstance(child, dict):
                    return True
                if walk(child):
                    return True
        elif isinstance(value, list):
            return any(walk(item) for item in value)
        return False

    return walk(material)


def is_axis_aligned_box(points: list[tuple[float, float, float]], tolerance: float) -> tuple[bool, list[float], list[float]]:
    if len(points) < 8:
        return False, [], []
    mins = [min(p[i] for p in points) for i in range(3)]
    maxs = [max(p[i] for p in points) for i in range(3)]
    if any(maxs[i] - mins[i] < 1e-4 for i in range(3)):
        return False, mins, maxs
    corners: set[tuple[int, int, int]] = set()
    for point in points:
        side = []
        for axis in range(3):
            if abs(point[axis] - mins[axis]) <= tolerance:
                side.append(0)
            elif abs(point[axis] - maxs[axis]) <= tolerance:
                side.append(1)
            else:
                return False, mins, maxs
        corners.add((side[0], side[1], side[2]))
    return len(corners) == 8, mins, maxs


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
    imported_yaml = out_dir / "parts" / "imported.yaml"
    details_yaml = out_dir / "parts" / "details.yaml"
    if not force and (building_yaml.exists() or imported_yaml.exists() or details_yaml.exists()):
        raise FileExistsError(f"目标目录已有参数文件；使用 --force 覆盖")
    (out_dir / "parts").mkdir(parents=True, exist_ok=True)

    material_map: dict[int, str] = {}
    all_materials_yaml: dict[str, dict[str, Any]] = {}
    warnings: list[str] = []

    for index, material in enumerate(materials_gltf):
        raw_name = str(material.get("name") or f"material-{index + 1}")
        name_key = slugify(raw_name, f"material-{index + 1}")
        base = name_key
        suffix = 2
        while name_key in all_materials_yaml:
            name_key = f"{base}-{suffix}"
            suffix += 1
        material_map[index] = name_key
        pbr = material.get("pbrMetallicRoughness", {}) or {}
        if "baseColorTexture" in pbr:
            color = "#cccccc"
        else:
            factor = pbr.get("baseColorFactor", [1.0, 1.0, 1.0, 1.0])
            color = linear_rgb_to_hex(factor)
        all_materials_yaml[name_key] = {
            "color": color,
            "roughness": num(pbr.get("roughnessFactor", 1.0)),
            "metallic": num(pbr.get("metallicFactor", 1.0)),
        }

    records: list[dict[str, Any]] = []
    rotation_seen = False

    def walk(node_index: int, parent_matrix: list[list[float]]) -> None:
        nonlocal rotation_seen
        node = nodes[node_index]
        if any(key in node for key in ("rotation", "matrix")) or any(
            abs(float(v) - 1.0) > 1e-6 for v in node.get("scale", [1, 1, 1])
        ):
            rotation_seen = True
        world = mat_mul(parent_matrix, local_matrix(node))
        mesh_index = node.get("mesh")
        if mesh_index is not None:
            records.append({
                "node_index": node_index,
                "node": node,
                "world": world,
                "mesh_index": int(mesh_index),
            })
        for child in node.get("children", []):
            walk(int(child), world)

    for root in collect_nodes(gltf):
        walk(int(root), mat_identity())

    name_counts = Counter(
        str(record["node"].get("name") or f"node-{record['node_index']}") for record in records
    )
    boxes: list[dict[str, Any]] = []
    preserved_nodes: list[str | int] = []
    preserved_names_for_report: list[str] = []
    seen_ids: set[str] = set()
    traversed = 0

    for record in records:
        node = record["node"]
        node_index = int(record["node_index"])
        node_name = str(node.get("name") or f"node-{node_index}")
        world = record["world"]
        mesh = meshes[int(record["mesh_index"])]
        node_is_complex = False
        candidate_boxes: list[dict[str, Any]] = []
        primitives = mesh.get("primitives", [])
        if not primitives:
            node_is_complex = True

        for primitive_index, primitive in enumerate(primitives):
            traversed += 1
            if node_is_complex:
                continue
            if primitive.get("extensions") or int(primitive.get("mode", 4)) != 4:
                node_is_complex = True
                continue
            pos_index = (primitive.get("attributes") or {}).get("POSITION")
            if pos_index is None:
                node_is_complex = True
                continue
            material_index = primitive.get("material")
            material_dict = (
                materials_gltf[int(material_index)]
                if material_index is not None and int(material_index) < len(materials_gltf)
                else None
            )
            if material_has_texture(material_dict):
                node_is_complex = True
                continue
            try:
                local_positions = read_vec3_positions(gltf, binary, int(pos_index))
            except (ValueError, KeyError, IndexError):
                node_is_complex = True
                continue
            world_positions = [mat_point(world, list(point)) for point in local_positions]
            wmin_raw = [min(p[i] for p in world_positions) for i in range(3)]
            wmax_raw = [max(p[i] for p in world_positions) for i in range(3)]
            tolerance = max(1e-4, max(wmax_raw[i] - wmin_raw[i] for i in range(3)) * 1e-5)
            ok, wmin, wmax = is_axis_aligned_box(world_positions, tolerance)
            if not ok:
                node_is_complex = True
                continue

            size = [max(wmax[i] - wmin[i], 0.001) for i in range(3)]
            center = [(wmin[i] + wmax[i]) / 2 for i in range(3)]
            if material_index is None:
                material_name = "default"
                all_materials_yaml.setdefault("default", {"color": "#cccccc", "roughness": 0.8, "metallic": 0.0})
            else:
                material_name = material_map.get(int(material_index), "default")
            base_id = slugify(node_name, f"part-{len(boxes) + len(candidate_boxes) + 1}")
            part_id = base_id if primitive_index == 0 else f"{base_id}-{primitive_index + 1}"
            candidate = part_id
            suffix = 2
            while candidate in seen_ids or any(b["id"] == candidate for b in candidate_boxes):
                candidate = f"{part_id}-{suffix}"
                suffix += 1
            candidate_boxes.append({
                "id": candidate,
                "primitive": "box",
                "size": vec(size),
                "position": vec(center),
                "material": material_name,
            })

        if node_is_complex:
            label: str | int = node_name if name_counts[node_name] == 1 else node_index
            preserved_nodes.append(label)
            preserved_names_for_report.append(node_name)
        else:
            for box in candidate_boxes:
                seen_ids.add(box["id"])
                boxes.append(box)

    if not boxes and not preserved_nodes:
        raise ValueError("未找到可转换的几何体")

    source_copy = out_dir / "source" / "original.glb"
    if preserved_nodes:
        source_copy.parent.mkdir(parents=True, exist_ok=True)
        if source_copy.resolve() != input_path.resolve():
            shutil.copy2(input_path, source_copy)

    used_materials = {box["material"] for box in boxes}
    materials_yaml = {name_key: value for name_key, value in all_materials_yaml.items() if name_key in used_materials}

    # Emit YAML with flow-style vectors for compact, readable parameters.
    class FlowList(list):
        pass

    class Dumper(yaml.SafeDumper):
        pass

    def represent_flow_list(dumper: yaml.Dumper, data: FlowList) -> yaml.Node:
        return dumper.represent_sequence("tag:yaml.org,2002:seq", list(data), flow_style=True)

    Dumper.add_representer(FlowList, represent_flow_list)

    parts_files: list[str] = []
    if boxes:
        parts_files.append("parts/imported.yaml")
    if preserved_nodes:
        parts_files.append("parts/details.yaml")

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
        "parts": FlowList(parts_files),
    }
    building_yaml.write_text(
        yaml.dump(building_doc, Dumper=Dumper, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )

    if boxes:
        compact_boxes = []
        for box in boxes:
            compact_boxes.append({
                "id": box["id"],
                "primitive": box["primitive"],
                "size": FlowList(box["size"]),
                "position": FlowList(box["position"]),
                "material": box["material"],
            })
        imported_yaml.write_text(
            yaml.dump({"parts": compact_boxes}, Dumper=Dumper, allow_unicode=True, sort_keys=False),
            encoding="utf-8",
        )

    if preserved_nodes:
        details_doc = {
            "parts": [{
                "id": "preserved-details",
                "primitive": "mesh",
                "file": "source/original.glb",
                "nodes": FlowList(preserved_nodes),
            }]
        }
        details_yaml.write_text(
            yaml.dump(details_doc, Dumper=Dumper, allow_unicode=True, sort_keys=False),
            encoding="utf-8",
        )

    notes = [
        "# GLB 反向参数化报告",
        "",
        f"- 输入文件：`{input_path}`",
        f"- 生成 box 参数：{len(boxes)} 个",
        f"- 保留原始 mesh 节点：{len(preserved_nodes)} 个",
        f"- 遍历的 mesh primitive：{traversed}",
        "",
        "## 处理规则",
        "",
        "- 轴对齐、无贴图、恰好为长方体的规则几何体，转为 `box` 参数。",
        "- 其他节点（旋转、非箱体、阵列、曲面、细节、贴图材质）不做降级，"
        "保留为 `primitive: mesh`，继续使用原始几何、UV、材质和内嵌贴图。",
        "- 保留细节时，原始 GLB 已复制到 `source/original.glb`。",
        "- 这是参数化草稿；complex 节点可在后续人工/GPT 编辑中进一步拆成参数 primitive。",
    ]
    if preserved_names_for_report:
        notes.extend([
            "",
            "## 保留的 mesh 节点",
            "",
            *[f"- `{item}`" for item in preserved_names_for_report],
        ])
    if rotation_seen:
        notes.append("- 检测到节点旋转/矩阵/缩放；简单 box 已转换到世界坐标，复杂节点保留原变换。")
    for warning in warnings:
        notes.append(f"- {warning}")
    notes.extend([
        "",
        "## 下一步",
        "",
        "1. 修改 `building.yaml`、`parts/imported.yaml` 和 `parts/details.yaml`。",
        "2. 运行 `python3 scripts/compile_model.py <模型目录>` 重新编译 `model.glb`。",
        "3. 与原始模型渲染对比，确认细节和位置。",
        "",
    ])
    (out_dir / "conversion-report.md").write_text("\n".join(notes), encoding="utf-8")

    return {
        "boxes": len(boxes),
        "preserved": len(preserved_nodes),
        "materials": len(materials_yaml),
        "warnings": warnings,
    }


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
    print(
        f"Converted {input_path} -> {out_dir} "
        f"({result['boxes']} boxes, {result['preserved']} preserved mesh nodes, {result['materials']} materials)"
    )
    for warning in result["warnings"]:
        print(f"WARN  {warning}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

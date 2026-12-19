#!/usr/bin/env python3
"""Compile a text-parameterized building into glTF 2.0 GLB.

A building directory contains building.yaml plus one or more part YAML files.
Coordinates are in meters and use glTF's Y-up convention:
  position: [x, y, z]  (y is height; ground is y = 0)
  rotation: [rx, ry, rz] in degrees, applied in XYZ order

Supported primitives:
  - box: size [x, y, z]
  - cylinder: radius, height, segments
  - extrude: profile [[x, y], ...], depth (extruded along local Z)
  - array: count, step [x, y, z], child primitive
"""

from __future__ import annotations

import argparse
import json
import math
import struct
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError as exc:  # pragma: no cover - helpful CLI message
    raise SystemExit("PyYAML is required: pip install -r requirements.txt") from exc


class ModelError(ValueError):
    """Raised for invalid building parameters or unsupported primitives."""


@dataclass
class Geometry:
    positions: list[tuple[float, float, float]] = field(default_factory=list)
    normals: list[tuple[float, float, float]] = field(default_factory=list)
    indices: list[int] = field(default_factory=list)


@dataclass
class PartGroup:
    name: str
    meshes: dict[str, Geometry] = field(default_factory=dict)

    def add(self, material: str, positions: list[tuple[float, float, float]],
            normals: list[tuple[float, float, float]], indices: list[int]) -> None:
        geo = self.meshes.setdefault(material, Geometry())
        offset = len(geo.positions)
        geo.positions.extend(positions)
        geo.normals.extend(normals)
        geo.indices.extend(offset + idx for idx in indices)


def _num(value: Any, name: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ModelError(f"{name} 必须是数字") from exc
    if not math.isfinite(number):
        raise ModelError(f"{name} 必须是有限数字")
    return number


def _vec3(value: Any, name: str, default: tuple[float, float, float] | None = None) -> tuple[float, float, float]:
    if value is None:
        if default is None:
            raise ModelError(f"缺少 {name}")
        return default
    if not isinstance(value, (list, tuple)) or len(value) != 3:
        raise ModelError(f"{name} 必须是 [x, y, z]")
    return (_num(value[0], f"{name}[0]"), _num(value[1], f"{name}[1]"), _num(value[2], f"{name}[2]"))


def _vec2(value: Any, name: str) -> tuple[float, float]:
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise ModelError(f"{name} 必须是 [x, y]")
    return (_num(value[0], f"{name}[0]"), _num(value[1], f"{name}[1]"))


def _mat_mul(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def _mat_vec(m: list[list[float]], v: tuple[float, float, float]) -> tuple[float, float, float]:
    return (
        m[0][0] * v[0] + m[0][1] * v[1] + m[0][2] * v[2],
        m[1][0] * v[0] + m[1][1] * v[1] + m[1][2] * v[2],
        m[2][0] * v[0] + m[2][1] * v[1] + m[2][2] * v[2],
    )


def rotation_matrix(rotation_deg: Any) -> list[list[float]]:
    if rotation_deg is None:
        return [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
    rx, ry, rz = (math.radians(_num(v, "rotation")) for v in _vec3(rotation_deg, "rotation"))
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)
    mx = [[1, 0, 0], [0, cx, -sx], [0, sx, cx]]
    my = [[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]
    mz = [[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]
    return _mat_mul(mz, _mat_mul(my, mx))


def _normalize(v: tuple[float, float, float]) -> tuple[float, float, float]:
    length = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    if length < 1e-12:
        return (0.0, 1.0, 0.0)
    return (v[0] / length, v[1] / length, v[2] / length)


def _transform(geo: Geometry, rot: list[list[float]], pos: tuple[float, float, float]) -> Geometry:
    out = Geometry()
    out.positions = [tuple(a + b for a, b in zip(_mat_vec(rot, v), pos)) for v in geo.positions]
    out.normals = [_normalize(_mat_vec(rot, n)) for n in geo.normals]
    out.indices = list(geo.indices)
    return out


def _combine(target: Geometry, source: Geometry, rot: list[list[float]], pos: tuple[float, float, float]) -> None:
    transformed = _transform(source, rot, pos)
    offset = len(target.positions)
    target.positions.extend(transformed.positions)
    target.normals.extend(transformed.normals)
    target.indices.extend(offset + idx for idx in transformed.indices)


def _quad(geo: Geometry, corners: list[tuple[float, float, float]], normal: tuple[float, float, float]) -> None:
    offset = len(geo.positions)
    geo.positions.extend(corners)
    geo.normals.extend([normal] * 4)
    geo.indices.extend([offset, offset + 1, offset + 2, offset, offset + 2, offset + 3])


def box_geometry(size: tuple[float, float, float]) -> Geometry:
    sx, sy, sz = size
    if sx <= 0 or sy <= 0 or sz <= 0:
        raise ModelError("box.size 的三个分量必须大于 0")
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    geo = Geometry()
    _quad(geo, [(hx, -hy, -hz), (hx, hy, -hz), (hx, hy, hz), (hx, -hy, hz)], (1, 0, 0))
    _quad(geo, [(-hx, -hy, hz), (-hx, hy, hz), (-hx, hy, -hz), (-hx, -hy, -hz)], (-1, 0, 0))
    _quad(geo, [(-hx, hy, hz), (hx, hy, hz), (hx, hy, -hz), (-hx, hy, -hz)], (0, 1, 0))
    _quad(geo, [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, -hy, hz), (-hx, -hy, hz)], (0, -1, 0))
    _quad(geo, [(hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz), (-hx, -hy, hz)], (0, 0, 1))
    _quad(geo, [(-hx, -hy, -hz), (-hx, hy, -hz), (hx, hy, -hz), (hx, -hy, -hz)], (0, 0, -1))
    return geo


def cylinder_geometry(radius: float, height: float, segments: int = 24) -> Geometry:
    if radius <= 0 or height <= 0:
        raise ModelError("cylinder.radius 和 height 必须大于 0")
    segments = int(segments)
    if segments < 3:
        raise ModelError("cylinder.segments 至少为 3")
    hy = height / 2
    geo = Geometry()
    for i in range(segments):
        a0 = 2 * math.pi * i / segments
        a1 = 2 * math.pi * (i + 1) / segments
        n0 = (math.cos(a0), 0.0, math.sin(a0))
        n1 = (math.cos(a1), 0.0, math.sin(a1))
        p0b = (radius * n0[0], -hy, radius * n0[2])
        p0t = (radius * n0[0], hy, radius * n0[2])
        p1b = (radius * n1[0], -hy, radius * n1[2])
        p1t = (radius * n1[0], hy, radius * n1[2])
        offset = len(geo.positions)
        geo.positions.extend([p0b, p0t, p1t, p1b])
        geo.normals.extend([n0, n0, n1, n1])
        geo.indices.extend([offset, offset + 1, offset + 2, offset, offset + 2, offset + 3])

    top_center = len(geo.positions)
    geo.positions.append((0.0, hy, 0.0))
    geo.normals.append((0.0, 1.0, 0.0))
    bottom_center = len(geo.positions)
    geo.positions.append((0.0, -hy, 0.0))
    geo.normals.append((0.0, -1.0, 0.0))
    ring: list[int] = []
    for i in range(segments):
        a = 2 * math.pi * i / segments
        x, z = radius * math.cos(a), radius * math.sin(a)
        idx = len(geo.positions)
        geo.positions.append((x, hy, z))
        geo.normals.append((0.0, 1.0, 0.0))
        ring.append(idx)
    bottom_ring: list[int] = []
    for i in range(segments):
        a = 2 * math.pi * i / segments
        x, z = radius * math.cos(a), radius * math.sin(a)
        idx = len(geo.positions)
        geo.positions.append((x, -hy, z))
        geo.normals.append((0.0, -1.0, 0.0))
        bottom_ring.append(idx)
    for i in range(segments):
        j = (i + 1) % segments
        geo.indices.extend([top_center, ring[j], ring[i]])
        geo.indices.extend([bottom_center, bottom_ring[i], bottom_ring[j]])
    return geo


def _polygon_area(points: list[tuple[float, float]]) -> float:
    return 0.5 * sum(points[i][0] * points[(i + 1) % len(points)][1] - points[(i + 1) % len(points)][0] * points[i][1]
                     for i in range(len(points)))


def _point_in_triangle(p: tuple[float, float], a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> bool:
    def cross(u: tuple[float, float], v: tuple[float, float]) -> float:
        return u[0] * v[1] - u[1] * v[0]
    ab = (b[0] - a[0], b[1] - a[1])
    bc = (c[0] - b[0], c[1] - b[1])
    ca = (a[0] - c[0], a[1] - c[1])
    ap = (p[0] - a[0], p[1] - a[1])
    bp = (p[0] - b[0], p[1] - b[1])
    cp = (p[0] - c[0], p[1] - c[1])
    return cross(ab, ap) >= -1e-9 and cross(bc, bp) >= -1e-9 and cross(ca, cp) >= -1e-9


def triangulate_polygon(points: list[tuple[float, float]]) -> list[tuple[int, int, int]]:
    if len(points) < 3:
        raise ModelError("extrude.profile 至少需要 3 个点")
    indices = list(range(len(points)))
    if _polygon_area(points) < 0:
        indices.reverse()
    triangles: list[tuple[int, int, int]] = []
    guard = 0
    while len(indices) > 3 and guard < len(points) * len(points):
        guard += 1
        found = False
        for i in range(len(indices)):
            ia = indices[i - 1]
            ib = indices[i]
            ic = indices[(i + 1) % len(indices)]
            a, b, c = points[ia], points[ib], points[ic]
            cross = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if cross <= 1e-9:
                continue
            if any(_point_in_triangle(points[j], a, b, c) for j in indices if j not in (ia, ib, ic)):
                continue
            triangles.append((ia, ib, ic))
            indices.pop(i)
            found = True
            break
        if not found:
            raise ModelError("extrude.profile 无法三角化，请检查是否为简单多边形")
    if len(indices) == 3:
        triangles.append((indices[0], indices[1], indices[2]))
    return triangles


def extrude_geometry(profile: list[tuple[float, float]], depth: float) -> Geometry:
    if depth <= 0:
        raise ModelError("extrude.depth 必须大于 0")
    pts = list(profile)
    if _polygon_area(pts) < 0:
        pts.reverse()
    triangles = triangulate_polygon(pts)
    hz = depth / 2
    geo = Geometry()

    for ia, ib, ic in triangles:
        a, b, c = pts[ia], pts[ib], pts[ic]
        offset = len(geo.positions)
        geo.positions.extend([(a[0], a[1], hz), (b[0], b[1], hz), (c[0], c[1], hz)])
        geo.normals.extend([(0.0, 0.0, 1.0)] * 3)
        geo.indices.extend([offset, offset + 1, offset + 2])
        offset = len(geo.positions)
        geo.positions.extend([(a[0], a[1], -hz), (c[0], c[1], -hz), (b[0], b[1], -hz)])
        geo.normals.extend([(0.0, 0.0, -1.0)] * 3)
        geo.indices.extend([offset, offset + 1, offset + 2])

    for i in range(len(pts)):
        p0 = pts[i]
        p1 = pts[(i + 1) % len(pts)]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        normal = _normalize((dy, -dx, 0.0))
        offset = len(geo.positions)
        geo.positions.extend([
            (p0[0], p0[1], -hz),
            (p1[0], p1[1], -hz),
            (p1[0], p1[1], hz),
            (p0[0], p0[1], hz),
        ])
        geo.normals.extend([normal] * 4)
        geo.indices.extend([offset, offset + 1, offset + 2, offset, offset + 2, offset + 3])
    return geo


def _hex_to_linear(color: str) -> tuple[float, float, float, float]:
    value = str(color).strip()
    if value.startswith("#"):
        value = value[1:]
    if len(value) == 3:
        value = "".join(ch * 2 for ch in value)
    if len(value) != 6:
        raise ModelError(f"颜色必须是 #rgb 或 #rrggbb: {color}")
    try:
        channels = [int(value[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    except ValueError as exc:
        raise ModelError(f"颜色必须是十六进制: {color}") from exc

    def linear(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (linear(channels[0]), linear(channels[1]), linear(channels[2]), 1.0)


def _load_yaml(path: Path) -> Any:
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ModelError(f"无法读取 {path}: {exc}") from exc
    except yaml.YAMLError as exc:
        raise ModelError(f"{path} 不是合法 YAML: {exc}") from exc


def _iter_part_defs(document: Any) -> list[dict[str, Any]]:
    if isinstance(document, list):
        return [item for item in document if isinstance(item, dict)]
    if isinstance(document, dict):
        if isinstance(document.get("parts"), list):
            return [item for item in document["parts"] if isinstance(item, dict)]
        if "primitive" in document:
            return [document]
    raise ModelError("部件 YAML 必须是 parts 列表、单个 primitive 或列表")


def load_building_config(building_dir: Path) -> dict[str, Any]:
    building_dir = building_dir.resolve()
    building_yaml = building_dir / "building.yaml"
    if not building_yaml.is_file():
        raise ModelError(f"找不到 {building_yaml}")
    config = _load_yaml(building_yaml)
    if not isinstance(config, dict):
        raise ModelError("building.yaml 顶层必须是对象")

    materials = config.get("materials") or {}
    if not isinstance(materials, dict):
        raise ModelError("building.yaml 的 materials 必须是对象")

    raw_parts = config.get("parts") or []
    if not isinstance(raw_parts, list):
        raise ModelError("building.yaml 的 parts 必须是列表")
    part_defs: list[dict[str, Any]] = []
    for item in raw_parts:
        if isinstance(item, str):
            part_path = building_dir / item
            if not part_path.is_file():
                raise ModelError(f"找不到部件文件 {part_path}")
            part_defs.extend(_iter_part_defs(_load_yaml(part_path)))
        elif isinstance(item, dict):
            part_defs.extend(_iter_part_defs(item))
        else:
            raise ModelError("building.yaml 的 parts 条目必须是文件路径或对象")

    if not part_defs:
        raise ModelError("building.yaml 没有任何部件定义")
    return {"config": config, "materials": materials, "parts": part_defs, "dir": building_dir}


def _resolve_material(name: Any, materials: dict[str, Any], context: str) -> str:
    material = str(name).strip() if name is not None else "default"
    if material not in materials:
        if material == "default" and "default" not in materials:
            materials["default"] = {"color": "#cccccc", "roughness": 0.8}
            return material
        raise ModelError(f"{context}: 未定义材质 {material!r}")
    return material


def _compile_primitive(part: dict[str, Any], materials: dict[str, Any],
                       default_material: str | None, name_prefix: str) -> dict[str, Geometry]:
    primitive = str(part.get("primitive", "box")).lower()
    rot = rotation_matrix(part.get("rotation"))
    pos = _vec3(part.get("position"), "position", (0.0, 0.0, 0.0))

    if primitive == "array":
        inherited = part.get("material", default_material)
        if inherited is not None:
            inherited = _resolve_material(inherited, materials, part.get("id", name_prefix))
        count = int(part.get("count", 1))
        if count < 1 or count > 10000:
            raise ModelError("array.count 必须在 1 到 10000 之间")
        step = _vec3(part.get("step"), "array.step", (0.0, 0.0, 0.0))
        child = part.get("child")
        if not isinstance(child, dict):
            raise ModelError("array.child 必须是部件对象")
        child_meshes = _compile_primitive(child, materials, inherited, f"{name_prefix}/array")
        result: dict[str, Geometry] = {}
        rotated_step = _mat_vec(rot, step)
        for index in range(count):
            offset = (
                pos[0] + rotated_step[0] * index,
                pos[1] + rotated_step[1] * index,
                pos[2] + rotated_step[2] * index,
            )
            for mat_name, child_geo in child_meshes.items():
                result.setdefault(mat_name, Geometry())
                _combine(result[mat_name], child_geo, rot, offset)
        return result

    material = _resolve_material(part.get("material", default_material), materials, part.get("id", name_prefix))

    if primitive == "box":
        geo = box_geometry(_vec3(part.get("size"), "box.size"))
        return {material: _transform(geo, rot, pos)}

    if primitive == "cylinder":
        radius = _num(part.get("radius"), "cylinder.radius")
        height = _num(part.get("height"), "cylinder.height")
        segments = int(part.get("segments", 24))
        geo = cylinder_geometry(radius, height, segments)
        return {material: _transform(geo, rot, pos)}

    if primitive == "extrude":
        raw_profile = part.get("profile")
        if not isinstance(raw_profile, list):
            raise ModelError("extrude.profile 必须是 [[x, y], ...]")
        profile = [_vec2(point, "extrude.profile point") for point in raw_profile]
        depth = _num(part.get("depth"), "extrude.depth")
        geo = extrude_geometry(profile, depth)
        return {material: _transform(geo, rot, pos)}

    raise ModelError(f"不支持的 primitive: {primitive}")


def compile_building_config(loaded: dict[str, Any]) -> list[PartGroup]:
    config = loaded["config"]
    materials = loaded["materials"]
    groups: list[PartGroup] = []
    seen_names: set[str] = set()
    for index, part in enumerate(loaded["parts"]):
        if not isinstance(part, dict):
            raise ModelError("部件定义必须是对象")
        raw_id = part.get("id") or f"part-{index + 1}"
        name = str(raw_id)
        suffix = 2
        original = name
        while name in seen_names:
            name = f"{original}-{suffix}"
            suffix += 1
        seen_names.add(name)
        meshes = _compile_primitive(part, materials, None, name)
        for material_name, geo in meshes.items():
            if not geo.indices:
                raise ModelError(f"部件 {name} 没有生成任何几何体")
        groups.append(PartGroup(name=name, meshes=meshes))

    # Include explicit metadata only if it exists; not required by the GLB.
    if config.get("materials") is None:
        loaded["materials"] = materials
    return groups


def _material_json(name: str, values: dict[str, Any]) -> dict[str, Any]:
    base = _hex_to_linear(values.get("color", "#cccccc"))
    return {
        "name": name,
        "pbrMetallicRoughness": {
            "baseColorFactor": [round(v, 6) for v in base],
            "metallicFactor": round(_num(values.get("metallic", 0.0), "materials.metallic"), 4),
            "roughnessFactor": round(_num(values.get("roughness", 0.8), "materials.roughness"), 4),
        },
    }


def write_glb(groups: list[PartGroup], materials: dict[str, Any], out_path: Path,
              metadata: dict[str, Any] | None = None) -> Path:
    bin_data = bytearray()
    buffer_views: list[dict[str, Any]] = []
    accessors: list[dict[str, Any]] = []

    def add_view(data: bytes, target: int | None = None) -> int:
        while len(bin_data) % 4:
            bin_data.append(0)
        offset = len(bin_data)
        bin_data.extend(data)
        view: dict[str, Any] = {"buffer": 0, "byteOffset": offset, "byteLength": len(data)}
        if target is not None:
            view["target"] = target
        buffer_views.append(view)
        return len(buffer_views) - 1

    def add_position_accessor(positions: list[tuple[float, float, float]]) -> int:
        flat = [component for point in positions for component in point]
        view = add_view(struct.pack(f"<{len(flat)}f", *flat), 34962)
        accessors.append({
            "bufferView": view,
            "componentType": 5126,
            "count": len(positions),
            "type": "VEC3",
            "min": [min(p[i] for p in positions) for i in range(3)],
            "max": [max(p[i] for p in positions) for i in range(3)],
        })
        return len(accessors) - 1

    def add_normal_accessor(normals: list[tuple[float, float, float]]) -> int:
        flat = [component for point in normals for component in point]
        view = add_view(struct.pack(f"<{len(flat)}f", *flat), 34962)
        accessors.append({
            "bufferView": view,
            "componentType": 5126,
            "count": len(normals),
            "type": "VEC3",
        })
        return len(accessors) - 1

    def add_index_accessor(indices: list[int]) -> int:
        data = struct.pack(f"<{len(indices)}I", *indices)
        view = add_view(data, 34963)
        accessors.append({
            "bufferView": view,
            "componentType": 5125,
            "count": len(indices),
            "type": "SCALAR",
        })
        return len(accessors) - 1

    # Material table: keep all defined materials in stable order.
    material_names = list(materials.keys())
    if not material_names:
        material_names = ["default"]
        materials = {"default": {"color": "#cccccc", "roughness": 0.8}}
    gltf_materials: list[dict[str, Any]] = []
    material_index: dict[str, int] = {}
    for name in material_names:
        values = materials.get(name) or {}
        if not isinstance(values, dict):
            raise ModelError(f"materials.{name} 必须是对象")
        material_index[name] = len(gltf_materials)
        gltf_materials.append(_material_json(name, values))

    gltf_meshes: list[dict[str, Any]] = []
    gltf_nodes: list[dict[str, Any]] = []
    for group in groups:
        primitives: list[dict[str, Any]] = []
        for mat_name in sorted(group.meshes):
            if mat_name not in material_index:
                raise ModelError(f"材质 {mat_name!r} 未写入材质表")
            geo = group.meshes[mat_name]
            primitives.append({
                "attributes": {
                    "POSITION": add_position_accessor(geo.positions),
                    "NORMAL": add_normal_accessor(geo.normals),
                },
                "indices": add_index_accessor(geo.indices),
                "material": material_index[mat_name],
                "mode": 4,
            })
        gltf_meshes.append({"name": group.name, "primitives": primitives})
        gltf_nodes.append({"name": group.name, "mesh": len(gltf_meshes) - 1})

    gltf: dict[str, Any] = {
        "asset": {"version": "2.0", "generator": "open-campus-3d compile_model.py"},
        "scene": 0,
        "scenes": [{"name": "Scene", "nodes": list(range(len(gltf_nodes)))}],
        "nodes": gltf_nodes,
        "meshes": gltf_meshes,
        "materials": gltf_materials,
        "accessors": accessors,
        "bufferViews": buffer_views,
        "buffers": [{"byteLength": len(bin_data)}],
    }
    if metadata:
        extras = {key: value for key, value in metadata.items() if isinstance(value, (str, int, float, bool))}
        if extras:
            gltf["asset"]["extras"] = extras

    json_bytes = json.dumps(gltf, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    while len(json_bytes) % 4:
        json_bytes += b" "
    while len(bin_data) % 4:
        bin_data.append(0)
    total = 12 + 8 + len(json_bytes) + 8 + len(bin_data)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("wb") as fp:
        fp.write(struct.pack("<4sII", b"glTF", 2, total))
        fp.write(struct.pack("<II", len(json_bytes), 0x4E4F534A))
        fp.write(json_bytes)
        fp.write(struct.pack("<II", len(bin_data), 0x004E4942))
        fp.write(bin_data)
    return out_path


def compile_building_dir(building_dir: Path, out_path: Path | None = None) -> Path:
    building_dir = building_dir.resolve()
    loaded = load_building_config(building_dir)
    groups = compile_building_config(loaded)
    target = out_path or (building_dir / "model.glb")
    metadata = loaded["config"]
    return write_glb(groups, loaded["materials"], target, metadata)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("building_dir", help="包含 building.yaml 的模型目录")
    parser.add_argument("--out", default=None, help="输出 GLB 路径（默认: <building_dir>/model.glb）")
    args = parser.parse_args()
    try:
        target = compile_building_dir(Path(args.building_dir), Path(args.out).resolve() if args.out else None)
    except ModelError as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 1
    print(f"Compiled {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

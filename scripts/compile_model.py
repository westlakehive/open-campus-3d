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
import copy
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
class ImportedAsset:
    path: Path
    token: int
    gltf: dict[str, Any]
    binary: bytes
    mesh_nodes: list[dict[str, Any]]


@dataclass
class ImportedNode:
    asset: ImportedAsset
    node: dict[str, Any]
    matrix: list[list[float]]


@dataclass
class CompiledContent:
    meshes: dict[str, Geometry] = field(default_factory=dict)
    imported: list[ImportedNode] = field(default_factory=list)


@dataclass
class PartGroup:
    name: str
    meshes: dict[str, Geometry] = field(default_factory=dict)
    imported: list[ImportedNode] = field(default_factory=list)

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


def _mat4_identity() -> list[list[float]]:
    return [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]


def _mat4_mul(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def _mat4_from_rot_pos(rot3: list[list[float]], pos: tuple[float, float, float]) -> list[list[float]]:
    return [
        [rot3[0][0], rot3[0][1], rot3[0][2], pos[0]],
        [rot3[1][0], rot3[1][1], rot3[1][2], pos[1]],
        [rot3[2][0], rot3[2][1], rot3[2][2], pos[2]],
        [0.0, 0.0, 0.0, 1.0],
    ]


def _mat4_point(m: list[list[float]], point: tuple[float, float, float]) -> tuple[float, float, float]:
    x, y, z = point
    return (
        m[0][0] * x + m[0][1] * y + m[0][2] * z + m[0][3],
        m[1][0] * x + m[1][1] * y + m[1][2] * z + m[1][3],
        m[2][0] * x + m[2][1] * y + m[2][2] * z + m[2][3],
    )


def _mat3_inverse_transpose(m4: list[list[float]]) -> list[list[float]]:
    a, b, c = m4[0][0], m4[0][1], m4[0][2]
    d, e, f = m4[1][0], m4[1][1], m4[1][2]
    g, h, i = m4[2][0], m4[2][1], m4[2][2]
    det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    if abs(det) < 1e-12:
        return [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]

    # inverse transpose = cofactor / det
    return [
        [(e * i - f * h) / det, -(b * i - c * h) / det, (b * f - c * e) / det],
        [-(d * i - f * g) / det, (a * i - c * g) / det, -(a * f - c * d) / det],
        [(d * h - e * g) / det, -(a * h - b * g) / det, (a * e - b * d) / det],
    ]


def _source_local_matrix(node: dict[str, Any]) -> list[list[float]]:
    if "matrix" in node:
        values = node["matrix"]
        if len(values) != 16:
            raise ModelError("details GLB 的 node.matrix 长度不是 16")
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


def _read_glb(path: Path) -> tuple[dict[str, Any], bytes]:
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise ModelError(f"无法读取 {path}: {exc}") from exc
    if len(data) < 20:
        raise ModelError(f"{path} 不是有效 GLB 文件")
    magic, version, total = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF" or version != 2:
        raise ModelError(f"{path} 不是 glTF 2.0 GLB")
    if total != len(data):
        raise ModelError(f"{path} GLB 头长度与实际文件不一致")
    offset = 12
    doc: dict[str, Any] | None = None
    binary = b""
    while offset + 8 <= len(data):
        length, chunk_type = struct.unpack_from("<II", data, offset)
        offset += 8
        chunk = data[offset:offset + length]
        offset += length
        if chunk_type == 0x4E4F534A:
            doc = json.loads(chunk.decode("utf-8"))
        elif chunk_type == 0x004E4942:
            binary = chunk
    if not isinstance(doc, dict):
        raise ModelError(f"{path} 缺少 JSON chunk")
    return doc, binary


def _glb_mesh_nodes(gltf: dict[str, Any], path: Path) -> list[dict[str, Any]]:
    nodes = gltf.get("nodes", [])
    if not nodes:
        return []
    scene_index = int(gltf.get("scene", 0))
    scenes = gltf.get("scenes", [])
    if scenes and scene_index < len(scenes):
        roots = [int(v) for v in scenes[scene_index].get("nodes", [])]
    else:
        children = {int(child) for node in nodes for child in node.get("children", [])}
        roots = [i for i in range(len(nodes)) if i not in children]

    result: list[dict[str, Any]] = []

    def walk(index: int, parent: list[list[float]]) -> None:
        node = nodes[index]
        world = _mat4_mul(parent, _source_local_matrix(node))
        mesh_index = node.get("mesh")
        if mesh_index is not None:
            name = str(node.get("name") or f"node-{index}")
            result.append({"node_index": index, "name": name, "mesh_index": int(mesh_index), "world_matrix": world})
        for child in node.get("children", []):
            walk(int(child), world)

    for root in roots:
        walk(root, _mat4_identity())
    if not result:
        raise ModelError(f"{path} 不包含任何 mesh node")
    return result


def load_imported_glb(path: Path, cache: dict[Path, ImportedAsset]) -> ImportedAsset:
    path = path.resolve()
    if path in cache:
        return cache[path]
    gltf, binary = _read_glb(path)
    asset = ImportedAsset(path=path, token=len(cache) + 1, gltf=gltf, binary=binary, mesh_nodes=_glb_mesh_nodes(gltf, path))
    cache[path] = asset
    return asset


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


def _compile_mesh_import(part: dict[str, Any], base_dir: Path, asset_cache: dict[Path, ImportedAsset],
                         rot: list[list[float]], pos: tuple[float, float, float]) -> list[ImportedNode]:
    file_value = part.get("file")
    if not file_value:
        raise ModelError("mesh.file 不能为空")
    path = (base_dir / str(file_value)).resolve()
    try:
        path.relative_to(base_dir.resolve())
    except ValueError as exc:
        raise ModelError("mesh.file 必须位于当前模型目录内，避免读取仓库外文件") from exc
    if not path.is_file():
        raise ModelError(f"找不到 mesh 文件 {path}")
    asset = load_imported_glb(path, asset_cache)

    selected = asset.mesh_nodes
    if "nodes" in part:
        raw_nodes = part.get("nodes")
        if not isinstance(raw_nodes, list) or not raw_nodes:
            raise ModelError("mesh.nodes 必须是非空列表（节点名或节点序号）")
        matches: list[dict[str, Any]] = []
        seen: set[int] = set()
        for item in raw_nodes:
            if isinstance(item, int):
                found = [n for n in asset.mesh_nodes if n["node_index"] == item]
            else:
                key = str(item)
                found = [n for n in asset.mesh_nodes if n["name"] == key]
                if not found:
                    found = [n for n in asset.mesh_nodes if f"node-{n['node_index']}" == key]
            if not found:
                raise ModelError(f"mesh.nodes 中找不到节点 {item!r}（{path.name}）")
            for node in found:
                if node["node_index"] not in seen:
                    seen.add(node["node_index"])
                    matches.append(node)
        selected = matches

    matrix = _mat4_from_rot_pos(rot, pos)
    return [ImportedNode(asset=asset, node=node, matrix=matrix) for node in selected]


def _compile_primitive(part: dict[str, Any], materials: dict[str, Any],
                       default_material: str | None, name_prefix: str,
                       building_dir: Path, asset_cache: dict[Path, ImportedAsset]) -> CompiledContent:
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
        child_content = _compile_primitive(child, materials, inherited, f"{name_prefix}/array", building_dir, asset_cache)
        result = CompiledContent()
        rotated_step = _mat_vec(rot, step)
        for index in range(count):
            offset = (
                pos[0] + rotated_step[0] * index,
                pos[1] + rotated_step[1] * index,
                pos[2] + rotated_step[2] * index,
            )
            for mat_name, child_geo in child_content.meshes.items():
                result.meshes.setdefault(mat_name, Geometry())
                _combine(result.meshes[mat_name], child_geo, rot, offset)
            parent_matrix = _mat4_from_rot_pos(rot, offset)
            for imported in child_content.imported:
                result.imported.append(ImportedNode(
                    asset=imported.asset,
                    node=imported.node,
                    matrix=_mat4_mul(parent_matrix, imported.matrix),
                ))
        return result

    if primitive == "mesh":
        return CompiledContent(imported=_compile_mesh_import(part, building_dir, asset_cache, rot, pos))

    material = _resolve_material(part.get("material", default_material), materials, part.get("id", name_prefix))

    if primitive == "box":
        geo = box_geometry(_vec3(part.get("size"), "box.size"))
        return CompiledContent(meshes={material: _transform(geo, rot, pos)})

    if primitive == "cylinder":
        radius = _num(part.get("radius"), "cylinder.radius")
        height = _num(part.get("height"), "cylinder.height")
        segments = int(part.get("segments", 24))
        geo = cylinder_geometry(radius, height, segments)
        return CompiledContent(meshes={material: _transform(geo, rot, pos)})

    if primitive == "extrude":
        raw_profile = part.get("profile")
        if not isinstance(raw_profile, list):
            raise ModelError("extrude.profile 必须是 [[x, y], ...]")
        profile = [_vec2(point, "extrude.profile point") for point in raw_profile]
        depth = _num(part.get("depth"), "extrude.depth")
        geo = extrude_geometry(profile, depth)
        return CompiledContent(meshes={material: _transform(geo, rot, pos)})

    raise ModelError(f"不支持的 primitive: {primitive}")


def compile_building_config(loaded: dict[str, Any]) -> list[PartGroup]:
    config = loaded["config"]
    materials = loaded["materials"]
    building_dir = Path(loaded["dir"])
    asset_cache: dict[Path, ImportedAsset] = {}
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
        content = _compile_primitive(part, materials, None, name, building_dir, asset_cache)
        if not content.meshes and not content.imported:
            raise ModelError(f"部件 {name} 没有生成任何几何体")
        for material_name, geo in content.meshes.items():
            if not geo.indices:
                raise ModelError(f"部件 {name} 没有生成几何体（材质 {material_name}）")
        groups.append(PartGroup(name=name, meshes=content.meshes, imported=content.imported))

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

    def add_view(data: bytes, target: int | None = None, byte_stride: int | None = None) -> int:
        while len(bin_data) % 4:
            bin_data.append(0)
        offset = len(bin_data)
        bin_data.extend(data)
        view: dict[str, Any] = {"buffer": 0, "byteOffset": offset, "byteLength": len(data)}
        if byte_stride is not None:
            view["byteStride"] = int(byte_stride)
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

    # Material table: YAML materials first, then materials preserved from mesh imports.
    material_names = list(materials.keys())
    gltf_materials: list[dict[str, Any]] = []
    material_index: dict[str, int] = {}
    for name in material_names:
        values = materials.get(name) or {}
        if not isinstance(values, dict):
            raise ModelError(f"materials.{name} 必须是对象")
        material_index[name] = len(gltf_materials)
        gltf_materials.append(_material_json(name, values))

    default_index: int | None = material_index.get("default")
    extensions_used: set[str] = set()

    def default_material_index() -> int:
        nonlocal default_index
        if default_index is None:
            default_index = len(gltf_materials)
            gltf_materials.append(_material_json("default", {"color": "#cccccc", "roughness": 0.8, "metallic": 0.0}))
            material_index["default"] = default_index
        return default_index

    gltf_images: list[dict[str, Any]] = []
    gltf_textures: list[dict[str, Any]] = []
    gltf_samplers: list[dict[str, Any]] = []
    image_cache: dict[tuple[int, int], int] = {}
    texture_cache: dict[tuple[int, int], int] = {}
    sampler_cache: dict[str, int] = {}
    imported_view_cache: dict[tuple[int, int], int] = {}
    imported_material_cache: dict[tuple[int, int], int] = {}

    def copy_view_bytes(asset: ImportedAsset, view_index: int, target: int | None = None) -> int:
        source_view = asset.gltf["bufferViews"][view_index]
        if int(source_view.get("buffer", 0)) != 0:
            raise ModelError(f"{asset.path.name} 使用了外部 buffer，无法合并；请重新导出内嵌 GLB")
        offset = int(source_view.get("byteOffset", 0))
        length = int(source_view["byteLength"])
        data = asset.binary[offset:offset + length]
        if len(data) != length:
            raise ModelError(f"{asset.path.name} bufferView 数据不完整")
        return add_view(data, target=target, byte_stride=source_view.get("byteStride"))

    def copy_source_image(asset: ImportedAsset, image_index: int) -> int:
        key = (asset.token, image_index)
        if key in image_cache:
            return image_cache[key]
        source = asset.gltf.get("images", [])[image_index]
        if "bufferView" in source:
            view_index = copy_view_bytes(asset, int(source["bufferView"]))
            mime = source.get("mimeType") or "image/png"
            image = {"bufferView": view_index, "mimeType": mime}
            if source.get("name"):
                image["name"] = source["name"]
        else:
            raise ModelError(
                f"{asset.path.name} 使用了外部 URI 图片，当前只支持 GLB 内嵌纹理；请重新导出为内嵌 GLB"
            )
        gltf_images.append(image)
        image_cache[key] = len(gltf_images) - 1
        return image_cache[key]

    def copy_source_sampler(asset: ImportedAsset, sampler_index: int) -> int:
        samplers = asset.gltf.get("samplers", [])
        source = samplers[sampler_index]
        key = json.dumps(source, sort_keys=True, ensure_ascii=False)
        if key not in sampler_cache:
            gltf_samplers.append(copy.deepcopy(source))
            sampler_cache[key] = len(gltf_samplers) - 1
        return sampler_cache[key]

    def copy_source_texture(asset: ImportedAsset, texture_index: int) -> int:
        key = (asset.token, texture_index)
        if key in texture_cache:
            return texture_cache[key]
        source = asset.gltf.get("textures", [])[texture_index]
        if source.get("extensions"):
            raise ModelError(
                f"{asset.path.name} 的纹理使用了扩展（如 KTX2/BasisU），请先导出普通内嵌 PNG/JPEG GLB"
            )
        if "source" not in source:
            raise ModelError(f"{asset.path.name} 的纹理缺少 source")
        new_source = copy_source_image(asset, int(source["source"]))
        texture: dict[str, Any] = {"source": new_source}
        if source.get("name"):
            texture["name"] = source["name"]
        if "sampler" in source:
            texture["sampler"] = copy_source_sampler(asset, int(source["sampler"]))
        gltf_textures.append(texture)
        texture_cache[key] = len(gltf_textures) - 1
        return texture_cache[key]

    def remap_texture_refs(node: Any, asset: ImportedAsset, parent_key: str = "") -> Any:
        if isinstance(node, list):
            return [remap_texture_refs(item, asset, parent_key) for item in node]
        if isinstance(node, dict):
            result: dict[str, Any] = {}
            for key, value in node.items():
                if (
                    key == "index"
                    and isinstance(value, int)
                    and parent_key.lower().endswith("texture")
                    and 0 <= value < len(asset.gltf.get("textures", []))
                ):
                    result[key] = copy_source_texture(asset, value)
                else:
                    result[key] = remap_texture_refs(value, asset, key)
            return result
        return node

    def import_source_material(asset: ImportedAsset, material_idx: int | None) -> int:
        if material_idx is None:
            return default_material_index()
        key = (asset.token, int(material_idx))
        if key in imported_material_cache:
            return imported_material_cache[key]
        source_materials = asset.gltf.get("materials", [])
        if int(material_idx) >= len(source_materials):
            return default_material_index()
        material = copy.deepcopy(source_materials[int(material_idx)])
        extensions_used.update(asset.gltf.get("extensionsUsed", []))
        extensions_used.update((material.get("extensions") or {}).keys())
        material = remap_texture_refs(material, asset)
        if material.get("name"):
            material["name"] = f"{asset.path.stem}:{material['name']}"
        gltf_materials.append(material)
        imported_material_cache[key] = len(gltf_materials) - 1
        return imported_material_cache[key]

    def copy_source_accessor(asset: ImportedAsset, accessor_index: int) -> int:
        source = asset.gltf["accessors"][accessor_index]
        if source.get("sparse"):
            raise ModelError(f"{asset.path.name} 使用 sparse accessor，当前不支持")
        if "bufferView" not in source:
            raise ModelError(f"{asset.path.name} 的 accessor 缺少 bufferView")
        view_index = int(source["bufferView"])
        key = (asset.token, view_index)
        if key not in imported_view_cache:
            source_view = asset.gltf["bufferViews"][view_index]
            imported_view_cache[key] = copy_view_bytes(asset, view_index, target=source_view.get("target"))
        new_accessor = copy.deepcopy(source)
        new_accessor["bufferView"] = imported_view_cache[key]
        accessors.append(new_accessor)
        return len(accessors) - 1

    def read_float_vec3(asset: ImportedAsset, accessor: dict[str, Any]) -> list[tuple[float, float, float]]:
        if accessor.get("componentType") != 5126 or accessor.get("type") != "VEC3":
            raise ModelError(f"{asset.path.name} 的 POSITION/NORMAL 不是 float VEC3")
        if "bufferView" not in accessor:
            raise ModelError(f"{asset.path.name} 的几何 accessor 缺少 bufferView")
        view = asset.gltf["bufferViews"][int(accessor["bufferView"])]
        if int(view.get("buffer", 0)) != 0:
            raise ModelError(f"{asset.path.name} 使用外部 buffer")
        stride = int(view.get("byteStride", 12))
        base = int(view.get("byteOffset", 0)) + int(accessor.get("byteOffset", 0))
        count = int(accessor["count"])
        result: list[tuple[float, float, float]] = []
        for index in range(count):
            offset = base + index * stride
            if offset + 12 > len(asset.binary):
                raise ModelError(f"{asset.path.name} 的顶点数据越界")
            result.append(struct.unpack_from("<3f", asset.binary, offset))
        return result

    def transform_source_accessor(asset: ImportedAsset, accessor_index: int,
                                  matrix: list[list[float]], kind: str) -> int:
        source = asset.gltf["accessors"][accessor_index]
        values = read_float_vec3(asset, source)
        if kind == "POSITION":
            transformed = [_mat4_point(matrix, value) for value in values]
            return add_position_accessor(transformed)
        normal_matrix = _mat3_inverse_transpose(matrix)
        transformed = []
        for value in values:
            nx, ny, nz = _mat_vec(normal_matrix, value)
            transformed.append(_normalize((nx, ny, nz)))
        return add_normal_accessor(transformed)

    def unique_node_name(base: str, used: set[str]) -> str:
        candidate = base
        suffix = 2
        while candidate in used:
            candidate = f"{base}-{suffix}"
            suffix += 1
        used.add(candidate)
        return candidate

    gltf_meshes: list[dict[str, Any]] = []
    gltf_nodes: list[dict[str, Any]] = []
    used_node_names: set[str] = set()

    for group in groups:
        if group.meshes:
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
            mesh_index = len(gltf_meshes)
            gltf_meshes.append({"name": group.name, "primitives": primitives})
            gltf_nodes.append({"name": unique_node_name(group.name, used_node_names), "mesh": mesh_index})

        for imported_index, imported in enumerate(group.imported):
            asset = imported.asset
            source_node = imported.node
            source_mesh = asset.gltf["meshes"][int(source_node["mesh_index"])]
            final_matrix = _mat4_mul(imported.matrix, source_node["world_matrix"])
            primitives: list[dict[str, Any]] = []
            for primitive in source_mesh.get("primitives", []):
                if primitive.get("extensions"):
                    raise ModelError(
                        f"{asset.path.name} 使用了 mesh primitive 扩展（如 Draco），请先解压/重新导出为普通 GLB"
                    )
                attributes: dict[str, int] = {}
                for attr_name, src_accessor in (primitive.get("attributes") or {}).items():
                    if attr_name == "POSITION":
                        attributes[attr_name] = transform_source_accessor(asset, int(src_accessor), final_matrix, "POSITION")
                    elif attr_name == "NORMAL":
                        attributes[attr_name] = transform_source_accessor(asset, int(src_accessor), final_matrix, "NORMAL")
                    else:
                        attributes[attr_name] = copy_source_accessor(asset, int(src_accessor))
                out_primitive: dict[str, Any] = {"attributes": attributes}
                if "indices" in primitive:
                    out_primitive["indices"] = copy_source_accessor(asset, int(primitive["indices"]))
                out_primitive["material"] = import_source_material(asset, primitive.get("material"))
                out_primitive["mode"] = int(primitive.get("mode", 4))
                primitives.append(out_primitive)
            if not primitives:
                raise ModelError(f"{asset.path.name} 的节点 {source_node['name']} 没有 primitive")
            source_name = source_node["name"]
            if len(group.imported) == 1 and not group.meshes:
                base_name = group.name
            else:
                base_name = f"{group.name}-{source_name}"
            node_name = unique_node_name(base_name, used_node_names)
            mesh_index = len(gltf_meshes)
            gltf_meshes.append({"name": node_name, "primitives": primitives})
            gltf_nodes.append({"name": node_name, "mesh": mesh_index})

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
    if gltf_images:
        gltf["images"] = gltf_images
    if gltf_textures:
        gltf["textures"] = gltf_textures
    if gltf_samplers:
        gltf["samplers"] = gltf_samplers
    if extensions_used:
        gltf["extensionsUsed"] = sorted(extensions_used)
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

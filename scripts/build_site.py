#!/usr/bin/env python3
"""Build or validate the Open Campus 3D static viewer site.

Usage:
    python3 scripts/build_site.py --check
    python3 scripts/build_site.py --out _site

Model directories live under models/<slug>/ and require model.glb. A
metadata.json file and preview image are optional. The script generates
catalog.json and copies only runtime files into the output directory.
"""

from __future__ import annotations

import argparse
import json
import shutil
import struct
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MODELS = ROOT / "models"
DEFAULT_SITE = ROOT / "site"
PREVIEW_NAMES = ("preview.webp", "preview.png", "preview.jpg", "preview.jpeg")
IGNORED_DIRS = {"__pycache__"}


def as_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        value = value.strip()
        return [value] if value else []
    if isinstance(value, (list, tuple)):
        return [str(item).strip() for item in value if str(item).strip()]
    return [str(value)]


def clean_text(value: Any) -> str:
    return "" if value is None else str(value).strip()


def is_valid_glb(path: Path) -> tuple[bool, str]:
    try:
        with path.open("rb") as fp:
            header = fp.read(12)
    except OSError as exc:
        return False, f"无法读取 {path.name}: {exc}"
    if len(header) < 12 or header[:4] != b"glTF":
        return False, f"{path.name} 不是有效的 GLB 文件（缺少 glTF 文件头）"
    version = struct.unpack("<I", header[4:8])[0]
    if version != 2:
        return False, f"{path.name} 使用 glTF 版本 {version}，查看器需要 glTF 2.0"
    return True, ""


def load_metadata(model_dir: Path, warnings: list[str]) -> dict[str, Any]:
    meta_path = model_dir / "metadata.json"
    if not meta_path.exists():
        warnings.append(f"{model_dir.name}: 没有 metadata.json，卡片将使用目录名")
        return {}
    try:
        data = json.loads(meta_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{model_dir.name}/metadata.json 不是合法 JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"{model_dir.name}/metadata.json 顶层必须是 JSON 对象")
    return data


def find_preview(model_dir: Path) -> str | None:
    for name in PREVIEW_NAMES:
        if (model_dir / name).is_file():
            return name
    for candidate in sorted(model_dir.iterdir()):
        if candidate.is_file() and candidate.stem.lower() == "preview" and candidate.suffix.lower() in {
            ".webp",
            ".png",
            ".jpg",
            ".jpeg",
        }:
            return candidate.name
    return None


def discover_models(models_dir: Path) -> tuple[list[dict[str, Any]], list[str], list[str]]:
    entries: list[dict[str, Any]] = []
    errors: list[str] = []
    warnings: list[str] = []

    if not models_dir.exists():
        return entries, [f"找不到模型目录: {models_dir}"], warnings

    for model_dir in sorted(models_dir.iterdir()):
        if not model_dir.is_dir():
            continue
        if model_dir.name.startswith(".") or model_dir.name.startswith("_") or model_dir.name in IGNORED_DIRS:
            continue

        model_path = model_dir / "model.glb"
        if not model_path.is_file():
            errors.append(f"{model_dir.name}: 缺少 model.glb")
            continue
        valid, message = is_valid_glb(model_path)
        if not valid:
            errors.append(message)
            continue

        try:
            metadata = load_metadata(model_dir, warnings)
        except ValueError as exc:
            errors.append(str(exc))
            continue

        preview_name = find_preview(model_dir)
        if preview_name is None:
            warnings.append(f"{model_dir.name}: 没有 preview 图片（可选）")

        authors = as_list(metadata.get("authors"))
        tags = as_list(metadata.get("tags"))
        slug = model_dir.name
        name = clean_text(metadata.get("name")) or clean_text(metadata.get("name_en")) or slug
        name_en = clean_text(metadata.get("name_en"))
        if name_en == name:
            name_en = ""

        entry = {
            "slug": slug,
            "name": name,
            "name_en": name_en,
            "description": clean_text(metadata.get("description")),
            "authors": authors,
            "status": clean_text(metadata.get("status")) or "draft",
            "tags": tags,
            "license": clean_text(metadata.get("license")) or "CC-BY-SA-4.0",
            "source": clean_text(metadata.get("source")),
            "notes": clean_text(metadata.get("notes")),
            "model_url": f"models/{slug}/model.glb",
            "preview_url": f"models/{slug}/{preview_name}" if preview_name else "",
            "github_url": f"https://github.com/westlakehive/open-campus-3d/tree/main/models/{slug}",
            "_model_path": str(model_path),
            "_preview_name": preview_name or "",
        }
        entries.append(entry)

    return entries, errors, warnings


def catalog_entry(entry: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in entry.items() if not key.startswith("_")}


def build_catalog(models_dir: Path) -> tuple[dict[str, Any], list[str], list[str]]:
    entries, errors, warnings = discover_models(models_dir)
    catalog = {
        "project": {
            "name": "Open Campus 3D",
            "repo": "https://github.com/westlakehive/open-campus-3d",
            "site": "https://westlakehive.github.io/open-campus-3d/",
        },
        "models": [catalog_entry(item) for item in entries],
    }
    return catalog, errors, warnings


def copy_runtime_models(entries: list[dict[str, Any]], out_dir: Path) -> None:
    for entry in entries:
        slug = entry["slug"]
        target_dir = out_dir / "models" / slug
        target_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(Path(entry["_model_path"]), target_dir / "model.glb")
        preview_name = entry["_preview_name"]
        if preview_name:
            source_preview = Path(entry["_model_path"]).parent / preview_name
            if source_preview.exists():
                shutil.copy2(source_preview, target_dir / preview_name)


def build_site(out_dir: Path, models_dir: Path, site_dir: Path) -> tuple[dict[str, Any], list[str], list[str]]:
    if not site_dir.is_dir():
        raise FileNotFoundError(f"找不到站点目录: {site_dir}")

    entries, errors, warnings = discover_models(models_dir)
    catalog = {
        "project": {
            "name": "Open Campus 3D",
            "repo": "https://github.com/westlakehive/open-campus-3d",
            "site": "https://westlakehive.github.io/open-campus-3d/",
        },
        "models": [catalog_entry(item) for item in entries],
    }
    if errors:
        return catalog, errors, warnings

    out_dir = out_dir.resolve()
    root = ROOT.resolve()
    if out_dir == root or out_dir == Path("/"):
        raise ValueError("输出目录不能是仓库根目录或系统根目录")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    shutil.copytree(site_dir, out_dir, dirs_exist_ok=True)
    copy_runtime_models(entries, out_dir)
    (out_dir / "catalog.json").write_text(
        json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return catalog, errors, warnings


def report(entries: list[dict[str, Any]], errors: list[str], warnings: list[str]) -> None:
    for warning in warnings:
        print(f"WARN  {warning}", file=sys.stderr)
    for error in errors:
        print(f"ERROR {error}", file=sys.stderr)
    print(f"Found {len(entries)} model(s), {len(errors)} error(s), {len(warnings)} warning(s).")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="只检查模型和元数据，不生成站点")
    parser.add_argument("--out", default=str(ROOT / "_site"), help="站点输出目录（默认: _site）")
    parser.add_argument("--models-dir", default=str(DEFAULT_MODELS), help=argparse.SUPPRESS)
    parser.add_argument("--site-dir", default=str(DEFAULT_SITE), help=argparse.SUPPRESS)
    args = parser.parse_args()

    models_dir = Path(args.models_dir).resolve()
    site_dir = Path(args.site_dir).resolve()
    out_dir = Path(args.out).resolve()

    if args.check:
        entries, errors, warnings = discover_models(models_dir)
        report(entries, errors, warnings)
        return 1 if errors else 0

    try:
        catalog, errors, warnings = build_site(out_dir, models_dir, site_dir)
    except Exception as exc:  # noqa: BLE001 - CLI should show a concise error
        print(f"ERROR {exc}", file=sys.stderr)
        return 1
    entries = catalog["models"]
    report(entries, errors, warnings)
    if errors:
        return 1
    print(f"Built site at {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

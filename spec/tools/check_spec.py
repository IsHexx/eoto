#!/usr/bin/env python3
"""
eoto 契约结构校验脚本。

检查内容：
1. JSON 与 YAML 文件可以解析。
2. 所有 $ref 指向的文件与 JSON Pointer 都存在。
3. OpenAPI 的 operationId 在全部文件中唯一。
4. x-mcp-tool 工具名在全部文件中唯一。
5. AsyncAPI 的每个 channel 都声明了 x-publisher 与 x-subscribers。

YAML 解析优先使用 PyYAML。未安装 PyYAML 时，使用系统中的 Ruby。

用法：
    python3 spec/tools/check_spec.py                  # 检查 spec/ 下所有契约版本
    python3 spec/tools/check_spec.py spec/2026-11-28  # 检查指定契约版本
"""

from __future__ import annotations

import json
import pathlib
import re
import shutil
import subprocess
import sys

SPEC_ROOT = pathlib.Path(__file__).resolve().parent.parent
VERSION_DIR_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")

_cache: dict[pathlib.Path, object] = {}


def load_yaml(path: pathlib.Path) -> object:
    try:
        import yaml  # type: ignore

        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except ImportError:
        pass
    if shutil.which("ruby") is None:
        sys.exit("需要 PyYAML 或 Ruby 才能解析 YAML 文件。")
    result = subprocess.run(
        ["ruby", "-ryaml", "-rjson", "-e", "puts JSON.generate(YAML.safe_load(File.read(ARGV[0])))", str(path)],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise ValueError(result.stderr.strip())
    return json.loads(result.stdout)


def load(path: pathlib.Path) -> object:
    path = path.resolve()
    if path not in _cache:
        if path.suffix == ".json":
            _cache[path] = json.loads(path.read_text(encoding="utf-8"))
        else:
            _cache[path] = load_yaml(path)
    return _cache[path]


def pointer_exists(doc: object, pointer: str) -> bool:
    current = doc
    for raw in [part for part in pointer.split("/") if part]:
        part = raw.replace("~1", "/").replace("~0", "~")
        if not isinstance(current, dict) or part not in current:
            return False
        current = current[part]
    return True


def check_refs(node: object, base: pathlib.Path, location: str, errors: list[str]) -> int:
    count = 0
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "$ref" and isinstance(value, str):
                count += 1
                file_part, _, pointer = value.partition("#")
                target = (base.parent / file_part) if file_part else base
                if not target.exists():
                    errors.append(f"{base.name}:{location}: 引用的文件不存在：{value}")
                elif not pointer_exists(load(target), pointer):
                    errors.append(f"{base.name}:{location}: 引用无法解析：{value}")
            else:
                count += check_refs(value, base, f"{location}/{key}", errors)
    elif isinstance(node, list):
        for index, value in enumerate(node):
            count += check_refs(value, base, f"{location}/{index}", errors)
    return count


def check_version(version_dir: pathlib.Path) -> list[str]:
    errors: list[str] = []
    files = sorted([*version_dir.rglob("*.json"), *version_dir.rglob("*.yaml")])
    operations: dict[str, list[str]] = {}
    tools: dict[str, list[str]] = {}
    ref_count = 0

    for path in files:
        try:
            doc = load(path)
        except (ValueError, json.JSONDecodeError) as exc:
            errors.append(f"{path.name}: 解析失败：{exc}")
            continue
        ref_count += check_refs(doc, path.resolve(), "", errors)
        if not isinstance(doc, dict):
            continue
        for route, item in (doc.get("paths") or {}).items():
            for method, operation in item.items():
                if not isinstance(operation, dict):
                    continue
                operation_id = operation.get("operationId")
                if operation_id:
                    operations.setdefault(operation_id, []).append(f"{path.name} {method.upper()} {route}")
                tool = operation.get("x-mcp-tool")
                if tool:
                    tools.setdefault(tool, []).append(operation_id or route)
        if "asyncapi" in doc:
            for name, channel in (doc.get("channels") or {}).items():
                for field in ("x-publisher", "x-subscribers"):
                    if field not in channel:
                        errors.append(f"{path.name}: channel {name} 缺少 {field}")

    for operation_id, places in operations.items():
        if len(places) > 1:
            errors.append(f"operationId 重复：{operation_id} {places}")
    for tool, places in tools.items():
        if len(places) > 1:
            errors.append(f"x-mcp-tool 重复：{tool} {places}")

    print(
        f"{version_dir.name}: {len(files)} 个文件，{ref_count} 个引用，"
        f"{len(operations)} 个接口操作，{len(tools)} 个 MCP 工具，{len(errors)} 个错误。"
    )
    return errors


def main() -> int:
    if len(sys.argv) > 1:
        targets = [pathlib.Path(arg).resolve() for arg in sys.argv[1:]]
    else:
        targets = sorted(p for p in SPEC_ROOT.iterdir() if p.is_dir() and VERSION_DIR_PATTERN.match(p.name))
    if not targets:
        print("没有找到契约版本目录。")
        return 0
    all_errors: list[str] = []
    for target in targets:
        all_errors.extend(check_version(target))
    for error in all_errors:
        print(f"[ERROR] {error}")
    return 1 if all_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())

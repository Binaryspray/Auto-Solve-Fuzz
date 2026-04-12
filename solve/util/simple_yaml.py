from __future__ import annotations

from pathlib import Path
from typing import Any


def _strip_comments(line: str) -> str:
    in_quote = False
    quote_char = ""
    result: list[str] = []
    for char in line:
        if char in ("'", '"'):
            if not in_quote:
                in_quote = True
                quote_char = char
            elif quote_char == char:
                in_quote = False
        if char == "#" and not in_quote:
            break
        result.append(char)
    return "".join(result).rstrip()


def _parse_scalar(value: str) -> Any:
    text = value.strip()
    if text in ("true", "True"):
        return True
    if text in ("false", "False"):
        return False
    if text in ("null", "None", "~"):
        return None
    if len(text) >= 2 and text[0] == text[-1] and text[0] in ("'", '"'):
        return text[1:-1]
    try:
        if "." in text:
            return float(text)
        return int(text)
    except ValueError:
        return text


def _clean_lines(text: str) -> list[tuple[int, str]]:
    lines: list[tuple[int, str]] = []
    for raw_line in text.splitlines():
        cleaned = _strip_comments(raw_line)
        if not cleaned.strip():
            continue
        indent = len(cleaned) - len(cleaned.lstrip(" "))
        lines.append((indent, cleaned.strip()))
    return lines


def _parse_block(lines: list[tuple[int, str]], index: int, indent: int) -> tuple[Any, int]:
    if index >= len(lines):
        return {}, index

    current_indent, current_text = lines[index]
    if current_indent < indent:
        return {}, index

    if current_text.startswith("- "):
        items: list[Any] = []
        while index < len(lines):
            line_indent, text = lines[index]
            if line_indent < indent:
                break
            if line_indent != indent or not text.startswith("- "):
                break
            item_text = text[2:].strip()
            index += 1
            if item_text:
                items.append(_parse_scalar(item_text))
            else:
                child, index = _parse_block(lines, index, indent + 2)
                items.append(child)
        return items, index

    mapping: dict[str, Any] = {}
    while index < len(lines):
        line_indent, text = lines[index]
        if line_indent < indent or line_indent != indent:
            break
        if ":" not in text:
            raise ValueError(f"Unsupported YAML line: {text}")
        key, raw_value = text.split(":", 1)
        key = key.strip()
        value = raw_value.strip()
        index += 1
        if value:
            mapping[key] = _parse_scalar(value)
        else:
            child, index = _parse_block(lines, index, indent + 2)
            mapping[key] = child
    return mapping, index


def load_yaml_file(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    try:
        import yaml  # type: ignore

        loaded = yaml.safe_load(text)
        return dict(loaded or {})
    except Exception:
        parsed, _ = _parse_block(_clean_lines(text), 0, 0)
        return dict(parsed or {})


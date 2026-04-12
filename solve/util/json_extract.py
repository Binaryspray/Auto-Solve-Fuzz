from __future__ import annotations

import json
from typing import Any


def extract_json_object(raw_text: str) -> dict[str, Any]:
    text = raw_text.strip()
    if not text:
        raise ValueError("Empty model output")

    try:
        return dict(json.loads(text))
    except Exception:
        pass

    start = None
    depth = 0
    for index, char in enumerate(text):
        if char == "{":
            if start is None:
                start = index
            depth += 1
        elif char == "}":
            if start is not None:
                depth -= 1
                if depth == 0:
                    candidate = text[start : index + 1]
                    return dict(json.loads(candidate))
    raise ValueError("Could not extract JSON object from model output")


from __future__ import annotations

import json
from pathlib import Path

from solve.models.sr import SRDocument


def write_sr(path: Path, document: SRDocument) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")

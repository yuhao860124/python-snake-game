from __future__ import annotations

import json
from pathlib import Path


class JsonHighScoreStore:
    def __init__(self, path: Path) -> None:
        self._path = path

    def load(self) -> int:
        try:
            data = json.loads(self._path.read_text(encoding="utf-8"))
            score = data.get("high_score")
            return score if isinstance(score, int) and score >= 0 else 0
        except (OSError, json.JSONDecodeError, AttributeError):
            return 0

    def save(self, score: int) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._path.write_text(
            json.dumps({"high_score": score}, ensure_ascii=False),
            encoding="utf-8",
        )

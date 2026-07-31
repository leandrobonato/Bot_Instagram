from __future__ import annotations

import json
import time as time_module
from pathlib import Path

STATE_PATH = Path("data/history.json")
BUCKETS = ("liked_posts", "commented_posts", "followed_users", "unfollowed_users")


class SessionState:
    """Mantém histórico de alvos já processados, evitando ações duplicadas entre execuções."""

    def __init__(self, path: str | Path = STATE_PATH) -> None:
        self._path = Path(path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._data: dict[str, dict[str, float]] = {bucket: {} for bucket in BUCKETS}
        self._load()

    def _load(self) -> None:
        if self._path.exists():
            self._data.update(json.loads(self._path.read_text(encoding="utf-8")))

    def _save(self) -> None:
        self._path.write_text(json.dumps(self._data, indent=2), encoding="utf-8")

    def already_done(self, bucket: str, key: str) -> bool:
        return key in self._data.setdefault(bucket, {})

    def mark(self, bucket: str, key: str) -> None:
        self._data.setdefault(bucket, {})[key] = time_module.time()
        self._save()

    def pending_unfollows(self, after_seconds: float) -> list[str]:
        """Contas seguidas pelo próprio bot há mais de `after_seconds` e ainda não desseguidas."""
        now = time_module.time()
        followed = self._data.get("followed_users", {})
        unfollowed = self._data.get("unfollowed_users", {})
        return [user for user, ts in followed.items() if user not in unfollowed and now - ts >= after_seconds]

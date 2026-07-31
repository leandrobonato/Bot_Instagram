from __future__ import annotations

import json
import random
import time as time_module
from collections import deque
from pathlib import Path

from igbot.config import LimitsConfig

STATE_PATH = Path("data/rate_state.json")
ACTIONS = ("like", "follow", "unfollow", "comment")
HOUR = 3600
DAY = 86400


class RateLimiter:
    """Aplica limites por hora/dia para cada tipo de ação, com persistência em disco.

    A persistência garante que reiniciar o bot não "reseta" os limites diários,
    evitando picos de atividade que aumentam o risco de bloqueio da conta.
    """

    def __init__(self, limits: LimitsConfig, state_path: str | Path = STATE_PATH) -> None:
        self._limits = limits
        self._state_path = Path(state_path)
        self._state_path.parent.mkdir(parents=True, exist_ok=True)
        self._history: dict[str, deque[float]] = {action: deque() for action in ACTIONS}
        self._load()

    def _load(self) -> None:
        if not self._state_path.exists():
            return
        raw = json.loads(self._state_path.read_text(encoding="utf-8"))
        now = time_module.time()
        for action, timestamps in raw.items():
            self._history[action] = deque(ts for ts in timestamps if now - ts < DAY)

    def _save(self) -> None:
        data = {action: list(stamps) for action, stamps in self._history.items()}
        self._state_path.write_text(json.dumps(data), encoding="utf-8")

    def _prune(self, action: str) -> None:
        now = time_module.time()
        stamps = self._history[action]
        while stamps and now - stamps[0] > DAY:
            stamps.popleft()

    def can_perform(self, action: str) -> bool:
        self._prune(action)
        now = time_module.time()
        stamps = self._history[action]

        per_hour = getattr(self._limits, f"{action}s_per_hour", None)
        per_day = getattr(self._limits, f"{action}s_per_day", None)

        if per_hour is not None:
            count_hour = sum(1 for ts in stamps if now - ts < HOUR)
            if count_hour >= per_hour:
                return False
        if per_day is not None and len(stamps) >= per_day:
            return False
        return True

    def record(self, action: str) -> None:
        self._history[action].append(time_module.time())
        self._save()


class HumanDelay:
    """Gera pausas aleatórias entre ações para simular um ritmo humano de uso."""

    def __init__(self, limits: LimitsConfig) -> None:
        self._limits = limits
        self._counter = 0

    def wait(self) -> None:
        self._counter += 1
        low, high = self._limits.long_break_seconds
        if self._limits.long_break_every > 0 and self._counter % self._limits.long_break_every == 0:
            time_module.sleep(random.uniform(low, high))
        else:
            time_module.sleep(random.uniform(self._limits.delay_seconds_min, self._limits.delay_seconds_max))

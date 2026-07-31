from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from igbot.config import BotConfig, ScheduleWindow

WEEKDAY_INDEX = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")


class Scheduler:
    """Decide se o bot pode agir agora, de acordo com as janelas de horário definidas pelo usuário."""

    def __init__(self, config: BotConfig) -> None:
        self._windows: list[ScheduleWindow] = config.schedule
        self._tz = ZoneInfo(config.timezone)

    def is_active_now(self, now: datetime | None = None) -> bool:
        current = (now or datetime.now(self._tz)).astimezone(self._tz)
        today = WEEKDAY_INDEX[current.weekday()]
        current_time = current.time()

        for window in self._windows:
            if today not in window.days:
                continue
            if window.start <= current_time <= window.end:
                return True
        return False

    def seconds_until_next_window(self) -> float:
        """Intervalo de reavaliação quando o bot está fora da janela ativa."""
        return 300.0

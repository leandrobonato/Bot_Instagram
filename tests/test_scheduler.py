from datetime import datetime
from zoneinfo import ZoneInfo

from igbot.config import BotConfig, ScheduleWindow
from igbot.scheduler import Scheduler


def _config_with_window(**window_kwargs) -> BotConfig:
    return BotConfig(schedule=[ScheduleWindow(**window_kwargs)])


def test_is_active_now_inside_window():
    config = _config_with_window(days=["mon"], start="08:00", end="12:00")
    scheduler = Scheduler(config)
    now = datetime(2026, 7, 13, 10, 0, tzinfo=ZoneInfo(config.timezone))  # segunda-feira
    assert scheduler.is_active_now(now) is True


def test_is_active_now_outside_window():
    config = _config_with_window(days=["mon"], start="08:00", end="12:00")
    scheduler = Scheduler(config)
    now = datetime(2026, 7, 13, 14, 0, tzinfo=ZoneInfo(config.timezone))
    assert scheduler.is_active_now(now) is False


def test_is_active_now_wrong_day():
    config = _config_with_window(days=["tue"], start="08:00", end="12:00")
    scheduler = Scheduler(config)
    now = datetime(2026, 7, 13, 10, 0, tzinfo=ZoneInfo(config.timezone))  # segunda-feira
    assert scheduler.is_active_now(now) is False

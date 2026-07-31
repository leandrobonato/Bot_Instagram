from datetime import time

import pytest

from igbot.config import BotConfig, ScheduleWindow, load_config


def test_schedule_window_parses_string_times():
    window = ScheduleWindow(start="08:00", end="12:30", days=["mon", "tue"])
    assert window.start == time(8, 0)
    assert window.end == time(12, 30)


def test_load_config_requires_credentials(tmp_path, monkeypatch):
    config_file = tmp_path / "settings.yaml"
    config_file.write_text("engine: selenium\n", encoding="utf-8")
    monkeypatch.delenv("INSTAGRAM_USERNAME", raising=False)
    monkeypatch.delenv("INSTAGRAM_PASSWORD", raising=False)

    with pytest.raises(ValueError):
        load_config(config_file, env_path=tmp_path / "nonexistent.env")


def test_load_config_reads_credentials_from_env(tmp_path, monkeypatch):
    config_file = tmp_path / "settings.yaml"
    config_file.write_text("engine: selenium\n", encoding="utf-8")
    monkeypatch.setenv("INSTAGRAM_USERNAME", "user")
    monkeypatch.setenv("INSTAGRAM_PASSWORD", "pass")

    config = load_config(config_file, env_path=tmp_path / "nonexistent.env")
    assert isinstance(config, BotConfig)
    assert config.credentials.username == "user"

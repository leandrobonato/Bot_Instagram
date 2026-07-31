from __future__ import annotations

import os
from datetime import time
from pathlib import Path
from typing import Literal

import yaml
from dotenv import load_dotenv
from pydantic import BaseModel, Field, field_validator

WEEKDAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
Weekday = Literal["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


class Credentials(BaseModel):
    username: str
    password: str


class ScheduleWindow(BaseModel):
    """Janela de horário em que o bot tem permissão para executar ações."""

    days: list[Weekday] = Field(default_factory=lambda: list(WEEKDAYS))
    start: time
    end: time

    @field_validator("start", "end", mode="before")
    @classmethod
    def _parse_time(cls, value: object) -> time:
        if isinstance(value, time):
            return value
        hour, minute = (int(part) for part in str(value).split(":"))
        return time(hour=hour, minute=minute)


class LimitsConfig(BaseModel):
    """Limites de segurança para reduzir o risco de bloqueio da conta."""

    likes_per_hour: int = 30
    likes_per_day: int = 200
    follows_per_hour: int = 15
    follows_per_day: int = 100
    unfollows_per_day: int = 100
    comments_per_hour: int = 10
    comments_per_day: int = 60
    delay_seconds_min: float = 20.0
    delay_seconds_max: float = 75.0
    long_break_every: int = 40
    long_break_seconds: tuple[float, float] = (300.0, 900.0)


class TargetsConfig(BaseModel):
    hashtags: list[str] = Field(default_factory=list)
    usernames: list[str] = Field(default_factory=list)
    posts_per_source: int = 20


class CommentsConfig(BaseModel):
    templates: list[str] = Field(default_factory=list)
    blocklist_words: list[str] = Field(default_factory=list)


class UnfollowConfig(BaseModel):
    enabled: bool = False
    after_days: int = 3


class ActionsConfig(BaseModel):
    like: bool = True
    follow: bool = True
    comment: bool = False
    unfollow: UnfollowConfig = Field(default_factory=UnfollowConfig)


class BotConfig(BaseModel):
    engine: Literal["selenium", "instabot"] = "selenium"
    headless: bool = True
    dry_run: bool = False
    timezone: str = "America/Sao_Paulo"
    schedule: list[ScheduleWindow] = Field(
        default_factory=lambda: [ScheduleWindow(start=time(8, 0), end=time(22, 0))]
    )
    limits: LimitsConfig = Field(default_factory=LimitsConfig)
    targets: TargetsConfig = Field(default_factory=TargetsConfig)
    actions: ActionsConfig = Field(default_factory=ActionsConfig)
    comments: CommentsConfig = Field(default_factory=CommentsConfig)
    credentials: Credentials | None = None


def load_config(config_path: str | Path, env_path: str | Path | None = None) -> BotConfig:
    """Carrega o YAML de configuração e injeta as credenciais vindas do .env."""

    load_dotenv(env_path or Path(".env"))

    config_path = Path(config_path)
    if not config_path.exists():
        raise FileNotFoundError(f"Arquivo de configuração não encontrado: {config_path}")

    with config_path.open("r", encoding="utf-8") as fh:
        raw = yaml.safe_load(fh) or {}

    username = os.getenv("INSTAGRAM_USERNAME")
    password = os.getenv("INSTAGRAM_PASSWORD")
    if username and password:
        raw["credentials"] = {"username": username, "password": password}

    config = BotConfig.model_validate(raw)

    if config.credentials is None:
        raise ValueError(
            "Credenciais não encontradas. Defina INSTAGRAM_USERNAME e INSTAGRAM_PASSWORD "
            "no arquivo .env (veja .env.example)."
        )

    return config

from __future__ import annotations

import logging

from igbot.config import Credentials
from igbot.engines.base import InstagramEngine, Post

try:
    from instabot import Bot as _InstabotClient
except ImportError:  # pragma: no cover - depende de instalação opcional
    _InstabotClient = None


class InstabotEngine(InstagramEngine):
    """Motor alternativo baseado na biblioteca `instabot` (API privada do Instagram).

    A `instabot` está sem manutenção ativa e pode quebrar quando o Instagram altera
    sua API privada. Use como alternativa mais leve (sem navegador); prefira o motor
    `selenium` quando precisar de maior estabilidade — veja docs/CONFIGURACAO.md.
    """

    def __init__(self, credentials: Credentials, logger: logging.Logger | None = None) -> None:
        if _InstabotClient is None:
            raise ImportError(
                "A biblioteca 'instabot' não está instalada ou é incompatível com esta versão "
                "do Python. Instale com 'pip install instabot' ou use engine: selenium."
            )
        self._credentials = credentials
        self._logger = logger or logging.getLogger("igbot")
        self._bot = _InstabotClient()

    def login(self) -> None:
        self._bot.login(username=self._credentials.username, password=self._credentials.password)

    def logout(self) -> None:
        self._bot.logout()

    def posts_by_hashtag(self, hashtag: str, amount: int) -> list[Post]:
        media_ids = self._bot.get_hashtag_medias(hashtag.lstrip("#"), amount=amount)
        return [Post(id=str(media_id), url=f"https://www.instagram.com/p/{media_id}/") for media_id in media_ids]

    def like_post(self, post: Post) -> bool:
        return bool(self._bot.like(post.id))

    def comment_post(self, post: Post, text: str) -> bool:
        return bool(self._bot.comment(post.id, text))

    def follow_user(self, username: str) -> bool:
        user_id = self._bot.get_user_id_from_username(username)
        return bool(self._bot.follow(user_id))

    def unfollow_user(self, username: str) -> bool:
        user_id = self._bot.get_user_id_from_username(username)
        return bool(self._bot.unfollow(user_id))

    def close(self) -> None:
        self._bot.logout()

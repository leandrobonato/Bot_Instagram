from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class Post:
    id: str
    url: str
    owner: str = ""


class InstagramEngine(ABC):
    """Interface comum implementada pelos motores de automação (Selenium, instabot).

    Isolar as ações de negócio (igbot.actions) atrás desta interface permite trocar
    o motor de automação via configuração, sem alterar as regras de curtir/seguir/comentar.
    """

    @abstractmethod
    def login(self) -> None: ...

    @abstractmethod
    def logout(self) -> None: ...

    @abstractmethod
    def like_post(self, post: Post) -> bool: ...

    @abstractmethod
    def comment_post(self, post: Post, text: str) -> bool: ...

    @abstractmethod
    def follow_user(self, username: str) -> bool: ...

    @abstractmethod
    def unfollow_user(self, username: str) -> bool: ...

    @abstractmethod
    def posts_by_hashtag(self, hashtag: str, amount: int) -> list[Post]: ...

    @abstractmethod
    def close(self) -> None: ...

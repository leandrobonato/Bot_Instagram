from __future__ import annotations

from igbot.config import BotConfig
from igbot.engines.base import InstagramEngine
from igbot.logger import ActionLogger
from igbot.safety import HumanDelay, RateLimiter
from igbot.session_state import SessionState


def run_like_campaign(
    engine: InstagramEngine,
    config: BotConfig,
    rate_limiter: RateLimiter,
    delay: HumanDelay,
    action_logger: ActionLogger,
    state: SessionState,
) -> int:
    """Curte posts recentes das hashtags configuradas, respeitando limites e histórico."""

    performed = 0
    for hashtag in config.targets.hashtags:
        if not rate_limiter.can_perform("like"):
            break

        posts = engine.posts_by_hashtag(hashtag, config.targets.posts_per_source)
        for post in posts:
            if not rate_limiter.can_perform("like"):
                break
            if state.already_done("liked_posts", post.id):
                continue

            ok = True if config.dry_run else engine.like_post(post)

            action_logger.record("like", post.url, "ok" if ok else "falhou")
            if ok:
                state.mark("liked_posts", post.id)
                rate_limiter.record("like")
                performed += 1
                delay.wait()
    return performed

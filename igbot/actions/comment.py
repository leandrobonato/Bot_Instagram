from __future__ import annotations

import random

from igbot.config import BotConfig
from igbot.engines.base import InstagramEngine
from igbot.logger import ActionLogger
from igbot.safety import HumanDelay, RateLimiter
from igbot.session_state import SessionState


def _pick_comment(config: BotConfig) -> str | None:
    blocklist = [word.lower() for word in config.comments.blocklist_words]
    allowed = [
        template
        for template in config.comments.templates
        if not any(word in template.lower() for word in blocklist)
    ]
    if not allowed:
        return None
    return random.choice(allowed)


def run_comment_campaign(
    engine: InstagramEngine,
    config: BotConfig,
    rate_limiter: RateLimiter,
    delay: HumanDelay,
    action_logger: ActionLogger,
    state: SessionState,
) -> int:
    """Comenta posts recentes das hashtags configuradas usando os templates definidos."""

    performed = 0
    for hashtag in config.targets.hashtags:
        if not rate_limiter.can_perform("comment"):
            break

        posts = engine.posts_by_hashtag(hashtag, config.targets.posts_per_source)
        for post in posts:
            if not rate_limiter.can_perform("comment"):
                break
            if state.already_done("commented_posts", post.id):
                continue

            text = _pick_comment(config)
            if text is None:
                return performed

            ok = True if config.dry_run else engine.comment_post(post, text)

            action_logger.record("comment", post.url, "ok" if ok else "falhou", detail=text)
            if ok:
                state.mark("commented_posts", post.id)
                rate_limiter.record("comment")
                performed += 1
                delay.wait()
    return performed

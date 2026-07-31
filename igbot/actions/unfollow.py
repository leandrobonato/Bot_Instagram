from __future__ import annotations

from igbot.config import BotConfig
from igbot.engines.base import InstagramEngine
from igbot.logger import ActionLogger
from igbot.safety import HumanDelay, RateLimiter
from igbot.session_state import SessionState

DAY_SECONDS = 86400


def run_unfollow_campaign(
    engine: InstagramEngine,
    config: BotConfig,
    rate_limiter: RateLimiter,
    delay: HumanDelay,
    action_logger: ActionLogger,
    state: SessionState,
) -> int:
    """Deixa de seguir, após N dias, apenas contas que o próprio bot seguiu."""

    if not config.actions.unfollow.enabled:
        return 0

    performed = 0
    after_seconds = config.actions.unfollow.after_days * DAY_SECONDS
    for username in state.pending_unfollows(after_seconds):
        if not rate_limiter.can_perform("unfollow"):
            break

        ok = True if config.dry_run else engine.unfollow_user(username)

        action_logger.record("unfollow", username, "ok" if ok else "falhou")
        if ok:
            state.mark("unfollowed_users", username)
            rate_limiter.record("unfollow")
            performed += 1
            delay.wait()
    return performed

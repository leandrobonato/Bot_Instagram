from __future__ import annotations

from igbot.config import BotConfig
from igbot.engines.base import InstagramEngine
from igbot.logger import ActionLogger
from igbot.safety import HumanDelay, RateLimiter
from igbot.session_state import SessionState


def run_follow_campaign(
    engine: InstagramEngine,
    config: BotConfig,
    rate_limiter: RateLimiter,
    delay: HumanDelay,
    action_logger: ActionLogger,
    state: SessionState,
) -> int:
    """Segue os perfis definidos em targets.usernames, respeitando limites e histórico."""

    performed = 0
    for username in config.targets.usernames:
        if not rate_limiter.can_perform("follow"):
            break
        if state.already_done("followed_users", username):
            continue

        ok = True if config.dry_run else engine.follow_user(username)

        action_logger.record("follow", username, "ok" if ok else "falhou")
        if ok:
            state.mark("followed_users", username)
            rate_limiter.record("follow")
            performed += 1
            delay.wait()
    return performed

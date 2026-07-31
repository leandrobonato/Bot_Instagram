from igbot.config import LimitsConfig
from igbot.safety import RateLimiter


def test_rate_limiter_blocks_after_hourly_limit(tmp_path):
    limits = LimitsConfig(likes_per_hour=2, likes_per_day=100)
    limiter = RateLimiter(limits, state_path=tmp_path / "state.json")

    assert limiter.can_perform("like") is True
    limiter.record("like")
    assert limiter.can_perform("like") is True
    limiter.record("like")
    assert limiter.can_perform("like") is False


def test_rate_limiter_blocks_after_daily_limit(tmp_path):
    limits = LimitsConfig(likes_per_hour=100, likes_per_day=1)
    limiter = RateLimiter(limits, state_path=tmp_path / "state.json")

    assert limiter.can_perform("like") is True
    limiter.record("like")
    assert limiter.can_perform("like") is False


def test_rate_limiter_persists_across_instances(tmp_path):
    limits = LimitsConfig(likes_per_hour=1, likes_per_day=100)
    state_path = tmp_path / "state.json"

    first = RateLimiter(limits, state_path=state_path)
    first.record("like")

    second = RateLimiter(limits, state_path=state_path)
    assert second.can_perform("like") is False

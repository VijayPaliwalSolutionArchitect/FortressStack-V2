"""backend/tests/test_rate_limiter.py — Token-bucket rate limiter unit tests."""

from app.gateway.rate_limiter import RateLimiter


def test_rate_limiter_allows_under_threshold():
    limiter = RateLimiter()
    for _ in range(5):
        allowed, current = limiter.check_rate_limit("test-key", max_rpm=10)
        assert allowed is True
    assert current == 5


def test_rate_limiter_blocks_on_threshold():
    limiter = RateLimiter()
    for _ in range(3):
        limiter.check_rate_limit("test-key-2", max_rpm=3)

    # 4th request must be blocked
    allowed, current = limiter.check_rate_limit("test-key-2", max_rpm=3)
    assert allowed is False
    assert current == 3


def test_rate_limiter_keys_are_isolated():
    limiter = RateLimiter()
    for _ in range(2):
        limiter.check_rate_limit("key-a", max_rpm=2)

    # key-b must still be allowed
    allowed, current = limiter.check_rate_limit("key-b", max_rpm=2)
    assert allowed is True
    assert current == 1


def test_rate_limiter_reset():
    limiter = RateLimiter()
    limiter.check_rate_limit("key-c", max_rpm=1)
    limiter.reset()
    allowed, current = limiter.check_rate_limit("key-c", max_rpm=1)
    assert allowed is True

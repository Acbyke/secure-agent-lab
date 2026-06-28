from app.tools import REDEEMED_CODES, redeem_discount_code


def setup_function():
    # Reset in-memory store before each test to ensure test isolation
    REDEEMED_CODES.clear()


def test_successful_redemption():
    result = redeem_discount_code("WELCOME50", "user-123")
    assert "successfully redeemed" in result
    assert "WELCOME50" in REDEEMED_CODES


def test_duplicate_redemption_fails():
    result1 = redeem_discount_code("WELCOME50", "user-123")
    assert "successfully redeemed" in result1

    result2 = redeem_discount_code("WELCOME50", "user-123")
    assert "Error" in result2
    assert "already been redeemed" in result2


def test_unregistered_user_fails():
    result = redeem_discount_code("WELCOME50", "unknown-user")
    assert "Error" in result
    assert "is not registered" in result
    assert "WELCOME50" not in REDEEMED_CODES


def test_invalid_code_fails():
    result = redeem_discount_code("INVALID100", "user-123")
    assert "Error" in result
    assert "is invalid" in result

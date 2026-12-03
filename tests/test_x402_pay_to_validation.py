from services.x402.payment import build_x402_challenge
from services.x402.payment_config import get_pay_to, get_payment_status, is_valid_evm_address

VALID = "0x2222222222222222222222222222222222222222"


def _clear_pay_to(monkeypatch):
    monkeypatch.delenv("X402_PAY_TO", raising=False)
    monkeypatch.delenv("X402_REVENUE_ADDRESS", raising=False)
    monkeypatch.delenv("SENTINEL_TREASURY_WALLET", raising=False)


def test_pay_to_precedence_and_shape(monkeypatch):
    _clear_pay_to(monkeypatch)
    monkeypatch.setenv("SENTINEL_TREASURY_WALLET", VALID)
    monkeypatch.setenv("X402_REVENUE_ADDRESS", "0x3333333333333333333333333333333333333333")
    monkeypatch.setenv("X402_PAY_TO", "0x4444444444444444444444444444444444444444")
    assert get_pay_to() == "0x4444444444444444444444444444444444444444"

    monkeypatch.delenv("X402_PAY_TO")
    assert get_pay_to() == "0x3333333333333333333333333333333333333333"

    challenge = build_x402_challenge("basic")
    assert challenge["pay_to"] == "0x3333333333333333333333333333333333333333"
    assert challenge["accepts"][0]["payTo"] == challenge["pay_to"]


def test_invalid_address_blocks_real_payments_and_explains_why(monkeypatch):
    _clear_pay_to(monkeypatch)
    monkeypatch.setenv("PAYMENT_MODE", "real")
    monkeypatch.setenv("X402_ENABLED", "true")
    monkeypatch.setenv("X402_PAY_TO", "0xabc")
    monkeypatch.setenv("CDP_PROJECT_ID", "project")
    monkeypatch.setenv("CDP_API_KEY_NAME", "name")
    monkeypatch.setenv("CDP_API_KEY_PRIVATE_KEY", "private")

    status = get_payment_status()
    assert is_valid_evm_address("0xabc") is False
    assert status["wallet_address_configured"] is True
    assert status["pay_to_valid"] is False
    assert status["pay_to_source"] == "X402_PAY_TO"
    assert status["real_payments_enabled"] is False
    assert status["config_errors"]
    assert any("not a valid EVM address" in item for item in status["config_errors"])


def test_missing_address_is_a_config_error_only_when_payments_are_on(monkeypatch):
    _clear_pay_to(monkeypatch)
    monkeypatch.setenv("PAYMENT_MODE", "demo")
    monkeypatch.setenv("X402_ENABLED", "false")
    demo = get_payment_status()
    assert demo["config_errors"] == []
    assert demo["pay_to_valid"] is False

    monkeypatch.setenv("X402_ENABLED", "true")
    enabled = get_payment_status()
    assert enabled["pay_to_valid"] is False
    assert any("X402_PAY_TO" in item for item in enabled["config_errors"])


def test_bad_price_is_reported_and_does_not_count_as_valid(monkeypatch):
    _clear_pay_to(monkeypatch)
    monkeypatch.setenv("X402_ENABLED", "true")
    monkeypatch.setenv("X402_PAY_TO", VALID)
    monkeypatch.setenv("PRICE_BASIC", "nope")
    monkeypatch.setenv("PRICE_EXECUTIVE", "0.05")
    monkeypatch.setenv("PRICE_PREMIUM", "0.10")
    monkeypatch.setenv("PRICE_PRIORITY", "0.15")
    monkeypatch.setenv("X402_DEFAULT_PRICE_USDC", "0.05")

    status = get_payment_status()
    assert status["pricing_valid"] is False
    assert status["pricing_tiers"]["basic"] == 0.02
    assert any("PRICE_BASIC" in item for item in status["pricing_errors"])
    assert any("PRICE_BASIC" in item for item in status["config_errors"])


def test_onchain_verify_requires_rpc_url(monkeypatch):
    _clear_pay_to(monkeypatch)
    monkeypatch.setenv("PAYMENT_MODE", "real")
    monkeypatch.setenv("X402_ENABLED", "true")
    monkeypatch.setenv("X402_PAY_TO", VALID)
    monkeypatch.setenv("X402_ONCHAIN_VERIFY", "true")
    monkeypatch.setenv("BASE_RPC_URL", "  ")

    status = get_payment_status()
    assert any("BASE_RPC_URL" in item for item in status["config_errors"])

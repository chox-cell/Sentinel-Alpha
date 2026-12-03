from services.x402.payment_config import get_payment_status


def test_x402_payment_status_defaults(monkeypatch):
    monkeypatch.delenv("PAYMENT_MODE", raising=False)
    monkeypatch.delenv("CDP_PROJECT_ID", raising=False)
    monkeypatch.delenv("CDP_API_KEY_NAME", raising=False)
    monkeypatch.delenv("CDP_API_KEY_PRIVATE_KEY", raising=False)
    monkeypatch.delenv("CDP_API_KEY_ID", raising=False)
    monkeypatch.delenv("CDP_API_KEY_SECRET", raising=False)
    monkeypatch.delenv("SENTINEL_TREASURY_WALLET", raising=False)
    monkeypatch.delenv("X402_REVENUE_ADDRESS", raising=False)
    monkeypatch.delenv("X402_PAY_TO", raising=False)
    monkeypatch.delenv("X402_ENABLED", raising=False)
    monkeypatch.delenv("X402_ONCHAIN_VERIFY", raising=False)
    monkeypatch.delenv("X402_NETWORK", raising=False)

    status = get_payment_status()
    assert status == {
        "payment_mode": "demo",
        "payment_method": "x402",
        "x402_enabled": False,
        "cdp_project_configured": False,
        "cdp_api_key_configured": False,
        "wallet_address_configured": False,
        "pay_to": "",
        "pay_to_source": "",
        "pay_to_valid": False,
        "network": "base",
        "pricing_tiers": {
            "basic": 0.02,
            "executive": 0.05,
            "premium": 0.10,
            "priority": 0.15,
            "default": 0.05,
        },
        "pricing_errors": [],
        "pricing_valid": True,
        "config_errors": [],
        "real_payments_enabled": False,
    }


def test_x402_payment_status_real_mode_requires_all_env(monkeypatch):
    monkeypatch.setenv("PAYMENT_MODE", "real")
    monkeypatch.setenv("CDP_PROJECT_ID", "project")
    monkeypatch.setenv("CDP_API_KEY_NAME", "name")
    monkeypatch.setenv("CDP_API_KEY_PRIVATE_KEY", "private")
    monkeypatch.setenv("SENTINEL_TREASURY_WALLET", "0x1111111111111111111111111111111111111111")
    monkeypatch.delenv("X402_PAY_TO", raising=False)
    monkeypatch.delenv("X402_REVENUE_ADDRESS", raising=False)
    monkeypatch.setenv("X402_NETWORK", "base")

    status = get_payment_status()
    assert status["payment_mode"] == "real"
    assert status["cdp_project_configured"] is True
    assert status["cdp_api_key_configured"] is True
    assert status["wallet_address_configured"] is True
    assert status["pay_to_valid"] is True
    assert status["pay_to_source"] == "SENTINEL_TREASURY_WALLET"
    assert status["pricing_valid"] is True
    assert status["config_errors"] == []
    assert status["real_payments_enabled"] is True

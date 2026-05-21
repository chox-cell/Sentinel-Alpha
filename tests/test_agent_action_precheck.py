"""Agent Action Precheck x402 resource — v1 unchanged, v2 discovery, output shape, claim boundaries."""

import base64
import json
from pathlib import Path

from fastapi.testclient import TestClient

from apps.api.main import app
from services.agent_action.precheck import evaluate_agent_action_precheck
from services.x402.payment import BASE_MAINNET_USDC_CONTRACT

DOC = Path("docs/17_growth/AGENT_ACTION_PRECHECK_RESOURCE.md")


def _real_unpaid(monkeypatch, wallet: str = "0x_agent_precheck_probe") -> None:
    monkeypatch.setenv("PAYMENT_MODE", "real")
    monkeypatch.setenv("X402_ENABLED", "true")
    monkeypatch.setenv("X402_NETWORK", "base")
    monkeypatch.setenv("SENTINEL_TREASURY_WALLET", wallet)
    monkeypatch.delenv("X402_REVENUE_ADDRESS", raising=False)
    monkeypatch.setenv("PRICE_BASIC", "0.02")
    monkeypatch.setenv("RATE_LIMIT_ENABLED", "false")


def _decode_payment_required(header: str) -> dict:
    return json.loads(base64.b64decode(header.encode("ascii")).decode("utf-8"))


def _precheck_payload(**overrides):
    base = {
        "action_type": "tool_call",
        "target": "https://api.example.com/tools/search",
        "chain": "base",
    }
    base.update(overrides)
    return base


def test_v1_risk_score_still_body_first_without_payment_required_header(monkeypatch):
    _real_unpaid(monkeypatch)
    r = TestClient(app).post("/contracts/risk-score", content=b"")
    assert r.status_code == 402
    assert r.headers.get("payment-required") is None
    body = r.json()
    assert body["x402Version"] == 1
    assert set(body.keys()) == {"x402Version", "error", "accepts"}


def test_agent_precheck_v2_unpaid_has_payment_required_and_bazaar(monkeypatch):
    _real_unpaid(monkeypatch)
    r = TestClient(app).post("/agent-actions/precheck", content=b"")
    assert r.status_code == 402

    header_raw = r.headers.get("PAYMENT-REQUIRED") or r.headers.get("payment-required")
    assert header_raw is not None
    decoded = _decode_payment_required(header_raw)
    body = r.json()

    for payload in (decoded, body):
        assert payload["x402Version"] == 2
        assert payload["error"] == "X-PAYMENT header is required"
        assert payload["resource"]["url"].endswith("/agent-actions/precheck")
        assert payload["resource"]["method"] == "POST"
        bazaar = payload["extensions"]["bazaar"]
        assert bazaar["info"]["toolName"] == "beezshield_agent_action_precheck"
        assert bazaar["info"]["input"]["method"] == "POST"
        assert bazaar["schema"]["input"]["required"] == ["action_type", "target", "chain"]
        a0 = payload["accepts"][0]
        assert a0["amount"] == "20000"
        assert a0["network"] == "base"
        assert a0["asset"] == BASE_MAINNET_USDC_CONTRACT


def test_agent_precheck_demo_paid_output_shape(monkeypatch):
    monkeypatch.setenv("RATE_LIMIT_ENABLED", "false")
    r = TestClient(app).post(
        "/agent-actions/precheck",
        json=_precheck_payload(),
        headers={"PAYMENT-SIGNATURE": "demo"},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["decision"] in {"allow", "review", "block"}
    assert isinstance(body["risk_score"], int)
    assert 0 <= body["risk_score"] <= 100
    reason = body["sentinel_reason"]
    assert reason["policy_version"] == "sentinel-policy-v0"
    assert isinstance(reason["reason_codes"], list)
    assert isinstance(reason["checked"], list)
    assert isinstance(reason["not_checked"], list)
    assert isinstance(reason["requires_human_approval"], bool)
    assert "billing" in body


def test_evaluate_precheck_service_shape():
    result = evaluate_agent_action_precheck(
        agent_id=None,
        action_type="payment",
        target="treasury:demo-001",
        chain="base",
        amount_usdc=5.0,
        metadata={},
    )
    assert result["decision"] in {"allow", "review", "block"}
    assert 0 <= result["risk_score"] <= 100
    sr = result["sentinel_reason"]
    assert sr["policy_version"] == "sentinel-policy-v0"
    assert "execution_quality" in sr["not_checked"]


def test_resource_doc_exists_and_claim_boundaries():
    assert DOC.is_file()
    low = DOC.read_text(encoding="utf-8").lower()
    assert "/agent-actions/precheck" in low
    assert "0.02" in low
    assert "/contracts/risk-score" in low
    for marker in (
        "not a security guarantee",
        "not execution-quality",
        "not official agentkit",
        "coinbase",
        "base partnership",
    ):
        assert marker in low, f"missing claim boundary: {marker!r}"

from fastapi.testclient import TestClient

from apps.api.main import app
from scripts.verify_x402_402 import evaluate_402
from services.x402.discovery import build_discovery_resources, build_well_known_x402


def test_well_known_and_bazaar_catalog(monkeypatch):
    monkeypatch.setenv("X402_PAY_TO", "0x2222222222222222222222222222222222222222")
    monkeypatch.setenv("X402_FACILITATOR_URL", "https://facilitator.example/x402")
    monkeypatch.setenv("PRICE_BASIC", "0.02")
    doc = build_well_known_x402("https://api.example")
    assert doc["version"] == 1
    assert doc["networks"] == ["eip155:8453"]
    assert doc["facilitators"] == ["https://facilitator.example/x402"]
    assert doc["payTo"].lower() == "0x2222222222222222222222222222222222222222"
    assert "https://api.example/contracts/risk-score" in doc["resources"]

    catalog = build_discovery_resources("https://api.example")
    item = catalog["resources"][0]
    assert item["method"] == "POST"
    assert item["accepts"][0]["network"] == "eip155:8453"
    assert item["accepts"][0]["amount"] == "20000"
    assert item["accepts"][0]["payTo"].lower().endswith("2222")
    assert item["metadata"]["status"] == "pre-revenue"


def test_api_serves_discovery_outside_openapi():
    client = TestClient(app)
    known = client.get("/.well-known/x402")
    assert known.status_code == 200
    assert known.json()["version"] == 1
    catalog = client.get("/discovery/resources")
    assert catalog.status_code == 200
    assert catalog.json()["resources"][0]["resource"].endswith("/contracts/risk-score")
    paths = client.get("/openapi.json").json().get("paths") or {}
    assert "/.well-known/x402" not in paths
    assert "/discovery/resources" not in paths
    assert "/health" not in paths


def test_402_checker_accepts_basic_lane_challenge():
    body = {
        "x402Version": 1,
        "error": "X-PAYMENT header is required",
        "accepts": [
            {
                "scheme": "exact",
                "network": "base",
                "maxAmountRequired": "20000",
                "payTo": "0x2222222222222222222222222222222222222222",
            }
        ],
    }
    assert evaluate_402(
        402,
        body,
        expected_pay_to="0x2222222222222222222222222222222222222222",
        expected_atomic="20000",
    ) == []
    errors = evaluate_402(200, body, expected_pay_to="", expected_atomic="20000")
    assert any("402" in item for item in errors)

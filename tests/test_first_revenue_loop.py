"""First-revenue loop: check.html lead funnel + API schema + compatibility guards."""

import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from apps.api.main import app
from services.x402 import bazaar_v2

CHECK = Path("apps/website/check.html")
INDEX = Path("apps/website/index.html")
SITEMAP = Path("apps/website/sitemap.xml")

PRESET_LABELS = (
    "Agent buys API credits",
    "Agent pays vendor invoice",
    "Prompt injection attempt",
)

ACTION_TYPES = frozenset(
    {
        "payment",
        "contract_call",
        "api_call",
        "tool_call",
        "data_purchase",
        "workflow_execution",
        "asset_transfer",
    }
)


def test_check_html_lead_funnel_elements():
    html = CHECK.read_text(encoding="utf-8")
    for label in PRESET_LABELS:
        assert label in html
    assert 'id="lead_email"' in html
    assert 'id="lead_company"' in html
    assert 'id="lead_agent"' in html
    assert "Copy Preview JSON" in html
    assert "Copy Checkout Packet JSON" in html
    assert "Send this preview to BeezShield for $50 Trust Receipt" in html
    assert 'id="chain_or_runtime"' in html
    assert "preview_only" in html
    assert "generated_at" in html
    assert "reason_codes" in html
    assert "risk_packs" in html
    assert "commerce_signals" in html


def test_check_html_claim_boundaries_complete():
    low = CHECK.read_text(encoding="utf-8").lower()
    for marker in (
        "preview only",
        "no wallet execution",
        "no transaction signing",
        "not a security guarantee",
        "not execution-quality proof",
        "not legal/regulatory approval",
        "not official partnership",
    ):
        assert marker in low, f"missing boundary: {marker!r}"


def test_sitemap_includes_check_html():
    root = ET.fromstring(SITEMAP.read_text(encoding="utf-8"))
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = {el.text for el in root.findall("sm:url/sm:loc", ns)}
    assert "https://beezshield.com/check.html" in locs


def test_homepage_buyer_value_copy():
    html = INDEX.read_text(encoding="utf-8")
    assert "spends, calls a tool, or touches an asset" in html
    assert "allow/review/block decision support" in html
    assert "Agentic commerce checkout" in html
    assert "API/tool call governance" in html
    assert "Data/API credit purchases" in html
    assert "Workflow execution" in html
    assert "Onchain contract/asset action" in html


def test_bazaar_precheck_schema_action_types():
    schema = bazaar_v2._bazaar_extensions_agent_precheck()["bazaar"]["schema"]["input"]
    enum = set(schema["properties"]["action_type"]["enum"])
    assert enum == ACTION_TYPES


def test_openapi_split_unchanged():
    client = TestClient(app)
    v1_paths = client.get("/openapi.json").json().get("paths") or {}
    assert list(v1_paths.keys()) == ["/contracts/risk-score"]
    bazaar_paths = client.get("/openapi.bazaar.json").json().get("paths") or {}
    assert set(bazaar_paths.keys()) == {
        "/contracts/risk-score-v2",
        "/agent-actions/precheck",
    }


@pytest.mark.parametrize("action_type", sorted(ACTION_TYPES))
def test_precheck_api_accepts_all_action_types(action_type, monkeypatch):
    monkeypatch.setenv("RATE_LIMIT_ENABLED", "false")
    target = "https://api.example.com/v1/run"
    if action_type == "contract_call":
        target = "0x1111111111111111111111111111111111111111"
    r = TestClient(app).post(
        "/agent-actions/precheck",
        json={
            "action_type": action_type,
            "target": target,
            "chain_or_runtime": "web",
            "value_or_amount": "$25",
        },
        headers={"PAYMENT-SIGNATURE": "demo"},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["decision"] in {"allow", "review", "block"}
    assert body["recommended_next_step"] == "Request $50 Trust Receipt Pilot"

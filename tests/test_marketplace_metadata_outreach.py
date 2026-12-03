"""Marketplace metadata, outreach copy safety, and OpenAPI surface guards."""

import json
from pathlib import Path

from fastapi.testclient import TestClient

from apps.api.main import app
from services.x402.bazaar_v2 import bazaar_brand_metadata

INDEX = Path("apps/website/index.html")
MANIFEST = Path("apps/website/site.webmanifest")
LOGO_SVG = Path("apps/website/brand/beezshield-logo.svg")
GROWTH_DIR = Path("docs/internal/17_growth")
OUTREACH_COPY = GROWTH_DIR / "COMMUNITY_OUTREACH_COPY_BLOCKS.md"
AGENTIC_PACK = GROWTH_DIR / "AGENTIC_MARKET_SUBMISSION_PACK.md"
MARKETPLACE_STATUS = GROWTH_DIR / "MARKETPLACE_DIRECTORY_STATUS.md"

_UNSAFE_OUTREACH_PHRASES = (
    "official partner",
    "endorsed by",
    "guaranteed security",
)

_HOMEPAGE_PARTNERSHIP_FORBIDDEN = (
    "official x402scan partner",
    "official agentic.market partner",
    "endorsed by coinbase",
    "endorsed by x402",
    "guaranteed protection",
    "certified protection",
)


def test_site_webmanifest_exists_and_names_beezshield():
    assert MANIFEST.exists()
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert data["name"] == "BeezShield"
    assert data["short_name"] == "BeezShield"
    assert data["display"] == "standalone"
    assert data.get("theme_color")
    assert data.get("background_color")
    for icon in data["icons"]:
        assert "beezshield-logo.svg" in icon["src"] or icon["src"] == "favicon.svg"


def test_brand_logo_svg_exists_no_png_invented():
    assert LOGO_SVG.exists()
    assert not Path("apps/website/brand/beezshield-logo.png").exists()


def test_index_has_og_and_twitter_logo_metadata():
    html = INDEX.read_text(encoding="utf-8")
    assert 'property="og:title"' in html or 'property="og:title" ' in html
    assert 'property="og:description"' in html
    assert "beezshield.com/brand/beezshield-logo.svg" in html
    assert 'name="twitter:card"' in html
    assert 'name="twitter:image"' in html
    assert 'rel="icon"' in html
    assert 'rel="manifest"' in html
    assert "site.webmanifest" in html


def test_homepage_no_partnership_or_endorsement_claims():
    low = INDEX.read_text(encoding="utf-8").lower()
    for phrase in _HOMEPAGE_PARTNERSHIP_FORBIDDEN:
        assert phrase not in low


def test_growth_docs_use_validator_passed_not_listed_not_false_listed():
    for path in (AGENTIC_PACK, MARKETPLACE_STATUS, GROWTH_DIR / "OUTREACH_TRACKER.md"):
        text = path.read_text(encoding="utf-8")
        assert "validator_passed_not_listed" in text
    agentic = AGENTIC_PACK.read_text(encoding="utf-8")
    assert "listing_url" in agentic
    assert "**null**" in agentic or "null until" in agentic.lower()
    assert "**Current**" in agentic and "validator_passed_not_listed" in agentic
    assert "listed_verified` | Public listing URL captured" in agentic


def test_outreach_copy_blocks_exist_without_unsafe_claims():
    assert OUTREACH_COPY.exists()
    text = OUTREACH_COPY.read_text(encoding="utf-8").lower()
    for phrase in _UNSAFE_OUTREACH_PHRASES:
        assert phrase not in text
    for n in range(1, 6):
        assert f"## {n})" in text or f"## {n} " in text


def test_bazaar_brand_metadata_shape():
    meta = bazaar_brand_metadata()
    assert meta["provider"] == "BeezShield"
    assert meta["homepage"] == "https://beezshield.com"
    assert meta["logo"].endswith("/brand/beezshield-logo.svg")
    assert "github.com/chox-cell/Sentinel-Alpha/issues" in meta["support"]


def test_v2_and_precheck_bazaar_info_include_brand_fields(monkeypatch):
    monkeypatch.setenv("PAYMENT_MODE", "real")
    monkeypatch.setenv("X402_ENABLED", "true")
    monkeypatch.setenv("X402_NETWORK", "base")
    monkeypatch.setenv("SENTINEL_TREASURY_WALLET", "0x_brand_probe")
    monkeypatch.delenv("X402_REVENUE_ADDRESS", raising=False)
    monkeypatch.setenv("PRICE_BASIC", "0.02")
    monkeypatch.setenv("RATE_LIMIT_ENABLED", "false")

    client = TestClient(app)
    for path, tool in (
        ("/contracts/risk-score-v2", "beezshield_risk_score"),
        ("/agent-actions/precheck", "beezshield_agent_action_precheck"),
    ):
        r = client.post(path, content=b"")
        assert r.status_code == 402
        info = r.json()["extensions"]["bazaar"]["info"]
        assert info["toolName"] == tool
        assert info["provider"] == "BeezShield"
        assert info["logo"].endswith("/brand/beezshield-logo.svg")
        assert "title" in info and "description" in info and "input" in info and "output" in info


def test_openapi_v1_only_risk_score_post():
    paths = TestClient(app).get("/openapi.json").json().get("paths") or {}
    assert list(paths.keys()) == ["/contracts/risk-score"]
    assert list(paths["/contracts/risk-score"].keys()) == ["post"]


def test_openapi_bazaar_includes_v2_and_precheck():
    spec = TestClient(app).get("/openapi.bazaar.json").json()
    paths = set(spec.get("paths", {}).keys())
    assert "/contracts/risk-score-v2" in paths
    assert "/agent-actions/precheck" in paths
    assert "/contracts/risk-score" not in paths

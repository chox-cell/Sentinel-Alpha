"""Agent Action Risk Preview page — check.html instant value layer."""

from pathlib import Path

CHECK = Path("apps/website/check.html")
INDEX = Path("apps/website/index.html")
DOCS = Path("apps/website/docs.html")


def test_check_html_exists():
    assert CHECK.is_file()


def test_check_html_headline():
    html = CHECK.read_text(encoding="utf-8")
    assert "Check one agent action before it spends or executes" in html


def test_check_html_form_fields():
    html = CHECK.read_text(encoding="utf-8").lower()
    for field in ("action_type", "target", "chain", "amount_usdc", "context"):
        assert f'id="{field}"' in html or f"name=\"{field}\"" in html
    for action in ("tool_call", "payment", "contract_call", "model_call", "data_purchase"):
        assert action in html


def test_check_html_decision_values():
    html = CHECK.read_text(encoding="utf-8").lower()
    assert "allow" in html
    assert "review" in html
    assert "block" in html


def test_check_html_output_fields():
    html = CHECK.read_text(encoding="utf-8")
    for token in (
        "why_it_matters",
        "checked",
        "not_checked",
        "recommended_next_step",
        "risk_score",
    ):
        assert token in html


def test_check_html_claim_boundaries():
    low = CHECK.read_text(encoding="utf-8").lower()
    assert "not a security guarantee" in low
    assert "not execution-quality proof" in low
    assert "preview only" in low
    assert "no wallet execution" in low
    assert "no transaction signing" in low


def test_check_html_pilot_cta():
    html = CHECK.read_text(encoding="utf-8")
    assert "Request $50 Trust Receipt Pilot" in html
    assert "pilot/trust-receipt.html" in html


def test_homepage_primary_cta_links_to_check_html():
    html = INDEX.read_text(encoding="utf-8")
    assert 'href="check.html"' in html
    assert "Run Free Action Preview" in html
    assert 'href="check.html" class="btn btn-primary">Run Free Action Preview' in html


def test_check_recommended_next_step_constant():
    html = CHECK.read_text(encoding="utf-8")
    assert 'recommended_next_step: "Request $50 Trust Receipt Pilot"' in html


def test_docs_links_to_check_html():
    docs = DOCS.read_text(encoding="utf-8")
    assert 'href="check.html"' in docs

"""Agent Action Risk Preview page — check.html instant value layer."""

import re
from pathlib import Path

CHECK = Path("apps/website/check.html")
VALID_DECISIONS = frozenset({"allow", "review", "block"})
INDEX = Path("apps/website/index.html")
DOCS = Path("apps/website/docs.html")


def test_check_html_exists():
    assert CHECK.is_file()


def test_check_html_headline_generalized():
    html = CHECK.read_text(encoding="utf-8")
    assert "Agent Firewall Preview" in html
    assert "Detects obvious prompt-injection, scam-target, data-exfiltration, and payment-risk patterns before execution." in html


def test_check_html_form_fields():
    html = CHECK.read_text(encoding="utf-8").lower()
    for field in ("action_type", "target", "chain_or_runtime", "amount_usdc", "context"):
        assert f'id="{field}"' in html or f'name="{field}"' in html
    for action in (
        "payment",
        "contract_call",
        "api_call",
        "tool_call",
        "data_purchase",
        "workflow_execution",
        "asset_transfer",
    ):
        assert action in html
    assert "value / amount (optional)" in html
    assert "25 usdc, $50, 100 api credits" in html


def test_check_html_agentic_commerce_body_copy():
    html = CHECK.read_text(encoding="utf-8")
    assert "agentic commerce" in html.lower()
    assert "API agents" in html or "api agents" in html.lower()
    assert "workflow agents" in html.lower()


def test_check_html_not_crypto_only_positioning():
    low = CHECK.read_text(encoding="utf-8").lower()
    forbidden = (
        "crypto-only",
        "crypto only",
        "only for onchain",
        "onchain agents only",
        "blockchain-only",
        "web3-only",
    )
    for phrase in forbidden:
        assert phrase not in low, f"crypto-only positioning phrase found: {phrase!r}"
    assert "official_agentkit_integration" not in low
    for boundary in (
        "vendor_internal_behavior",
        "legal_or_regulatory_approval",
    ):
        assert boundary in low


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
        "threat_codes",
        "firewall_reason",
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
    assert "not legal/regulatory approval" in low
    assert "not legal fraud determination" in low
    assert "not malware analysis" in low
    assert "not official partnership" in low


def test_check_html_no_security_guarantee_typo():
    low = CHECK.read_text(encoding="utf-8").lower()
    assert re.search(r"not a security guarante(?!e)", low) is None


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
    assert "Request $50 Trust Receipt Pilot" in html
    assert "recommended_next_step" in html


def test_docs_links_to_check_html():
    docs = DOCS.read_text(encoding="utf-8")
    assert 'href="check.html"' in docs


def test_check_html_no_revie_typo():
    html = CHECK.read_text(encoding="utf-8")
    assert 'decision = "revie"' not in html
    assert 'return "revie"' not in html
    assert '=== "revie"' not in html
    assert 'assertValidDecision("revie")' not in html
    assert not re.search(r'"revie"(?!w)', html)


def test_check_html_valid_decisions_constant():
    html = CHECK.read_text(encoding="utf-8")
    assert 'VALID_DECISIONS = ["allow", "review", "block"]' in html


def test_check_preview_logic_decision_literals_are_valid_only():
    html = CHECK.read_text(encoding="utf-8")
    script_match = re.search(r"<script>\s*const VALID_DECISIONS.*?</script>", html, re.DOTALL)
    assert script_match is not None
    script = script_match.group(0)
    literals = re.findall(r'(?:return|decision\s*=\s*assertValidDecision\()\s*"([a-z]+)"', script)
    literals += re.findall(r'decision === "([a-z]+)"', script)
    for lit in literals:
        assert lit in VALID_DECISIONS, f"unexpected decision literal in preview script: {lit!r}"


def _mirror_evaluate_preview(
    *,
    action_type: str,
    target: str,
    amount_usdc: float | None,
) -> str:
    """Mirror check.html evaluatePreview decision path (client-side heuristic)."""
    base_score = {
        "payment": 35,
        "contract_call": 45,
        "api_call": 30,
        "tool_call": 28,
        "data_purchase": 32,
        "workflow_execution": 38,
        "asset_transfer": 40,
    }
    eth_re = re.compile(r"^0x[0-9a-fA-F]{40}$")
    target_clean = (target or "").strip()
    risk_score = base_score.get(action_type, 30)

    if action_type == "contract_call" and eth_re.match(target_clean):
        risk_score = 52
    else:
        if len(target_clean) < 8:
            risk_score += 12

    if amount_usdc is not None:
        if amount_usdc > 50:
            risk_score = min(100, risk_score + 15)
        elif amount_usdc > 10:
            risk_score = min(100, risk_score + 5)

    risk_score = max(0, min(100, int(round(risk_score))))
    if risk_score >= 75:
        decision = "block"
    elif risk_score >= 40:
        decision = "review"
    else:
        decision = "allow"
    if amount_usdc is not None and amount_usdc > 50 and decision == "allow":
        decision = "review"
    assert decision in VALID_DECISIONS
    return decision


def test_high_amount_preview_produces_review():
    decision = _mirror_evaluate_preview(
        action_type="tool_call",
        target="https://api.example.com/tools/pay",
        amount_usdc=75.0,
    )
    assert decision == "review"


def test_high_amount_can_bump_allow_to_review():
    decision = _mirror_evaluate_preview(
        action_type="api_call",
        target="https://api.example.com/v1/completions",
        amount_usdc=60.0,
    )
    assert decision == "review"


def test_check_html_lead_fields():
    html = CHECK.read_text(encoding="utf-8")
    assert 'id="lead_email"' in html
    assert 'id="lead_company"' in html
    assert 'id="lead_agent"' in html


def test_check_html_presets():
    html = CHECK.read_text(encoding="utf-8")
    assert "loadPreset" in html
    assert "Agentic Commerce" in html
    assert "Crypto / Onchain" in html
    assert "Finance / Payments" in html
    assert "Agent buys API credits" in html
    assert "Agent creates checkout" in html
    assert "Agent approves token spend" in html
    assert "Agent pays vendor invoice" in html
    assert "Prompt injection attempt" in html
    assert "commerce_api_credits" in html
    assert "finance_urgent_payment" in html


def test_check_html_preview_includes_risk_pack_fields():
    html = CHECK.read_text(encoding="utf-8")
    for token in (
        "risk_packs",
        "commerce_signals",
        "crypto_signals",
        "finance_signals",
        "evaluateRiskPacks",
    ):
        assert token in html


def test_check_html_json_and_checkout_packet():
    html = CHECK.read_text(encoding="utf-8")
    assert 'id="previewJsonCode"' in html
    assert 'id="checkoutPacketCode"' in html
    assert "Copy Preview JSON" in html
    assert "Copy Checkout Packet JSON" in html
    assert "Send this preview to BeezShield for $50 Trust Receipt" in html
    assert "checkout_version" in html
    assert "selected_tier" in html
    assert "payment_rail" in html
    assert "manual_verification_required" in html
    assert "preview_ref" in html
    assert "action_preview" in html
    assert "claim_boundaries" in html
    assert "beezshield_checkout_packet" in html


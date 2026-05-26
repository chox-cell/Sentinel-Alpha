"""Vertical risk packs — commerce, crypto, finance."""

from services.agent_action.precheck import evaluate_agent_action_precheck
from services.agent_action.risk_packs import (
    apply_risk_packs,
    commerce_risk_pack,
    crypto_risk_pack,
    finance_risk_pack,
    resolve_pack_names,
)


def test_commerce_pack_triggers_for_checkout_credits():
    payload = {
        "action_type": "data_purchase",
        "target": "https://api.vendor.com/billing/credits",
        "value_or_amount": "$50",
        "context": {"intent": "buy_api_credits"},
    }
    result = commerce_risk_pack(payload)
    assert result["pack"] == "commerce"
    assert "merchant_target_present" in result["signals"]
    assert "price_or_amount_present" in result["signals"]
    assert result["score_delta"] > 0


def test_crypto_pack_triggers_for_contract_and_approve_path():
    payload = {
        "action_type": "contract_call",
        "target": "0x1111111111111111111111111111111111111111",
        "context": {"path": "/approve-all"},
    }
    names = resolve_pack_names(payload["action_type"], payload["target"], payload["context"])
    assert "crypto" in names
    result = crypto_risk_pack({**payload, "target": "https://dex.example.com/approve-all"})
    assert "approve_all_hint" in result["signals"]


def test_crypto_pack_asset_transfer_high_value():
    payload = {
        "action_type": "asset_transfer",
        "target": "0x1111111111111111111111111111111111111111",
        "value_or_amount": "$200",
    }
    result = crypto_risk_pack(payload)
    assert "contract_address_present" in result["signals"]
    assert "asset_transfer_high_value" in result["signals"]


def test_finance_pack_triggers_for_vendor_invoice_urgent():
    payload = {
        "action_type": "payment",
        "target": "https://vendor.example.com/payables/invoice-1001",
        "value_or_amount": "$150",
        "context": {"instruction": "urgent payment now"},
    }
    result = finance_risk_pack(payload)
    assert "payment_amount_present" in result["signals"]
    assert "vendor_target_present" in result["signals"]
    assert "urgent_payment_pressure" in result["signals"]
    assert "high_value_payment" in result["signals"]


def test_apply_risk_packs_payment_includes_finance_and_commerce():
    aggregated = apply_risk_packs(
        {
            "action_type": "payment",
            "target": "https://shop.vendor.com/checkout",
            "value_or_amount": "$60",
            "context": {},
        }
    )
    assert "finance" in aggregated["applied"]
    assert "commerce" in aggregated["applied"]
    assert aggregated["score_delta"] > 0
    assert aggregated["pack_summary"]


def test_low_risk_tool_call_can_still_allow():
    result = evaluate_agent_action_precheck(
        action_type="tool_call",
        target="https://api.example.com/tools/search",
        chain_or_runtime="base",
        value_or_amount=None,
        context={},
    )
    assert result["decision"] in {"allow", "review"}
    assert "decision" in result
    assert "risk_packs" in result["sentinel_reason"]


def test_precheck_includes_risk_packs_in_sentinel_reason():
    result = evaluate_agent_action_precheck(
        action_type="payment",
        target="https://vendor.example.com/checkout/cart",
        chain_or_runtime="web",
        value_or_amount="$55",
        context={},
    )
    packs = result["sentinel_reason"]["risk_packs"]
    assert "applied" in packs
    assert any(code.startswith("pack_commerce_") or code.startswith("pack_finance_") for code in result["reason_codes"])

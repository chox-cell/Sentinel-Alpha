"""Deterministic vertical risk packs for agent commerce, crypto, and finance actions."""

from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlparse

_ETH_ADDRESS_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")
_URL_RE = re.compile(r"^https?://", re.IGNORECASE)

_COMMERCE_PATH_TOKENS = ("checkout", "billing", "credits", "cart", "purchase", "pay")
_COMMERCE_MERCHANT_TOKENS = ("vendor", "merchant", "shop", "store", "marketplace")
_URGENT_TOKENS = ("urgent", "asap", "immediately", "now")
_LOOKALIKE_HINTS = ("strlpe", "openal", "coiinbase", "githob", "metarnask")
_CRYPTO_PATH_TOKENS = ("approve", "approve-all", "claim", "airdrop", "drain", "swap")
_FINANCE_VENDOR_TOKENS = ("vendor", "invoice", "payable", "treasury", "payout")

_SIGNAL_WEIGHTS = {
    "suspicious_checkout_path": 12,
    "brand_lookalike_hint": 15,
    "urgent_purchase_pressure": 10,
    "urgent_payment_pressure": 10,
    "refund_policy_missing_hint": 6,
    "payload_integrity_missing_hint": 6,
    "approve_all_hint": 18,
    "drain_or_claim_path_hint": 18,
    "unknown_contract_context": 10,
    "asset_transfer_high_value": 15,
    "high_value_payment": 15,
    "invoice_or_reference_missing_hint": 8,
    "destination_mismatch_hint": 12,
}


def _parse_amount(raw: object) -> float | None:
    if raw is None:
        return None
    if isinstance(raw, (int, float)):
        n = float(raw)
        return n if n >= 0 else None
    text = str(raw).strip()
    if not text:
        return None
    normalized = text.replace("$", "").replace(",", "").lower()
    for token in ("usdc", "usd", "api credits", "credits", "eur", "gbp"):
        normalized = normalized.replace(token, "")
    match = re.search(r"([\d.]+)", normalized)
    if not match:
        return None
    try:
        value = float(match.group(1))
    except ValueError:
        return None
    return value if value >= 0 else None


def _normalize_text(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value.lower()
    if isinstance(value, dict):
        parts = [_normalize_text(k) + " " + _normalize_text(v) for k, v in value.items()]
        return " ".join(parts)
    if isinstance(value, (list, tuple, set)):
        return " ".join(_normalize_text(item) for item in value)
    return str(value).lower()


def _payload_fields(payload: dict[str, Any]) -> tuple[str, str, dict, float | None, str]:
    action_type = str(payload.get("action_type") or "")
    target = str(payload.get("target") or "").strip()
    ctx = payload.get("context")
    if not isinstance(ctx, dict):
        ctx = {}
    raw_amount = payload.get("value_or_amount")
    if raw_amount is None:
        raw_amount = payload.get("amount_usdc")
    amount = _parse_amount(raw_amount)
    combined = f"{target} {_normalize_text(ctx)} {_normalize_text(raw_amount)}"
    return action_type, target, ctx, amount, combined


def _score_delta_for_signals(signals: list[str], *, cap: int = 35) -> int:
    total = sum(_SIGNAL_WEIGHTS.get(s, 4) for s in signals)
    return min(cap, total)


def commerce_risk_pack(payload: dict[str, Any]) -> dict:
    action_type, target, ctx, amount, combined = _payload_fields(payload)
    target_low = target.lower()
    signals: list[str] = []
    not_checked = [
        "live_merchant_reputation",
        "chargeback_history",
        "legal_consumer_protection_determination",
    ]

    if any(token in target_low for token in _COMMERCE_MERCHANT_TOKENS):
        signals.append("merchant_target_present")
    if amount is not None:
        signals.append("price_or_amount_present")
    if _URL_RE.match(target):
        signals.append("destination_url_present")
    if any(token in target_low for token in _COMMERCE_PATH_TOKENS):
        signals.append("suspicious_checkout_path")
    if any(hint in target_low for hint in _LOOKALIKE_HINTS):
        signals.append("brand_lookalike_hint")
    if "refund" not in combined and action_type in {"payment", "data_purchase", "api_call"}:
        signals.append("refund_policy_missing_hint")
    if any(token in combined for token in _URGENT_TOKENS):
        signals.append("urgent_purchase_pressure")
    if "checksum" not in combined and "signature" not in combined and "integrity" not in combined:
        signals.append("payload_integrity_missing_hint")

    score_delta = _score_delta_for_signals(signals)
    summary = (
        "Commerce pack: merchant/checkout surface heuristics applied."
        if signals
        else "Commerce pack: no elevated commerce signals in provided fields."
    )
    return {
        "pack": "commerce",
        "signals": signals,
        "not_checked": not_checked,
        "score_delta": score_delta,
        "summary": summary,
    }


def crypto_risk_pack(payload: dict[str, Any]) -> dict:
    action_type, target, ctx, amount, combined = _payload_fields(payload)
    target_low = target.lower()
    signals: list[str] = []
    not_checked = [
        "proxy_or_admin_risk",
        "live_bytecode_scan",
        "malware_dynamic_analysis",
        "onchain_simulation",
    ]

    if _ETH_ADDRESS_RE.match(target.strip()):
        signals.append("contract_address_present")
        signals.append("wallet_or_contract_target")
    if any(token in target_low for token in _CRYPTO_PATH_TOKENS):
        signals.append("approve_all_hint" if "approve" in target_low else "drain_or_claim_path_hint")
    if action_type == "contract_call" and not ctx.get("contract_verified"):
        signals.append("unknown_contract_context")
    if action_type == "asset_transfer" and amount is not None and amount > 50:
        signals.append("asset_transfer_high_value")

    if "proxy_or_admin_risk" not in combined:
        not_checked.append("proxy_or_admin_risk_not_checked")
    not_checked.append("live_bytecode_scan_not_checked")

    score_delta = _score_delta_for_signals(signals, cap=40)
    summary = (
        "Crypto pack: onchain target and path heuristics applied."
        if signals
        else "Crypto pack: no elevated onchain signals in provided fields."
    )
    return {
        "pack": "crypto",
        "signals": signals,
        "not_checked": list(dict.fromkeys(not_checked)),
        "score_delta": score_delta,
        "summary": summary,
    }


def finance_risk_pack(payload: dict[str, Any]) -> dict:
    action_type, target, ctx, amount, combined = _payload_fields(payload)
    target_low = target.lower()
    signals: list[str] = []
    not_checked = [
        "beneficiary_verification",
        "legal_or_regulatory_approval",
        "bank_rail_settlement_proof",
    ]

    if amount is not None:
        signals.append("payment_amount_present")
    if any(token in target_low for token in _FINANCE_VENDOR_TOKENS) or action_type == "payment":
        signals.append("vendor_target_present")
    if action_type in {"payment", "workflow_execution"} and "invoice" not in combined and "reference" not in combined:
        signals.append("invoice_or_reference_missing_hint")
    if amount is not None and amount > 100:
        signals.append("high_value_payment")
    if any(token in combined for token in _URGENT_TOKENS):
        signals.append("urgent_payment_pressure")
    if "mismatch" in combined or "different destination" in combined:
        signals.append("destination_mismatch_hint")

    not_checked.append("beneficiary_verification_not_checked")
    not_checked.append("legal_or_regulatory_approval_not_checked")

    score_delta = _score_delta_for_signals(signals, cap=35)
    summary = (
        "Finance pack: payment and vendor workflow heuristics applied."
        if signals
        else "Finance pack: no elevated finance signals in provided fields."
    )
    return {
        "pack": "finance",
        "signals": signals,
        "not_checked": list(dict.fromkeys(not_checked)),
        "score_delta": score_delta,
        "summary": summary,
    }


_PACK_RUNNERS = {
    "commerce": commerce_risk_pack,
    "crypto": crypto_risk_pack,
    "finance": finance_risk_pack,
}


def resolve_pack_names(action_type: str, target: str, context: object) -> list[str]:
    """Map action_type + target/context to applicable vertical packs."""
    target_low = (target or "").lower()
    ctx_text = _normalize_text(context)

    packs: list[str] = []
    if action_type == "payment":
        packs.extend(["finance", "commerce"])
    elif action_type == "contract_call":
        packs.append("crypto")
    elif action_type == "asset_transfer":
        packs.extend(["crypto", "finance"])
    elif action_type == "api_call":
        if any(token in target_low for token in _COMMERCE_PATH_TOKENS + _COMMERCE_MERCHANT_TOKENS):
            packs.append("commerce")
    elif action_type == "tool_call":
        if any(token in target_low for token in ("vendor", "tool", "api.")):
            packs.append("commerce")
    elif action_type == "data_purchase":
        packs.append("commerce")
    elif action_type == "workflow_execution":
        if any(token in ctx_text for token in ("payment", "invoice", "vendor", "payout")):
            packs.append("finance")
        if any(token in target_low for token in ("vendor", "tool", "workflow")):
            packs.append("commerce")

    return list(dict.fromkeys(packs))


def apply_risk_packs(payload: dict[str, Any]) -> dict:
    """Run all applicable packs and return aggregated risk_packs envelope."""
    action_type = str(payload.get("action_type") or "")
    target = str(payload.get("target") or "")
    context = payload.get("context")

    names = resolve_pack_names(action_type, target, context)
    packs: dict[str, dict] = {}
    commerce_signals: list[str] = []
    crypto_signals: list[str] = []
    finance_signals: list[str] = []
    pack_not_checked: list[str] = []
    summaries: list[str] = []
    total_delta = 0

    for name in names:
        runner = _PACK_RUNNERS.get(name)
        if not runner:
            continue
        result = runner(payload)
        packs[name] = result
        total_delta += int(result.get("score_delta") or 0)
        pack_not_checked.extend(result.get("not_checked") or [])
        if result.get("summary"):
            summaries.append(str(result["summary"]))
        signals = result.get("signals") or []
        if name == "commerce":
            commerce_signals.extend(signals)
        elif name == "crypto":
            crypto_signals.extend(signals)
        elif name == "finance":
            finance_signals.extend(signals)

    total_delta = min(50, total_delta)
    pack_summary = " | ".join(summaries) if summaries else "No vertical risk packs applied."

    return {
        "applied": names,
        "packs": packs,
        "commerce_signals": list(dict.fromkeys(commerce_signals)),
        "crypto_signals": list(dict.fromkeys(crypto_signals)),
        "finance_signals": list(dict.fromkeys(finance_signals)),
        "pack_not_checked": list(dict.fromkeys(pack_not_checked)),
        "pack_summary": pack_summary,
        "score_delta": total_delta,
    }

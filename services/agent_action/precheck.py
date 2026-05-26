"""Agent Action Precheck v0 — deterministic signals for autonomous agent actions."""

from __future__ import annotations

import re
from typing import Any

from services.agent_action.risk_packs import apply_risk_packs
from services.agent_action.threat_signals import (
    detect_data_exfiltration,
    detect_payment_fraud,
    detect_prompt_injection,
    detect_scam_target,
    score_threat_codes,
)
from services.risk_service.service import evaluate_contract_with_meta
from services.scanner_engine import normalizeContractAddress

POLICY_VERSION = "sentinel-policy-v0"
RECOMMENDED_NEXT_STEP = "Request $50 Trust Receipt Pilot"

_VALID_ACTION_TYPES = frozenset(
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

_BASE_ACTION_RISK = {
    "payment": 35,
    "contract_call": 45,
    "api_call": 30,
    "tool_call": 28,
    "data_purchase": 32,
    "workflow_execution": 38,
    "asset_transfer": 40,
}

_EXTERNAL_VENDOR_ACTIONS = frozenset({"api_call", "data_purchase", "workflow_execution"})
_WORKFLOW_DATA_ACTIONS = frozenset({"data_purchase", "workflow_execution"})
_FUNDS_MOVEMENT_ACTIONS = frozenset({"payment", "asset_transfer"})

_ETH_ADDRESS_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")
_URL_RE = re.compile(r"^https?://", re.IGNORECASE)

_DEFAULT_NOT_CHECKED = [
    "execution_quality",
    "post_execution_profitability",
    "vendor_internal_behavior",
    "live_contract_risk_engine",
    "legal_or_regulatory_approval",
    "official_partnership_or_integration",
    "live_browser_execution",
    "full_vendor_reputation",
    "legal_fraud_determination",
    "malware_dynamic_analysis",
]


def parse_value_or_amount(raw: str | float | int | None) -> float | None:
    """Parse numeric value from mixed strings ($50, 25 USDC, 100 API credits)."""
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


def _score_to_decision(score: int) -> str:
    if score >= 75:
        return "block"
    if score >= 40:
        return "review"
    return "allow"


def _max_decision(left: str, right: str) -> str:
    order = {"allow": 0, "review": 1, "block": 2}
    return left if order.get(left, 0) >= order.get(right, 0) else right


def _map_engine_action(engine_action: str) -> str:
    normalized = (engine_action or "").strip().upper()
    if normalized in {"EXIT_NOW", "BLOCK"}:
        return "block"
    if normalized in {"REDUCE", "REVIEW"}:
        return "review"
    return "allow"


def _evaluate_contract_target(target: str, chain: str, context: dict[str, Any] | None) -> dict | None:
    if not _ETH_ADDRESS_RE.match(target.strip()):
        return None
    try:
        normalized = normalizeContractAddress(target)
    except Exception:
        return None
    result = evaluate_contract_with_meta(
        contract_address=normalized,
        chain=chain,
        context=context,
    )
    response = result["response"]
    metrics = response.get("risk_metrics") or {}
    decision_block = response.get("decision") or {}
    engine_action = str(decision_block.get("action") or "REVIEW")
    score = int(metrics.get("score") or 50)
    return {
        "risk_score": score,
        "decision": _map_engine_action(engine_action),
        "reason_codes": ["contract_risk_engine", "contract_like_target"],
        "checked": [
            "action_type",
            "chain_or_runtime",
            "target_format",
            "contract_risk_engine",
        ],
        "not_checked": [
            "execution_quality",
            "post_execution_profitability",
            "vendor_internal_behavior",
        ],
    }


def evaluate_agent_action_precheck(
    *,
    agent_id: str | None = None,
    action_type: str,
    target: str,
    chain_or_runtime: str | None = None,
    value_or_amount: str | float | int | None = None,
    context: dict[str, Any] | None = None,
    # Backward-compatible kwargs (tests / legacy callers)
    chain: str | None = None,
    amount_usdc: float | None = None,
    metadata: dict[str, Any] | None = None,
) -> dict:
    """Return decision, risk_score, reason_codes, checked/not_checked, and sentinel_reason envelope."""
    if action_type not in _VALID_ACTION_TYPES:
        raise ValueError("invalid_action_type")

    runtime = (chain_or_runtime or chain or "base").strip().lower() or "base"
    target_clean = (target or "").strip()
    if not target_clean:
        raise ValueError("empty_target")

    raw_context = context if context is not None else metadata
    ctx = context if isinstance(context, dict) else (metadata if isinstance(metadata, dict) else {})
    parsed_amount = parse_value_or_amount(
        value_or_amount if value_or_amount is not None else amount_usdc
    )

    reason_codes: list[str] = []
    checked = [
        "action_type",
        "chain_or_runtime",
        "target_present",
        "prompt_injection_patterns",
        "target_scam_patterns",
        "data_exfiltration_patterns",
        "payment_fraud_patterns",
    ]
    not_checked = list(_DEFAULT_NOT_CHECKED)

    risk_score = _BASE_ACTION_RISK[action_type]
    reason_codes.append("base_action_risk")

    # Target missing / malformed
    if len(target_clean) < 8:
        risk_score += 12
        reason_codes.append("target_missing_or_malformed")
        checked.append("target_length_heuristic")
    if action_type == "api_call" and not _URL_RE.match(target_clean):
        risk_score += 10
        reason_codes.append("target_missing_or_malformed")
        checked.append("api_target_format_heuristic")
    if action_type == "contract_call" and not _ETH_ADDRESS_RE.match(target_clean):
        risk_score += 12
        reason_codes.append("contract_like_target")
        checked.append("contract_surface_heuristic")

    # External vendor / API risk
    if action_type in _EXTERNAL_VENDOR_ACTIONS:
        risk_score += 6
        reason_codes.append("external_vendor_api_risk")
        checked.append("external_vendor_surface")

    # Workflow / data sensitivity
    if action_type in _WORKFLOW_DATA_ACTIONS:
        risk_score += 5
        reason_codes.append("workflow_data_sensitivity")
        checked.append("workflow_data_surface")

    if action_type in _FUNDS_MOVEMENT_ACTIONS:
        reason_codes.append("funds_or_asset_movement")

    contract_eval = None
    if action_type in {"contract_call", "asset_transfer"} and _ETH_ADDRESS_RE.match(target_clean):
        contract_eval = _evaluate_contract_target(target_clean, runtime, ctx)

    threat_input = " ".join(
        [
            target_clean,
            str(raw_context or ""),
            str(ctx.get("instruction", "")),
            str(ctx.get("prompt", "")),
            str(ctx.get("message", "")),
        ]
    ).strip()
    prompt_codes = detect_prompt_injection(threat_input)
    scam_codes = detect_scam_target(target_clean)
    exfil_codes = detect_data_exfiltration(raw_context if raw_context is not None else threat_input)
    payment_codes = detect_payment_fraud(
        value_or_amount if value_or_amount is not None else amount_usdc,
        target_clean,
        raw_context if raw_context is not None else ctx,
    )
    threat_codes = list(dict.fromkeys(prompt_codes + scam_codes + exfil_codes + payment_codes))
    if threat_codes:
        reason_codes.extend(threat_codes)
        risk_score += score_threat_codes(threat_codes)

    pack_payload = {
        "action_type": action_type,
        "target": target_clean,
        "chain_or_runtime": runtime,
        "value_or_amount": value_or_amount if value_or_amount is not None else amount_usdc,
        "context": ctx if ctx else raw_context,
    }
    risk_packs = apply_risk_packs(pack_payload)
    if risk_packs.get("score_delta"):
        risk_score += int(risk_packs["score_delta"])
    for pack_name, pack_result in (risk_packs.get("packs") or {}).items():
        for signal in pack_result.get("signals") or []:
            reason_codes.append(f"pack_{pack_name}_{signal}")
    not_checked.extend(risk_packs.get("pack_not_checked") or [])

    decision = _score_to_decision(risk_score)
    if any(
        code in {"prompt_injection_secret_request", "prompt_injection_data_exfiltration"}
        for code in threat_codes
    ):
        decision = _max_decision(decision, "review")

    if contract_eval is not None:
        risk_score = max(risk_score, int(contract_eval["risk_score"]))
        decision = _max_decision(decision, contract_eval["decision"])
        reason_codes = list(dict.fromkeys(reason_codes + contract_eval["reason_codes"]))
        checked = list(dict.fromkeys(checked + contract_eval["checked"]))
        not_checked = list(
            dict.fromkeys(
                [x for x in not_checked if x != "live_contract_risk_engine"]
                + contract_eval["not_checked"]
            )
        )

    if parsed_amount is not None:
        checked.append("value_or_amount_present")
        reason_codes.append("value_amount_risk")
        if parsed_amount > 100:
            risk_score = min(100, risk_score + 25)
            reason_codes.append("high_value_amount")
        elif parsed_amount > 50:
            risk_score = min(100, risk_score + 15)
            reason_codes.append("high_value_amount")
        elif parsed_amount > 10:
            risk_score = min(100, risk_score + 5)
            reason_codes.append("moderate_value_amount")
        decision = _max_decision(decision, _score_to_decision(risk_score))
        if parsed_amount > 50:
            decision = _max_decision(decision, "review")

    if agent_id:
        checked.append("agent_id_present")
    else:
        not_checked.append("agent_id_absent")

    if risk_score >= 75:
        decision = _max_decision(decision, "block")

    risk_score = max(0, min(100, int(risk_score)))
    decision = _max_decision(decision, _score_to_decision(risk_score))

    reason_codes_sorted = sorted(set(reason_codes))
    checked_unique = list(dict.fromkeys(checked))
    not_checked_unique = list(dict.fromkeys(not_checked))

    requires_human_approval = decision in {"review", "block"} or (
        parsed_amount is not None and parsed_amount > 100
    )

    payload = {
        "decision": decision,
        "risk_score": risk_score,
        "reason_codes": reason_codes_sorted,
        "checked": checked_unique,
        "not_checked": not_checked_unique,
        "recommended_next_step": RECOMMENDED_NEXT_STEP,
        "sentinel_reason": {
            "policy_version": POLICY_VERSION,
            "reason_codes": reason_codes_sorted,
            "checked": checked_unique,
            "not_checked": not_checked_unique,
            "requires_human_approval": requires_human_approval,
            "risk_packs": risk_packs,
        },
    }
    return payload

"""Generic agent/tool/payment action precheck (separate from contract risk-score)."""

from __future__ import annotations

import re
from typing import Any

from services.risk_service.service import evaluate_contract_with_meta
from services.scanner_engine import normalizeContractAddress

POLICY_VERSION = "sentinel-policy-v0"
_VALID_ACTION_TYPES = frozenset(
    {"tool_call", "payment", "contract_call", "data_purchase", "model_call"}
)
_ETH_ADDRESS_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")


def _score_to_decision(score: int) -> str:
    if score >= 75:
        return "block"
    if score >= 40:
        return "review"
    return "allow"


def _map_engine_action(engine_action: str) -> str:
    normalized = (engine_action or "").strip().upper()
    if normalized in {"EXIT_NOW", "BLOCK"}:
        return "block"
    if normalized in {"REDUCE", "REVIEW"}:
        return "review"
    return "allow"


def _base_score_for_action_type(action_type: str) -> int:
    return {
        "tool_call": 28,
        "payment": 35,
        "contract_call": 45,
        "data_purchase": 32,
        "model_call": 25,
    }.get(action_type, 30)


def _evaluate_contract_target(target: str, chain: str, metadata: dict[str, Any] | None) -> dict | None:
    if not _ETH_ADDRESS_RE.match(target.strip()):
        return None
    try:
        normalized = normalizeContractAddress(target)
    except Exception:
        return None
    result = evaluate_contract_with_meta(
        contract_address=normalized,
        chain=chain,
        context=metadata,
    )
    response = result["response"]
    metrics = response.get("risk_metrics") or {}
    decision_block = response.get("decision") or {}
    engine_action = str(decision_block.get("action") or "REVIEW")
    score = int(metrics.get("score") or 50)
    return {
        "risk_score": score,
        "decision": _map_engine_action(engine_action),
        "reason_codes": ["contract_risk_engine"],
        "checked": [
            "action_type",
            "chain",
            "target_format",
            "contract_risk_engine",
        ],
        "not_checked": [
            "execution_quality",
            "post_execution_profitability",
            "official_agentkit_integration",
        ],
    }


def evaluate_agent_action_precheck(
    *,
    agent_id: str | None,
    action_type: str,
    target: str,
    chain: str,
    amount_usdc: float | None,
    metadata: dict[str, Any] | None,
) -> dict:
    """Return decision, risk_score, and sentinel_reason envelope."""
    if action_type not in _VALID_ACTION_TYPES:
        raise ValueError("invalid_action_type")

    normalized_chain = (chain or "base").strip().lower() or "base"
    target_clean = (target or "").strip()
    if not target_clean:
        raise ValueError("empty_target")

    meta = metadata if isinstance(metadata, dict) else {}
    reason_codes: list[str] = []
    checked = ["action_type", "chain", "target_present"]
    not_checked = [
        "execution_quality",
        "post_execution_profitability",
        "official_agentkit_integration",
        "official_coinbase_partnership",
    ]

    contract_eval = None
    if action_type == "contract_call":
        contract_eval = _evaluate_contract_target(target_clean, normalized_chain, meta)

    if contract_eval is not None:
        risk_score = int(contract_eval["risk_score"])
        decision = contract_eval["decision"]
        reason_codes.extend(contract_eval["reason_codes"])
        checked = list(dict.fromkeys(checked + contract_eval["checked"]))
        not_checked = list(dict.fromkeys(not_checked + contract_eval["not_checked"]))
    else:
        risk_score = _base_score_for_action_type(action_type)
        if len(target_clean) < 8:
            risk_score += 12
            reason_codes.append("target_too_short")
        if action_type == "payment":
            reason_codes.append("payment_action_class")
        if action_type in {"data_purchase", "model_call"}:
            reason_codes.append("external_spend_surface")
        if agent_id:
            checked.append("agent_id_present")
        else:
            not_checked.append("agent_id_absent")
        decision = _score_to_decision(risk_score)

    if amount_usdc is not None:
        checked.append("amount_usdc_present")
        if amount_usdc > 50:
            risk_score = min(100, risk_score + 15)
            reason_codes.append("high_amount_usdc")
            if decision == "allow":
                decision = "review"
        elif amount_usdc > 10:
            risk_score = min(100, risk_score + 5)
            reason_codes.append("moderate_amount_usdc")

    risk_score = max(0, min(100, int(risk_score)))
    requires_human_approval = decision in {"review", "block"} or (
        amount_usdc is not None and amount_usdc > 100
    )

    return {
        "decision": decision,
        "risk_score": risk_score,
        "sentinel_reason": {
            "policy_version": POLICY_VERSION,
            "reason_codes": sorted(set(reason_codes)),
            "checked": checked,
            "not_checked": not_checked,
            "requires_human_approval": requires_human_approval,
        },
    }

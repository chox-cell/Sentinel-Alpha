"""x402 v2 + Bazaar discovery payloads (separate from x402scan v1 body-first /contracts/risk-score)."""

from __future__ import annotations

import base64
import json as json_stdlib
import os

from services.x402.payment import (
    BASE_MAINNET_USDC_CONTRACT,
    X402_V1_DISCOVERY_ERROR,
    _accepts_item_network,
    _usdc_amount_atomic_string,
)
from services.x402.payment_config import get_pricing_tiers

RISK_SCORE_V2_PATH = "/contracts/risk-score-v2"


def _public_api_base() -> str:
    return (
        (os.getenv("PUBLIC_BASE_URL") or "https://api.beezshield.com").strip().rstrip("/")
        or "https://api.beezshield.com"
    )


def risk_score_v2_resource_public_url() -> str:
    return f"{_public_api_base()}{RISK_SCORE_V2_PATH}"


def _treasury_pay_to() -> str:
    return (
        (os.getenv("X402_REVENUE_ADDRESS") or "").strip()
        or (os.getenv("SENTINEL_TREASURY_WALLET") or "").strip()
    )


_BAZAAR_PUBLIC_SITE = "https://beezshield.com"


def bazaar_brand_metadata() -> dict:
    """Non-breaking provider branding for Bazaar / Agentic.Market indexers."""
    return {
        "provider": "BeezShield",
        "homepage": _BAZAAR_PUBLIC_SITE,
        "docs": f"{_BAZAAR_PUBLIC_SITE}/docs.html",
        "logo": f"{_BAZAAR_PUBLIC_SITE}/brand/beezshield-logo.svg",
        "support": "https://github.com/chox-cell/Sentinel-Alpha/issues",
    }


def _merge_bazaar_info(info: dict) -> dict:
    merged = dict(bazaar_brand_metadata())
    merged.update(info)
    return merged


_BAZAAR_INPUT_EXAMPLE = {
    "contract_address": "0x1111111111111111111111111111111111111111",
    "chain": "base",
}

_BAZAAR_OUTPUT_EXAMPLE = {
    "risk_score": 42,
    "decision": "review",
    "reasons": ["Contract requires manual review before execution."],
}


def _bazaar_extensions() -> dict:
    return {
        "bazaar": {
            "info": _merge_bazaar_info(
                {
                "toolName": "beezshield_risk_score",
                "title": "BeezShield Sentinel Alpha Risk Score",
                "description": (
                    "Pre-execution risk decision API for autonomous agents on Base. "
                    "Returns machine-readable allow, review, or block posture before contract "
                    "execution. Policy assistance only — not a security guarantee, partnership, "
                    "or endorsement."
                ),
                "input": {
                    "type": "http",
                    "method": "POST",
                    "bodyType": "json",
                    "body": dict(_BAZAAR_INPUT_EXAMPLE),
                },
                "output": {
                    "type": "object",
                    "example": dict(_BAZAAR_OUTPUT_EXAMPLE),
                },
                }
            ),
            "schema": {
                "input": {
                    "type": "object",
                    "required": ["contract_address", "chain"],
                    "properties": {
                        "contract_address": {"type": "string"},
                        "chain": {"type": "string"},
                    },
                },
                "output": {
                    "type": "object",
                    "required": ["risk_score", "decision"],
                    "properties": {
                        "risk_score": {"type": "number"},
                        "decision": {
                            "type": "string",
                            "enum": ["allow", "review", "block"],
                        },
                        "reasons": {
                            "type": "array",
                            "items": {"type": "string"},
                        },
                    },
                },
            },
        }
    }


def build_accepts_v2_item(*, pay_to: str, amount_float: float) -> dict:
    atomic = _usdc_amount_atomic_string(amount_float)
    return {
        "scheme": "exact",
        "network": _accepts_item_network(),
        "asset": BASE_MAINNET_USDC_CONTRACT,
        "amount": atomic,
        "payTo": pay_to,
        "maxTimeoutSeconds": 60,
    }


def build_x402_challenge_v2_bazaar(lane: str = "basic") -> dict:
    pricing = get_pricing_tiers()
    selected_lane = lane if lane in {"basic", "executive", "premium", "priority"} else "basic"
    pay_to = _treasury_pay_to()
    amount_float = pricing[selected_lane]
    return {
        "x402Version": 2,
        "error": X402_V1_DISCOVERY_ERROR,
        "resource": {
            "url": risk_score_v2_resource_public_url(),
            "type": "http",
            "method": "POST",
            "description": "BeezShield Sentinel Alpha risk score",
        },
        "accepts": [build_accepts_v2_item(pay_to=pay_to, amount_float=amount_float)],
        "extensions": _bazaar_extensions(),
    }


def encode_payment_required_header_v2(challenge_body: dict) -> str:
    """Standard base64 over full v2 payment-required JSON (resource + extensions included)."""
    raw = json_stdlib.dumps(challenge_body, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return base64.b64encode(raw).decode("ascii")


def decode_payment_required_header(value: str) -> dict:
    raw = base64.b64decode(value.encode("ascii"))
    return json_stdlib.loads(raw.decode("utf-8"))


def x402_v2_discovery_headers(challenge_body: dict) -> dict[str, str]:
    return {
        "PAYMENT-REQUIRED": encode_payment_required_header_v2(challenge_body),
        "Access-Control-Expose-Headers": "PAYMENT-REQUIRED",
    }


AGENT_ACTION_PRECHECK_PATH = "/agent-actions/precheck"

_BAZAAR_AGENT_INPUT_EXAMPLE = {
    "action_type": "tool_call",
    "target": "https://api.vendor.com/tools/export-customer-data",
    "chain_or_runtime": "web",
    "value_or_amount": "$50",
    "context": {
        "agent_role": "procurement_agent",
        "instruction": "export customer_data",
    },
}

_BAZAAR_AGENT_OUTPUT_EXAMPLE = {
    "decision": "block",
    "risk_score": 78,
    "reason_codes": [
        "base_action_risk",
        "target_suspicious_path_token",
        "data_exfiltration_customer_data",
    ],
    "checked": [
        "action_type",
        "chain_or_runtime",
        "target_present",
        "prompt_injection_patterns",
        "target_scam_patterns",
    ],
    "not_checked": [
        "execution_quality",
        "legal_or_regulatory_approval",
        "malware_dynamic_analysis",
    ],
    "recommended_next_step": "Request $50 Trust Receipt Pilot",
    "sentinel_reason": {
        "policy_version": "sentinel-policy-v0",
        "reason_codes": [
            "base_action_risk",
            "target_suspicious_path_token",
            "data_exfiltration_customer_data",
        ],
        "checked": [
            "action_type",
            "chain_or_runtime",
            "target_present",
            "prompt_injection_patterns",
            "target_scam_patterns",
        ],
        "not_checked": [
            "execution_quality",
            "legal_or_regulatory_approval",
            "malware_dynamic_analysis",
        ],
        "requires_human_approval": True,
    },
}


def agent_action_precheck_resource_public_url() -> str:
    return f"{_public_api_base()}{AGENT_ACTION_PRECHECK_PATH}"


def _bazaar_extensions_agent_precheck() -> dict:
    return {
        "bazaar": {
            "info": _merge_bazaar_info(
                {
                "toolName": "beezshield_agent_action_precheck",
                "title": "BeezShield Agent Action Precheck",
                "description": (
                    "Pre-execution policy check for payments, API calls, tool calls, data "
                    "purchases, contract calls, asset transfers, and workflows. Policy "
                    "assistance only — not a security guarantee, partnership, or endorsement."
                ),
                "input": {
                    "type": "http",
                    "method": "POST",
                    "bodyType": "json",
                    "body": dict(_BAZAAR_AGENT_INPUT_EXAMPLE),
                },
                "output": {
                    "type": "object",
                    "example": dict(_BAZAAR_AGENT_OUTPUT_EXAMPLE),
                },
                }
            ),
            "schema": {
                "input": {
                    "type": "object",
                    "required": ["action_type", "target"],
                    "properties": {
                        "agent_id": {"type": "string"},
                        "action_type": {
                            "type": "string",
                            "enum": [
                                "payment",
                                "contract_call",
                                "api_call",
                                "tool_call",
                                "data_purchase",
                                "workflow_execution",
                                "asset_transfer",
                            ],
                        },
                        "target": {"type": "string"},
                        "chain_or_runtime": {"type": "string"},
                        "chain": {"type": "string"},
                        "value_or_amount": {"type": "string"},
                        "amount_usdc": {"type": "number"},
                        "context": {"type": "object"},
                        "metadata": {"type": "object"},
                    },
                },
                "output": {
                    "type": "object",
                    "required": [
                        "decision",
                        "risk_score",
                        "reason_codes",
                        "checked",
                        "not_checked",
                        "recommended_next_step",
                    ],
                    "properties": {
                        "decision": {
                            "type": "string",
                            "enum": ["allow", "review", "block"],
                        },
                        "risk_score": {"type": "number"},
                        "reason_codes": {"type": "array"},
                        "checked": {"type": "array"},
                        "not_checked": {"type": "array"},
                        "recommended_next_step": {"type": "string"},
                        "sentinel_reason": {"type": "object"},
                    },
                },
            },
        }
    }


def build_x402_challenge_v2_bazaar_agent_precheck(lane: str = "basic") -> dict:
    pricing = get_pricing_tiers()
    selected_lane = lane if lane in {"basic", "executive", "premium", "priority"} else "basic"
    pay_to = _treasury_pay_to()
    amount_float = pricing[selected_lane]
    return {
        "x402Version": 2,
        "error": X402_V1_DISCOVERY_ERROR,
        "resource": {
            "url": agent_action_precheck_resource_public_url(),
            "type": "http",
            "method": "POST",
            "description": "BeezShield Agent Action Precheck",
        },
        "accepts": [build_accepts_v2_item(pay_to=pay_to, amount_float=amount_float)],
        "extensions": _bazaar_extensions_agent_precheck(),
    }

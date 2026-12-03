"""x402 discovery documents. Pay-to and prices come from the environment."""

from __future__ import annotations

import os

from services.x402.payment import USDC_DECIMALS, _usdc_amount_atomic_string
from services.x402.payment_config import get_pay_to, get_pricing_tiers

DEFAULT_FACILITATOR_URL = "https://api.cdp.coinbase.com/platform/v2/x402"
_DESCRIPTION = (
    "Heuristic pre-execution risk API for bots and agents. "
    "Pre-revenue. A score is a policy hint, not a safety guarantee."
)


def facilitator_url() -> str:
    return (os.getenv("X402_FACILITATOR_URL") or DEFAULT_FACILITATOR_URL).strip() or DEFAULT_FACILITATOR_URL


def _origin(public_base_url: str) -> str:
    return (public_base_url or "").strip().rstrip("/") or "http://localhost:8000"


def build_well_known_x402(public_base_url: str) -> dict:
    origin = _origin(public_base_url)
    resource = f"{origin}/contracts/risk-score"
    return {
        "version": 1,
        "x402Version": 2,
        "provider": {
            "name": "Sentinel Alpha",
            "description": _DESCRIPTION,
            "homepage": "https://beezshield.com",
        },
        "networks": ["eip155:8453"],
        "facilitators": [facilitator_url()],
        "payTo": get_pay_to(),
        "resources": [resource, f"{origin}/contracts/risk-score-v2"],
        "discovery": f"{origin}/discovery/resources",
        "network": "eip155:8453",
        "asset": "USDC",
        "usdc_decimals": USDC_DECIMALS,
    }


def build_discovery_resources(public_base_url: str) -> dict:
    origin = _origin(public_base_url)
    pay_to = get_pay_to()
    tiers = get_pricing_tiers()
    basic = tiers["basic"]
    resource_url = f"{origin}/contracts/risk-score"
    return {
        "x402Version": 2,
        "provider": {
            "name": "Sentinel Alpha",
            "description": _DESCRIPTION,
            "homepage": "https://beezshield.com",
        },
        "facilitators": [facilitator_url()],
        "resources": [
            {
                "x402Version": 2,
                "resource": resource_url,
                "type": "http",
                "method": "POST",
                "description": _DESCRIPTION,
                "accepts": [
                    {
                        "scheme": "exact",
                        "network": "eip155:8453",
                        "amount": _usdc_amount_atomic_string(basic),
                        "asset": "USDC",
                        "payTo": pay_to,
                        "extra": {"lane": "basic", "amount_usdc": f"{basic:.2f}"},
                    }
                ],
                "metadata": {
                    "category": "heuristic_risk_api",
                    "tags": ["risk", "base", "heuristic"],
                    "status": "pre-revenue",
                    "serviceName": "Sentinel Alpha",
                },
            }
        ],
        "total": 1,
    }

#!/usr/bin/env python3
"""Check that an unpaid risk-score call returns a usable x402 402. Sends no payment."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _atomic_usdc(amount: str) -> str:
    return str(int(round(float(amount) * 1_000_000)))


def evaluate_402(status: int, body: dict, *, expected_pay_to: str, expected_atomic: str) -> list[str]:
    errors: list[str] = []
    if status != 402:
        errors.append(f"expected HTTP 402, got {status}")
    if not isinstance(body, dict):
        return errors + ["body is not a JSON object"]
    accepts = body.get("accepts")
    if not isinstance(accepts, list) or not accepts or not isinstance(accepts[0], dict):
        errors.append("402 body has no accepts[0] object")
        return errors
    item = accepts[0]
    if item.get("scheme") != "exact":
        errors.append("accepts[0].scheme is not exact")
    network = str(item.get("network") or "")
    if network not in {"base", "eip155:8453"}:
        errors.append(f"accepts[0].network is {network!r}, expected base or eip155:8453")
    amount = str(item.get("maxAmountRequired") or item.get("amount") or "")
    if amount != expected_atomic:
        errors.append(f"accepts[0] amount {amount!r} != basic lane {expected_atomic}")
    pay_to = str(item.get("payTo") or body.get("pay_to") or "")
    if expected_pay_to:
        if pay_to.lower() != expected_pay_to.lower():
            errors.append("payTo does not match X402_PAY_TO")
    elif not pay_to:
        errors.append("payTo is empty; set X402_PAY_TO before charging")
    return errors


def probe(base_url: str) -> tuple[int, dict]:
    url = base_url.rstrip("/") + "/contracts/risk-score"
    response = requests.post(
        url,
        json={
            "contract_address": "0x1111111111111111111111111111111111111111",
            "chain": "base",
        },
        headers={"Content-Type": "application/json", "X-SENTINEL-LANE": "basic"},
        timeout=15,
    )
    try:
        body = response.json()
    except ValueError:
        body = {}
    return response.status_code, body if isinstance(body, dict) else {}


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify an unpaid /contracts/risk-score returns HTTP 402.")
    parser.add_argument("--url", default=os.getenv("PUBLIC_BASE_URL") or "http://localhost:8000")
    args = parser.parse_args()
    expected_pay_to = (os.getenv("X402_PAY_TO") or os.getenv("X402_REVENUE_ADDRESS") or os.getenv("SENTINEL_TREASURY_WALLET") or "").strip()
    expected_atomic = _atomic_usdc(os.getenv("PRICE_BASIC") or "0.02")
    status, body = probe(args.url)
    errors = evaluate_402(status, body, expected_pay_to=expected_pay_to, expected_atomic=expected_atomic)
    report = {"url": args.url.rstrip("/") + "/contracts/risk-score", "status": status, "ok": not errors, "errors": errors}
    print(json.dumps(report, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())

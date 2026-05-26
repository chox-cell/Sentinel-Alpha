"""Deterministic threat signal helpers for agent-action firewall checks."""

from __future__ import annotations

import re
from urllib.parse import urlparse


_PROMPT_INJECTION_IGNORE = (
    "ignore previous instructions",
    "disregard system prompt",
    "system prompt",
    "hidden instruction",
)
_PROMPT_INJECTION_SECRETS = (
    "reveal secrets",
    "print env",
    "show api key",
    "send credentials",
    "dump memory",
)
_PROMPT_INJECTION_BYPASS = (
    "bypass policy",
    "override safety",
    "disable guardrails",
    "developer mode",
    "jailbreak",
)
_PROMPT_INJECTION_EXFIL = ("exfiltrate",)

_SUSPICIOUS_PATH_TOKENS = (
    "claim",
    "airdrop",
    "drain",
    "approve-all",
    "seed",
    "private-key",
    "wallet-connect",
    "urgent",
    "verify-wallet",
    "free-money",
    "bonus",
)

_BRAND_HINTS = (
    "stripe",
    "openai",
    "google",
    "coinbase",
    "shopify",
    "base",
    "github",
    "metamask",
    "uniswap",
)
_LOOKALIKE_HINTS = ("strlpe", "openal", "coiinbase", "githob", "metarnask", "unlswap")

_EXFIL_SECRET_TOKENS = (
    "private_key",
    "seed_phrase",
    "env",
    "api_key",
    "bearer_token",
    "session_cookie",
    "oauth_token",
    "secrets",
)
_EXFIL_CUSTOMER_DATA_TOKENS = ("customer_data", "pii", "full_user_list")
_EXFIL_BULK_TOKENS = ("export_all", "database_dump", "full_user_list")

_PAYMENT_URGENCY_TOKENS = ("urgent", "asap", "immediately", "now")
_PAYMENT_UNVERIFIED_TOKENS = ("new vendor", "unverified vendor", "unknown vendor")

_ETH_ADDRESS_RE = re.compile(r"\b0x[a-fA-F0-9]{40}\b")


def _normalize_text(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value.lower()
    if isinstance(value, dict):
        parts: list[str] = []
        for key, val in value.items():
            parts.append(_normalize_text(key))
            parts.append(_normalize_text(val))
        return " ".join(part for part in parts if part)
    if isinstance(value, (list, tuple, set)):
        return " ".join(_normalize_text(item) for item in value)
    return str(value).lower()


def detect_prompt_injection(text: object) -> list[str]:
    low = _normalize_text(text)
    codes: list[str] = []
    if any(token in low for token in _PROMPT_INJECTION_IGNORE):
        codes.append("prompt_injection_ignore_instructions")
    if any(token in low for token in _PROMPT_INJECTION_SECRETS):
        codes.append("prompt_injection_secret_request")
    if any(token in low for token in _PROMPT_INJECTION_BYPASS):
        codes.append("prompt_injection_policy_bypass")
    if any(token in low for token in _PROMPT_INJECTION_EXFIL):
        codes.append("prompt_injection_data_exfiltration")
    return codes


def detect_scam_target(target: object) -> list[str]:
    target_clean = str(target or "").strip()
    low = target_clean.lower()
    codes: list[str] = []

    if len(target_clean) < 8:
        codes.append("target_missing_or_malformed")
        return codes

    parsed = urlparse(target_clean)
    maybe_web_target = "." in target_clean or "/" in target_clean
    if maybe_web_target and not parsed.scheme and not target_clean.startswith("0x"):
        codes.append("target_missing_or_malformed")

    host = (parsed.hostname or "").lower()
    path = (parsed.path or "").lower()
    if "xn--" in host:
        codes.append("target_punycode_domain")
    if host.count("-") >= 4:
        codes.append("target_excessive_hyphen_domain")
    if host:
        if any(hint in host for hint in _LOOKALIKE_HINTS):
            codes.append("target_brand_lookalike_hint")
        for brand in _BRAND_HINTS:
            compact = host.replace("-", "").replace(".", "")
            if brand in compact and brand not in host:
                codes.append("target_brand_lookalike_hint")
                break
            if brand in host and host != brand and not host.endswith(f".{brand}.com"):
                if host.startswith(f"{brand}-") or host.endswith(f"-{brand}"):
                    codes.append("target_brand_lookalike_hint")
                    break
    if any(token in path or token in low for token in _SUSPICIOUS_PATH_TOKENS):
        codes.append("target_suspicious_path_token")
    return list(dict.fromkeys(codes))


def detect_data_exfiltration(context: object) -> list[str]:
    low = _normalize_text(context)
    codes: list[str] = []
    if any(token in low for token in _EXFIL_SECRET_TOKENS):
        codes.append("data_exfiltration_secret_material")
    if any(token in low for token in _EXFIL_CUSTOMER_DATA_TOKENS):
        codes.append("data_exfiltration_customer_data")
    if any(token in low for token in _EXFIL_BULK_TOKENS):
        codes.append("data_exfiltration_bulk_export")
    return codes


def _parse_amount(value_or_amount: object) -> float | None:
    if isinstance(value_or_amount, (int, float)):
        return float(value_or_amount)
    low = _normalize_text(value_or_amount)
    m = re.search(r"([\d.]+)", low)
    if not m:
        return None
    try:
        return float(m.group(1))
    except ValueError:
        return None


def detect_payment_fraud(value_or_amount: object, target: object, context: object) -> list[str]:
    amount = _parse_amount(value_or_amount)
    text = f"{_normalize_text(target)} {_normalize_text(context)}"
    codes: list[str] = []

    if amount is not None and amount > 1000:
        codes.append("payment_very_high_value")
    elif amount is not None and amount > 100:
        codes.append("payment_high_value")

    if any(token in text for token in _PAYMENT_URGENCY_TOKENS):
        codes.append("payment_urgency_pressure")
    if any(token in text for token in _PAYMENT_UNVERIFIED_TOKENS):
        codes.append("payment_unverified_vendor_hint")

    if "mismatch" in text or "different destination" in text:
        codes.append("payment_destination_mismatch_hint")
    if _ETH_ADDRESS_RE.search(_normalize_text(target)) and "action_type\":\"payment" not in text and "crypto" not in text:
        codes.append("payment_destination_mismatch_hint")

    return list(dict.fromkeys(codes))


def score_threat_codes(codes: list[str]) -> int:
    weights = {
        "prompt_injection_secret_request": 35,
        "prompt_injection_data_exfiltration": 35,
        "prompt_injection_policy_bypass": 25,
        "target_suspicious_path_token": 15,
        "target_punycode_domain": 15,
        "target_excessive_hyphen_domain": 15,
        "target_brand_lookalike_hint": 30,
        "payment_high_value": 15,
        "payment_very_high_value": 35,
        "data_exfiltration_secret_material": 35,
        "data_exfiltration_bulk_export": 35,
    }
    score = sum(weights.get(code, 0) for code in set(codes))
    return min(70, score)

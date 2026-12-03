import math
import os

_EVM_ADDRESS_RE_BODY = "0123456789abcdefABCDEF"
_PAY_TO_ENV_ORDER = ("X402_PAY_TO", "X402_REVENUE_ADDRESS", "SENTINEL_TREASURY_WALLET")
_PRICE_SPECS = (
    ("basic", "PRICE_BASIC", 0.02),
    ("executive", "PRICE_EXECUTIVE", 0.05),
    ("premium", "PRICE_PREMIUM", 0.10),
    ("priority", "PRICE_PRIORITY", 0.15),
    ("default", "X402_DEFAULT_PRICE_USDC", 0.05),
)


def _env_flag(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None or not str(raw).strip():
        return default
    return str(raw).strip().lower() in {"1", "true", "yes", "on"}


def is_valid_evm_address(value: str) -> bool:
    """True for a 20-byte hex address (``0x`` plus 40 hex characters)."""
    text = (value or "").strip()
    if not text.startswith("0x") or len(text) != 42:
        return False
    return all(ch in _EVM_ADDRESS_RE_BODY for ch in text[2:])


def resolve_pay_to() -> tuple[str, str]:
    """Return ``(address, env_var_name)``.

    Precedence is ``X402_PAY_TO``, then ``X402_REVENUE_ADDRESS``, then
    ``SENTINEL_TREASURY_WALLET``. The address is returned as configured; call
    :func:`is_valid_evm_address` before treating it as a payable receiver.
    """
    for name in _PAY_TO_ENV_ORDER:
        value = (os.getenv(name) or "").strip()
        if value:
            return value, name
    return "", ""


def get_pay_to() -> str:
    address, _source = resolve_pay_to()
    return address


def _read_price(name: str, default: float) -> tuple[float, str | None]:
    raw = os.getenv(name)
    if raw is None or not str(raw).strip():
        return default, None
    text = str(raw).strip()
    try:
        value = float(text)
    except (TypeError, ValueError):
        return default, f"{name} must be a positive number (got {text!r}); using {default} until it is fixed"
    if not math.isfinite(value) or value <= 0:
        return default, f"{name} must be greater than 0 (got {text!r}); using {default} until it is fixed"
    return value, None


def _build_pricing() -> tuple[dict, list[str]]:
    tiers: dict[str, float] = {}
    errors: list[str] = []
    for lane, env_name, default in _PRICE_SPECS:
        value, error = _read_price(env_name, default)
        tiers[lane] = value
        if error:
            errors.append(error)
    return tiers, errors


def _pricing_order_ok(pricing: dict) -> bool:
    basic = pricing["basic"]
    executive = pricing["executive"]
    premium = pricing["premium"]
    priority = pricing["priority"]
    default = pricing["default"]
    if any(v <= 0 or not math.isfinite(v) for v in (basic, executive, premium, priority, default)):
        return False
    return basic <= executive <= premium <= priority


def _is_cdp_key_configured() -> bool:
    key_name = (os.getenv("CDP_API_KEY_NAME") or "").strip()
    key_private = (os.getenv("CDP_API_KEY_PRIVATE_KEY") or "").strip()
    if key_name and key_private:
        return True

    key_id = (os.getenv("CDP_API_KEY_ID") or "").strip()
    key_secret = (os.getenv("CDP_API_KEY_SECRET") or "").strip()
    return bool(key_id and key_secret)


def get_payment_status() -> dict:
    payment_mode = (os.getenv("PAYMENT_MODE") or "demo").strip().lower() or "demo"
    if payment_mode != "real":
        payment_mode = "demo"
    x402_enabled = _env_flag("X402_ENABLED", default=False)
    onchain_verify = _env_flag("X402_ONCHAIN_VERIFY", default=False)
    cdp_project = (os.getenv("CDP_PROJECT_ID") or "").strip()
    pay_to, pay_to_source = resolve_pay_to()
    pay_to_valid = is_valid_evm_address(pay_to)
    network = (os.getenv("X402_NETWORK") or "base").strip().lower() or "base"
    pricing_tiers, pricing_errors = _build_pricing()
    order_ok = _pricing_order_ok(pricing_tiers)
    pricing_valid = order_ok and not pricing_errors

    cdp_project_configured = bool(cdp_project)
    cdp_api_key_configured = _is_cdp_key_configured()
    wallet_address_configured = bool(pay_to)
    real_payments_enabled = (
        payment_mode == "real"
        and cdp_project_configured
        and cdp_api_key_configured
        and pay_to_valid
        and pricing_valid
    )

    config_errors: list[str] = []
    payments_intended = payment_mode == "real" or x402_enabled
    if payments_intended:
        if not pay_to:
            config_errors.append(
                "Set X402_PAY_TO to the 0x address that should receive USDC "
                "(X402_REVENUE_ADDRESS and SENTINEL_TREASURY_WALLET are fallbacks)."
            )
        elif not pay_to_valid:
            config_errors.append(
                f"{pay_to_source} is not a valid EVM address. Expected 0x followed by 40 hex characters."
            )
        config_errors.extend(pricing_errors)
        if not order_ok:
            config_errors.append(
                "Lane prices must be greater than 0 and satisfy "
                "PRICE_BASIC <= PRICE_EXECUTIVE <= PRICE_PREMIUM <= PRICE_PRIORITY."
            )
        if onchain_verify and not (os.getenv("BASE_RPC_URL") or "").strip():
            config_errors.append("X402_ONCHAIN_VERIFY is true but BASE_RPC_URL is empty.")

    return {
        "payment_mode": payment_mode,
        "payment_method": "x402",
        "x402_enabled": x402_enabled,
        "cdp_project_configured": cdp_project_configured,
        "cdp_api_key_configured": cdp_api_key_configured,
        "wallet_address_configured": wallet_address_configured,
        "pay_to": pay_to,
        "pay_to_source": pay_to_source,
        "pay_to_valid": pay_to_valid,
        "network": network,
        "pricing_tiers": pricing_tiers,
        "pricing_errors": pricing_errors,
        "pricing_valid": pricing_valid,
        "config_errors": config_errors,
        "real_payments_enabled": real_payments_enabled,
    }


def get_pricing_tiers() -> dict:
    tiers, _errors = _build_pricing()
    return {
        "basic": tiers["basic"],
        "executive": tiers["executive"],
        "premium": tiers["premium"],
        "priority": tiers["priority"],
        "default": tiers["default"],
    }

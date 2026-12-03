import requests

from services.risk_service import service
from services.scanner_engine.buy_sell_sim import simulate_buy_sell

TOKEN = "0x1111111111111111111111111111111111111111"
PAIR = "0x" + "ab" * 20


def _encode(buy: int, sell: int, honeypot: bool) -> str:
    raw = buy.to_bytes(32, "big") + sell.to_bytes(32, "big") + (1 if honeypot else 0).to_bytes(32, "big")
    return "0x" + raw.hex()


def _transport(pair_result: str, probe_result: str | None = None, fail: bool = False):
    def transport(url, payload):
        if fail:
            raise requests.ConnectionError("down")
        data = payload["params"][0]["data"]
        if data.startswith("0xe6a43905"):
            return {"jsonrpc": "2.0", "id": 1, "result": pair_result}
        if data.startswith("0x5a7b8268"):
            return {"jsonrpc": "2.0", "id": 1, "result": probe_result}
        raise AssertionError(data[:12])

    return transport


def test_simulation_stays_unavailable_until_enabled(monkeypatch):
    monkeypatch.delenv("SENTINEL_HONEYPOT_SIM_ENABLED", raising=False)
    called = {"n": 0}

    def transport(url, payload):
        called["n"] += 1
        raise AssertionError("rpc")

    out = simulate_buy_sell(TOKEN, "base", transport=transport)
    assert out["status"] == "unavailable"
    assert out["reason"] == "disabled"
    assert out["honeypot"] is None
    assert out["buy_tax_bps"] is None
    assert out["sell_tax_bps"] is None
    assert called["n"] == 0


def test_rpc_failure_degrades(monkeypatch):
    monkeypatch.setenv("SENTINEL_HONEYPOT_SIM_ENABLED", "true")
    monkeypatch.setenv("BASE_RPC_URL", "http://fixture.invalid")
    out = simulate_buy_sell(TOKEN, "base", transport=_transport("0x0", fail=True))
    assert out["status"] == "error"
    assert out["honeypot"] is None
    assert out["buy_tax_bps"] is None


def test_missing_pool_is_not_a_honeypot(monkeypatch):
    monkeypatch.setenv("SENTINEL_HONEYPOT_SIM_ENABLED", "true")
    monkeypatch.setenv("BASE_RPC_URL", "http://fixture.invalid")
    out = simulate_buy_sell(TOKEN, "base", transport=_transport("0x" + "00" * 32))
    assert out["status"] == "no_pool"
    assert out["honeypot"] is None


def test_probe_returns_taxes_and_flag(monkeypatch):
    monkeypatch.setenv("SENTINEL_HONEYPOT_SIM_ENABLED", "true")
    monkeypatch.setenv("BASE_RPC_URL", "http://fixture.invalid")
    pair = "0x" + PAIR[2:].rjust(64, "0")
    out = simulate_buy_sell(
        TOKEN,
        "base",
        transport=_transport(pair, _encode(50, 100, False)),
    )
    assert out["status"] == "ok"
    assert out["buy_tax_bps"] == 50
    assert out["sell_tax_bps"] == 100
    assert out["honeypot"] is False


def test_high_sell_tax_sets_honeypot_flag(monkeypatch):
    monkeypatch.setenv("SENTINEL_HONEYPOT_SIM_ENABLED", "true")
    monkeypatch.setenv("BASE_RPC_URL", "http://fixture.invalid")
    pair = "0x" + PAIR[2:].rjust(64, "0")
    out = simulate_buy_sell(TOKEN, "base", transport=_transport(pair, _encode(0, 9500, True)))
    assert out["honeypot"] is True
    assert out["sell_tax_bps"] == 9500


def test_score_response_includes_probe_without_claiming_detection(monkeypatch):
    monkeypatch.setenv("SENTINEL_HONEYPOT_SIM_ENABLED", "true")
    monkeypatch.delenv("BASE_RPC_URL", raising=False)
    monkeypatch.setattr(service, "get_cache", lambda _key: None)
    monkeypatch.setattr(service, "set_cache", lambda *_a, **_k: None)

    class _Response:
        def raise_for_status(self):
            return None

        def json(self):
            data = self.payload["params"][0]["data"]
            if data.startswith("0xe6a43905"):
                return {"result": "0x" + PAIR[2:].rjust(64, "0")}
            return {"result": _encode(25, 40, False)}

        def __init__(self, payload):
            self.payload = payload

    def post(url, json, timeout, headers):
        return _Response(json)

    monkeypatch.setattr("services.scanner_engine.buy_sell_sim.requests.post", post)
    result = service.evaluate_contract(TOKEN, "base")
    block = result["meta"]["security_signals"]["erc20"]["buy_sell_simulation"]
    assert block["status"] == "ok"
    assert block["buy_tax_bps"] == 25
    assert block["sell_tax_bps"] == 40
    assert block["honeypot"] is False
    assert result["meta"]["security_signals"]["erc20"]["honeypot_simulation_available"] is True
    sim = result["meta"]["security_signals"]["simulation"]
    assert sim["buy_tax_bps"] == 25
    assert sim["honeypot"] is False
    assert "honeypot detected" not in " ".join(sim["notes"]).lower()

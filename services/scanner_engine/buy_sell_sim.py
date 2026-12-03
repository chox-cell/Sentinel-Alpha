"""Base Uniswap V2 buy/sell probe via eth_call.

The probe contract is not deployed. A public JSON-RPC node runs it with a
state override. No API key is required. If the RPC is down, the pool is
missing, or the call reverts unexpectedly, the result is unavailable and
honeypot stays null.
"""

from __future__ import annotations

import os
from typing import Any, Callable

import requests
from Crypto.Hash import keccak

# solc 0.8.28 --optimize --via-ir --bin-runtime of services/scanner_engine/BuySellProbe.sol
PROBE_RUNTIME = "0x60806040526004361015610011575f80fd5b5f3560e01c635a7b826814610024575f80fd5b34610094576080366003190112610094576004356001600160a01b0381168103610094576024356001600160a01b038116810361009457604435916001600160a01b03831683036100945760609261007f9260643592610139565b90604051928352602083015215156040820152f35b5f80fd5b90601f8019910116810190811067ffffffffffffffff8211176100ba57604052565b634e487b7160e01b5f52604160045260245ffd5b51906001600160701b038216820361009457565b90816020910312610094575180151581036100945790565b9190820391821161010757565b634e487b7160e01b5f52601160045260245ffd5b8115610125570490565b634e487b7160e01b5f52601260045260245ffd5b604051630240bc6b60e21b81525f948594938593909290916001600160a01b0383169190606082600481865afa8015610570575f925f91610616575b50604051630dfe168160e01b815295602087600481885afa968715610570575f976105c9575b506001600160a01b0390811696168614926101d591906001600160701b039085156105c057818316925b86156105b7575016905b8361066f565b9687156105a55760405163a9059cbb60e01b81526001600160a01b038681166004830152602482019390935291602091839160449183915f91165af1801561057057610588575b5080156105815785905b1561057b575f5b823b15610094576040519163022c0d9f60e01b835260048301526024820152306044820152608060648201525f60848201525f8160a48183865af180156105705761055b575b506040516370a0823160e01b815230600482015294602086602481875afa9586156104c2578596610527575b508515610514578086106104cd575b506040516370a0823160e01b81526004810182905291602083602481875afa9283156104c2579086918694610489575b5060405163a9059cbb60e01b81526001600160a01b039091166004820152602481019190915260208180604481015b038188885af1859181610458575b5061033157505050505050509061271090600190565b97959715610447576020906024604051809581936370a0823160e01b835260048301525afa91821561043c578392610408575b508082111561040057610376916100fa565b80156103f1578083116103a5575b50505061232883109182159261039957929190565b92915061232883101590565b826103b392939496506100fa565b9061271082029180830461271014901517156103dd5750906103d49161011b565b915f8080610384565b634e487b7160e01b81526011600452602490fd5b50505091509061271090600190565b505080610376565b9091506020813d602011610434575b8161042460209383610098565b810103126100945751905f610364565b3d9150610417565b6040513d85823e3d90fd5b505050505091509061271090600190565b61047b91925060203d602011610482575b6104738183610098565b8101906100e2565b905f61031b565b503d610469565b915092506020813d6020116104ba575b816104a660209383610098565b81010312610094575191859061030d6102de565b3d9150610499565b6040513d87823e3d90fd5b9096506104da85826100fa565b612710810290808204612710149015171561050057906104f99161011b565b955f6102ae565b634e487b7160e01b85526011600452602485fd5b5050505050505050612710908190600190565b9095506020813d602011610553575b8161054360209383610098565b810103126100945751945f61029f565b3d9150610536565b6105689194505f90610098565b5f925f610273565b6040513d5f823e3d90fd5b8561022d565b5f90610226565b6105a09060203d602011610482576104738183610098565b61021c565b505050505050505050505f905f905f90565b905016906101cf565b818116926101c5565b9096506020813d60201161060e575b816105e560209383610098565b810103126100945751906001600160a01b03821682036100945790956001600160701b0361019b565b3d91506105d8565b9250506060823d606011610667575b8161063260609383610098565b8101031261009457610643826100ce565b6040610651602085016100ce565b93015163ffffffff81160361009457915f610175565b3d9150610625565b8015908180156106e6575b80156106de575b6106d6576103e58102918183046103e514171561010757836103e5910202928184041481151715610107576103e88202918083046103e81490151715610107578101809111610107576106d39161011b565b90565b505050505f90565b508315610681565b50821561067a56fea264697066735822122019cebe5c4695b115e38e24eb4cde280211699b3d0d52a6a5fa936344d8bac6ea64736f6c634300081c0033"
PROBE_SELECTOR = "0x5a7b8268"
WETH_BASE = "0x4200000000000000000000000000000000000006"
# BaseSwap Uniswap V2 factory. getPair(WETH, USDC) resolves on public Base RPC.
V2_FACTORIES = ("0xFDa619b6d20975be80A10332cD39b9a4b0FAa8BB",)
PUBLIC_BASE_RPCS = (
    "https://mainnet.base.org",
    "https://base.publicnode.com",
    "https://1rpc.io/base",
)
SIM_ADDRESS = "0x0000000000000000000000000000000000005a10"
WETH_IN_WEI = 10**15  # 0.001 ETH quote size
_RPC_TIMEOUT = 8
_GET_PAIR = "0xe6a43905"


def _keccak(data: bytes) -> bytes:
    digest = keccak.new(digest_bits=256)
    digest.update(data)
    return digest.digest()


def _pad_addr(address: str) -> str:
    return address.lower().replace("0x", "").rjust(64, "0")


def _mapping_key(address: str, slot: int) -> str:
    raw = bytes.fromhex(_pad_addr(address)) + slot.to_bytes(32, "big")
    return "0x" + _keccak(raw).hex()


def _enabled() -> bool:
    return (os.getenv("SENTINEL_HONEYPOT_SIM_ENABLED") or "").strip().lower() in {"1", "true", "yes", "on"}


def _rpc_candidates() -> list[str]:
    configured = (os.getenv("BASE_RPC_URL") or "").strip()
    if configured:
        return [configured]
    return list(PUBLIC_BASE_RPCS)


def unavailable(reason: str, status: str = "unavailable") -> dict[str, Any]:
    return {
        "status": status,
        "honeypot": None,
        "buy_tax_bps": None,
        "sell_tax_bps": None,
        "reason": reason,
    }


def _post(url: str, payload: dict) -> dict:
    response = requests.post(
        url,
        json=payload,
        timeout=_RPC_TIMEOUT,
        headers={"Content-Type": "application/json", "User-Agent": "sentinel-alpha"},
    )
    response.raise_for_status()
    body = response.json()
    if not isinstance(body, dict):
        raise ValueError("rpc_body")
    if body.get("error"):
        raise ValueError("rpc_error")
    if "result" not in body:
        raise ValueError("rpc_result")
    return body


def _eth_call(url: str, tx: dict, state: dict | None, transport: Callable[[str, dict], dict]) -> str:
    payload = {"jsonrpc": "2.0", "id": 1, "method": "eth_call", "params": [tx, "latest"]}
    if state is not None:
        payload["params"].append(state)
    body = transport(url, payload)
    result = body.get("result")
    if not isinstance(result, str):
        raise ValueError("rpc_result")
    return result


def _decode_probe(result: str) -> tuple[int, int, bool]:
    raw = bytes.fromhex(result[2:] if result.startswith("0x") else result)
    if len(raw) < 96:
        raise ValueError("short_probe")
    buy = int.from_bytes(raw[0:32], "big")
    sell = int.from_bytes(raw[32:64], "big")
    flag = int.from_bytes(raw[64:96], "big") != 0
    return buy, sell, flag


def _find_pair(url: str, token: str, transport: Callable[[str, dict], dict]) -> str:
    token_word = _pad_addr(token)
    weth_word = _pad_addr(WETH_BASE)
    for factory in V2_FACTORIES:
        data = _GET_PAIR + weth_word + token_word
        result = _eth_call(url, {"to": factory, "data": data}, None, transport)
        if not result or result == "0x" or len(result) < 42:
            continue
        pair = "0x" + result[-40:]
        if int(pair, 16) == 0:
            continue
        return pair
    return ""


def simulate_buy_sell(token: str, chain: str = "base", *, transport: Callable[[str, dict], dict] | None = None) -> dict[str, Any]:
    """Return buy/sell tax in basis points and a honeypot flag.

    ``honeypot`` is true only when the probe sells into the pool and the
    transfer fails or either tax is at least 90 percent. A missing pool or a
    dead RPC leaves the flag null.
    """
    normalized = (token or "").strip().lower()
    if not normalized.startswith("0x") or len(normalized) != 42:
        return unavailable("invalid_address")
    if (chain or "base").strip().lower() != "base":
        return unavailable("unsupported_chain")
    if not _enabled():
        return unavailable("disabled")

    caller = transport or _post
    urls = _rpc_candidates()
    last_reason = "rpc_unavailable"
    for url in urls:
        try:
            pair = _find_pair(url, normalized, caller)
        except (requests.RequestException, ValueError, OSError):
            last_reason = "rpc_unavailable"
            continue
        if not pair:
            return unavailable("no_v2_weth_pool", status="no_pool")
        weth_key = _mapping_key(SIM_ADDRESS, 3)
        state = {
            SIM_ADDRESS: {"code": PROBE_RUNTIME},
            WETH_BASE: {"stateDiff": {weth_key: "0x" + (WETH_IN_WEI * 2).to_bytes(32, "big").hex()}},
        }
        data = (
            PROBE_SELECTOR
            + _pad_addr(pair)
            + _pad_addr(normalized)
            + _pad_addr(WETH_BASE)
            + WETH_IN_WEI.to_bytes(32, "big").hex()
        )
        try:
            result = _eth_call(url, {"to": SIM_ADDRESS, "data": data}, state, caller)
            buy, sell, flag = _decode_probe(result)
        except (requests.RequestException, ValueError, OSError):
            last_reason = "probe_failed"
            continue
        return {
            "status": "ok",
            "honeypot": flag,
            "buy_tax_bps": buy,
            "sell_tax_bps": sell,
            "reason": "v2_weth_pool_eth_call",
        }
    return unavailable(last_reason, status="error")

# Agent Action Precheck x402 resource

## Purpose

Generic **x402-paid** precheck for agent, tool, payment, and data actions — separate from the x402scan-registered contract risk-score resource.

| Surface | Path | Registration / discovery |
| --- | --- | --- |
| **x402scan (v1, unchanged)** | `POST /contracts/risk-score` | x402 v1 body-first `402`; no `PAYMENT-REQUIRED` |
| **Bazaar / Agentic.Market (v2)** | `POST /agent-actions/precheck` | x402 v2 + `PAYMENT-REQUIRED` + `extensions.bazaar` |

Related strategy: `docs/00_project/BEEZSHIELD_AGENT_CONTROL_PLANE.md`.

## Request (JSON body)

```json
{
  "agent_id": "optional string",
  "action_type": "tool_call|payment|contract_call|data_purchase|model_call",
  "target": "string",
  "chain": "base",
  "amount_usdc": 0.0,
  "metadata": {}
}
```

- **`action_type`** (required): one of `tool_call`, `payment`, `contract_call`, `data_purchase`, `model_call`.
- **`target`** (required): opaque target string (URL, tool id, contract address, purchase id, etc.).
- **`chain`** (required, default `base`): chain context for evaluation.
- **`agent_id`**, **`amount_usdc`**, **`metadata`**: optional.

## Response (paid path)

```json
{
  "decision": "allow|review|block",
  "risk_score": 0,
  "sentinel_reason": {
    "policy_version": "sentinel-policy-v0",
    "reason_codes": [],
    "checked": [],
    "not_checked": [],
    "requires_human_approval": false
  }
}
```

When `action_type` is `contract_call` and `target` is a valid `0x` address, scoring may delegate to the existing contract risk engine (same family as risk-score, not a duplicate x402scan registration).

## Pricing

- **Lane:** `basic` (default via `X-SENTINEL-LANE` or implicit).
- **Price:** **0.02 USDC** on Base (smallest existing paid lane; no new 0.01 tier).
- **Demo:** `PAYMENT-SIGNATURE: demo` when `PAYMENT_MODE=demo`.

## Discovery

| Document | Contents |
| --- | --- |
| `/openapi.json` | **POST `/contracts/risk-score` only** (x402scan; unchanged) |
| `/openapi.bazaar.json` | POST `/contracts/risk-score-v2` **and** POST `/agent-actions/precheck` |

Unpaid POST to `/agent-actions/precheck` returns **HTTP 402** with:

- `x402Version`: **2**
- **`PAYMENT-REQUIRED`** header (matches body)
- **`extensions.bazaar`**: `toolName` `beezshield_agent_action_precheck`

## Claim boundaries

**Allowed**

- Separate Bazaar-compatible resource for generic agent/tool/payment precheck.
- Pre-execution **policy assistance** with Sentinel Reason envelope fields.
- Pricing and x402 discovery facts as implemented.

**Forbidden**

- This is **not a security guarantee** or “safe to execute” certification.
- This is **not execution-quality proof** or post-trade profitability proof.
- This is **not official AgentKit** integration, **not official Coinbase** partnership, and **not a Base partnership** claim.
- Replacing or migrating x402scan off `/contracts/risk-score` without explicit re-registration.

## Integration notes

- Use **`/agent-actions/precheck`** for control-plane pre-checks; keep **`/contracts/risk-score`** for contract-focused x402scan flows.
- Human approval may be indicated via `sentinel_reason.requires_human_approval`; this is advisory only.

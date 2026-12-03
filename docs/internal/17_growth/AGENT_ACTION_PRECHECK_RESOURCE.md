# Agent Action Precheck v0 (x402 resource)

## Purpose

**x402-paid** precheck for autonomous agent actions — payments, API calls, tool calls, data purchases, contract calls, asset transfers, and workflows — separate from the x402scan-registered contract risk-score resource.

| Surface | Path | Registration / discovery |
| --- | --- | --- |
| **x402scan (v1, unchanged)** | `POST /contracts/risk-score` | x402 v1 body-first `402`; no `PAYMENT-REQUIRED` |
| **Bazaar / Agentic.Market (v2)** | `POST /agent-actions/precheck` | x402 v2 + `PAYMENT-REQUIRED` + `extensions.bazaar` |

## Request (JSON body)

```json
{
  "action_type": "api_call",
  "target": "https://api.example.com/v1/agents/run",
  "chain_or_runtime": "base",
  "value_or_amount": "25 USDC",
  "context": {},
  "agent_id": "optional"
}
```

- **`action_type`** (required): `payment` | `contract_call` | `api_call` | `tool_call` | `data_purchase` | `workflow_execution` | `asset_transfer`
- **`target`** (required): API URL, tool id, workflow id, contract ref, asset target, etc.
- **`chain_or_runtime`** (optional, default `base`): chain or runtime label (`base`, `ethereum`, `aws-lambda`, `temporal`, …)
- **`value_or_amount`** (optional): numeric or mixed string (`$50`, `25 USDC`, `100 API credits`)
- **`context`** (optional): non-secret metadata object

**Legacy aliases (accepted):** `chain` → `chain_or_runtime`; `amount_usdc` → `value_or_amount`; `metadata` → `context`.

## Deterministic signals (v0)

| Signal | Description |
| --- | --- |
| `base_action_risk` | Per `action_type` base score |
| `value_amount_risk` | Parsed amount tiers (>10 / >50 / >100) |
| `target_missing_or_malformed` | Short targets; non-URL `api_call` targets |
| `external_vendor_api_risk` | `api_call`, `data_purchase`, `workflow_execution` |
| `contract_like_target` | Contract/asset paths; live engine when `0x` address |
| `workflow_data_sensitivity` | `data_purchase`, `workflow_execution` |

## Response (paid path)

```json
{
  "decision": "allow|review|block",
  "risk_score": 0,
  "reason_codes": [],
  "checked": [],
  "not_checked": [],
  "recommended_next_step": "Request $50 Trust Receipt Pilot",
  "sentinel_reason": {
    "policy_version": "sentinel-policy-v0",
    "reason_codes": [],
    "checked": [],
    "not_checked": [],
    "requires_human_approval": false
  }
}
```

When `target` is a valid `0x` address on `contract_call` or `asset_transfer`, scoring may incorporate the contract risk engine (same family as `/contracts/risk-score`, not a duplicate x402scan registration).

## Pricing

- **Lane:** `basic` (default)
- **Price:** **0.02 USDC** on Base
- **Demo:** `PAYMENT-SIGNATURE: demo` when `PAYMENT_MODE=demo`

## Discovery

| Document | Contents |
| --- | --- |
| `/openapi.json` | **POST `/contracts/risk-score` only** (x402scan; unchanged) |
| `/openapi.bazaar.json` | POST `/contracts/risk-score-v2` **and** POST `/agent-actions/precheck` |

## Claim boundaries

**Allowed**

- Pre-execution policy assistance with explicit `checked` / `not_checked` lists
- Separate Bazaar resource for agent-action precheck

**Forbidden**

- **Not a security guarantee**
- **Not execution-quality proof**
- **Not legal/regulatory approval**
- **No official partnership or integration claims** (AgentKit, Coinbase, x402 ecosystems, vendors)
- Replacing x402scan v1 registration on `/contracts/risk-score`

## Integration notes

- Use **`/agent-actions/precheck`** for generic agent actions; use **`/contracts/risk-score`** for x402scan contract scoring.
- `recommended_next_step` is advisory copy for paid Trust Receipt pilots.

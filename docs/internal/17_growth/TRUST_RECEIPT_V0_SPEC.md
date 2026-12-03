# BeezShield Trust Receipt v0 — specification

**Status:** documentation + redacted sample fixture only (paid-pilot artifact). **Not** a live public API guarantee, security certification, or execution-quality proof.

## 1) Purpose

Trust Receipt v0 is a **buyer-grade, redacted packet** summarizing one **AgentKit-style + Sentinel** pre-execution gate for a **small paid pilot**. It lets a buyer verify *what was checked*, *what was excluded*, and *how policy classified the proposed action* — without exposing secrets, env values, wallet material, or raw transaction internals.

## 2) Scope (v0)

| In scope | Out of scope |
| --- | --- |
| One redacted run summary per pilot | Warehouse analytics, SLA, or revenue guarantees |
| Hashed / categorical fields only | Raw contract addresses, calldata, private keys |
| Sentinel `allow` / `review` / `block` + `risk_score` | Honeypot/MEV prevention claims |
| x402 **payment lane** label (e.g. `basic`) | Full payment signatures or treasury secrets |
| Optional **hash/ref** to AgentKit outcome | Full tx trace, logs, or mempool detail |

## 3) Packet fields

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `receipt_version` | string | yes | Constant: `trust-receipt-v0` |
| `receipt_id` | string | yes | Opaque pilot delivery id (UUID or deterministic pilot id) |
| `pilot_only` | boolean | yes | `true` for v0 paid-pilot artifacts |
| `secrets_excluded` | boolean | yes | Must be `true`; documents redaction policy applied |
| `proposed_action` | string | yes | Human-readable action class (e.g. `contract_risk_precheck_before_agentkit_step`) |
| `normalized_args_hash` | string (hex) | yes | SHA-256 over canonical JSON of **non-secret** args (chain, action kind, hashed identifiers — no raw secrets) |
| `sentinel_decision` | enum | yes | `allow` \| `review` \| `block` |
| `risk_score` | number | yes | Sentinel score at decision time (0–100 scale in pilot) |
| `policy_version` | string | yes | e.g. `sentinel-policy-v0` |
| `decision_timestamp` | string (ISO-8601 UTC) | yes | When Sentinel decision was recorded |
| `checked_signals` | string[] | yes | Signal **categories** evaluated (names only) |
| `not_checked` | string[] | yes | Explicit non-claims / limits of the run |
| `agentkit_result_hash_or_tx_ref` | string | yes | **Hash or opaque ref only** — not raw tx body, calldata, or wallet addresses |
| `payment_lane` | string | yes | x402 lane used for the pilot call (e.g. `basic`) |
| `release_refund_cure_rule` | string | yes | Pilot commercial cure text (delivery/refund boundary) |
| `disclaimer` | string | yes | Must state: not a security guarantee; not execution-quality proof |
| `linking_refs` | object | no | Optional cross-surface refs (`action_ref`, `sentinel_decision_ref`, `payment_decision_link_ref`) — hashes only |
| `reputation_axis` | object | no | Optional backward-looking reputation (e.g. AURA); see §3.3 |
| `post_execution_trail` | object | no | Optional post-execution signed trail (e.g. Mycelium Trails); see §3.3 |
| `threat_codes` | string[] | no | Optional deterministic threat signal codes (prompt/scam/exfil/payment heuristics) |
| `firewall_checked` | string[] | no | Optional deterministic firewall checks executed |
| `firewall_not_checked` | string[] | no | Optional explicit firewall non-claims |
| `prompt_injection_signals` | string[] | no | Optional prompt-injection detector outputs |
| `scam_target_signals` | string[] | no | Optional scam-target detector outputs |
| `data_exfiltration_signals` | string[] | no | Optional exfiltration detector outputs |
| `payment_fraud_signals` | string[] | no | Optional payment-risk detector outputs |
| `risk_packs` | object | no | Optional vertical pack envelope (`commerce`, `crypto`, `finance`) |
| `commerce_signals` | string[] | no | Optional commerce-pack signal codes |
| `crypto_signals` | string[] | no | Optional crypto/onchain-pack signal codes |
| `finance_signals` | string[] | no | Optional finance/payment-pack signal codes |
| `pack_not_checked` | string[] | no | Explicit limits of vertical pack analysis |
| `pack_summary` | string | no | Human-readable pack summary (policy assistance only) |
| `action_ref` | string | no | Cross-layer immutable action reference (reference-only) |
| `post_action_ref` | string | no | Optional reference to post-action event record |
| `quality_verdict_ref` | string | no | Optional reference to separate quality-verdict event |
| `sample_only` | boolean | no | `true` on public fixtures |

### 3.3) Layer composition (binder — does not replace other protocols)

Trust Receipt v0 is a **binder** across independent layers. It **does not** replace Mycelium Trails, AURA, AgentKit, or Sentinel runtime.

| Layer | Role | Receipt field |
| --- | --- | --- |
| **AURA** (optional) | Backward-looking reputation | `reputation_axis` |
| **Sentinel** | Forward-looking pre-execution risk | `sentinel_decision`, `risk_score`, `checked_signals` |
| **AgentKit-style execution** | Tool/tx step (buyer-controlled) | `agentkit_result_hash_or_tx_ref` |
| **Mycelium Trails** | Post-execution signed trail | `post_execution_trail` |
| **BeezShield Trust Receipt** | Cross-layer refs + boundaries | whole packet |

#### `reputation_axis` (optional)

```json
{
  "status": "not_used_in_this_packet",
  "provider": "aura",
  "verdict": "unknown",
  "dimensions_ref": "aura:dimensions:placeholder",
  "unavailable_behavior": "unknown"
}
```

- `provider`: reputation source id (e.g. `aura`)
- `verdict`: provider verdict when present, else `unknown`
- `dimensions_ref`: opaque ref to dimension set — not raw reputation dump
- `unavailable_behavior`: must be `"unknown"` when provider unavailable

#### `post_execution_trail` (optional)

Mycelium Trails-style records include `{agent_id, action, payment_hash, claims, timestamp, Ed25519 signature}` on-chain/off-chain — **not** duplicated in full here.

```json
{
  "provider": "mycelium_trails",
  "trail_ref": "trail_ref:<opaque>",
  "signature_scheme": "ed25519",
  "onchain_record_ref": "anchor_ref:<opaque_or_null>",
  "claims_hash": "claims_hash:<sha256>"
}
```

- `provider`: `"mycelium_trails"` \| `"other"`
- `trail_ref`: opaque trail id — **not** full trail body
- `signature_scheme`: e.g. `ed25519`
- `onchain_record_ref`: optional anchor ref — **not** full tx internals
- `claims_hash`: hash of redacted claims object

**Forbidden:** claiming Trust Receipt **is** the Mycelium trail or **replaces** Mycelium/AURA protocols.

### 3.1) `normalized_args_hash` canonicalization

Hash input MUST be JSON with **sorted keys**, UTF-8, no whitespace:

```json
{
  "action_kind": "contract_risk_precheck",
  "chain": "base",
  "contract_identifier_hash": "<sha256 of lowercased address or opaque id>",
  "pilot_run_id": "<opaque pilot id>"
}
```

Never include: API keys, bearer tokens, `X402-PAYMENT` payloads, private keys, seed phrases, `.env` values, or full request bodies.

### 3.2) `agentkit_result_hash_or_tx_ref`

Allowed forms:

- `exec_ref:<sha256>` — hash of redacted execution summary JSON
- `tx_ref:<tx_hash_prefix_only>` — **only** if buyer already has chain context; never include calldata, from/to wallet labels, or internal revert data in the receipt packet

Forbidden in v0 packets: log blobs, RPC debug traces, signed tx hex.

## 4) API shape (pilot v0 — proposed)

v0 **delivers JSON files** to paid-pilot buyers. Endpoints below are the **target contract** for a later implementation; they are **not** claimed as live on `api.beezshield.com` until separately verified.

### 4.1) Issue (operator / post-run)

```http
POST /pilot/trust-receipt/v0/issue
Content-Type: application/json
Authorization: <pilot operator credential — not documented here>
```

**Request (redacted inputs only):**

```json
{
  "pilot_run_id": "pilot-2026-05-19-demo-001",
  "proposed_action": "contract_risk_precheck_before_agentkit_step",
  "normalized_args": {
    "action_kind": "contract_risk_precheck",
    "chain": "base",
    "contract_identifier_hash": "b569321de72d0af89c2fb48a484de3fc9343f31600ae1f3e13d633cb48cbf816"
  },
  "sentinel_response_ref": "<internal — not returned to buyer>",
  "agentkit_result_ref": "<hash-only ref>",
  "payment_lane": "basic"
}
```

**Response `201`:** full Trust Receipt v0 packet (same schema as fixture).

### 4.2) Fetch (buyer)

```http
GET /pilot/trust-receipt/v0/{receipt_id}
```

**Response `200`:** Trust Receipt v0 JSON. **404** if unknown or expired pilot id.

### 4.3) Public sample (documentation)

```http
GET /pilot/trust-receipt/v0/sample
```

Returns the redacted fixture at `docs/internal/17_growth/fixtures/trust_receipt_v0.redacted.sample.json` shape — **not** a real buyer run.

## 5) Privacy and redaction rules

- `secrets_excluded` MUST be `true` on every issued receipt.
- No `.env`, treasury private keys, or facilitator credentials.
- No raw `contract_address`; use `contract_identifier_hash` inside args hash only.
- No payment signatures, JWTs, or session cookies.
- `checked_signals` / `not_checked` are **labels**, not raw provider JSON.

## 6) Claim discipline

**Allowed**

- “Trust Receipt v0 summarizes one redacted Sentinel + AgentKit-style pilot run.”
- “Receipt is policy assistance metadata, not proof of safe execution.”
- “Receipt may **reference** optional Mycelium Trails post-execution evidence and AURA reputation as external layers.”

**Forbidden**

- Security guarantee, audit certification, or “safe to execute” claim
- Official AgentKit / Coinbase / Mycelium / AURA partnership, integration, or endorsement
- Claiming Trust Receipt **replaces** Mycelium Trails or AURA
- Honeypot detected, MEV prevented, or execution-quality proof
- Listing Agentic.Market or x402scan as endorsement

### Firewall signal boundaries (optional fields)

- Firewall signal fields are deterministic policy assistance outputs.
- They are **not proof of fraud**, **not proof of safety**, and **not legal determination**.
- They are **not full malware analysis** and do not replace live sandboxing.

### Vertical risk pack boundaries (optional fields)

- `risk_packs` / `commerce_signals` / `crypto_signals` / `finance_signals` are deterministic policy signals only.
- They are **not proof of fraud**, **not proof of safety**, and **not compliance approval**.
- `pack_not_checked` must be preserved when issuing receipts that cite pack outputs.

### Action reference boundaries (optional refs)

- `action_ref`, `post_action_ref`, and `quality_verdict_ref` are **references only**, not scoring claims.
- `quality_verdict_ref` points to a **separate event** (its own rubric/version/timestamp).
- A quality verdict event does **not** rewrite the original `action_ref`; action references remain immutable.

## 7) Related artifacts

| Artifact | Path |
| --- | --- |
| Redacted sample JSON | `docs/internal/17_growth/fixtures/trust_receipt_v0.redacted.sample.json` |
| Paid pilot pack | `docs/internal/17_growth/TRUST_RECEIPT_PILOT_PACK.md` |
| AgentKit demo output (separate) | `examples/agentkit-sentinel-provider/examples/sample-output.json` |
| Decision receipt boundary | `docs/internal/16_launch/SENTINEL_DECISION_RECEIPT.md` |

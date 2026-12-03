# BeezShield Agent Action Control Plane

**Status:** strategy / roadmap (documentation only). **Not** a live product SLA or security certification.

## 1) Vision

BeezShield is building an **Agent Action Control Plane** for AI agents that **spend money**, **call tools**, and **execute onchain actions**.

The control plane sits **before and around** autonomous execution: policy input, payment context, risk decisions, and attestable receipts — without replacing the agent runtime, wallet, or exchange.

**Doctrine:** BeezShield builds guardians, not traders. Agents verify, score, explain, block, review, and attest before autonomous execution.

---

## 2) Core primitives

| Primitive | Role |
| --- | --- |
| **Sentinel Reason Envelope** | Structured pre-execution risk output: decision (`allow` / `review` / `block`), score, checked vs not-checked signals, policy version, and timestamps. Machine-readable input to agent policy — not a guarantee of safe execution. |
| **Trust Receipt** | Redacted post-run binder: links proposed action, **Sentinel Reason Envelope** summary, optional payment/post-execution refs (e.g. Mycelium-style trails). JSON + Markdown deliverable for pilots and audits. |
| **Agent Policy Firewall** | Future enforcement layer: maps **Sentinel Reason Envelope** + org policy to allow/review/block before tool or contract calls. Roadmap — not live as a hosted firewall product today. |
| **Payment Guardrail** | x402-gated spend context: lane-priced USDC challenges on Base, explicit settlement in client/SDK, manual pilot checkout where applicable. Surfaces payment boundaries; does not auto-settle or escrow buyer funds. |
| **Control Room** | Future operator surface: view decisions, receipts, payment proofs, and policy exceptions across agent runs. Roadmap — not a live dashboard today. |

**Composition (target architecture):**

```text
[Agent intent / tool call]
        ↓
[Payment Guardrail — x402 lane context]
        ↓
[Sentinel Reason Envelope — forward-looking risk]
        ↓
[Agent Policy Firewall — org policy enforcement]  (roadmap)
        ↓
[Execution — buyer-controlled AgentKit-style / wallet]
        ↓
[Trust Receipt — binder + optional external trail refs]
        ↓
[Control Room — operator review]  (roadmap)
```

---

## 3) Today vs roadmap

### Today (live or shipped in-repo)

| Capability | State | Notes |
| --- | --- | --- |
| **x402 risk-score API** | Live | `POST /contracts/risk-score` on Base; pre-execution policy assistance |
| **Bazaar v2** | Validator passed; not marketplace-listed | `POST /contracts/risk-score-v2`; Agentic.Market validator pass; search not verified |
| **Trust Receipt Pilot checkout v0** | Website + docs | Manual USDC on Base; intake + **Trust Receipt** deliverable; see `TRUST_RECEIPT_CHECKOUT_V0.md` |
| **Sentinel Reason Envelope** (concept) | Partially reflected in API JSON | Risk score + decision fields; full envelope schema evolution on roadmap |
| **Trust Receipt v0** | Spec + pilot pack | `TRUST_RECEIPT_V0_SPEC.md`; sample fixtures; no public receipt mint API yet |

### Next (near-term)

| Capability | Target |
| --- | --- |
| **Trust Receipt issue/fetch API** | Operator-minted receipt `issue` + buyer `fetch` by `receipt_id`; redacted JSON; auth and rate limits; **no** automated fulfillment on payment alone |

### Later (control plane maturity)

| Capability | Target |
| --- | --- |
| **Agent Policy Firewall** | Hosted or embeddable policy gate wired to **Sentinel Reason Envelope** |
| **Control Room** | Operator UI for decisions, receipts, payment proofs, and exception workflow |
| **Payment Guardrail** expansion | Deeper lane analytics, treasury reconciliation hooks (still no false auto-settlement claims) |

---

## 4) Claim boundaries

**Allowed**

- “BeezShield provides an **Agent Action Control Plane** roadmap for agents that spend, call tools, and execute actions.”
- “**Sentinel Reason Envelope** and **Trust Receipt** document pre-execution risk and redacted run boundaries.”
- “**Payment Guardrail** uses x402 USDC lanes on Base for API access; pilot checkout is manual verification.”

**Forbidden (unless independently verified)**

- **Not a security guarantee** — no “safe to execute,” audit certification, or assured protection outcomes
- **Not execution-quality proof** — no profitability, MEV prevention, or honeypot-detected claims from receipt or risk JSON alone
- **Not official AgentKit / Coinbase / Base partnership** — AgentKit-style examples and directory listings are discoverability or reference patterns only
- **Not live Agent Policy Firewall or Control Room** until explicitly shipped and documented as live
- **Not automated Trust Receipt delivery** on payment without operator verification (checkout v0)

---

## 5) Related docs

- `SENTINEL_ALPHA_ROADMAP_TRACKER.md` — SSOT roadmap status
- `TRUST_RECEIPT_V0_SPEC.md` — Trust Receipt schema
- `TRUST_RECEIPT_CHECKOUT_V0.md` — pilot checkout v0
- `TRUST_RECEIPT_PILOT_PACK.md` — pilot fulfillment
- `FIRST_REVENUE_PLAYBOOK.md` — paid pilot workflow
- `CLAIMS_LEDGER.md` — investor-safe claim rows

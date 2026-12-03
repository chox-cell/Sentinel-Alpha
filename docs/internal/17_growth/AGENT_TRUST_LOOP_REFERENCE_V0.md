# Agent Trust Loop Reference v0

**Status:** composability research (documentation only). **Not** a verified integration, industry standard, security guarantee, or partnership claim.

## 1) Purpose

Give buyers and builders a **30-second mental model** of how independent trust layers can compose around one agent action — before paid pilot or API spend.

This v0 reference is a **condensed loop map**. It extends the longer pattern in `AGENT_TRUST_LOOP_REFERENCE.md` without asserting shipped joint wiring.

## 2) Reference loop (v0)

```text
[AURA — optional reputation axis]
        ↓ (context only; does not authorize spend)
[Sentinel — pre-execution decision]
        ↓
[Nobulex-style canonical receipt binding — placeholder]
        ↓
[AgentKit-style execution layer]
        ↓
[Mycelium-style post-action trail]
        ↓
[BeezShield Trust Receipt v0 — packaging / buyer packet]
```

Each box is an **independent evidence path**. Cross-links use hashes/refs (`action_ref`, `sentinel_decision_ref`, `payment_hash`, `receipt_id`) — not merged attestation.

## 3) Layer responsibilities

| Layer | Role in v0 | v0 posture |
| --- | --- | --- |
| **AURA** (optional reputation axis) | Backward-looking reputation / trust context for an agent or operator | Optional; may be `not_used_in_this_packet` in Trust Receipt v0 |
| **Sentinel / BeezShield** | Pre-execution **allow / review / block** policy assistance | Live API path exists for contract risk-score; agent-action precheck is a separate x402 resource |
| **Nobulex-style canonical receipt binding** | Placeholder for a **canonical, hash-linked receipt spine** that binds pre-decision → payment → execution refs | **Research placeholder only** — no Nobulex partnership, no live binding service claimed |
| **AgentKit-style execution layer** | Tool/tx step after policy permits | Local demo + buyer-controlled execution; not an official AgentKit provider |
| **Mycelium-style post-action trail** | Post-execution signed accountability record | External community draft alignment only; not a Sentinel dependency |
| **Trust Receipt v0 packaging** | Redacted buyer packet summarizing checked / not-checked boundaries | Paid-pilot artifact spec in `TRUST_RECEIPT_V0_SPEC.md` |

## 4) Trust Receipt v0 packaging

Trust Receipt v0 is the **buyer-facing binder** at the end of the loop:

- Carries `sentinel_decision`, `risk_score`, `checked_signals`, `not_checked`
- May include optional `reputation_axis` (AURA) and `post_execution_trail` (Mycelium-style)
- May reserve a slot for **canonical binding ref** (Nobulex-style placeholder) in future packets — not required in v0 pilots

See `docs/internal/17_growth/TRUST_RECEIPT_V0_SPEC.md` for field-level rules.

## 5) Field alignment (minimum cross-links)

| Field | Owner layer | Purpose |
| --- | --- | --- |
| `action_ref` | shared | Deterministic cross-surface key |
| `sentinel_decision_ref` | Sentinel | Pre-decision receipt hash |
| `payment_decision_link_ref` | x402 bridge (optional) | Links policy context to payment authorization |
| `payment_hash` | payment / settlement | Settlement or authorization reference |
| `canonical_binding_ref` | Nobulex-style placeholder | Future canonical spine hash — **not live in v0** |
| `receipt_id` | Trust Receipt v0 | Pilot delivery id |

## 5.1) Action Reference Boundary

`action_ref` is **reference-only** and treated as **immutable** once issued for an action event.

- Deterministic derivation pattern (external reference): `action_ref = SHA-256(JCS(agent_id + action_type + scope + timestamp))`
- BeezShield uses this as a reconstruction link across layers; Trust Receipt v0 does not claim ownership of this pattern.
- Canonical external references:
  - `giskard09/argentum-core/docs/spec/action-ref.md` (v1.0)
  - `giskard09/argentum-core/examples/conformance/`

Quality verdicts are modeled as a **separate event** with their own reference, rubric, version, and timestamp.

- A quality verdict reference does **not** rewrite or mutate the original `action_ref`.
- Trust Receipt v0 links `action_ref`, `post_action_ref`, and `quality_verdict_ref` as references for reconstruction only.
- This remains **composability research only** and not a statement of formal standard adoption or conformance.

## 6) Roadmap classification

Listed in `SENTINEL_ALPHA_ROADMAP_TRACKER.md` as:

- **v13.x Agent Trust Loop Reference v0** — composability research map (AURA / Sentinel / Nobulex-style binding placeholder / AgentKit-style / Mycelium-style / Trust Receipt v0); **not verified integration**

## 7) Claim boundaries (required)

**Allowed**

- Reference architecture and composability research for buyer conversations
- “Sentinel provides pre-execution decision support” where backed by live API/docs
- “Trust Receipt v0 packages redacted pilot evidence with explicit not-checked limits”

**Forbidden**

- **No official partnership** (AgentKit, Coinbase, x402, Mycelium, AURA, Nobulex, or any named ecosystem)
- **No endorsement** of third-party products or builders
- **No standard claim** — this is not an industry-standard protocol or certified framework
- **No security guarantee** — allow/review/block is policy assistance only
- **No verified integration claim** — loop layers are not jointly shipped or attested by BeezShield

## 8) Related documents

| Document | Relationship |
| --- | --- |
| `AGENT_TRUST_LOOP_REFERENCE.md` | Full pattern (ATCP, x402, Mycelium section, fixtures) |
| `TRUST_RECEIPT_V0_SPEC.md` | Trust Receipt v0 field spec |
| `COMPOSABILITY_REFERENCE_DRAFT.md` | Temporal boundaries + audit independence |
| `BEEZSHIELD_AGENT_CONTROL_PLANE.md` | Product control-plane strategy (roadmap) |

# Community outreach copy blocks (claim-safe)

Use these as **starting points** for GitHub issues, forum comments, or maintainer questions. **Not** partnership pitches.

Every block includes: no partnership claim · no official integration claim · artifact link · specific technical question · no hype-only language.

---

## 1) x402scan — logo / listing metadata

**Artifact:** https://beezshield.com/registry/x402scan.html · API `POST https://api.beezshield.com/contracts/risk-score`

**Question:** What field or upload controls the server logo/icon on x402scan after registration?

**Copy:**

> Hi — BeezShield registered `POST https://api.beezshield.com/contracts/risk-score` on x402scan (directory listing only, not a partnership claim). Our listing shows the default icon. Public logo: https://beezshield.com/brand/beezshield-logo.svg · proof copy: https://beezshield.com/registry/x402scan.html  
> **Question:** Which metadata field should we set so the listing displays our logo? Do you read `og:image` from a URL, require PNG dimensions, or accept a field in the x402 discovery JSON?

**Boundaries:** Not an official x402scan partner. Not an endorsement. Pre-execution policy assistance only — not a security guarantee.

---

## 2) Coinbase AgentKit — pre-action policy example

**Artifact:** https://beezshield.com/check.html · `POST /agent-actions/precheck` (x402) · npm `@beezshield/sentinel`

**Question:** Where would a pre-execution allow/review/block gate fit in AgentKit action flows before tool or contract steps?

**Copy:**

> Sharing a **reference pattern** (not an official AgentKit integration): browser preview at https://beezshield.com/check.html and paid precheck `POST https://api.beezshield.com/agent-actions/precheck` (x402, Base USDC). Returns `decision`, `checked[]`, `not_checked[]` for one proposed agent action.  
> **Question:** For teams using AgentKit, is there a recommended hook point to call an external policy check before `contract_call` / tool execution — without implying Coinbase endorsement?

**Boundaries:** AgentKit-style example only. No official provider claim. Not guaranteed protection.

---

## 3) Mycelium / Argentum — `action_ref` + Trust Receipt

**Artifact:** `docs/internal/17_growth/AGENT_TRUST_LOOP_REFERENCE.md` · Trust Receipt v0 spec

**Question:** Can `action_ref` align across Sentinel pre-check, payment hash, and post-action trail without merging attestation layers?

**Copy:**

> Documenting composability only (no partnership): Sentinel pre-execution decision → optional payment context → execution → Mycelium Trails-style post-action record, bound in Trust Receipt v0. Community draft reference: https://github.com/giskard09/argentum-core/blob/feat/mycelium-trails/docs/MYCELIUM_TRAILS_REFERENCE.md  
> **Question:** Is `SHA-256(agent_id:action_type:scope:timestamp)` acceptable as a shared `action_ref` across pre and post layers for audit packets?

**Boundaries:** Documentation-only alignment. Not official Mycelium integration. Not a security guarantee.

---

## 4) AURA — optional reputation axis

**Artifact:** `docs/internal/17_growth/TRUST_RECEIPT_V0_SPEC.md` (`reputation_axis` optional field)

**Question:** How should backward-looking reputation attach to a forward-looking precheck without implying AURA endorses Sentinel?

**Copy:**

> Trust Receipt v0 can include optional `reputation_axis` (e.g. AURA) separate from Sentinel pre-execution `risk_score`. Example packet: `docs/internal/17_growth/fixtures/trust_receipt_v0.redacted.sample.json`  
> **Question:** For builders using AURA, what is the minimal safe field shape to cite reputation context in a receipt without claiming official AURA ↔ BeezShield integration?

**Boundaries:** Optional axis only. Not official AURA partnership. Reputation context ≠ authorization to execute.

---

## 5) Agentic.Market — indexing follow-up

**Artifact:** Validator pass screenshot `docs/internal/17_growth/evidence/agentic-market-validate-v2-http-shape-pass-2026-05-19.png` · `POST /contracts/risk-score-v2`

**Question:** After validator “Implementation Looks Correct”, what triggers public search listing — first paid verify/settle, indexer delay, or additional metadata?

**Copy:**

> BeezShield v2 Bazaar endpoint `POST https://api.beezshield.com/contracts/risk-score-v2` passes Agentic.Market validator (production `62c0b1f`). Search https://agentic.market/?q=beezshield returns **0 results** — we are **not** claiming to be listed.  
> **Question:** Does Bazaar indexing require a first successful verify+settle payment on the resource, and is there a logo/metadata field we should add under `extensions.bazaar.info` (we publish `provider`, `homepage`, `logo` URLs)?

**Boundaries:** `validator_passed_not_listed` only. No Agentic.Market partnership. No listing URL until search shows BeezShield.

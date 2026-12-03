# x402scan registration evidence (public-safe)

**Recorded:** 2026-05-16  
**Directory:** [x402scan.com](https://x402scan.com) — `/resources/register`  
**Status:** registered (marketplace listing only)

## Registered resource

| Field | Value |
| --- | --- |
| **URL** | `https://api.beezshield.com/contracts/risk-score` |
| **Path** | `/contracts/risk-score` |
| **Visible title** | BeezShield \| Pre-execution decision engine for agents |
| **UI result** | Registration Complete — Successfully registered 1 of 1 resources |

## What this proves

- BeezShield Sentinel Alpha appears on **x402scan** as a **discoverable, payable x402-style resource** pointing at the live risk-score API path.
- Manual registration workflow completed after in-repo API compatibility work (discovery **402**, OpenAPI **POST-only**, pure v1 challenge body, body-first without v1 **`PAYMENT-REQUIRED`** header).
- Builders browsing x402scan can find a **pre-execution risk decision** endpoint with **x402-gated API posture** on **Base** (basic lane documented as **0.02 USDC** in product materials).

## What this does not prove

- **Official x402 integration** or protocol certification
- **x402 partnership**, **endorsement**, or **x402scan partner** status
- **Security guarantee** (no security guarantee from this listing), honeypot detection, MEV prevention, or prompt-injection prevention
- **Full production security coverage** or trading/arbitrage capability
- **Automated settlement success** (builders handle payment flow explicitly)
- Validation of every future x402scan probe or third-party crawler behavior

## Bazaar / Agentic.Market (separate v2 path)

- x402scan registration remains on **`POST /contracts/risk-score`** (v1 body-first).
- Bazaar/Agentic.Market discovery uses **`POST /contracts/risk-score-v2`** (x402 v2 + `extensions.bazaar`) — see `docs/internal/17_growth/BAZAAR_V2_COMPATIBILITY_PLAN.md`.
- Agentic.Market is **not listed** until validator passes on the v2 URL.

## Follow-up actions

1. Create BeezShield logo pack — see `docs/internal/17_growth/BEEZSHIELD_BRAND_LOGO_BRIEF.md`
2. Add public docs / curl examples for unpaid **402** and paid **POST** flows
3. Submit **Agentic.Market** (not submitted)
4. Submit **Pay.sh** (not submitted)
5. Submit **Ampersend Discover** (`app.ampersend.ai/discover`) (not submitted)

## Public-safe copy

**Short**

> BeezShield Sentinel Alpha is now discoverable on x402scan as a payable pre-execution risk decision API for agents on Base.

**Long**

> **Sentinel Alpha** (BeezShield) is a **pre-execution risk decision layer** for autonomous agents interacting with onchain contracts and assets. The **`/contracts/risk-score`** API uses an **x402-gated API posture** on **Base** (basic lane **0.02 USDC** in product documentation). Builders supply payment/settlement explicitly; the SDK does not perform automatic x402 settlement. This listing is **directory discoverability only** — **not** a security guarantee, **not** official x402 integration, and **not** a partnership or endorsement by x402scan or the x402 ecosystem. BeezShield builds **guardians, not traders**.

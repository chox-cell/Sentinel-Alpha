# Get listed

Indexers find a paid route from a live 402 and from a discovery document. This service publishes both. Nothing here submits a form or sends a payment.

## What the process serves

After deploy, with `PUBLIC_BASE_URL` set:

- `GET /.well-known/x402` — version 1 resource list plus the facilitator URL and `payTo`
- `GET /discovery/resources` — a Bazaar-style catalog entry for `POST /contracts/risk-score` at the basic-lane price
- `POST /contracts/risk-score` with no payment header — HTTP 402 whose `accepts[0]` is the authoritative price and receiver

`python scripts/verify_x402_402.py --url https://YOUR_HOST` checks the 402. It does not pay.

The static copy in `apps/website/.well-known/x402.json` is the same shape for the website host. The API document is the one that follows the env you set.

## CDP Bazaar

Coinbase’s Bazaar catalogs a route after the CDP facilitator **settles** a payment for it. Verify alone does not index the route. There is no separate registration form.

1. Set `X402_FACILITATOR_URL=https://api.cdp.coinbase.com/platform/v2/x402` (or the facilitator you actually use).
2. Set `X402_PAY_TO`, `X402_NETWORK=base`, and `PRICE_BASIC` (0.02 USDC unless you change it).
3. Confirm `/.well-known/x402` and `/discovery/resources` show that address and amount.
4. From a wallet you control, pay the basic lane once through that facilitator so the settlement includes the resource URL. This repository does not do that step.

Buyers then read `GET https://api.cdp.coinbase.com/platform/v2/x402/discovery/resources`. A resource with no settlement in 30 days drops out of the catalog.

## x402scan

x402scan reads `openapi.json` (`x-payment-info` is already on `POST /contracts/risk-score`) and `/.well-known/x402`. The live 402 wins if the static file and the server disagree. Point the scanner at the host only after `verify_x402_402.py` passes.

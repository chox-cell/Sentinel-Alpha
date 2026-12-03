# Sentinel Alpha

Sentinel Alpha is a BeezShield HTTP API that returns a pre-execution risk decision for an EVM contract address. Callers are bots and other agents. The decision is a heuristic score for a policy hook. It is not a guarantee that a contract is safe, and it is not a live exploit or honeypot proof.

Status: **pre-revenue**. The public site `https://beezshield.com` and the API host `https://api.beezshield.com` did not answer during the sale-readiness check (the connection timed out). A review of those hosts reported Cloudflare error 522, which means the proxy could not reach an origin. Treat the live demo as down until someone redeploys it. Default settings do not charge callers.

License: MIT. Copyright (c) 2026 Amine Khodja. See `LICENSE`.

## What it does

`POST /contracts/risk-score` accepts a contract address and a chain (Base is the implemented path) and returns:

- `score`
- `confidence`
- `action`
- `emergency_signal`
- `attestation`

The scorer, in `services/scanner_engine/`, does the following:

- Normalizes the address and chain.
- Optionally reads bytecode with `eth_getCode` when `SENTINEL_CHAIN_READ_ENABLED=true` and `BASE_RPC_URL` is set. That switch is off by default.
- Runs local bytecode checks (size, `delegatecall`, `selfdestruct`, a small set of selector candidates).
- Applies ERC-20, NFT, and proxy/admin heuristics. With chain reads and source lookups off, those heuristics stay in a fallback mode.
- Caches the decision in Redis when Redis is reachable. If Redis is down, the API still scores and skips the cache.

`POST /contracts/risk-score-v2` is the same score behind an x402 v2 discovery body. `POST /agent-action/precheck` is a separate, rule-based check for an agent action payload.

## What it does not do

- It does not simulate buys, sells, or calls. The simulation boundary ships disabled.
- It does not watch the mempool or block MEV.
- It does not prove honeypots, and it does not promise that an `ALLOW` action is safe.
- It does not settle x402 authorizations by itself. See [Payments](#payments-x402).
- QuickNode webhooks, ABI/source providers, and ERC-8004 signing are off unless you set them.

Product name: Sentinel Alpha. Umbrella brand: BeezShield. The names Mycelium Engine and Sentinel Cells are internal module names. Do not rename them.

## Architecture

```text
client / bot
    -> FastAPI (apps/api/main.py)
        -> x402 gate (services/x402) when payments are enabled
        -> risk service (services/risk_service)
            -> scanner heuristics (services/scanner_engine)
            -> Redis cache (services/cache) optional
        -> attestation object (services/attestation_layer)
    -> optional QuickNode webhook (apps/webhooks/quicknode.py)
```

Static marketing pages live in `apps/website/`. Python and TypeScript clients live in `sdk/python/` and `sdk/typescript/`. An npm package skeleton is `packages/sentinel-sdk` (`@beezshield/sentinel`). Background workers under `workers/` are local loops (outcome notes, phi state, dead-letter replay), not a required part of the API process.

A longer module map is in `docs/03_architecture/`. Historical planning notes, outreach, and investor drafts are in `docs/internal/` and are not a description of what the code does today.

## Run locally

One command, from the repository root (API on port 8000, Redis on port 6379):

```bash
docker compose up --build
```

Then:

```bash
curl -sS http://localhost:8000/health
```

`docker-compose.yml` starts Redis and the API. Copy `.env.example` to `.env` only when you want to override the defaults. Compose does not require that file. Never commit `.env`.

Without Docker:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn apps.api.main:app --host 0.0.0.0 --port 8000
```

Install test dependencies and run the suite:

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

Redis is optional for that process. Set `REDIS_HOST` if it is not on `localhost`. A refused connection becomes a cache miss; scoring still runs.

Demo mode is the default (`PAYMENT_MODE=demo`, `X402_ENABLED=false`). A demo call needs `PAYMENT-SIGNATURE: demo`:

```bash
curl -sS -X POST http://localhost:8000/contracts/risk-score \
  -H 'Content-Type: application/json' \
  -H 'PAYMENT-SIGNATURE: demo' \
  -d '{"contract_address":"0x1111111111111111111111111111111111111111","chain":"base","context":{}}'
```

An unpaid call returns 402. In demo mode that challenge is for discovery clients. The example transaction hashes below are placeholders, not payments.

```bash
curl -sS -X POST "${PUBLIC_BASE_URL:-http://localhost:8000}/contracts/risk-score" \
  -H 'Content-Type: application/json' \
  -H 'X-SENTINEL-LANE: basic' \
  -H 'X402-PAYMENT: tx:0xaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa' \
  -d '{"contract_address":"0x1111111111111111111111111111111111111111","chain":"base","context":{}}'
```

### Python SDK

```python
import os

from sdk.python.client import SentinelAlphaClient

client = SentinelAlphaClient(
    base_url=os.environ.get("PUBLIC_BASE_URL", "http://localhost:8000"),
    payment_header="tx:0xaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
)

result = client.scan("0x1111111111111111111111111111111111111111", chain="base")
print(result)
```

Lane-aware call: `client.scan("0x...", chain="base", lane="priority")`.

### TypeScript SDK

```ts
import { SentinelAlphaClient } from "./sdk/typescript/client";

const client = new SentinelAlphaClient(
  process.env.PUBLIC_BASE_URL ?? "http://localhost:8000",
  "tx:0xaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
);

const result = await client.scan("0x1111111111111111111111111111111111111111", "base");
console.log(result);
```

`client.scan("0x...", "base", "priority")` selects a lane.

There is a static demo page at `apps/website/demo.html`. It is a fixture, not evidence of a live deployment. Illustrative rows, labeled as demo samples, are in `data/demo-risk-feed.json`.

## Buy/sell simulation

Set `SENTINEL_HONEYPOT_SIM_ENABLED=true` to probe a token against a Uniswap V2 WETH pool on Base with `eth_call`. No API key. If `BASE_RPC_URL` is empty, the probe uses `https://mainnet.base.org`. The response fields are `buy_tax_bps`, `sell_tax_bps`, and `honeypot` (`true`, `false`, or `null`). A missing pool or a dead RPC leaves `honeypot` null. A true flag means the simulated sell failed or a tax was at least 90 percent. It is not proof the token is or is not a honeypot.

## Deploy

`DEPLOY.md` is the one-command path (`docker compose up --build -d`) plus Fly, Railway, Render, and a VPS. `docs/X402_LISTING.md` is how indexers find the 402. `python scripts/verify_x402_402.py --url http://localhost:8000` checks the challenge and does not pay.

## Deploy hosts

The API is a long-running ASGI process (`uvicorn apps.api.main:app`) plus Redis. It is not a Cloudflare Worker. Set `PUBLIC_BASE_URL` to the HTTPS origin callers will use. Put the variables from `.env.example` in the host's secret store. Never bake `.env` into an image.

- **Fly.io.** From a Fly account: `fly launch` (Dockerfile at the repo root), attach Redis or point `REDIS_HOST` at Upstash, then `fly secrets set` for `X402_PAY_TO` and any RPC URL. Confirm `https://<app>.fly.dev/health`.
- **Render.** New Web Service, environment Docker, add a Render Redis instance, set `REDIS_HOST` from that instance, and set the same env vars.
- **Railway.** New project from this repo, add the Redis plugin, set `REDIS_HOST` to the plugin host, and set the env vars. The Dockerfile is the start path.
- **A VPS you already have.** `infra/deploy/systemd/sentinel-alpha.service` and `infra/deploy/nginx/sentinel-alpha.conf` are samples (working directory `/opt/sentinel-alpha`, listen on `127.0.0.1:8000`). Install Redis on the host or point `REDIS_HOST` at one. Run `python3 scripts/production_env_check.py` before exposing the port.
- **Cloudflare Tunnel.** Run `cloudflared` on the machine that serves the API and route the hostname to `http://127.0.0.1:8000`. Cloudflare returns 522 when the proxy cannot reach that origin. A tunnel or a healthy origin process has to be up before the orange-cloud DNS record will serve traffic. Point `api.beezshield.com` at the tunnel only after `/health` answers on the origin.

This repository does not deploy itself. Redeploy, DNS, and TLS are owner steps. See `HANDOVER.md`.

## Payments (x402)

Payment method: x402. Network: Base (`eip155:8453`). Asset: USDC.

Default lane prices, overridable with `PRICE_BASIC`, `PRICE_EXECUTIVE`, `PRICE_PREMIUM`, `PRICE_PRIORITY`:

- `basic`: `0.02`
- `executive`: `0.05`
- `premium`: `0.10`
- `priority`: `0.15`

The receiver is `X402_PAY_TO` (fallback `X402_REVENUE_ADDRESS`, then `SENTINEL_TREASURY_WALLET`). It must be a `0x` address with 40 hex characters. Empty or malformed values are reported on `GET /health` and `GET /internal/x402/status` as `config_errors` when `PAYMENT_MODE=real` or `X402_ENABLED=true`.

Turning payments on, checking that config, and sending one small USDC transfer yourself is documented in `docs/X402_PAYMENTS.md`. Do not enable mock verification in production. This tree does not contain a funded key and it does not send a test payment.

`python3 scripts/public_smoke_test.py` calls `PUBLIC_BASE_URL`. It fails while `https://api.beezshield.com` is down.

## Identity and discovery files

These files are listing metadata checked into the repo. They are not a live uptime probe.

- `agentic-market.json`
- `marketplace-submission.json`
- `identity-manifest.json`

The identity code default is a local stub, `did:sentinel-alpha:local` (local DID active in the process, not a published DID document). The manifests record an ERC-8004 registration on Base, and the project is registered on 8004scan only as far as that public page goes. Agent ID: `45967`. URL: `https://8004scan.io/agents/base/45967`. Confirm that page before you rely on it. `marketplace-submission.json` uses the tagline "Heuristic pre-execution risk API for bots and agents" and sets `real_payment_verified` to false. Older notes under `docs/internal/` may still say "execution fidelity". Do not paste those into a listing.

Intended public URLs, currently down as noted above:

- Website: `https://beezshield.com` (demo page path `/demo.html`)
- API: `https://api.beezshield.com/contracts/risk-score`
- ERC-8004: `https://8004scan.io/agents/base/45967`

Integration write-ups that are safe to hand to a builder are `docs/14_distribution/API_QUICKSTART.md`, `docs/14_distribution/BOT_INTEGRATION_GUIDE.md`, and `docs/14_distribution/SDK_QUICKSTART.md`.

## Tests

GitHub Actions (`.github/workflows/test.yml`) installs `requirements-dev.txt` and runs `pytest` on Ubuntu with Python 3.12. No Redis service is required; tests stub the cache.

## More for an acquirer

`HANDOVER.md` lists components, env vars, accounts to transfer, limitations, and a short roadmap.

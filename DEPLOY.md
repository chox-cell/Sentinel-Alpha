# Deploy

One command on a machine with Docker:

```bash
cp .env.example .env
docker compose up --build -d
curl -sS http://localhost:8000/health
python scripts/verify_x402_402.py --url http://localhost:8000
```

`/health` returns `ok: true` plus the x402 config check. The verify script sends no payment. It expects HTTP 402 from `POST /contracts/risk-score` and checks the basic-lane amount.

Edit `.env` before you charge anyone. Compose passes that file into the API container when it exists. `REDIS_HOST=redis` in the compose file overrides a localhost value.

## Env vars to set

| Variable | Value |
| --- | --- |
| `X402_PAY_TO` | Your `0x` address (40 hex characters). This is the USDC receiver. |
| `X402_NETWORK` | `base` |
| `X402_FACILITATOR_URL` | `https://api.cdp.coinbase.com/platform/v2/x402` unless you use another facilitator. Published in discovery metadata. This process does not send a payment to it. |
| `PRICE_BASIC` | `0.02` (USDC). Also set `PRICE_EXECUTIVE=0.05`, `PRICE_PREMIUM=0.10`, `PRICE_PRIORITY=0.15` if you keep the default ladder. |
| `PAYMENT_MODE` | `real` when you want non-demo calls rejected without a payment header |
| `X402_ENABLED` | `true` together with `PAYMENT_MODE=real` |
| `PUBLIC_BASE_URL` | `https://your-host` with no trailing path |
| `BASE_RPC_URL` | `https://mainnet.base.org` (public, no key) if you verify receipts or run the buy/sell probe |
| `X402_ONCHAIN_VERIFY` | `true` only when you want a Base USDC receipt check |
| `SENTINEL_HONEYPOT_SIM_ENABLED` | `true` to run the Uniswap V2 buy/sell probe |

`GET /health` must show `pay_to_valid: true`, `pricing_valid: true`, and `config_errors: []` before you treat the endpoint as payable.

The smallest test payment is the basic lane: **0.02 USDC** on Base (chain id 8453) to `X402_PAY_TO`. Do that yourself after the 402 check passes. See `docs/X402_PAYMENTS.md`.

## Fly.io

```bash
fly launch --no-deploy
fly secrets set X402_PAY_TO=0xYOUR40HEX X402_NETWORK=base \
  X402_FACILITATOR_URL=https://api.cdp.coinbase.com/platform/v2/x402 \
  PRICE_BASIC=0.02 PRICE_EXECUTIVE=0.05 PRICE_PREMIUM=0.10 PRICE_PRIORITY=0.15 \
  PAYMENT_MODE=real X402_ENABLED=true PUBLIC_BASE_URL=https://YOUR_APP.fly.dev \
  BASE_RPC_URL=https://mainnet.base.org X402_ONCHAIN_VERIFY=true
fly deploy
```

Add a Redis app or set `REDIS_HOST` to one you already run. The image is the repo `Dockerfile`. Then `python scripts/verify_x402_402.py --url https://YOUR_APP.fly.dev`.

## Railway or Render

Create a web service from this repo using the Dockerfile, add a Redis plugin, and set the same variables. Point `REDIS_HOST` at the plugin. Open `/health`, then run the 402 script against the public URL.

## VPS

`docker compose up --build -d` is enough. Put Caddy or the sample nginx config in `infra/deploy/nginx/` in front of port 8000, or use a Cloudflare tunnel to `http://127.0.0.1:8000`. A 522 means the proxy cannot reach that process.

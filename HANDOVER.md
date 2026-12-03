# Handover

This is the note for someone taking over Sentinel Alpha (BeezShield). It matches the code in this repository. It is not a revenue claim.

The product is a FastAPI service that scores an EVM contract with local heuristics and can gate that score behind an x402-style HTTP 402 challenge on Base USDC. It is pre-revenue until a receiver address is configured and a payer actually sends USDC. The checked-in demo hosts were not serving traffic at handover time.

License stays MIT, copyright Amine Khodja (`LICENSE`).

## Components

| Path | Role |
| --- | --- |
| `apps/api/main.py` | HTTP API. `POST /contracts/risk-score` is the paid/demo scoring route. `GET /health` reports x402 config errors. |
| `services/scanner_engine/` | Heuristic scorer: bytecode patterns, ERC-20 / NFT / proxy signals, optional `eth_getCode`. Simulation and mempool modules default off. |
| `services/risk_service/service.py` | Wraps the scorer, attestation, and Redis cache. |
| `services/x402/` | 402 challenge bodies, lane prices, tx-hash check, optional Base receipt check, replay log, settlement log. |
| `services/cache/redis_client.py` | Redis cache. `REDIS_HOST` (default `localhost`). Connection failures are cache misses. |
| `services/attestation_layer/` | Attestation object. Real HMAC signing only if you set the attestation key env vars. |
| `services/identity/` | Local DID stub unless ERC-8004 env vars are set. |
| `apps/webhooks/quicknode.py` | Optional QuickNode webhook. Dry-run unless you configure it. |
| `apps/website/` | Static site, including `demo.html` and `risk-feed.html`. |
| `sdk/python/`, `sdk/typescript/` | Small HTTP clients. |
| `packages/sentinel-sdk/` | npm package `@beezshield/sentinel` (build with its own `npm` scripts; not published by this repo automatically). |
| `workers/` | Optional local loops: outcome verifier, phi updater, DLQ replay. Not required to serve the API. |
| `infra/deploy/` | Sample systemd unit and nginx site for a VPS. |
| `docs/03_architecture/`, `docs/12_runbooks/`, `docs/14_distribution/` | Operator and builder docs. |
| `docs/internal/` | Old strategy, outreach, investor, and prompt notes. Kept on purpose. Do not quote them as current behavior. |
| `docs/X402_PAYMENTS.md` | How to enable a receiver and verify one USDC payment yourself. |

Data that is not a database: replay and settlement append to `logs/*.jsonl` on the API host (gitignored). There is a SQL sketch under `db/` for a future risk-history store; the API does not require Postgres.

## Environment

`.env.example` is the template. `.env` is gitignored. Do not commit secrets. The API loads the repo-root `.env` with override when the process starts.

Payment and revenue:

| Variable | Purpose |
| --- | --- |
| `PAYMENT_MODE` | `demo` (default) or `real`. |
| `X402_ENABLED` | `true` required before real-mode calls are accepted. Default `false`. |
| `X402_PAY_TO` | USDC receiver. `0x` + 40 hex chars. Highest priority. |
| `X402_REVENUE_ADDRESS` | Fallback receiver. |
| `SENTINEL_TREASURY_WALLET` | Second fallback receiver. |
| `PRICE_BASIC`, `PRICE_EXECUTIVE`, `PRICE_PREMIUM`, `PRICE_PRIORITY` | Lane prices in USDC. Defaults `0.02`, `0.05`, `0.10`, `0.15`. |
| `X402_DEFAULT_PRICE_USDC` | Default tier used in status. Default `0.05`. |
| `X402_NETWORK` | `base`. |
| `X402_ONCHAIN_VERIFY` | `true` checks a Base USDC transfer receipt. Default `false`. |
| `X402_MOCK_ONCHAIN_VERIFY` | Must stay `false` on any public host. |
| `BASE_RPC_URL` | HTTPS Base JSON-RPC. Required for on-chain verify and for optional bytecode reads. Do not commit a provider URL that embeds a key. |
| `PUBLIC_BASE_URL` | HTTPS origin embedded in x402 `resource` fields. |
| `CDP_PROJECT_ID`, `CDP_API_KEY_NAME`, `CDP_API_KEY_PRIVATE_KEY` | Optional Coinbase CDP pair. Aliases: `CDP_API_KEY_ID`, `CDP_API_KEY_SECRET`. Not required for the receipt check. The status flag `real_payments_enabled` stays false until they are set, even if the receipt path can succeed. |
| `PAYMENT_DEMO_SIGNATURE` | Demo header value. Default `demo`. |

Cache and process:

| Variable | Purpose |
| --- | --- |
| `APP_ENV` | Reported by `/health`. |
| `REDIS_HOST`, `REDIS_PORT`, `REDIS_DB` | Cache. Compose sets `REDIS_HOST=redis`. |
| `RATE_LIMIT_ENABLED`, `RATE_LIMIT_PER_MINUTE` | In-process per-IP limit. Default off. |

Chain read and providers (all optional, default off):

`SENTINEL_CHAIN_READ_ENABLED`, `SENTINEL_ABI_SOURCE_PROVIDER_ENABLED`, `SENTINEL_ABI_SOURCE_PROVIDER_NAME`, `SENTINEL_ABI_SOURCE_PROVIDER_TIMEOUT_MS`, `BASESCAN_API_KEY`, `ETHERSCAN_API_KEY`, `SOURCIFY_ENABLED`, `BLOCKSCOUT_BASE_URL`.

Identity and webhooks (optional):

`SENTINEL_IDENTITY_MODE`, `SENTINEL_AGENT_DID`, `SENTINEL_ERC8004_CONTRACT_ADDRESS`, `ERC8004_ENABLED`, `ERC8004_REGISTRY_ADDRESS`, `ERC8004_AGENT_ID`, `SENTINEL_ATTESTATION_PRIVATE_KEY`, `SENTINEL_ATTESTATION_PUBLIC_KEY`, `QUICKNODE_DRY_RUN`, `QUICKNODE_WEBHOOK_URL`, `QUICKNODE_WEBHOOK_SECRET`, `QUICKNODE_CHAIN`, `QUICKNODE_WEBHOOK_ID`, `QUICKNODE_TEMPLATE_ID`, `QUICKNODE_SIGNATURE_REQUIRED`.

Validate a paid config with `GET /internal/x402/status` and `python3 scripts/print_real_payment_readiness.py`. `config_errors` must be empty before you call the endpoint payable.

## Accounts, names, and domains to transfer

Nothing in git is enough to operate the public host. The seller has to hand these over out of band. Private keys must move through a channel you both accept, not through this repository.

- **GitHub** `chox-cell/Sentinel-Alpha`. Transfer the repo or add the buyer as owner. Remote hosting of issues and the existing git tags (including `v1.5.0`) comes with it.
- **Domain** `beezshield.com` and the host `api.beezshield.com`. DNS is in front of Cloudflare (522 was reported when the origin was unreachable; a later check from the readiness environment timed out with no HTTP response). Transfer the registrar and the Cloudflare account, or replace DNS with the buyer's own proxy.
- **Origin server.** systemd samples assume `/opt/sentinel-alpha`. The repo does not name the VPS provider. Get the host login, or discard it and redeploy with Docker (Fly, Render, Railway, or another VPS). Redis, if any, is on that host or a separate instance.
- **TLS and tunnel.** If a Cloudflare Tunnel or origin certificate exists, transfer that `cloudflared` credential. Otherwise create a new one after `/health` answers.
- **Receiver wallet.** `marketplace-submission.json` records treasury `0x3cf9C2E55485fF8DAFfb59c84a0fa7c03bDbAeaf`. That string is a public address, not a key. The private key is not in the repo. Transfer it only if the buyer should receive USDC at that address. Otherwise set a new `X402_PAY_TO` and update the listing files.
- **ERC-8004 agent 45967** on Base, linked from the manifests as `https://8004scan.io/agents/base/45967`. The wallet that owns the registration must be transferred or the agent re-registered. Confirm the page still resolves; this handover does not re-check it on chain.
- **Coinbase CDP** project, if one was created for the CDP env vars. Rotate the API key after transfer.
- **QuickNode** account, if a webhook was pointed at the API.
- **Basescan / Etherscan** API keys, if any were issued. They are not stored in git.
- **npm** `@beezshield/sentinel`, if the package was published. The repo only contains the package sources.
- **Email** `security@your-domain.example` in `SECURITY.md` is a placeholder. Replace it and publish a real contact.

## Known limitations

- Heuristic bytecode and token checks only. No default simulation, no mempool, no honeypot proof.
- x402 here is a 402 challenge plus an optional USDC receipt check for `tx:0x…`. It does not run a facilitator that pulls an EIP-3009 authorization.
- With `X402_ONCHAIN_VERIFY=false`, any well-formed hash is treated as an unverified payment. Do not count that as revenue.
- `real_payments_enabled` still expects CDP project and key fields even though the receipt verifier does not call CDP.
- Public demo and API hosts are down until redeployed. README claims must stay aligned with that.
- Listing JSON and `apps/website/` now describe a heuristic risk API and set `real_payment_verified` to false. Older drafts under `docs/14_distribution/` and `docs/internal/` may still say "execution fidelity" or that a production payment was verified. Do not paste those into a new listing.
- `docs/internal/` tests assert on historical prose. Moving the files kept those tests, and it did not make the prose true.
- Cache, rate limit, and replay state are local to one process (Redis for cache; JSONL files for replay). More than one API replica will not share replay protection unless those files, or a replacement store, are shared.
- Chain coverage that is actually wired is Base. Other chains are not a supported read path.
- No Postgres in the running API. No auth on `/internal/*` routes. Do not expose the internal port publicly without a firewall or a reverse proxy that blocks `/internal`.

## Suggested roadmap

1. Redeploy the API and website, point `api.beezshield.com` at an origin that answers `/health`, and confirm a 402 from `/contracts/risk-score` whose `payTo` is the buyer's address.
2. Send one small Base USDC payment using `docs/X402_PAYMENTS.md`, with `X402_ONCHAIN_VERIFY=true`, and keep the tx hash as the first real receipt. Do this after the domain works, not from this repository's CI.
3. Put replay and settlement state in Redis or Postgres before running more than one API instance.
4. Rewrite `docs/14_distribution/` before a new marketplace submission. Those drafts still use the old execution-fidelity wording. The JSON listings and website already use the heuristic-risk-API wording.
5. Protect `/internal/*` and replace the placeholder security contact.
6. If buyers want stronger risk signals, that is new work: a real simulator, a source-code provider with an API key, and an evaluation set. The current engine should keep saying when it is in fallback mode.

## First commands

```bash
docker compose up --build
curl -sS http://localhost:8000/health
pip install -r requirements-dev.txt
python -m pytest -q
```

Payments stay off until `.env` says otherwise. See `docs/X402_PAYMENTS.md`.

# Turn on x402 payments

Sentinel Alpha can charge per call on Base (chain id `8453`, CAIP-2 `eip155:8453`) using the x402 challenge shape. USDC on Base is `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913`.

This file is the operator guide. It does not send a transaction and it does not contain a key.

## What “paid” means in this codebase

Unpaid calls to `POST /contracts/risk-score` return HTTP 402 with an `accepts` entry. The receiver is `payTo`. The amount is the selected lane price, in USDC base units (6 decimals).

The paid call is not an x402 facilitator settlement. The client sends:

```http
X402-PAYMENT: tx:0x<64 hex characters>
X-SENTINEL-LANE: basic
```

With `X402_ONCHAIN_VERIFY=false` (the default), a header that merely looks like a transaction hash is accepted and recorded as `tx_format_valid_unverified`. That does not prove anyone paid you.

With `X402_ONCHAIN_VERIFY=true` and a `BASE_RPC_URL`, the API reads the transaction receipt and looks for a successful USDC `Transfer` to the configured receiver for at least the lane price. A matching receipt is `verified`. Replay of the same hash is rejected. Nothing in this path moves funds; the payer sends USDC themselves.

`PAYMENT_MODE=demo` (the default) does not check chain payments. A caller passes `PAYMENT-SIGNATURE: demo` instead.

Coinbase CDP variables in `.env.example` are optional legacy configuration. `real_payments_enabled` on `GET /internal/x402/status` is also gated on those CDP fields. The receipt check above uses only the receiver address, the lane price, and `BASE_RPC_URL`.

## 1. Configure

Copy the example file and edit the copy. Never commit `.env`.

```bash
cp .env.example .env
```

Set:

```bash
PAYMENT_MODE=real
X402_ENABLED=true
X402_NETWORK=base
X402_PAY_TO=0xYourAddress000000000000000000000000000000
PRICE_BASIC=0.02
PRICE_EXECUTIVE=0.05
PRICE_PREMIUM=0.10
PRICE_PRIORITY=0.15
X402_DEFAULT_PRICE_USDC=0.05
PUBLIC_BASE_URL=https://api.example.com
X402_ONCHAIN_VERIFY=false
X402_MOCK_ONCHAIN_VERIFY=false
```

`X402_PAY_TO` must be `0x` plus 40 hex characters. If it is empty, `X402_REVENUE_ADDRESS` is used, then `SENTINEL_TREASURY_WALLET`.

Prices are USDC amounts. They must be greater than 0 and satisfy `basic <= executive <= premium <= priority`. A non-numeric value is reported as an error and the built-in default is used until you fix it.

Leave `X402_MOCK_ONCHAIN_VERIFY` false. Do not enable mock verification in production.

## 2. Check the config before advertising the endpoint

Restart the API, then:

```bash
curl -sS http://localhost:8000/internal/x402/status
```

You want:

- `pay_to_valid`: true
- `pay_to` equal to your address
- `pricing_valid`: true
- `config_errors`: `[]`

`GET /health` repeats `pay_to_valid`, `pricing_valid`, and `config_errors`. An empty `payTo` in a 402 body means this check was skipped.

An unpaid probe (no payment header):

```bash
curl -sS -D - -o /tmp/x402-challenge.json \
  -X POST http://localhost:8000/contracts/risk-score \
  -H 'Content-Type: application/json' \
  -H 'X-SENTINEL-LANE: basic' \
  -d '{"contract_address":"0x1111111111111111111111111111111111111111","chain":"base"}'
```

Expect HTTP 402. In the JSON, `accepts[0].payTo` is your address and `accepts[0].maxAmountRequired` is `20000` when the basic price is `0.02` USDC (`0.02 * 10^6`).

## 3. One tiny test payment

Do this yourself with a wallet you control, for the smallest lane you configured. This repository does not broadcast it.

1. Set `X402_ONCHAIN_VERIFY=true` and `BASE_RPC_URL` to a Base mainnet HTTPS endpoint you are allowed to use. Restart the API. `config_errors` must still be empty.
2. From your wallet, send the basic-lane USDC amount on Base to `X402_PAY_TO`. Use the official Base USDC contract above. Keep the transaction hash.
3. Call the API:

```bash
curl -sS -X POST "$PUBLIC_BASE_URL/contracts/risk-score" \
  -H 'Content-Type: application/json' \
  -H 'X-SENTINEL-LANE: basic' \
  -H "X402-PAYMENT: tx:0xPASTE_THE_64_HEX_HASH" \
  -d '{"contract_address":"0x1111111111111111111111111111111111111111","chain":"base"}'
```

4. A verified call returns 200 and the billing status is `verified`. Calling again with the same hash returns 402 `x402_replay_detected`.
5. If the receipt is missing, the transfer is too small, or it went to another address, the API returns 402 `x402_payment_not_verified`.

Turn verification off again only if you intend to accept unverified hashes. Those calls are not revenue.

## 4. Put it back to safe defaults

```bash
PAYMENT_MODE=demo
X402_ENABLED=false
X402_ONCHAIN_VERIFY=false
X402_MOCK_ONCHAIN_VERIFY=false
```

Lane prices and the challenge format are also described in `docs/12_runbooks/X402_PAYMENT_RUNBOOK.md`.

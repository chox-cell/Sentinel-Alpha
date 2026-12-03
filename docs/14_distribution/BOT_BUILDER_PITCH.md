# Bot Builder Pitch v1.7

Sentinel Alpha is a heuristic pre-execution risk API for bots and agents. It returns a score a caller can use before it acts. The score is not proof that a contract is safe.

## Why builders use it

- One API endpoint: `POST /contracts/risk-score`
- Intended public URL: `https://api.beezshield.com/contracts/risk-score` (the host has been down; deploy your own)
- Machine-native outputs: `score`, `confidence`, `action`, `emergency_signal`, `attestation`
- x402 payment support on Base (`eip155:8453`)
- Lightweight SDK paths for Python and TypeScript

## Launch confidence

- No Base USDC payment has been verified in this repository.
- Replay protection active.
- Settlement ledger active.
- ERC-8004 real identity pending.
- No dashboard required.

## Pricing

- basic: `0.02`
- executive: `0.05`
- premium: `0.10`
- priority: `0.15`

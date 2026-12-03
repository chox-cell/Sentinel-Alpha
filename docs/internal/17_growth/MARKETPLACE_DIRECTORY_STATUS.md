# Marketplace directory status (claim-safe)

Single source for **public directory posture** — not partnership, endorsement, or security guarantees.

| Marketplace | Status | Public listing URL | Notes |
| --- | --- | --- | --- |
| **x402scan** | **registered** (directory only) | x402scan UI (resource registered) | Logo may show default icon — see `X402SCAN_LOGO_METADATA_INVESTIGATION.md` |
| **Agentic.Market** | **validator_passed_not_listed** | `null` until search shows BeezShield | Validator pass on v2; search returns 0 results |

## Agentic.Market — possible indexing blockers

Use **`validator_passed_not_listed`** until a verified listing URL exists. Do **not** use `listed_verified` without that URL.

| Blocker | Notes |
| --- | --- |
| First paid verify+settle | Validator UI states Bazaar indexing may require first successful payment on the resource |
| Indexer delay | FAQ: Bazaar-indexed services appear in search automatically — timing unknown |
| Metadata consumption | `extensions.bazaar.info` now includes `provider`, `homepage`, `docs`, `logo`, `support` (non-breaking) |

## x402scan — logo / metadata

- Public logo: https://beezshield.com/brand/beezshield-logo.svg
- Homepage: `og:image`, `twitter:image`, `site.webmanifest` → existing SVG assets
- Investigation: `docs/internal/17_growth/X402SCAN_LOGO_METADATA_INVESTIGATION.md`

## Outreach

- Copy blocks: `docs/internal/17_growth/COMMUNITY_OUTREACH_COPY_BLOCKS.md`
- Tracker: `docs/internal/17_growth/OUTREACH_TRACKER.md`

## API surfaces (unchanged contracts)

| Surface | Path | x402scan v1 safe |
| --- | --- | --- |
| v1 risk score | `POST /contracts/risk-score` | Yes — body-first 402 |
| Bazaar v2 risk | `POST /contracts/risk-score-v2` | Separate — v2 header + Bazaar |
| Agent precheck | `POST /agent-actions/precheck` | Separate — v2 header + Bazaar |
| OpenAPI v1 | `/openapi.json` | `risk-score` POST only |
| OpenAPI Bazaar | `/openapi.bazaar.json` | `risk-score-v2` + `precheck` |

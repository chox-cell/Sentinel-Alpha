# x402scan logo / metadata investigation

**Status:** investigation only — **not** a partnership, endorsement, or integration claim.

## Observed

- BeezShield is **registered** on [x402scan](https://x402scan.com) as a payable x402 resource (`POST /contracts/risk-score`).
- The directory UI may show a **default icon** (no BeezShield logo visible) despite registration success.
- Public brand assets exist at:
  - https://beezshield.com/brand/beezshield-logo.svg
  - https://beezshield.com/favicon.svg
- Homepage metadata (2026): `og:image` and `twitter:image` point to the public SVG logo URL; `site.webmanifest` references the same assets.

## Hypothesis

1. x402scan does **not** auto-scrape `og:image` or favicon from the API hostname (`api.beezshield.com`) — listing may be tied to API URL, not marketing site.
2. x402scan may require a **specific registration field** or hosted image format (PNG) not yet supplied.
3. Default icon may appear until maintainers approve or backfill logo metadata manually.

## Proposed question for x402scan maintainers

> We registered `POST https://api.beezshield.com/contracts/risk-score` on x402scan. The listing shows a default icon. **What resource metadata field controls server logo/icon display?** Should we supply a PNG URL, OpenGraph tag on a proof page, or a field in the x402 discovery payload?

## Safe outreach posture

- **Allowed:** registered directory listing; ask a technical metadata question; link proof page https://beezshield.com/registry/x402scan.html
- **Forbidden:** claiming x402scan partnership, endorsement, featured placement, or security guarantee

## Related

- `docs/internal/17_growth/X402_DIRECTORY_SUBMISSION_PACK.md` — registration evidence (§3o)
- `docs/internal/17_growth/X402SCAN_REGISTRATION_EVIDENCE.md`
- `docs/internal/17_growth/COMMUNITY_OUTREACH_COPY_BLOCKS.md` — copy block #1

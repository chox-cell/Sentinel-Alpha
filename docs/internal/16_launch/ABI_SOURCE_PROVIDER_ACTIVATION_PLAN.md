# ABI/Source Provider Activation Plan v1

## 1) Purpose

Plan for future ABI/source provider activation.
Not active now.

This is a planning and gate artifact only. It does not activate providers, does not require keys, and does not change runtime defaults.

## 2) Current status

- ABI/source adapter boundary exists.
- Local fixture mode exists.
- No live provider configured by default.
- No API key required by default.
- No external provider call is made by baseline runtime.

## 3) Why ABI/source first

- improves contract classification
- improves function hinting
- improves ERC20/NFT/router/pool heuristics
- improves confidence reasoning
- lower risk than simulation/mempool provider activation

## 4) Candidate providers (candidates only)

- Basescan
- Etherscan
- Blockscout
- Sourcify

Current posture:

- no provider selected yet
- no provider integrated live
- no paid plan approved

## 5) Activation requirements

- explicit founder approval
- provider selected
- cost reviewed
- `.env.example` placeholders only
- real keys stay only in `.env` or secret manager, never repo
- timeout tests
- rate-limit tests
- invalid response tests
- provider-down fallback tests
- confidence reduction when provider unavailable
- no top-level schema break
- one-flag disable
- rollback plan

## 6) Required config flags (future placeholders only)

- `SENTINEL_ABI_SOURCE_PROVIDER_ENABLED=false`
- `SENTINEL_ABI_SOURCE_PROVIDER_NAME=`
- `SENTINEL_ABI_SOURCE_PROVIDER_TIMEOUT_MS=`
- `BASESCAN_API_KEY=`
- `ETHERSCAN_API_KEY=`
- `SOURCIFY_ENABLED=false`

These are future placeholders, not required now.

## 7) Runtime behavior when disabled

- `source_provider_status`: `disabled` / `not_configured`
- `abi_available`: `unknown`
- `verified_source_status`: `unknown`
- `fallback_mode`: `true`
- `confidence_impact` reflects unavailable source context

## 8) Privacy/security

- never log API keys
- never store raw auth headers
- never store secrets
- cache only sanitized ABI/source metadata
- no private keys/seed phrases/payment signatures

## 9) Public claim controls

Allowed:

- "ABI/source provider boundary exists"
- "local fixture ABI context is supported"
- "live provider activation is planned behind explicit gates"

Forbidden:

- "live ABI coverage"
- "full verified-source coverage"
- "guaranteed source verification"
- "detects honeypots"
- "guaranteed protection"

## 10) Rollback plan

- disable one flag
- return to local fixture / unknown state
- confidence reduction
- preserve API compatibility

## 11) Decision record template

- provider_name
- provider_url
- free_or_paid
- monthly_budget
- enabled_flag
- fallback_behavior
- tests_required
- approved_by
- approved_at
- rollback_owner

## 12) v9.7 fake backend contract tests

- Before any real provider activation, ABI/source boundary behavior must pass fake backend contract tests.
- Fake backend scenarios validate success and failure behavior without live providers, API keys, network calls, or paid plans.
- Required fake backend scenarios:
  - `success_verified_source`
  - `success_abi_only`
  - `timeout`
  - `rate_limited`
  - `invalid_response`
  - `provider_down`
  - `unsupported_chain`
- Failure modes must force fallback mode and confidence reduction behavior.
- This does not enable live provider integration.
- No API keys required for fake backend contract tests.

## 13) v9.8 disabled wiring skeleton

- A disabled-by-default ABI/source provider wiring skeleton exists for future activation readiness.
- Skeleton status/config wiring can report `disabled`, `not_configured`, `unsupported_provider`, or `adapter_ready`.
- Live provider calls remain disabled in skeleton mode.
- No API keys are required by default.
- Future activation still requires explicit founder approval and a completed decision record.

## 14) v9.9 provider config audit and `.env.example` placeholders

- ABI/source placeholders are present in `.env.example` only.
- Placeholders are config names only and keep provider disabled by default.
- `.env` must never be modified by tests or documentation-only tasks.
- Real provider keys are optional/future-only and not required now.
- Real provider keys must remain in local `.env` or a secret manager only and must never be committed.

## 15) v10.0 controlled free ABI/source provider trial plan requirement

- Before any **live** ABI/source provider activation, read and satisfy `docs/internal/16_launch/ABI_SOURCE_PROVIDER_TRIAL_PLAN.md`.
- The trial plan is docs/gate planning only and does **not** enable providers by itself.
- A live trial still requires explicit founder approval, a completed decision record, rollback owner, recorded test evidence, and conservative public claims.
- No API keys are required for repository defaults; `.env.example` remains placeholders-only in-repo.

## 16) v10.1 known Base contracts trial dataset requirement

- Before executing a live ABI/source provider trial, the candidate contract table must be maintained in `docs/internal/16_launch/ABI_SOURCE_PROVIDER_TRIAL_DATASET.md` (or founder-approved successor).
- The dataset document is planning-only; it does not perform lookups, enable providers, or assert production address correctness for placeholders.
- This requirement is additive to v10.0 trial plan gates (approval, decision record, rollback, tests).

## 17) v10.2 ABI/source trial result schema requirement

- Trial evidence (when produced) must follow `docs/internal/16_launch/ABI_SOURCE_PROVIDER_TRIAL_RESULT_SCHEMA.md` for field names, `lookup_status` vocabulary, and privacy rules.
- The schema document is planning-only; it does not run trials or enable providers.
- Live provider activation remains blocked until trial plan, dataset, decision record, and sanitized evidence posture are satisfied; the schema alone does not activate anything.

## 18) v10.3 Sourcify / Blockscout dry-run adapter skeleton posture

- `services/scanner_engine/abi_source_dry_run_provider.py` adds a dry-run-only plan object for Sourcify and Blockscout with **network_call_planned: false** under default gates.
- Endpoint URL strings are templates for future planning; they are **not called** by the dry-run path.
- Live provider activation still requires explicit approval, decision record, and non-dry-run evidence collection; the dry-run skeleton does not replace a trial.

## 19) v10.4 ABI/source provider trial runbook posture

- `docs/internal/16_launch/ABI_SOURCE_PROVIDER_TRIAL_RUNBOOK.md` is required reading before any live trial or activation that would perform outbound ABI/source lookups.
- The runbook is operational documentation only; it does not enable providers or execute shell commands by itself.
- Founder approval gate items in the runbook must be satisfied in addition to the trial plan, dataset, and result schema gates.

## 20) v10.6 ABI/source provider trial approval record posture

- `docs/internal/16_launch/ABI_SOURCE_PROVIDER_TRIAL_APPROVAL_RECORD.md` records `approval_status: not_approved` until founder workflow updates it; verbatim phrase therein is prerequisite before sanctioned live lookups.
- No activation path may cite prepared scaffolding alone—authorization record gate must be reconciled manually by humans.

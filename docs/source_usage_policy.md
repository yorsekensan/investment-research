# Platform API & Downstream Consumer Usage Policy

## Purpose and scope
This policy governs every person, application, or organization consuming platform data or derived outputs through dashboards, APIs, exports, or webhooks. Platform access does not grant ownership or a sublicense to upstream data.

## Default-deny access model
- No public or third-party API access by default.
- Authenticate each consumer and approve purpose, scope, rate limit, and review/expiry date.
- Apply least privilege; log consumer identity, scope, and material access events.
- Use unique revocable credentials; never expose upstream provider keys.

## Upstream rights flow-down
- Expose only data the platform is authorized to provide for the exact use.
- No onward redistribution, resale, sublicensing, bulk extraction, proxying, or standalone data service unless upstream rights explicitly permit it in writing.
- Preserve provider attribution requirements in every permitted downstream display.
- Derived data is not automatically free of upstream restrictions.
- Public display and commercial use require explicit upstream rights and internal approval.

## Operational controls
- Access states: active, review_required, restricted, suspended.
- Apply per-consumer rate limits, quotas, least-privilege scopes, and abuse detection.
- Keep audit logs without secrets or unnecessary personal data.
- Suspend access when rights change, credentials are compromised, or use exceeds scope.

## SoSoValue status (not an active data provider)
SoSoValue is **not used by the application to fetch, cache, archive, or display ETF data**. Its only remaining role is public legal-document change monitoring. No SoSoValue API key is required by the active ETF page, and no SoSoValue API smoke check is run.

The prior API integration was not selected because the scope of its restrictions on data sharing, bulk collection, and competing/similar services was not sufficiently clear for this research platform. Do not reactivate it without written clarification and a fresh source-rights review.

## Active ETF data provider: CryptoETF.today
The ETF page currently uses the separate CryptoETF.today API, not SoSoValue. Its Free-plan use is limited to personal, private, non-commercial research with required attribution. It must not be publicly displayed, redistributed, resold, sublicensed, or exposed as a downstream feed/API under that plan. The application-level gate requires both `CRYPTOETF_PRIVATE_USE_ACK=true` and `CRYPTOETF_PRIVATE_APP_ACCESS_CONFIRMED=true`. The latter is an operator attestation that Streamlit sharing/access settings restrict the app to approved users; it is not an automatic technical verification.

The private GitHub archive is a separate storage component, not a separate data licence. Retention or use of archived observations remains subject to CryptoETF's applicable terms. Public or commercial display requires an eligible plan and explicit rights. Keep the gate closed if private access or permitted use cannot be verified.

## Consumer approval record
Record consumer identity, purpose, fields, audience, storage/cache behaviour, redistribution, commercial status, attribution, rate limits, retention, owner, approval evidence, and review/expiry date.

## CryptoETF Free deployment gate

The application requires both `CRYPTOETF_PRIVATE_USE_ACK=true` and
`CRYPTOETF_PRIVATE_APP_ACCESS_CONFIRMED=true` before it will request or display
CryptoETF data. The second setting is an explicit operator confirmation that
the deployed Streamlit app is restricted to approved users in the app's own
sharing/access settings. A private source repository does not make a deployed
Streamlit app private. If app-level access cannot be verified, leave the second
setting unset and the ETF module remains disabled. Public display requires an
eligible CryptoETF plan.

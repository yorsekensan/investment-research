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

## SoSoValue restriction
The current Free plan explicitly disallows commercial use and redistribution and requires attribution. The API Terms additionally prohibit sharing API data or derived data with third parties, bulk collection/storage to create independent databases or for redistribution, proxy/gateway access, and developing products or services similar to, substituting for, or competing with SoSoValue without prior written consent.

Because this BTC Intelligence Platform includes an ETF research module, the scope of the similarity/competition restriction is not clear enough to declare the ETF data integration permitted. Therefore:
- Only a low-frequency API availability smoke check is enabled; it validates the response schema but does not persist or display provider data.
- Public legal-document monitoring is enabled.
- ETF data ingestion for research, dashboard display, caching/history collection, exports, webhooks, downstream APIs, third-party sharing, and commercial use remain disabled pending written SoSoValue clarification.
- Do not configure the API key in a public app runtime or enable the ETF data adapter until written confirmation is received.
- If written permission is not obtained, keep the ETF module disabled and use a separately licensed alternative source.

Attribution does not grant redistribution or commercial rights. Derived data is not assumed unrestricted. Any permitted future use must document the exact audience, purpose, storage/cache duration, fields, display location, derivative calculations, and commercial model.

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

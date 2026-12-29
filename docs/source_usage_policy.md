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
SoSoValue is approved only for private internal research and operational monitoring under the currently reviewed Free-tier terms. Do not expose it through public dashboards, platform APIs, exports, webhooks, or third parties. No redistribution, commercial use, or onward sharing is authorized. Re-enable a specific use only after written SoSoValue permission and documented review of display, storage, derivative, audience, and commercial model.

## Consumer approval record
Record consumer identity, purpose, fields, audience, storage/cache behaviour, redistribution, commercial status, attribution, rate limits, retention, owner, approval evidence, and review/expiry date.

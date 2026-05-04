# Safety Rules and Security Defaults

## Implemented Safety Rules

### 1) Upload MIME type allowlist
- Enforced in `submission-service` create endpoint.
- Allowed types: `image/jpeg`, `image/png`, `image/webp`.
- Why: blocks unsupported/unexpected file types and reduces upload abuse.

### 2) Max photo size limit
- Enforced in storage upload path before sending to MinIO/S3.
- Configurable via `SUBMISSION_MAX_PHOTO_SIZE_BYTES` (default 5 MB).
- Why: controls storage/network cost and reduces abuse risk.

### 3) Description keyword blocking
- Enforced on optional `description` field.
- Configurable via `SUBMISSION_BLOCKED_DESCRIPTION_KEYWORDS`.
- Why: basic moderation guardrail for harmful text.

### 4) Metadata validation
- Enforced by Pydantic request schema:
  - age bounds
  - max string lengths
  - required fields
- Why: keeps data quality consistent and prevents malformed inputs.

## Rate Limiting

- Applied to `POST /submissions`.
- In-memory sliding-window limiter keyed by submitter identity.
- Configurable via:
  - `SUBMISSION_SUBMISSION_RATE_LIMIT_WINDOW_SECONDS`
  - `SUBMISSION_SUBMISSION_RATE_LIMIT_MAX_REQUESTS`
- Why: mitigates spam and burst abuse for write-heavy endpoint.

## Authorization Checks

- User identity and role are resolved through `auth-service` (`/auth/me`) using the incoming bearer token.
- Admin-only access is enforced for `/admin/submissions`.
- `/submissions/{id}` access is limited to owner or admin.
- Why: centralizes identity verification and enforces least-privilege reads.

## Security Hardening Defaults

- Service-to-service auth verification is centralized (no duplicated token trust logic).
- Object storage configuration is explicit (bucket/endpoint/credentials) and ready for MinIO local + S3 in cloud.
- JWT and DB values are environment-driven per service.

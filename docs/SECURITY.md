# Security and privacy status

## Implemented in this demo
- Basic request schema validation.
- Simple email and phone pattern redaction in ticket triage.
- Image MIME and 5 MB limit; image bytes are not retained by the endpoint.
- Provider keys are not part of frontend code.
- Synthetic data only.

## Not production-ready
- Authentication, authorization and RBAC.
- Robust PII detection, encryption-at-rest/key management and retention automation.
- Rate limiting, abuse detection, CSRF strategy and tenant isolation.
- Secure object storage, malware scanning and image metadata stripping.
- Prompt injection defense and untrusted document sandboxing.
- Formal threat model, penetration test and audit-log access policy.

Do not process real customer or health-related information with this demo.

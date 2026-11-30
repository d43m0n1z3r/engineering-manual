# API Security Checklist

Use for API design review, API pen-test preparation, and release review of
API surfaces. Complements `backend-api.md` (functional correctness) — this
checklist is the adversarial view. Record Result as Pass / Fail / N-A
(N-A needs justification) and cite evidence per `checklists/README.md`.
Items map to OWASP API Security Top 10 (2023).

## Authentication and session

| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | API2:2023 — Broken authentication: credential stuffing, weak recovery, and token issues covered | | |
| 2 | Tokens are short-lived, audience-restricted, and validated on every request | | |
| 3 | No API key or token in URLs, query strings, or logs | | |
| 4 | Refresh-token rotation with reuse detection where refresh tokens exist | | |

## Authorization

| # | Item | Result | Evidence |
|---|---|---|---|
| 5 | API1:2023 — BOLA: every object access enforces object-level authZ per request | | |
| 6 | The authZ matrix tests pass for all roles × resources × actions | | |
| 7 | Function-level authZ enforced server-side; admin endpoints not discoverable by guessing | | |
| 8 | Tenant isolation verified by cross-tenant negative tests | | |

## Input and output

| # | Item | Result | Evidence |
|---|---|---|---|
| 9 | API3:2023 — BOPLA: mass assignment prevented (DTO/schema allowlist) | | |
| 10 | Strict request validation: type, length, range, format, allowlist | | |
| 11 | Response filtering: no over-exposure of fields (internal IDs, PII, debug data) | | |
| 12 | API8:2023 — Injection: parameterized queries, no eval/dynamic SQL/command construction | | |
| 13 | SSRF defenses on outbound calls (allowlist, no raw user URLs, metadata endpoint blocked) | | |
| 14 | File upload defenses: type/size limits, content sniffing, safe storage path | | |

## Rate, resource, and abuse

| # | Item | Result | Evidence |
|---|---|---|---|
| 15 | API4:2023 — Unrestricted resource consumption: rate limits per identity and IP | | |
| 16 | Pagination limits; no unbounded queries or exports | | |
| 17 | GraphQL/API-specific: query depth/complexity limits, introspection disabled in prod | | |
| 18 | API6:2023 — Unrestricted access to sensitive flows: step-up auth on sensitive operations | | |
| 19 | API9:2023 — Improper inventory management: all endpoints (incl. old versions, debug, internal) cataloged and authZ-checked | | |
| 20 | API10:2023 — Unsafe consumption of APIs: third-party responses validated before use | | |

## Transport and operations

| # | Item | Result | Evidence |
|---|---|---|---|
| 21 | TLS enforced; certificate validation on; no mixed content | | |
| 22 | Security headers per API type (CORS allowlist, not `*` with credentials) | | |
| 23 | Webhooks and callbacks verify signatures and timestamps (replay protection) | | |
| 24 | Error responses use the standard model with no stack traces or internals | | |
| 25 | Audit logging for auth failures, authZ denials, and sensitive operations | | |

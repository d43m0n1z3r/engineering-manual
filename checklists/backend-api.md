## 19.5 Backend and API checklist

Record Result as Pass / Fail / N-A (N-A needs justification) and cite
evidence per `checklists/README.md`.

| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | The contract is linted, and it matches the implementation | | |
| 2 | Every endpoint has the declared authN and authZ | | |
| 3 | The authZ matrix tests pass | | |
| 4 | The password hashing (Argon2id or the approved alternative) | | |
| 5 | The session or the token lifecycle is correct | | |
| 6 | The rate limits and the size and time limits | | |
| 7 | The standard error model with no internals | | |
| 8 | The structured logs with no sensitive data | | |
| 9 | The SSRF and the upload defenses | | |
| 10 | The idempotency for the unsafe operations | | |
| 11 | The background jobs are idempotent with the DLQ | | |
| 12 | The third-party calls have the timeouts and the circuit breakers | | |
| 13 | The webhooks verify the signatures | | |

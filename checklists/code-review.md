## 19.3 Code review checklist

Record Result as Pass / Fail / N-A (N-A needs justification) and cite
evidence per `checklists/README.md`. Used by `em-code-review`.

### Design

| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | SRP and clear naming | | |
| 2 | The dependency direction is respected | | |
| 3 | No speculative abstraction (YAGNI) | | |
| 4 | No duplicated *knowledge* (DRY) | | |
| 5 | The errors are handled and not swallowed | | |
| 6 | The timeouts are on every outbound call | | |
| 7 | The operations are idempotent where retried | | |

### Security

| # | Item | Result | Evidence |
|---|---|---|---|
| 8 | All the inputs validated (type, length, range, the allowlist) server-side | | |
| 9 | The queries are parameterized | | |
| 10 | The output is encoded by the context | | |
| 11 | AuthN and the object-level authZ checks are present | | |
| 12 | The tenant ID is not from the client | | |
| 13 | The mass-assignment is prevented (the DTO allowlist) | | |
| 14 | No secrets in the code, the config, or the logs | | |
| 15 | The crypto uses vetted libraries and the modern primitives | | |
| 16 | No unsafe deserialization, no `eval`, and no shell construction | | |
| 17 | The file handling is safe (path, type, and size) | | |
| 18 | The SSRF defenses exist for the outbound requests | | |
| 19 | The error messages disclose nothing internal | | |
| 20 | The new dependencies are reviewed | | |
| 21 | The rate and the resource limits exist | | |

### Quality

| # | Item | Result | Evidence |
|---|---|---|---|
| 22 | The tests cover the positive, negative, and abuse paths | | |
| 23 | The tests are deterministic | | |
| 24 | The docs are updated | | |
| 25 | The migration is backward-compatible | | |

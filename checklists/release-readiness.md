## 19.8 Release readiness checklist

Record Result as Pass / Fail / N-A (N-A needs justification) and cite
evidence per `checklists/README.md`.

| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | G6, G7, and G8 are valid for the same digest | | |
| 2 | There are no open S1 or S2 defects and no Critical or High vulnerabilities (or the signed acceptance) | | |
| 3 | The artifact is signed, and the signature is verified | | |
| 4 | The migration dry-run passed on the production-like data, and the backup is verified | | |
| 5 | The production config diff was reviewed | | |
| 6 | The rollback was rehearsed | | |
| 7 | The monitoring, the alerts, and the dashboards are ready for this version | | |
| 8 | The on-call and the communication plans are set | | |
| 9 | The human Release Authority has approved this release | | |

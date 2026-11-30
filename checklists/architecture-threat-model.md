## 19.2 Architecture and threat-model checklist

Record Result as Pass / Fail / N-A (N-A needs justification) and cite
evidence per `checklists/README.md`.

| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | The style was chosen with an ADR and the alternatives | | |
| 2 | No unjustified complexity | | |
| 3 | The modules have a single responsibility and acyclic dependencies | | |
| 4 | Data ownership is per module | | |
| 5 | The failure modes are analyzed, and the SPOFs are handled | | |
| 6 | RTO and RPO are set | | |
| 7 | The trust boundaries and the DFDs are drawn | | |
| 8 | STRIDE (and the privacy) analysis is complete | | |
| 9 | Centralized deny-by-default authZ | | |
| 10 | The secrets and the key management are designed | | |
| 11 | The audit logging is designed | | |
| 12 | Each High or Critical threat maps to a control and a test | | |

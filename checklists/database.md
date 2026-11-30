## 19.6 Database checklist

Record Result as Pass / Fail / N-A (N-A needs justification) and cite
evidence per `checklists/README.md`. Used by `em-data-model`.

| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | The ERD matches the schema — verified by an automated drift check (model vs. deployed catalog diff is empty), not by inspection | | |
| 2 | The logical model is verified at 3NF or better (`nf_check.py --target 3nf` output attached); every denormalization has a measured justification and consistency strategy (ADR) | | |
| 3 | The ERD source of truth (DBML or declared format) is in version control; rendered diagrams are generated views, not hand-edited | | |
| 4 | Every table has an owning module and a data classification; every REQ-F data need is covered by the model | | |
| 5 | The constraints enforce the integrity | | |
| 6 | The migrations are versioned, tested, and backward-compatible | | |
| 7 | The runtime account has no DDL | | |
| 8 | The TLS is enforced, and the encryption at rest is enabled | | |
| 9 | The Restricted fields use the field-level encryption | | |
| 10 | The non-production data is synthetic or masked | | |
| 11 | The audit logging is enabled | | |
| 12 | A backup restore was tested (the RTO and RPO measured) | | |
| 13 | The retention and the deletion were tested | | |
| 14 | The slow-query review is complete | | |

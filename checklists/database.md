## 19.6 Database checklist
- [ ] The ERD matches the schema — verified by an automated drift check
  (model vs. deployed catalog diff is empty), not by inspection.
- [ ] The logical model is verified at 3NF or better (`nf_check.py
  --target 3nf` output attached); every denormalization has a measured
  justification and consistency strategy (ADR).
- [ ] The ERD source of truth (DBML or declared format) is in version
  control; rendered diagrams are generated views, not hand-edited.
- [ ] Every table has an owning module and a data classification; every
  REQ-F data need is covered by the model.
- [ ] The constraints enforce the integrity.
- [ ] The migrations are versioned, tested, and backward-compatible.
- [ ] The runtime account has no DDL.
- [ ] The TLS is enforced, and the encryption at rest is enabled.
- [ ] The Restricted fields use the field-level encryption.
- [ ] The non-production data is synthetic or masked.
- [ ] The audit logging is enabled.
- [ ] A backup restore was tested (the RTO and RPO measured).
- [ ] The retention and the deletion were tested.
- [ ] The slow-query review is complete.

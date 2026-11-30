### 7. Database Engineering

| Skill | Description and knowledge | Practical competencies | Tools | Applied in | Level | Validation |
|---|---|---|---|---|---|---|
| Relational modeling and SQL | Normalization, constraints, joins, window functions, and transaction semantics | Design schemas and write correct, efficient SQL | DB engine, ERD tools | P05 | R: DB L4. Backend L3 | CR, LAB |
| ERD and data modeling | Conceptual, logical, and physical modeling; diagram-as-code (DBML); data dictionary authoring | Produce a DBML source of truth, generate DDL, and keep the data dictionary current | DBML, dbdocs/dbdiagram, Mermaid | P02, P05 | R: DB L4 | DOC, LAB |
| Normalization analysis (1NF–3NF) | Functional dependencies, candidate keys, minimal cover, synthesis decomposition, denormalization trade-offs | Specify FDs per relation, verify 3NF mechanically, and justify any denormalization with an ADR | nf_check.py, FD worksheets | P05 | R: DB L4 | LAB |
| Schema verification and drift checking | Catalog introspection (information_schema, PRAGMA), model-vs-DDL diffing, reverse-engineering ERDs | Prove the ERD matches the deployed schema with an empty drift diff | db2dbml, SchemaCrawler, tbls, eralchemy2/erdify | P05, P10 | R: DB L4 | LAB |
| Query performance tuning | Execution plans, the index structures, statistics, and locking | Diagnose and fix slow queries with the measurements | EXPLAIN, monitoring | P05 | R: DB L4 | LAB |
| Migrations and data lifecycle | Expand/contract, backfills, and retention | Run a zero-downtime change in staging | Migration tools | P05, P08 | R: DB L4 | LAB, DRILL |
| Non-relational stores and caching | Document, key-value, graph, search, and time-series stores. Cache invalidation. | Choose and justify by the access pattern | Relevant engines | P05 | S, L3 | DOC |
| DB security, backup, and recovery | See Phase 05 | Prove a restore | Backup tooling, KMS | P05, P10 | R: DB L4 | DRILL |

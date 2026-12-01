### 24. AI/ML Engineering

| Skill | Description and knowledge | Practical competencies | Tools | Applied in | Level | Validation |
|---|---|---|---|---|---|---|
| ML problem framing | Translate a business problem into a measurable ML task; know when ML is the wrong tool | Define the target metric, baseline, and success criteria before any modeling | — | P01, P02 | R: AI/ML L4 | SCEN |
| Data pipelines and lineage | Ingestion, cleaning, feature computation, train/serve consistency, dataset versioning | Build reproducible pipelines where training and serving compute features identically | Airflow/dbt, Feast, DVC | P02, P05 | R: AI/ML L4 | LAB |
| Training and evaluation hygiene | Split discipline, leakage prevention, metric selection, baseline comparisons | Produce an eval report showing the model beats the baseline on held-out data | Experiment trackers | P05, P07 | R: AI/ML L4 | LAB, SEED |
| Model lifecycle management | Train → evaluate → deploy → monitor → retrain → deprecate; versioning of model, data, and code together | Manage model registry entries with the data and code versions that produced them | MLflow, model registries | P05–P10 | R: AI/ML L4 | DOC |
| ML production readiness | ML Test Score concepts: pipeline tests, train/serve skew checks, monitoring, rollback | Assess a model's production readiness and log technical-debt items | — | P07, P08 | R: AI/ML L4 | DOC |
| Hidden technical debt awareness | Boundary erosion, entanglement, hidden feedback loops, undeclared consumers, data dependencies | Identify and register ML-specific debt in RISKS.md during design and review | — | P02, all phases | M, L3 (all engineers on AI/ML work) | SCEN |

## 17.8 Incident record template

```markdown
# INC-### — Sev?
- Detected (time, how) / Declared / Resolved:
- Commander and roles:
- Timeline (UTC):
- Impact (users, data classes, duration):
- Containment & eradication actions (with approvals):
- Evidence preserved (locations):
- Root cause and contributing factors:
- Notification decisions (human-owned):
- Action items (owner, due) and verification:
```

### AI/ML addendum (model-behavior incidents only)

When the incident involves a model, LLM feature, RAG path, or agent:

- Model/provider, version, and prompt/config version at incident time:
- Eval-suite state at incident time (last run, pass rate, known gaps):
- Drift/quality metrics in the detection window:
- Whether the failure was a known failure-taxonomy item or novel:
- Data egress during the incident (what reached external providers):
- Safe-failure state behavior observed vs. designed:

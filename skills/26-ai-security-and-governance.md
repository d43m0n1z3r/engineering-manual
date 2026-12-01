### 26. AI Security and Governance

| Skill | Description and knowledge | Practical competencies | Tools | Applied in | Level | Validation |
|---|---|---|---|---|---|---|
| LLM application security | OWASP Top 10 for LLM Applications (2025): prompt injection, sensitive disclosure, supply chain, data leakage, excessive agency | Apply `checklists/llm-security.md` to any LLM feature; log Fail items as vulnerabilities | Checklist, threat model | P06, P07 | R: Security L4, AI/ML L3 | CR, SEED |
| Agentic AI threat analysis | OWASP Agentic AI threats (memory poisoning, tool misuse, privilege compromise, resource overload), MITRE ATLAS | Extend threat models to agent memory, tool calls, and multi-agent trust boundaries | ATLAS, threat-model template | P02, P06 | R: Security L4 | DOC |
| AI governance frameworks | NIST AI RMF functions (GOVERN/MAP/MEASURE/MANAGE), GenAI Profile, EU AI Act and ISO 42001 awareness | Map AI risks to gate evidence; record AI risk register entries | — | P02, gates | R: Security L4, AI/ML L3 | SCEN |
| Training-data and model privacy | PII in training data, memorization risk, data subject rights, restricted-data egress to model providers | Classify data before it reaches any model provider; enforce `core/03-classifications.md` | DLP, data inventory | P05, P06 | R: Security L4 | SEED |
| Model supply chain | Model provenance, signing, malicious fine-tunes/pickle risks, dependency confusion in model hubs | Vet model artifacts like dependencies: pinned sources, integrity checks, no `pickle` loads of untrusted models | `em-supply-chain` extension | P08 | R: Security L4, DevOps L3 | CR |

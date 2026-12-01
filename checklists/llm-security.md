# LLM / AI Feature Security Checklist

Use when a feature uses an LLM, embedding/RAG pipeline, agent, or any
model endpoint — including agent skills, MCP servers, and tool use.
Record Result as Pass / Fail / N-A (N-A needs justification) and cite
evidence per `checklists/README.md`. Items map to the OWASP Top 10 for
LLM Applications (2025) and this manual's agent threat model. For eval
quality, model lifecycle, and documentation evidence use
`checklists/ml-engineering.md` — this checklist owns the security verdict.

## Prompt injection and input handling

| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | LLM01 — Prompt injection: untrusted content (user input, retrieved docs, tool output, web pages) is delimited and never concatenated into privileged instructions | | |
| 2 | No instruction hierarchy violation: system/developer instructions cannot be overridden by retrieved or user content | | |
| 3 | Indirect injection surfaces identified: RAG corpus, email/ticket ingest, tool returns, code comments | | |
| 4 | LLM02 — Sensitive information disclosure: prompts, completions, and logs exclude secrets and unnecessary PII | | |
| 5 | Model outputs are never executed, eval'd, or used as authorization decisions without validation | | |

## Tool use and agent actions

| # | Item | Result | Evidence |
|---|---|---|---|
| 6 | LLM06 — Excessive agency: agent tool permissions are least-privilege; destructive actions require human approval | | |
| 7 | Tool arguments validated server-side; the model cannot supply paths, hosts, or identifiers outside scope | | |
| 8 | Every agent skill/MCP server/plugin/hook passes `agent-ecosystem.md` vetting | | |
| 9 | Human-in-the-loop gates exist for irreversible actions (payments, deletion, external comms, prod changes) | | |
| 10 | Tool outputs treated as untrusted input to downstream steps (NN on untrusted content) | | |

## Data, egress, and model supply chain

| # | Item | Result | Evidence |
|---|---|---|---|
| 11 | LLM07 — Insecure plugin design: extensions/tools declare permissions; no wildcard scopes | | |
| 12 | Data classification decided before any egress to a model endpoint; Confidential/Restricted requires approval | | |
| 13 | LLM03 — Training data poisoning / LLM04 — Model DoS: input length and rate limits on model calls | | |
| 14 | LLM05 — Supply chain: model, embeddings, and vector store provenance recorded; versions pinned | | |
| 15 | LLM08 — Vector/embedding weaknesses: tenant isolation in vector stores; no cross-tenant retrieval | | |
| 16 | LLM09 — Misinformation: outputs carrying factual claims have citation/verification path where required | | |
| 17 | LLM10 — Unbounded consumption: token budgets, cost limits, and circuit breakers on model calls | | |

## Evaluation and operations

| # | Item | Result | Evidence |
|---|---|---|---|
| 18 | Adversarial test cases exist for the top injection and tool-abuse scenarios | | |
| 19 | Model/prompt/template changes are versioned and evaluated before release | | |
| 20 | Drift and incident runbook covers model degradation, poisoning suspicion, and key compromise | | |

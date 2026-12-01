### 25. LLM Application Engineering

| Skill | Description and knowledge | Practical competencies | Tools | Applied in | Level | Validation |
|---|---|---|---|---|---|---|
| Prompt and context engineering | System/user prompt design, context windows, few-shot selection, structured output | Produce prompts and schemas that yield parseable, testable outputs | Provider SDKs | P05 | R: AI/ML L3 | CR |
| Retrieval-augmented generation | Chunking, embeddings, retrieval quality, grounding, citation | Build and evaluate a RAG path with measurable retrieval and answer quality | Vector stores, embedding APIs | P04, P05 | R: AI/ML L4 | LAB |
| Agent and tool-use design | Tool schemas, planning loops, guardrails, human-in-the-loop points, least-privilege tool grants | Design agent loops where every tool call is authorized, logged, and bounded | Agent frameworks | P02, P05 | R: AI/ML L4 | LAB, SCEN |
| LLM evaluation methodology | Error analysis → open/axial coding → failure taxonomy → evaluators; binary pass/fail over vague scores; LLM-as-judge must be validated against human labels | Build an eval suite that measurably tracks the top failure modes | promptfoo, DeepEval, custom harnesses | P07 | R: AI/ML L4, QA L3 | LAB, SEED |
| Model and provider risk management | Model versioning, deprecation notices, provider outage/price risk, fallback strategies | Record model dependencies as supply-chain items with fallback plans | — | P02, P08 | R: AI/ML L3 | DOC |

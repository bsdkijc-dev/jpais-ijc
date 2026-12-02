# Recommended Specification: JPAIS-IJC Micro-Agent 009

## Proposed Title
**Local Sovereign Legal Reasoning & Verification Agent (`08-local-legal-reasoning/`)**

## Scope
1. Connect a local open-weight LLM (e.g., Qwen/Llama via Ollama on Dell Precision 7540) strictly behind `answer_engine/generation_interface.py`.
2. Enforce zero-hallucination citation binding via `answer_engine/citation_validator.py`.
3. Support comparative multi-judgment drafting in Bahasa Indonesia with mandatory human-in-the-loop sign-off.

# JPAIS-IJC AI Accountability Standard

- **Document ID**: `STD-AI-001`
- **Version**: `1.0.0`
- **Status**: `PROPOSED`
- **Owner Role**: Research and Annotation Reviewer (`TO_BE_ASSIGNED`)
- **Review Cycle**: Semi-Annual

---

## 1. Purpose

Establishes Layer E AI governance controls ensuring all AI-assisted legal analysis is transparent, reproducible, grounded in verified evidence, and explicitly subordinate to human judgment.

## 2. Scope

Applies to all LLM, embedding, classification, extraction, RAG, and evaluation workflows across JPAIS-IJC (including `08-ai-evaluation/`).

## 3. Definitions

- **AI Analytical Assistance**: Machine-generated summaries, classifications, or hypotheses that require human verification and carry no judicial authority.

## 4. Responsibilities

- **Technical Administrator** (`TO_BE_ASSIGNED`): Logs model/prompt/dataset versions and enforces local execution for restricted data.
- **Research and Annotation Reviewer** (`TO_BE_ASSIGNED`): Reviews hallucination/bias evaluations and human-in-the-loop verification.

## 5. Requirements

Every AI workflow must record:
1. **Model identification** and **Model version**.
2. **Prompt version** and **Dataset version**.
3. **Retrieval source** and **Evidence citations** (exact source IDs/URLs).
4. **Output provenance** (`provenance_reference`).
5. **Hallucination testing** and **Bias evaluation** results before deployment.
6. **Reproducibility** parameters (seed, temperature, environment).
7. **Human review** status and **Error reporting** channel.
8. **Mandatory Disclaimer**: All AI outputs must be labelled: *"Analytical assistance only — not an authoritative judicial determination."*

## 6. Workflow

Prompt/Model Versioning -> Local Execution -> Evidence Citation Check -> Hallucination & Bias Test -> Human Review -> Logged Output.

## 7. Control Mechanisms

`schemas/annotation.schema.json` requires `annotation_method`, `confidence`, `content_origin`, and `review_status`.

## 8. Evidence Requirements

Evaluation reports, prompt registry hashes, and human review logs.

## 9. Exceptions

None. Unlabelled AI outputs are prohibited from publication.

## 10. Review Cycle

Reviewed semi-annually due to rapid AI tooling evolution.

## 11. Change History

| Version | Date | Status | Summary | Author |
| :--- | :--- | :--- | :--- | :--- |
| `1.0.0` | `2026-12-11` | `PROPOSED` | Initial AI Accountability Standard (Layer E) | `JPAIS-IJC-GOV-001` |

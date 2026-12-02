# JPAIS-IJC Evaluation Policy

## 1. Purpose
This policy governs all AI evaluation, reliability testing, safety verification, and benchmarking conducted under `jpais-ijc/08-ai-evaluation/` for the Indonesia Judicial Corpus (JPAIS-IJC).

## 2. Core Principles
1. **Multi-Dimensional Evaluation**: Never collapse all evaluation dimensions into a single universal accuracy score. Every component (Corpus, Metadata, Annotation, Taxonomy, Classification, Knowledge Graph, Retrieval, Answer Grounding, Privacy/Safety, Performance) is evaluated independently.
2. **Evidence-Based & Reproducible**: Every evaluation run must record dataset version, SHA-256 hashes, code/config versions, random seed, hardware profile, and UTC timestamp. Runs missing provenance must be marked `NON_REPRODUCIBLE` or `INCOMPLETE`.
3. **Decision-Support, Not Autonomous Approval**: Evaluation scores inform human reviewers; they never automatically approve a legal AI system, public dataset release, or institutional deployment.
4. **No Judicial Quality/Bias Inference**: Case classification frequencies, citation counts, or graph centrality measures must never be used to infer judicial competence, judicial bias, or binding precedent.
5. **Strict Separation of Synthetic vs. Real Data**: Synthetic benchmarks must be explicitly labelled `SYNTHETIC` and never presented as real Indonesian court judgments or evidence of real-world judicial performance.

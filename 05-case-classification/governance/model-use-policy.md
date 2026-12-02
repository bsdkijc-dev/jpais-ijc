# Model Use Policy (`05-case-classification`)

**Version:** 1.0.0  

## 1. Local-First & Zero-Cost Constraints
- All classification methods (rule-based, taxonomy-based, annotation-assisted, text-assisted BM25/TF-IDF, and optional local ML baselines) must run offline on local hardware (Dell Precision 7540 Ubuntu).
- Commercial AI APIs, external cloud inference, and transmission of confidential judicial data are prohibited.
- GPU acceleration is optional; CPU-only execution must remain fully functional.

## 2. Training Data & Ground Truth Hygiene
- Machine learning baselines may only train on human-verified labels (`VERIFIED` or `VERIFIED_WITH_CORRECTIONS`).
- Unverified AI candidates (`PENDING_HUMAN_REVIEW`) must never be used as ground-truth training labels.
- Confidence scores (`MODEL_ESTIMATE`, `RULE_CONFIDENCE`) must remain strictly separated from human review decisions.
- When datasets are small or imbalanced, transparent rule-based and retrieval-based baselines are preferred, and statistical limitations must be explicitly reported.

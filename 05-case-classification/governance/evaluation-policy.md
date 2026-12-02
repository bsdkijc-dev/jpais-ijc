# Evaluation Policy (`05-case-classification`)

**Version:** 1.0.0  

## 1. Evaluation Standards
- All evaluation metrics must be computed strictly against human-verified reference labels.
- Single-label metrics: Accuracy, Precision, Recall, F1 (Macro, Micro, Weighted), and Confusion Matrix.
- Multi-label metrics: Exact-Match Accuracy, Hamming Loss, Micro F1, Macro F1.
- Breakdowns must be reported per legal domain and per classification dimension.

## 2. Data Split & Leakage Prevention
- Enforce strict separation between `train`, `validation`, and `test` splits.
- Deduplicate by `judgment_id`, document hash, and near-identical case identifiers before splitting to prevent data leakage across splits.
- Use stratified splitting where class counts permit; explicitly document fallback behavior when classes have fewer than 2 samples.

## 3. Responsible Reporting & Bias Monitoring
- Never report accuracy without describing test dataset size, class distribution, and synthetic vs. public provenance.
- Bias monitoring tracks coverage gaps (overrepresented domains, underrepresented case types, rare issues, missing passages, generic category overuse, classifier disagreements, human correction rates).
- Classification frequency imbalances must not be interpreted as judicial bias or judicial quality.

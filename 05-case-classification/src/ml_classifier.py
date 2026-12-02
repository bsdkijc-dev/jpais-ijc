"""Local transparent Multinomial Naive Bayes baseline (zero external APIs, verified-labels only)."""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from typing import Dict, List, Tuple

from src.text_processor import tokenize


class LocalNaiveBayesClassifier:
    """Transparent local ML baseline trained strictly on human-verified labels."""

    def __init__(self, alpha: float = 1.0) -> None:
        self.alpha = alpha
        self.class_counts: Counter[str] = Counter()
        self.token_counts: Dict[str, Counter[str]] = defaultdict(Counter)
        self.class_total_tokens: Counter[str] = Counter()
        self.vocab: set[str] = set()
        self.is_trained: bool = False
        self.training_sample_count: int = 0

    def fit(self, records: List[Dict[str, object]]) -> None:
        """Train only on records explicitly marked human-verified."""
        verified = [r for r in records if r.get("is_human_verified") is True]
        if not verified:
            raise ValueError(
                "Cannot train ML baseline without human-verified labels (is_human_verified=True)."
            )
        self.class_counts.clear()
        self.token_counts.clear()
        self.class_total_tokens.clear()
        self.vocab.clear()

        for rec in verified:
            label = str(rec["label"])
            tokens = tokenize(str(rec.get("text", "")))
            self.class_counts[label] += 1
            for tok in tokens:
                self.token_counts[label][tok] += 1
                self.class_total_tokens[label] += 1
                self.vocab.add(tok)

        self.training_sample_count = len(verified)
        self.is_trained = True

    def predict_proba(self, text: str) -> List[Tuple[str, float]]:
        if not self.is_trained:
            raise RuntimeError("LocalNaiveBayesClassifier must be fitted before prediction.")
        tokens = tokenize(text)
        total_docs = sum(self.class_counts.values())
        vocab_size = max(len(self.vocab), 1)
        log_probs: Dict[str, float] = {}

        for cls, count in self.class_counts.items():
            lp = math.log(count / total_docs)
            denom = self.class_total_tokens[cls] + self.alpha * vocab_size
            for tok in tokens:
                lp += math.log((self.token_counts[cls][tok] + self.alpha) / denom)
            log_probs[cls] = lp

        max_lp = max(log_probs.values())
        exp_probs = {cls: math.exp(lp - max_lp) for cls, lp in log_probs.items()}
        z = sum(exp_probs.values())
        ranked = [(cls, round(p / z, 4)) for cls, p in exp_probs.items()]
        ranked.sort(key=lambda x: x[1], reverse=True)
        return ranked

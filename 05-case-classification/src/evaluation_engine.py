"""Evaluation framework for single-label, multi-label, stratified splitting, and leakage prevention."""

from __future__ import annotations

import hashlib
from collections import Counter, defaultdict
from typing import Any, Dict, List, Set, Tuple


class EvaluationEngine:
    """Computes single-label and multi-label metrics against human-verified labels."""

    @staticmethod
    def deduplicate_records(records: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], int]:
        """Remove duplicate judgments by judgment_id or normalized text hash to prevent split leakage."""
        seen_ids: Set[str] = set()
        seen_hashes: Set[str] = set()
        unique: List[Dict[str, Any]] = []
        removed = 0
        for rec in records:
            jid = str(rec.get("judgment_id", ""))
            text_hash = rec.get("source_hash") or hashlib.sha256(
                (rec.get("full_text") or "").strip().lower().encode("utf-8")
            ).hexdigest()
            if jid in seen_ids or (rec.get("full_text") and text_hash in seen_hashes):
                removed += 1
                continue
            seen_ids.add(jid)
            if rec.get("full_text"):
                seen_hashes.add(text_hash)
            unique.append(rec)
        return unique, removed

    @staticmethod
    def stratified_split(
        records: List[Dict[str, Any]],
        label_key: str = "primary_domain",
        train_ratio: float = 0.6,
        val_ratio: float = 0.2,
    ) -> Dict[str, Any]:
        """Split deduplicated records into train/val/test without leakage, noting small-class fallbacks."""
        unique, removed = EvaluationEngine.deduplicate_records(records)
        by_class: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        for rec in unique:
            by_class[str(rec.get(label_key, "UNKNOWN"))].append(rec)

        train, val, test = [], [], []
        small_classes = []
        for cls, items in sorted(by_class.items()):
            n = len(items)
            if n < 3:
                small_classes.append((cls, n))
                # Deterministic placement for tiny classes without duplicating across splits
                train.extend(items[:1])
                if n == 2:
                    test.extend(items[1:2])
                continue
            n_train = max(1, int(round(n * train_ratio)))
            n_val = max(1, int(round(n * val_ratio)))
            if n_train + n_val >= n:
                n_train = max(1, n - 2)
                n_val = 1
            train.extend(items[:n_train])
            val.extend(items[n_train : n_train + n_val])
            test.extend(items[n_train + n_val :])

        return {
            "train": train,
            "validation": val,
            "test": test,
            "duplicates_removed": removed,
            "small_classes_warning": small_classes,
        }

    @staticmethod
    def evaluate_single_label(
        y_true: List[str],
        y_pred: List[str],
    ) -> Dict[str, Any]:
        if len(y_true) != len(y_pred):
            raise ValueError("y_true and y_pred must have equal length.")
        n = len(y_true)
        if n == 0:
            return {"sample_size": 0, "accuracy": 0.0, "limitations": ["Empty evaluation set."]}

        labels = sorted(set(y_true) | set(y_pred))
        tp: Counter[str] = Counter()
        fp: Counter[str] = Counter()
        fn: Counter[str] = Counter()
        support: Counter[str] = Counter(y_true)
        confusion: Dict[str, Dict[str, int]] = {t: {p: 0 for p in labels} for t in labels}

        correct = 0
        for yt, yp in zip(y_true, y_pred):
            confusion[yt][yp] += 1
            if yt == yp:
                correct += 1
                tp[yt] += 1
            else:
                fp[yp] += 1
                fn[yt] += 1

        per_class: Dict[str, Dict[str, float]] = {}
        for lbl in labels:
            prec = tp[lbl] / (tp[lbl] + fp[lbl]) if (tp[lbl] + fp[lbl]) > 0 else 0.0
            rec = tp[lbl] / (tp[lbl] + fn[lbl]) if (tp[lbl] + fn[lbl]) > 0 else 0.0
            f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
            per_class[lbl] = {
                "precision": round(prec, 4),
                "recall": round(rec, 4),
                "f1": round(f1, 4),
                "support": int(support[lbl]),
            }

        macro_p = sum(v["precision"] for v in per_class.values()) / len(labels)
        macro_r = sum(v["recall"] for v in per_class.values()) / len(labels)
        macro_f1 = sum(v["f1"] for v in per_class.values()) / len(labels)

        total_tp = sum(tp.values())
        total_fp = sum(fp.values())
        total_fn = sum(fn.values())
        micro_p = total_tp / (total_tp + total_fp) if (total_tp + total_fp) > 0 else 0.0
        micro_r = total_tp / (total_tp + total_fn) if (total_tp + total_fn) > 0 else 0.0
        micro_f1 = (2 * micro_p * micro_r / (micro_p + micro_r)) if (micro_p + micro_r) > 0 else 0.0

        weighted_f1 = sum(per_class[lbl]["f1"] * support[lbl] for lbl in labels) / n

        limitations = []
        if n < 30:
            limitations.append(
                f"Small dataset (n={n} < 30): statistical power is limited; treat metrics as pilot indicators only."
            )
        min_support = min(support.values()) if support else 0
        if min_support < 2:
            limitations.append("Class imbalance detected: at least one class has support < 2.")

        return {
            "sample_size": n,
            "accuracy": round(correct / n, 4),
            "macro_precision": round(macro_p, 4),
            "macro_recall": round(macro_r, 4),
            "macro_f1": round(macro_f1, 4),
            "micro_precision": round(micro_p, 4),
            "micro_recall": round(micro_r, 4),
            "micro_f1": round(micro_f1, 4),
            "weighted_f1": round(weighted_f1, 4),
            "class_distribution": dict(support),
            "per_class": per_class,
            "confusion_matrix": confusion,
            "limitations": limitations,
        }

    @staticmethod
    def evaluate_multilabel(
        y_true_sets: List[Set[str]],
        y_pred_sets: List[Set[str]],
    ) -> Dict[str, Any]:
        if len(y_true_sets) != len(y_pred_sets):
            raise ValueError("y_true_sets and y_pred_sets must have equal length.")
        n = len(y_true_sets)
        if n == 0:
            return {"sample_size": 0, "exact_match_accuracy": 0.0, "hamming_loss": 0.0}

        all_labels = sorted(set().union(*y_true_sets, *y_pred_sets))
        num_labels = max(len(all_labels), 1)
        exact_matches = sum(1 for yt, yp in zip(y_true_sets, y_pred_sets) if yt == yp)

        hamming_errors = 0
        tp_sum = fp_sum = fn_sum = 0
        per_label_f1: List[float] = []

        for yt, yp in zip(y_true_sets, y_pred_sets):
            hamming_errors += len(yt ^ yp)
            tp_sum += len(yt & yp)
            fp_sum += len(yp - yt)
            fn_sum += len(yt - yp)

        for lbl in all_labels:
            tp = sum(1 for yt, yp in zip(y_true_sets, y_pred_sets) if lbl in yt and lbl in yp)
            fp = sum(1 for yt, yp in zip(y_true_sets, y_pred_sets) if lbl not in yt and lbl in yp)
            fn = sum(1 for yt, yp in zip(y_true_sets, y_pred_sets) if lbl in yt and lbl not in yp)
            p = tp / (tp + fp) if (tp + fp) > 0 else 0.0
            r = tp / (tp + fn) if (tp + fn) > 0 else 0.0
            per_label_f1.append((2 * p * r / (p + r)) if (p + r) > 0 else 0.0)

        micro_p = tp_sum / (tp_sum + fp_sum) if (tp_sum + fp_sum) > 0 else 0.0
        micro_r = tp_sum / (tp_sum + fn_sum) if (tp_sum + fn_sum) > 0 else 0.0
        micro_f1 = (2 * micro_p * micro_r / (micro_p + micro_r)) if (micro_p + micro_r) > 0 else 0.0
        macro_f1 = sum(per_label_f1) / len(all_labels) if all_labels else 0.0
        hamming_loss = hamming_errors / (n * num_labels)

        return {
            "sample_size": n,
            "num_distinct_labels": len(all_labels),
            "exact_match_accuracy": round(exact_matches / n, 4),
            "hamming_loss": round(hamming_loss, 4),
            "micro_precision": round(micro_p, 4),
            "micro_recall": round(micro_r, 4),
            "micro_f1": round(micro_f1, 4),
            "macro_f1": round(macro_f1, 4),
        }

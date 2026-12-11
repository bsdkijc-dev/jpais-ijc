"""Three-level duplicate and near-duplicate detection for judgment corpus."""

from __future__ import annotations

import re
import sqlite3
import uuid
from difflib import SequenceMatcher
from pathlib import Path

from pypdf import PdfReader

from services.corpus_registry import log_audit, transaction, utc_now_iso


def normalise_filename(name: str) -> str:
    stem = Path(name).stem.lower()
    return re.sub(r"[^a-z0-9]+", "_", stem).strip("_")


def _token_shingles(text: str, k: int = 5) -> set[tuple[str, ...]]:
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    if len(tokens) < k:
        return {tuple(tokens)} if tokens else set()
    return {tuple(tokens[i : i + k]) for i in range(len(tokens) - k + 1)}


def compute_text_similarity(text_a: str, text_b: str) -> float:
    shingles_a = _token_shingles(text_a)
    shingles_b = _token_shingles(text_b)
    if not shingles_a or not shingles_b:
        return 0.0
    inter = len(shingles_a & shingles_b)
    union = len(shingles_a | shingles_b)
    return round(inter / union, 4) if union > 0 else 0.0


def _extract_full_text(file_path: str) -> str:
    path = Path(file_path)
    if not path.is_file():
        return ""
    try:
        reader = PdfReader(str(path), strict=False)
        if reader.is_encrypted:
            return ""
        return "\n".join((p.extract_text() or "") for p in reader.pages)
    except Exception:
        return ""


def _record_candidate(
    conn: sqlite3.Connection,
    detection_level: str,
    doc_a: str,
    doc_b: str,
    method: str,
    score: float,
    actor_id: str,
) -> dict[str, object]:
    existing = conn.execute(
        """
        SELECT * FROM duplicate_candidates
        WHERE (document_id_a = ? AND document_id_b = ?)
           OR (document_id_a = ? AND document_id_b = ?)
        """,
        (doc_a, doc_b, doc_b, doc_a),
    ).fetchone()
    if existing is not None:
        return dict(existing)

    group_id = f"DUPG-{uuid.uuid4().hex[:12].upper()}"
    cand_id = f"DUPC-{uuid.uuid4().hex[:12].upper()}"
    now = utc_now_iso()

    with transaction(conn):
        conn.execute(
            """
            INSERT INTO duplicate_groups (duplicate_group_id, detection_level, review_status, created_at)
            VALUES (?, ?, 'PENDING_HUMAN_REVIEW', ?)
            """,
            (group_id, detection_level, now),
        )
        conn.execute(
            """
            INSERT INTO duplicate_candidates (
                candidate_id, duplicate_group_id, document_id_a, document_id_b,
                detection_method, similarity_score, review_status, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, 'PENDING_HUMAN_REVIEW', ?)
            """,
            (cand_id, group_id, doc_a, doc_b, method, score, now),
        )
        log_audit(
            conn,
            actor_id=actor_id,
            action="DUPLICATE_CANDIDATE_DETECTED",
            entity_type="DUPLICATE",
            entity_id=cand_id,
            previous_state=None,
            new_state={
                "detection_level": detection_level,
                "document_id_a": doc_a,
                "document_id_b": doc_b,
                "similarity_score": score,
            },
            details=f"Flagged duplicate candidate ({method}, score={score}); no files deleted",
        )

    return {
        "candidate_id": cand_id,
        "duplicate_group_id": group_id,
        "document_id_a": doc_a,
        "document_id_b": doc_b,
        "detection_method": method,
        "similarity_score": score,
        "review_status": "PENDING_HUMAN_REVIEW",
    }


def detect_duplicates_for_document(
    conn: sqlite3.Connection,
    corpus_document_id: str,
    content_threshold: float = 0.85,
    actor_id: str = "duplicate_detector",
) -> list[dict[str, object]]:
    """Run Level 1 (SHA-256), Level 2 (metadata/filename), and Level 3 (content) duplicate checks."""
    target = conn.execute(
        "SELECT * FROM corpus_documents WHERE corpus_document_id = ?",
        (corpus_document_id,),
    ).fetchone()
    if target is None:
        raise KeyError(f"Document not found: {corpus_document_id}")

    others = conn.execute(
        "SELECT * FROM corpus_documents WHERE corpus_document_id != ?",
        (corpus_document_id,),
    ).fetchall()

    findings: list[dict[str, object]] = []
    target_norm = normalise_filename(target["original_filename"])
    target_text: str | None = None

    for other in others:
        other_id = other["corpus_document_id"]
        # Level 1: Exact SHA-256
        if target["sha256"] == other["sha256"]:
            findings.append(
                _record_candidate(
                    conn,
                    "LEVEL_1_EXACT_SHA256",
                    corpus_document_id,
                    other_id,
                    "SHA256_EXACT",
                    1.0,
                    actor_id,
                )
            )
            continue

        # Level 2: Metadata & normalised filename similarity
        same_case = (
            bool(target["case_number"])
            and bool(other["case_number"])
            and target["case_number"].strip().lower() == other["case_number"].strip().lower()
        )
        same_court = (
            bool(target["court_name"])
            and bool(other["court_name"])
            and target["court_name"].strip().lower() == other["court_name"].strip().lower()
        )
        same_date = (
            bool(target["judgment_date"])
            and bool(other["judgment_date"])
            and target["judgment_date"].strip() == other["judgment_date"].strip()
        )
        name_ratio = SequenceMatcher(None, target_norm, normalise_filename(other["original_filename"])).ratio()

        if (same_case and same_court and same_date) or (same_case and name_ratio >= 0.8) or (name_ratio >= 0.92 and target["source_id"] == other["source_id"]):
            score = 0.95 if (same_case and same_court and same_date) else round(max(name_ratio, 0.85), 4)
            findings.append(
                _record_candidate(
                    conn,
                    "LEVEL_2_METADATA_FILENAME",
                    corpus_document_id,
                    other_id,
                    "METADATA_FILENAME_MATCH",
                    score,
                    actor_id,
                )
            )
            continue

        # Level 3: Content similarity (conservative threshold)
        if target_text is None:
            target_text = _extract_full_text(target["local_storage_path"])
        if target_text:
            other_text = _extract_full_text(other["local_storage_path"])
            if other_text:
                sim = compute_text_similarity(target_text, other_text)
                if sim >= content_threshold:
                    findings.append(
                        _record_candidate(
                            conn,
                            "LEVEL_3_CONTENT_SIMILARITY",
                            corpus_document_id,
                            other_id,
                            "TEXT_SHINGLE_JACCARD",
                            sim,
                            actor_id,
                        )
                    )

    return findings

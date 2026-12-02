"""
Lexical & Metadata Retrieval Engine using SQLite FTS5 (BM25).
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from src.memory_manager import MemoryManager


class LexicalRetriever:
    def __init__(self, manager: MemoryManager) -> None:
        self.manager = manager

    @staticmethod
    def _build_fts_query(query_text: str, exact_phrase: Optional[str] = None) -> str:
        if exact_phrase:
            cleaned = re.sub(r'["\']', "", exact_phrase).strip()
            return f'"{cleaned}"'
        tokens = re.findall(r"[a-zA-Z0-9]+", query_text.lower())
        tokens = [t for t in tokens if len(t) >= 2]
        if not tokens:
            return ""
        return " OR ".join(dict.fromkeys(tokens))

    def search(
        self,
        query_text: str,
        top_k: int = 10,
        legal_domain: Optional[str] = None,
        court_id: Optional[str] = None,
        case_type: Optional[str] = None,
        decision_date_from: Optional[str] = None,
        decision_date_to: Optional[str] = None,
        allowed_verification_statuses: Optional[List[str]] = None,
        include_synthetic: bool = True,
        exact_phrase: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        fts_query = self._build_fts_query(query_text, exact_phrase=exact_phrase)
        if not fts_query:
            return []

        sql = """
            SELECT m.*, bm25(memory_fts) AS bm25_score
            FROM memory_fts f
            JOIN memory_records m ON m.memory_id = f.memory_id
            WHERE memory_fts MATCH ?
              AND m.verification_status != 'REJECTED'
        """
        params: List[Any] = [fts_query]

        if not include_synthetic:
            sql += " AND m.is_synthetic = 0"
        if legal_domain:
            sql += " AND m.legal_domain = ?"
            params.append(legal_domain)
        if court_id:
            sql += " AND m.court_id = ?"
            params.append(court_id)
        if case_type:
            sql += " AND m.case_type = ?"
            params.append(case_type)
        if decision_date_from:
            sql += " AND m.decision_date >= ?"
            params.append(decision_date_from)
        if decision_date_to:
            sql += " AND m.decision_date <= ?"
            params.append(decision_date_to)
        if allowed_verification_statuses:
            placeholders = ",".join("?" for _ in allowed_verification_statuses)
            sql += f" AND m.verification_status IN ({placeholders})"
            params.extend(allowed_verification_statuses)

        sql += " ORDER BY bm25_score ASC LIMIT ?"
        params.append(top_k)

        rows = self.manager.conn.execute(sql, params).fetchall()
        results: List[Dict[str, Any]] = []
        for row in rows:
            rec = self.manager.get_memory_record(row["memory_id"])
            if rec:
                # SQLite bm25() is negative (more negative = better match); convert to positive score
                raw_bm25 = float(row["bm25_score"])
                rec["lexical_score"] = round(1.0 / (1.0 + max(0.0, 10.0 + raw_bm25)), 4) if raw_bm25 < 0 else round(1.0 / (1.0 + raw_bm25), 4)
                rec["retrieval_channel"] = "LEXICAL_FTS5"
                results.append(rec)
        return results

    def filter_by_metadata(
        self,
        legal_domain: Optional[str] = None,
        court_id: Optional[str] = None,
        case_type: Optional[str] = None,
        verification_status: Optional[str] = None,
        source_status: Optional[str] = None,
        decision_date_from: Optional[str] = None,
        decision_date_to: Optional[str] = None,
        include_synthetic: bool = True,
    ) -> List[Dict[str, Any]]:
        sql = "SELECT memory_id FROM memory_records WHERE verification_status != 'REJECTED'"
        params: List[Any] = []
        if not include_synthetic:
            sql += " AND is_synthetic = 0"
        if legal_domain:
            sql += " AND legal_domain = ?"
            params.append(legal_domain)
        if court_id:
            sql += " AND court_id = ?"
            params.append(court_id)
        if case_type:
            sql += " AND case_type = ?"
            params.append(case_type)
        if verification_status:
            sql += " AND verification_status = ?"
            params.append(verification_status)
        if source_status:
            sql += " AND source_status = ?"
            params.append(source_status)
        if decision_date_from:
            sql += " AND decision_date >= ?"
            params.append(decision_date_from)
        if decision_date_to:
            sql += " AND decision_date <= ?"
            params.append(decision_date_to)

        rows = self.manager.conn.execute(sql, params).fetchall()
        out = []
        for r in rows:
            rec = self.manager.get_memory_record(r["memory_id"])
            if rec:
                rec["metadata_score"] = 1.0
                rec["retrieval_channel"] = "METADATA_FILTER"
                out.append(rec)
        return out

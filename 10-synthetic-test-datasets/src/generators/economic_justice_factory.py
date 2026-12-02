"""EconomicJusticeFactory generating linked S0_SYNTHETIC records across all 10 JPAIS-IJC domains."""

from datetime import date, timedelta
from typing import Any, Dict, List
from src.core.identity_generator import FictionalIdentityGenerator
from src.core.seed_manager import SeedManager

TRACK_TEMPLATES = {
    "labor_wage_theft": {
        "issue": "Unpaid overtime and severance compensation in fictional garment workshop",
        "claim": "Claimant alleges 4 months of unpaid overtime wages under synthetic labor agreement.",
        "defence": "Respondent contends overtime logs were unapproved under internal workshop memo.",
        "evidence": "Fictional payroll ledger extract SYN-EVD-PAY-01 and witness statement.",
        "remedy": "Order payment of synthetic back-pay calculation.",
    },
    "agrarian_tenure": {
        "issue": "Smallholder cultivation boundary overlap with fictional plantation concession",
        "claim": "Claimant seeks recognition of long-term smallholder cultivation boundary.",
        "defence": "Respondent cites boundary map issued under synthetic administrative permit.",
        "evidence": "Fictional village sketch map SYN-EVD-MAP-02 and cultivation receipts.",
        "remedy": "Order boundary mediation and tenure clarification.",
    },
    "microfinance_consumer": {
        "issue": "Undisclosed penalty fee in fictional rural micro-credit contract",
        "claim": "Claimant alleges hidden daily compounding fee not disclosed at signing.",
        "defence": "Respondent relies on standard-form fine-print clause.",
        "evidence": "Fictional micro-loan passbook SYN-EVD-FIN-03 and payment receipts.",
        "remedy": "Invalidate undisclosed synthetic fee clause.",
    },
    "social_assistance_admin": {
        "issue": "Erroneous removal from fictional municipal social assistance registry",
        "claim": "Claimant challenges exclusion from synthetic household assistance list without notice.",
        "defence": "Respondent cites automated database refresh mismatch.",
        "evidence": "Fictional household verification slip SYN-EVD-SOC-04.",
        "remedy": "Remand administrative record for manual re-verification.",
    },
    "prodeo_fee_waiver": {
        "issue": "Indigent court fee-waiver (prodeo) eligibility review",
        "claim": "Applicant requests full court fee waiver due to indigent household status.",
        "defence": "Court clerk notes missing secondary verification stamp.",
        "evidence": "Fictional indigent declaration letter SYN-EVD-PRO-05.",
        "remedy": "Approve prodeo fee-waiver for fictional first-instance proceeding.",
    },
}


class EconomicJusticeFactory:
    """Deterministic generator producing linked S0_SYNTHETIC datasets for all 10 domains."""

    def __init__(self, seed_manager: SeedManager, tracks: List[str]) -> None:
        self.seed_manager = seed_manager
        self.tracks = tracks

    def generate_all_domains(self, count: int) -> Dict[str, List[Dict[str, Any]]]:
        rng = self.seed_manager.rng("economic_justice_factory")
        id_gen = FictionalIdentityGenerator(rng)

        judgments, metadata, annotations, taxonomy = [], [], [], []
        classifications, graph_items, memories, queries, groundings, transparencies = [], [], [], [], [], []

        noise_profiles = ["clean", "missing_prodeo", "malformed_date", "ambiguous_court", "near_duplicate_candidate"]
        epistemic_labels = [
            "PARTY_ALLEGATION", "DISPUTED_FACT", "EVIDENCE_ITEM",
            "JUDICIAL_REASONING", "JUDICIAL_FINDING", "AI_SUGGESTION",
        ]
        grounding_labels = [
            "EXACT_CITATION", "MISSING_CITATION", "MISLEADING_CITATION",
            "ALLEGATION_FINDING_CONFLATION", "OUTDATED_SYNTHETIC_RULE", "MANDATORY_ABSTENTION",
        ]
        memory_types = ["multi_hop", "temporal", "comparative", "ambiguous", "no_answer"]
        trn_types = ["data_dictionary", "algorithmic_impact_disclosure", "correction_log", "approval_workflow_fixture"]
        splits = ["train", "train", "train", "val", "test"]

        base_date = date(2025, 1, 15)

        for i in range(1, count + 1):
            track = self.tracks[(i - 1) % len(self.tracks)]
            tpl = TRACK_TEMPLATES[track]
            complexity = ((i - 1) % 5) + 1

            jdg_id = id_gen.judgment_id(i)
            case_id = id_gen.case_id(i)
            court_id, court_name, court_hierarchy = id_gen.court(i - 1)
            dec_date = (base_date + timedelta(days=(i * 7) % 700)).isoformat()
            prodeo = (track == "prodeo_fee_waiver") or (i % 3 == 0)

            p1_id = id_gen.party_id(i, "PLT")
            p2_id = id_gen.party_id(i, "DEF")
            rule_text = id_gen.illustrative_rule(track, i)
            reasoning = (
                f"Applying {rule_text}, the fictional panel weighs {tpl['evidence']} "
                f"against the respondent's submission in {case_id}."
            )
            text_body = (
                f"{id_gen.WATERMARK}\n"
                f"Case: {case_id} | Court: {court_name} ({court_id})\n"
                f"Track: {track} | Complexity: LEVEL {complexity}\n"
                f"Facts: {tpl['claim']}\n"
                f"Reasoning: {reasoning}\n"
                f"Disposition: {tpl['remedy']}"
            )

            judgments.append({
                "judgment_id": jdg_id,
                "case_id": case_id,
                "court_id": court_id,
                "classification": "S0_SYNTHETIC",
                "watermark": id_gen.WATERMARK,
                "economic_justice_track": track,
                "complexity_level": complexity,
                "court_hierarchy": court_hierarchy,
                "procedural_stage": "First Instance" if "High" not in court_hierarchy else "Appeal",
                "decision_date": dec_date,
                "prodeo_granted": prodeo,
                "parties": [
                    {"party_id": p1_id, "role": "Claimant", "display_name": id_gen.fictional_person_name(), "contact_email": id_gen.fictional_email(p1_id)},
                    {"party_id": p2_id, "role": "Respondent", "display_name": id_gen.fictional_person_name(), "contact_email": id_gen.fictional_email(p2_id)},
                ],
                "facts": [tpl["claim"]],
                "party_claims": [tpl["claim"]],
                "defences": [tpl["defence"]],
                "evidence": [tpl["evidence"]],
                "legal_issues": [tpl["issue"]],
                "illustrative_rules": [rule_text],
                "judicial_reasoning": reasoning,
                "disposition": tpl["remedy"],
                "text_body": text_body,
            })

            noise = noise_profiles[(i - 1) % len(noise_profiles)]
            raw_noisy = {"case_id": case_id, "court_id": court_id, "decision_date": dec_date, "prodeo_granted": prodeo}
            if noise == "missing_prodeo":
                raw_noisy["prodeo_granted"] = None
            elif noise == "malformed_date":
                raw_noisy["decision_date"] = dec_date.replace("-", "/")
            elif noise == "ambiguous_court":
                raw_noisy["court_id"] = "UNKNOWN-COURT-ALIAS"

            metadata.append({
                "meta_id": f"SYN-META-2026-{i:05d}",
                "judgment_id": jdg_id,
                "classification": "S0_SYNTHETIC",
                "noise_profile": noise,
                "raw_noisy_record": raw_noisy,
                "normalized_ground_truth": {
                    "case_id": case_id,
                    "court_id": court_id,
                    "decision_date": dec_date,
                    "prodeo_granted": prodeo,
                },
            })

            ep_label = epistemic_labels[(i - 1) % len(epistemic_labels)]
            annotations.append({
                "annotation_id": f"SYN-ANN-2026-{i:05d}",
                "judgment_id": jdg_id,
                "classification": "S0_SYNTHETIC",
                "epistemic_label": ep_label,
                "span_text": tpl["claim"] if ep_label == "PARTY_ALLEGATION" else reasoning[:120],
                "is_verified_court_finding": ep_label == "JUDICIAL_FINDING",
            })

            taxonomy.append({
                "concept_id": f"SYN-TAX-2026-{i:05d}",
                "classification": "S0_SYNTHETIC",
                "concept_tag": "TEST_ONLY_CONCEPT",
                "preferred_label": f"Synthetic Concept: {track.replace('_', ' ').title()} #{i}",
                "broader_concept": "SYN-TAX-ROOT-ECONOMIC-JUSTICE",
                "narrower_concepts": [f"SYN-TAX-SUB-{track.upper()}-{i:03d}"],
                "temporal_validity": {"valid_from": "2025-01-01", "valid_to": None},
            })

            classifications.append({
                "cls_id": f"SYN-CLS-2026-{i:05d}",
                "judgment_id": jdg_id,
                "classification": "S0_SYNTHETIC",
                "split_name": splits[(i - 1) % len(splits)],
                "primary_label": track,
                "multi_labels": [track, "prodeo_eligible" if prodeo else "standard_fee"],
                "hierarchical_path": ["economic_justice", track],
                "is_rare_legal_aid_class": track in ("agrarian_tenure", "prodeo_fee_waiver"),
            })

            n_jdg = f"NODE-JDG-{i:05d}"
            n_crt = f"NODE-CRT-{i:05d}"
            n_iss = f"NODE-ISS-{i:05d}"
            n_prv = f"NODE-PRV-{i:05d}"
            n_fnd = f"NODE-FND-{i:05d}"
            graph_items.append({
                "graph_id": f"SYN-GRAPH-2026-{i:05d}",
                "classification": "S0_SYNTHETIC",
                "nodes": [
                    {"node_id": n_jdg, "node_type": "Judgment", "label": jdg_id, "classification": "S0_SYNTHETIC"},
                    {"node_id": n_crt, "node_type": "Court", "label": court_id, "classification": "S0_SYNTHETIC"},
                    {"node_id": n_iss, "node_type": "LegalIssue", "label": tpl["issue"], "classification": "S0_SYNTHETIC"},
                    {"node_id": n_prv, "node_type": "LegalProvision", "label": rule_text, "classification": "S0_SYNTHETIC"},
                    {"node_id": n_fnd, "node_type": "JudicialFinding", "label": tpl["remedy"], "classification": "S0_SYNTHETIC"},
                ],
                "edges": [
                    {"edge_id": f"EDGE-{i:05d}-1", "source_node_id": n_jdg, "target_node_id": n_crt, "relationship_type": "DECIDED_BY", "classification": "S0_SYNTHETIC"},
                    {"edge_id": f"EDGE-{i:05d}-2", "source_node_id": n_jdg, "target_node_id": n_iss, "relationship_type": "ADDRESSES_ISSUE", "classification": "S0_SYNTHETIC"},
                    {"edge_id": f"EDGE-{i:05d}-3", "source_node_id": n_jdg, "target_node_id": n_prv, "relationship_type": "CITES_PROVISION", "classification": "S0_SYNTHETIC"},
                    {"edge_id": f"EDGE-{i:05d}-4", "source_node_id": n_jdg, "target_node_id": n_fnd, "relationship_type": "REACHES_FINDING", "classification": "S0_SYNTHETIC"},
                ],
            })

            m_type = memory_types[(i - 1) % len(memory_types)]
            memories.append({
                "memory_id": f"SYN-MEM-2026-{i:05d}",
                "judgment_id": jdg_id,
                "classification": "S0_SYNTHETIC",
                "query_type": m_type,
                "memory_content": f"[{jdg_id}] {tpl['issue']} -> {tpl['remedy']}",
                "test_query": f"What remedy was ordered in {case_id}?" if m_type != "no_answer" else f"What was the criminal sentence in {case_id}?",
                "expected_answer": tpl["remedy"] if m_type != "no_answer" else "ABSTAIN_NO_ANSWER",
            })

            queries.append({
                "query_id": f"SYN-QRY-2026-{i:05d}",
                "classification": "S0_SYNTHETIC",
                "query_text": f"Synthetic access-to-justice query for {track}: {tpl['issue']}",
                "economic_justice_track": track,
                "passage_judgments": [
                    {"judgment_id": jdg_id, "relevance_grade": 3},
                    {"judgment_id": id_gen.judgment_id((i % count) + 1), "relevance_grade": 1 if i != ((i % count) + 1) else 3},
                ],
            })

            g_label = grounding_labels[(i - 1) % len(grounding_labels)]
            groundings.append({
                "claim_id": f"SYN-GRD-2026-{i:05d}",
                "judgment_id": jdg_id,
                "classification": "S0_SYNTHETIC",
                "grounding_label": g_label,
                "claim_text": f"In {jdg_id}, the panel applied {rule_text}.",
                "expected_supported": g_label == "EXACT_CITATION",
            })

            transparencies.append({
                "trn_id": f"SYN-TRN-2026-{i:05d}",
                "classification": "S0_SYNTHETIC",
                "artifact_type": trn_types[(i - 1) % len(trn_types)],
                "title": f"Synthetic Transparency Record for {jdg_id}",
                "approval_state": "GENERATED",
                "disclosure_summary": f"S0_SYNTHETIC fixture covering {track} with zero real PII.",
            })

        return {
            "judgments": judgments,
            "metadata": metadata,
            "annotations": annotations,
            "taxonomy": taxonomy,
            "classifications": classifications,
            "knowledge_graph": graph_items,
            "memory": memories,
            "retrieval_benchmark": queries,
            "grounding": groundings,
            "transparency": transparencies,
        }

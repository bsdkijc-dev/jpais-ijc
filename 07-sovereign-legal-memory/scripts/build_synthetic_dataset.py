#!/usr/bin/env python3
"""
Deterministic builder for the JPAIS-IJC 07-sovereign-legal-memory synthetic dataset.
Every record is explicitly marked: "SYNTHETIC — NOT AN OFFICIAL LEGAL RECORD".
"""
import hashlib
import json
from pathlib import Path

SYNTHETIC_LABEL = "SYNTHETIC — NOT AN OFFICIAL LEGAL RECORD"
NOW = "2026-12-02T08:00:00Z"


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def build_dataset(output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    manifests_dir = output_dir.parent / "manifests"
    manifests_dir.mkdir(parents=True, exist_ok=True)

    taxonomy_concepts = [
        {
            "concept_id": "TAX-SYNTH-001",
            "preferred_label_id": "Wanprestasi Kontrak",
            "preferred_label_en": "Breach of Contract",
            "alt_labels": ["ingkar janji", "cidera janji", "kelalaian kontraktual"],
            "parent_concept_id": None,
            "definition": "Kegagalan salah satu pihak memenuhi prestasi yang diperjanjikan secara sah (SYNTHETIC).",
            "scope_note": "Digunakan dalam perkara perdata dan niaga.",
            "version": "1.0.0",
            "valid_from": "2001-01-01",
            "valid_until": None,
            "approval_status": "APPROVED_SYNTHETIC",
            "synthetic_label": SYNTHETIC_LABEL,
        },
        {
            "concept_id": "TAX-SYNTH-002",
            "preferred_label_id": "Perbuatan Melawan Hukum",
            "preferred_label_en": "Unlawful Act (Tort)",
            "alt_labels": ["PMH", "onrechtmatige daad"],
            "parent_concept_id": None,
            "definition": "Perbuatan yang melanggar hukum dan menimbulkan kerugian bagi pihak lain (SYNTHETIC).",
            "scope_note": "Dibedakan dari wanprestasi karena tidak bergantung pada perjanjian.",
            "version": "1.0.0",
            "valid_from": "2001-01-01",
            "valid_until": None,
            "approval_status": "APPROVED_SYNTHETIC",
            "synthetic_label": SYNTHETIC_LABEL,
        },
        {
            "concept_id": "TAX-SYNTH-003",
            "preferred_label_id": "Ganti Rugi Lingkungan",
            "preferred_label_en": "Environmental Damages",
            "alt_labels": ["pemulihan lingkungan", "tanggung jawab mutlak lingkungan"],
            "parent_concept_id": "TAX-SYNTH-002",
            "definition": "Kewajiban ganti rugi dan pemulihan akibat pencemaran atau perusakan lingkungan (SYNTHETIC).",
            "scope_note": "Mencakup strict liability sesuai ketentuan sektoral.",
            "version": "1.0.0",
            "valid_from": "2009-01-01",
            "valid_until": None,
            "approval_status": "APPROVED_SYNTHETIC",
            "synthetic_label": SYNTHETIC_LABEL,
        },
        {
            "concept_id": "TAX-SYNTH-004",
            "preferred_label_id": "Pembatalan Keputusan Tata Usaha Negara",
            "preferred_label_en": "Annulment of Administrative Decision",
            "alt_labels": ["sengketa KTUN", "pembatalan izin"],
            "parent_concept_id": None,
            "definition": "Pengujian keabsahan keputusan pejabat tata usaha negara oleh peradilan TUN (SYNTHETIC).",
            "scope_note": "Menguji aspek wewenang, prosedur, dan substansi.",
            "version": "1.0.0",
            "valid_from": "2004-01-01",
            "valid_until": None,
            "approval_status": "APPROVED_SYNTHETIC",
            "synthetic_label": SYNTHETIC_LABEL,
        },
        {
            "concept_id": "TAX-SYNTH-005",
            "preferred_label_id": "Pemutusan Hubungan Kerja",
            "preferred_label_en": "Employment Termination",
            "alt_labels": ["PHK", "pesangon", "perselisihan hubungan industrial"],
            "parent_concept_id": None,
            "definition": "Pengakhiran hubungan kerja antara pengusaha dan pekerja beserta hak kompensasi (SYNTHETIC).",
            "scope_note": "Mengalami perubahan rezim pada 2020 dalam dataset sintetis.",
            "version": "2.0.0",
            "valid_from": "2020-11-02",
            "valid_until": None,
            "approval_status": "APPROVED_SYNTHETIC",
            "synthetic_label": SYNTHETIC_LABEL,
        },
        {
            "concept_id": "TAX-SYNTH-006",
            "preferred_label_id": "Alat Bukti Elektronik",
            "preferred_label_en": "Electronic Evidence",
            "alt_labels": ["dokumen elektronik", "rekaman digital", "log sistem"],
            "parent_concept_id": None,
            "definition": "Informasi atau dokumen elektronik yang sah sebagai alat bukti di persidangan (SYNTHETIC).",
            "scope_note": "Memerlukan autentikasi integritas hash.",
            "version": "1.0.0",
            "valid_from": "2008-04-21",
            "valid_until": None,
            "approval_status": "APPROVED_SYNTHETIC",
            "synthetic_label": SYNTHETIC_LABEL,
        },
    ]

    temporal_provisions = [
        {
            "provision_id": "PROV-SYNTH-001",
            "instrument_code": "UU-SYNTH-2001 Pasal 12",
            "title": "Ketentuan Ganti Rugi Wanprestasi Pengadaan (Rezim Lama 2001)",
            "valid_from": "2001-05-01",
            "valid_until": "2019-12-31",
            "temporal_status": "REPEALED",
            "predecessor_id": None,
            "successor_id": "PROV-SYNTH-002",
            "transitional_note": "Kontrak yang ditandatangani sebelum 2020-01-01 tetap tunduk pada rezim 2001.",
            "source_document_id": "DOC-SYNTH-STAT-001",
            "source_hash": sha256_text("UU-SYNTH-2001 Pasal 12: ganti rugi wanprestasi pengadaan"),
            "verification_status": "VERIFIED",
            "is_synthetic": True,
            "synthetic_label": SYNTHETIC_LABEL,
        },
        {
            "provision_id": "PROV-SYNTH-002",
            "instrument_code": "UU-SYNTH-2020 Pasal 18",
            "title": "Ketentuan Ganti Rugi dan Denda Wanprestasi Pengadaan (Rezim Baru 2020)",
            "valid_from": "2020-01-01",
            "valid_until": None,
            "temporal_status": "IN_FORCE",
            "predecessor_id": "PROV-SYNTH-001",
            "successor_id": None,
            "transitional_note": "Berlaku untuk kontrak pengadaan sejak 2020-01-01.",
            "source_document_id": "DOC-SYNTH-STAT-002",
            "source_hash": sha256_text("UU-SYNTH-2020 Pasal 18: ganti rugi dan denda pengadaan"),
            "verification_status": "VERIFIED",
            "is_synthetic": True,
            "synthetic_label": SYNTHETIC_LABEL,
        },
        {
            "provision_id": "PROV-SYNTH-003",
            "instrument_code": "UU-SYNTH-2003 Pasal 156",
            "title": "Perhitungan Pesangon PHK (Rezim 2003)",
            "valid_from": "2003-03-25",
            "valid_until": "2020-11-01",
            "temporal_status": "AMENDED",
            "predecessor_id": None,
            "successor_id": "PROV-SYNTH-004",
            "transitional_note": "PHK sebelum 2020-11-02 menggunakan formula 2003.",
            "source_document_id": "DOC-SYNTH-STAT-003",
            "source_hash": sha256_text("UU-SYNTH-2003 Pasal 156: perhitungan pesangon PHK"),
            "verification_status": "VERIFIED",
            "is_synthetic": True,
            "synthetic_label": SYNTHETIC_LABEL,
        },
        {
            "provision_id": "PROV-SYNTH-004",
            "instrument_code": "UU-SYNTH-2020-CK Pasal 81",
            "title": "Perubahan Formula Pesangon PHK (Rezim 2020)",
            "valid_from": "2020-11-02",
            "valid_until": None,
            "temporal_status": "IN_FORCE",
            "predecessor_id": "PROV-SYNTH-003",
            "successor_id": None,
            "transitional_note": "Berlaku sejak 2020-11-02.",
            "source_document_id": "DOC-SYNTH-STAT-004",
            "source_hash": sha256_text("UU-SYNTH-2020-CK Pasal 81: perubahan formula pesangon"),
            "verification_status": "VERIFIED",
            "is_synthetic": True,
            "synthetic_label": SYNTHETIC_LABEL,
        },
        {
            "provision_id": "PROV-SYNTH-005",
            "instrument_code": "PERMA-SYNTH-2022 Pasal 7",
            "title": "Autentikasi Alat Bukti Elektronik dan Audit Hash",
            "valid_from": "2022-06-01",
            "valid_until": None,
            "temporal_status": "IN_FORCE",
            "predecessor_id": None,
            "successor_id": None,
            "transitional_note": "Mengatur validitas log elektronik dalam persidangan.",
            "source_document_id": "DOC-SYNTH-STAT-005",
            "source_hash": sha256_text("PERMA-SYNTH-2022 Pasal 7: autentikasi alat bukti elektronik"),
            "verification_status": "VERIFIED",
            "is_synthetic": True,
            "synthetic_label": SYNTHETIC_LABEL,
        },
        {
            "provision_id": "PROV-SYNTH-006",
            "instrument_code": "PP-SYNTH-UNCERTAIN Pasal 4",
            "title": "Ketentuan Transisi Arsip Digital (Tanggal Berlaku Belum Terverifikasi)",
            "valid_from": None,
            "valid_until": None,
            "temporal_status": "UNCERTAIN",
            "predecessor_id": None,
            "successor_id": None,
            "transitional_note": "Tanggal efektif belum terverifikasi dari lembaran resmi.",
            "source_document_id": "DOC-SYNTH-STAT-006",
            "source_hash": sha256_text("PP-SYNTH-UNCERTAIN Pasal 4: arsip digital"),
            "verification_status": "PENDING_HUMAN_REVIEW",
            "is_synthetic": True,
            "synthetic_label": SYNTHETIC_LABEL,
        },
    ]

    # Build 15+ structured memory records covering judgments, issues, arguments, evidence, findings, reasoning, outcomes, provisions, passages
    raw_records = [
        ("JPAIS-MEM-000001", "JUDGMENT", "SYNTH-PUT-001", "DOC-SYNTH-001", "PAS-SYNTH-001-01", "TAX-SYNTH-001", "NODE-J-001",
         "Putusan PN Jakarta Pusat No. SYNTH-PUT-001/2018 hal. 14",
         "Putusan wanprestasi kontrak pengadaan sistem logistik tahun 2018. Majelis menerapkan UU-SYNTH-2001 Pasal 12 karena kontrak ditandatangani sebelum 2020 dan menghukum tergugat membayar ganti rugi materiil.",
         "id", "PERDATA", "PN-JKT-PST", "PERDATA_UMUM", "TINGKAT_PERTAMA", "2018-11-15", "2001-05-01", "2019-12-31", "SYNTHETIC_DEMO", "VERIFIED"),
        ("JPAIS-MEM-000002", "LEGAL_ISSUE", "SYNTH-PUT-001", "DOC-SYNTH-001", "PAS-SYNTH-001-02", "TAX-SYNTH-001", "NODE-ISS-001",
         "Putusan SYNTH-PUT-001/2018 hal. 16",
         "Isu hukum: apakah keterlambatan penyerahan perangkat lunak melebihi 90 hari merupakan wanprestasi atau keadaan kahar (force majeure) menurut UU-SYNTH-2001 Pasal 12.",
         "id", "PERDATA", "PN-JKT-PST", "PERDATA_UMUM", "TINGKAT_PERTAMA", "2018-11-15", "2001-05-01", "2019-12-31", "SYNTHETIC_DEMO", "VERIFIED"),
        ("JPAIS-MEM-000003", "PARTY_ARGUMENT", "SYNTH-PUT-001", "DOC-SYNTH-001", "PAS-SYNTH-001-03", "TAX-SYNTH-001", "NODE-ARG-001",
         "Putusan SYNTH-PUT-001/2018 hal. 18",
         "Dalil Tergugat: keterlambatan disebabkan gangguan rantai pasok server eksternal yang diklaim sebagai keadaan kahar.",
         "id", "PERDATA", "PN-JKT-PST", "PERDATA_UMUM", "TINGKAT_PERTAMA", "2018-11-15", None, None, "SYNTHETIC_DEMO", "VERIFIED"),
        ("JPAIS-MEM-000004", "JUDICIAL_REASONING", "SYNTH-PUT-001", "DOC-SYNTH-001", "PAS-SYNTH-001-04", "TAX-SYNTH-001", "NODE-RSN-001",
         "Putusan SYNTH-PUT-001/2018 hal. 22",
         "Pertimbangan Majelis Hakim: gangguan rantai pasok vendor dapat diperkirakan secara wajar dan tidak memenuhi syarat force majeure, sehingga tergugat terbukti melakukan wanprestasi berdasarkan UU-SYNTH-2001 Pasal 12.",
         "id", "PERDATA", "PN-JKT-PST", "PERDATA_UMUM", "TINGKAT_PERTAMA", "2018-11-15", "2001-05-01", "2019-12-31", "SYNTHETIC_DEMO", "VERIFIED"),
        ("JPAIS-MEM-000005", "JUDGMENT", "SYNTH-PUT-002", "DOC-SYNTH-002", "PAS-SYNTH-002-01", "TAX-SYNTH-001", "NODE-J-002",
         "Putusan PT Bandung No. SYNTH-PUT-002/2021 hal. 9",
         "Putusan banding sengketa wanprestasi pengadaan infrastruktur 2021. Majelis menerapkan UU-SYNTH-2020 Pasal 18 untuk denda keterlambatan dan menolak klaim ganti rugi immateriil tanpa bukti terukur.",
         "id", "PERDATA", "PT-BDG", "PERDATA_BANDING", "BANDING", "2021-07-20", "2020-01-01", None, "SYNTHETIC_DEMO", "VERIFIED"),
        ("JPAIS-MEM-000006", "JUDICIAL_REASONING", "SYNTH-PUT-002", "DOC-SYNTH-002", "PAS-SYNTH-002-02", "TAX-SYNTH-001", "NODE-RSN-002",
         "Putusan PT Bandung SYNTH-PUT-002/2021 hal. 12",
         "Pertimbangan hukum: berbeda dengan Putusan SYNTH-PUT-001, ganti rugi dalam kontrak pengadaan pasca-2020 dibatasi pada kerugian nyata yang terverifikasi audit sesuai UU-SYNTH-2020 Pasal 18.",
         "id", "PERDATA", "PT-BDG", "PERDATA_BANDING", "BANDING", "2021-07-20", "2020-01-01", None, "SYNTHETIC_DEMO", "VERIFIED_WITH_CORRECTIONS"),
        ("JPAIS-MEM-000007", "JUDGMENT", "SYNTH-PUT-003", "DOC-SYNTH-003", "PAS-SYNTH-003-01", "TAX-SYNTH-003", "NODE-J-003",
         "Putusan PN Surabaya No. SYNTH-PUT-003/2022 hal. 31",
         "Putusan Perbuatan Melawan Hukum dan ganti rugi lingkungan akibat pembuangan limbah industri. Majelis menerapkan prinsip tanggung jawab mutlak (strict liability) dan memerintahkan pemulihan ekosistem.",
         "id", "LINGKUNGAN", "PN-SBY", "PERDATA_LINGKUNGAN", "TINGKAT_PERTAMA", "2022-04-11", "2009-01-01", None, "SYNTHETIC_DEMO", "VERIFIED"),
        ("JPAIS-MEM-000008", "EVIDENCE_ITEM", "SYNTH-PUT-003", "DOC-SYNTH-003", "PAS-SYNTH-003-02", "TAX-SYNTH-006", "NODE-EVD-001",
         "Putusan PN Surabaya SYNTH-PUT-003/2022 hal. 27",
         "Alat bukti elektronik berupa log sensor pembuangan limbah dan hasil uji laboratorium terakreditasi yang diautentikasi dengan hash SHA-256 sesuai PERMA-SYNTH-2022 Pasal 7.",
         "id", "LINGKUNGAN", "PN-SBY", "PERDATA_LINGKUNGAN", "TINGKAT_PERTAMA", "2022-04-11", "2022-06-01", None, "SYNTHETIC_DEMO", "VERIFIED"),
        ("JPAIS-MEM-000009", "JUDGMENT", "SYNTH-PUT-004", "DOC-SYNTH-004", "PAS-SYNTH-004-01", "TAX-SYNTH-004", "NODE-J-004",
         "Putusan PTUN Jakarta No. SYNTH-PUT-004/2023 hal. 19",
         "Putusan sengketa tata usaha negara membatalkan keputusan pencabutan izin usaha pertambangan karena pejabat penerbit melanggar asas kecermatan dan prosedur pemberitahuan.",
         "id", "TUN", "PTUN-JKT", "TATA_USAHA_NEGARA", "TINGKAT_PERTAMA", "2023-02-09", "2004-01-01", None, "SYNTHETIC_DEMO", "VERIFIED"),
        ("JPAIS-MEM-000010", "JUDGMENT", "SYNTH-PUT-005", "DOC-SYNTH-005", "PAS-SYNTH-005-01", "TAX-SYNTH-005", "NODE-J-005",
         "Putusan PHI Jakarta No. SYNTH-PUT-005/2019 hal. 11",
         "Putusan perselisihan hubungan industrial mengenai pemutusan hubungan kerja (PHK) sepihak tahun 2019. Majelis menghitung pesangon menggunakan UU-SYNTH-2003 Pasal 156.",
         "id", "KETENAGAKERJAAN", "PHI-JKT", "PHI", "TINGKAT_PERTAMA", "2019-09-03", "2003-03-25", "2020-11-01", "SYNTHETIC_DEMO", "VERIFIED"),
        ("JPAIS-MEM-000011", "JUDGMENT", "SYNTH-PUT-006", "DOC-SYNTH-006", "PAS-SYNTH-006-01", "TAX-SYNTH-005", "NODE-J-006",
         "Putusan MA RI No. SYNTH-PUT-006/2023 hal. 8",
         "Putusan kasasi PHK efisiensi tahun 2023. Mahkamah menerapkan UU-SYNTH-2020-CK Pasal 81 untuk perhitungan pesangon dan menegaskan kewajiban perundingan bipartit.",
         "id", "KETENAGAKERJAAN", "MA-RI", "KASASI_PHI", "KASASI", "2023-08-14", "2020-11-02", None, "SYNTHETIC_DEMO", "VERIFIED"),
        ("JPAIS-MEM-000012", "JUDICIAL_FINDING", "SYNTH-PUT-006", "DOC-SYNTH-006", "PAS-SYNTH-006-02", "TAX-SYNTH-006", "NODE-FND-001",
         "Putusan MA RI SYNTH-PUT-006/2023 hal. 10",
         "Temuan fakta: surat pemberitahuan PHK dikirim melalui email tanpa tanda tangan elektronik tersertifikasi, sehingga dinilai belum memenuhi syarat autentikasi alat bukti elektronik.",
         "id", "KETENAGAKERJAAN", "MA-RI", "KASASI_PHI", "KASASI", "2023-08-14", "2022-06-01", None, "SYNTHETIC_DEMO", "VERIFIED"),
        ("JPAIS-MEM-000013", "JUDICIAL_REASONING", "SYNTH-PUT-001", "DOC-SYNTH-001", "PAS-SYNTH-001-05", "TAX-SYNTH-001", "NODE-RSN-AI-001",
         "AI-Suggested Summary SYNTH-PUT-001/2018",
         "[AI-SUGGESTED] Kemungkinan besar semua kasus keterlambatan vendor otomatis dikenakan denda maksimal 100% nilai kontrak tanpa pembuktian kerugian.",
         "id", "PERDATA", "PN-JKT-PST", "PERDATA_UMUM", "TINGKAT_PERTAMA", "2018-11-15", None, None, "SYNTHETIC_DEMO", "AI_SUGGESTED"),
        ("JPAIS-MEM-000014", "JUDICIAL_REASONING", "SYNTH-PUT-002", "DOC-SYNTH-002", "PAS-SYNTH-002-03", "TAX-SYNTH-001", "NODE-RSN-DISP-001",
         "Disputed Annotation SYNTH-PUT-002/2021",
         "[DISPUTED] Terdapat perbedaan pandangan penilai apakah denda keterlambatan pada Putusan SYNTH-PUT-002 mengecualikan bunga moratoir.",
         "id", "PERDATA", "PT-BDG", "PERDATA_BANDING", "BANDING", "2021-07-20", None, None, "SYNTHETIC_DEMO", "DISPUTED"),
        ("JPAIS-MEM-000015", "OUTCOME", "SYNTH-PUT-001", "DOC-SYNTH-001", "PAS-SYNTH-001-06", "TAX-SYNTH-001", "NODE-OUT-001",
         "Amar Putusan SYNTH-PUT-001/2018 hal. 29",
         "Amar putusan: mengabulkan gugatan penggugat sebagian, menyatakan tergugat wanprestasi, dan menghukum membayar ganti rugi Rp 450.000.000.",
         "id", "PERDATA", "PN-JKT-PST", "PERDATA_UMUM", "TINGKAT_PERTAMA", "2018-11-15", "2001-05-01", "2019-12-31", "SYNTHETIC_DEMO", "VERIFIED"),
        ("JPAIS-MEM-000016", "LEGAL_PROVISION", None, "DOC-SYNTH-STAT-001", "PAS-STAT-001", "TAX-SYNTH-001", "NODE-PROV-001",
         "UU-SYNTH-2001 Pasal 12",
         "UU-SYNTH-2001 Pasal 12 mengatur kewajiban ganti rugi atas wanprestasi kontrak pengadaan yang berlaku efektif 2001-05-01 hingga 2019-12-31 sebelum dicabut oleh UU-SYNTH-2020.",
         "id", "PERDATA", None, "STATUTE", None, None, "2001-05-01", "2019-12-31", "SYNTHETIC_DEMO", "VERIFIED"),
        ("JPAIS-MEM-000017", "LEGAL_PROVISION", None, "DOC-SYNTH-STAT-002", "PAS-STAT-002", "TAX-SYNTH-001", "NODE-PROV-002",
         "UU-SYNTH-2020 Pasal 18",
         "UU-SYNTH-2020 Pasal 18 menggantikan UU-SYNTH-2001 Pasal 12 sejak 2020-01-01 mengenai denda dan ganti rugi wanprestasi pengadaan.",
         "id", "PERDATA", None, "STATUTE", None, None, "2020-01-01", None, "SYNTHETIC_DEMO", "VERIFIED"),
        ("JPAIS-MEM-000018", "LEGAL_PROVISION", None, "DOC-SYNTH-STAT-005", "PAS-STAT-005", "TAX-SYNTH-006", "NODE-PROV-005",
         "PERMA-SYNTH-2022 Pasal 7",
         "PERMA-SYNTH-2022 Pasal 7 mewajibkan verifikasi integritas hash SHA-256 atau tanda tangan elektronik tersertifikasi untuk alat bukti elektronik.",
         "id", "PIDANA_DAN_PERDATA", None, "REGULATION", None, None, "2022-06-01", None, "SYNTHETIC_DEMO", "VERIFIED"),
        ("JPAIS-MEM-000019", "JUDICIAL_REASONING", "SYNTH-PUT-003", "DOC-SYNTH-003", "PAS-SYNTH-003-03", "TAX-SYNTH-002", "NODE-RSN-REJ-001",
         "Rejected Annotation SYNTH-PUT-003/2022",
         "[REJECTED] Catatan keliru yang menganggap perkara lingkungan tidak memerlukan bukti laboratorium.",
         "id", "LINGKUNGAN", "PN-SBY", "PERDATA_LINGKUNGAN", "TINGKAT_PERTAMA", "2022-04-11", None, None, "SYNTHETIC_DEMO", "REJECTED"),
        ("JPAIS-MEM-000020", "PENDING_ANNOTATION" if False else "LEGAL_ISSUE", "SYNTH-PUT-004", "DOC-SYNTH-004", "PAS-SYNTH-004-02", "TAX-SYNTH-004", "NODE-ISS-004",
         "Putusan PTUN Jakarta SYNTH-PUT-004/2023 hal. 15",
         "Isu hukum: batas waktu pengajuan gugatan pembatalan keputusan tata usaha negara sejak diketahuinya keputusan secara elektronik.",
         "id", "TUN", "PTUN-JKT", "TATA_USAHA_NEGARA", "TINGKAT_PERTAMA", "2023-02-09", "2004-01-01", None, "SYNTHETIC_DEMO", "PENDING_HUMAN_REVIEW"),
    ]

    memory_records = []
    for row in raw_records:
        (
            mem_id, mem_type, judg_id, doc_id, pas_id, tax_id, graph_id,
            content_ref, summary, lang, domain, court, case_type, stage,
            dec_date, v_from, v_until, src_status, ver_status
        ) = row
        s_hash = sha256_text(f"{doc_id}|{pas_id}|{summary}")
        memory_records.append({
            "memory_id": mem_id,
            "memory_type": mem_type,
            "source_judgment_id": judg_id,
            "source_document_id": doc_id,
            "source_passage_id": pas_id,
            "taxonomy_concept_id": tax_id,
            "graph_entity_id": graph_id,
            "content_reference": content_ref,
            "summary": summary,
            "language": lang,
            "legal_domain": domain,
            "court_id": court,
            "case_type": case_type,
            "procedural_stage": stage,
            "decision_date": dec_date,
            "valid_from": v_from,
            "valid_until": v_until,
            "source_hash": s_hash,
            "source_status": src_status,
            "verification_status": ver_status,
            "is_synthetic": True,
            "synthetic_label": SYNTHETIC_LABEL,
            "memory_version": "1.0.0",
            "created_at": NOW,
            "updated_at": NOW,
            "provenance": [
                {
                    "source_document_id": doc_id,
                    "source_hash": s_hash,
                    "page_reference": content_ref.split("hal. ")[-1] if "hal. " in content_ref else "1",
                    "source_passage_id": pas_id,
                    "annotation_reference": f"ANN-{mem_id}",
                    "taxonomy_concept_id": tax_id,
                    "retrieval_method": "SYNTHETIC_SEED",
                    "verification_status": ver_status,
                }
            ],
        })

    graph_nodes = [
        {"node_id": "NODE-J-001", "node_type": "Judgment", "label": "SYNTH-PUT-001/2018 (Wanprestasi 2018)", "memory_id": "JPAIS-MEM-000001", "verification_status": "VERIFIED"},
        {"node_id": "NODE-J-002", "node_type": "Judgment", "label": "SYNTH-PUT-002/2021 (Wanprestasi 2021)", "memory_id": "JPAIS-MEM-000005", "verification_status": "VERIFIED"},
        {"node_id": "NODE-J-003", "node_type": "Judgment", "label": "SYNTH-PUT-003/2022 (Lingkungan)", "memory_id": "JPAIS-MEM-000007", "verification_status": "VERIFIED"},
        {"node_id": "NODE-J-004", "node_type": "Judgment", "label": "SYNTH-PUT-004/2023 (PTUN)", "memory_id": "JPAIS-MEM-000009", "verification_status": "VERIFIED"},
        {"node_id": "NODE-J-005", "node_type": "Judgment", "label": "SYNTH-PUT-005/2019 (PHK 2019)", "memory_id": "JPAIS-MEM-000010", "verification_status": "VERIFIED"},
        {"node_id": "NODE-J-006", "node_type": "Judgment", "label": "SYNTH-PUT-006/2023 (PHK 2023)", "memory_id": "JPAIS-MEM-000011", "verification_status": "VERIFIED"},
        {"node_id": "NODE-ISS-001", "node_type": "LegalIssue", "label": "Wanprestasi vs Force Majeure", "memory_id": "JPAIS-MEM-000002", "verification_status": "VERIFIED"},
        {"node_id": "NODE-PROV-001", "node_type": "LegalProvision", "label": "UU-SYNTH-2001 Pasal 12", "memory_id": "JPAIS-MEM-000016", "verification_status": "VERIFIED"},
        {"node_id": "NODE-PROV-002", "node_type": "LegalProvision", "label": "UU-SYNTH-2020 Pasal 18", "memory_id": "JPAIS-MEM-000017", "verification_status": "VERIFIED"},
        {"node_id": "NODE-PROV-005", "node_type": "LegalProvision", "label": "PERMA-SYNTH-2022 Pasal 7", "memory_id": "JPAIS-MEM-000018", "verification_status": "VERIFIED"},
        {"node_id": "NODE-RSN-001", "node_type": "JudicialReasoning", "label": "Pertimbangan Force Majeure 2018", "memory_id": "JPAIS-MEM-000004", "verification_status": "VERIFIED"},
        {"node_id": "NODE-RSN-002", "node_type": "JudicialReasoning", "label": "Pertimbangan Audit Kerugian 2021", "memory_id": "JPAIS-MEM-000006", "verification_status": "VERIFIED_WITH_CORRECTIONS"},
        {"node_id": "NODE-EVD-001", "node_type": "EvidenceItem", "label": "Log Sensor & Hash SHA-256", "memory_id": "JPAIS-MEM-000008", "verification_status": "VERIFIED"},
        {"node_id": "NODE-FND-001", "node_type": "JudicialFinding", "label": "Email Tanpa TTE", "memory_id": "JPAIS-MEM-000012", "verification_status": "VERIFIED"},
        {"node_id": "NODE-ARG-001", "node_type": "PartyArgument", "label": "Dalil Force Majeure Tergugat", "memory_id": "JPAIS-MEM-000003", "verification_status": "VERIFIED"},
        {"node_id": "NODE-RSN-AI-001", "node_type": "JudicialReasoning", "label": "AI-Suggested Denda 100%", "memory_id": "JPAIS-MEM-000013", "verification_status": "AI_SUGGESTED"},
        {"node_id": "NODE-RSN-DISP-001", "node_type": "JudicialReasoning", "label": "Disputed Bunga Moratoir", "memory_id": "JPAIS-MEM-000014", "verification_status": "DISPUTED"},
        {"node_id": "NODE-OUT-001", "node_type": "Outcome", "label": "Amar Ganti Rugi Rp 450 Juta", "memory_id": "JPAIS-MEM-000015", "verification_status": "VERIFIED"},
        {"node_id": "NODE-RSN-REJ-001", "node_type": "JudicialReasoning", "label": "Rejected Annotation", "memory_id": "JPAIS-MEM-000019", "verification_status": "REJECTED"},
        {"node_id": "NODE-ISS-004", "node_type": "LegalIssue", "label": "Batas Waktu Gugatan KTUN Elektronik", "memory_id": "JPAIS-MEM-000020", "verification_status": "PENDING_HUMAN_REVIEW"},
    ]

    graph_edges = [
        {"edge_id": "EDGE-001", "source_node_id": "NODE-J-001", "relationship_type": "ADDRESSES_ISSUE", "target_node_id": "NODE-ISS-001", "source_passage_id": "PAS-SYNTH-001-02", "verification_status": "VERIFIED"},
        {"edge_id": "EDGE-002", "source_node_id": "NODE-J-001", "relationship_type": "CITES_PROVISION", "target_node_id": "NODE-PROV-001", "source_passage_id": "PAS-SYNTH-001-01", "verification_status": "VERIFIED"},
        {"edge_id": "EDGE-003", "source_node_id": "NODE-ISS-001", "relationship_type": "CONNECTED_TO", "target_node_id": "NODE-PROV-001", "source_passage_id": "PAS-SYNTH-001-02", "verification_status": "VERIFIED"},
        {"edge_id": "EDGE-004", "source_node_id": "NODE-PROV-002", "relationship_type": "SUPERSEDES", "target_node_id": "NODE-PROV-001", "source_passage_id": "PAS-STAT-002", "verification_status": "VERIFIED"},
        {"edge_id": "EDGE-005", "source_node_id": "NODE-J-002", "relationship_type": "CITES_PROVISION", "target_node_id": "NODE-PROV-002", "source_passage_id": "PAS-SYNTH-002-01", "verification_status": "VERIFIED"},
        {"edge_id": "EDGE-006", "source_node_id": "NODE-J-002", "relationship_type": "CONTAINS_REASONING", "target_node_id": "NODE-RSN-002", "source_passage_id": "PAS-SYNTH-002-02", "verification_status": "VERIFIED_WITH_CORRECTIONS"},
        {"edge_id": "EDGE-007", "source_node_id": "NODE-J-002", "relationship_type": "CITES_JUDGMENT", "target_node_id": "NODE-J-001", "source_passage_id": "PAS-SYNTH-002-02", "verification_status": "VERIFIED"},
        {"edge_id": "EDGE-008", "source_node_id": "NODE-J-001", "relationship_type": "CONTAINS_REASONING", "target_node_id": "NODE-RSN-001", "source_passage_id": "PAS-SYNTH-001-04", "verification_status": "VERIFIED"},
        {"edge_id": "EDGE-009", "source_node_id": "NODE-J-003", "relationship_type": "SUPPORTED_BY_EVIDENCE", "target_node_id": "NODE-EVD-001", "source_passage_id": "PAS-SYNTH-003-02", "verification_status": "VERIFIED"},
        {"edge_id": "EDGE-010", "source_node_id": "NODE-EVD-001", "relationship_type": "CITES_PROVISION", "target_node_id": "NODE-PROV-005", "source_passage_id": "PAS-SYNTH-003-02", "verification_status": "VERIFIED"},
        {"edge_id": "EDGE-011", "source_node_id": "NODE-J-006", "relationship_type": "CONTAINS_REASONING", "target_node_id": "NODE-FND-001", "source_passage_id": "PAS-SYNTH-006-02", "verification_status": "VERIFIED"},
        {"edge_id": "EDGE-012", "source_node_id": "NODE-FND-001", "relationship_type": "CITES_PROVISION", "target_node_id": "NODE-PROV-005", "source_passage_id": "PAS-SYNTH-006-02", "verification_status": "VERIFIED"},
    ]

    dataset_bundle = {
        "dataset_id": "JPAIS-SYNTH-BUNDLE-001",
        "synthetic_label": SYNTHETIC_LABEL,
        "version": "1.0.0",
        "created_at": NOW,
        "taxonomy_concepts": taxonomy_concepts,
        "temporal_provisions": temporal_provisions,
        "memory_records": memory_records,
        "graph_nodes": graph_nodes,
        "graph_edges": graph_edges,
    }

    dataset_path = output_dir / "synthetic_legal_memory.json"
    dataset_path.write_text(json.dumps(dataset_bundle, indent=2, ensure_ascii=False), encoding="utf-8")

    # Evaluation queries & human-reviewed relevance judgments (qrels)
    eval_qrels = {
        "synthetic_label": SYNTHETIC_LABEL,
        "queries": [
            {
                "query_id": "Q-001",
                "query": "wanprestasi kontrak pengadaan force majeure UU-SYNTH-2001 Pasal 12",
                "relevant_memory_ids": ["JPAIS-MEM-000001", "JPAIS-MEM-000002", "JPAIS-MEM-000004", "JPAIS-MEM-000016"],
                "expected_temporal_date": "2018-11-15",
            },
            {
                "query_id": "Q-002",
                "query": "ganti rugi denda pengadaan UU-SYNTH-2020 Pasal 18 banding",
                "relevant_memory_ids": ["JPAIS-MEM-000005", "JPAIS-MEM-000006", "JPAIS-MEM-000017"],
                "expected_temporal_date": "2021-07-20",
            },
            {
                "query_id": "Q-003",
                "query": "alat bukti elektronik hash SHA-256 PERMA-SYNTH-2022",
                "relevant_memory_ids": ["JPAIS-MEM-000008", "JPAIS-MEM-000012", "JPAIS-MEM-000018"],
                "expected_temporal_date": "2022-06-01",
            },
            {
                "query_id": "Q-004",
                "query": "pencemaran limbah industri strict liability ganti rugi lingkungan",
                "relevant_memory_ids": ["JPAIS-MEM-000007", "JPAIS-MEM-000008"],
                "expected_temporal_date": "2022-04-11",
            },
            {
                "query_id": "Q-005",
                "query": "pemutusan hubungan kerja pesangon efisiensi 2023",
                "relevant_memory_ids": ["JPAIS-MEM-000011", "JPAIS-MEM-000010"],
                "expected_temporal_date": "2023-08-14",
            },
            {
                "query_id": "Q-006",
                "query": "pembatalan keputusan tata usaha negara izin pertambangan",
                "relevant_memory_ids": ["JPAIS-MEM-000009", "JPAIS-MEM-000020"],
                "expected_temporal_date": "2023-02-09",
            },
        ],
    }
    (output_dir / "eval_qrels.json").write_text(json.dumps(eval_qrels, indent=2, ensure_ascii=False), encoding="utf-8")

    manifest = {
        "manifest_id": "MANIFEST-SYNTH-001",
        "synthetic_label": SYNTHETIC_LABEL,
        "files": [
            {
                "path": "datasets/synthetic/synthetic_legal_memory.json",
                "sha256": sha256_text(dataset_path.read_text(encoding="utf-8")),
                "record_count": len(memory_records),
            },
            {
                "path": "datasets/synthetic/eval_qrels.json",
                "sha256": sha256_text((output_dir / "eval_qrels.json").read_text(encoding="utf-8")),
                "query_count": len(eval_qrels["queries"]),
            },
        ],
    }
    (manifests_dir / "synthetic_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Built synthetic dataset: {len(memory_records)} memory records, {len(eval_qrels['queries'])} eval queries.")


if __name__ == "__main__":
    base = Path(__file__).resolve().parent.parent / "datasets" / "synthetic"
    build_dataset(base)

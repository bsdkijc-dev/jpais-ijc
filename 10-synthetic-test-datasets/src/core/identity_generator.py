"""FictionalIdentityGenerator enforcing S0_SYNTHETIC identifier rules."""

import random

SYNTHETIC_COURTS = [
    ("SYN-COURT-PHI-01", "Pengadilan Hubungan Industrial Fiktif Wilayah A", "First Instance Industrial Relations"),
    ("SYN-COURT-PN-02", "Pengadilan Negeri Fiktif Wilayah B", "First Instance District"),
    ("SYN-COURT-PTUN-03", "Pengadilan Tata Usaha Negara Fiktif Wilayah C", "First Instance Administrative"),
    ("SYN-COURT-PA-04", "Pengadilan Agama Fiktif Wilayah D", "First Instance Religious"),
    ("SYN-COURT-PT-05", "Pengadilan Tinggi Fiktif Wilayah E", "Appellate High Court"),
]

FICTIONAL_GIVEN = ["Adi", "Sari", "Budi", "Rina", "Tono", "Dewi", "Hendra", "Lestari", "Yusuf", "Nadia"]
FICTIONAL_SURNAME = ["Pratama", "Wijaya", "Santoso", "Kusuma", "Nugroho", "Hartono", "Saputra", "Utami"]


class FictionalIdentityGenerator:
    """Generates strictly fictional SYN-* IDs, parties, and example.invalid domains."""

    RULE_PREFIX = "SYNTHETIC_ILLUSTRATIVE_RULE — NOT REAL LAW"
    WATERMARK = "SYNTHETIC FICTIONAL TEST DOCUMENT — NOT AN ACTUAL COURT DECISION"

    def __init__(self, rng: random.Random) -> None:
        self.rng = rng

    def case_id(self, idx: int) -> str:
        return f"SYN-CASE-2026-{idx:05d}"

    def judgment_id(self, idx: int) -> str:
        return f"SYN-JDG-2026-{idx:05d}"

    def party_id(self, idx: int, role_code: str) -> str:
        return f"SYN-PARTY-{role_code}-{idx:05d}"

    def court(self, idx: int) -> tuple[str, str, str]:
        return SYNTHETIC_COURTS[idx % len(SYNTHETIC_COURTS)]

    def fictional_person_name(self) -> str:
        return f"Fictional Litigant {self.rng.choice(FICTIONAL_GIVEN)} {self.rng.choice(FICTIONAL_SURNAME)}"

    def fictional_email(self, party_id: str) -> str:
        slug = party_id.lower()
        return f"{slug}@litigant.example.invalid"

    def illustrative_rule(self, track: str, code: int) -> str:
        return f"{self.RULE_PREFIX}: Synthetic Clause {track.upper()}-{code:03d} governing fictional test procedure."

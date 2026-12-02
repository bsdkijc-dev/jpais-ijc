#!/usr/bin/env python3
"""Read-only Phase 1 auditor for jpais-ijc/00 through 09 on Dell Precision 7540."""

import argparse
from datetime import datetime, timezone
from pathlib import Path

TARGET_DIRS = [
    "00-governance-and-standards",
    "01-public-judgment-corpus",
    "02-judgment-metadata",
    "03-legal-annotation",
    "04-legal-taxonomy",
    "05-case-classification",
    "06-legal-knowledge-graph",
    "07-sovereign-legal-memory",
    "08-ai-evaluation",
    "09-judicial-transparency",
]


def scan_directory(base: Path, name: str) -> dict:
    target = base / name
    if not target.exists():
        return {"name": name, "status": "MISSING", "schemas": [], "models": [], "sql": [], "tests": [], "total_files": 0}
    schemas = sorted(str(p.relative_to(target)) for p in target.rglob("*.schema.json"))
    sql = sorted(str(p.relative_to(target)) for p in target.rglob("*.sql"))
    tests = sorted(str(p.relative_to(target)) for p in target.rglob("test_*.py"))
    py_files = [p for p in target.rglob("*.py") if "venv" not in p.parts and "__pycache__" not in p.parts]
    models = []
    for p in py_files:
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
            if "BaseModel" in text or "dataclass" in text:
                models.append(str(p.relative_to(target)))
        except OSError:
            continue
    total_files = sum(1 for p in target.rglob("*") if p.is_file() and ".git" not in p.parts)
    status = "IMPLEMENTED" if (schemas or sql or py_files) else ("PLACEHOLDER" if total_files <= 2 else "DOCS_ONLY")
    return {
        "name": name,
        "status": status,
        "schemas": schemas,
        "models": sorted(models),
        "sql": sql,
        "tests": tests,
        "total_files": total_files,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Read-only audit of jpais-ijc/00..09")
    parser.add_argument("--root", type=Path, default=Path(".."), help="Path to jpais-ijc/ root")
    parser.add_argument("--output", type=Path, default=Path("reports/implementation/repository_audit.md"))
    args = parser.parse_args()

    results = [scan_directory(args.root.resolve(), d) for d in TARGET_DIRS]
    now = datetime.now(timezone.utc).isoformat()
    lines = [
        "# JPAIS-IJC Repository Audit & Compatibility Map (Phase 1)",
        "",
        f"**Audit Timestamp (UTC):** {now}",
        f"**Scanned Root:** `{args.root.resolve()}`",
        "",
        "| Directory | Status | Total Files | JSON Schemas | SQL Files | Pydantic/Dataclass Models | Test Fixtures |",
        "| :--- | :--- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for r in results:
        lines.append(
            f"| `{r['name']}` | {r['status']} | {r['total_files']} | {len(r['schemas'])} | {len(r['sql'])} | {len(r['models'])} | {len(r['tests'])} |"
        )
    lines.append("")
    for r in results:
        lines.append(f"## `{r['name']}` ({r['status']})")
        for key in ("schemas", "sql", "models", "tests"):
            if r[key]:
                lines.append(f"- **{key}:** " + ", ".join(f"`{x}`" for x in r[key]))
        if not any(r[k] for k in ("schemas", "sql", "models", "tests")):
            lines.append("- No schema, SQL, model, or test files detected.")
        lines.append("")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote live audit report to {args.output}")


if __name__ == "__main__":
    main()

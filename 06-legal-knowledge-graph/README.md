# JPAIS-IJC `06-legal-knowledge-graph` (Micro-Agent 007)

**Version:** 1.0.0  
**Target Environment:** Dell Precision 7540 Ubuntu (64 GB RAM, local-first, zero-cost)  
**Primary Graph Database:** Neo4j Community Edition (`neo4j:5.26.4-community`) with zero-dependency `SQLiteGraphBackend` fallback.

## Quickstart (Local / Offline)
```bash
# 1. Initialise SQLite fallback database
python3 scripts/initialise_graph.py

# 2. Dry-run synthetic MVP ingestion (default)
python3 scripts/import_synthetic_graph.py --dry-run

# 3. Execute synthetic MVP ingestion
python3 scripts/import_synthetic_graph.py --execute

# 4. Validate graph integrity & provenance
python3 scripts/validate_graph.py

# 5. Export public-safe JSON/CSV/GraphML/Turtle/JSON-LD
python3 scripts/export_graph.py --format json

# 6. Generate markdown reports
python3 scripts/generate_reports.py

# 7. Run automated test suite (46 tests)
pytest -q
```

## Neo4j Community Edition Deployment
Set `NEO4J_AUTH=neo4j/<your-local-password>` in a local `.env` file (never commit `.env`), then:
```bash
docker compose -f docker/docker-compose.yml up -d neo4j
export NEO4J_URI=bolt://127.0.0.1:7687 NEO4J_USER=neo4j NEO4J_PASSWORD=<your-local-password>
python3 scripts/initialise_graph.py --backend neo4j
```

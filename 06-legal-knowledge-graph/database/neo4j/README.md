# Neo4j Community Edition Setup (Dell Precision 7540 / GEEKOM A8)

## Local Deployment
1. Copy `.env.example` or set `NEO4J_AUTH=neo4j/<strong-local-password>` in your local `.env` (never commit `.env`).
2. Start Neo4j via Docker Compose:
   ```bash
   docker compose -f docker/docker-compose.yml up -d neo4j
   ```
3. Apply constraints & indexes:
   ```bash
   python3 scripts/initialise_graph.py --backend neo4j
   ```
4. Backup & Restore:
   - Use `python3 scripts/backup_graph.py` for logical JSON/Cypher snapshots, or `neo4j-admin database dump neo4j` on the host container.

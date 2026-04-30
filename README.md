# Varro

A semantic navigation robot that reasons about its environment using a knowledge graph and a local LLM.

## Setup

**Prerequisites:** Docker, Python 3.11+

```bash
# 1. Copy env template
cp .env.example .env

# 2. Start Neo4j
docker compose up -d

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Seed the knowledge graph
python graph/seed.py
```

Neo4j browser available at http://localhost:7474 (user: `neo4j`, password: from `.env`)

## Architecture

See `CLAUDE.md` for full architecture documentation.

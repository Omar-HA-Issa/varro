# Varro

Varro is a semantic navigation robot that understands its environment through meaning, not just geometry. Instead of navigating a grid of occupied and empty cells, it reasons over a knowledge graph of named places and objects using a local LLM. When you ask "find my cup", it queries the graph for the cup's last known location and generates a navigation plan to get there.

The robot runs across two machines: a laptop running the reasoning layer (Ollama + Neo4j), and a Raspberry Pi running the motor control layer (FastAPI + GPIO).

---

## Architecture

```
Brain (laptop)
  Ollama (llama3.1:8b) — intent extraction and response generation
  Neo4j               — semantic knowledge graph of rooms and objects

Instinct (Raspberry Pi)
  FastAPI             — receives navigation commands from Brain
  RPi.GPIO            — motor control
  Ultrasonic sensors  — rule-based collision avoidance

Communication
  Laptop to Pi over WiFi via FastAPI REST
```

### Environment

Studio apartment, linear layout:

```
Bedroom -- Kitchen -- Bathroom
```

The Kitchen is the robot's home position. Bedroom and Kitchen are open plan. Bathroom has a door off the Kitchen.

---

## Repository Structure

```
varro/
  brain/       Ollama + Neo4j logic, runs on laptop
  instinct/    Pi motor control and collision avoidance
  graph/       Neo4j schema, seed data, Cypher queries
  docs/        Architecture diagrams and setup notes
```

---

## Setup

### Prerequisites

- Python 3.11+
- Docker
- Ollama with llama3.1:8b pulled

### Installation

```bash
# 1. Copy env template and fill in your Neo4j password (min 8 characters)
cp .env.example .env

# 2. Start Neo4j
docker compose up -d

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Seed the knowledge graph
python graph/seed.py

# 5. Pull the LLM (4.7GB, one-time)
ollama pull llama3.1:8b
```

On Windows, if the pull times out:
```powershell
$env:OLLAMA_REQUEST_TIMEOUT=300; ollama pull llama3.1:8b
```

Neo4j browser: http://localhost:7474 (user: `neo4j`, password: from `.env`)

---

## Running

```bash
python brain/main.py
```

Example commands:
```
> find my cup
Cup was last seen in the Kitchen (at 2026-05-02T15:40)

> the charger is in the bedroom
Got it -- Charger is now in the Bedroom.

> where are my keys?
Keys was last seen in the Kitchen (at 2026-05-02T15:40)
```

Type `quit` to exit.

---

## Knowledge Graph Schema

### Nodes

- `Place` — a named room with coordinates and dimensions
- `Object` — a movable item that can be located in a place

### Relationships

- `CONNECTED_TO` — navigable path between two places, with distance in metres
- `LAST_SEEN_IN` — most recent known location of an object, with timestamp and confidence

Confidence is `1.0` for manually reported locations (V1) and less than `1.0` for camera-detected locations (V2).

### Core queries

```cypher
-- Find where an object is
MATCH (o:Object {name: $name})-[r:LAST_SEEN_IN]->(p:Place)
RETURN p.name, r.timestamp, r.confidence
ORDER BY r.timestamp DESC LIMIT 1

-- Find the shortest path between two rooms
MATCH path = shortestPath(
  (a:Place {name: $start})-[:CONNECTED_TO*]-(b:Place {name: $end})
)
RETURN path
```

---

## Roadmap

**V1 — Manual map, text commands (current)**
Hardcoded apartment map in Neo4j. Text commands in terminal. Ollama extracts intent. Rule-based collision avoidance.

**V1.5 — Map UI**
Visual map showing robot position in real time.

**V2 — Vision**
Camera and YOLOv8 for automatic object detection. Robot updates the graph itself when it sees objects.

**V3 — SLAM**
Autonomous room discovery and map building.

---

## Hardware

- Freenove 4WD Smart Car Kit
- Raspberry Pi 4 (4GB)

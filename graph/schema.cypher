// Varro — Studio Apartment Graph Schema
// Reference only. Run graph/seed.py to apply this to Neo4j.

// Place nodes
CREATE (bedroom:Place {
  name: "Bedroom",
  x: 0.0, y: 5.0,
  width: 4.0, height: 4.0
})

CREATE (kitchen:Place {
  name: "Kitchen",
  x: 0.0, y: 0.0,
  width: 4.0, height: 3.0,
  is_home: true
})

CREATE (bathroom:Place {
  name: "Bathroom",
  x: 4.0, y: 0.0,
  width: 2.0, height: 2.0
})

// Connections (bidirectional)
CREATE (bedroom)-[:CONNECTED_TO {distance: 3.0}]->(kitchen)
CREATE (kitchen)-[:CONNECTED_TO {distance: 3.0}]->(bedroom)
CREATE (kitchen)-[:CONNECTED_TO {distance: 1.5}]->(bathroom)
CREATE (bathroom)-[:CONNECTED_TO {distance: 1.5}]->(kitchen)

// Object nodes
CREATE (cup:Object {name: "Cup", movable: true})
CREATE (keys:Object {name: "Keys", movable: true})
CREATE (charger:Object {name: "Charger", movable: true})

// Last known locations (confidence 1.0 = user-provided)
CREATE (cup)-[:LAST_SEEN_IN {timestamp: datetime(), confidence: 1.0}]->(kitchen)
CREATE (keys)-[:LAST_SEEN_IN {timestamp: datetime(), confidence: 1.0}]->(kitchen)
CREATE (charger)-[:LAST_SEEN_IN {timestamp: datetime(), confidence: 1.0}]->(kitchen)

// --- Useful queries ---

// Find where an object was last seen
MATCH (o:Object {name: $object_name})-[r:LAST_SEEN_IN]->(p:Place)
RETURN p.name, r.timestamp, r.confidence
ORDER BY r.timestamp DESC
LIMIT 1

// Find shortest path between two rooms
MATCH path = shortestPath(
  (start:Place {name: $start})-[:CONNECTED_TO*]-(end:Place {name: $end})
)
RETURN path

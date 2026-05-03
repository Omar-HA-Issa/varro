import os
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()


class GraphClient:
    def __init__(self):
        uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
        user = os.getenv("NEO4J_USER", "neo4j")
        password = os.getenv("NEO4J_PASSWORD", "changeme")
        self.driver = GraphDatabase.driver(uri, auth=(user, password))

    def close(self):
        self.driver.close()

    def find_object(self, name: str) -> dict | None:
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (o:Object)-[r:LAST_SEEN_IN]->(p:Place)
                WHERE toLower(o.name) = toLower($name)
                RETURN p.name AS place, r.timestamp AS timestamp, r.confidence AS confidence
                ORDER BY r.timestamp DESC
                LIMIT 1
                """,
                name=name,
            )
            record = result.single()
            if record:
                return {
                    "place": record["place"],
                    "timestamp": record["timestamp"],
                    "confidence": record["confidence"],
                }
            return None

    def update_object(self, name: str, place: str) -> bool:
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (o:Object), (p:Place)
                WHERE toLower(o.name) = toLower($name) AND toLower(p.name) = toLower($place)
                OPTIONAL MATCH (o)-[old:LAST_SEEN_IN]->()
                DELETE old
                WITH DISTINCT o, p
                CREATE (o)-[:LAST_SEEN_IN {timestamp: datetime(), confidence: 1.0}]->(p)
                RETURN o.name AS object
                """,
                name=name,
                place=place,
            )
            return result.single() is not None

    def get_all_objects(self) -> list[str]:
        with self.driver.session() as session:
            result = session.run("MATCH (o:Object) RETURN o.name AS name ORDER BY o.name")
            return [record["name"] for record in result]

import os
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()

URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
USER = os.getenv("NEO4J_USER", "neo4j")
PASSWORD = os.getenv("NEO4J_PASSWORD", "changeme")


def seed(driver):
    with driver.session() as session:
        session.run("MATCH (n) DETACH DELETE n")

        session.run("""
            CREATE (bedroom:Place {name: 'Bedroom', x: 0.0, y: 5.0, width: 4.0, height: 4.0})
            CREATE (kitchen:Place {name: 'Kitchen', x: 0.0, y: 0.0, width: 4.0, height: 3.0, is_home: true})
            CREATE (bathroom:Place {name: 'Bathroom', x: 4.0, y: 0.0, width: 2.0, height: 2.0})
            CREATE (cup:Object {name: 'Cup', movable: true})
            CREATE (keys:Object {name: 'Keys', movable: true})
            CREATE (charger:Object {name: 'Charger', movable: true})
            CREATE (bedroom)-[:CONNECTED_TO {distance: 3.0}]->(kitchen)
            CREATE (kitchen)-[:CONNECTED_TO {distance: 3.0}]->(bedroom)
            CREATE (kitchen)-[:CONNECTED_TO {distance: 1.5}]->(bathroom)
            CREATE (bathroom)-[:CONNECTED_TO {distance: 1.5}]->(kitchen)
            CREATE (cup)-[:LAST_SEEN_IN {timestamp: datetime(), confidence: 1.0}]->(kitchen)
            CREATE (keys)-[:LAST_SEEN_IN {timestamp: datetime(), confidence: 1.0}]->(kitchen)
            CREATE (charger)-[:LAST_SEEN_IN {timestamp: datetime(), confidence: 1.0}]->(kitchen)
        """)

        places = session.run("MATCH (p:Place) RETURN count(p) AS n").single()["n"]
        edges = session.run("MATCH ()-[r:CONNECTED_TO]->() RETURN count(r) AS n").single()["n"]
        objects = session.run("MATCH (o:Object) RETURN count(o) AS n").single()["n"]
        last_seen = session.run("MATCH ()-[r:LAST_SEEN_IN]->() RETURN count(r) AS n").single()["n"]

        print(f"Seeded: {places} places, {edges} edges, {objects} objects, {last_seen} LAST_SEEN_IN")


if __name__ == "__main__":
    driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
    try:
        seed(driver)
    finally:
        driver.close()

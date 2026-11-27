from neo4j import GraphDatabase, Driver
from backend.config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD

driver: Driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))


def check_neo4j() -> bool:
    driver.verify_connectivity()
    return True


def close_neo4j() -> None:
    driver.close()

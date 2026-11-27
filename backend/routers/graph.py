from fastapi import APIRouter, HTTPException
from backend.database.neo4j_db import driver

router = APIRouter(prefix="/graph", tags=["Graph exploration - Neo4j"])


@router.get("/cars/{car_id}/defects")
def car_defects_graph(car_id: str):
    query = """
    MATCH (c:Car {car_id: $car_id})-[:HAS_VISIT]->(v:Visit)-[:FOUND]->(d:Defect)
    OPTIONAL MATCH (d)-[:FIXED_BY]->(r:Repair)-[:PERFORMED_AT]->(g:Garage)
    RETURN c.car_id AS car_id, c.brand AS brand, c.model AS model,
           v.visit_id AS visit_id, d.defect_id AS defect_id,
           d.category AS category, d.severity AS severity,
           r.repair_id AS repair_id, r.status AS repair_status,
           g.garage_id AS garage_id, g.name AS garage_name
    ORDER BY v.visit_id
    """
    try:
        with driver.session() as session:
            rows = session.run(query, car_id=car_id)
            return [record.data() for record in rows]
    except Exception as exc:
        raise HTTPException(503, f"Lecture Neo4j impossible : {exc}")


@router.get("/defects/{category}/garages")
def garages_for_defect_category(category: str):
    query = """
    MATCH (d:Defect {category: $category})-[:FIXED_BY]->(r:Repair)-[:PERFORMED_AT]->(g:Garage)
    RETURN g.garage_id AS garage_id, g.name AS garage,
           g.city AS city, count(r) AS repairs_count
    ORDER BY repairs_count DESC
    LIMIT 10
    """
    try:
        with driver.session() as session:
            return [record.data() for record in session.run(query, category=category)]
    except Exception as exc:
        raise HTTPException(503, f"Lecture Neo4j impossible : {exc}")

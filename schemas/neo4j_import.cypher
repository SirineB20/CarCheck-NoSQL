// A executer dans Neo4j Browser apres avoir monte data/neo4j/import vers /var/lib/neo4j/import
CREATE CONSTRAINT car_id IF NOT EXISTS FOR (n:Car) REQUIRE n.car_id IS UNIQUE;
CREATE CONSTRAINT visit_id IF NOT EXISTS FOR (n:Visit) REQUIRE n.visit_id IS UNIQUE;
CREATE CONSTRAINT defect_id IF NOT EXISTS FOR (n:Defect) REQUIRE n.defect_id IS UNIQUE;
CREATE CONSTRAINT repair_id IF NOT EXISTS FOR (n:Repair) REQUIRE n.repair_id IS UNIQUE;
CREATE CONSTRAINT garage_id IF NOT EXISTS FOR (n:Garage) REQUIRE n.garage_id IS UNIQUE;
CREATE CONSTRAINT center_id IF NOT EXISTS FOR (n:Center) REQUIRE n.center_id IS UNIQUE;

LOAD CSV WITH HEADERS FROM 'file:///cars.csv' AS row
MERGE (c:Car {car_id: row.car_id}) SET c.brand=row.brand, c.model=row.model, c.year=toInteger(row.manufacturing_year), c.fuel_type=row.fuel_type, c.owner_id=row.owner_id;
LOAD CSV WITH HEADERS FROM 'file:///visits.csv' AS row
MERGE (v:Visit {visit_id: row.visit_id}) SET v.date=row.visit_date, v.result=row.result, v.score=toInteger(row.score);
LOAD CSV WITH HEADERS FROM 'file:///defects.csv' AS row
MERGE (d:Defect {defect_id: row.defect_id}) SET d.category=row.category, d.severity=row.severity, d.status=row.status;
LOAD CSV WITH HEADERS FROM 'file:///repairs.csv' AS row
MERGE (r:Repair {repair_id: row.repair_id}) SET r.cost_tnd=toInteger(row.cost_tnd), r.status=row.status;
LOAD CSV WITH HEADERS FROM 'file:///garages.csv' AS row
MERGE (g:Garage {garage_id: row.garage_id}) SET g.name=row.name, g.city=row.city;
LOAD CSV WITH HEADERS FROM 'file:///centers.csv' AS row
MERGE (c:Center {center_id: row.center_id}) SET c.name=row.name, c.city=row.city;

LOAD CSV WITH HEADERS FROM 'file:///car_has_visit.csv' AS row
MATCH (c:Car {car_id:row.car_id}), (v:Visit {visit_id:row.visit_id}) MERGE (c)-[:HAS_VISIT]->(v);
LOAD CSV WITH HEADERS FROM 'file:///visit_found_defect.csv' AS row
MATCH (v:Visit {visit_id:row.visit_id}), (d:Defect {defect_id:row.defect_id}) MERGE (v)-[:FOUND]->(d);
LOAD CSV WITH HEADERS FROM 'file:///defect_fixed_by_repair.csv' AS row
MATCH (d:Defect {defect_id:row.defect_id}), (r:Repair {repair_id:row.repair_id}) MERGE (d)-[:FIXED_BY]->(r);
LOAD CSV WITH HEADERS FROM 'file:///repair_performed_at_garage.csv' AS row
MATCH (r:Repair {repair_id:row.repair_id}), (g:Garage {garage_id:row.garage_id}) MERGE (r)-[:PERFORMED_AT]->(g);
LOAD CSV WITH HEADERS FROM 'file:///visit_performed_at_center.csv' AS row
MATCH (v:Visit {visit_id:row.visit_id}), (c:Center {center_id:row.center_id}) MERGE (v)-[:PERFORMED_AT]->(c);

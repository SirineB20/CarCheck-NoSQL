# CarCheck - Pack de donnees NoSQL (visite technique automobile)

## Contenu genere

Ce pack contient des donnees **synthetiques** coherentes pour developper et tester une application de gestion de visites techniques automobiles.

| Fichier / collection | Nombre d'enregistrements |
|---|---:|
| users | 400 |
| cars | 1,000 |
| inspection_centers | 12 |
| garages | 25 |
| appointments | 1,100 |
| technical_visits | 2,983 |
| defects | 2,817 |
| repairs | 1,728 |
| vehicle_telemetry_logs | 28,800 |


> Important : les mesures, defauts, seuils, resultats et couts sont simules. Ils ne constituent pas une expertise mecanique, un diagnostic reel, ni les seuils reglementaires officiels d'un controle technique tunisien.

## Structure

- `data/csv/` : fichiers tabulaires de reference.
- `data/mongodb/` : fichiers JSON (tableaux JSON importables avec mongoimport).
- `data/cassandra/vehicle_telemetry.csv` : mesures temporelles OBD simulees.
- `data/neo4j/import/` : noeuds et relations pour le graphe Neo4j.
- `redis/redis_seed.json` : cles de cache initiales et resume des KPIs.
- `schemas/` : schema CQL, import Neo4j et index MongoDB.

## Identifiants communs

`car_id`, `owner_id`, `visit_id`, `defect_id`, `repair_id`, `center_id`, `garage_id` sont reutilises entre les fichiers. Exemple : `VIS000001` reference `CAR00001`; un defaut conserve le meme `visit_id` et `car_id`; une reparation reference `defect_id`.

## Demarrage rapide sous Windows (PowerShell)

### 1. Extraire le ZIP et demarrer les bases avec Docker

Le fichier `docker-compose.yml` est fourni a la racine du pack.

```powershell
docker compose up -d
```

### 2. Importer les collections MongoDB

Depuis le dossier racine du pack :

```powershell
docker exec carcheck-mongo mongoimport --db carcheck --collection users --file /seed/mongodb/users.json --jsonArray
docker exec carcheck-mongo mongoimport --db carcheck --collection cars --file /seed/mongodb/cars.json --jsonArray
docker exec carcheck-mongo mongoimport --db carcheck --collection inspection_centers --file /seed/mongodb/inspection_centers.json --jsonArray
docker exec carcheck-mongo mongoimport --db carcheck --collection garages --file /seed/mongodb/garages.json --jsonArray
docker exec carcheck-mongo mongoimport --db carcheck --collection appointments --file /seed/mongodb/appointments.json --jsonArray
docker exec carcheck-mongo mongoimport --db carcheck --collection technical_visits --file /seed/mongodb/technical_visits.json --jsonArray
docker exec carcheck-mongo mongoimport --db carcheck --collection defects --file /seed/mongodb/defects.json --jsonArray
docker exec carcheck-mongo mongoimport --db carcheck --collection repairs --file /seed/mongodb/repairs.json --jsonArray
```

Appliquer ensuite les index :

```powershell
docker exec -i carcheck-mongo mongosh < .\schemas\mongo_indexes.js
```

### 3. Importer Cassandra

```powershell
docker cp .\schemas\cassandra_schema.cql carcheck-cassandra:/tmp/schema.cql
docker exec carcheck-cassandra cqlsh -f /tmp/schema.cql
docker cp .\data\cassandra\vehicle_telemetry.csv carcheck-cassandra:/tmp/vehicle_telemetry.csv
docker exec carcheck-cassandra cqlsh -e "USE carcheck; COPY vehicle_telemetry_by_car_day (car_id,event_day,event_time,log_id,engine_rpm,vehicle_speed_kmh,engine_temp_c,battery_voltage_v,engine_load_pct,throttle_pct,diagnostic_code) FROM '/tmp/vehicle_telemetry.csv' WITH HEADER=TRUE;"
```

### 4. Importer Neo4j

Les CSV du graphe sont montes dans `/var/lib/neo4j/import`. Ouvre Neo4j Browser et execute le contenu de `schemas/neo4j_import.cypher`.

### 5. Initialiser Redis

```powershell
py -m pip install redis
py .\redis\seed_redis.py
```

## Quelques requetes de demonstration

### MongoDB : nombre de visites par resultat

```javascript
db.technical_visits.aggregate([
  {$group: {_id: "$result", total: {$sum: 1}}},
  {$sort: {total: -1}}
])
```

### Cassandra : historique des mesures d'une voiture pour un jour

```sql
SELECT event_time, engine_rpm, vehicle_speed_kmh, engine_temp_c, diagnostic_code
FROM vehicle_telemetry_by_car_day
WHERE car_id = 'CAR00001' AND event_day = '2026-11-01';
```

### Neo4j : voitures avec defauts majeurs

```cypher
MATCH (c:Car)-[:HAS_VISIT]->(v:Visit)-[:FOUND]->(d:Defect)
WHERE d.severity IN ['majeure','critique']
RETURN c.brand, c.model, count(d) AS nombre_defauts
ORDER BY nombre_defauts DESC LIMIT 10;
```

### Redis : consulter les KPIs caches

```text
GET dashboard:summary
GET car:CAR00001:latest_inspection
```

## Regenerer / agrandir les donnees

Le script `generate_dataset.py` permet de changer les volumes (voir les constantes au debut du script). Il utilise uniquement la bibliotheque standard de Python.


## Sources de donnees reelles

Consulte `EXTERNAL_DATASETS.md` pour les datasets publics recommandes (DVSA MOT, Automotive Faults, KIT OBD-II, LEVIN, CarDD, DVM-CAR et UCI), leur usage dans chaque SGBD et leurs limites.

## Photos incluses dans cette version

Cette version ajoute **9 images synthétiques de démonstration** : 3 vues de véhicules et 6 exemples de défauts visuels. Elles sont rangées dans `data/images/`. Les métadonnées sont disponibles dans `data/mongodb/car_images.json` et les constats visuels dans `data/mongodb/visual_findings.json`. Les identifiants photo sont aussi référencés dans `cars.json` et `technical_visits.json`.

> Important : ces images sont générées artificiellement. Elles servent à tester l'affichage des photos et les relations entre les collections. Elles ne sont pas des photos réelles annotées et ne conviennent pas à l'entraînement/à l'évaluation d'un modèle de computer vision.

### Importer les deux collections photo dans MongoDB

```powershell
docker exec carcheck-mongo mongoimport --db carcheck --collection car_images --file /seed/mongodb/car_images.json --jsonArray
docker exec carcheck-mongo mongoimport --db carcheck --collection visual_findings --file /seed/mongodb/visual_findings.json --jsonArray
```

Les chemins `image_path` sont relatifs à la racine du projet et `url_path` donne le chemin web (`/images/...`). Pour une application FastAPI lancée depuis le dossier projet, montez `data/images` avec `StaticFiles(directory='data/images')` sur `/images`. Les images ne sont pas stockées directement dans MongoDB : MongoDB conserve les métadonnées et les chemins, tandis que les fichiers restent dans `data/images/`.

Consultez `data/images/IMAGE_NOTES_FR.md` pour les détails.

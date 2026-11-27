import os, csv, json, random, zipfile, shutil
from pathlib import Path
from datetime import datetime, timedelta, date

random.seed(42)
BASE = Path(__file__).resolve().parent / 'generated_data'
if BASE.exists():
    shutil.rmtree(BASE)
for p in [BASE/'data'/'csv', BASE/'data'/'mongodb', BASE/'data'/'cassandra', BASE/'data'/'neo4j'/'import', BASE/'redis', BASE/'schemas']:
    p.mkdir(parents=True, exist_ok=True)

# ---------- helpers ----------
def write_csv(path, rows, fields=None):
    rows = list(rows)
    if fields is None:
        fields = list(rows[0].keys()) if rows else []
    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        w.writeheader(); w.writerows(rows)

def write_json(path, obj):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)

def iso(dt):
    return dt.strftime('%Y-%m-%dT%H:%M:%S')

def clamp(x, a, b): return max(a, min(b, x))

first_names = ['Amine','Yassine','Ahmed','Mohamed','Sami','Omar','Fares','Karim','Nour','Youssef','Meriem','Sirine','Ines','Rania','Salma','Aya','Mariem','Lina','Sarra','Mouna','Hana','Rim','Aymen','Malek','Seif']
last_names = ['Ben Ali','Trabelsi','Gharbi','Mansouri','Jebali','Khelifi','Bouzid','Ayari','Chaabane','Belaid','Ben Amor','Dridi','Saidi','Kammoun','Haddad','Ben Salah','Mejri','Bouaziz','Abid','Baccouche']
cities = ['Tunis','Ariana','Ben Arous','Manouba','Sfax','Sousse','Monastir','Nabeul','Bizerte','Gabès','Kairouan','Mahdia','Médenine','Gafsa','Tataouine']
car_catalog = {
 'Renault':['Clio','Symbol','Megane','Captur'], 'Peugeot':['208','301','308','2008'],
 'Volkswagen':['Polo','Golf','Tiguan','Passat'], 'Fiat':['Punto','Tipo','500'],
 'Hyundai':['i10','i20','i30','Tucson'], 'Kia':['Picanto','Rio','Sportage'],
 'Toyota':['Yaris','Corolla','Auris'], 'Ford':['Fiesta','Focus','EcoSport'],
 'Citroen':['C3','C-Elysee','C4'], 'Dacia':['Logan','Sandero','Duster'],
 'Mercedes-Benz':['Classe A','Classe C'], 'BMW':['Serie 1','Serie 3'],
 'Nissan':['Micra','Qashqai'], 'Seat':['Ibiza','Leon']}
fuels = ['essence','diesel','hybride','electrique']
transmissions = ['manuelle','automatique']
center_names = ['Auto Test Tunis Centre','Visite Technique Ariana','Centre Contrôle Sfax','Auto Sécurité Sousse','Centre Technique Ben Arous','Visite Technique Nabeul','Contrôle Monastir','Auto Test Bizerte','Centre Technique Gabès','Visite Technique Kairouan','Contrôle Mahdia','Auto Sécurité Manouba']
garage_names = ['Garage El Amen','Auto Service Plus','Garage Moderne','MecaPro','Expert Auto','Garage Central','Auto Diagnostic TN','Moteur & Frein','CarCare','Garage du Lac','Speedy Service','Meca Expert']

# Users
users=[]
for i in range(1,401):
    fn=random.choice(first_names); ln=random.choice(last_names)
    role = 'proprietaire' if i <= 350 else ('technicien' if i <= 390 else 'admin')
    users.append({'user_id':f'USR{i:05d}','full_name':f'{fn} {ln}','email':f'user{i:04d}@example.com','phone':f'+216 {random.randint(20,99)} {random.randint(100,999)} {random.randint(100,999)}','city':random.choice(cities),'role':role,'created_at':iso(datetime(2024,1,1)+timedelta(days=random.randint(0,1050)))})
owner_ids=[u['user_id'] for u in users if u['role']=='proprietaire']
technician_ids=[u['user_id'] for u in users if u['role']=='technicien']

# Inspection centers and garages
centers=[]
for i in range(1,13):
    centers.append({'center_id':f'CTR{i:03d}','name':center_names[i-1],'city':cities[(i*2)%len(cities)],'address':f'{random.randint(1,120)} Avenue {random.choice(["de la République","Habib Bourguiba","de l Environnement","du 14 Janvier"])}','phone':f'+216 7{random.randint(0,9)} {random.randint(100,999)} {random.randint(100,999)}','is_active':True})
garages=[]
for i in range(1,26):
    garages.append({'garage_id':f'GAR{i:03d}','name':random.choice(garage_names)+f' {i:02d}','city':random.choice(cities),'specialities':random.sample(['freinage','pneumatiques','moteur','electronique','suspension','echappement','carrosserie'], k=3),'average_rating':round(random.uniform(3.2,5.0),1),'is_active':random.random()>.08})

# Cars
cars=[]
for i in range(1,1001):
    brand=random.choice(list(car_catalog.keys())); model=random.choice(car_catalog[brand])
    year=random.randint(2006,2025)
    fuel=random.choices(fuels, weights=[45,42,8,5])[0]
    cars.append({'car_id':f'CAR{i:05d}','owner_id':random.choice(owner_ids),'brand':brand,'model':model,'manufacturing_year':year,'registration_number':f'{random.randint(1000,9999)} TU {random.randint(1000,9999)}','vin':f'TN{random.randrange(10**15):015d}','fuel_type':fuel,'transmission':random.choice(transmissions),'engine_capacity_cc':random.choice([998,1197,1248,1390,1461,1598,1798,1995]),'current_mileage_km':0,'color':random.choice(['blanc','noir','gris','bleu','rouge','argent','beige']),'created_at':iso(datetime(2024,1,1)+timedelta(days=random.randint(0,800)))})

# Visits, checks, defects, repairs
visits=[]; defects=[]; repairs=[]; visit_graph=[]; visit_center_edges=[]
defect_visit_edges=[]; repair_defect_edges=[]; repair_garage_edges=[]
now=datetime(2026,11,27,12,0,0)
check_specs = [
    ('freinage','efficacite_freinage','%',50, 'Majeure','Critique'),
    ('pneumatiques','profondeur_sculpture','mm',1.6,'Mineure','Majeure'),
    ('emissions','co_co2','%',0.5,'Moderee','Majeure'),
    ('suspension','jeu_suspension','mm',10,'Moderee','Majeure'),
    ('direction','jeu_direction','mm',10,'Moderee','Majeure'),
    ('eclairage','feux_fonctionnels','bool',1,'Mineure','Majeure'),
    ('securite','ceintures_fonctionnelles','bool',1,'Mineure','Majeure'),
    ('visibilite','etat_pare_brise','score_0_10',6,'Mineure','Majeure')]

def make_checks(car, mileage, visit_date):
    age=max(0,visit_date.year-car['manufacturing_year'])
    risk=clamp((age/22)*0.45 + (mileage/250000)*0.45 + random.random()*0.18,0,1.15)
    checks=[]
    # brake performance: lower with mileage/age
    brake=round(clamp(86 - age*0.65 - mileage/65000*4 + random.gauss(0,7), 25, 98),1)
    checks.append(('freinage','efficacite_freinage',brake,'%', 'conforme' if brake>=50 else 'defaillant', 'Efficacité du freinage'))
    tire=round(clamp(7.5 - mileage/55000*1.8 - age*0.045 + random.gauss(0,1.15),0.4,9),1)
    checks.append(('pneumatiques','profondeur_sculpture',tire,'mm','conforme' if tire>=2.3 else ('alerte' if tire>=1.6 else 'defaillant'),'Profondeur des sculptures'))
    emission=round(clamp((0.12 if car['fuel_type'] in ['essence','hybride'] else 0.18) + risk*0.45 + random.random()*0.22,0.02,2.5),2)
    checks.append(('emissions','co_co2',emission,'%','conforme' if emission<=0.5 else ('alerte' if emission<=1.0 else 'defaillant'),'Mesure CO indicative'))
    suspension=round(clamp(3 + age*0.25 + mileage/50000*1.1 + random.gauss(0,2),0.5,25),1)
    checks.append(('suspension','jeu_suspension',suspension,'mm','conforme' if suspension<=10 else ('alerte' if suspension<=12 else 'defaillant'),'Jeu de suspension'))
    steering=round(clamp(2.5 + age*0.18 + mileage/65000*0.9 + random.gauss(0,1.7),0.5,22),1)
    checks.append(('direction','jeu_direction',steering,'mm','conforme' if steering<=10 else ('alerte' if steering<=12 else 'defaillant'),'Jeu de direction'))
    lights_ok=random.random() > (0.015 + risk*0.06)
    checks.append(('eclairage','feux_fonctionnels',lights_ok,'bool','conforme' if lights_ok else 'defaillant','Fonctionnement des feux'))
    belts_ok=random.random() > (0.008 + risk*0.025)
    checks.append(('securite','ceintures_fonctionnelles',belts_ok,'bool','conforme' if belts_ok else 'defaillant','Fonctionnement des ceintures'))
    wind=round(clamp(9 - age*0.035 - risk*1.2 + random.gauss(0,0.9),0,10),1)
    checks.append(('visibilite','etat_pare_brise',wind,'score_0_10','conforme' if wind>=6 else ('alerte' if wind>=4 else 'defaillant'),'Etat du pare-brise'))
    return checks

visit_num=0; defect_num=0; repair_num=0
for car in cars:
    n_visits=random.randint(1,5)
    dates=sorted([datetime(2024,1,1)+timedelta(days=random.randint(0,1050)) for _ in range(n_visits)])
    base_mileage=random.randint(8000,180000)
    last_mileage=base_mileage
    for dt in dates:
        visit_num+=1
        elapsed=max(0,(dt-dates[0]).days)
        mileage=max(last_mileage,base_mileage+int(elapsed*random.uniform(20,55))+random.randint(0,1500))
        last_mileage=mileage
        checks_raw=make_checks(car,mileage,dt)
        check_objs=[]; visit_defects=[]
        for cat,metric,val,unit,status,label in checks_raw:
            check_objs.append({'category':cat,'metric':metric,'label':label,'value':val,'unit':unit,'status':status})
            if status!='conforme':
                defect_num+=1
                severity = ('critique' if status=='defaillant' and cat in ['freinage','securite'] else
                            'majeure' if status=='defaillant' else
                            'moderee' if cat in ['freinage','emissions','suspension','direction'] else 'mineure')
                did=f'DEF{defect_num:06d}'
                defect={'defect_id':did,'visit_id':f'VIS{visit_num:06d}','car_id':car['car_id'],'category':cat,'code':f'{cat.upper()}_{random.randint(1,8):02d}','description':f'{label} : valeur observée {val} {unit}','severity':severity,'status':random.choice(['ouvert','a_traiter','diagnostique']),'detected_at':iso(dt)}
                defects.append(defect); visit_defects.append(defect)
                defect_visit_edges.append({'visit_id':f'VIS{visit_num:06d}','defect_id':did})
        severe=any(d['severity'] in ['critique','majeure'] for d in visit_defects)
        minor=bool(visit_defects)
        result='non_conforme' if severe else ('conforme_avec_observation' if minor else 'conforme')
        score=clamp(100-sum(25 if d['severity']=='critique' else 15 if d['severity']=='majeure' else 7 if d['severity']=='moderee' else 3 for d in visit_defects),0,100)
        vid=f'VIS{visit_num:06d}'; center=random.choice(centers); tech=random.choice(technician_ids)
        v={'visit_id':vid,'car_id':car['car_id'],'owner_id':car['owner_id'],'center_id':center['center_id'],'technician_id':tech,'visit_date':iso(dt),'mileage_km':mileage,'result':result,'score':score,'checks':check_objs,'defect_ids':[d['defect_id'] for d in visit_defects],'estimated_total_repair_cost_tnd':0,'next_visit_due':(dt+timedelta(days=365)).strftime('%Y-%m-%d')}
        visits.append(v); visit_graph.append({'visit_id':vid,'car_id':car['car_id'],'visit_date':iso(dt),'result':result,'score':score})
        visit_center_edges.append({'visit_id':vid,'center_id':center['center_id']})
        # repairs for 60% of identified defects; 80% of those marked completed
        visit_cost=0
        for d in visit_defects:
            if random.random()<0.62:
                repair_num+=1; rid=f'REP{repair_num:06d}'; garage=random.choice(garages)
                cost_ranges={'critique':(300,1800),'majeure':(180,1200),'moderee':(80,600),'mineure':(25,250)}
                cost=random.randint(*cost_ranges[d['severity']])
                status=random.choices(['terminee','en_cours','devis_en_attente'],weights=[0.78,0.12,0.10])[0]
                repdate=dt+timedelta(days=random.randint(1,45))
                r={'repair_id':rid,'defect_id':d['defect_id'],'visit_id':vid,'car_id':car['car_id'],'garage_id':garage['garage_id'],'repair_date':iso(repdate),'description':f'Reparation : {d["category"]}','cost_tnd':cost,'duration_hours':round(random.uniform(0.5,8),1),'status':status,'warranty_days':random.choice([30,90,180,365])}
                repairs.append(r); visit_cost += cost
                repair_defect_edges.append({'defect_id':d['defect_id'],'repair_id':rid})
                repair_garage_edges.append({'repair_id':rid,'garage_id':garage['garage_id']})
        v['estimated_total_repair_cost_tnd']=visit_cost
    car['current_mileage_km']=last_mileage

# Appointments
appointments=[]
for i in range(1,1101):
    car=random.choice(cars); center=random.choice(centers)
    appt_date=now+timedelta(days=random.randint(-180,100))
    status=random.choices(['confirmee','terminee','annulee','en_attente'],weights=[25,45,10,20])[0]
    appointments.append({'appointment_id':f'APT{i:05d}','car_id':car['car_id'],'owner_id':car['owner_id'],'center_id':center['center_id'],'appointment_date':iso(appt_date),'status':status,'service_type':random.choice(['visite_periodique','contre_visite','diagnostic_preventif'])})

# Telemetry / Cassandra: 160 cars, 180 events each = 28,800
telemetry=[]
obd_codes=['','P0300','P0420','P0171','P0128','P0455']
selected_cars=random.sample(cars,160)
lognum=0
for car in selected_cars:
    dt0=now-timedelta(days=random.randint(1,35))
    for j in range(180):
        lognum+=1; ts=dt0+timedelta(minutes=j*random.randint(1,4))
        rpm=int(clamp(random.gauss(2100,800),600,6500))
        speed=round(clamp(random.gauss(48,27),0,160),1)
        temp=round(clamp(random.gauss(91,9)+(7 if car['manufacturing_year']<2012 else 0),55,130),1)
        voltage=round(clamp(random.gauss(13.9,0.65),10.5,15.2),2)
        load=round(clamp(random.gauss(42,19),0,100),1)
        throttle=round(clamp(random.gauss(25,17),0,100),1)
        code=random.choices(obd_codes,weights=[92,2,1.5,1.5,1.5,1.5])[0]
        telemetry.append({'log_id':f'LOG{lognum:07d}','car_id':car['car_id'],'event_day':ts.strftime('%Y-%m-%d'),'event_time':iso(ts),'engine_rpm':rpm,'vehicle_speed_kmh':speed,'engine_temp_c':temp,'battery_voltage_v':voltage,'engine_load_pct':load,'throttle_pct':throttle,'diagnostic_code':code})

# Redis initial cache (latest inspection per car and dashboard stats)
latest={}
for v in visits:
    if v['car_id'] not in latest or v['visit_date']>latest[v['car_id']]['visit_date']:
        latest[v['car_id']]=v
cache_items=[]
for cid,v in latest.items():
    cache_items.append({'key':f'car:{cid}:latest_inspection','value':json.dumps({'visit_id':v['visit_id'],'date':v['visit_date'],'result':v['result'],'score':v['score']},ensure_ascii=False),'ttl_seconds':86400})
summary={'total_cars':len(cars),'total_visits':len(visits),'conforme':sum(v['result']=='conforme' for v in visits),'conforme_avec_observation':sum(v['result']=='conforme_avec_observation' for v in visits),'non_conforme':sum(v['result']=='non_conforme' for v in visits),'total_defects':len(defects),'total_repairs':len(repairs)}
cache_items.append({'key':'dashboard:summary','value':json.dumps(summary,ensure_ascii=False),'ttl_seconds':3600})
write_json(BASE/'redis'/'redis_seed.json',cache_items)

# Write source CSVs
write_csv(BASE/'data'/'csv'/'users.csv',users)
write_csv(BASE/'data'/'csv'/'cars.csv',cars)
write_csv(BASE/'data'/'csv'/'inspection_centers.csv',centers)
write_csv(BASE/'data'/'csv'/'garages.csv',garages)
write_csv(BASE/'data'/'csv'/'appointments.csv',appointments)
write_csv(BASE/'data'/'csv'/'defects.csv',defects)
write_csv(BASE/'data'/'csv'/'repairs.csv',repairs)
write_csv(BASE/'data'/'csv'/'technical_visits_flat.csv',[{k:v[k] for k in ['visit_id','car_id','owner_id','center_id','technician_id','visit_date','mileage_km','result','score','estimated_total_repair_cost_tnd','next_visit_due']} for v in visits])

# Mongo import JSON arrays
for name,obj in [('users',users),('cars',cars),('inspection_centers',centers),('garages',garages),('appointments',appointments),('technical_visits',visits),('defects',defects),('repairs',repairs)]:
    write_json(BASE/'data'/'mongodb'/f'{name}.json',obj)

# Cassandra CSV
write_csv(BASE/'data'/'cassandra'/'vehicle_telemetry.csv',telemetry,fields=['car_id','event_day','event_time','log_id','engine_rpm','vehicle_speed_kmh','engine_temp_c','battery_voltage_v','engine_load_pct','throttle_pct','diagnostic_code'])

# Neo4j import CSVs
write_csv(BASE/'data'/'neo4j'/'import'/'cars.csv',[{'car_id':c['car_id'],'brand':c['brand'],'model':c['model'],'manufacturing_year':c['manufacturing_year'],'fuel_type':c['fuel_type'],'owner_id':c['owner_id']} for c in cars])
write_csv(BASE/'data'/'neo4j'/'import'/'visits.csv',visit_graph)
write_csv(BASE/'data'/'neo4j'/'import'/'defects.csv',[{'defect_id':d['defect_id'],'category':d['category'],'severity':d['severity'],'status':d['status']} for d in defects])
write_csv(BASE/'data'/'neo4j'/'import'/'repairs.csv',[{'repair_id':r['repair_id'],'cost_tnd':r['cost_tnd'],'status':r['status']} for r in repairs])
write_csv(BASE/'data'/'neo4j'/'import'/'garages.csv',[{'garage_id':g['garage_id'],'name':g['name'],'city':g['city']} for g in garages])
write_csv(BASE/'data'/'neo4j'/'import'/'centers.csv',[{'center_id':c['center_id'],'name':c['name'],'city':c['city']} for c in centers])
write_csv(BASE/'data'/'neo4j'/'import'/'car_has_visit.csv',[{'car_id':v['car_id'],'visit_id':v['visit_id']} for v in visits])
write_csv(BASE/'data'/'neo4j'/'import'/'visit_found_defect.csv',defect_visit_edges)
write_csv(BASE/'data'/'neo4j'/'import'/'defect_fixed_by_repair.csv',repair_defect_edges)
write_csv(BASE/'data'/'neo4j'/'import'/'repair_performed_at_garage.csv',repair_garage_edges)
write_csv(BASE/'data'/'neo4j'/'import'/'visit_performed_at_center.csv',visit_center_edges)

# Cassandra schema
(BASE/'schemas'/'cassandra_schema.cql').write_text("""CREATE KEYSPACE IF NOT EXISTS carcheck WITH replication = {'class':'SimpleStrategy','replication_factor':1};
USE carcheck;
CREATE TABLE IF NOT EXISTS vehicle_telemetry_by_car_day (
  car_id text,
  event_day date,
  event_time timestamp,
  log_id text,
  engine_rpm int,
  vehicle_speed_kmh double,
  engine_temp_c double,
  battery_voltage_v double,
  engine_load_pct double,
  throttle_pct double,
  diagnostic_code text,
  PRIMARY KEY ((car_id, event_day), event_time, log_id)
) WITH CLUSTERING ORDER BY (event_time DESC, log_id ASC);
""",encoding='utf-8')

# Neo4j script
neo4j_cypher = """// A executer dans Neo4j Browser apres avoir monte data/neo4j/import vers /var/lib/neo4j/import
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
"""
(BASE/'schemas'/'neo4j_import.cypher').write_text(neo4j_cypher,encoding='utf-8')

# Mongo indexes
(BASE/'schemas'/'mongo_indexes.js').write_text("""use('carcheck');
db.cars.createIndex({car_id:1},{unique:true});
db.cars.createIndex({owner_id:1});
db.technical_visits.createIndex({visit_id:1},{unique:true});
db.technical_visits.createIndex({car_id:1,visit_date:-1});
db.technical_visits.createIndex({result:1,visit_date:-1});
db.defects.createIndex({car_id:1,category:1,severity:1});
db.repairs.createIndex({defect_id:1});
db.appointments.createIndex({owner_id:1,appointment_date:1});
""",encoding='utf-8')

# Redis seeder
(BASE/'redis'/'seed_redis.py').write_text("""import json, os
import redis
from pathlib import Path
host=os.getenv('REDIS_HOST','localhost'); port=int(os.getenv('REDIS_PORT','6379'))
r=redis.Redis(host=host,port=port,decode_responses=True)
items=json.loads((Path(__file__).with_name('redis_seed.json')).read_text(encoding='utf-8'))
for item in items:
    r.set(item['key'],item['value'],ex=item['ttl_seconds'])
print(f'{len(items)} cles Redis initialisees')
""",encoding='utf-8')

# Dataset metadata
metadata={'project':'CarCheck - Visites techniques automobiles','generated_at':iso(now),'synthetic_data':True,'note':'Toutes les donnees de ce pack sont synthetiques et destinees aux tests/TP. Les seuils de controle sont pedagogiques et ne representent pas une reglementation officielle tunisienne.','counts':{'users':len(users),'cars':len(cars),'inspection_centers':len(centers),'garages':len(garages),'appointments':len(appointments),'technical_visits':len(visits),'defects':len(defects),'repairs':len(repairs),'vehicle_telemetry_logs':len(telemetry)}}
write_json(BASE/'data'/'metadata.json',metadata)

# README in French
readme=f"""# CarCheck - Pack de donnees NoSQL (visite technique automobile)

## Contenu genere

Ce pack contient des donnees **synthetiques** coherentes pour developper et tester une application de gestion de visites techniques automobiles.

| Fichier / collection | Nombre d'enregistrements |
|---|---:|
"""
for k,v in metadata['counts'].items(): readme += f'| {k} | {v:,} |\n'
readme += """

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
docker exec -i carcheck-mongo mongosh < .\\schemas\\mongo_indexes.js
```

### 3. Importer Cassandra

```powershell
docker cp .\\schemas\\cassandra_schema.cql carcheck-cassandra:/tmp/schema.cql
docker exec carcheck-cassandra cqlsh -f /tmp/schema.cql
docker cp .\\data\\cassandra\\vehicle_telemetry.csv carcheck-cassandra:/tmp/vehicle_telemetry.csv
docker exec carcheck-cassandra cqlsh -e "USE carcheck; COPY vehicle_telemetry_by_car_day (car_id,event_day,event_time,log_id,engine_rpm,vehicle_speed_kmh,engine_temp_c,battery_voltage_v,engine_load_pct,throttle_pct,diagnostic_code) FROM '/tmp/vehicle_telemetry.csv' WITH HEADER=TRUE;"
```

### 4. Importer Neo4j

Les CSV du graphe sont montes dans `/var/lib/neo4j/import`. Ouvre Neo4j Browser et execute le contenu de `schemas/neo4j_import.cypher`.

### 5. Initialiser Redis

```powershell
py -m pip install redis
py .\\redis\\seed_redis.py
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
"""
(BASE/'README_FR.md').write_text(readme,encoding='utf-8')

# Docker compose
compose="""services:
  mongo:
    image: mongo:7.0
    container_name: carcheck-mongo
    ports: ["27017:27017"]
    volumes:
      - mongo_data:/data/db
      - ./data/mongodb:/seed/mongodb:ro
    restart: unless-stopped

  cassandra:
    image: cassandra:4.1
    container_name: carcheck-cassandra
    ports: ["9042:9042"]
    environment:
      CASSANDRA_CLUSTER_NAME: CarCheckCluster
      MAX_HEAP_SIZE: 512M
      HEAP_NEWSIZE: 100M
    volumes:
      - cassandra_data:/var/lib/cassandra
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    container_name: carcheck-redis
    ports: ["6379:6379"]
    command: ["redis-server", "--appendonly", "yes"]
    volumes:
      - redis_data:/data
    restart: unless-stopped

  neo4j:
    image: neo4j:5
    container_name: carcheck-neo4j
    ports: ["7474:7474", "7687:7687"]
    environment:
      NEO4J_AUTH: neo4j/carcheck12345
    volumes:
      - neo4j_data:/data
      - ./data/neo4j/import:/var/lib/neo4j/import
    restart: unless-stopped

volumes:
  mongo_data:
  cassandra_data:
  redis_data:
  neo4j_data:
"""
(BASE/'docker-compose.yml').write_text(compose,encoding='utf-8')

# Create a standalone reproducible generator by copying this builder, but with output root local to its script dir.
generator = Path('/mnt/data/build_carcheck_pack.py').read_text(encoding='utf-8')
generator = generator.replace("BASE = Path(__file__).resolve().parent / 'generated_data'", "BASE = Path(__file__).resolve().parent / 'generated_data'")
(BASE/'generate_dataset.py').write_text(generator,encoding='utf-8')

# Also provide examples for Power BI / dashboard KPIs
(BASE/'schemas'/'dashboard_kpis.md').write_text("""# KPIs proposes

1. Taux de conformite = visites `conforme` / total visites * 100.
2. Taux de contre-visite = visites `non_conforme` / total visites * 100.
3. Top defauts = compter les defauts par `category` et `severity`.
4. Cout moyen de reparation = moyenne de `cost_tnd` par mois / categorie.
5. Evolution des visites = nombre de visites par mois.
6. Risque selon kilometrage = taux de visites non conformes par tranche de kilometrage.
7. Performance des centres = volume de visites et taux de non-conformite par `center_id`.
8. Delai de reparation = difference entre `repair_date` et `detected_at` (en tenant compte du fait que les dates sont simulees).

Les taux doivent etre calcules a partir du meme perimetre temporel et le dashboard doit afficher la periode choisie.
""",encoding='utf-8')

# zip
zip_path=BASE.parent / 'CarCheck_NoSQL_Dataset_generated.zip'
if zip_path.exists(): zip_path.unlink()
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for f in BASE.rglob('*'):
        if f.is_file(): z.write(f, f.relative_to(BASE.parent))

print(json.dumps(metadata, ensure_ascii=False, indent=2))
print('ZIP',zip_path,zip_path.stat().st_size)

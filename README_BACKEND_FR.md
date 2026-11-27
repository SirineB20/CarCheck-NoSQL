# CarCheck - Backend FastAPI (starter)

Ce dossier est un squelette pédagogique de backend, aligné sur le dataset `CarCheck_NoSQL_Dataset_Complet_Avec_Photos`.
Il utilise les drivers synchrones pour faciliter l'apprentissage. Les routes FastAPI sont donc déclarées avec `def` (sauf l'upload de fichier).

## 1. Où placer le backend

Copier le dossier `backend/`, le fichier `requirements.txt` et `.env.example` à la racine de `CarCheck_NoSQL_Dataset/`, au même niveau que `data/`, `redis/`, `schemas/` et `docker-compose.yml`.

Créer ensuite `.env` à partir de `.env.example`.

## 2. Démarrer les bases

Dans un terminal PowerShell à la racine du dataset :

```powershell
docker compose up -d
docker compose ps
```

Avant de tester l'API, les données doivent avoir été importées dans MongoDB, Cassandra et Neo4j, et Redis initialisé avec le script du dataset.

## 3. Installer les dépendances Python

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
```

Si `.venv` existe déjà, ne pas la recréer : active-la simplement et installe les dépendances.

## 4. Démarrer FastAPI

Depuis la racine du dataset :

```powershell
uvicorn backend.main:app --reload
```

Documentation interactive : http://127.0.0.1:8000/docs
Test des connexions : http://127.0.0.1:8000/api/health

## 5. Endpoints principaux

- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me` (Bearer token)
- `GET /api/users`
- `GET /api/cars`
- `GET /api/cars/CAR00001`
- `POST /api/cars`
- `PATCH /api/cars/{car_id}`
- `DELETE /api/cars/{car_id}` (refuse si la voiture a un historique de visites)
- `GET /api/appointments`
- `POST /api/appointments`
- `GET /api/visits?car_id=CAR00001`
- `GET /api/visits/VIS000001`
- `POST /api/visits`
- `GET /api/defects?car_id=CAR00001`
- `POST /api/defects`
- `GET /api/repairs?car_id=CAR00001`
- `POST /api/repairs`
- `GET /api/images/IMG0001` (métadonnées)
- `GET /api/images/IMG0001/file` (fichier image)
- `POST /api/images/upload` (multipart: car_id, visit_id facultatif, file)
- `GET /api/telemetry/CAR00001?event_day=2026-11-01`
- `GET /api/graph/cars/CAR00001/defects`
- `GET /api/graph/defects/freinage/garages`
- `GET /api/dashboard/summary`

## 6. Rôle des bases

- MongoDB : utilisateurs, voitures, centres, garages, rendez-vous, visites, défauts, réparations et métadonnées des images.
- Cassandra : mesures OBD dans `vehicle_telemetry_by_car_day`, interrogées par `car_id` + `event_day`.
- Redis : cache du résumé analytique, clé `dashboard:summary:api` (60 secondes).
- Neo4j : exploration du graphe voiture -> visite -> défaut -> réparation -> garage.

## 7. Attention au jeu de données

Les données et les neuf images sont synthétiques. Les images servent à tester l'affichage et le rattachement aux voitures/visites. Les utilisateurs déjà présents dans le dataset n'ont pas de mot de passe : ils ne peuvent donc pas se connecter. Le module `auth` permet de créer de nouveaux comptes avec mot de passe haché (Argon2) et jeton JWT. Le CRUD `users` reste un module de gestion de profils. Avant une utilisation réelle, protéger les routes avec des rôles et renforcer la configuration des secrets.

## 8. Notes pédagogiques

- Les IDs créés par l'API sont au format préfixe + UUID, par exemple `CAR-...`; les IDs préchargés restent `CAR00001`, `VIS000001`, etc.
- Le module `health` vérifie les quatre connexions.
- Les opérations CRUD du squelette écrivent dans MongoDB. Les lectures spécialisées sont réparties vers Cassandra, Redis et Neo4j.
- Pour une application réellement multi-utilisateur, ajouter authentification/autorisation, validation métier plus stricte, journalisation, migrations, tests et configuration de secrets sécurisée.

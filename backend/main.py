from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from backend.config import IMAGE_DIR
from backend.database.mongodb import close_mongodb
from backend.database.cassandra import close_cassandra
from backend.database.neo4j_db import close_neo4j
from backend.routers import auth, users, cars, appointments, visits, defects, repairs, images, telemetry, graph, dashboard, health


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    close_mongodb()
    close_cassandra()
    close_neo4j()


app = FastAPI(
    title="CarCheck API",
    description="API de gestion des visites techniques automobiles avec MongoDB, Cassandra, Redis et Neo4j.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if IMAGE_DIR.exists():
    app.mount("/images", StaticFiles(directory=str(IMAGE_DIR)), name="images")

for module in [auth, users, cars, appointments, visits, defects, repairs, images, telemetry, graph, dashboard, health]:
    app.include_router(module.router, prefix="/api")


@app.get("/")
def root():
    return {"message": "Bienvenue dans CarCheck API", "docs": "/docs", "health": "/api/health"}

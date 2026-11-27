from fastapi import APIRouter, HTTPException, Query
from pymongo.errors import DuplicateKeyError
from backend.database.mongodb import db
from backend.schemas import UserCreate, UserUpdate
from backend.utils import make_id, now_iso, mongo_doc

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("")
def list_users(limit: int = Query(50, ge=1, le=200), skip: int = Query(0, ge=0), role: str | None = None):
    query = {"role": role} if role else {}
    docs = db.users.find(query, {"_id": 0}).skip(skip).limit(limit)
    return list(docs)


@router.get("/{user_id}")
def get_user(user_id: str):
    user = db.users.find_one({"user_id": user_id}, {"_id": 0})
    if not user:
        raise HTTPException(404, "Utilisateur introuvable")
    return user


@router.post("", status_code=201)
def create_user(payload: UserCreate):
    if db.users.find_one({"email": str(payload.email)}):
        raise HTTPException(409, "Cette adresse email existe déjà")
    user = payload.model_dump()
    user.update(user_id=make_id("USR"), created_at=now_iso())
    db.users.insert_one(user)
    return user


@router.patch("/{user_id}")
def update_user(user_id: str, payload: UserUpdate):
    changes = payload.model_dump(exclude_unset=True, exclude_none=True)
    if not changes:
        raise HTTPException(400, "Aucune modification fournie")
    result = db.users.update_one({"user_id": user_id}, {"$set": changes})
    if result.matched_count == 0:
        raise HTTPException(404, "Utilisateur introuvable")
    return db.users.find_one({"user_id": user_id}, {"_id": 0})

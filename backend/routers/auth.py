from datetime import datetime, timedelta, timezone
import jwt
from pwdlib import PasswordHash
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from backend.config import JWT_SECRET, JWT_ALGORITHM, JWT_EXPIRE_MINUTES
from backend.database.mongodb import db
from backend.schemas import RegisterRequest, LoginRequest
from backend.utils import make_id, now_iso

router = APIRouter(prefix="/auth", tags=["Authentication"])
password_hash = PasswordHash.recommended()
bearer = HTTPBearer(auto_error=False)


def create_access_token(user_id: str) -> str:
    expires = datetime.now(timezone.utc) + timedelta(minutes=JWT_EXPIRE_MINUTES)
    payload = {"sub": user_id, "exp": expires}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def get_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
    if credentials is None:
        raise HTTPException(401, "Token Bearer manquant")
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get("sub")
    except jwt.PyJWTError:
        raise HTTPException(401, "Token invalide ou expiré")
    user = db.users.find_one({"user_id": user_id}, {"_id": 0, "password_hash": 0})
    if not user:
        raise HTTPException(401, "Utilisateur introuvable")
    return user


@router.post("/register", status_code=201)
def register(payload: RegisterRequest):
    email = str(payload.email).lower()
    if db.users.find_one({"email": email}):
        raise HTTPException(409, "Cette adresse email existe déjà")
    user = {
        "user_id": make_id("USR"),
        "full_name": payload.full_name,
        "email": email,
        "phone": payload.phone,
        "city": payload.city,
        "role": "proprietaire",
        "created_at": now_iso(),
        "password_hash": password_hash.hash(payload.password),
    }
    db.users.insert_one(user)
    return {"user_id": user["user_id"], "full_name": user["full_name"], "email": email, "role": user["role"]}


@router.post("/login")
def login(payload: LoginRequest):
    user = db.users.find_one({"email": str(payload.email).lower()})
    # Les comptes du dataset importé n'ont pas de mot de passe : ils ne peuvent pas se connecter.
    if not user or not user.get("password_hash"):
        raise HTTPException(401, "Compte non authentifiable. Crée un compte depuis /auth/register.")
    if not password_hash.verify(payload.password, user["password_hash"]):
        raise HTTPException(401, "Email ou mot de passe incorrect")
    token = create_access_token(user["user_id"])
    return {"access_token": token, "token_type": "bearer", "user_id": user["user_id"], "role": user["role"]}


@router.get("/me")
def me(current_user: dict = Depends(get_current_user)):
    return current_user

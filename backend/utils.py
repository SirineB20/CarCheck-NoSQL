from datetime import datetime, timezone
from uuid import uuid4


def make_id(prefix: str) -> str:
    """Identifiant unique. Les données d'exemple gardent leurs IDs CAR00001, etc."""
    return f"{prefix}-{uuid4().hex[:12].upper()}"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def mongo_doc(document: dict) -> dict:
    """Convertit _id en chaîne pour les réponses JSON."""
    if not document:
        return document
    document = dict(document)
    document.pop("_id", None)
    return document

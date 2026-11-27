from pathlib import Path
from uuid import uuid4
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from backend.config import IMAGE_DIR, PROJECT_ROOT
from backend.database.mongodb import db
from backend.utils import make_id, now_iso

router = APIRouter(prefix="/images", tags=["Images"])
ALLOWED_TYPES = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}
MAX_BYTES = 8 * 1024 * 1024


@router.get("")
def list_images(car_id: str | None = None, visit_id: str | None = None):
    query = {}
    if car_id:
        query["car_id"] = car_id
    if visit_id:
        query["visit_id"] = visit_id
    return list(db.car_images.find(query, {"_id": 0}))


@router.get("/{image_id}")
def get_image_metadata(image_id: str):
    image = db.car_images.find_one({"image_id": image_id}, {"_id": 0})
    if not image:
        raise HTTPException(404, "Image introuvable")
    return image


@router.get("/{image_id}/file")
def get_image_file(image_id: str):
    image = db.car_images.find_one({"image_id": image_id})
    if not image:
        raise HTTPException(404, "Métadonnées image introuvables")
    path = (PROJECT_ROOT / image["image_path"]).resolve()
    try:
        path.relative_to(IMAGE_DIR.resolve())
    except ValueError:
        raise HTTPException(400, "Chemin image non autorisé")
    if not path.is_file():
        raise HTTPException(404, "Fichier image absent du serveur")
    return FileResponse(path)


@router.post("/upload", status_code=201)
async def upload_image(car_id: str = Form(...), visit_id: str | None = Form(None),
                       file: UploadFile = File(...)):
    if not db.cars.find_one({"car_id": car_id}):
        raise HTTPException(404, "Voiture introuvable")
    if visit_id and not db.technical_visits.find_one({"visit_id": visit_id, "car_id": car_id}):
        raise HTTPException(404, "Visite introuvable pour cette voiture")
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(415, "Formats autorisés : JPEG, PNG, WEBP")
    content = await file.read()
    if len(content) > MAX_BYTES:
        raise HTTPException(413, "Image trop volumineuse (maximum 8 Mo)")
    folder = IMAGE_DIR / "uploads"
    folder.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid4().hex}{ALLOWED_TYPES[file.content_type]}"
    destination = folder / filename
    destination.write_bytes(content)
    image_id = make_id("IMG")
    metadata = {
        "image_id": image_id, "car_id": car_id, "visit_id": visit_id,
        "image_type": "uploaded_inspection", "category": "a_classifier",
        "label_fr": file.filename or filename,
        "image_path": f"data/images/uploads/{filename}",
        "file_name": filename, "format": ALLOWED_TYPES[file.content_type][1:].upper(),
        "size_bytes": len(content), "source_type": "user_upload", "is_synthetic": False,
        "uploaded_at": now_iso(), "url_path": f"/images/uploads/{filename}"
    }
    db.car_images.insert_one(metadata)
    db.cars.update_one({"car_id": car_id}, {"$addToSet": {"image_ids": image_id}})
    if visit_id:
        db.technical_visits.update_one({"visit_id": visit_id}, {"$addToSet": {"image_ids": image_id}})
    metadata.pop("_id", None)
    return metadata

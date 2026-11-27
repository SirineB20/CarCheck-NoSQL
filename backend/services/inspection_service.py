from datetime import datetime, timezone
from backend.utils import make_id


def build_visit_document(payload: dict) -> dict:
    """Construit un document visite conforme aux champs du dataset CarCheck."""
    visit = dict(payload)
    visit["visit_id"] = make_id("VIS")
    visit["defect_ids"] = []
    visit["created_at"] = datetime.now(timezone.utc).isoformat()
    return visit


def build_inspection_report(visit: dict, defects: list[dict], images: list[dict]) -> dict:
    """Regroupe une visite, ses défauts et les métadonnées des photos."""
    return {
        "visit": visit,
        "defects": defects,
        "images": images,
        "defect_count": len(defects),
        "image_count": len(images),
    }

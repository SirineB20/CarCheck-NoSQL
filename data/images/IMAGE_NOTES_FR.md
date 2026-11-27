# Images du dataset CarCheck

Ce dossier contient 9 images synthétiques photoréalistes créées pour la démonstration de l'application.

- 3 vues générales de véhicules (avant, latérale, arrière).
- 6 vues de défauts visuels (fissure de pare-chocs, rayures, bosse, pare-brise fissuré, pneu usé, corrosion d'échappement).

## Fichiers de métadonnées

- `data/mongodb/car_images.json` : métadonnées des images, chemin, identifiant voiture et visite.
- `data/mongodb/visual_findings.json` : constats visuels liés aux 6 photos de défauts.
- `data/csv/car_images.csv` et `data/csv/visual_findings.csv` : équivalents CSV.
- `data/images/cars/` : photos générales des voitures.
- `data/images/inspection/` : photos des défauts et composants.

Les collections `cars` et `technical_visits` possèdent aussi des champs `image_ids`; la collection `cars` inclut `primary_image` pour les trois véhicules illustrés.

## Important

Toutes les images de ce pack sont générées artificiellement pour tester l'interface, les chargements de fichiers et les relations NoSQL. Elles ne sont pas des photographies de véhicules réels et ne portent pas d'annotations de segmentation ou de bounding boxes. Ne les utilisez pas comme vérité terrain pour entraîner ou évaluer un modèle de détection de dommages. Pour un entraînement visuel réel, consultez les datasets externes et leurs licences dans `EXTERNAL_DATASETS.md`.

## Servir les images avec FastAPI

```python
from fastapi.staticfiles import StaticFiles

app.mount('/images', StaticFiles(directory='data/images'), name='images')
```

Une image ayant `url_path: /images/inspection/damage_tire_wear_008.jpg` sera alors accessible via le serveur FastAPI.

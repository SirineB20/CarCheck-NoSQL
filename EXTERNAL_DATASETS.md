# Sources de donnees reelles pour enrichir CarCheck

Les fichiers du dossier `data/` sont synthetiques et peuvent etre utilises immediatement. Pour ajouter une partie issue de donnees reelles, voici les sources les plus utiles :

| Source | Ce que contient le dataset | Utilisation conseillee |
|---|---|---|
| DVSA MOT anonymised data (Royaume-Uni) | Tests techniques depuis 2005, resultats, marque/modele, kilometrage et raisons d'echec. Les extractions 2024 et 2025 sont proposees en ZIP. | Source principale pour importer de vrais controles et defauts dans MongoDB et analyser les taux d'echec. |
| Automotive Faults Dataset (Zenodo) | JSON de pannes, symptomes, procedures de diagnostic et resolutions, plus 4 schemas de diagnostic. | Enrichir le catalogue des defauts, les causes probables et les resolutions. |
| Automotive OBD-II Dataset (KIT) | Signaux mesures par OBD-II : temperature moteur, regime RPM, vitesse, debit d'air, position papillon, etc. | Donnees temporelles a charger dans Cassandra. |
| LEVIN Vehicle Telematics | Donnees OBD et capteurs sur environ 30 vehicules : regime, temperature, vitesse, tension, codes de diagnostic, accelerometre. | Alternative/complément pour Cassandra et analyses de conduite. |
| CarDD | 4 000 images de dommages automobiles et plus de 9 000 annotations de six categories de dommages. Telechargement soumis a un formulaire de licence. | Module optionnel de detection visuelle de dommages de carrosserie. |
| DVM-CAR | Caracteristiques de voitures, ventes, prix, annonces et environ 1,45 million d'images automobiles. Licence non commerciale pour recherche/enseignement. | Enrichir marques/modeles/caracteristiques et images de vehicules, pas les defauts techniques. |
| UCI Car Evaluation | 1 728 lignes, six criteres categoriels et une classe d'acceptabilite. | Petit dataset de demonstration pour classification, pas un dataset de visites techniques. |

## Liens officiels

- DVSA MOT : https://open.data.dvsa.gov.uk/mot-anonymised/index.html
- Automotive Faults Dataset : https://zenodo.org/records/15626055
- Automotive OBD-II Dataset (KIT) : https://publikationen.bibliothek.kit.edu/1000085073
- LEVIN Open Data : https://github.com/YunSolutions/levin-openData
- CarDD : https://cardd-ustc.github.io/
- DVM-CAR : https://deepvisualmarketing.github.io/
- UCI Car Evaluation : https://archive.ics.uci.edu/dataset/19/car+evaluation

## Recommandation d'integration

1. Prendre les MOT test results et failure items comme donnees historiques reelles de visites techniques.
2. Importer Automotive Faults JSON comme referentiel de diagnostic et resolution.
3. Charger les signaux KIT ou LEVIN dans Cassandra.
4. Garder les profils utilisateurs, centres tunisiens, rendez-vous et relations du graphe en donnees synthetiques dans le projet de cours.
5. Ne pas melanger les seuils/regles du Royaume-Uni avec les normes tunisiennes. Normaliser les champs et conserver `source_dataset`, `country` et `source_record_id` pour la tracabilite.

Attention : les datasets DVSA sont britanniques et les jeux OBD/CarDD/DVM ont leurs propres conditions d'utilisation. Consulter les licences et documentations avant toute redistribution.


## Datasets photographiques réels à télécharger séparément

Les 9 images fournies dans ce ZIP sont synthétiques et destinées à la démonstration. Pour une expérimentation de vision par ordinateur avec de vraies photographies, voici des sources à consulter :

1. **Car Parts and Car Damages Dataset – Humans in the Loop** : 1 812 images (998 pièces de voiture, 814 dommages) et 24 851 polygones; la page officielle indique une mise à disposition sous CC0 1.0, mais l'accès se fait via le formulaire de contact de la page. https://humansintheloop.org/resources/datasets/car-parts-and-car-damages-dataset/
2. **CarDD** : 4 000 images de dommages et plus de 9 000 instances annotées; le téléchargement nécessite d'accepter une licence et d'obtenir l'autorisation préalable. La licence limite notamment la redistribution. https://cardd-ustc.github.io/
3. **DVM-Car** : 1 451 784 images pour 899 modèles de voitures; l'archive complète est annoncée à 13,6 Go, avec un sous-ensemble d'images de face avant annoncé à 730 Mo. Consultez le manuel utilisateur et les conditions d'utilisation avant réutilisation. https://deepvisualmarketing.github.io/
4. **SYNDCAR** : dataset de dommages et de pièces automobiles publié sur Mendeley Data sous licence CC BY 4.0; archive ZIP annoncée à 2,98 Go. Respectez l'attribution et les conditions de la licence. https://data.mendeley.com/datasets/hzpj48krdt/1

Ne mélangez pas ces sources avec les images synthétiques du présent ZIP sans conserver leur provenance, leurs licences et leurs annotations.

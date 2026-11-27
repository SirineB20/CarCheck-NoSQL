# KPIs proposes

1. Taux de conformite = visites `conforme` / total visites * 100.
2. Taux de contre-visite = visites `non_conforme` / total visites * 100.
3. Top defauts = compter les defauts par `category` et `severity`.
4. Cout moyen de reparation = moyenne de `cost_tnd` par mois / categorie.
5. Evolution des visites = nombre de visites par mois.
6. Risque selon kilometrage = taux de visites non conformes par tranche de kilometrage.
7. Performance des centres = volume de visites et taux de non-conformite par `center_id`.
8. Delai de reparation = difference entre `repair_date` et `detected_at` (en tenant compte du fait que les dates sont simulees).

Les taux doivent etre calcules a partir du meme perimetre temporel et le dashboard doit afficher la periode choisie.

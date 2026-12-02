# Prétraitement des réservations hôtelières

Une ligne = une réservation. On lance `python main.py`. Le fichier brut n'est pas modifié. Après l'étape B, quatre fenêtres s'ouvrent : il faut les fermer pour que le programme continue. Les images restent dans `graphiques/`.

## À quoi sert chaque fichier

| Fichier | Utilité |
| --- | --- |
| `main.py` | Point de départ. Il appelle les fonctions ci-dessous, dans cet ordre, et ne fait aucun calcul. |
| `data_processing.py` | Change les données : lecture, nettoyage, nouvelles colonnes, export. Chaque fonction renvoie une copie. |
| `analysis.py` | Observe sans changer les données : comptages, statistiques, graphiques, comparaisons. |
| `data/hotel_bookings.csv` | Fichier brut. 119 390 lignes, 32 colonnes. Le programme le lit seulement. |
| `data/hotel_bookings_preprocessed.csv` | Fichier écrit à la fin. 86 627 lignes, 59 colonnes. |
| `graphiques/histogramme_lead_time.png` | La plupart des réservations sont faites peu de temps avant l'arrivée. |
| `graphiques/boxplot_adr.png` | À gauche, le prix 5 400 écrase le graphique. À droite, le zoom montre les prix habituels. |
| `graphiques/barres_market_segment.png` | Online TA est le segment le plus fréquent. |
| `graphiques/heatmap_correlation.png` | Lien le plus visible : 0,29 entre le délai et l'annulation. |
| `README.md` | Ce texte : le rôle des fichiers et le déroulement réel du programme. |

## Déroulement réel

`main.py` appelle les fonctions une par une. Le tableau de départ s'appelle `donnees`. À partir du nettoyage, la copie s'appelle `jeu`.

### A. On regarde, on ne change rien

1. `charger_donnees` lit `data/hotel_bookings.csv`. Le mot `NULL` dans `agent` et `company` devient un vrai manquant.
2. `afficher_dimensions` affiche 119 390 lignes et 32 colonnes.
3. `afficher_types` affiche le type de chaque colonne. `children`, `agent`, `company` et `adr` sont des décimaux, parce qu'ils contiennent des manquants.
4. `afficher_modalites` liste les variables texte. `country` a 177 pays : seuls les 5 plus fréquents sont affichés. `reservation_status_date` est une date, elle n'est pas comptée comme une catégorie.
5. `compter_valeurs_manquantes` : `company` 112 593 (94,31 %), `agent` 16 340 (13,69 %), `country` 488 (0,41 %), `children` 4. Total : 129 425 cases vides.
6. `compter_doublons` : 31 994 lignes identiques.
7. `compter_incoherences` : 180 réservations sans client, 715 sans nuit, 1 prix négatif (−6,38), 1 959 prix égaux à 0.
8. `examiner_extremes` : `lead_time` va de 0 à 737 jours, `adr` de −6,38 à 5 400.

### B. Statistiques et graphiques, encore sur le fichier brut

9. `calculer_statistiques` sur `adr` et `lead_time` : moyenne, médiane, quartiles, min, max, étendue, variance, écart-type, IQR, coefficient de variation.

| variable | moyenne | médiane | min | max | écart-type | CV |
| --- | --- | --- | --- | --- | --- | --- |
| adr | 101,83 | 94,58 | −6,38 | 5 400 | 50,54 | 0,50 |
| lead_time | 104,01 | 69 | 0 | 737 | 106,86 | 1,03 |

10. `interpreter_statistiques` : pour les deux, la moyenne est plus haute que la médiane. Des valeurs hautes tirent la moyenne.
11. `afficher_histogramme_lead_time` enregistre `graphiques/histogramme_lead_time.png`.
12. `afficher_boxplot_adr` enregistre `graphiques/boxplot_adr.png`.
13. `afficher_barres_market_segment` enregistre `graphiques/barres_market_segment.png`.
14. `afficher_heatmap_correlation` enregistre `graphiques/heatmap_correlation.png`.
15. `montrer_graphiques` ouvre les quatre fenêtres. Le programme attend qu'on les ferme.

### C. On corrige une copie

16. `supprimer_doublons` : 119 390 → 87 396 lignes.
17. `comparer_imputation_children` compare sans écrire. Médiane et mode valent tous les deux 0.
18. `comparer_imputation_country` compare sans écrire. Il reste 452 pays manquants. Le mode est PRT. L'utiliser monterait le Portugal à 27 905 lignes.
19. `imputer_children` écrit 0 dans les 4 cases vides. On choisit la médiane, car c'est un nombre.
20. `imputer_country` écrit `"Unknown"`. On n'invente pas le pays.
21. `imputer_agent_et_company` écrit 0. Ce 0 veut dire « pas d'agence » ou « pas de société ». Les colonnes sont gardées.
22. `supprimer_reservations_sans_client` retire 166 lignes (87 396 → 87 230).
23. `supprimer_adr_negatif` retire 1 ligne (87 230 → 87 229).
24. `supprimer_sejours_sans_nuit` retire 591 lignes (87 229 → 86 638). Les prix égaux à 0 qui restent sont gardés : séjour offert, pas une erreur de signe.
25. `comparer_outliers` sur `adr`, seuil 3 : 2 511 valeurs hors de l'intervalle IQR (bornes −19,41 et 226,74), 655 au-delà du Z-score.
26. `comparer_outliers` sur `lead_time`, seuil 3 : 2 353 valeurs hors IQR (bornes −159 et 297), 1 043 au-delà du Z-score.
27. `plafonner_adr` ramène les 2 511 prix au-dessus de 226,74 à cette borne. Les longs délais ne sont pas touchés : un délai élevé reste une vraie réservation.
28. `supprimer_doublons` une seconde fois : le plafond a rendu 11 lignes identiques. 86 638 → 86 627.

### D. On ajoute des colonnes

Le nombre de lignes ne change plus. `reservation_status` dit déjà si le client a annulé. Le programme ne s'en sert pas pour prédire `is_canceled`.

29. `ajouter_date_arrivee` convertit le mois anglais en numéro, crée `date_arrivee`, puis `jour_semaine` (0 = lundi) et `trimestre`.
30. `ajouter_variables_sejour` crée `total_nights`, `total_guests` et `total_price` (`adr` × nuits).
31. `ajouter_classes_lead_time` découpe `lead_time` en 4 classes, avec `cut` et avec `qcut`.
32. `comparer_classes_lead_time` affiche les effectifs. `cut` : 74 392, 11 496, 690, 49. `qcut` : 22 424, 21 216, 21 516, 21 471.
33. `encoder_hotel` crée `hotel_resort` : City Hotel = 0, Resort Hotel = 1.
34. `regrouper_pays` garde les 10 pays les plus fréquents. Le reste, y compris `"Unknown"`, devient `"Autre"` dans `pays_groupe`.
35. `encoder_variables_nominales` ajoute une colonne 0/1 par modalité de `market_segment` (8) et de `customer_type` (4). Ces variables n'ont pas d'ordre.
36. `ajouter_mises_a_echelle` sur `adr` ajoute `adr_minmax` (de 0 à 1) et `adr_standard` (moyenne 0, écart-type 1). La colonne `adr` en euros reste.
37. `ajouter_mises_a_echelle` fait la même chose pour `lead_time`. Le délai standardisé monte encore jusqu'à 7,30, parce que les longs délais ont été gardés.
38. `comparer_mises_a_echelle` affiche min, max, moyenne et écart-type avant et après.

Les 59 colonnes viennent de : 32 d'origine + 4 pour la date + 3 pour le séjour + 2 classes + 1 hôtel + 1 pays + 12 colonnes 0/1 + 4 mises à l'échelle.

### E. On vérifie et on enregistre

39. `verifier_qualite` contrôle : 0 doublon, 0 manquant dans `children`, `country`, `agent` et `company`, au moins 1 nuit, au moins 1 client, prix ≥ 0, aucune date manquante. Si un contrôle échoue, le programme s'arrête.
40. `comparer_avant_apres` affiche 119 390 → 86 627 lignes, 32 → 59 colonnes, 129 425 → 0 valeurs manquantes.
41. `exporter_donnees` écrit `data/hotel_bookings_preprocessed.csv`, sans la colonne d'index de pandas.

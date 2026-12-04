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
| `README.md` | Ce texte : le rôle des fichiers, le choix des variables, et le déroulement réel du programme. |

## Pourquoi ces variables

Le fichier décrit une réservation : qui vient, quand, par quel canal, à quel prix, et si le séjour a été annulé. Le programme ne traite pas les 32 colonnes de la même façon. Il regarde d'abord tout le tableau, puis il concentre les statistiques, les graphiques et les transformations sur les colonnes qui posent un problème de qualité ou qui servent à décrire le séjour.

### Colonnes observées en détail

| Colonne | Pourquoi elle est analysée |
| --- | --- |
| `lead_time` | Délai en jours entre la réservation et l'arrivée. C'est un nombre continu, de 0 à 737, avec une longue traîne : beaucoup de réservations de dernière minute, quelques réservations très anticipées. La moyenne (104) dépasse la médiane (69) et le coefficient de variation dépasse 1. C'est pour ça qu'on calcule ses statistiques, qu'on trace l'histogramme, qu'on cherche ses valeurs extrêmes, et qu'on la met ensuite à l'échelle. On ne la plafonne pas : un long délai reste une vraie réservation. |
| `adr` | Prix moyen d'une nuit. C'est l'autre nombre continu du séjour, et le seul qui contient une erreur de signe (−6,38) et une valeur qui écrase tout le reste (5 400). Les statistiques, le boxplot et la détection d'outliers servent à décider quoi en faire : supprimer le négatif, garder les prix à 0, plafonner le haut. |
| `market_segment` | Canal commercial (Online TA, Offline TA/TO, Direct, Groups, Corporate, etc.). Ce n'est pas un nombre : un diagramme en barres montre quel canal apporte les réservations. Online TA domine. Cette colonne est ensuite encodée en 0/1, parce que ses modalités n'ont pas d'ordre. |
| `is_canceled` | 1 si la réservation est annulée, 0 sinon. Elle entre dans la heatmap pour voir si le délai, le prix, la durée ou les demandes spéciales sont liés linéairement à l'annulation. Le lien le plus net est avec `lead_time` (environ 0,29) : plus on réserve tôt, plus l'annulation est fréquente. Les autres liens restent faibles. |
| `stays_in_week_nights`, `stays_in_weekend_nights` | Nuits en semaine et nuits de week-end, séparées dans le fichier brut. Elles entrent dans la heatmap parce que la durée du séjour peut être liée au prix et à l'annulation. Plus tard, on les additionne dans `total_nights` : une seule durée, utilisable pour le prix du séjour. |
| `adults` | Nombre d'adultes. Avec `children` et `babies`, il sert à repérer les réservations sans personne. Il est dans la heatmap parce que la taille du groupe peut être liée au prix. |
| `total_of_special_requests` | Nombre de demandes spéciales. Colonne numérique simple, liée au comportement du client. Elle est dans la heatmap pour la comparer à l'annulation et au délai, sans la transformer. |
| `children`, `country`, `agent`, `company` | Ce sont les seules colonnes avec des manquants. On les compte avant de choisir comment les remplir : médiane pour `children`, `"Unknown"` pour `country`, 0 pour `agent` et `company`. |
| Toutes les colonnes texte sauf `reservation_status_date` | `afficher_modalites` les liste pour voir combien de catégories chacune a. `country` en a 177 : trop pour tout afficher et trop pour une colonne 0/1 par pays. `reservation_status_date` est une date écrite en texte, pas une catégorie métier, donc elle est exclue de ce comptage. |

### Colonnes de la heatmap, et pourquoi pas les autres nombres

La heatmap ne prend que sept colonnes numériques : `lead_time`, `adr`, `stays_in_week_nights`, `stays_in_weekend_nights`, `adults`, `is_canceled`, `total_of_special_requests`.

Ce choix réunit trois choses : le délai, le prix, la composition et la durée du séjour, et le fait d'annuler. On cherche un lien linéaire entre elles, avant toute correction. `agent` et `company` sont des identifiants, pas des grandeurs : une corrélation n'aurait pas de sens. `arrival_date_year` et le jour du mois sont des repères de calendrier, pas des mesures du séjour. Les colonnes déjà en 0/1 (`is_repeated_guest`, places de parking) et les historiques (`previous_cancellations`) ne sont pas dans cette matrice : le graphique reste lisible et porte sur le séjour lui-même.

### Colonnes créées, et à partir de quoi

| Nouvelle colonne | Colonnes d'origine | Pourquoi |
| --- | --- | --- |
| `mois` | `arrival_date_month` | Le mois est un nom anglais (`July`). Un numéro est nécessaire pour construire une date. |
| `date_arrivee` | `arrival_date_year`, `mois`, `arrival_date_day_of_month` | Les trois morceaux séparés deviennent une seule date. On peut alors vérifier qu'aucune date n'est manquante. |
| `jour_semaine` | `date_arrivee` | 0 = lundi, 6 = dimanche. Le jour d'arrivée n'était pas dans le fichier. Il sert à distinguer semaine et week-end sans relire le calendrier. |
| `trimestre` | `date_arrivee` | Regroupe l'année en 4 saisons de réservation. Le numéro de semaine (`arrival_date_week_number`) reste dans le fichier, mais il est trop fin pour ce regroupement. |
| `total_nights` | `stays_in_weekend_nights` + `stays_in_week_nights` | Le fichier sépare week-end et semaine. La durée totale sert à supprimer les séjours de 0 nuit et à calculer le prix du séjour. |
| `total_guests` | `adults` + `children` + `babies` | Une réservation sans aucun client ne décrit pas un séjour. Cette somme sert au filtre, puis elle reste comme taille du groupe. |
| `total_price` | `adr` × `total_nights` | Estimation du montant du séjour. Elle n'existe pas dans le brut : on n'a que le prix d'une nuit. |
| `lead_time_cut` | `lead_time`, 4 classes de même largeur | Découpe 0–737 jours en 4 intervalles égaux. À cause de la traîne, presque tout le monde tombe dans la première classe (74 392, 11 496, 690, 49). |
| `lead_time_qcut` | `lead_time`, 4 quantiles | Même nombre de réservations par classe (environ 21 000 à 22 000). On garde les deux découpages pour montrer que, sur un délai très étalé, des classes de largeur égale ne séparent pas les clients. |
| `hotel_resort` | `hotel` | Deux hôtels seulement. City Hotel = 0, Resort Hotel = 1. Une colonne 0/1 suffit ; un encodage à plusieurs colonnes serait redondant. |
| `pays_groupe` | `country` | 177 pays. Une colonne 0/1 par pays en créerait autant, la plupart presque vides. On garde les 10 pays les plus fréquents ; le reste, y compris `"Unknown"`, devient `"Autre"`. |
| 8 colonnes `market_segment_*` | `market_segment` | 8 modalités sans ordre (Online TA n'est pas « plus grand » que Direct). On ajoute une colonne 0/1 par modalité. On ne les numérote pas 1, 2, 3. |
| 4 colonnes `customer_type_*` | `customer_type` | Même raison : Transient, Contract, Transient-Party et Group ne forment pas une échelle. |
| `adr_minmax`, `adr_standard` | `adr` | Le prix est en euros, le délai en jours : les échelles ne sont pas comparables. Min-Max ramène `adr` entre 0 et 1. La version standardisée a une moyenne 0 et un écart-type 1. La colonne `adr` en euros est conservée. |
| `lead_time_minmax`, `lead_time_standard` | `lead_time` | Même traitement. Les longs délais n'ont pas été plafonnés, donc la version standardisée monte encore jusqu'à 7,30. |

`arrival_date_week_number` n'est pas réutilisée : `mois`, `jour_semaine` et `trimestre` couvrent le calendrier à partir de la date reconstruite.

### Colonnes qu'on ne transforme pas en cible

`reservation_status` vaut Check-Out, Canceled ou No-Show. Elle dit déjà si le client a annulé. S'en servir pour expliquer ou prédire `is_canceled` donnerait la réponse avant le calcul. Le programme la laisse dans le fichier et ne l'encode pas.

`deposit_type`, `meal`, `distribution_channel`, `reserved_room_type` et `assigned_room_type` restent en texte. Elles sont seulement comptées dans les modalités. L'encodage 0/1 est réservé à `hotel` (deux valeurs), `market_segment` et `customer_type` (pas d'ordre, peu de modalités).

## Déroulement réel

`main.py` appelle les fonctions une par une. Le tableau de départ s'appelle `donnees`. À partir du nettoyage, la copie s'appelle `jeu`. Chaque fonction de `data_processing.py` renvoie une copie : le tableau reçu en argument n'est pas modifié sur place.

### A. On regarde, on ne change rien

Ces fonctions sont dans `analysis.py`. Elles affichent et renvoient un résultat. Elles ne filtrent pas, n'imputent pas, n'ajoutent pas de colonne. On les lance sur le brut pour décider ensuite quoi corriger.

1. `charger_donnees` lit `data/hotel_bookings.csv`. Le mot `NULL` dans `agent` et `company` est du texte, pas un nombre manquant. Sans `na_values=["NULL"]`, pandas le garderait comme une modalité et ces colonnes ne seraient pas comptées dans les manquants.
2. `afficher_dimensions` affiche 119 390 lignes et 32 colonnes. On fixe la taille de départ avant toute suppression.
3. `afficher_types` affiche le type de chaque colonne. `children`, `agent`, `company` et `adr` sont des décimaux parce qu'ils contiennent des manquants : pandas ne peut pas les garder en entiers. Ce constat explique pourquoi l'imputation de `children` utilise une médiane, et pourquoi `agent` / `company` peuvent recevoir 0.
4. `afficher_modalites` liste les variables texte. On en a besoin pour choisir l'encodage : 2 hôtels, 8 segments, 4 types de client, 177 pays. `country` a trop de modalités : seuls les 5 plus fréquents sont affichés. `reservation_status_date` est une date, elle n'est pas comptée comme une catégorie.
5. `compter_valeurs_manquantes` ne montre que les colonnes qui ont au moins un vide, triées du plus grand au plus petit. `company` 112 593 (94,31 %), `agent` 16 340 (13,69 %), `country` 488 (0,41 %), `children` 4. Total : 129 425 cases vides. Le taux de `company` est trop haut pour supprimer la colonne ou les lignes : l'absence de société est elle-même l'information.
6. `compter_doublons` : 31 994 lignes identiques sur toutes les colonnes. Ce sont des copies entières, pas des clients qui se ressemblent. D'où `supprimer_doublons` plus loin.
7. `compter_incoherences` regarde quatre cas qui rendent une ligne inutilisable ou douteuse : 180 réservations sans client, 715 sans nuit, 1 prix négatif (−6,38), 1 959 prix égaux à 0. Les trois premiers seront supprimés. Le quatrième est seulement compté : un prix à 0 peut être un séjour offert.
8. `examiner_extremes` résume `lead_time` et `adr` (min, max, quartiles). On choisit ces deux colonnes parce que ce sont les seules grandeurs continues du séjour qui vont de 0 à plusieurs centaines, et parce que le max de `adr` (5 400) et le max de `lead_time` (737) ne se traitent pas de la même façon.

### B. Statistiques et graphiques, encore sur le fichier brut

On calcule avant le nettoyage. Les graphiques doivent montrer le problème (traîne, prix 5 400, canal dominant, corrélations faibles), pas le fichier déjà corrigé.

9. `calculer_statistiques` sur `adr` et `lead_time` seulement. Moyenne, médiane, quartiles, min, max, étendue, variance, écart-type, IQR, coefficient de variation. Ces deux colonnes sont continues et vont servir de base au plafond, aux classes et aux mises à l'échelle. Le coefficient de variation compare l'écart-type à la moyenne : il est fort pour `lead_time` (1,03), moyen pour `adr` (0,50).

| variable | moyenne | médiane | min | max | écart-type | CV |
| --- | --- | --- | --- | --- | --- | --- |
| adr | 101,83 | 94,58 | −6,38 | 5 400 | 50,54 | 0,50 |
| lead_time | 104,01 | 69 | 0 | 737 | 106,86 | 1,03 |

10. `interpreter_statistiques` compare moyenne et médiane. Pour les deux variables, la moyenne est plus haute : des valeurs hautes tirent la distribution. C'est le signe qu'une moyenne seule décrirait mal le délai et le prix, et qu'un découpage en classes de largeur égale regroupera presque tout le monde au début.
11. `afficher_histogramme_lead_time` enregistre `graphiques/histogramme_lead_time.png`. Trente classes : assez fin pour voir la forme, sans une barre par valeur. On histogramme `lead_time` et pas `adr`, parce que le délai a une traîne continue ; le prix aberrant est plus lisible en boxplot.
12. `afficher_boxplot_adr` enregistre `graphiques/boxplot_adr.png`. Deux panneaux : avec 5 400, la boîte disparaît ; zoomé de −20 à 400, on voit Q1, la médiane et Q3. Ce graphique justifie le plafond ultérieur.
13. `afficher_barres_market_segment` enregistre `graphiques/barres_market_segment.png`. Barres horizontales, triées par effectif. On choisit `market_segment` parce que c'est la variable catégorielle qui dit d'où vient la réservation, avec peu de modalités, toutes affichables. `country` ne tiendrait pas sur le même graphique.
14. `afficher_heatmap_correlation` enregistre `graphiques/heatmap_correlation.png`. Corrélation de Pearson sur les sept colonnes citées plus haut. `center=0` : la couleur neutre correspond à l'absence de lien linéaire. Le résultat (liens faibles, 0,29 entre délai et annulation) dit qu'aucune de ces colonnes ne résume l'annulation à elle seule.
15. `montrer_graphiques` ouvre les quatre fenêtres ensemble. Le programme attend qu'on les ferme. Les fichiers PNG sont déjà écrits : fermer les fenêtres ne les efface pas.

### C. On corrige une copie

L'ordre n'est pas interchangeable. On enlève d'abord les doublons, pour que la médiane, le mode et les bornes IQR ne soient pas gonflés par les lignes répétées. On compare les imputations avant de les écrire. On supprime les lignes impossibles avant de calculer les outliers, pour que le plafond de `adr` ne dépende pas du prix négatif ni des séjours vides.

16. `supprimer_doublons` : 119 390 → 87 396 lignes. On retire les lignes identiques sur toutes les colonnes, pas un sous-ensemble. Une réservation répétée compterait deux fois dans les effectifs, la médiane et les corrélations.
17. `comparer_imputation_children` compare sans écrire. Médiane et mode valent tous les deux 0. Remplir les 4 cases ne change donc pas selon la stratégie. On documente les deux avant de choisir.
18. `comparer_imputation_country` compare sans écrire. Il reste 452 pays manquants. Le mode est PRT. L'utiliser monterait le Portugal à 27 905 lignes, en inventant la nationalité. `"Unknown"` laisse une trace du manquant, avec un effectif égal au nombre de vides.
19. `imputer_children` écrit 0 dans les 4 cases vides. On choisit la médiane, car `children` est un nombre. Quatre lignes ne déplacent pas la distribution.
20. `imputer_country` écrit `"Unknown"`. On n'invente pas le pays. Ce libellé sera ensuite absorbé dans `"Autre"` par `regrouper_pays`, parce qu'il n'est pas parmi les 10 pays les plus fréquents.
21. `imputer_agent_et_company` écrit 0. Ce 0 n'existe pas comme identifiant dans le fichier : il veut dire « pas d'agence » ou « pas de société ». On garde les colonnes. Supprimer `company` à cause de ses 94 % de vides effacerait l'information « réservé sans société ».
22. `supprimer_reservations_sans_client` retire 166 lignes (87 396 → 87 230). La somme `adults + children + babies` vaut 0. Ce n'est plus 180 : une partie de ces lignes était dans les doublons déjà retirés. Une réservation sans personne ne décrit pas un séjour, et elle fausserait `total_guests`.
23. `supprimer_adr_negatif` retire 1 ligne (87 230 → 87 229). Un prix par nuit négatif est une erreur de saisie. On la supprime plutôt que de la plafonner : le plafond IQR ne corrige que le haut de la distribution.
24. `supprimer_sejours_sans_nuit` retire 591 lignes (87 229 → 86 638). Zéro nuit rend `total_nights` nul et `total_price` nul ou sans objet. Les prix égaux à 0 qui restent sont gardés : séjour offert ou non facturé, pas une erreur de signe.
25. `comparer_outliers` sur `adr`, seuil 3. IQR : une valeur est hors bornes si elle est sous Q1 − 1,5 IQR ou au-dessus de Q3 + 1,5 IQR. Z-score : elle est à plus de 3 écarts-types de la moyenne. Résultat : 2 511 valeurs hors de l'intervalle IQR (bornes −19,41 et 226,74), 655 au-delà du Z-score. L'IQR en trouve plus, parce que la distribution est dissymétrique : la moyenne et l'écart-type sont tirés par 5 400, donc le Z-score rate une partie des prix hauts. On retient l'IQR pour le plafond.
26. `comparer_outliers` sur `lead_time`, seuil 3 : 2 353 valeurs hors IQR (bornes −159 et 297), 1 043 au-delà du Z-score. On compare pour la même raison, mais on ne corrige pas : un délai de plusieurs centaines de jours est une réservation anticipée, pas une erreur de saisie comme 5 400 euros la nuit.
27. `plafonner_adr` ramène les 2 511 prix au-dessus de 226,74 à cette borne. On plafonne au lieu de supprimer : un prix élevé peut être réel, seul l'excès est ramené, et la valeur 5 400 retombe sur la borne. La borne basse IQR (−19,41) ne sert pas : les prix négatifs sont déjà partis, et un prix à 0 est conservé.
28. `supprimer_doublons` une seconde fois : le plafond a rendu 11 lignes identiques. 86 638 → 86 627. Deux réservations qui ne différaient que par un `adr` au-dessus de la borne deviennent égales une fois plafonnées.

### D. On ajoute des colonnes

Le nombre de lignes ne change plus. On enrichit le tableau pour avoir une date, une durée, un prix de séjour, des groupes et des échelles comparables. Les colonnes d'origine restent.

29. `ajouter_date_arrivee` convertit le mois anglais en numéro, crée `date_arrivee`, puis `jour_semaine` et `trimestre`. Sans le dictionnaire des mois, `to_datetime` ne peut pas assembler l'année, le mois et le jour.
30. `ajouter_variables_sejour` crée `total_nights`, `total_guests` et `total_price` (`adr` × nuits). Le prix du séjour n'est pas dans le brut. On le calcule après le plafond de `adr` et après la suppression des séjours de 0 nuit, pour qu'il ne repose pas sur un prix aberrant ni sur une durée nulle.
31. `ajouter_classes_lead_time` découpe `lead_time` en 4 classes, avec `cut` (même largeur en jours) et avec `qcut` (mêmes effectifs). `duplicates="drop"` évite une erreur si deux quantiles tombent sur la même valeur. Quatre classes : assez pour séparer dernière minute, court délai, moyen et long, sans une classe par semaine.
32. `comparer_classes_lead_time` affiche les effectifs. `cut` : 74 392, 11 496, 690, 49. `qcut` : 22 424, 21 216, 21 516, 21 471. On garde les deux colonnes : `cut` montre l'effet de la traîne, `qcut` donne des groupes comparables.
33. `encoder_hotel` crée `hotel_resort` : City Hotel = 0, Resort Hotel = 1. La colonne `hotel` en texte reste, pour pouvoir encore lire le nom.
34. `regrouper_pays` garde les 10 pays les plus fréquents. Dix est un compromis : assez pour couvrir les nationalités principales, assez peu pour qu'`"Autre"` regroupe la longue traîne des 177 pays. Le reste, y compris `"Unknown"`, devient `"Autre"` dans `pays_groupe`. La colonne `country` reste intacte.
35. `encoder_variables_nominales` ajoute une colonne 0/1 par modalité de `market_segment` (8) et de `customer_type` (4). Ces variables n'ont pas d'ordre. Les coder 1, 2, 3 ferait croire qu'un segment est supérieur à un autre. Les colonnes texte d'origine restent.
36. `ajouter_mises_a_echelle` sur `adr` ajoute `adr_minmax` (de 0 à 1) et `adr_standard` (moyenne 0, écart-type 1). On scale `adr` parce que les euros ne sont pas comparables aux jours de `lead_time`, et parce que les deux versions répondent à deux usages : Min-Max borne l'intervalle, la standardisation centre et réduit. La colonne en euros reste.
37. `ajouter_mises_a_echelle` fait la même chose pour `lead_time`. Le délai standardisé monte encore jusqu'à 7,30, parce que les longs délais ont été gardés. C'est voulu : la mise à l'échelle ne corrige pas les extrêmes, elle change seulement l'unité.
38. `comparer_mises_a_echelle` affiche min, max, moyenne et écart-type avant et après. L'écart-type est calculé avec `ddof=0`, comme `StandardScaler`, pour que la version standardisée affiche bien 1.

Les 59 colonnes viennent de : 32 d'origine + 4 pour la date (`mois`, `date_arrivee`, `jour_semaine`, `trimestre`) + 3 pour le séjour + 2 classes + 1 hôtel + 1 pays + 12 colonnes 0/1 + 4 mises à l'échelle.

### E. On vérifie et on enregistre

39. `verifier_qualite` contrôle ce que les fonctions précédentes devaient garantir : 0 doublon, 0 manquant dans `children`, `country`, `agent` et `company`, au moins 1 nuit, au moins 1 client, prix ≥ 0, prix de séjour ≥ 0, aucune date manquante. Les manquants contrôlés sont seulement les quatre colonnes imputées : ce sont les seules qui en avaient. Si un contrôle échoue, le programme s'arrête et le CSV n'est pas écrit.
40. `comparer_avant_apres` affiche 119 390 → 86 627 lignes, 32 → 59 colonnes, 129 425 → 0 valeurs manquantes. La baisse des lignes vient des doublons, des séjours sans client, du prix négatif et des séjours sans nuit. La hausse des colonnes vient des ajouts de l'étape D, pas d'un changement du fichier brut.
41. `exporter_donnees` écrit `data/hotel_bookings_preprocessed.csv`, sans la colonne d'index de pandas. L'index n'est pas une variable du jeu.

"""Fonctions qui affichent ou calculent, sans modifier les données."""

import os

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def afficher_dimensions(df):
    """Affiche le nombre de lignes et de colonnes."""
    nb_lignes = df.shape[0]
    nb_colonnes = df.shape[1]
    print("Nombre de lignes :", nb_lignes)
    print("Nombre de colonnes :", nb_colonnes)
    return nb_lignes, nb_colonnes


def afficher_types(df):
    """Affiche le type de chaque colonne."""
    types = df.dtypes
    print("\nTypes des colonnes :")
    print(types)
    return types


def afficher_modalites(df):
    """Affiche les modalités des variables catégorielles."""
    # reservation_status_date est une date écrite en texte, pas une catégorie métier.
    colonnes_texte = df.select_dtypes(include="object").columns.tolist()
    colonnes = []
    for colonne in colonnes_texte:
        if colonne != "reservation_status_date":
            colonnes.append(colonne)

    resume = {}
    for colonne in colonnes:
        # dropna=True : un manquant n'est pas une modalité (il est compté ailleurs).
        effectifs = df[colonne].value_counts(dropna=True)
        nb_modalites = len(effectifs)
        resume[colonne] = nb_modalites
        print(f"\n{colonne} : {nb_modalites} modalités")
        # country a beaucoup de pays : on n'en montre que les plus fréquents.
        if nb_modalites <= 15:
            print(effectifs)
        else:
            print(effectifs.head(5))
    return resume


def compter_valeurs_manquantes(df):
    """Compte le nombre et le pourcentage de valeurs manquantes par colonne."""
    nombre = df.isna().sum()
    pourcentage = (nombre / len(df) * 100).round(2)
    tableau = pd.DataFrame({
        "nombre": nombre,
        "pourcentage": pourcentage,
    })
    # On n'affiche que les colonnes qui ont au moins un manquant.
    tableau = tableau[tableau["nombre"] > 0]
    tableau = tableau.sort_values(by="nombre", ascending=False)
    print("\nValeurs manquantes :")
    print(tableau)
    return tableau


def compter_doublons(df):
    """Compte les lignes entièrement identiques."""
    nombre = int(df.duplicated().sum())
    print("\nNombre de doublons :", nombre)
    return nombre


def compter_incoherences(df):
    """Compte les réservations sans client, sans nuit, ou avec un ADR incohérent."""
    copie = df.copy()
    # children a des manquants : on les met à 0 seulement pour pouvoir additionner.
    enfants = copie["children"].fillna(0)
    total_clients = copie["adults"] + enfants + copie["babies"]
    total_nuits = copie["stays_in_weekend_nights"] + copie["stays_in_week_nights"]

    sans_client = int((total_clients == 0).sum())
    sans_nuit = int((total_nuits == 0).sum())
    adr_negatif = int((copie["adr"] < 0).sum())
    adr_nul = int((copie["adr"] == 0).sum())

    print("\nIncohérences :")
    print("Réservations sans client :", sans_client)
    print("Réservations sans nuit :", sans_nuit)
    print("ADR négatif :", adr_negatif)
    print("ADR égal à 0 :", adr_nul)

    resultat = {
        "sans_client": sans_client,
        "sans_nuit": sans_nuit,
        "adr_negatif": adr_negatif,
        "adr_nul": adr_nul,
    }
    return resultat


def examiner_extremes(df):
    """Affiche le résumé statistique de lead_time et adr."""
    resume = df[["lead_time", "adr"]].describe()
    print("\nValeurs extrêmes (lead_time et adr) :")
    print(resume)
    return resume


def calculer_statistiques(df, colonnes):
    """Calcule les indicateurs de position et de dispersion."""
    lignes = []
    for colonne in colonnes:
        serie = df[colonne]
        moyenne = serie.mean()
        mediane = serie.median()
        q1 = serie.quantile(0.25)
        q3 = serie.quantile(0.75)
        minimum = serie.min()
        maximum = serie.max()
        ecart_type = serie.std()
        # Le coefficient de variation compare la dispersion à la moyenne.
        coefficient_variation = ecart_type / moyenne
        lignes.append({
            "variable": colonne,
            "moyenne": moyenne,
            "mediane": mediane,
            "q1": q1,
            "q3": q3,
            "min": minimum,
            "max": maximum,
            "etendue": maximum - minimum,
            "variance": serie.var(),
            "ecart_type": ecart_type,
            "iqr": q3 - q1,
            "cv": coefficient_variation,
        })
    tableau = pd.DataFrame(lignes).round(2)
    print("\nStatistiques :")
    print(tableau.to_string(index=False))
    return tableau


def interpreter_statistiques(tableau):
    """Affiche une phrase d'interprétation par variable."""
    for _, ligne in tableau.iterrows():
        if ligne["moyenne"] > ligne["mediane"]:
            forme = "la moyenne dépasse la médiane : des valeurs hautes tirent la distribution."
        else:
            forme = "la moyenne est sous la médiane : des valeurs basses tirent la distribution."
        print(ligne["variable"], ":", forme, "CV =", ligne["cv"])
    return tableau


def sauver_graphique(nom_fichier):
    """Enregistre le graphique affiché dans le dossier graphiques."""
    os.makedirs("graphiques", exist_ok=True)
    chemin = "graphiques/" + nom_fichier
    plt.tight_layout()
    plt.savefig(chemin)
    print("Graphique enregistré :", chemin)
    return chemin


def afficher_histogramme_lead_time(df):
    """Dessine l'histogramme du délai de réservation."""
    plt.figure(figsize=(8, 4))
    plt.hist(df["lead_time"], bins=30, color="steelblue", edgecolor="white")
    plt.title("Délai entre la réservation et l'arrivée")
    plt.xlabel("lead_time (jours)")
    plt.ylabel("Nombre de réservations")
    # 30 classes : assez fin pour voir la forme, sans une barre par valeur.
    print("\nHistogramme : la plupart des réservations sont proches de l'arrivée, avec une longue traîne.")
    return sauver_graphique("histogramme_lead_time.png")


def afficher_boxplot_adr(df):
    """Dessine le boxplot du prix par nuit, en entier puis zoomé."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    axes[0].boxplot(df["adr"])
    axes[0].set_title("Avec la valeur 5400")
    axes[0].set_ylabel("adr")
    axes[1].boxplot(df["adr"])
    # 5400 écrase la boîte : le zoom montre Q1, la médiane et Q3.
    axes[1].set_ylim(-20, 400)
    axes[1].set_title("Zoom pour voir la boîte")
    fig.suptitle("Distribution du prix par nuit (adr)")
    print("Boxplot : à gauche, 5400 écrase tout. À droite, on voit le centre des prix.")
    return sauver_graphique("boxplot_adr.png")


def afficher_barres_market_segment(df):
    """Dessine le nombre de réservations par segment de marché."""
    effectifs = df["market_segment"].value_counts().sort_values()
    plt.figure(figsize=(8, 4))
    plt.barh(effectifs.index, effectifs.values, color="steelblue")
    plt.title("Réservations par segment de marché")
    plt.xlabel("Nombre de réservations")
    print("Barres : Online TA est le segment le plus fréquent.")
    sauver_graphique("barres_market_segment.png")
    return effectifs


def afficher_heatmap_correlation(df):
    """Dessine la corrélation de quelques variables quantitatives."""
    colonnes = [
        "lead_time",
        "adr",
        "stays_in_week_nights",
        "stays_in_weekend_nights",
        "adults",
        "is_canceled",
        "total_of_special_requests",
    ]
    matrice = df[colonnes].corr()
    plt.figure(figsize=(9, 7))
    sns.heatmap(matrice, annot=True, fmt=".2f", cmap="coolwarm", center=0)
    plt.title("Corrélations entre variables quantitatives")
    # center=0 : la couleur neutre correspond à une absence de lien linéaire.
    print("Heatmap : liens faibles. Le plus visible relie lead_time et is_canceled (environ 0,29).")
    sauver_graphique("heatmap_correlation.png")
    return matrice


def montrer_graphiques():
    """Ouvre en même temps les quatre graphiques déjà dessinés."""
    print("Les fichiers sont dans le dossier graphiques/. Fermez les fenêtres pour continuer.")
    plt.show()
    return True


def comparer_imputation_children(df):
    """Compare la médiane et le mode pour children."""
    mediane = df["children"].median()
    mode = df["children"].mode().iloc[0]
    print("\nchildren manquants :", int(df["children"].isna().sum()))
    print("Stratégie médiane :", mediane)
    print("Stratégie mode :", mode)
    # Les deux donnent 0 : remplir les 4 lignes ne change pas selon la stratégie.
    print("Les deux stratégies donnent 0. On retient la médiane, car children est numérique.")
    return mediane, mode


def comparer_imputation_country(df):
    """Compare le mode et la valeur Unknown pour country."""
    mode = df["country"].mode().iloc[0]
    nb_manquants = int(df["country"].isna().sum())
    effectif_mode = int((df["country"] == mode).sum()) + nb_manquants
    print("\ncountry manquants :", nb_manquants)
    print("Stratégie mode (", mode, ") : effectif du pays =", effectif_mode)
    print("Stratégie Unknown : effectif Unknown =", nb_manquants)
    # Imputer PRT inventerait la nationalité. Unknown garde la trace du manquant.
    print("On retient Unknown : le mode attribuerait le Portugal à des clients inconnus.")
    return mode


def detecter_outliers_iqr(df, colonne):
    """Compte les outliers avec les bornes Q1 - 1,5 IQR et Q3 + 1,5 IQR."""
    q1 = df[colonne].quantile(0.25)
    q3 = df[colonne].quantile(0.75)
    # IQR = écart entre Q1 et Q3. Au-delà de 1,5 IQR, la valeur est trop éloignée.
    iqr = q3 - q1
    borne_basse = q1 - 1.5 * iqr
    borne_haute = q3 + 1.5 * iqr
    nombre = int(((df[colonne] < borne_basse) | (df[colonne] > borne_haute)).sum())
    print(colonne, "IQR :", nombre, "| bornes", round(borne_basse, 2), "et", round(borne_haute, 2))
    return nombre, borne_basse, borne_haute


def detecter_outliers_zscore(df, colonne, seuil=3):
    """Compte les outliers dont la valeur absolue du Z-score dépasse le seuil."""
    moyenne = df[colonne].mean()
    ecart_type = df[colonne].std()
    zscore = (df[colonne] - moyenne) / ecart_type
    # Seuil 3 : la valeur est à plus de 3 écarts-types de la moyenne.
    nombre = int((zscore.abs() > seuil).sum())
    print(colonne, "Z-score >", seuil, ":", nombre)
    return nombre


def comparer_outliers(df, colonne, seuil=3):
    """Compare le nombre d'outliers IQR et Z-score pour une colonne."""
    nombre_iqr, borne_basse, borne_haute = detecter_outliers_iqr(df, colonne)
    nombre_zscore = detecter_outliers_zscore(df, colonne, seuil)
    print("Comparaison", colonne, "-> IQR :", nombre_iqr, "| Z-score :", nombre_zscore)
    return nombre_iqr, nombre_zscore


def comparer_classes_lead_time(df):
    """Affiche les effectifs des classes cut et qcut de lead_time."""
    print("\ncut (même largeur en jours) :")
    print(df["lead_time_cut"].value_counts().sort_index())
    print("qcut (même effectif par classe) :")
    print(df["lead_time_qcut"].value_counts().sort_index())
    print("cut regroupe presque tout le monde dans la première classe. qcut équilibre les effectifs.")
    return df["lead_time_cut"].value_counts(), df["lead_time_qcut"].value_counts()


def comparer_mises_a_echelle(df, colonnes):
    """Affiche min, max, moyenne et écart-type avant et après scaling."""
    lignes = []
    for colonne in colonnes:
        versions = [colonne, colonne + "_minmax", colonne + "_standard"]
        for nom in versions:
            serie = df[nom]
            lignes.append({
                "version": nom,
                "min": serie.min(),
                "max": serie.max(),
                "moyenne": serie.mean(),
                # ddof=0 : StandardScaler utilise l'écart-type de la population.
                "ecart_type": serie.std(ddof=0),
            })
    tableau = pd.DataFrame(lignes).round(4)
    print("\nMise à l'échelle :")
    print(tableau.to_string(index=False))
    return tableau


def verifier_qualite(df):
    """Vérifie doublons, manquants ciblés et cohérence des nouvelles variables."""
    doublons = int(df.duplicated().sum())
    colonnes_ciblees = ["children", "country", "agent", "company"]
    manquants = int(df[colonnes_ciblees].isna().sum().sum())
    print("\nDoublons restants :", doublons)
    print("Manquants ciblés restants :", manquants)
    print("total_nights min :", df["total_nights"].min())
    print("total_guests min :", df["total_guests"].min())
    print("adr min :", df["adr"].min())
    print("total_price min :", df["total_price"].min())
    dates_manquantes = int(df["date_arrivee"].isna().sum())
    print("Dates d'arrivée manquantes :", dates_manquantes)
    assert doublons == 0
    assert manquants == 0
    assert df["total_nights"].min() > 0
    assert df["total_guests"].min() > 0
    assert df["adr"].min() >= 0
    assert df["total_price"].min() >= 0
    assert dates_manquantes == 0
    print("Contrôles de qualité : OK")
    return True


def comparer_avant_apres(df_avant, df_apres):
    """Compare le nombre de lignes, de colonnes et de manquants."""
    manquants_avant = int(df_avant.isna().sum().sum())
    manquants_apres = int(df_apres.isna().sum().sum())
    print("\nAvant -> après")
    print("Lignes :", len(df_avant), "->", len(df_apres))
    print("Colonnes :", df_avant.shape[1], "->", df_apres.shape[1])
    print("Valeurs manquantes :", manquants_avant, "->", manquants_apres)
    return len(df_avant), len(df_apres)

"""Fonctions qui chargent ou modifient les données."""

import pandas as pd
from sklearn.preprocessing import MinMaxScaler, StandardScaler


def charger_donnees(chemin):
    """Charge le CSV sans modifier les lignes."""
    # Le fichier contient le texte "NULL" : pandas doit le lire comme un vrai manquant.
    donnees = pd.read_csv(chemin, na_values=["NULL"])
    return donnees


def supprimer_doublons(df):
    """Supprime les lignes entièrement identiques."""
    copie = df.copy()
    avant = len(copie)
    copie = copie.drop_duplicates().reset_index(drop=True)
    print("\nLignes avant suppression des doublons :", avant)
    print("Lignes après suppression des doublons :", len(copie))
    return copie


def imputer_children(df):
    """Remplace les children manquants par la médiane."""
    copie = df.copy()
    # Médiane et mode valent 0. On garde la médiane, car c'est un nombre.
    mediane = copie["children"].median()
    copie["children"] = copie["children"].fillna(mediane)
    return copie


def imputer_country(df):
    """Remplace les pays manquants par Unknown."""
    copie = df.copy()
    # Le mode est le Portugal. L'utiliser inventerait la nationalité du client.
    copie["country"] = copie["country"].fillna("Unknown")
    return copie


def imputer_agent_et_company(df):
    """Remplace les agents et sociétés manquants par 0."""
    copie = df.copy()
    # 0 n'existe pas comme identifiant : il signifie « pas d'agent » ou « pas de société ».
    # On garde les colonnes, car l'absence d'intermédiaire est une information.
    copie["agent"] = copie["agent"].fillna(0)
    copie["company"] = copie["company"].fillna(0)
    return copie


def supprimer_reservations_sans_client(df):
    """Supprime les réservations sans adulte, enfant ni bébé."""
    copie = df.copy()
    total_clients = copie["adults"] + copie["children"] + copie["babies"]
    avant = len(copie)
    # Une réservation sans personne ne décrit pas un séjour.
    copie = copie.loc[total_clients > 0].reset_index(drop=True)
    print("Réservations sans client supprimées :", avant - len(copie))
    return copie


def supprimer_adr_negatif(df):
    """Supprime les lignes dont le prix par nuit est négatif."""
    copie = df.copy()
    avant = len(copie)
    # Un prix par nuit négatif est une erreur de saisie.
    copie = copie.loc[copie["adr"] >= 0].reset_index(drop=True)
    print("ADR négatifs supprimés :", avant - len(copie))
    return copie


def supprimer_sejours_sans_nuit(df):
    """Supprime les réservations de zéro nuit."""
    copie = df.copy()
    total_nuits = copie["stays_in_weekend_nights"] + copie["stays_in_week_nights"]
    avant = len(copie)
    # Zéro nuit rend total_nights et le prix du séjour inutilisables.
    copie = copie.loc[total_nuits > 0].reset_index(drop=True)
    print("Séjours de 0 nuit supprimés :", avant - len(copie))
    return copie


def plafonner_adr(df):
    """Ramène les adr trop hauts à la borne supérieure de l'IQR."""
    copie = df.copy()
    q1 = copie["adr"].quantile(0.25)
    q3 = copie["adr"].quantile(0.75)
    borne_haute = q3 + 1.5 * (q3 - q1)
    # On plafonne au lieu de supprimer : un prix élevé peut être réel, l'excès est ramené.
    # La valeur 5400, qui est une erreur, retombe ainsi sur la borne.
    nombre = int((copie["adr"] > borne_haute).sum())
    copie.loc[copie["adr"] > borne_haute, "adr"] = borne_haute
    print("ADR plafonnés :", nombre, "| borne haute :", round(float(borne_haute), 2))
    return copie


def ajouter_date_arrivee(df):
    """Crée la date d'arrivée, le mois en numéro, le jour de semaine et le trimestre."""
    copie = df.copy()
    # Le mois est un nom anglais ("July") : pandas a besoin d'un numéro.
    mois_en_numero = {
        "January": 1,
        "February": 2,
        "March": 3,
        "April": 4,
        "May": 5,
        "June": 6,
        "July": 7,
        "August": 8,
        "September": 9,
        "October": 10,
        "November": 11,
        "December": 12,
    }
    copie["mois"] = copie["arrival_date_month"].map(mois_en_numero)
    copie["date_arrivee"] = pd.to_datetime({
        "year": copie["arrival_date_year"],
        "month": copie["mois"],
        "day": copie["arrival_date_day_of_month"],
    })
    # 0 = lundi, 6 = dimanche.
    copie["jour_semaine"] = copie["date_arrivee"].dt.dayofweek
    copie["trimestre"] = copie["date_arrivee"].dt.quarter
    return copie


def ajouter_variables_sejour(df):
    """Ajoute la durée, le nombre de clients et le prix du séjour."""
    copie = df.copy()
    copie["total_nights"] = copie["stays_in_weekend_nights"] + copie["stays_in_week_nights"]
    copie["total_guests"] = copie["adults"] + copie["children"] + copie["babies"]
    # Prix estimé du séjour : prix d'une nuit multiplié par le nombre de nuits.
    copie["total_price"] = copie["adr"] * copie["total_nights"]
    return copie


def ajouter_classes_lead_time(df, nb_classes):
    """Découpe lead_time en classes de largeur égale et en quantiles."""
    copie = df.copy()
    copie["lead_time_cut"] = pd.cut(copie["lead_time"], bins=nb_classes)
    # duplicates="drop" évite une erreur si deux quantiles tombent sur la même valeur.
    copie["lead_time_qcut"] = pd.qcut(copie["lead_time"], q=nb_classes, duplicates="drop")
    return copie


def encoder_hotel(df):
    """Encode l'hôtel en 0 (City) ou 1 (Resort)."""
    copie = df.copy()
    # Deux noms seulement : une colonne 0/1 suffit.
    correspondance = {"City Hotel": 0, "Resort Hotel": 1}
    copie["hotel_resort"] = copie["hotel"].map(correspondance)
    return copie


def regrouper_pays(df, nb_pays):
    """Garde les pays les plus fréquents et regroupe les autres en Autre."""
    copie = df.copy()
    frequents = copie["country"].value_counts().head(nb_pays).index
    copie["pays_groupe"] = "Autre"
    # 177 pays : un one-hot ferait trop de colonnes. On ne garde que les plus fréquents.
    for pays in frequents:
        copie.loc[copie["country"] == pays, "pays_groupe"] = pays
    return copie


def encoder_variables_nominales(df, colonnes):
    """Ajoute une colonne 0/1 par modalité, pour des variables sans ordre."""
    copie = df.copy()
    # market_segment et customer_type n'ont pas d'ordre : on ne les code pas 1, 2, 3.
    indicatrices = pd.get_dummies(copie[colonnes], dtype=int)
    copie = pd.concat([copie, indicatrices], axis=1)
    return copie


def ajouter_mises_a_echelle(df, colonne):
    """Ajoute la version Min-Max et la version standardisée d'une colonne."""
    copie = df.copy()
    # On garde la colonne d'origine pour pouvoir encore lire le prix en euros.
    nombres = copie[[colonne]]
    copie[colonne + "_minmax"] = MinMaxScaler().fit_transform(nombres)
    copie[colonne + "_standard"] = StandardScaler().fit_transform(nombres)
    return copie


def exporter_donnees(df, chemin):
    """Enregistre le jeu prétraité dans un CSV."""
    # index=False : le numéro de ligne pandas n'est pas une variable du jeu.
    df.to_csv(chemin, index=False)
    print("Export :", chemin)
    return chemin

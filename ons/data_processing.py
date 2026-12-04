import pandas as pd
from sklearn.preprocessing import MinMaxScaler, StandardScaler


def charger_donnees(chemin):
    """Lit le CSV et traite le texte NULL comme une valeur manquante."""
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
    """Remplace les enfants manquants par la médiane."""
    copie = df.copy()
    mediane = copie["children"].median()
    copie["children"] = copie["children"].fillna(mediane)
    return copie


def imputer_country(df):
    """Remplace les pays manquants par Unknown."""
    copie = df.copy()
    copie["country"] = copie["country"].fillna("Unknown")
    return copie


def imputer_agent_et_company(df):
    """Remplace les agents et sociétés manquants par 0."""
    copie = df.copy()
    copie["agent"] = copie["agent"].fillna(0)
    copie["company"] = copie["company"].fillna(0)
    return copie


def supprimer_reservations_sans_client(df):
    """Supprime les réservations sans adulte, enfant ni bébé."""
    copie = df.copy()
    total_clients = copie["adults"] + copie["children"] + copie["babies"]
    avant = len(copie)
    copie = copie.loc[total_clients > 0].reset_index(drop=True)
    print("Réservations sans client supprimées :", avant - len(copie))
    return copie


def supprimer_adr_negatif(df):
    """Supprime les lignes dont le prix par nuit est négatif."""
    copie = df.copy()
    avant = len(copie)
    copie = copie.loc[copie["adr"] >= 0].reset_index(drop=True)
    print("ADR négatifs supprimés :", avant - len(copie))
    return copie


def supprimer_sejours_sans_nuit(df):
    """Supprime les réservations de zéro nuit."""
    copie = df.copy()
    total_nuits = copie["stays_in_weekend_nights"] + copie["stays_in_week_nights"]
    avant = len(copie)
    copie = copie.loc[total_nuits > 0].reset_index(drop=True)
    print("Séjours de 0 nuit supprimés :", avant - len(copie))
    return copie


def plafonner_adr(df):
    """Ramène les prix trop hauts à la borne supérieure de l'IQR."""
    copie = df.copy()
    q1 = copie["adr"].quantile(0.25)
    q3 = copie["adr"].quantile(0.75)
    borne_haute = q3 + 1.5 * (q3 - q1)
    nombre = int((copie["adr"] > borne_haute).sum())
    copie.loc[copie["adr"] > borne_haute, "adr"] = borne_haute
    print("ADR plafonnés :", nombre, "| borne haute :", round(float(borne_haute), 2))
    return copie


def ajouter_date_arrivee(df):
    """Crée la date d'arrivée, le mois, le jour de semaine et le trimestre."""
    copie = df.copy()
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
    copie["jour_semaine"] = copie["date_arrivee"].dt.dayofweek
    copie["trimestre"] = copie["date_arrivee"].dt.quarter
    return copie


def ajouter_variables_sejour(df):
    """Ajoute la durée, le nombre de clients et le prix du séjour."""
    copie = df.copy()
    copie["total_nights"] = copie["stays_in_weekend_nights"] + copie["stays_in_week_nights"]
    copie["total_guests"] = copie["adults"] + copie["children"] + copie["babies"]
    copie["total_price"] = copie["adr"] * copie["total_nights"]
    return copie


def ajouter_classes_lead_time(df, nb_classes):
    """Découpe le délai en classes de même largeur et en quantiles."""
    copie = df.copy()
    copie["lead_time_cut"] = pd.cut(copie["lead_time"], bins=nb_classes)
    copie["lead_time_qcut"] = pd.qcut(copie["lead_time"], q=nb_classes, duplicates="drop")
    return copie


def encoder_hotel(df):
    """Encode l'hôtel en 0 pour City Hotel et 1 pour Resort Hotel."""
    copie = df.copy()
    correspondance = {"City Hotel": 0, "Resort Hotel": 1}
    copie["hotel_resort"] = copie["hotel"].map(correspondance)
    return copie


def regrouper_pays(df, nb_pays):
    """Garde les pays les plus fréquents et regroupe les autres en Autre."""
    copie = df.copy()
    frequents = copie["country"].value_counts().head(nb_pays).index
    copie["pays_groupe"] = "Autre"
    for pays in frequents:
        copie.loc[copie["country"] == pays, "pays_groupe"] = pays
    return copie


def encoder_variables_nominales(df, colonnes):
    """Ajoute une colonne 0/1 par modalité, pour des variables sans ordre."""
    copie = df.copy()
    indicatrices = pd.get_dummies(copie[colonnes], dtype=int)
    copie = pd.concat([copie, indicatrices], axis=1)
    return copie


def ajouter_mises_a_echelle(df, colonne):
    """Ajoute la version Min-Max et la version standardisée d'une colonne."""
    copie = df.copy()
    nombres = copie[[colonne]]
    copie[colonne + "_minmax"] = MinMaxScaler().fit_transform(nombres)
    copie[colonne + "_standard"] = StandardScaler().fit_transform(nombres)
    return copie


def exporter_donnees(df, chemin):
    """Enregistre le jeu prétraité dans un CSV."""
    df.to_csv(chemin, index=False)
    print("Export :", chemin)
    return chemin

"""Point d'entrée : enchaîne les étapes dans l'ordre."""

from analysis import (
    afficher_barres_market_segment,
    afficher_boxplot_adr,
    afficher_dimensions,
    afficher_heatmap_correlation,
    afficher_histogramme_lead_time,
    afficher_modalites,
    afficher_types,
    calculer_statistiques,
    comparer_avant_apres,
    comparer_classes_lead_time,
    comparer_imputation_children,
    comparer_imputation_country,
    comparer_mises_a_echelle,
    comparer_outliers,
    compter_doublons,
    compter_incoherences,
    compter_valeurs_manquantes,
    examiner_extremes,
    interpreter_statistiques,
    montrer_graphiques,
    verifier_qualite,
)
from data_processing import (
    ajouter_classes_lead_time,
    ajouter_date_arrivee,
    ajouter_mises_a_echelle,
    ajouter_variables_sejour,
    charger_donnees,
    encoder_hotel,
    encoder_variables_nominales,
    exporter_donnees,
    imputer_agent_et_company,
    imputer_children,
    imputer_country,
    plafonner_adr,
    regrouper_pays,
    supprimer_adr_negatif,
    supprimer_doublons,
    supprimer_reservations_sans_client,
    supprimer_sejours_sans_nuit,
)


def main():
    # A. On regarde le fichier. On ne change aucune valeur.
    donnees = charger_donnees("data/hotel_bookings.csv")
    afficher_dimensions(donnees)
    afficher_types(donnees)
    afficher_modalites(donnees)
    compter_valeurs_manquantes(donnees)
    compter_doublons(donnees)
    compter_incoherences(donnees)
    examiner_extremes(donnees)

    # B. Statistiques et graphiques, encore sur le fichier d'origine.
    statistiques = calculer_statistiques(donnees, ["adr", "lead_time"])
    interpreter_statistiques(statistiques)
    afficher_histogramme_lead_time(donnees)
    afficher_boxplot_adr(donnees)
    afficher_barres_market_segment(donnees)
    afficher_heatmap_correlation(donnees)
    montrer_graphiques()

    # C. On corrige une copie : doublons, trous, lignes impossibles, prix extrêmes.
    jeu = supprimer_doublons(donnees)
    comparer_imputation_children(jeu)
    comparer_imputation_country(jeu)
    jeu = imputer_children(jeu)
    jeu = imputer_country(jeu)
    jeu = imputer_agent_et_company(jeu)
    jeu = supprimer_reservations_sans_client(jeu)
    jeu = supprimer_adr_negatif(jeu)
    jeu = supprimer_sejours_sans_nuit(jeu)
    # adr = 0 est gardé : séjour offert ou non facturé, pas un prix négatif.
    comparer_outliers(jeu, "adr", 3)
    comparer_outliers(jeu, "lead_time", 3)
    # On plafonne adr. Un long lead_time reste une vraie réservation, on le garde.
    jeu = plafonner_adr(jeu)
    # Après le plafond, deux lignes peuvent devenir identiques. On revérifie les doublons.
    jeu = supprimer_doublons(jeu)

    # D. Nouvelles colonnes : date, durée, groupes, codes 0/1, mises à l'échelle.
    # reservation_status dit déjà si le client a annulé.
    # S'en servir pour prédire is_canceled donnerait la réponse à l'avance.
    jeu = ajouter_date_arrivee(jeu)
    jeu = ajouter_variables_sejour(jeu)
    jeu = ajouter_classes_lead_time(jeu, 4)
    comparer_classes_lead_time(jeu)
    jeu = encoder_hotel(jeu)
    jeu = regrouper_pays(jeu, 10)
    # Ces deux colonnes n'ont pas d'ordre : une colonne 0/1 par modalité.
    jeu = encoder_variables_nominales(jeu, ["market_segment", "customer_type"])
    jeu = ajouter_mises_a_echelle(jeu, "adr")
    jeu = ajouter_mises_a_echelle(jeu, "lead_time")
    comparer_mises_a_echelle(jeu, ["adr", "lead_time"])

    # E. On vérifie, on compare avec le début, on enregistre le CSV.
    verifier_qualite(jeu)
    comparer_avant_apres(donnees, jeu)
    exporter_donnees(jeu, "data/hotel_bookings_preprocessed.csv")


if __name__ == "__main__":
    main()

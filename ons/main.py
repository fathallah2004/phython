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
    """Enchaîne l'exploration, le nettoyage, les nouvelles colonnes et l'export."""
    donnees = charger_donnees("data/hotel_bookings.csv")
    afficher_dimensions(donnees)
    afficher_types(donnees)
    afficher_modalites(donnees)
    compter_valeurs_manquantes(donnees)
    compter_doublons(donnees)
    compter_incoherences(donnees)
    examiner_extremes(donnees)

    statistiques = calculer_statistiques(donnees, ["adr", "lead_time"])
    interpreter_statistiques(statistiques)
    afficher_histogramme_lead_time(donnees)
    afficher_boxplot_adr(donnees)
    afficher_barres_market_segment(donnees)
    afficher_heatmap_correlation(donnees)
    montrer_graphiques()

    jeu = supprimer_doublons(donnees)
    comparer_imputation_children(jeu)
    comparer_imputation_country(jeu)
    jeu = imputer_children(jeu)
    jeu = imputer_country(jeu)
    jeu = imputer_agent_et_company(jeu)
    jeu = supprimer_reservations_sans_client(jeu)
    jeu = supprimer_adr_negatif(jeu)
    jeu = supprimer_sejours_sans_nuit(jeu)
    comparer_outliers(jeu, "adr", 3)
    comparer_outliers(jeu, "lead_time", 3)
    jeu = plafonner_adr(jeu)
    jeu = supprimer_doublons(jeu)

    jeu = ajouter_date_arrivee(jeu)
    jeu = ajouter_variables_sejour(jeu)
    jeu = ajouter_classes_lead_time(jeu, 4)
    comparer_classes_lead_time(jeu)
    jeu = encoder_hotel(jeu)
    jeu = regrouper_pays(jeu, 10)
    jeu = encoder_variables_nominales(jeu, ["market_segment", "customer_type"])
    jeu = ajouter_mises_a_echelle(jeu, "adr")
    jeu = ajouter_mises_a_echelle(jeu, "lead_time")
    comparer_mises_a_echelle(jeu, ["adr", "lead_time"])

    verifier_qualite(jeu)
    comparer_avant_apres(donnees, jeu)
    exporter_donnees(jeu, "data/hotel_bookings_preprocessed.csv")


if __name__ == "__main__":
    main()

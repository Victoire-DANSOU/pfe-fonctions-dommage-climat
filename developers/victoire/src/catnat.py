"""Fonctions de lecture et de nettoyage du fichier des arrêtés CatNat (version TACCT de GASPAR).

Source et défauts du fichier : voir SOURCES.md et le notebook 01_exploration_catnat.ipynb.
"""

from pathlib import Path

import pandas as pd

# Noms de colonnes du « Schéma de données » publié sur data.gouv.fr
# (le fichier catnat.csv n'a pas de ligne d'en-tête)
COLONNES = [
    "index", "code_geographique", "libelle_geographique", "epci", "libelle_epci",
    "departement", "libelle_departement", "region", "ept", "libelle_petr",
    "code_pnr", "libelle_pnr", "type_catastrophe", "date_debut", "date_fin", "date_arrete",
]

COLONNES_DATES = ["date_debut", "date_fin", "date_arrete"]

# Catégories retenues pour le RGA (voir notebook 01) : en CatNat, la « Sécheresse » correspond aux
# mouvements de terrain différentiels consécutifs à la sécheresse et à la réhydratation des sols ;
# la catégorie « Retrait-gonflement des argiles » n'apparaît que pour les arrêtés publiés en 2022.
PERILS_RGA = ["Sécheresse", "Retrait-gonflement des argiles"]

# Départements de France métropolitaine : 01 à 95 (le code 20 n'existe plus) plus 2A et 2B
DEPARTEMENTS_METROPOLE = [f"{i:02d}" for i in range(1, 96) if i != 20] + ["2A", "2B"]


def trouver_racine(depart=None):
    """Remonte l'arborescence jusqu'au dossier qui contient SOURCES.md (racine du dépôt)."""
    depart = Path.cwd() if depart is None else Path(depart)
    for dossier in [depart, *depart.parents]:
        if (dossier / "SOURCES.md").exists():
            return dossier
    raise FileNotFoundError("Racine du dépôt introuvable (aucun SOURCES.md dans les dossiers parents)")


def lire_catnat(chemin):
    """Lit catnat.csv brut : UTF-8, séparateur ';', sans en-tête. Toutes les colonnes en texte."""
    return pd.read_csv(chemin, sep=";", encoding="utf-8", header=None, names=COLONNES, dtype=str)


def detecter_arretes_decales(episodes, seuil=0.5):
    """Repère les arrêtés dont les dates sont décalées de -1 jour (voir notebook 01).

    À n'utiliser que sur les épisodes de sécheresse / RGA : ils sont reconnus par périodes calées
    sur le calendrier, donc un épisode correct commence le 1er du mois. Dans un arrêté décalé,
    les épisodes commencent le dernier jour du mois précédent. Le décalage touche un arrêté en
    entier ou pas du tout : on regarde, pour chaque arrêté (valeur brute de date_arrete),
    la part de ses épisodes qui commencent un dernier jour de mois. Au-dessus du seuil, l'arrêté
    est considéré comme décalé.

    Retourne un DataFrame : une ligne par arrêté, avec le nombre d'épisodes, la part de débuts
    en fin de mois, la part de débuts le 1er du mois et l'indicateur « decale ».
    """
    debut = pd.to_datetime(episodes["date_debut"].str[:10], format="%Y-%m-%d", errors="raise")
    return (pd.DataFrame({"date_arrete": episodes["date_arrete"],
                          "fin_de_mois": debut.dt.is_month_end,
                          "premier_du_mois": debut.dt.day == 1})
            .groupby("date_arrete")
            .agg(nb_episodes=("fin_de_mois", "size"),
                 part_debut_fin_de_mois=("fin_de_mois", "mean"),
                 part_debut_1er_du_mois=("premier_du_mois", "mean"))
            .assign(decale=lambda t: t["part_debut_fin_de_mois"] > seuil)
            .reset_index())


def corriger_decalage_dates(episodes, arretes_decales):
    """Ajoute 1 jour aux trois dates des lignes qui appartiennent à un arrêté décalé.

    arretes_decales : liste des valeurs brutes de date_arrete à corriger
    (sortie de detecter_arretes_decales filtrée sur decale == True).
    Ajoute les colonnes <date>_dt (dates corrigées, sans l'heure) et « decale » (booléen).
    Le DataFrame d'entrée n'est pas modifié.
    """
    sortie = episodes.copy()
    sortie["decale"] = sortie["date_arrete"].isin(arretes_decales)
    for col in COLONNES_DATES:
        jour = pd.to_datetime(sortie[col].str[:10], format="%Y-%m-%d", errors="raise")
        sortie[col + "_dt"] = jour + pd.to_timedelta(sortie["decale"].astype(int), unit="D")
    return sortie


def episodes_vers_commune_annee(episodes, annee_min, annee_max):
    """Passe d'une table d'épisodes (une ligne = commune x arrêté) à une table commune x année.

    Règle de chevauchement : une commune est reconnue l'année A si au moins un épisode reconnu
    a au moins un jour dans l'année A (date_debut_dt <= 31/12/A et date_fin_dt >= 01/01/A).
    Seules les années annee_min à annee_max (incluses) sont gardées.
    Retourne une ligne par (commune, année) reconnue, avec le nombre d'épisodes concernés.
    """
    e = episodes.copy()
    e["annee_deb"] = e["date_debut_dt"].dt.year.clip(lower=annee_min)
    e["annee_fin"] = e["date_fin_dt"].dt.year.clip(upper=annee_max)
    e = e[e["annee_deb"] <= e["annee_fin"]]
    # Une ligne par année couverte par l'épisode
    e["annee"] = [list(range(a, b + 1)) for a, b in zip(e["annee_deb"], e["annee_fin"])]
    e = e.explode("annee")
    e["annee"] = e["annee"].astype(int)
    return (e.groupby(["code_geographique", "annee"], as_index=False)
              .agg(libelle_geographique=("libelle_geographique", "first"),
                   departement=("departement", "first"),
                   libelle_departement=("libelle_departement", "first"),
                   nb_episodes=("date_debut_dt", "size"))
              [["code_geographique", "libelle_geographique", "departement", "libelle_departement",
                "annee", "nb_episodes"]])

"""Lecture des données mensuelles SIM (Météo-France) et construction des mailles de la grille.

Source et documentation : voir SOURCES.md et le notebook 03_donnees_alea_exposition.ipynb.
"""

import geopandas as gpd
import pandas as pd
from shapely.geometry import box

# Système de coordonnées des champs LAMBX / LAMBY : Lambert II étendu, en hectomètres
# (documentation Météo-France « Données Mensuelles SIM », fichier sim-mensuelles-parametres-20260415.pdf).
# Code EPSG du Lambert II étendu : 27572.
CRS_LAMBERT2_ETENDU = "EPSG:27572"

# Côté d'une maille SIM : 8 km (page Météo-France « Données climatologiques » :
# « mailles géographiques fixes et arrêtées de 8 kilomètres de côté »)
COTE_MAILLE_M = 8000


def lire_sim_mensuel(chemin):
    """Lit un fichier annuel MENS_SIM2_AAAA.csv.gz (séparateur ';', une ligne par point x mois)."""
    sim = pd.read_csv(chemin, sep=";")
    sim["annee"] = sim["DATE"] // 100
    sim["mois"] = sim["DATE"] % 100
    return sim


def mailles_sim(points, cote_m=COTE_MAILLE_M):
    """Construit les mailles carrées (cote_m de côté) centrées sur les points LAMBX / LAMBY.

    points : DataFrame avec les colonnes LAMBX et LAMBY (hectomètres, Lambert II étendu).
    Retourne un GeoDataFrame en Lambert II étendu (EPSG:27572), une ligne par point distinct.
    """
    p = points[["LAMBX", "LAMBY"]].drop_duplicates().reset_index(drop=True)
    x = p["LAMBX"] * 100  # hm -> m
    y = p["LAMBY"] * 100
    demi = cote_m / 2
    geometrie = [box(a - demi, b - demi, a + demi, b + demi) for a, b in zip(x, y)]
    return gpd.GeoDataFrame(p, geometry=geometrie, crs=CRS_LAMBERT2_ETENDU)

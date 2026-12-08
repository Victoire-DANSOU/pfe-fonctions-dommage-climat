# Sources des données

Toutes les données brutes sont dans `data/raw/` et ne sont jamais modifiées. Le dossier `data/` n'est pas versionné : chaque membre retélécharge les fichiers depuis les URL ci-dessous et les place dans `data/raw/` sous le nom indiqué.

## 1. Arrêtés de catastrophe naturelle par commune (version TACCT de GASPAR)

| Élément | Valeur |
|---|---|
| Fichier local | `data/raw/catnat.csv` |
| Producteur | TACCT (Trajectoires d'Adaptation au Changement Climatique des Territoires), d'après la base nationale GASPAR (ministère de la Transition écologique) |
| Jeu de données | « Arrêtés de catastrophe naturelle par commune » : https://www.data.gouv.fr/datasets/arretes-de-catastrophe-naturelle-par-commune |
| URL de la ressource | https://static.data.gouv.fr/resources/arretes-de-catastrophe-naturelle-par-commune/20260720-124514/catnat.csv |
| Mise en ligne de la ressource | 2026-07-20 (data.gouv.fr) |
| Millésime de la source GASPAR | septembre 2025 (d'après la description du jeu) |
| Licence | Licence Ouverte 2.0 |
| Date de téléchargement | 2026-12-07 au plus tard (date de modification du fichier local, téléchargé par l'utilisateur). Date exacte à confirmer |
| Taille / empreinte | 52 632 829 octets, SHA-256 `9fb325a8a5a8cb05cdae8b5b0c54133b201a97a2455634a871775e1904ccf3a2` |
| Format | CSV, séparateur `;`, UTF-8, **sans ligne d'en-tête**, 260 601 lignes × 16 colonnes |
| Noms de colonnes | Repris du « Schéma de données » de la description de la ressource sur data.gouv.fr (consulté le 2026-12-07) |

Source officielle amont : base GASPAR, https://www.data.gouv.fr/datasets/base-nationale-de-gestion-assistee-des-procedures-administratives-relatives-aux-risques-gaspar

Défauts signalés par des utilisateurs dans les discussions data.gouv.fr du jeu GASPAR (sans réponse du producteur) :
- « Données erronées et/ou en doublon » (2025-11-28) : lignes en double et dates décalées de -1 jour par rapport à Légifrance.
- « Lignes répétées sur GASPAR CatNat du 06/03/2025 » (2025-04-10).
- « retour sur la table catnat_gaspar.csv » (2024-07-31) : 8 cas de date de fin postérieure à la publication de l'arrêté, durées de plus d'un an.

Ces défauts sont contrôlés dans `developers/victoire/notebooks/01_exploration_catnat.ipynb`.

## Choix de méthode

Ces choix concernent la table des reconnaissances CatNat RGA, construite dans `developers/victoire/notebooks/02_comptage_rga_departement.ipynb`.

- **Périls retenus** : « Sécheresse » et « Retrait-gonflement des argiles ». En CatNat, la sécheresse reconnue correspond aux mouvements de terrain différentiels consécutifs à la sécheresse et à la réhydratation des sols, c'est-à-dire au RGA. La catégorie « Retrait-gonflement des argiles » n'apparaît que pour 4 arrêtés publiés en 2022.
- **Territoire** : France métropolitaine seulement (départements 01 à 95, 2A et 2B), car le SWI de Météo-France ne couvre pas les DOM.
- **Correction des dates** : 15 arrêtés ont leurs dates décalées de -1 jour. On les repère parce que la majorité de leurs épisodes commencent le dernier jour d'un mois au lieu du 1er. On ajoute 1 jour aux trois dates de leurs lignes. Le décalage ne dépend pas de l'heure (01:00 ou 02:00) présente dans le fichier.
- **Doublons** : supprimés après la correction des dates, sur la clé commune + date de début + date de fin + date de l'arrêté. On en compte 4 053 avant comme après correction.
- **Année retenue** : l'année de l'épisode, et non celle de l'arrêté, pour pouvoir la comparer au SWI de la même année.
- **Règle de chevauchement** : une commune est reconnue l'année A si au moins un épisode reconnu a au moins un jour dans l'année A. Un épisode de plusieurs années compte pour chacune des années couvertes.
- **Période** : 1989 à 2023. Aucun épisode 2024-2025 n'est reconnu dans le fichier, à cause du délai de demande de 24 mois. **2023 est probablement incomplète**.
- **Biais avant 2000** : avant 2000, beaucoup d'épisodes reconnus durent plusieurs années (médiane de 2 à 4 ans). Avec la règle de chevauchement, les années 1989-1999 sont donc gonflées. Depuis 2002, aucun épisode ne dépasse un an.
- **Les refus sont absents** : le fichier ne contient que les reconnaissances. Une commune × année absente (valeur 0) peut correspondre à une demande refusée, à une absence de demande ou à une absence de sinistre. On ne peut pas les distinguer avec ces données.
- **Fusions de communes (à traiter plus tard)** : les codes INSEE changent avec les fusions de communes, et le nombre de communes reconnues dépend du découpage communal. Constat du notebook 03 : tous les codes du fichier CatNat TACCT existent dans le COG 2026, et 99,9 % des libellés sont identiques. TACCT a donc déjà rattaché les arrêtés aux communes récentes. Conséquence à garder en tête : un arrêté qui ne visait qu'une ancienne commune est porté par toute la commune nouvelle. Le millésime exact du COG utilisé par TACCT n'est pas documenté. À harmoniser plus tard avec le COG, qui servira aussi de dénominateur (nombre total de communes par département).
- **Période de modélisation : 2002-2022.** Avant 2002, les épisodes pluriannuels gonflent la règle de chevauchement (voir notebook 02). 2023 est exclue car probablement incomplète.
- **Départements tests** : 31 (Haute-Garonne) pour la calibration, 57 (Moselle) pour tester le transfert du modèle à un autre territoire.
- **Mois du SWI pour les cartes de contrôle** : août, le mois de 2022 où le SWI médian est le plus bas, pour la France (0,156), la Haute-Garonne (0,162) et la Moselle (0,110). Ce n'est pas encore le choix de l'indicateur du modèle.
- **Indicateur d'aléa : SWI de SIM, et non le « SWI uniforme » CatNat.** Le SWI uniforme sert directement à décider des reconnaissances. Le critère est une durée de retour d'au moins 25 ans sur la maille SIM de 8 km, d'après la circulaire du 10 mai 2019. Un modèle construit dessus réapprendrait donc la règle administrative au lieu de la relation entre sécheresse et sinistres. On garde le SWI de la chaîne SIM mensuelle, issu du même modèle de surface (Safran-Isba) mais distinct de la configuration CatNat.
  - Source vérifiée : la page Météo-France « Données climatologiques », section « Données mensuelles d'indice d'humidité des sols (SWI) pour le dispositif CatNat » (https://confluence-meteofrance.atlassian.net/wiki/spaces/OpenDataMeteoFrance/pages/621510657/Donn+es+climatologiques). Elle indique que le SWI uniforme est « utilisé par Météo-France dans les rapports élaborés pour la commission interministérielle CatNat », que cette configuration « uniforme » est « spécifique au dispositif CatNat », et cite la « circulaire du 29 avril 2024 (Procédure de reconnaissance de l'état de catastrophe naturelle) » pour le calcul de la valeur mensuelle.
  - **Non vérifié sur le texte officiel** : la circulaire du 10 mai 2019 (référence NOR, texte du critère « durée de retour ≥ 25 ans ») et le contenu exact de la circulaire du 29 avril 2024. Légifrance n'a pas pu être consulté automatiquement. À vérifier et à citer avec leur NOR avant le rapport.
- **Changement de règle en 2019 (à traiter plus tard)** : le critère météorologique de reconnaissance a changé avec la circulaire de 2019, et la circulaire de 2024 a pu le modifier à nouveau (à vérifier). La probabilité d'être reconnu à sécheresse égale n'est donc pas la même avant et après. Il faudra ajouter une variable avant/après 2019 (et peut-être après 2024) dans le modèle.
- **Carte d'exposition 2026 sur une période 2002-2022** : la carte d'exposition utilisée est celle de 2026. Géorisques indique que l'arrêté du 9 janvier 2026 « met à jour la carte d'exposition au retrait-gonflement des argiles (RGA) de 2020 pour intégrer la forte sinistralité de ces dernières années ». Cela pose deux limites :
  - **anachronisme** : on applique à 2002-2022 un zonage postérieur à la période ;
  - **circularité** : le zonage intègre en partie les sinistres que le modèle cherche à expliquer, ce qui peut surestimer le pouvoir explicatif de l'exposition argile.

  À discuter : comparer avec la carte de 2020 (si elle reste téléchargeable), ou interpréter l'effet de l'argile avec prudence.

## 2. Carte d'exposition au retrait-gonflement des argiles (BRGM / Géorisques)

| Élément | Valeur |
|---|---|
| Fichiers locaux | `data/raw/rga/AleaRG_2025_31_L93.zip` (3 673 115 octets), `data/raw/rga/AleaRG_2025_57_L93.zip` (5 856 343 octets) |
| Producteur | BRGM et ministère de la Transition écologique (site Géorisques) |
| Page | https://www.georisques.gouv.fr/donnees/bases-de-donnees/retrait-gonflement-des-argiles (même contenu que `…/retrait-gonflement-des-argiles-version-2026`) |
| URL des fichiers | https://files.georisques.fr/argiles/2025/AleaRG_2025_31_L93.zip et https://files.georisques.fr/argiles/2025/AleaRG_2025_57_L93.zip |
| Comment le lien a été trouvé | La page charge la liste des fichiers par un script officiel (`bases-de-donnees.js`), qui interroge `https://www.georisques.gouv.fr/webappReport/ws/telechargement/alearg_25?anneemin=2003`. Ce service renvoie, pour chaque département, le lien ci-dessus |
| Millésime | **Carte d'exposition 2026**, définie par l'arrêté du 9 janvier 2026, applicable aux ventes et contrats conclus à partir du 1er juillet 2026. Les fichiers portent « 2025 » dans leur nom et sont datés du 28/11/2025 (en-tête HTTP Last-Modified) : c'est l'année de production |
| Format | Shapefile dans un zip (avec .prj), Lambert 93 (EPSG:2154). Champs : `gid`, `insee_dep`, `niveau`, `surf_m2` |
| Licence | Etalab 2.0 (mention de pied de page de Géorisques : « Sauf mention contraire, tous les contenus de ce site sont sous licence etalab-2.0 ») |
| Date de téléchargement | 2026-12-08 |
| Codes du champ `niveau` | **1 = « Exposition faible », 2 = « Exposition moyenne », 3 = « Exposition forte »**. Aucune métadonnée dans le zip (seulement .cpg, .dbf, .prj, .shp, .shx) et rien sur la page Géorisques. La correspondance vient de l'API officielle de Géorisques, `https://www.georisques.gouv.fr/api/v1/rga?latlon=<lon>,<lat>`, qui renvoie `codeExposition` et `exposition`. Contrôle du 2026-12-08 (notebook 03) : 15 points pris dans nos polygones (3 par niveau et par département) donnent 15 concordances sur 15. Hors polygone, l'API renvoie une réponse vide, d'où le traitement en « non classé ». **Limite** : aucun texte écrit (notice, métadonnées, arrêté) n'a été trouvé pour confirmer. La documentation de l'API et les pages du jeu étaient inaccessibles lors de la recherche. La Moselle n'a aucun polygone de niveau 1 |
| Millésime et période d'étude | Carte 2026, appliquée à la période 2002-2022 : anachronisme et risque de circularité, car le zonage intègre la sinistralité récente (voir « Choix de méthode ») |

## 3. Humidité des sols : SIM mensuelle (Météo-France)

| Élément | Valeur |
|---|---|
| Producteur | Météo-France |
| Page | « Données changement climatique - SIM mensuelle » : https://www.data.gouv.fr/datasets/donnees-changement-climatique-sim-mensuelle |
| Fichiers de données | `data/raw/sim/MENS_SIM2_AAAA.csv.gz` pour AAAA = 2002 à 2022 (21 fichiers, de 3,80 à 3,94 Mo chacun, 78 Mo au total ; 2022 : 3 866 503 octets). URL : https://meteofrance.s3.sbg.io.cloud.ovh.net/data/REF_CC/SIM_MENS/MENS_SIM2_AAAA.csv.gz, listées une par une dans les ressources du jeu (ressources mises à jour le 2026-07-31). Chaque fichier : 118 704 lignes (9 892 points × 12 mois), mêmes 22 colonnes |
| Grille | `data/raw/sim/grille/shp-sim-france.{shp,shx,dbf,cpg}` (ressources « SHP_SIM_FRANCE » du même jeu, mises en ligne le 2026-05-19) : https://static.data.gouv.fr/resources/donnees-changement-climatique-sim-mensuelle/20260519-083359/shp-sim-france.shp, …/20260519-083404/shp-sim-france.shx, …/20260519-083353/shp-sim-france.dbf, …/20260519-083346/shp-sim-france.cpg. **Aucun fichier .prj n'est fourni** : les points sont en degrés (`lon_dg`, `lat_dg`), et l'hypothèse WGS84 est vérifiée dans le notebook 03 |
| Documentation | `data/raw/sim/doc/sim-mensuelles-parametres-20260415.pdf` : https://static.data.gouv.fr/resources/donnees-changement-climatique-sim-mensuelle/20260804-123328/sim-mensuelles-parametres-20260415.pdf ; page Météo-France « Données climatologiques » : https://confluence-meteofrance.atlassian.net/wiki/spaces/OpenDataMeteoFrance/pages/621510657/Donn+es+climatologiques |
| Variable d'humidité des sols | `SWI`, « Indice d'humidité des sols (moyenne mensuel) ». Le PDF indique « % », mais les valeurs et la page Météo-France indiquent un indice sans unité, entre 0 (sol très sec) et 1 (réserve utile atteinte) |
| Licence | Licence Ouverte 2.0 (champ licence du jeu sur data.gouv.fr) |
| Date de téléchargement | 2026-12-08 (2022 d'abord, puis 2002-2021 après validation, le même jour) |

À noter : Météo-France publie aussi un jeu dédié, « Données mensuelles de référence d'indice d'humidité des sols pour le dispositif CatNat » (https://www.data.gouv.fr/datasets/donnees-mensuelles-de-reference-dindice-dhumidite-des-sols-pour-le-dispositif-catnat). Il fournit le « SWI uniforme » sur les 8 981 mailles, celui qui sert aux décisions CatNat. Il n'est pas téléchargé.

## 4. Référentiel des communes

### Code officiel géographique (INSEE), millésime 2026

| Élément | Valeur |
|---|---|
| Producteur | INSEE |
| Page | https://www.data.gouv.fr/datasets/code-officiel-geographique-1 (renvoie à https://www.insee.fr/fr/information/2560452) |
| Fichiers | `data/raw/cog/v_commune_2026.csv` (3 565 935 octets) : https://www.insee.fr/fr/statistiques/fichier/8740222/v_commune_2026.csv ; `data/raw/cog/v_mvt_commune_2026.csv` (2 076 555 octets) : https://www.insee.fr/fr/statistiques/fichier/8740222/v_mvt_commune_2026.csv |
| Contenu | Communes au 01/01/2026 (champ `TYPECOM` : COM, COMD, COMA, ARM) ; événements survenus aux communes depuis 1943 |
| Licence | Licence Ouverte (`fr-lo` sur data.gouv.fr) |
| Date de téléchargement | 2026-12-08 |

### Contours des communes et départements (IGN), ADMIN EXPRESS COG CARTO PE, édition 2026

| Élément | Valeur |
|---|---|
| Producteur | IGN |
| Pages | Fiche produit : https://geoservices.ign.fr/adminexpress (redirige vers cartes.gouv.fr) ; fiche data.gouv.fr : https://www.data.gouv.fr/datasets/admin-express-admin-express-cog-admin-express-cog-carto-admin-express-cog-carto-pe-admin-express-cog-carto-plus-pe ; API de téléchargement documentée par l'IGN : https://cartes.gouv.fr/aide/fr/guides-utilisateur/utiliser-les-services-de-la-geoplateforme/telechargement/ |
| Fichiers | `data/raw/ign/ADMIN-EXPRESS-COG-CARTO-PE_2026_commune.parquet` (13 240 380 octets) : https://data.geopf.fr/telechargement/download/ADMIN-EXPRESS-COG-CARTO-PE/ADMIN-EXPRESS-COG-CARTO-PE_4-0__GEOPARQUET_WGS84G_FRA_2026-01-01/commune.parquet ; `…_departement.parquet` (1 131 216 octets) : même dossier, `departement.parquet` |
| Millésime | Édition du 2026-01-01, qui intègre le COG au 1er janvier 2026 |
| Format | GeoParquet, coordonnées géographiques (OGC:CRS84), géométrie dans la colonne `geometrie` ; contours simplifiés (« petite échelle ») |
| Licence | Licence Ouverte 2.0 (fiche data.gouv.fr de l'IGN) |
| Date de téléchargement | 2026-12-08 |
| Alternative non téléchargée | Version CARTO (contours plus précis) : `commune.parquet` de 119,6 Mo, en attente d'accord si nécessaire |

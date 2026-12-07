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

## 2. À venir (pas encore téléchargé)

- Humidité des sols (SWI), Météo-France, SIM mensuelle, grille 8 km : https://www.data.gouv.fr/datasets/donnees-changement-climatique-sim-mensuelle
- Exposition au retrait-gonflement des argiles, BRGM / Géorisques : https://www.georisques.gouv.fr/donnees/bases-de-donnees/retrait-gonflement-des-argiles

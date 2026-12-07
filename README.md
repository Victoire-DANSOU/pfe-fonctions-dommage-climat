# PFE ENSAI : fonctions de dommage climatiques pour le secteur financier

Projet de fin d'études de l'ENSAI (sujet FIN1, encadré par Onepoint). Il vise à construire des fonctions de dommage climatiques à partir de données publiques uniquement.

| Développeuse | Sujet | Espace |
|---|---|---|
| Victoire | Retrait-gonflement des argiles (RGA) : probabilité de sinistre selon l'argile du sol et la sévérité de la sécheresse | [developers/victoire/](developers/victoire/) |
| Irma | Sécheresse agricole | [developers/irma/](developers/irma/) |

## Organisation du dépôt

```
data/                 données communes, NON versionnées (voir SOURCES.md)
  raw/                fichiers téléchargés, intacts, jamais modifiés
  processed/          tables nettoyées produites par les notebooks
developers/
  victoire/
    notebooks/        notebooks Jupyter d'exploration et d'analyse
    src/              fonctions Python réutilisables propres à ce sujet
  irma/
    notebooks/
    src/
src/                  fonctions communes aux deux sujets
SOURCES.md            source de chaque donnée (producteur, URL, date de téléchargement)
```

## Conventions

- **Langage** : Python uniquement (pandas, geopandas si besoin), dans des notebooks Jupyter. Code commenté en français.
- **Nommage des notebooks** : `NN_theme_description.ipynb`, numérotés dans l'ordre du traitement. Exemples : `01_exploration_catnat.ipynb`, `02_comptage_rga_departement.ipynb`.
- **Nommage des tables produites** : `data/processed/<theme>_<contenu>.<ext>`, par exemple `catnat_rga_commune_annee.parquet`. Le notebook qui produit une table indique son chemin.
- **Données** : rien n'est inventé. Un nom de colonne, un code ou un chiffre est toujours vérifié dans le fichier ou dans sa documentation officielle. Toute nouvelle donnée est ajoutée à `SOURCES.md`.
- **Chemins** : les notebooks repèrent la racine du dépôt (le dossier qui contient `SOURCES.md`) et lisent les données dans `data/`. Ils fonctionnent donc depuis n'importe quel sous-dossier.

## Démarrage

1. Cloner le dépôt.
2. Télécharger les fichiers listés dans `SOURCES.md` et les placer dans `data/raw/` sous le nom indiqué.
3. Lancer les notebooks de son espace dans l'ordre de leur numéro.

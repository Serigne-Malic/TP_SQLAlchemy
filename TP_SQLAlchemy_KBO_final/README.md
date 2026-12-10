# TP SQLAlchemy – KBO

## Prérequis
- Python 3.9 ou supérieur
- Les CSV KBO extraits dans `KboOpenData/`
- SQLAlchemy 2.x

## Installation
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Structure attendue
```text
TP_SQLAlchemy_KBO/
├── KboOpenData/
│   ├── enterprise.csv
│   ├── establishment.csv
│   ├── denomination.csv
│   ├── address.csv
│   ├── activity.csv
│   ├── contact.csv
│   └── code.csv
├── database/
├── database.py
├── models.py
├── import_data.py
├── queries.py
└── main.py
```

## Import de test
Dans `import_data.py`, laisser `SAMPLE_ENTERPRISES = 100`, puis :
```bash
python import_data.py
```
Pour importer toutes les entreprises, remplacer cette valeur par `None`.
L'import de `activity.csv` se fait par lots de 2 000 lignes.

## Exécution des questions
```bash
python main.py
```

## Points à valider avec les valeurs réelles du référentiel
Les codes `TypeOfDenomination`, `ContactType`, la catégorie des formes juridiques
et le libellé exact de la version NACE peuvent dépendre du référentiel KBO livré.
Avant de remettre le travail, contrôler ces valeurs dans `code.csv` et dans les
colonnes correspondantes. Les paramètres sont regroupés au début de `queries.py`.

## Attention
Le script d'import réinitialise les tables avant chaque import (`drop_all`).
Ne l'exécuter que sur la base de test, car les données existantes seront supprimées.

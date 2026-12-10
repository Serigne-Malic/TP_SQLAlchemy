"""
Importe les CSV KBO vers SQLite.
- Pour un jeu de test : SAMPLE_ENTERPRISES = 100.
- Pour importer toutes les entreprises : SAMPLE_ENTERPRISES = None.
Les fichiers CSV doivent être extraits dans le dossier KboOpenData/.
"""
import csv
from pathlib import Path
from sqlalchemy import inspect
from database import engine, SessionLocal, Base
from models import Enterprise, Establishment, Denomination, Address, Activity, Contact, Code

BASE_DIR = Path(__file__).resolve().parent
CSV_DIR = BASE_DIR / "KboOpenData"
BATCH_SIZE = 2000

# Mettre 100 pour un premier essai, puis None pour le jeu complet.
SAMPLE_ENTERPRISES = None

MODEL_BY_FILE = {
    "enterprise": Enterprise,
    "establishment": Establishment,
    "denomination": Denomination,
    "address": Address,
    "activity": Activity,
    "contact": Contact,
    "code": Code,
}

def open_csv(filename):
    path = CSV_DIR / f"{filename}.csv"
    if not path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {path}")
    # Les CSV KBO sont généralement en UTF-8 avec BOM éventuel.
    return path.open("r", encoding="utf-8-sig", newline="")

def read_enterprise_numbers():
    numbers = set()
    with open_csv("enterprise") as file:
        reader = csv.DictReader(file)
        for row in reader:
            number = row.get("EnterpriseNumber")
            if number:
                numbers.add(number)
                if SAMPLE_ENTERPRISES is not None and len(numbers) >= SAMPLE_ENTERPRISES:
                    break
    return numbers

def chunks(iterator, size):
    batch = []
    for item in iterator:
        batch.append(item)
        if len(batch) >= size:
            yield batch
            batch = []
    if batch:
        yield batch

def import_file(name, model, selected_numbers=None):
    total = 0
    with open_csv(name) as file:
        reader = csv.DictReader(file)
        # Associe les noms des colonnes CSV aux attributs Python du modèle ORM.
        mapper = inspect(model)
        csv_to_model = {
            prop.columns[0].name: prop.key
            for prop in mapper.column_attrs
            if prop.columns
        }
        def rows():
            for row in reader:
                entity = row.get("EntityNumber")
                enterprise = row.get("EnterpriseNumber")
                if selected_numbers is not None:
                    # Les fichiers qui utilisent EntityNumber peuvent contenir
                    # des entreprises et des établissements : on conserve les
                    # lignes dont l'identifiant correspond à une entreprise
                    # de l'échantillon ou l'EnterpriseNumber associé.
                    if entity and entity not in selected_numbers and enterprise not in selected_numbers:
                        continue
                    if enterprise and enterprise not in selected_numbers:
                        continue
                cleaned = {}
                for csv_column, model_key in csv_to_model.items():
                    value = row.get(csv_column)
                    if value == "":
                        value = None
                    if value is not None:
                        cleaned[model_key] = value
                yield cleaned

        with SessionLocal() as session:
            for batch in chunks(rows(), BATCH_SIZE):
                session.bulk_insert_mappings(model, batch)
                session.commit()
                total += len(batch)
    print(f"{name}.csv : {total} lignes importées")

def main():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    selected = None
    if SAMPLE_ENTERPRISES is not None:
        selected = read_enterprise_numbers()
        print(f"Échantillon : {len(selected)} entreprises")

    # L'entreprise doit être importée avant les établissements (clé étrangère).
    import_file("enterprise", Enterprise, selected)
    import_file("establishment", Establishment, selected)
    import_file("denomination", Denomination, selected)
    import_file("address", Address, selected)
    import_file("activity", Activity, selected)
    import_file("contact", Contact, selected)
    import_file("code", Code, None)

    print("Import terminé.")

if __name__ == "__main__":
    main()

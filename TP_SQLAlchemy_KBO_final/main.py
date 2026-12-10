from database import Base, engine
from models import Enterprise, Establishment, Denomination, Address, Activity, Contact, Code
import queries


def create_database():
    Base.metadata.create_all(engine)
    print("Base SQLite prête.")

def display(title, rows, limit=20):
    print(f"\n--- {title} ---")

    for row in rows[:limit]:

        if title == "Question 2":
            print(f"Numéro d'entreprise : {row.enterprise_number}")
            print(f"Date de création    : {row.start_date}")
            print(f"Statut              : {row.status}")
            print(f"Forme juridique     : {row.juridical_form}")
            print("-" * 50)

        else:
            print(row)

    print(f"Nombre de résultats affichés : {min(len(rows), limit)} / {len(rows)}")



def main():
    create_database()

    # Exécuter les questions après avoir lancé import_data.py.
    display("Question 1", queries.question_1())
    display("Question 2", queries.question_2())
    display("Question 3", queries.question_3())
    display("Question 4", queries.question_4())

    code, results = queries.question_5()
    print(f"\nCode NACE trouvé : {code}")
    display("Question 5", results)

    code, before, after = queries.question_6()
    print(f"\nQuestion 6 - Code NACE : {code}")
    print("Plan AVANT index :")
    for row in before:
        print(row)
    print("Plan APRÈS index :")
    for row in after:
        print(row)


if __name__ == "__main__":
    main()

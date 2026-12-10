from datetime import date
from sqlalchemy import select, func, and_, or_, exists, not_
from database import SessionLocal
from models import Enterprise, Establishment, Denomination, Address, Activity, Contact, Code

# Les codes de type de contact et de dénomination peuvent varier selon le référentiel.
# Vérifier les valeurs présentes dans les CSV avant de modifier ces paramètres.
FRENCH_LANGUAGE = "FR"
REGISTERED_OFFICE_ADDRESS = "REGO"
OFFICIAL_DENOMINATION_TYPE = "001"
PHONE_CONTACT_TYPES = ("TEL", "PHONE", "GSM")
NACE_VERSION_2025 = ("2025", "NACE 2025", "NACE2025")


def question_1():
    """Entreprises dont le siège est à Bruxelles et dénomination française."""
    with SessionLocal() as session:
        stmt = (
            select(Enterprise.enterprise_number, Denomination.denomination)
            .join(Address, Address.entity_number == Enterprise.enterprise_number)
            .join(Denomination, Denomination.entity_number == Enterprise.enterprise_number)
            .where(
                Address.type_of_address == REGISTERED_OFFICE_ADDRESS,
                Address.municipality_fr == "Bruxelles",
                Denomination.language == FRENCH_LANGUAGE,
                Denomination.type_of_denomination == OFFICIAL_DENOMINATION_TYPE,
            )
            .distinct()
            .order_by(Enterprise.enterprise_number)
        )
        return session.execute(stmt).all()


def question_2():
    """Entreprises actives créées il y a plus de 100 ans, sans téléphone."""
    cutoff = date.today().replace(year=date.today().year - 100).isoformat()
    phone_exists = exists(
        select(Contact.id).where(
            Contact.entity_number == Enterprise.enterprise_number,
            func.upper(Contact.contact_type).in_(PHONE_CONTACT_TYPES),
            Contact.value.is_not(None),
            Contact.value != "",
        )
    )
    with SessionLocal() as session:
        stmt = (
            select(Enterprise)
            .where(
                Enterprise.status == "AC",
                Enterprise.start_date.is_not(None),
                Enterprise.start_date < cutoff,
                not_(phone_exists),
            )
            .order_by(Enterprise.start_date)
        )
        return session.scalars(stmt).all()


def question_3():
    """Top 10 des entreprises ayant le plus d'établissements."""
    with SessionLocal() as session:
        stmt = (
            select(
                Enterprise.enterprise_number,
                func.count(Establishment.establishment_number).label("nombre_etablissements"),
            )
            .join(Establishment, Establishment.enterprise_number == Enterprise.enterprise_number)
            .group_by(Enterprise.enterprise_number)
            .order_by(func.count(Establishment.establishment_number).desc())
            .limit(10)
        )
        return session.execute(stmt).all()


def question_4():
    """Nombre d'entreprises actives par forme juridique, avec libellé français."""
    with SessionLocal() as session:
        stmt = (
            select(
                Enterprise.juridical_form,
                Code.description,
                func.count(Enterprise.enterprise_number).label("nombre"),
            )
            .outerjoin(
                Code,
                and_(
                    Code.code == Enterprise.juridical_form,
                    func.upper(Code.language) == "FR",
                    func.lower(Code.category).like("%juridical%"),
                ),
            )
            .where(Enterprise.status == "AC")
            .group_by(Enterprise.juridical_form, Code.description)
            .order_by(func.count(Enterprise.enterprise_number).desc())
        )
        return session.execute(stmt).all()


def find_full_service_restaurant_code(session):
    """Recherche le code NACE 2025 via le libellé dans la table code."""
    stmt = select(Code.code).where(
        func.lower(Code.description).like("%restauration à service complet%"),
        func.upper(Code.language) == "FR",
    )
    return session.scalars(stmt).first()


def question_5():
    """Entreprises avec activité principale NACE 2025 de restauration à service complet."""
    with SessionLocal() as session:
        nace_code = find_full_service_restaurant_code(session)
        if nace_code is None:
            raise ValueError(
                "Code introuvable dans code.csv. Vérifier le libellé français "
                "ou la catégorie de code NACE dans le référentiel."
            )
        stmt = (
            select(Activity.entity_number, Activity.nace_code)
            .join(Enterprise, Enterprise.enterprise_number == Activity.entity_number)
            .where(
                Activity.classification == "MAIN",
                Activity.nace_code == nace_code,
                Activity.nace_version.in_(NACE_VERSION_2025),
            )
            .distinct()
        )
        return nace_code, session.execute(stmt).all()


def question_6():
    """Compare EXPLAIN QUERY PLAN avant et après index sur NaceCode."""
    with SessionLocal() as session:
        nace_code = find_full_service_restaurant_code(session)
        if nace_code is None:
            raise ValueError("Code NACE de restauration introuvable dans la table code.")

        sql = """
        SELECT EntityNumber
        FROM activity
        WHERE Classification = ?
          AND NaceCode = ?
          AND NaceVersion IN (?, ?, ?)
        """

        def explain():
            return session.connection().exec_driver_sql(
                "EXPLAIN QUERY PLAN " + sql,
                ("MAIN", nace_code, *NACE_VERSION_2025),
            ).all()

        # Plan initial : suppression de l'index s'il existe déjà.
        session.connection().exec_driver_sql("DROP INDEX IF EXISTS ix_activity_nace_code")
        before = explain()

        # Création de l'index demandé.
        session.connection().exec_driver_sql(
            "CREATE INDEX ix_activity_nace_code ON activity (NaceCode)"
        )
        after = explain()
        session.commit()
        return nace_code, before, after

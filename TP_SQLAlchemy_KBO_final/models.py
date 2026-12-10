from typing import Optional
from sqlalchemy import String, Integer, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base


class Enterprise(Base):
    __tablename__ = "enterprise"

    enterprise_number: Mapped[str] = mapped_column("EnterpriseNumber", String(20), primary_key=True)
    status: Mapped[Optional[str]] = mapped_column("Status", String(10))
    juridical_situation: Mapped[Optional[str]] = mapped_column("JuridicalSituation", String(10))
    type_of_enterprise: Mapped[Optional[str]] = mapped_column("TypeOfEnterprise", String(10))
    juridical_form: Mapped[Optional[str]] = mapped_column("JuridicalForm", String(30))
    juridical_form_cac: Mapped[Optional[str]] = mapped_column("JuridicalFormCAC", String(30))
    start_date: Mapped[Optional[str]] = mapped_column("StartDate", String(20))

    establishments: Mapped[list["Establishment"]] = relationship(back_populates="enterprise")


class Establishment(Base):
    __tablename__ = "establishment"

    establishment_number: Mapped[str] = mapped_column("EstablishmentNumber", String(20), primary_key=True)
    start_date: Mapped[Optional[str]] = mapped_column("StartDate", String(20))
    enterprise_number: Mapped[str] = mapped_column(
        "EnterpriseNumber", String(20),
        ForeignKey("enterprise.EnterpriseNumber"), nullable=False
    )
    enterprise: Mapped["Enterprise"] = relationship(back_populates="establishments")


class Denomination(Base):
    __tablename__ = "denomination"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    entity_number: Mapped[str] = mapped_column("EntityNumber", String(20), index=True)
    language: Mapped[Optional[str]] = mapped_column("Language", String(10))
    type_of_denomination: Mapped[Optional[str]] = mapped_column("TypeOfDenomination", String(30))
    denomination: Mapped[Optional[str]] = mapped_column("Denomination", String(500))


class Address(Base):
    __tablename__ = "address"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    entity_number: Mapped[str] = mapped_column("EntityNumber", String(20), index=True)
    type_of_address: Mapped[Optional[str]] = mapped_column("TypeOfAddress", String(20))
    country_nl: Mapped[Optional[str]] = mapped_column("CountryNL", String(100))
    country_fr: Mapped[Optional[str]] = mapped_column("CountryFR", String(100))
    zipcode: Mapped[Optional[str]] = mapped_column("Zipcode", String(20))
    municipality_nl: Mapped[Optional[str]] = mapped_column("MunicipalityNL", String(150))
    municipality_fr: Mapped[Optional[str]] = mapped_column("MunicipalityFR", String(150))
    street_nl: Mapped[Optional[str]] = mapped_column("StreetNL", String(200))
    street_fr: Mapped[Optional[str]] = mapped_column("StreetFR", String(200))
    house_number: Mapped[Optional[str]] = mapped_column("HouseNumber", String(30))
    box: Mapped[Optional[str]] = mapped_column("Box", String(30))
    extra_address_info: Mapped[Optional[str]] = mapped_column("ExtraAddressInfo", String(500))
    date_striking_off: Mapped[Optional[str]] = mapped_column("DateStrikingOff", String(20))


class Activity(Base):
    __tablename__ = "activity"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    entity_number: Mapped[str] = mapped_column("EntityNumber", String(20), index=True)
    activity_group: Mapped[Optional[str]] = mapped_column("ActivityGroup", String(30))
    nace_version: Mapped[Optional[str]] = mapped_column("NaceVersion", String(30))
    nace_code: Mapped[Optional[str]] = mapped_column("NaceCode", String(30))
    classification: Mapped[Optional[str]] = mapped_column("Classification", String(30))


class Contact(Base):
    __tablename__ = "contact"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    entity_number: Mapped[str] = mapped_column("EntityNumber", String(20), index=True)
    entity_contact: Mapped[Optional[str]] = mapped_column("EntityContact", String(100))
    contact_type: Mapped[Optional[str]] = mapped_column("ContactType", String(50))
    value: Mapped[Optional[str]] = mapped_column("Value", String(500))


class Code(Base):
    __tablename__ = "code"
    category: Mapped[str] = mapped_column("Category", String(100), primary_key=True)
    code: Mapped[str] = mapped_column("Code", String(100), primary_key=True)
    language: Mapped[str] = mapped_column("Language", String(10), primary_key=True)
    description: Mapped[Optional[str]] = mapped_column("Description", String(1000))


# Index ajouté uniquement lors de la question 6.
Index("ix_activity_nace_code", Activity.nace_code)

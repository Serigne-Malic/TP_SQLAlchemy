
import csv
from pathlib import Path

from sqlalchemy import (
    create_engine, Column, Integer, String, Float,
    ForeignKey, func
)
from sqlalchemy.orm import declarative_base, sessionmaker



# CONFIGURATION DE LA BASE DE DONNEES

Base = declarative_base()

DOSSIER_DATA = Path(__file__).parent / "data"

engine = create_engine("sqlite:///chinook.db", echo=False)

Session = sessionmaker(bind=engine)



# MODELISATION ORM DES TABLES

class Artist(Base):
    __tablename__ = "artists"

    artist_id = Column(Integer, primary_key=True)
    name = Column(String)


class Album(Base):
    __tablename__ = "albums"

    album_id = Column(Integer, primary_key=True)
    title = Column(String)
    artist_id = Column(Integer, ForeignKey("artists.artist_id"))


class Genre(Base):
    __tablename__ = "genres"

    genre_id = Column(Integer, primary_key=True)
    name = Column(String)


class Track(Base):
    __tablename__ = "tracks"

    track_id = Column(Integer, primary_key=True)
    name = Column(String)
    album_id = Column(Integer, ForeignKey("albums.album_id"))
    genre_id = Column(Integer, ForeignKey("genres.genre_id"))
    composer = Column(String)
    milliseconds = Column(Integer)
    unit_price = Column(Float)


class Playlist(Base):
    __tablename__ = "playlists"

    playlist_id = Column(Integer, primary_key=True)
    name = Column(String)


class PlaylistTrack(Base):
    __tablename__ = "playlist_track"

    playlist_id = Column(
        Integer, ForeignKey("playlists.playlist_id"), primary_key=True
    )
    track_id = Column(
        Integer, ForeignKey("tracks.track_id"), primary_key=True
    )


class InvoiceLine(Base):
    __tablename__ = "invoice_line"

    invoice_line_id = Column(Integer, primary_key=True)
    invoice_id = Column(Integer)
    track_id = Column(Integer, ForeignKey("tracks.track_id"))
    unit_price = Column(Float)
    quantity = Column(Integer)


# IMPORTATION DES FICHIERS CSV


def importer_csv(session, nom_fichier, modele, convertisseurs):

    chemin = DOSSIER_DATA / nom_fichier

    with open(chemin, "r", encoding="utf-8-sig", newline="") as fichier:

        lecteur = csv.DictReader(fichier)

        objets = []

        for ligne in lecteur:

            donnees = {}

            for colonne, valeur in ligne.items():

                if valeur == "":
                    donnees[colonne] = None

                elif colonne in convertisseurs:
                    donnees[colonne] = convertisseurs[colonne](valeur)

                else:
                    donnees[colonne] = valeur

            objets.append(modele(**donnees))

        session.add_all(objets)


def initialiser_base():

    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    session = Session()

    try:

        importer_csv(
            session, "artists.csv", Artist,
            {"artist_id": int}
        )

        importer_csv(
            session, "genres.csv", Genre,
            {"genre_id": int}
        )

        importer_csv(
            session, "playlists.csv", Playlist,
            {"playlist_id": int}
        )

        importer_csv(
            session, "albums.csv", Album,
            {"album_id": int, "artist_id": int}
        )

        importer_csv(
            session, "tracks.csv", Track,
            {
                "track_id": int,
                "album_id": int,
                "genre_id": int,
                "milliseconds": int,
                "unit_price": float
            }
        )

        importer_csv(
            session, "playlist_track.csv", PlaylistTrack,
            {"playlist_id": int, "track_id": int}
        )

        importer_csv(
            session, "invoice_line.csv", InvoiceLine,
            {
                "invoice_line_id": int,
                "invoice_id": int,
                "track_id": int,
                "unit_price": float,
                "quantity": int
            }
        )

        session.commit()

        print("Importation des 7 fichiers CSV réussie !")

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()



# Liste de tous les artistes par ordre alphabétique

def exercice_1(session):

    return (
        session.query(Artist.name)
        .order_by(Artist.name.asc())
        .all()
    )




# Artistes dont le nom commence par A

def exercice_2(session):

    return (
        session.query(Artist.name)
        .filter(Artist.name.startswith("A"))
        .order_by(Artist.name)
        .all()
    )


# Les 10 morceaux les plus longs

def exercice_3(session):

    resultats = (
        session.query(Track.name, Track.milliseconds)
        .order_by(Track.milliseconds.desc())
        .limit(10)
        .all()
    )

    return [
        (nom, round(duree / 60000, 2))
        for nom, duree in resultats
    ]



# Nombre de morceaux par genre


def exercice_4(session):

    return (
        session.query(
            Genre.name,
            func.count(Track.track_id).label("nombre_morceaux")
        )
        .outerjoin(Track, Genre.genre_id == Track.genre_id)
        .group_by(Genre.genre_id, Genre.name)
        .order_by(func.count(Track.track_id).desc())
        .all()
    )



# Durée moyenne d'un morceau en minutes

def exercice_5(session):

    moyenne = session.query(
        func.avg(Track.milliseconds)
    ).scalar()

    return round(moyenne / 60000, 2) if moyenne else 0



# Tous les albums de Queen

def exercice_6(session):

    return (
        session.query(Album.title)
        .join(Artist, Album.artist_id == Artist.artist_id)
        .filter(Artist.name == "Queen")
        .order_by(Album.title)
        .all()
    )



# Les 10 artistes ayant le plus d'albums

def exercice_7(session):

    return (
        session.query(
            Artist.name,
            func.count(Album.album_id).label("nombre_albums")
        )
        .join(Album, Artist.artist_id == Album.artist_id)
        .group_by(Artist.artist_id, Artist.name)
        .order_by(func.count(Album.album_id).desc())
        .limit(10)
        .all()
    )



# Les 5 albums ayant la plus grande durée totale


def exercice_8(session):

    return (
        session.query(
            Album.title,
            func.sum(Track.milliseconds).label("duree_totale")
        )
        .join(Track, Album.album_id == Track.album_id)
        .group_by(Album.album_id, Album.title)
        .order_by(func.sum(Track.milliseconds).desc())
        .limit(5)
        .all()
    )



# Nombre de morceaux d'Iron Maiden

def exercice_9(session):

    return (
        session.query(func.count(Track.track_id))
        .join(Album, Track.album_id == Album.album_id)
        .join(Artist, Album.artist_id == Artist.artist_id)
        .filter(Artist.name == "Iron Maiden")
        .scalar()
    )



# Morceaux de la playlist Brazilian Music


def exercice_10(session):

    return (
        session.query(Track.name)
        .join(
            PlaylistTrack,
            Track.track_id == PlaylistTrack.track_id
        )
        .join(
            Playlist,
            PlaylistTrack.playlist_id == Playlist.playlist_id
        )
        .filter(Playlist.name == "Brazilian Music")
        .order_by(Track.name)
        .all()
    )



# Les 5 genres qui rapportent le plus


def exercice_11(session):

    revenu = InvoiceLine.unit_price * InvoiceLine.quantity

    return (
        session.query(
            Genre.name,
            func.sum(revenu).label("revenu_total")
        )
        .join(Track, Genre.genre_id == Track.genre_id)
        .join(InvoiceLine, Track.track_id == InvoiceLine.track_id)
        .group_by(Genre.genre_id, Genre.name)
        .order_by(func.sum(revenu).desc())
        .limit(5)
        .all()
    )



# Les 5 artistes qui rapportent le plus


def exercice_12(session):

    revenu = InvoiceLine.unit_price * InvoiceLine.quantity

    return (
        session.query(
            Artist.name,
            func.sum(revenu).label("revenu_total")
        )
        .join(Album, Artist.artist_id == Album.artist_id)
        .join(Track, Album.album_id == Track.album_id)
        .join(InvoiceLine, Track.track_id == InvoiceLine.track_id)
        .group_by(Artist.artist_id, Artist.name)
        .order_by(func.sum(revenu).desc())
        .limit(5)
        .all()
    )



# AFFICHAGE DES RESULTATS

def afficher_resultats(session):

    exercices = [
        exercice_1,
        exercice_2,
        exercice_3,
        exercice_4,
        exercice_5,
        exercice_6,
        exercice_7,
        exercice_8,
        exercice_9,
        exercice_10,
        exercice_11,
        exercice_12
    ]

    for numero, fonction in enumerate(exercices, start=1):

        print("\n" + "=" * 60)
        print(f"EXERCICE {numero}")
        print("=" * 60)

        resultat = fonction(session)

        if isinstance(resultat, list):

            for ligne in resultat:
                print(ligne)

        else:
            print(resultat)


#  PROGRAMME PRINCIPAL


if __name__ == "__main__":

    initialiser_base()

    session = Session()

    try:
        afficher_resultats(session)

    finally:
        session.close()

"""Tag-Katalog für die MVP (#33). Beschreibung und Regeln stehen in docs/tags.md.

Der Katalog wird bei init-db in die Tabelle tag geschrieben, damit die App
Anzeigename und "ist Thema" aus der Datenbank lesen kann.
"""

from dataclasses import dataclass

REGEL = "regel"          # ohne Engine, aus der Stellung
STOCKFISH = "stockfish"  # erst nach der Stockfish-Analyse
LICHESS = "lichess"      # aus den Themen eines Lichess-Rätsels


@dataclass(frozen=True)
class Tag:
    name: str
    kategorie: str
    anzeige: str
    ist_thema: bool
    erkennung: tuple


KATALOG = [
    # Spielphase, jede Stellung hat genau einen davon
    Tag("eroeffnung", "phase", "Eröffnung", True, (REGEL,)),
    Tag("mittelspiel", "phase", "Mittelspiel", True, (REGEL,)),
    Tag("endspiel", "phase", "Endspiel", True, (REGEL,)),

    # Endspieltyp, nur bei Phase endspiel
    Tag("bauernendspiel", "endspieltyp", "Bauernendspiel", True, (REGEL,)),
    Tag("turmendspiel", "endspieltyp", "Turmendspiel", True, (REGEL,)),
    Tag("laeuferendspiel", "endspieltyp", "Läuferendspiel", True, (REGEL,)),
    Tag("springerendspiel", "endspieltyp", "Springerendspiel", True, (REGEL,)),
    Tag("damenendspiel", "endspieltyp", "Damenendspiel", True, (REGEL,)),
    Tag("damen_turm_endspiel", "endspieltyp", "Dame-und-Turm-Endspiel", True, (REGEL,)),

    # Material, aus Sicht der Seite am Zug
    Tag("materialvorteil", "material", "Materialvorteil", False, (REGEL,)),
    Tag("materialnachteil", "material", "Materialnachteil", False, (REGEL,)),
    Tag("ungleiche_laeufer", "material", "Ungleichfarbige Läufer", False, (REGEL,)),

    # Bauernstruktur, aus Sicht der Seite am Zug
    Tag("freibauer", "bauernstruktur", "Freibauer", True, (REGEL,)),
    Tag("vorgerueckter_bauer", "bauernstruktur", "Vorgerückter Bauer", True, (REGEL, LICHESS)),
    Tag("isolani", "bauernstruktur", "Isolierter Bauer", False, (REGEL,)),
    Tag("doppelbauer", "bauernstruktur", "Doppelbauer", False, (REGEL,)),

    # Königssicherheit
    Tag("koenig_exponiert", "koenigssicherheit", "Ungeschützter König", True, (REGEL, LICHESS)),
    Tag("entgegengesetzte_rochade", "koenigssicherheit", "Entgegengesetzte Rochaden", False, (REGEL,)),

    # Taktische Motive, beziehen sich auf den Bestzug bzw. die Rätsellösung
    Tag("gabel", "motiv", "Gabel", True, (STOCKFISH, LICHESS)),
    Tag("fesselung", "motiv", "Fesselung", True, (STOCKFISH, LICHESS)),
    Tag("spiess", "motiv", "Spieß", True, (STOCKFISH, LICHESS)),
    Tag("abzugsschach", "motiv", "Abzugsschach", True, (STOCKFISH, LICHESS)),
    Tag("doppelschach", "motiv", "Doppelschach", True, (STOCKFISH, LICHESS)),
    Tag("umwandlung", "motiv", "Umwandlung", True, (STOCKFISH, LICHESS)),
    Tag("haengende_figur", "motiv", "Ungedeckte Figur", True, (STOCKFISH, LICHESS)),
    Tag("abzugsangriff", "motiv", "Abzugsangriff", True, (LICHESS,)),
    Tag("opfer", "motiv", "Opfer", True, (LICHESS,)),
    Tag("ablenkung", "motiv", "Ablenkung", True, (LICHESS,)),
    Tag("hinlenkung", "motiv", "Hinlenkung", True, (LICHESS,)),
    Tag("zwischenzug", "motiv", "Zwischenzug", True, (LICHESS,)),
    Tag("raeumung", "motiv", "Räumung", True, (LICHESS,)),
    Tag("gefangene_figur", "motiv", "Gefangene Figur", True, (LICHESS,)),
    Tag("zugzwang", "motiv", "Zugzwang", True, (LICHESS,)),
    Tag("verteidigung", "motiv", "Verteidigung", True, (LICHESS,)),
    Tag("koenigsangriff", "motiv", "Königsangriff", True, (LICHESS,)),

    # Matt
    Tag("matt_in_1", "matt", "Matt in 1", True, (STOCKFISH, LICHESS)),
    Tag("matt_in_2", "matt", "Matt in 2", True, (STOCKFISH, LICHESS)),
    Tag("matt_in_3", "matt", "Matt in 3", True, (STOCKFISH, LICHESS)),
    Tag("matt_lang", "matt", "Matt in 4 oder mehr", True, (STOCKFISH, LICHESS)),
    Tag("grundreihenmatt", "matt", "Grundreihenmatt", True, (LICHESS,)),
    Tag("ersticktes_matt", "matt", "Ersticktes Matt", True, (LICHESS,)),

    # Charakter der Stellung, entscheidet über die Toleranz in #18
    Tag("ruhig", "charakter", "Ruhige Stellung", True, (STOCKFISH,)),
]

TAGS = {t.name: t for t in KATALOG}

# Lichess-Thema -> unser Tag. Themen, die hier fehlen, werden beim Import ignoriert
# (Länge, Bewertungsklasse, Herkunft, seltene Mattbilder, und Phase/Endspieltyp,
# die wir selbst per Regel bestimmen).
LICHESS_THEMEN = {
    "advancedPawn": "vorgerueckter_bauer",
    "exposedKing": "koenig_exponiert",
    "fork": "gabel",
    "pin": "fesselung",
    "skewer": "spiess",
    "discoveredCheck": "abzugsschach",
    "doubleCheck": "doppelschach",
    "promotion": "umwandlung",
    "underPromotion": "umwandlung",
    "hangingPiece": "haengende_figur",
    "discoveredAttack": "abzugsangriff",
    "sacrifice": "opfer",
    "deflection": "ablenkung",
    "attraction": "hinlenkung",
    "intermezzo": "zwischenzug",
    "clearance": "raeumung",
    "trappedPiece": "gefangene_figur",
    "zugzwang": "zugzwang",
    "defensiveMove": "verteidigung",
    "kingsideAttack": "koenigsangriff",
    "queensideAttack": "koenigsangriff",
    "mateIn1": "matt_in_1",
    "mateIn2": "matt_in_2",
    "mateIn3": "matt_in_3",
    "mateIn4": "matt_lang",
    "mateIn5": "matt_lang",
    "backRankMate": "grundreihenmatt",
    "smotheredMate": "ersticktes_matt",
}


def tags_aus_lichess(themen):
    """Lichess-Themen (z. B. "fork mateIn2 short") -> sortierte Liste unserer Tag-Namen."""
    if isinstance(themen, str):
        themen = themen.split()
    return sorted({LICHESS_THEMEN[t] for t in themen if t in LICHESS_THEMEN})


def katalog_eintragen(conn):
    """Schreibt den Katalog in die Tabelle tag. Vorhandene Tags werden aktualisiert."""
    conn.executemany(
        """INSERT INTO tag (name, kategorie, anzeige, ist_thema) VALUES (?, ?, ?, ?)
           ON CONFLICT (name) DO UPDATE SET kategorie = excluded.kategorie,
                                            anzeige = excluded.anzeige,
                                            ist_thema = excluded.ist_thema""",
        [(t.name, t.kategorie, t.anzeige, int(t.ist_thema)) for t in KATALOG],
    )

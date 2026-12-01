import re
from pathlib import Path

from pipeline import tags
from pipeline.tags import KATALOG, LICHESS, LICHESS_THEMEN, TAGS, tags_aus_lichess

DOKU = Path(__file__).resolve().parents[2] / "docs" / "tags.md"
KATEGORIEN = {"phase", "endspieltyp", "material", "bauernstruktur", "koenigssicherheit", "motiv", "matt", "charakter"}


def test_namen_eindeutig():
    assert len(TAGS) == len(KATALOG)


def test_namen_und_kategorien_gueltig():
    for t in KATALOG:
        assert re.fullmatch(r"[a-z0-9_]+", t.name), t.name
        assert t.kategorie in KATEGORIEN, t.name
        assert t.anzeige
        assert t.erkennung and set(t.erkennung) <= {tags.REGEL, tags.STOCKFISH, tags.LICHESS}, t.name


def test_lichess_zuordnung_passt_zum_katalog():
    ziele = set(LICHESS_THEMEN.values())
    assert ziele <= set(TAGS)
    mit_lichess = {t.name for t in KATALOG if LICHESS in t.erkennung}
    assert ziele == mit_lichess


def test_tags_aus_lichess():
    assert tags_aus_lichess("fork mateIn2 short crushing middlegame") == ["gabel", "matt_in_2"]
    assert tags_aus_lichess(["promotion", "underPromotion"]) == ["umwandlung"]
    assert tags_aus_lichess("mateIn5 backRankMate") == ["grundreihenmatt", "matt_lang"]
    assert tags_aus_lichess("") == []


def test_katalog_steht_in_der_datenbank(conn):
    rows = conn.execute("SELECT name, kategorie, anzeige, ist_thema FROM tag").fetchall()
    assert sorted(rows) == sorted((t.name, t.kategorie, t.anzeige, int(t.ist_thema)) for t in KATALOG)


def test_katalog_zweimal_eintragen(conn):
    tags.katalog_eintragen(conn)
    assert conn.execute("SELECT COUNT(*) FROM tag").fetchone()[0] == len(KATALOG)


def test_doku_und_code_gleich():
    text = DOKU.read_text(encoding="utf-8")
    in_doku = set(re.findall(r"^\| `([a-z0-9_]+)` \|", text, flags=re.MULTILINE))
    assert in_doku == set(TAGS)

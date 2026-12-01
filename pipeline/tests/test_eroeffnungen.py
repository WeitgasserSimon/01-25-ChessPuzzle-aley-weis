import chess
import pytest

from pipeline import eroeffnungen
from pipeline.eroeffnungen import Buch, Eroeffnung, eroeffnung_id, lesen, zuege_aus_pgn


@pytest.fixture(scope="module")
def buch():
    return Buch.standard()


def stellung(pgn):
    board = chess.Board()
    for zug in zuege_aus_pgn(pgn):
        board.push(zug)
    return board


def test_alle_eco_codes_a00_bis_e99():
    codes = {e.eroeffnung.eco for e in lesen()}
    erwartet = {f"{b}{n:02d}" for b in "ABCDE" for n in range(100)}
    assert codes == erwartet


@pytest.mark.parametrize(
    "pgn, eco, name",
    [
        ("1. e4 c5", "B20", "Sicilian Defense"),
        ("1. e4 c5 2. Nf3 d6 3. d4 cxd4 4. Nxd4 Nf6 5. Nc3 a6", "B90", "Sicilian Defense: Najdorf Variation"),
        ("1. e4 e5 2. Nf3 Nc6 3. Bc4", "C50", "Italian Game"),
        ("1. d4 d5 2. c4 e6", "D30", "Queen's Gambit Declined"),
        ("1. c4 e5 2. g3 Nf6 3. Bg2", "A20", "English Opening: King's English Variation"),
    ],
)
def test_bekannte_zugfolgen(buch, pgn, eco, name):
    assert buch.erkennen(stellung(pgn)) == Eroeffnung(eco, name)


def test_zugumstellung(buch):
    assert buch.erkennen(stellung("1. Nf3 d5 2. d4")) == buch.erkennen(stellung("1. d4 d5 2. Nf3"))


def test_nach_der_theorie_gilt_die_letzte_benannte_stellung(buch):
    board = stellung("1. e4 e5 2. Nf3 Nc6 3. Bc4")
    for san in ["Nf6", "Kf1", "Rg8", "Ke1"]:
        board.push_san(san)
    assert buch.nachschlagen(board) is None
    assert buch.erkennen(board).name.startswith("Italian Game")


def test_grundstellung_hat_keinen_namen(buch):
    assert buch.erkennen(chess.Board()) is None


def test_fuer_partie(buch):
    zuege = zuege_aus_pgn("1. e4 c5 2. Nf3 d6 3. a3")
    liste = buch.fuer_partie(zuege)
    assert len(liste) == len(zuege) + 1
    assert liste[0] is None
    assert liste[2].name == "Sicilian Defense"
    assert liste[-1] == liste[-2]


def test_tabelle_eroeffnung_befuellt(conn):
    anzahl = conn.execute("SELECT COUNT(*) FROM eroeffnung").fetchone()[0]
    paare = {(e.eroeffnung.eco, e.eroeffnung.name) for e in lesen()}
    assert anzahl == len(paare)
    assert eroeffnung_id(conn, Eroeffnung("B90", "Sicilian Defense: Najdorf Variation")) is not None
    assert eroeffnung_id(conn, None) is None


def test_repertoire_nutzt_dieselbe_liste(conn, buch):
    nutzer = conn.execute("INSERT INTO nutzer (name) VALUES ('Simon')").lastrowid
    e = buch.erkennen(stellung("1. e4 e5 2. Nf3 Nc6 3. Bc4"))
    conn.execute(
        "INSERT INTO repertoire_eintrag (nutzer_id, eroeffnung_id, farbe) VALUES (?, ?, 'weiss')",
        (nutzer, eroeffnung_id(conn, e)),
    )
    assert conn.execute(
        "SELECT e.name FROM repertoire_eintrag r JOIN eroeffnung e ON e.id = r.eroeffnung_id"
    ).fetchone()[0] == "Italian Game"


def test_fehlende_datei(tmp_path):
    with pytest.raises(FileNotFoundError):
        lesen(tmp_path)


def test_kaputte_zeile(tmp_path):
    for datei in eroeffnungen.DATEIEN:
        (tmp_path / datei).write_text("eco\tname\tpgn\nA00\tTest\t1. a3\n", encoding="utf-8")
    (tmp_path / "c.tsv").write_text("eco\tname\tpgn\nC00\t\t1. e4 e6\n", encoding="utf-8")
    with pytest.raises(ValueError, match="c.tsv Zeile 2"):
        lesen(tmp_path)

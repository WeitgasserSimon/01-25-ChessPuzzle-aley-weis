import chess
import pytest

from pipeline.bewertung import (
    hat_motiv,
    ist_ruhig,
    qualitaet,
    schwierigkeit_aus_analyse,
    schwierigkeit_aus_rating,
)

START = chess.Board()
# nach 1.e4 d5, Weiß kann schlagen
SKANDINAVISCH = chess.Board("rnbqkbnr/ppp1pppp/8/3p4/4P3/8/PPPP1PPP/RNBQKBNR w KQkq d6 0 2")
# Weiß hat nur Kxg2
EIN_ZUG = chess.Board("k7/8/8/8/8/8/6q1/7K w - - 0 1")
UMWANDLUNG = chess.Board("8/4P3/8/8/8/8/k7/4K3 w - - 0 1")


# ruhig

def test_ruhig_normaler_fall():
    assert ist_ruhig(START, ["e2e4", "e7e5", "g1f3", "b8c6"], 0.2, None)


def test_nicht_ruhig_bei_schlagzug_in_hauptvariante():
    assert not ist_ruhig(SKANDINAVISCH, ["e4d5", "d8d5", "b1c3", "d5a5"], 0.2, None)
    assert not ist_ruhig(START, ["e2e4", "d7d5", "e4d5", "d8d5"], 0.2, None)


def test_schlagzug_erst_nach_4_halbzuegen_zaehlt_nicht():
    assert ist_ruhig(START, ["e2e4", "d7d5", "b1c3", "g8f6", "e4d5"], 0.2, None)


def test_nicht_ruhig_bei_schach():
    # 1.e4 f6 2.Dh5+ ist Schach im 3. Halbzug
    assert not ist_ruhig(START, ["e2e4", "f7f6", "d1h5", "g7g6"], 0.2, None)
    # Dxf7+ kommt erst im 5. Halbzug und zählt nicht mehr
    assert ist_ruhig(START, ["e2e4", "e7e5", "d1h5", "b8c6", "h5f7"], 0.2, None)


def test_nicht_ruhig_bei_umwandlung():
    assert not ist_ruhig(UMWANDLUNG, ["e7e8q"], 0.2, None)


@pytest.mark.parametrize("luecke", [1.0, 2.5, None])
def test_nicht_ruhig_bei_klarem_bestzug(luecke):
    assert not ist_ruhig(START, ["e2e4", "e7e5", "g1f3", "b8c6"], luecke, None)


def test_nicht_ruhig_bei_matt_raetsel_oder_einem_zug():
    pv = ["e2e4", "e7e5", "g1f3", "b8c6"]
    assert not ist_ruhig(START, pv, 0.2, 3)
    assert not ist_ruhig(START, pv, 0.2, None, ist_raetsel=True)
    assert EIN_ZUG.legal_moves.count() == 1
    assert not ist_ruhig(EIN_ZUG, ["h1g2"], 0.2, None)


# Schwierigkeit

@pytest.mark.parametrize(
    "rating, stufe",
    [(400, 1), (999, 1), (1000, 2), (1399, 2), (1400, 3), (1799, 3), (1800, 4), (2199, 4), (2200, 5), (3100, 5)],
)
def test_schwierigkeit_aus_rating(rating, stufe):
    assert schwierigkeit_aus_rating(rating) == stufe


@pytest.mark.parametrize(
    "tiefe, luecke, mate, stufe",
    [
        (1, None, 2, 2),      # Matt in 2
        (1, None, 8, 5),      # langes Matt, begrenzt auf 5
        (3, 2.0, None, 1),    # sofort gefunden, klar
        (6, 0.8, None, 2),
        (10, 0.3, None, 4),   # spät gefunden und knapp
        (20, 0.1, None, 5),
        (5, None, None, 1),   # nur ein legaler Zug
        (10, 0.3, -3, 4),     # wird selbst matt gesetzt: normale Formel
    ],
)
def test_schwierigkeit_aus_analyse(tiefe, luecke, mate, stufe):
    assert schwierigkeit_aus_analyse(tiefe, luecke, mate) == stufe


# Qualität

def test_hat_motiv():
    assert hat_motiv(["endspiel", "gabel"])
    assert hat_motiv(["matt_in_1"])
    assert not hat_motiv(["endspiel", "freibauer", "ruhig"])
    assert not hat_motiv(["gibt_es_nicht"])


def test_qualitaet_ein_zug():
    assert qualitaet(1, 5.0, 1, False, True, ist_raetsel=True, beliebtheit=100, anzahl_gespielt=999) == 1


@pytest.mark.parametrize(
    "kwargs, erwartet",
    [
        (dict(beliebtheit=95, anzahl_gespielt=500, motiv=True), 5),     # 3 +1 +1 +1, begrenzt
        (dict(beliebtheit=60, anzahl_gespielt=500, motiv=False), 3),    # 3 +1 -1
        (dict(beliebtheit=95, anzahl_gespielt=50, motiv=False), 4),     # zu wenig Spiele, Beliebtheit zählt nicht
        (dict(beliebtheit=80, anzahl_gespielt=500, motiv=True), 5),
    ],
)
def test_qualitaet_raetsel(kwargs, erwartet):
    motiv = kwargs.pop("motiv")
    assert qualitaet(20, None, None, False, motiv, ist_raetsel=True, **kwargs) == erwartet


@pytest.mark.parametrize(
    "luecke, mate, ruhig, motiv, erwartet",
    [
        (2.0, None, False, True, 5),   # eindeutig mit Motiv
        (None, 2, False, True, 5),     # Matt
        (None, 2, False, False, 4),
        (0.8, None, False, False, 3),
        (0.2, None, True, False, 3),   # ruhig, kein Abzug
        (0.2, None, False, False, 2),  # unklar und nicht ruhig
        (0.2, None, False, True, 3),
    ],
)
def test_qualitaet_ohne_lichess(luecke, mate, ruhig, motiv, erwartet):
    assert qualitaet(20, luecke, mate, ruhig, motiv) == erwartet

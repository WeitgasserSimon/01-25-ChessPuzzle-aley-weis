"""Regeln aus #33: Tag "ruhig", Schwierigkeit und Qualität (je 1–5).

Die App rechnet dasselbe in C#, wenn sie eine Stellung selbst analysiert (#19).
Wer hier etwas ändert, ändert docs/tags.md und die C#-Seite mit.

Bewertungen sind in Bauern aus Sicht der Seite am Zug. luecke ist der Abstand
zwischen bestem und zweitbestem Zug (Stockfish mit MultiPV 2), ein Matt zählt
dabei als 100 Bauern. mate ist "Matt in n" für den Bestzug (positiv = Seite am
Zug setzt matt), sonst None.
"""

import chess

from pipeline.tags import TAGS

# Startwerte, können beim Testen angepasst werden
RUHIG_MAX_LUECKE = 1.0      # ab dieser Lücke gibt es einen klar besten Zug
RUHIG_HALBZUEGE = 4         # so viele Halbzüge der Hauptvariante müssen ruhig sein
LUECKE_KLAR = 1.5           # Bestzug eindeutig
LUECKE_UNKLAR = 0.5         # mehrere Züge fast gleich gut
RATING_STUFEN = (1000, 1400, 1800, 2200)   # wie das Niveau in #42
TIEFEN_STUFEN = (4, 8, 12)
BELIEBT = 90
UNBELIEBT = 75
MIN_GESPIELT = 100


def _begrenzen(wert):
    return max(1, min(5, wert))


def ist_ruhig(board, hauptvariante, luecke, mate, ist_raetsel=False):
    """True, wenn die Stellung ruhig ist (Toleranz 0,3 in #18 gilt nur dann).

    Ruhig heißt: kein Rätsel, mindestens zwei legale Züge, kein Matt, kein
    klar einziger Zug (Lücke unter 1,0) und in den ersten 4 Halbzügen der
    Hauptvariante kein Schlagzug, kein Schach und keine Umwandlung.
    """
    if ist_raetsel or mate is not None or luecke is None:
        return False
    if board.legal_moves.count() < 2 or luecke >= RUHIG_MAX_LUECKE:
        return False

    b = board.copy(stack=False)
    for zug in hauptvariante[:RUHIG_HALBZUEGE]:
        if isinstance(zug, str):
            zug = chess.Move.from_uci(zug)
        if b.is_capture(zug) or b.gives_check(zug) or zug.promotion:
            return False
        b.push(zug)
    return True


def schwierigkeit_aus_rating(rating):
    """Lichess-Rätselrating -> 1–5, gleiche Bereiche wie die Niveau-Stufen in #42."""
    return 1 + sum(rating >= grenze for grenze in RATING_STUFEN)


def schwierigkeit_aus_analyse(gefunden_ab_tiefe, luecke, mate):
    """Schwierigkeit 1–5 für Stellungen ohne Rätselrating.

    gefunden_ab_tiefe: ab dieser Suchtiefe war der Bestzug bis zum Ende durchgehend
    Stockfishs erste Wahl. Später gefunden und kleine Lücke = schwerer.
    """
    if mate is not None and mate > 0:
        return _begrenzen(mate)
    if luecke is None:
        return 1
    punkte = 1 + sum(gefunden_ab_tiefe > t for t in TIEFEN_STUFEN)
    if luecke < LUECKE_UNKLAR:
        punkte += 1
    return _begrenzen(punkte)


def hat_motiv(tag_namen):
    return any(TAGS[n].kategorie in ("motiv", "matt") for n in tag_namen if n in TAGS)


def qualitaet(legale_zuege, luecke, mate, ruhig, motiv, ist_raetsel=False,
              beliebtheit=None, anzahl_gespielt=None):
    """Qualität 1–5: wie gut sich die Stellung als Trainingskarte eignet.

    Start bei 3, dann
      +1 Bestzug eindeutig (Rätsel, Matt oder Lücke ab 1,5)
      -1 mehrere fast gleich gute Züge (Lücke unter 0,5), außer die Stellung ist ruhig
      +1 klares Motiv (Tag der Kategorie motiv oder matt)
      +1 / -1 Lichess-Beliebtheit ab 90 / unter 75, nur bei mindestens 100 Spielen
    Mit nur einem legalen Zug ist die Qualität immer 1.
    """
    if legale_zuege < 2:
        return 1

    punkte = 3
    if ist_raetsel or (mate is not None and mate > 0) or (luecke is not None and luecke >= LUECKE_KLAR):
        punkte += 1
    elif not ruhig and luecke is not None and luecke < LUECKE_UNKLAR:
        punkte -= 1

    if motiv:
        punkte += 1

    if ist_raetsel and beliebtheit is not None and (anzahl_gespielt or 0) >= MIN_GESPIELT:
        if beliebtheit >= BELIEBT:
            punkte += 1
        elif beliebtheit < UNBELIEBT:
            punkte -= 1

    return _begrenzen(punkte)

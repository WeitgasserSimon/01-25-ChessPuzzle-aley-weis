"""Eröffnungen aus dem Lichess-Datensatz (#50), Quelle siehe data/eco/README.md.

Erkannt wird über die Stellung (EPD), nicht über die Zugfolge. So werden auch
Zugumstellungen erkannt. Für eine Stellung aus einer Partie gilt die letzte
benannte Stellung davor, so wie Lichess es empfiehlt.
"""

import csv
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import chess

ECO_ORDNER = Path(__file__).resolve().parent.parent / "data" / "eco"
DATEIEN = ("a.tsv", "b.tsv", "c.tsv", "d.tsv", "e.tsv")


@dataclass(frozen=True)
class Eroeffnung:
    eco: str
    name: str


@dataclass(frozen=True)
class Eintrag:
    eroeffnung: Eroeffnung
    pgn: str


def lesen(ordner=ECO_ORDNER):
    """Liest alle Zeilen aus a.tsv bis e.tsv."""
    eintraege = []
    for datei in DATEIEN:
        pfad = Path(ordner) / datei
        if not pfad.exists():
            raise FileNotFoundError(f"ECO-Datei fehlt: {pfad}")
        with open(pfad, encoding="utf-8", newline="") as f:
            for nr, zeile in enumerate(csv.DictReader(f, delimiter="\t"), start=2):
                eco, name, pgn = zeile.get("eco"), zeile.get("name"), zeile.get("pgn")
                if not eco or not name or not pgn or len(eco) != 3:
                    raise ValueError(f"{pfad.name} Zeile {nr} ist kaputt")
                eintraege.append(Eintrag(Eroeffnung(eco, name), pgn))
    return eintraege


def zuege_aus_pgn(pgn):
    """"1. e4 c5 2. Nf3" -> Liste von chess.Move ab der Grundstellung."""
    board = chess.Board()
    zuege = []
    for token in pgn.split():
        if token.endswith("."):
            continue
        zuege.append(board.push_san(token))
    return zuege


class Buch:
    def __init__(self, eintraege):
        self.nach_epd = {}
        for e in eintraege:
            board = chess.Board()
            for zug in zuege_aus_pgn(e.pgn):
                board.push(zug)
            self.nach_epd[board.epd()] = e.eroeffnung

    @classmethod
    @lru_cache(maxsize=1)
    def standard(cls):
        return cls(lesen())

    def nachschlagen(self, board):
        """Nur wenn genau diese Stellung einen Namen hat."""
        return self.nach_epd.get(board.epd())

    def erkennen(self, board):
        """Geht die Züge der Partie rückwärts, bis eine benannte Stellung kommt."""
        b = board.copy()
        while True:
            treffer = self.nachschlagen(b)
            if treffer or not b.move_stack:
                return treffer
            b.pop()

    def fuer_partie(self, zuege, start=None):
        """Eröffnung für jede Stellung einer Partie: Liste mit len(zuege) + 1 Einträgen,
        Index = ply (0 = Startstellung)."""
        board = start.copy() if start else chess.Board()
        aktuell = self.nachschlagen(board)
        ergebnis = [aktuell]
        for zug in zuege:
            board.push(zug)
            aktuell = self.nachschlagen(board) or aktuell
            ergebnis.append(aktuell)
        return ergebnis


def eintragen(conn, eintraege=None):
    """Schreibt alle Eröffnungen in die Tabelle eroeffnung (für Erkennung und Repertoire-Auswahl)."""
    eintraege = eintraege if eintraege is not None else lesen()
    paare = sorted({(e.eroeffnung.eco, e.eroeffnung.name) for e in eintraege})
    conn.executemany("INSERT OR IGNORE INTO eroeffnung (eco, name) VALUES (?, ?)", paare)


def eroeffnung_id(conn, eroeffnung):
    if eroeffnung is None:
        return None
    row = conn.execute(
        "SELECT id FROM eroeffnung WHERE eco = ? AND name = ?", (eroeffnung.eco, eroeffnung.name)
    ).fetchone()
    return row[0] if row else None

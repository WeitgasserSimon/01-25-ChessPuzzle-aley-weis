# Eröffnungsdaten

`a.tsv` bis `e.tsv` sind der Eröffnungsdatensatz von Lichess: https://github.com/lichess-org/chess-openings

- Lizenz: gemeinfrei bzw. CC0 1.0 (siehe README im Lichess-Repo)
- Stand: heruntergeladen am 01.12.2026 vom Branch `master`
- Inhalt: 3865 Zeilen mit ECO-Code, englischem Namen und Zugfolge als PGN, alle ECO-Codes A00–E99, 3332 verschiedene Eröffnungen

Die Dateien werden nicht verändert. `init-db` schreibt alle Eröffnungen in die Tabelle `eroeffnung`, und `pipeline/eroeffnungen.py` erkennt damit die Eröffnung einer Stellung.

Erkannt wird über die Stellung, nicht über die Zugfolge, deshalb klappen auch Zugumstellungen. Bei einer Stellung aus einer Partie gilt die letzte benannte Stellung davor. So macht es auch Lichess.

Aktualisieren: die fünf Dateien aus dem Lichess-Repo neu herunterladen, hier ersetzen und das Datum oben ändern. Danach `python -m pytest pipeline/tests` laufen lassen.

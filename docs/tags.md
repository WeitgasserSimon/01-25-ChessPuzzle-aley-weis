# Tag-Katalog und Erkennungsregeln

Ergebnis von #33. Der Katalog steht im Code in `pipeline/tags.py` und wird bei `init-db` in die Tabelle `tag` geschrieben. Die Formeln für „ruhig“, Schwierigkeit und Qualität stehen in `pipeline/bewertung.py`. Wenn die App selbst analysiert (#19), muss sie in C# genau dasselbe rechnen.

## Wofür die Tags gebraucht werden

- Trefferquote je Thema, Profil und „Gezielt üben“ (#25, #26, #27), dafür zählen nur Tags mit `ist_thema = 1`
- Schwäche-Anteil der Empfehlung (#14)
- Hinweis Stufe 1 „Suche eine Gabel“ (#7)
- Anzeige auf der Trainingskarte (#15)
- Toleranz 0,3 nur bei ruhigen Stellungen (#18)

## Wann ein Tag entsteht

| Erkennung | wann | `position_tag.quelle` |
|---|---|---|
| Regel | beim Import, für jede Stellung, ohne Engine | `regel` |
| Stockfish | bei der Analyse (Pipeline vorab oder App bei Bedarf), bezieht sich auf den Bestzug | `stockfish` |
| Lichess | beim Rätsel-Import aus den Lichess-Themen (#44) | `lichess` |

Manche Tags kommen aus mehreren Quellen (z. B. Gabel aus Stockfish und Lichess). Gespeichert wird er dann nur einmal, mit der Quelle, die ihn zuerst gesetzt hat.

Eine Stellung, die noch nicht analysiert ist, hat nur die Regel-Tags (und bei Rätseln die Lichess-Tags). Sie kann trotzdem von der Empfehlung gewählt werden (#2), bekommt aber keine Toleranz, weil „ruhig“ fehlt.

Was keine Tags sind, weil es sich schon aus anderen Tabellen ergibt:
- die Eröffnung, die steht in `position.eroeffnung_id` (#50)
- die Herkunft, also ob eine Stellung aus einem Rätsel oder einer Partie kommt (`raetsel`, `partie_position`)
- „forciert“ als Gegenteil von „ruhig“
- ein allgemeiner Tag „Matt“, das ergibt sich aus `matt_in_*`

## Begriffe

- **Figuren**: Springer, Läufer, Türme und Damen beider Seiten, ohne Könige und Bauern
- **Wert**: Bauer 1, Springer 3, Läufer 3, Turm 5, Dame 9
- **eigene / gegnerische**: aus Sicht der Seite am Zug
- **Lücke**: Abstand in Bauern zwischen dem besten und dem zweitbesten Zug (Stockfish mit MultiPV 2). Ein Matt zählt dabei als 100 Bauern.

## Katalog (MVP)

### Phase (Regel, jede Stellung hat genau einen)

| Tag | Anzeige | Thema | Regel |
|---|---|---|---|
| `endspiel` | Endspiel | ja | höchstens 6 Figuren auf dem Brett |
| `eroeffnung` | Eröffnung | ja | kein Endspiel, Zugnummer laut FEN höchstens 12 und mindestens 11 Figuren |
| `mittelspiel` | Mittelspiel | ja | alles andere |

Die Grenze von 6 Figuren für das Endspiel kommt von Lichess (gleiche Regel wie dort bei der Einteilung der Partie).

### Endspieltyp (Regel, nur bei `endspiel`)

Entscheidend ist, welche Figurenarten noch auf dem Brett sind (beide Seiten zusammen). Passt keine Zeile, gibt es keinen Endspieltyp-Tag.

| Tag | Anzeige | Thema | Regel |
|---|---|---|---|
| `bauernendspiel` | Bauernendspiel | ja | keine Figuren |
| `turmendspiel` | Turmendspiel | ja | nur Türme |
| `laeuferendspiel` | Läuferendspiel | ja | nur Läufer |
| `springerendspiel` | Springerendspiel | ja | nur Springer |
| `damenendspiel` | Damenendspiel | ja | nur Damen |
| `damen_turm_endspiel` | Dame-und-Turm-Endspiel | ja | Damen und Türme, sonst nichts |

### Material (Regel)

| Tag | Anzeige | Thema | Regel |
|---|---|---|---|
| `materialvorteil` | Materialvorteil | nein | eigener Wert minus gegnerischer Wert mindestens +2 |
| `materialnachteil` | Materialnachteil | nein | eigener Wert minus gegnerischer Wert höchstens −2 |
| `ungleiche_laeufer` | Ungleichfarbige Läufer | nein | jede Seite hat genau einen Läufer, und die beiden stehen auf verschiedenfarbigen Feldern |

### Bauernstruktur (Regel, eigene Bauern)

| Tag | Anzeige | Thema | Regel |
|---|---|---|---|
| `freibauer` | Freibauer | ja | ein eigener Bauer, vor dem auf seiner Linie und den beiden Nachbarlinien kein gegnerischer Bauer steht |
| `vorgerueckter_bauer` | Vorgerückter Bauer | ja | ein eigener Bauer auf der 6. oder 7. Reihe (aus eigener Sicht). Kommt auch aus Lichess (`advancedPawn`) |
| `isolani` | Isolierter Bauer | nein | ein eigener Bauer ohne eigene Bauern auf den Nachbarlinien |
| `doppelbauer` | Doppelbauer | nein | zwei oder mehr eigene Bauern auf einer Linie |

### Königssicherheit (Regel)

| Tag | Anzeige | Thema | Regel |
|---|---|---|---|
| `koenig_exponiert` | Ungeschützter König | ja | kein Endspiel, und auf den drei Feldern direkt vor dem gegnerischen König und den drei Feldern eine Reihe weiter steht höchstens ein Bauer des Gegners. Kommt auch aus Lichess (`exposedKing`) |
| `entgegengesetzte_rochade` | Entgegengesetzte Rochaden | nein | kein Endspiel, ein König steht auf Linie a–c, der andere auf Linie g–h, beide auf ihrer Grundreihe oder der Reihe davor |

Ob wirklich rochiert wurde, sieht man an einer FEN nicht. Die Regel schaut deshalb nur, wo die Könige stehen. So funktioniert sie auch für Rätsel, bei denen es keine Partie davor gibt.

### Motive (Stockfish und/oder Lichess)

Die Stockfish-Regeln schauen auf die Stellung nach dem Bestzug. „Die gezogene Figur“ ist die Figur, die den Bestzug macht.

| Tag | Anzeige | Thema | Stockfish-Regel | Lichess |
|---|---|---|---|---|
| `gabel` | Gabel | ja | die gezogene Figur (kein König) greift mindestens zwei gegnerische Figuren an, die jeweils der König sind, mehr wert sind als sie selbst oder ungedeckt sind | `fork` |
| `fesselung` | Fesselung | ja | die gezogene Figur (Läufer, Turm oder Dame) fesselt eine gegnerische Figur an den König | `pin` |
| `spiess` | Spieß | ja | die gezogene Figur (Läufer, Turm oder Dame) greift König, Dame oder Turm an, und dahinter steht auf derselben Linie eine weniger wertvolle gegnerische Figur | `skewer` |
| `abzugsschach` | Abzugsschach | ja | nach dem Bestzug gibt eine andere als die gezogene Figur Schach | `discoveredCheck` |
| `doppelschach` | Doppelschach | ja | nach dem Bestzug geben zwei Figuren Schach | `doubleCheck` |
| `umwandlung` | Umwandlung | ja | der Bestzug ist eine Umwandlung | `promotion`, `underPromotion` |
| `haengende_figur` | Ungedeckte Figur | ja | der Bestzug schlägt eine Figur (keinen Bauern), die vorher von keiner gegnerischen Figur gedeckt war | `hangingPiece` |
| `abzugsangriff` | Abzugsangriff | ja | – | `discoveredAttack` |
| `opfer` | Opfer | ja | – | `sacrifice` |
| `ablenkung` | Ablenkung | ja | – | `deflection` |
| `hinlenkung` | Hinlenkung | ja | – | `attraction` |
| `zwischenzug` | Zwischenzug | ja | – | `intermezzo` |
| `raeumung` | Räumung | ja | – | `clearance` |
| `gefangene_figur` | Gefangene Figur | ja | – | `trappedPiece` |
| `zugzwang` | Zugzwang | ja | – | `zugzwang` |
| `verteidigung` | Verteidigung | ja | – | `defensiveMove` |
| `koenigsangriff` | Königsangriff | ja | – | `kingsideAttack`, `queensideAttack` |

Die Motive mit „–“ erkennen wir in der MVP nur bei Lichess-Rätseln. Selbst sicher zu erkennen ist für sie zu aufwendig.

### Matt (Stockfish und/oder Lichess)

| Tag | Anzeige | Thema | Stockfish-Regel | Lichess |
|---|---|---|---|---|
| `matt_in_1` | Matt in 1 | ja | Bewertung des Bestzugs ist Matt in 1 für die Seite am Zug | `mateIn1` |
| `matt_in_2` | Matt in 2 | ja | Matt in 2 | `mateIn2` |
| `matt_in_3` | Matt in 3 | ja | Matt in 3 | `mateIn3` |
| `matt_lang` | Matt in 4 oder mehr | ja | Matt in 4 oder mehr | `mateIn4`, `mateIn5` |
| `grundreihenmatt` | Grundreihenmatt | ja | – | `backRankMate` |
| `ersticktes_matt` | Ersticktes Matt | ja | – | `smotheredMate` |

### Charakter (Stockfish)

| Tag | Anzeige | Thema | Regel |
|---|---|---|---|
| `ruhig` | Ruhige Stellung | ja | siehe unten |

## Regel für „ruhig“

Im Issue #18 heißt der Tag „quiet“. Bei uns heißt er `ruhig`. Eine analysierte Stellung bekommt ihn genau dann, wenn alles davon gilt:

1. Sie ist kein Lichess-Rätsel. Rätsel haben eine feste Lösung (#58) und bekommen nie eine Toleranz.
2. Es gibt mindestens zwei legale Züge.
3. Die Bewertung des Bestzugs ist kein Matt.
4. Die Lücke ist kleiner als 1,0 Bauern, es gibt also keinen klar einzigen Zug.
5. In den ersten 4 Halbzügen der Hauptvariante gibt es keinen Schlagzug, kein Schach und keine Umwandlung.

Punkt 5 trennt ruhige Stellungen von taktischen Stellungen mit kleiner Lücke, etwa wenn zwei Schlagzüge gleich gut sind.

Ohne Analyse weiß man es nicht. Dann gibt es den Tag nicht, und die App bewertet streng ohne Toleranz.

## Schwierigkeit (1–5)

Die Stufen passen zu den Niveau-Stufen aus #42, damit die Empfehlung (#14) sie direkt vergleichen kann.

**Lichess-Rätsel:** aus dem Rätselrating mit denselben Grenzen wie beim Niveau.

| Rating | unter 1000 | 1000–1399 | 1400–1799 | 1800–2199 | ab 2200 |
|---|---|---|---|---|---|
| Schwierigkeit | 1 | 2 | 3 | 4 | 5 |

Bei der aktuellen Lichess-Datei (6,1 Mio. Rätsel) verteilt sich das auf ungefähr 23 / 27 / 22 / 17 / 11 %. Bei einem Rätsel wird die Schwierigkeit auch nach einer Stockfish-Analyse nicht überschrieben, weil das Rating auf echten Lösungsversuchen beruht.

**Andere Stellungen**, nach der Analyse:
- Matt in n für die Seite am Zug: Schwierigkeit = n, höchstens 5.
- Nur ein legaler Zug: 1.
- Sonst: Start bei 1, dazu je +1 wenn Stockfish den Bestzug erst ab Tiefe 5, 9 bzw. 13 durchgehend als besten Zug hatte, und +1 wenn die Lücke kleiner als 0,5 ist. Das Ergebnis wird auf 1–5 begrenzt.

Die Grenzen sind Startwerte. Sobald die Demo-Datenbank (#36) steht, können wir sie an Lichess-Rätseln prüfen. Dort haben wir für dieselbe Stellung beides, das Rating und unsere Formel.

## Qualität (1–5)

Die Qualität sagt, wie gut sich eine Stellung als Trainingskarte eignet (10 % in der Empfehlung, #14). Man startet bei 3:

| | Punkte |
|---|---|
| Bestzug eindeutig: Lichess-Rätsel, Matt für die Seite am Zug oder Lücke ab 1,5 | +1 |
| sonst: Lücke unter 0,5 und die Stellung ist nicht ruhig | −1 |
| klares Motiv: mindestens ein Tag der Kategorie `motiv` oder `matt` | +1 |
| Lichess-Beliebtheit ab 90 (nur bei mindestens 100 Spielen) | +1 |
| Lichess-Beliebtheit unter 75 (nur bei mindestens 100 Spielen) | −1 |

Das Ergebnis wird auf 1–5 begrenzt. Mit nur einem legalen Zug ist die Qualität immer 1.

Ohne Lichess-Daten fällt die Beliebtheit einfach weg. Eine Stellung aus einer Partie kann trotzdem 5 erreichen (eindeutig + Motiv). Bei ruhigen Stellungen ist eine kleine Lücke normal, deshalb gibt es für sie keinen Abzug. Sie landen ohne Motiv bei 3.

Lichess-Rätsel bekommen Qualität und Schwierigkeit schon beim Import, denn eindeutig sind sie immer. Andere Stellungen bekommen sie erst bei der Analyse, vorher sind beide Spalten leer.

Zur Beliebtheit: Der Median bei Lichess liegt bei 90, etwa die Hälfte der Rätsel bekommt also +1 und gut 10 % bekommen −1. Unter 100 Spielen ist der Wert zu ungenau.

## Nicht in der MVP

- eigene Erkennung (ohne Lichess) für Abzugsangriff, Opfer, Ablenkung, Hinlenkung, Zwischenzug, Räumung, gefangene Figur, Zugzwang
- seltene Lichess-Mattbilder (`operaMate`, `arabianMate`, `anastasiaMate`, `hookMate` usw., je unter 1 % der Rätsel) und `xRayAttack`, `interference`, `capturingDefender`, `attackingF2F7`, `enPassant`, `castling`
- weitere Bauernstruktur (rückständiger Bauer, Bauernmehrheit) und gemischte Endspiele
- Lichess-Themen ohne Motiv werden ignoriert: Länge (`short`, `long`, `oneMove` …), Bewertungsklasse (`crushing`, `advantage`, `equality`), Herkunft (`master` …) und Phase/Endspieltyp, weil wir die selbst per Regel bestimmen

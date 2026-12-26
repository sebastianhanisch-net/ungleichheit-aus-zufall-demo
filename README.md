# Ungleichheit aus Zufall – wenn faire Tausche fast alles bei wenigen sammeln – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-ungleichheit-aus-zufall-demo.streamlit.app/)**

Ergänzung zur Reihe **Dynamische Systeme: Ruhepunkt, Kreislauf, Chaos** für die Website „Sebastian Hanisch – Operations Research und Machine Learning“. Alle Personen starten mit gleich viel Vermögen und tauschen
in zufällig gelosten Paaren. Die Demo zeigt, unter welcher Tauschregel sich das Vermögen bei wenigen sammelt und was dagegen hilft. Es ist ein kleines
Spielzeugmodell aus der Literatur und keine Aussage über reale Vermögen.

## Warum dieses Problem

Ein einzelner Tausch ist fair: Eine Münze entscheidet, der Erwartungswert ist null. Trotzdem kann am Ende fast alles bei wenigen liegen.
**Kernfrage:** Braucht es Unterschiede zwischen den Personen, damit Ungleichheit entsteht, und was hält sie auf?

## Modell

`n` Personen mit je 10 Einheiten. Je Runde werden alle zufällig gepaart (bei ungerader Zahl setzt eine Person aus). Im Tauschmodell (englisch
„Yard-Sale“) ist der Einsatz `f` mal das Vermögen der ärmeren Person; sie gewinnt mit Wahrscheinlichkeit `p` (fair: 0,5), bei gleichem Vermögen
entscheidet eine faire Münze. Optional wird nach jeder Runde der Anteil `chi` jedes Vermögens eingezogen und gleich verteilt. Maß ist der
Gini-Koeffizient (0 = alle gleich). Formeln und Symbole stehen im 📐-Expander der App. Zufall: SplitMix64, gleicher Zufalls-Seed, gleiches Ergebnis.

## Methodik

Drei Regeln im Vergleich (gleicher Zufall): Einsatz als Anteil vom Ärmeren, gemeinsamen Topf zufällig teilen, feste Einheit. Dazu die Rangfolge
früh gegen spät, die Gewinnchance der ärmeren Person rund um die Schwelle p* = ln(1/(1−f)) / ln((1+f)/(1−f)) und die Abgabe. Die gespeicherten
Messreihen rechnet `tools/uaz_make_tables.py` (mit `--check` neu gerechnet und verglichen); `tests/test_claims.py` prüft die Zahlen unten und
rechnet eine Stichprobe der Läufe neu.

## Befunde (gemessen, keine Behauptungen)

Alle Zahlen gelten für 1000 Personen und die gemessene Art der Paarbildung.

**1. Unter diesen drei Regeln macht die Regel den Unterschied.** Gini im Median über 10 Zufalls-Seeds, faire Münze, keine Abgabe:

| Regel | nach 10 | 100 | 1000 | 10000 Runden | reichste 1 % am Ende |
|---|---|---|---|---|---|
| Anteil vom Ärmeren, f = 0,1 | 0,16 | 0,42 | 0,81 | 0,97 | 56 % |
| Anteil vom Ärmeren, f = 0,2 | 0,30 | 0,66 | 0,94 | 0,99 | 93 % |
| Anteil vom Ärmeren, f = 0,5 | 0,60 | 0,91 | 0,99 | 1,00 | 100 % |
| Topf zufällig teilen | 0,50 | 0,50 | 0,51 | 0,50 | 6 % |
| Feste Einheit | 0,18 | 0,42 | 0,52 | 0,52 | 6 % |

**2. Wer am Ende ganz vorn liegt, steht früh selten fest.** 40 Zufalls-Seeds, Vergleich mit Runde 10000:

| | f = 0,1 | f = 0,2 |
|---|---|---|
| Rangkorrelation Runde 100 gegen Ende (Median) | 0,36 | 0,55 |
| Rangkorrelation Runde 1000 gegen Ende (Median) | 0,73 | 0,88 |
| Reichste Person aus Runde 100 ist es auch am Ende | 0 von 40 | 1 von 40 |
| Reichste Person aus Runde 1000 ist es auch am Ende | 4 von 40 | 3 von 40 |
| Die am Ende reichste Person war in Runde 100 unter den oberen 10 % (blind geraten: 4 von 40) | 8 von 40 | 22 von 40 |

Die meisten haben am Ende fast nichts; die Rangkorrelation ordnet auch diese Kleinstvermögen.

**3. Ein Vorteil für die ärmere Person bremst die Ballung; erst oberhalb der Schwelle wächst der Gini kaum noch.** Gini nach 20000 Runden (in Klammern nach 5000), Median über 5 Seeds:

| Gewinnchance p | f = 0,2 (p* = 0,550) | f = 0,5 (p* = 0,631) |
|---|---|---|
| 0,50 | 1,00 (0,99) | 1,00 (1,00) |
| p* − 0,02 | 0,99 (0,97) | 1,00 (0,99) |
| p* − 0,01 | 0,99 (0,96) | 1,00 (0,99) |
| p* | 0,98 (0,93) | 0,99 (0,98) |
| p* + 0,01 | 0,88 (0,86) | 0,96 (0,96) |
| p* + 0,02 | 0,74 (0,74) | 0,90 (0,90) |
| p* + 0,05 | 0,50 (0,50) | 0,73 (0,73) |

Bis einschließlich p* steigt der Gini zwischen Runde 5000 und 20000 noch (nahe 1 verdeckt die Rundung das), bei p* + 0,01 und f = 0,2 ebenfalls noch (0,86 auf 0,88); ab p* + 0,02 ist er zu beiden Zeitpunkten gleich. Dicht an der Schwelle ist nach endlich vielen Runden nichts entschieden.

**4. Eine Abgabe begrenzt die Ungleichheit; wie hoch sie sein muss, hängt vor allem über chi/f² am Einsatzanteil.** Gini nach 10000 Runden, faire Münze, Median über 3 Seeds:

| chi / f² | f = 0,05 | f = 0,1 | f = 0,2 | f = 0,4 |
|---|---|---|---|---|
| 0,05 | 0,70 | 0,71 | 0,71 | 0,71 |
| 0,1 | 0,61 | 0,61 | 0,61 | 0,61 |
| 0,25 | 0,47 | 0,48 | 0,48 | 0,47 |
| 0,5 | 0,38 | 0,38 | 0,38 | 0,37 |
| 1,0 | 0,30 | 0,30 | 0,29 | 0,27 |

Bis chi/f² = 0,5 liegen die vier Einsatzanteile je Zeile höchstens 0,012 auseinander, bei chi/f² = 1 bis 0,027 (allein wegen f = 0,4; sonst höchstens 0,007).
Bei f = 0,2 ist chi/f² = 0,05 eine Abgabe von 0,2 % je Runde.

## Ehrliche Grenzen

* Spielzeugmodell ohne Löhne, Wachstum, Erbschaft, Banken oder Netz. Aus den Zahlen folgt nichts über reale Steuersätze.
* Nur eine Art der Paarbildung gemessen (alle je Runde zufällig gepaart).
* **Die Kernaussagen sind bekannt**, nicht neu: Börgers und Greengard 2023 (arXiv 2308.01485, fast sichere Ballung im fairen Modell), Boghosian
  u. a. 2015 (arXiv 1511.00770, mit Umverteilung bleibende Verteilung), Moukarzel 2011 (arXiv 1108.0386, Ballung bei im Mittel sinkendem
  Logarithmus trotz positivem mittlerem Ertrag). Gelesen wurden die Kurzfassungen, bei Boghosian u. a. auch der
  Modellteil. Dort hängt die bleibende Verteilung bei kleinen Einsätzen nur von Umverteilung je Tausch geteilt durch das Quadrat des
  Einsatzanteils ab; hier ist diese Abhängigkeit von chi/f² zusätzlich gemessen, nicht neu gefunden.
* p* ist eine Überlegung für sehr arme Personen, kein Beweis für die ganze Verteilung.

## Tests

`pytest tests/` (Kern von Hand, Schleifenfassung mit eigenem SplitMix64 als Orakel, Randfälle, Verdikte, Zahlen der README, Presets, Layout,
AppTest, PDF, Neuladen der Hilfsmodule). Laufzeit seriell 2 bis 3 Minuten. Laufzeit der App: 5000 Runden mit 1000 Personen etwa 1 Sekunde,
am Reglermaximum (2000 Personen, 10000 Runden) etwa 3 bis 5 Sekunden je Lauf und etwa 11 bis 15 Sekunden für den Regelvergleich mit drei
Läufen (Windows, ein Kern).

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App |
| `uaz_algorithm.py` | Kern: Tauschrunden, Gini, Lorenzkurve, Schwelle |
| `uaz_rng.py` | SplitMix64, blockweise |
| `uaz_evaluation.py` | Kennzahlen, Verdikte, Auswertung der Messreihen |
| `uaz_visualization.py` | Plotly-Abbildungen |
| `uaz_presets.py`, `uaz_constants.py` | Regler, Presets, Permalink |
| `uaz_layout.py` | Fester Kopf |
| `uaz_pdf_export.py` | Verdikte als PDF |
| `uaz_tables.json`, `tools/uaz_make_tables.py` | Gespeicherte Messreihen und ihr Skript |
| `modul_frisch.py` | Hilfsmodule nach einem Update neu laden |
| `tests/` | Tests |

## Bewusst nicht umgesetzt

Tausch auf einem Netz, Löhne und Wachstum, Sugarscape (dort mischen sich Alter, Lage und Ausstattung).

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

Gebaut mit Streamlit, Plotly, NumPy und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zur Reihe: [Dynamische Systeme: Ruhepunkt, Kreislauf, Chaos](https://sebastianhanisch.net/konzepte-dynamische-systeme.html).

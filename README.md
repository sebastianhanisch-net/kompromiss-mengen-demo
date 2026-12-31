# Was kein Gewicht findet – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-kompromiss-mengen-demo.streamlit.app/)**

Stück der Linie „Mehrziel-Lernen“ in der „Konzepte“-Reihe für die Website „Sebastian Hanisch – Operations Research und Machine Learning“.
Ein Lagerroboter soll **kurz fahren und viel holen**. Verrechnet man beides vorab zu „Wert minus Preis mal Schritte“, können gute Kompromisse unerreichbar bleiben.
Ein Lerner, der je Feld und Richtung eine **Menge** unvergleichbarer Ergebnisse merkt, findet sie und braucht dafür keinen Preis.

## Warum dieses Problem

In der Praxis hat eine Aufgabe oft zwei Ziele, und den Umrechnungskurs zwischen ihnen kennt man nicht oder ändert ihn später. Die Frage der Demo:
**Manche guten Kompromisse wählt kein Zeitpreis. Kann ein Lerner sie trotzdem finden?**

## Modell

* Lager als Treppe: Station i = 1 … K liegt 2i−1 Schritte vom Start, ihr Wert wächst mit der Entfernung. Jede Station ist deshalb ein guter Kompromiss.
* Feste Wege, ein Schritt kostet Zeit 1, die Ankunft bringt den Wert und beendet die Fahrt. Eine Strategie je Fahrt, kein Mischen.
* Drei Wertefolgen: **steil am Ende** (nur die nächste und die fernste Station sind Ecken), **zufällig**, **sanft steigend** (jede Station ist eine Ecke).
* **Ecke** heißt: Die Station ist bei irgendeinem Preis je Schritt allein die beste (obere konvexe Hülle von Schritten und Wert).

Formeln im 📐-Expander der App.

## Methodik

* **Gewichtstabellen:** 101 Q-Tabellen für 101 Preise, alle lernen aus jedem Schritt (Lernrate 1). Bereich und Lage der Preise sind aus den wahren Werten berechnet
  (jede Ecke bekommt mindestens einen), also **geschenkt**.
* **Mengen:** Pareto-Q-Lernen nach Van Moffaert und Nowé (2014), fester Fall. Eine Station gilt als gefunden, wenn eine aus der Menge verfolgte Fahrt sie auf kürzestem Weg erreicht.
* **Erkunden:** in jedem Feld die dort am seltensten probierte Richtung. Beide Lerner sehen denselben Strom von Erfahrungen.
* **Gegenprobe (Fachteil):** Tschebyscheff-Gewichtung mit der verbrauchten Zeit im Zustand.

## Befunde (gemessen, keine Behauptungen)

Alle Zahlen: `tools/zahlen.py` → `daten/messung.json`, geprüft in `tests/test_claims.py`. Mittel bzw. Median über 10 Läufe.

| Frage | Befund |
|---|---|
| Wie viele Stationen finden die Gewichte? (10 Stationen, 30.000 Schritte, geschenkter Preisbereich) | steil **2** von 10, zufällig im Mittel **3,4**, sanft **10**: jeweils so viele, wie es Ecken gibt |
| Und die Mengen? | in allen drei Fällen **10** von 10 |
| Sind die Gewichte dort, wo sie reichen, langsamer? | Nein, etwas schneller: sanft, 10.000 Schritte, 8,6 (Gewichte) gegen 8,3 (Mengen) Stationen |
| Schritte bis zu allen Stationen bzw. Ecken, 8 Stationen (Median / schlechtester Lauf; gleiche Zahlen für alle drei Wertefolgen) | Mengen alle Stationen **7.375** / 10.750, Gewichte alle Ecken 5.875 / 9.750 |
| Dasselbe bei 10 Stationen | Mengen **22.000** / 24.750, Gewichte 19.250 / 24.000 |
| Gibt es eine Gewichtung, die auch alle findet? | Ja, in den gemessenen Lagern: Tschebyscheff mit Zeit im Zustand, hier mindestens so schnell (2.000 Schritte: 5,2 gegen 4,8 Stationen) |
| Braucht man für neue Preise neues Lernen? | Nein. Mit den geschenkten Preisen (jede Ecke hat einen) liefert die beste gelernte Fahrt, fertig gelernt, sofort das beste Ergebnis; mit festem Bereich 0 bis 50 fehlt sie bei **101** Preisen für 10,4 % (sanft) bzw. 0,3 % (zufällig) der neuen Preise aus dem Bereich, in dem sich die beste Station ändert, bei **5** Preisen für 79,1 % bzw. 63,2 % |
| Wie viel geht dabei höchstens verloren (in % des größten Stationswerts; über alle Preise ab 0, 10 Läufe, aufgerundet)? | 101 Preise: 0,5 % bzw. 0,6 %; 5 Preise: 45,2 % bzw. 93,6 % |
| Wie oft ist bei zufälligen Werten eine Station keine Ecke? (2.000 Lager) | 4 Stationen 30,0 %, 6: 45,1 %, 8: 55,6 %, 10: 62,4 % |

Zum größten Verlust: `tools/zahlen.py` rechnet bis 10 % über dem größten Preis, bei dem sich die beste Station noch ändert. Darüber geht in den gemessenen Läufen nichts verloren,
denn dort ist die nächste Station die beste, und jeder Lauf hat sie auf kürzestem Weg gelernt.

**Was aus dem Aufbau folgt und nicht gemessen werden musste:** Dass fertig gelernte lineare Gewichte nur die Ecken wählen, ist Geometrie. Dass die Mengen für alle drei
Wertefolgen **dieselben Zahlen** liefern, folgt aus dem Aufbau: Das Erkunden hängt nicht von den Werten ab, und für die Mengen zählt nur ihre Reihenfolge.
Tschebyscheff lieferte hier ebenfalls für alle drei dieselben Zahlen (gemessen, kein Satz).
Die Demo misst, **wie viel Erfahrung** es dafür braucht.

## Ehrliche Grenzen

* Die Aussage über die Ecken gilt nur für **lineares** Gewichten und **eine Strategie je Fahrt**. In den gemessenen Lagern findet die Tschebyscheff-Gewichtung alle Stationen auch.
* Darf man zwischen Strategien abwechseln, ist eine Station unter der Hülle im Mittel ersetzbar (Experiment in der App).
* Die Gewichte bekommen ihre Preise **geschenkt**. Mit festem Bereich 0 bis 50 und 101 Preisen finden sie bei „sanft“ (10 Stationen, alle Ecken) im Mittel nur 7 Stationen.
* Die Mengen sind **nicht** schneller. Ihr Vorteil: keine Gewichte, keine Zielmarke, keine Zeit im Zustand.
* Feste Wege, zwei Ziele, höchstens 10 Stationen, Tabellen. Zu Zufall beim Fahren, mehr Zielen oder Netzen ist nichts gemessen.
* Die Mengen merken sich je Feld und Richtung bis zu K Paare; der Speicher wächst mit der Zahl der Kompromisse.

## Verifikation

- **Handbeispiel:** drei Stationen (11, 44, 100): Mengen finden alle, Gewichte nur die Ecken, kein Preis wählt die mittlere (`tests/test_algorithm.py`).
- **Orakel** mit bekanntem Modell (`tests/test_oracle_kompromiss_mengen.py`): Breitensuche für die Wege, Rückwärtsrechnung für die unüberbotenen Ergebnisse,
  exakte Umschaltpreise (Brüche) für die Ecken, Wertiteration je Preis für die Gewichtstabellen, direkte Rechnung für Tschebyscheff.
- **Zufall:** der blockweise vorgeholte Würfel entspricht Schritt für Schritt der Einzelziehung aus `mzl_rng.py` (SplitMix64).
- **Zahlen:** `tests/test_claims.py` prüft jede Zahl oben gegen `daten/messung.json` und rechnet Stichproben neu.
- **Oberfläche:** AppTest (jeder Button, die Schieberegler an beiden Rändern, jeder Regler der Seitenleiste einmal verstellt), Layout, Footer, Verdikte, Randfälle.

Literatur: Van Moffaert und Nowé, [JMLR 15, 2014](https://jmlr.org/papers/volume15/vanmoffaert14a/vanmoffaert14a.pdf);
Barrett und Narayanan, [ICML 2008](http://icml2008.cs.helsinki.fi/papers/257.pdf); Hayes u. a., [arXiv 2103.09568](https://arxiv.org/abs/2103.09568).
Die Verfahren sind nicht neu.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `app.py` | Streamlit-App |
| `kmm_scenario.py` | Lager, Wertefolgen, Ecken |
| `kmm_algorithm.py` | Gewichtstabellen, Mengen, Erkunden |
| `kmm_tschebyscheff.py` | Gegenprobe mit nichtlinearer Gewichtung |
| `kmm_evaluation.py` | Lernlauf, Kennzahlen, Verdikte |
| `kmm_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `kmm_constants.py` | Regler-Grenzen, Farben, Presets |
| `kmm_presets.py` | Permalink, Presets, Zufalls-Seed-Knopf |
| `kmm_layout.py` | Fester Kopf (Stylesheet) |
| `mzl_rng.py` | SplitMix64 mit Strömen |
| `modul_frisch.py` | Hilfsmodule nach einem Update neu laden |
| `tools/zahlen.py`, `daten/messung.json` | Vorrechnung aller Zahlen |
| `tests/` | siehe Verifikation |

## Bewusst nicht umgesetzt

Zufall beim Fahren (Mengen von Erwartungswerten), mehr als zwei Ziele, Netze statt Tabellen, andere Erkundungsregeln.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly und NumPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).

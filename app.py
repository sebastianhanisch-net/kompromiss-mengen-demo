# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
"""Was kein Gewicht findet - Lernen mit zwei Zielen, ohne sie vorab zu verrechnen
Sebastian Hanisch - Operations Research und Machine Learning

Ein Lagerroboter soll kurz fahren und viel holen. Zwei Lerner sehen dieselben Fahrten: Tabellen mit festem Zeitpreis und Mengen
unvergleichbarer Ergebnisse (Pareto-Q-Lernen).

Lauffähig mit: streamlit run app.py
"""

import streamlit as st

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden

import kmm_constants as C
import kmm_evaluation as E
from kmm_layout import dunkles_design, kopf_css
from kmm_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)
from kmm_visualization import bild_front, bild_kurve, bild_mischung, bild_preis

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

import json
from pathlib import Path

st.set_page_config(page_title="Was kein Gewicht findet – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner="Beide Lerner fahren 30.000 Schritte …", max_entries=30)
def _lauf(form: str, k: int, seed: int):
    return E.rechne(form, k, seed)


@st.cache_data(show_spinner=False)
def _messung():
    return json.loads((Path(__file__).resolve().parent / "daten" / "messung.json").read_text(encoding="utf-8"))


st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("⚖️ Was kein Gewicht findet")
st.markdown(
    """
Ein Lagerroboter soll zwei Dinge zugleich: **kurz fahren** und **viel holen**. Beides beißt sich, denn je weiter die Station, desto mehr gibt es dort.
Der übliche Weg verrechnet die zwei Ziele vorab zu einer Zahl: **Wert minus Preis mal Schritte**. **Findet man so jeden guten Kompromiss?**

Unten: **✏️ Rechnen von Hand**, **🔬 Fachteil**, **🚧 Wo die Annahmen enden** und **📐 Mathematische Formulierung**.
"""
)
with st.expander("So funktioniert es", expanded=True):
    st.markdown(
        """
* Im Lager stehen Stationen. Je weiter eine Station, desto mehr ist sie wert. **Jede** ist deshalb ein guter Kompromiss: Keine andere ist näher und zugleich wertvoller.
* **Gewichte:** 101 verschiedene Zeitpreise (Abzug je Schritt), je Preis eine Tabelle. Alle lernen aus denselben Fahrten.
* **Mengen:** Je Feld und Richtung eine Liste der Ergebnisse (Schritte, Wert), die von keinem anderen in beidem überboten werden. Kein Preis nötig.
* Gefahren wird für beide gleich: in jedem Feld die Richtung, die dort bisher am seltensten probiert wurde.
"""
    )
st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Beispiel zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()
    st.header("⚙️ Einstellungen")
    form = st.radio("Werte der Stationen", C.FORMEN, format_func=C.FORM_NAME.get, key="form_radio")
    k = st.slider("Stationen", *bounds("k_slider"), key="k_slider")
    schritte = st.select_slider("Lernschritte", C.SCHRITT_STUFEN, format_func=E.zahl, key="schritte_slider", help="Ein Schritt ist ein Feld weiter.")
    seed = st.number_input("Zufalls-Seed", *bounds("seed_input"), key="seed_input", step=1,
                           help="Bestimmt, welche Richtung bei Gleichstand probiert wird, bei „zufällig“ auch die Werte der Stationen.")
    st.button("🎲 Neuer Zufalls-Seed", width="stretch", on_click=randomize_seed)

sync_query_params({"form_radio": form, "k_slider": int(k), "schritte_slider": int(schritte), "seed_input": int(seed)})

einstellung = E.Settings(form, int(k), int(schritte), int(seed))
lauf = _lauf(einstellung.form, einstellung.k, einstellung.seed)
mengen, gewichte, (station, dauer) = lauf.stand[einstellung.schritte]
n_ecken = len(lauf.ecken)

# --- Ergebnis ------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Ergebnis")
m1, m2, m3 = st.columns(3)
m1.metric("Gewichte finden", f"{len(gewichte)} von {k}")
m2.metric("Mengen finden", f"{len(mengen)} von {k}")
m3.metric("Ecken", f"{n_ecken} von {k}", help="Stationen auf der gestrichelten Hülle: Nur sie sind bei irgendeinem Zeitpreis allein die beste.")
st.plotly_chart(bild_front(lauf.v, lauf.t, lauf.ecken, mengen, gewichte), width="stretch", key="front")
st.caption(
    "Jeder Punkt ist eine Station. **Orange**: Bei mindestens einem der 101 Preise fährt die gelernte Tabelle auf kürzestem Weg dorthin. "
    "**Grüner Ring**: Eine aus den Mengen verfolgte Fahrt erreicht sie auf kürzestem Weg."
)
art, text = E.verdict_gefunden(len(mengen), len(gewichte), n_ecken, int(k), einstellung.schritte)
getattr(st, art)(text)

st.markdown("---")

# --- Experiment 1 --------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Wie viel Erfahrung braucht das?")
marken = list(E.MARKEN)
st.plotly_chart(
    bild_kurve(marken, [len(lauf.stand[x][0]) for x in marken], [len(lauf.stand[x][1]) for x in marken], n_ecken, int(k), einstellung.schritte),
    width="stretch", key="kurve",
)
st.caption("Alle 500 Schritte nachgesehen; die gepunktete senkrechte Linie ist der Stand oben. Ein Lauf, die Mittel über 10 Läufe stehen im Fachteil.")

st.markdown("---")

# --- Experiment 2: Preis erst später -------------------------------------------------------------------------------------------------------

st.subheader("🔬 Und wenn man den Preis erst später wählt?")
st.markdown(
    "Die 101 Tabellen haben aus denselben Fahrten gelernt. Ein neuer Preis braucht deshalb **kein neues Lernen**: Man nimmt die beste der gelernten Fahrten. Ob sie die beste überhaupt ist, steht unter dem Bild."
)
preis = st.slider("Preis je Schritt", 0.0, C.PREIS_MAX, C.DEFAULT_PREIS, C.PREIS_SCHRITT, key="preis_slider")
erg = E.preis_ergebnis(lauf.v, lauf.t, station, dauer, float(preis))
st.plotly_chart(bild_preis(lauf.v, lauf.t, lauf.ecken, float(preis), erg["station"], erg["dauer"]), width="stretch", key="preisbild")
art, text = E.verdict_preis(float(preis), erg)
getattr(st, art)(text)
p = _messung()["preis"]
st.markdown(
    f"**Der Haken:** Die Tabellen haben ihre Preise **geschenkt** bekommen: Bereich (hier 0 bis {E.zahl(lauf.preis_oben)}) und Lage sind aus den wahren "
    "Stationswerten berechnet, damit jede Ecke mindestens einen Preis hat. "
    f"Wer die Werte nicht kennt, muss einen festen Bereich nehmen. Gemessen mit Preisen von 0 bis 50, 10 Stationen, 30.000 Schritten, 10 Läufen: "
    f"Mit **101** Preisen fehlt nur bei {E.zahl(100 * p['sanft-101']['ohne_beste'])} % (sanft) bzw. {E.zahl(100 * p['zufall-101']['ohne_beste'])} % (zufällig) "
    f"der neuen Preise die beste Fahrt; mit **5** Preisen bei {E.zahl(100 * p['sanft-5']['ohne_beste'])} % bzw. {E.zahl(100 * p['zufall-5']['ohne_beste'])} %. "
    "Gezählt sind neue Preise aus dem Bereich, in dem sich die beste Station ändert. Von den 10 Stationen (bei „sanft“ alle Ecken) finden die "
    f"101 festen Preise im Mittel {E.zahl(p['sanft-101']['stationen'])}."
)

st.markdown("---")

# --- Experiment 3: Abwechseln --------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Braucht man die Stationen unter der Hülle überhaupt?")
unter = [i for i in range(int(k)) if i not in lauf.ecken]
if not unter:
    st.info("In diesem Lager ist jede Station eine Ecke: Es gibt keine, die man durch Abwechseln ersetzen könnte. Probieren Sie „steil am Ende“.")
else:
    st.markdown("Man könnte auch **abwechseln**: manche Fahrten zu einer nahen Ecke, manche zu einer fernen.")
    if st.session_state.get("station_unter") not in unter:
        st.session_state["station_unter"] = unter[len(unter) // 2]
    i = st.selectbox("Station unter der Hülle", unter, format_func=lambda j: f"Station {j + 1}", key="station_unter")
    a, b, q, wert = E.mischung(lauf.v, lauf.t, lauf.ecken, i)
    st.plotly_chart(bild_mischung(lauf.v, lauf.t, lauf.ecken, i, a, b, wert), width="stretch", key="mischbild")
    art, text = E.verdict_mischung(lauf.v, lauf.t, i, a, b, q, wert)
    getattr(st, art)(text)
    st.caption("Das gilt für Mittelwerte über viele Fahrten. Muss jede einzelne Fahrt gut sein, hilft Abwechseln nicht.")

st.markdown("---")

# --- Von Hand ------------------------------------------------------------------------------------------------------------------------------

with st.expander("✏️ Rechnen von Hand: eine Station, die kein Preis wählt"):
    st.markdown(
        """
Drei Stationen: Wert **11** nach 1 Schritt, **44** nach 3 Schritten, **100** nach 5 Schritten. Nutzen = Wert minus Preis mal Schritte:

| Preis je Schritt | nahe (11, 1) | mittlere (44, 3) | ferne (100, 5) | beste |
|---|---|---|---|---|
| 10 | 1 | 14 | **50** | ferne |
| 20 | −9 | −16 | **0** | ferne |
| 25 | **−14** | −31 | −25 | nahe |

Die mittlere schlägt die nahe nur, wenn der Preis **unter 16,5** liegt, und die ferne nur, wenn er **über 28** liegt. Beides zugleich geht nicht: **Kein Preis wählt sie.**

Die Menge am Start enthält nach genug Fahrten trotzdem alle drei Paare (1 Schritt, 11), (3 Schritte, 44), (5 Schritte, 100), denn keines überbietet ein anderes in beidem.

**Abwechseln:** halb nahe, halb ferne ergibt im Mittel 3 Schritte und 55,5 Wert. Das ist mehr als die mittlere Station bei gleicher Zahl von Schritten.
"""
    )

# --- Fachteil ------------------------------------------------------------------------------------------------------------------------------

with st.expander("🔬 Fachteil: Messung, Gegenprobe, Literatur"):
    m = _messung()
    marken_t = ("2000", "10000", "20000", "30000")
    kopf = "| Stationen, Werte | Ecken | " + " | ".join(f"{E.zahl(int(x))} Schritte" for x in marken_t) + " |"
    zeilen = [kopf, "|---|---|" + "---|" * len(marken_t)]
    for kk in (8, 10):
        for f in C.FORMEN:
            z = m["gefunden"][f"{f}-{kk}"]
            zeilen.append(f"| {kk}, {C.FORM_NAME[f]} | {E.zahl(z['ecken'])} | "
                          + " | ".join(f"{E.zahl(z['gewichte'][x])} / {E.zahl(z['mengen'][x])}" for x in marken_t) + " |")
    st.markdown("**Gefundene Stationen, Gewichte / Mengen, Mittel über 10 Läufe:**\n\n" + "\n".join(zeilen))
    zeilen = ["| Stationen | Gewichte: alle Ecken | Mengen: alle Ecken | Mengen: alle Stationen |", "|---|---|---|---|"]
    for kk in (8, 10):
        z = m["bis_voll"][f"steil-{kk}"]
        zeilen.append(f"| {kk} | " + " | ".join(f"{E.zahl(z[n][0])} / {E.zahl(z[n][1])}"
                                              for n in ("gewichte_ecken", "mengen_ecken", "mengen_alle")) + " |")
    st.markdown(
        "**Schritte bis dahin** (Median / schlechtester von 10 Läufen; geprüft alle 250 Schritte; Werte „steil am Ende“):\n\n" + "\n".join(zeilen)
        + "\n\nFür dieselben Ecken brauchen die Mengen etwas länger als die Gewichte. Bei „steil am Ende“ waren in diesen Läufen mit den beiden Ecken auch die übrigen Stationen gefunden."
    )
    zeilen = ["| Verfahren | " + " | ".join(f"{E.zahl(int(x))} Schritte" for x in marken_t) + " |", "|---|" + "---|" * len(marken_t)]
    for f in C.FORMEN:
        zeilen.append(f"| Tschebyscheff, {C.FORM_NAME[f]} | " + " | ".join(E.zahl(m["tschebyscheff"][f"{f}-10"][x]) for x in marken_t) + " |")
        zeilen.append(f"| Mengen, {C.FORM_NAME[f]} | " + " | ".join(E.zahl(m["gefunden"][f"{f}-10"]["mengen"][x]) for x in marken_t) + " |")
    st.markdown(
        "**Gegenprobe mit einer nichtlinearen Gewichtung.** Die Aussage über die Ecken gilt für **lineares** Gewichten. Gewichtet man stattdessen den "
        "**größten** Abstand zum Idealpunkt (Tschebyscheff), kommt man hier auch an die übrigen Stationen, wenn die verbrauchte Zeit zum Zustand gehört "
        "(101 Gewichte, 10 Stationen, 10 Läufe, derselbe Erfahrungsstrom):\n\n" + "\n".join(zeilen)
        + "\n\nSie ist hier mindestens so schnell wie die Mengen. Dafür braucht sie den größten Stationswert als Zielmarke (geschenkt), "
        "22 Zeitschichten im Zustand und die Wahl der Gewichte."
    )
    ecken_z = m["ecken"]
    st.markdown(
        "**Wie oft ist eine Station keine Ecke?** Bei zufälligen Werten im Mittel über 2.000 Lager: "
        + ", ".join(f"{E.zahl(100 * ecken_z[x])} % ({x} Stationen)" for x in ("4", "6", "8", "10")) + "."
    )
    st.markdown(
        """
**Literatur.**

* Van Moffaert und Nowé (2014), *Multi-Objective Reinforcement Learning using Sets of Pareto Dominating Policies*,
  [JMLR 15](https://jmlr.org/papers/volume15/vanmoffaert14a/vanmoffaert14a.pdf): das Pareto-Q-Lernen dieser Demo. Sie zeigen an einem Schatzsuche-Beispiel,
  dass lineare Gewichte nur die zwei äußeren Strategien finden. Nichts daran ist neu.
* Barrett und Narayanan (2008), *Learning all optimal policies with multiple criteria*, [ICML](http://icml2008.cs.helsinki.fi/papers/257.pdf):
  berechnen aus einem **bekannten** Modell die besten Strategien aller linearen Gewichte zugleich.
* Hayes u. a. (2022), *A practical guide to multi-objective reinforcement learning and planning*, [arXiv 2103.09568](https://arxiv.org/abs/2103.09568):
  Darf man mischen, ersetzt das Abwechseln die Strategien unter der Hülle.
"""
    )

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
| Annahme | Was passiert, wenn sie nicht gilt |
|---|---|
| **Linear gewichtet** („Wert minus Preis mal Schritte“) | Eine nichtlineare Gewichtung, die die verbrauchte Zeit kennt, kann auch Stationen unter der Hülle erreichen (in den gemessenen Lagern alle, Fachteil). |
| **Eine Strategie je Fahrt** | Darf man abwechseln, ist jede Station unter der Hülle im Mittel überboten oder ersetzbar (Experiment oben). |
| **Feste Wege** | Mit Zufall beim Fahren wird das Rechnen mit Mengen aufwendiger und ist hier nicht gezeigt. |
| **Preise der Gewichte geschenkt** | Mit festem Bereich 0 bis 50 reichen 101 Preise nicht für jede Ecke (Zahlen oben); bei „sanft“ finden erst deutlich mehr Preise alle. |
| **Zwei Ziele, höchstens 10 Stationen, Tabelle** | Mengen wachsen mit der Zahl der Kompromisse; bei vielen Zielen oder großen Lagern ist nichts gemessen. |
| **Gezählt wird der kürzeste Weg** | Eine Station gilt erst als gefunden, wenn die gelernte Fahrt sie ohne Umweg erreicht. |
"""
)

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Lesehilfe:** Gegeben sind Felder $s$, vier Richtungen $a$ und je Schritt zwei Belohnungen: Zeit $-1$ und der Wert der Station, die man betritt
(sonst 0). Gesucht sind Fahrten ab dem Startfeld, die in beiden möglichst gut sind.

| Symbol | Bedeutung |
|---|---|
| $s'$ | Feld nach dem Schritt von $s$ in Richtung $a$ |
| $r(s,a)$ | Wert, den dieser Schritt bringt |
| $\lambda$ | Preis je Schritt |
| $Q_\lambda(s,a)$ | Tabelle für den Preis $\lambda$ |
| $N(s,a)$ | unüberbotene Ergebnisse **nach** dem Schritt, als Paare (−Schritte, Wert) |
| $\mathrm{ND}$ | behält die Paare, die kein anderes in beiden Einträgen erreicht |

**Gewichte** (alle $\lambda$ aus demselben Schritt; am Ziel zählt die Zukunft 0):

$$Q_\lambda(s,a) \leftarrow r(s,a) - \lambda + \max_{a'} Q_\lambda(s',a')$$

**Mengen** (Pareto-Q-Lernen, fester Fall):

$$Q(s,a) = \{(z-1,\; w + r(s,a)) : (z,w) \in N(s,a)\}, \qquad N(s,a) \leftarrow \mathrm{ND}\Big(\textstyle\bigcup_{a'} Q(s',a')\Big)$$

Führt der Schritt in eine Station, ist $N(s,a) = \{(0,0)\}$. Ein gewünschtes Paar wird verfolgt, indem man je Schritt eine Richtung wählt, deren
Menge den noch offenen Rest enthält.

**Ecken.** Station $i$ ist eine Ecke, wenn $(t_i, v_i)$ eine Ecke der oberen konvexen Hülle aller Stationen ist ($t_i = 2i-1$ Schritte für $i = 1, \dots, K$).
Nur dann ist sie für ein $\lambda$ die einzige beste.
"""
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)

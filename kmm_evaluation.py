"""Kennzahlen und Verdikte. Alle Werte, die hier herausgehen, sind in ganzen Einheiten (nicht in Zehnteln)."""

from dataclasses import dataclass

import numpy as np

import kmm_algorithm as A
import kmm_constants as C
from kmm_scenario import Lager, ecken, werte, zeiten

GLEICH = 1e-9
MARKEN = tuple(range(C.TAKT, max(C.SCHRITT_STUFEN) + 1, C.TAKT))


@dataclass(frozen=True)
class Settings:
    form: str = C.DEFAULT_FORM
    k: int = C.DEFAULT_K
    schritte: int = C.DEFAULT_SCHRITTE
    seed: int = C.DEFAULT_SEED


@dataclass
class Lauf:
    v: list          # Stationswerte
    t: list          # Schritte zu den Stationen
    ecken: list      # Indizes der Ecken
    preis_oben: float
    stand: dict      # Marke -> (Stationen der Mengen, Stationen der Gewichte, (Station je Preis, Schritte je Preis))


def rechne(form: str, k: int, seed: int) -> Lauf:
    """Ein ganzer Lernlauf bis zur größten Stufe; die Schrittzahl des Reglers wählt nur den Zwischenstand."""
    v10 = werte(form, k, seed)
    return Lauf([x / 10 for x in v10], zeiten(k), ecken(v10, zeiten(k)), A.preis_oben(Lager(v10)) / 10,
                A.lerne(v10, seed, max(MARKEN), MARKEN))


def zahl(x: float, stellen: int = 1) -> str:
    """Deutsche Schreibweise, ganze Zahlen ohne Nachkommastellen."""
    if abs(x - round(x)) < GLEICH:
        x, stellen = round(x), 0
    text = f"{x:,.{stellen}f}".replace(",", "#").replace(".", ",").replace("#", ".")
    return text.replace("-", "−")


def preis_ergebnis(v: list, t: list, station, dauer, preis: float) -> dict:
    """Welche der gelernten Fahrten ist bei diesem Zeitpreis am besten, und was wäre möglich?"""
    wert = np.where(station >= 0, np.asarray(v, float)[station], 0.0)
    nutzen = wert - preis * np.asarray(dauer, float)
    j = int(np.argmax(nutzen))
    moeglich = np.asarray(v, float) - preis * np.asarray(t, float)
    i = int(np.argmax(moeglich))
    verlust = float(moeglich[i] - nutzen[j])
    return {"station": int(station[j]), "dauer": int(dauer[j]), "nutzen": float(nutzen[j]), "beste": i, "bester_nutzen": float(moeglich[i]),
            "verlust": 0.0 if verlust < GLEICH else verlust}


def mischung(v: list, t: list, eck: list, i: int) -> tuple[int, int, float, float]:
    """Für eine Station i unter der Hülle: die zwei Ecken links und rechts davon und der Anteil, mit dem man die rechte fährt, damit die
    mittlere Zahl der Schritte gleich t[i] ist. Gibt (a, b, Anteil b, mittlerer Wert)."""
    if i in eck:
        raise ValueError("Station ist selbst eine Ecke")
    a = max(e for e in eck if e < i)
    b = min(e for e in eck if e > i)
    q = (t[i] - t[a]) / (t[b] - t[a])
    return a, b, q, v[a] + q * (v[b] - v[a])


def verdict_gefunden(mengen: int, gewichte: int, n_ecken: int, k: int, schritte: int) -> tuple[str, str]:
    zuviel = (" Die Gewichte liegen hier über der Zahl der Ecken: ihre Tabellen sind noch nicht fertig gelernt." if gewichte > n_ecken else "")
    if mengen < k:
        return "warning", (f"Nach {zahl(schritte)} Schritten haben die Mengen erst {mengen} von {k} Stationen: Das Erkunden war noch nicht oft genug "
                           f"überall. Mehr Lernschritte wählen.{zuviel}")
    if n_ecken == k:
        rest = ("die Gewichte auch: Hier reichen sie." if gewichte == k
                else f"den Gewichten fehlen noch {k - gewichte}. Sie können alle finden, sind aber noch nicht so weit.")
        return "info", f"Alle {k} Stationen sind Ecken. Die Mengen haben alle, {rest}"
    return "success", (f"Die Mengen haben alle **{k}** Stationen, die Gewichte **{gewichte}**. Nur {n_ecken} Stationen sind Ecken; die übrigen "
                       f"wählt kein Zeitpreis (außer bei genauem Gleichstand).{zuviel}")


def verdict_preis(preis: float, erg: dict) -> tuple[str, str]:
    if erg["station"] < 0:
        return "warning", f"Beim Preis {zahl(preis)} führt keine der gelernten Fahrten an eine Station: noch nicht genug gelernt."
    geliefert = f"Station {erg['station'] + 1} (Nutzen {zahl(erg['nutzen'])})"
    if erg["verlust"] == 0:
        return "success", f"Beim Preis **{zahl(preis)}** liefern die gelernten Tabellen sofort {geliefert}. Besser geht es nicht, ganz ohne neu zu lernen."
    return "warning", (f"Beim Preis {zahl(preis)} liefern die gelernten Tabellen {geliefert}; möglich wäre Station {erg['beste'] + 1} "
                       f"(Nutzen {zahl(erg['bester_nutzen'])}). Verlust {zahl(erg['verlust'], 2)}.")


def verdict_mischung(v: list, t: list, i: int, a: int, b: int, q: float, wert: float) -> tuple[str, str]:
    mehr = wert - v[i]
    anteil = f"{zahl(100 * (1 - q), 0)} % Station {a + 1} und {zahl(100 * q, 0)} % Station {b + 1}"
    if mehr > GLEICH:
        return "info", (f"Wer {anteil} abwechselt, braucht im Mittel {zahl(t[i])} Schritte wie zu Station {i + 1} und holt im Mittel "
                        f"**{zahl(wert)}** statt {zahl(v[i])}. Wer mischen darf, braucht Station {i + 1} nicht.")
    return "info", (f"Station {i + 1} liegt genau auf der Strecke zwischen zwei Ecken: {anteil} im Wechsel bringt im Mittel dasselbe.")

"""Die zwei Lerner und ihr gemeinsamer Erfahrungsstrom.

* Gewichtstabellen: je Zeitpreis eine Q-Tabelle für „Wert minus Preis mal Schritte“, alle lernen aus jedem Schritt (Lernrate 1, feste Wege).
* Mengen (Pareto-Q-Lernen nach Van Moffaert und Nowé 2014, fester Fall): je Zelle und Richtung die Ergebnisse (−Schritte, Wert), die von keinem
  anderen überboten werden; die Menge einer Richtung ist Sofortwert plus Menge der Folgezelle.
* Erkunden: in jeder Zelle die hier am seltensten probierte Richtung (Gleichstand zufällig). Es hängt nicht von den gelernten Werten ab."""

import numpy as np

import kmm_constants as C
import mzl_rng as rng
from kmm_scenario import Lager, ecken, zeiten


def umschaltpreise(env: Lager) -> list[float]:
    """Preise (in Zehnteln), bei denen die beste Station von einer Ecke zur nächsten wechselt, absteigend."""
    v, t = env.v, zeiten(env.k)
    h = ecken(v, t)
    return [(v[b] - v[a]) / (t[b] - t[a]) for a, b in zip(h, h[1:])]


def preis_oben(env: Lager) -> float:
    """10 % über dem größten Preis, bei dem sich die beste Station noch ändert."""
    return max(umschaltpreise(env)) * 1.1


def raster(env: Lager, n: int) -> np.ndarray:
    """n gleichmäßig verteilte Zeitpreise zwischen 0 und `preis_oben`."""
    return preis_oben(env) * (np.arange(n) + 0.5) / n


def preise_passend(env: Lager, n: int = C.N_PREISE) -> np.ndarray:
    """Die Zeitpreise der Gewichtstabellen: gleichmäßig wie `raster`, aber jede Ecke bekommt mindestens einen. Liegt in ihrem Preisabschnitt
    keiner, rückt der nächste entbehrliche Preis in dessen Mitte. Bereich und Abschnitte kommen aus den wahren Stationswerten:
    die Gewichtstabellen bekommen beides geschenkt."""
    preise = raster(env, n)
    grenzen = [preis_oben(env), *umschaltpreise(env), 0.0]
    abschnitte = list(zip(grenzen[1:], grenzen[:-1]))                      # je Ecke (unten, oben)
    drin = lambda p, a: a[0] < p < a[1]                                    # noqa: E731
    for a in abschnitte:
        if any(drin(p, a) for p in preise):
            continue
        mitte = (a[0] + a[1]) / 2
        for j in np.argsort(np.abs(preise - mitte), kind="stable"):
            if all(sum(drin(p, b) for p in preise) > 1 for b in abschnitte if drin(preise[j], b)):
                preise[j] = mitte
                break
    return np.sort(preise)


class Gewichte:
    def __init__(self, env: Lager, preise):
        self.env = env
        self.preise = np.asarray(preise, dtype=float)
        self.q = np.zeros((len(self.preise), env.n, 4))

    def lerne(self, s: int, a: int) -> None:
        env = self.env
        s2 = int(env.nxt[s, a])
        ziel = env.wert[s, a] - self.preise
        if s2 not in env.term:
            ziel = ziel + self.q[:, s2].max(axis=-1)
        self.q[:, s, a] = ziel

    def fahrten(self) -> tuple[np.ndarray, np.ndarray]:
        """Je Preis die gelernte Fahrt ab Start: (Station oder −1, Schritte)."""
        env, n = self.env, len(self.preise)
        s = np.full(n, env.start)
        station = np.full(n, -1)
        schritte = np.full(n, C.T_MAX)
        offen = np.arange(n)
        for t in range(1, C.T_MAX + 1):
            a = self.q[offen, s[offen]].argmax(axis=1)
            s[offen] = env.nxt[s[offen], a]
            da = env.ziel[s[offen]] >= 0
            station[offen[da]] = env.ziel[s[offen[da]]]
            schritte[offen[da]] = t
            offen = offen[~da]
            if not len(offen):
                break
        return station, schritte


def unbeherrscht(menge) -> list:
    """Paare (−Schritte, Wert), größer ist besser: nur die, die kein anderes Paar in beidem erreicht."""
    out, bester = [], None
    for z, w in sorted(menge, reverse=True):
        if bester is None or w > bester:
            out.append((z, w))
            bester = w
    return out


class Mengen:
    def __init__(self, env: Lager):
        self.env = env
        self.nd = [[None] * 4 for _ in range(env.n)]

    def qmenge(self, s: int, a: int) -> list:
        nd = self.nd[s][a]
        if nd is None:
            return []
        w = int(self.env.wert[s, a])
        return [(z - 1, x + w) for z, x in nd]

    def lerne(self, s: int, a: int) -> None:
        s2 = int(self.env.nxt[s, a])
        if s2 in self.env.term:
            self.nd[s][a] = [(0, 0)]
        else:
            self.nd[s][a] = unbeherrscht({p for b in range(4) for p in self.qmenge(s2, b)})

    def startmenge(self) -> list:
        return unbeherrscht({p for b in range(4) for p in self.qmenge(self.env.start, b)})

    def fahre(self, ziel) -> tuple[int, int]:
        """Verfolgt ein gewünschtes Paar aus der Startmenge (Abschnitt 3.3 der Arbeit): je Schritt die Richtung, deren Menge den
        noch offenen Rest enthält. Gibt (Station oder −1, Schritte)."""
        env = self.env
        s, rest_z, rest_w = env.start, ziel[0], ziel[1]
        for t in range(1, C.T_MAX + 1):
            a = next((b for b in range(4) if (rest_z, rest_w) in self.qmenge(s, b)), 0)
            rest_z += 1
            rest_w -= int(env.wert[s, a])
            s = int(env.nxt[s, a])
            if s in env.term:
                return env.term[s], t
        return -1, C.T_MAX

    def gefunden(self) -> set[int]:
        """Stationen, die eine aus der Menge verfolgte Fahrt auf kürzestem Weg erreicht."""
        out = set()
        for p in self.startmenge():
            i, t = self.fahre(p)
            if i >= 0 and t == 2 * i + 1 and p == (-t, self.env.v[i]):
                out.add(i)
        return out

    def groesste_menge(self) -> int:
        return max(len(self.qmenge(s, a)) for s in range(self.env.n) for a in range(4))


class Erkunden:
    """Liefert Schritt für Schritt den gemeinsamen Erfahrungsstrom: (Zelle, Richtung).

    Der Würfel für Schritt i ist `rng.ganzzahl(seed, STROM_TIEBREAK, 0, i, n)`; die Rohwerte werden blockweise vorab geholt (gleiches
    Ergebnis, nur schneller)."""

    BLOCK = 4096

    def __init__(self, env: Lager, seed: int):
        self.env, self.seed = env, seed
        self.nxt = env.nxt.tolist()
        self.probiert = [[0, 0, 0, 0] for _ in range(env.n)]
        self.s, self.t, self.i = env.start, 0, 0
        self.wuerfel: list[int] = []

    def schritt(self) -> tuple[int, int]:
        self.i += 1
        if self.i >= len(self.wuerfel):
            neu = np.arange(len(self.wuerfel), len(self.wuerfel) + self.BLOCK)
            self.wuerfel += (rng.roh(self.seed, rng.STROM_TIEBREAK, 0, neu) >> np.uint64(32)).tolist()
        s = self.s
        z = self.probiert[s]
        wenigste = min(z)
        kand = [a for a in range(4) if z[a] == wenigste]
        a = kand[(self.wuerfel[self.i] * len(kand)) >> 32]
        z[a] += 1
        s2 = self.nxt[s][a]
        self.t += 1
        if s2 in self.env.term or self.t >= C.T_MAX:
            self.s, self.t = self.env.start, 0
        else:
            self.s = s2
        return s, a


def stationen_der_gewichte(station: np.ndarray, schritte: np.ndarray) -> set[int]:
    """Stationen, die bei mindestens einem Preis auf kürzestem Weg angefahren werden."""
    return {int(i) for i, t in zip(station, schritte) if i >= 0 and t == 2 * i + 1}


def lerne(v: list[int], seed: int, schritte: int, marken) -> dict:
    """Beide Lerner aus demselben Strom. Je Marke: (Stationen der Mengen, Stationen der Gewichte, Fahrten der Gewichte)."""
    env = Lager(v)
    mengen, gewichte, strom = Mengen(env), Gewichte(env, preise_passend(env)), Erkunden(env, seed)
    marken, out = set(marken), {}
    for i in range(1, schritte + 1):
        s, a = strom.schritt()
        mengen.lerne(s, a)
        gewichte.lerne(s, a)
        if i in marken:
            station, dauer = gewichte.fahrten()
            out[i] = (frozenset(mengen.gefunden()), frozenset(stationen_der_gewichte(station, dauer)), (station.copy(), dauer.copy()))
    return out

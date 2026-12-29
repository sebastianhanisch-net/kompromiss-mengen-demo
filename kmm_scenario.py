"""Das Lager: K Abholstationen als Treppe. Station i liegt in Spalte i, Zeile i+1; der kürzeste Weg dorthin hat 2i+1 Schritte.
Ein Schritt kostet Zeit 1, die Ankunft bringt den Stationswert und beendet die Fahrt. Feste Wege, kein Zufall beim Fahren."""

import numpy as np

import mzl_rng as rng

MOVES = ((-1, 0), (1, 0), (0, -1), (0, 1))  # hoch, runter, links, rechts


def werte(form: str, k: int, seed: int = 0) -> list[int]:
    """Stationswerte in Zehnteln, streng wachsend mit der Entfernung."""
    if form == "zufall":
        roh = rng.ganzzahl(seed, rng.STROM_STATION, k, np.arange(1000), 100)
        verschieden: list[int] = []
        for x in roh:
            if int(x) + 1 not in verschieden:
                verschieden.append(int(x) + 1)
            if len(verschieden) == k:
                break
        return [10 * w for w in sorted(verschieden)]
    anteil = [(i + 1) / k for i in range(k)]
    if form == "sanft":
        return [round(1000 * u ** 0.5) for u in anteil]
    if form == "steil":
        return [10 * round(100 * u * u) for u in anteil]
    raise ValueError(f"unbekannte Wertefolge: {form}")


def zeiten(k: int) -> list[int]:
    return [2 * i + 1 for i in range(k)]


def ecken(v: list, t: list) -> list[int]:
    """Stationen auf der oberen Hülle von (Schritte, Wert): nur sie ist bei irgendeinem Zeitpreis allein die beste."""
    huelle: list[int] = []
    for i in range(len(v)):
        while len(huelle) >= 2:
            a, b = huelle[-2], huelle[-1]
            if (v[b] - v[a]) * (t[i] - t[a]) <= (v[i] - v[a]) * (t[b] - t[a]):   # b liegt auf oder unter der Strecke a-i
                huelle.pop()
            else:
                break
        huelle.append(i)
    return huelle


class Lager:
    """Zellen, Übergänge `nxt[s, a]` und Sofortwert `wert[s, a]` (nur beim Betreten einer Station); `ziel` markiert Stationszellen."""

    def __init__(self, v: list[int]):
        self.v = [int(x) for x in v]
        self.k = len(self.v)
        ids: dict[tuple[int, int], int] = {}
        for r in range(self.k + 1):
            for c in range(self.k):
                if r <= c + 1:
                    ids[(r, c)] = len(ids)
        self.ids = ids
        self.n = len(ids)
        self.start = ids[(0, 0)]
        self.term = {ids[(i + 1, i)]: i for i in range(self.k)}
        self.ziel = np.full(self.n, -1, dtype=np.int64)
        for s, i in self.term.items():
            self.ziel[s] = i
        self.nxt = np.zeros((self.n, 4), dtype=np.int64)
        self.wert = np.zeros((self.n, 4), dtype=np.int64)
        for (r, c), s in ids.items():
            for a, (dr, dc) in enumerate(MOVES):
                s2 = ids.get((r + dr, c + dc), s)
                self.nxt[s, a] = s2
                if s2 in self.term and s2 != s:
                    self.wert[s, a] = self.v[self.term[s2]]

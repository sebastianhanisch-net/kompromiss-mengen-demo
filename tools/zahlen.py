"""Vorrechnung aller Zahlen aus README und Fachteil: schreibt daten/messung.json.

Lauf (einige Zehntelstunden): python tools/zahlen.py
Einzelne Teile neu: python tools/zahlen.py gefunden bis_voll tschebyscheff preis ecken"""

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import kmm_algorithm as A  # noqa: E402
import kmm_constants as C  # noqa: E402
from kmm_scenario import Lager, ecken, werte, zeiten  # noqa: E402
from kmm_tschebyscheff import Tschebyscheff  # noqa: E402

ZIEL = ROOT / "daten" / "messung.json"
LAEUFE = 10
MARKEN = (2000, 10000, 20000, 30000)
GRENZE, TAKT_BIS = 60000, 250
PREIS_OBEN = 500.0                  # fester Preisbereich 0 bis 50 (in Zehnteln)


def gefunden() -> dict:
    """K = 8 und 10: im Mittel über 10 Läufe gefundene Stationen je Marke."""
    out = {}
    for k in (8, 10):
        for form in C.FORMEN:
            zeilen = []
            for seed in range(LAEUFE):
                v = werte(form, k, seed)
                res = A.lerne(v, seed, max(MARKEN), MARKEN)
                zeilen.append((len(ecken(v, zeiten(k))), res))
            out[f"{form}-{k}"] = {
                "ecken": float(np.mean([z[0] for z in zeilen])),
                "mengen": {str(m): float(np.mean([len(z[1][m][0]) for z in zeilen])) for m in MARKEN},
                "gewichte": {str(m): float(np.mean([len(z[1][m][1]) for z in zeilen])) for m in MARKEN},
            }
            print("gefunden", form, k, out[f"{form}-{k}"], flush=True)
    return out


def bis_voll() -> dict:
    """Schritte, bis die Gewichte alle Ecken bzw. die Mengen alle Ecken und alle Stationen haben (Median, schlechtester Lauf)."""
    out = {}
    for k in (8, 10):
        for form in C.FORMEN:
            zeilen = []
            for seed in range(LAEUFE):
                env = Lager(werte(form, k, seed))
                mengen, gew, strom = A.Mengen(env), A.Gewichte(env, A.preise_passend(env)), A.Erkunden(env, seed)
                eck = set(ecken(env.v, zeiten(k)))
                bis = {"gewichte_ecken": None, "mengen_ecken": None, "mengen_alle": None}
                for i in range(1, GRENZE + 1):
                    s, a = strom.schritt()
                    mengen.lerne(s, a)
                    gew.lerne(s, a)
                    if i % TAKT_BIS == 0:
                        mg = mengen.gefunden()
                        gg = A.stationen_der_gewichte(*gew.fahrten())
                        for name, ok in (("gewichte_ecken", eck <= gg), ("mengen_ecken", eck <= mg), ("mengen_alle", len(mg) == k)):
                            if ok and bis[name] is None:
                                bis[name] = i
                        if all(bis.values()):
                            break
                assert all(bis.values()), (form, k, seed, bis)
                zeilen.append(bis)
            out[f"{form}-{k}"] = {n: [int(np.median([z[n] for z in zeilen])), int(max(z[n] for z in zeilen))] for n in zeilen[0]}
            print("bis_voll", form, k, out[f"{form}-{k}"], flush=True)
    return out


def tschebyscheff() -> dict:
    out = {}
    for form in C.FORMEN:
        res = {m: [] for m in MARKEN}
        for seed in range(LAEUFE):
            env = Lager(werte(form, 10, seed))
            lerner, strom = Tschebyscheff(env), A.Erkunden(env, seed)
            for i in range(1, max(MARKEN) + 1):
                lerner.lerne(*strom.schritt())
                if i in res:
                    res[i].append(len(lerner.gefunden()))
        out[f"{form}-10"] = {str(m): float(np.mean(v)) for m, v in res.items()}
        out.setdefault("je_lauf_erste_marke", {})[form] = res[min(MARKEN)]
        print("tschebyscheff", form, out[f"{form}-10"], flush=True)
    return out


def groesster_verlust(v, t, station, dauer, oben) -> float:
    """Größter Verlust über alle Preise von 0 bis `oben`: beide Seiten sind das Maximum von Geraden, der Unterschied wird an einer
    Knickstelle oder am Rand am größten."""
    gerade = [(float(x), float(d)) for x, d in zip(v, t)]
    gelernt = sorted({(float(v[s]) if s >= 0 else 0.0, float(d)) for s, d in zip(station, dauer)})
    stellen = [0.0, float(oben)]
    for menge in (gerade, gelernt):
        stellen += [(a[0] - b[0]) / (a[1] - b[1]) for a in menge for b in menge if a[1] != b[1]]
    p = np.array([x for x in stellen if 0.0 <= x <= oben])
    wert = lambda menge: np.max([w - p * d for w, d in menge], axis=0)     # noqa: E731
    return float(np.max(wert(gerade) - wert(gelernt)))


def preis(formen=("sanft", "zufall"), anzahlen=(5, 101)) -> dict:
    """Preise fest 0..50 statt aus den wahren Werten: Anteil neuer Preise ohne beste Fahrt und größter Verlust, K = 10, 30.000 Schritte."""
    out = {}
    for form in formen:
        for n in anzahlen:
            anteile, groesste, stationen, nah = [], [], [], []
            for seed in range(LAEUFE):
                env = Lager(werte(form, 10, seed))
                gew, strom = A.Gewichte(env, PREIS_OBEN * (np.arange(n) + 0.5) / n), A.Erkunden(env, seed)
                for _ in range(max(MARKEN)):
                    gew.lerne(*strom.schritt())
                station, dauer = gew.fahrten()
                v, t = np.array(env.v, float), np.array(zeiten(10), float)
                stationen.append(len(A.stationen_der_gewichte(station, dauer)))
                nah.append(bool(np.any((station == 0) & (dauer == 1))))   # nächste Station auf kürzestem Weg gelernt
                test = A.raster(env, 201)
                gelernt = np.where(station >= 0, v[station], 0.0)[None, :] - test[:, None] * dauer[None, :]
                beste = (v[None, :] - test[:, None] * t[None, :]).max(axis=1)
                f = (beste - gelernt.max(axis=1)) / v.max()
                anteile.append(np.mean(f > 1e-12))
                groesste.append(groesster_verlust(v, t, station, dauer, A.preis_oben(env)) / v.max())
            out[f"{form}-{n}"] = {"ohne_beste": float(np.mean(anteile)), "groesster_verlust": float(max(groesste)),
                                  "stationen": float(np.mean(stationen)), "nah_gelernt": all(nah)}
            print("preis", form, n, out[f"{form}-{n}"], flush=True)
    return out


def ecken_zufall() -> dict:
    """Zufällige Werte: Anteil der Stationen, die keine Ecke sind, im Mittel über 2.000 Lager."""
    out = {}
    for k in (4, 6, 8, 10):
        anteile = [1 - len(ecken(werte("zufall", k, seed), zeiten(k))) / k for seed in range(2000)]
        out[str(k)] = float(np.mean(anteile))
        print("ecken", k, out[str(k)], flush=True)
    return out


TEILE = {"ecken": ecken_zufall, "preis": preis, "gefunden": gefunden, "bis_voll": bis_voll, "tschebyscheff": tschebyscheff}


def main(namen) -> None:
    daten = json.loads(ZIEL.read_text(encoding="utf-8")) if ZIEL.exists() else {}
    for name in namen or TEILE:
        daten[name] = TEILE[name]()
        ZIEL.write_text(json.dumps(daten, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:])

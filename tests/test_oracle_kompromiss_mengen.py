"""Unabhängige Rechenwege mit bekanntem Modell (die Lerner kennen es nicht):

1. kürzeste Wege per Breitensuche,
2. die Menge der unüberbotenen Ergebnisse per Rückwärtsrechnung über die Zahl der Schritte,
3. die Ecken durch exaktes Ausrechnen aller Umschaltpreise (Brüche),
4. je Preis die beste Fahrt per Wertiteration.
"""

from collections import deque
from fractions import Fraction

import numpy as np
import pytest

import kmm_algorithm as A
import kmm_constants as C
from kmm_scenario import Lager, ecken, werte, zeiten
from kmm_tschebyscheff import Tschebyscheff

FAELLE = [(form, k, seed) for k in (4, 7) for form in C.FORMEN for seed in (0, 3)]


def breitensuche(env):
    abstand, schlange = {env.start: 0}, deque([env.start])
    while schlange:
        s = schlange.popleft()
        if s in env.term:
            continue
        for a in range(4):
            s2 = int(env.nxt[s, a])
            if s2 not in abstand:
                abstand[s2] = abstand[s] + 1
                schlange.append(s2)
    return {env.term[s]: d for s, d in abstand.items() if s in env.term}


def front_mit_modell(env):
    """Alle unüberbotenen (Schritte, Wert) ab Start: für h = 1, 2, … die Stationen, die in genau h Schritten erreichbar sind."""
    da, punkte = {env.start}, []
    for h in range(1, env.n + 1):
        neu = set()
        for s in da:
            for a in range(4):
                s2 = int(env.nxt[s, a])
                if s2 in env.term:
                    punkte.append((h, env.v[env.term[s2]]))
                else:
                    neu.add(s2)
        da = neu
    return sorted({(t, w) for t, w in punkte if not any((u <= t and x >= w) and (u, x) != (t, w) for u, x in punkte)})


def lerne(env, lerner, seed, schritte):
    strom = A.Erkunden(env, seed)
    for _ in range(schritte):
        s, a = strom.schritt()
        for one in lerner:
            one.lerne(s, a)


def test_breitensuche_und_formel():
    for form, k, seed in FAELLE:
        assert breitensuche(Lager(werte(form, k, seed))) == {i: 2 * i + 1 for i in range(k)}


@pytest.mark.parametrize("form,k,seed", FAELLE)
def test_gelernte_mengen_sind_die_front_des_modells(form, k, seed):
    env = Lager(werte(form, k, seed))
    mengen = A.Mengen(env)
    lerne(env, [mengen], seed, 12000)
    erwartet = front_mit_modell(env)
    assert erwartet == [(2 * i + 1, env.v[i]) for i in range(k)]
    assert sorted((-z, w) for z, w in mengen.startmenge()) == erwartet
    assert mengen.gefunden() == set(range(k))


def test_ecken_gegen_alle_umschaltpreise():
    for form, k, seed in [(f, kk, s) for kk in (3, 5, 8) for f in C.FORMEN for s in range(30 if f == "zufall" else 1)]:
        v, t = werte(form, k, seed), zeiten(k)
        kanten = sorted({Fraction(v[j] - v[i], t[j] - t[i]) for i in range(k) for j in range(i + 1, k)} | {Fraction(0), Fraction(10 ** 6)})
        allein = set()
        for a, b in zip(kanten, kanten[1:]):                       # zwischen zwei Umschaltpreisen ändert sich die beste Station nicht
            p = (a + b) / 2
            u = [v[i] - p * t[i] for i in range(k)]
            beste = [i for i in range(k) if u[i] == max(u)]
            if len(beste) == 1:
                allein.add(beste[0])
        assert set(ecken(v, t)) == allein, (form, k, seed)


@pytest.mark.parametrize("form,k,seed", FAELLE[:6])
def test_gelernte_gewichtstabellen_gegen_wertiteration(form, k, seed):
    env = Lager(werte(form, k, seed))
    gew = A.Gewichte(env, A.preise_passend(env, 11))
    lerne(env, [gew], seed, 12000)
    station, dauer = gew.fahrten()
    for j, preis in enumerate(gew.preise):
        wert = np.zeros(env.n)
        for _ in range(3 * env.n):
            wert = np.array([0.0 if s in env.term else max(env.wert[s, a] - preis + wert[env.nxt[s, a]] for a in range(4)) for s in range(env.n)])
        gelernt = env.v[station[j]] - preis * dauer[j]
        assert gelernt == pytest.approx(wert[env.start]), (form, k, seed, preis)


def test_tschebyscheff_gelernt_waehlt_wie_die_direkte_rechnung():
    env = Lager(werte("steil", 5))
    lerner = Tschebyscheff(env, 21)
    lerne(env, [lerner], 0, 12000)
    v, t = np.array(env.v, float), np.array(zeiten(5), float)
    dz, dx = (t - 1) / 9, (v.max() - v) / v.max()
    erwartet = {int(np.argmin(np.maximum(w * dx, (1 - w) * dz) + 0.001 * (dx + dz))) for w in lerner.w}
    assert lerner.gefunden() == erwartet
    assert erwartet == set(range(5))

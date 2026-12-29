"""Die Kernroutinen am Handbeispiel: drei Stationen, Werte 11, 44, 100 nach 1, 3 und 5 Schritten."""

import numpy as np

import kmm_algorithm as A
import kmm_constants as C
import mzl_rng as rng
from kmm_scenario import Lager, ecken, werte, zeiten


def lerne(schritte=3000, seed=0):
    env = Lager(werte("steil", 3))
    mengen, gew, strom = A.Mengen(env), A.Gewichte(env, A.preise_passend(env)), A.Erkunden(env, seed)
    for _ in range(schritte):
        s, a = strom.schritt()
        mengen.lerne(s, a)
        gew.lerne(s, a)
    return env, mengen, gew


def test_handbeispiel_werte_und_ecken():
    assert werte("steil", 3) == [110, 440, 1000]           # in Zehnteln
    assert zeiten(3) == [1, 3, 5]
    assert ecken([110, 440, 1000], [1, 3, 5]) == [0, 2]


def test_mittlere_station_waehlt_kein_preis():
    # Nutzen = Wert − Preis · Schritte; die mittlere schlägt die nahe nur unter 16,5 und die ferne nur über 28
    for zehntel in range(0, 1001):
        p = zehntel / 10
        u = [11 - p, 44 - 3 * p, 100 - 5 * p]
        assert not (u[1] >= u[0] and u[1] >= u[2]), p
    assert (44 - 11) / 2 == 16.5 and (100 - 44) / 2 == 28


def test_mengen_finden_alle_drei_gewichte_nur_die_ecken():
    env, mengen, gew = lerne()
    assert mengen.startmenge() == [(-1, 110), (-3, 440), (-5, 1000)]
    assert mengen.gefunden() == {0, 1, 2}
    assert A.stationen_der_gewichte(*gew.fahrten()) == {0, 2}
    assert mengen.groesste_menge() <= 3


def test_gewichtsfahrten_am_handbeispiel():
    env, _, _ = lerne(1)
    gew, strom = A.Gewichte(env, [100.0, 200.0, 250.0]), A.Erkunden(env, 0)    # Preise 10, 20, 25 in Zehnteln
    for _ in range(3000):
        gew.lerne(*strom.schritt())
    station, dauer = gew.fahrten()
    assert station.tolist() == [2, 2, 0] and dauer.tolist() == [5, 5, 1]


def test_erkunden_wuerfelt_wie_die_vorlage_und_nimmt_die_seltenste_richtung():
    env = Lager(werte("steil", 4))
    strom = A.Erkunden(env, 7)
    probiert = np.zeros((env.n, 4), dtype=int)
    s, t = env.start, 0
    for i in range(1, 6000):
        kand = np.flatnonzero(probiert[s] == probiert[s].min())
        erwartet = int(kand[rng.ganzzahl(7, rng.STROM_TIEBREAK, 0, i, len(kand))])
        assert strom.schritt() == (s, erwartet), i
        probiert[s, erwartet] += 1
        s2, t = int(env.nxt[s, erwartet]), t + 1
        s, t = (env.start, 0) if (s2 in env.term or t >= C.T_MAX) else (s2, t)


def test_unbeherrschte_paare():
    assert A.unbeherrscht([(-3, 5), (-1, 5), (-1, 2), (-5, 9), (-4, 9), (-3, 5)]) == [(-1, 5), (-4, 9)]
    assert A.unbeherrscht([]) == []

"""Randfälle: kleinste und größte Lager, Gleichstände, noch nicht Gelerntes."""

import numpy as np
import pytest

import kmm_algorithm as A
import kmm_constants as C
import kmm_evaluation as E
from kmm_scenario import Lager, ecken, werte, zeiten


@pytest.mark.parametrize("k", [C.K_MIN, C.K_MAX])
@pytest.mark.parametrize("form", C.FORMEN)
def test_werte_wachsen_streng_mit_der_entfernung(form, k):
    for seed in range(50 if form == "zufall" else 1):
        v = werte(form, k, seed)
        assert len(v) == k and all(a < b for a, b in zip(v, v[1:])) and 0 < v[0] and v[-1] <= 1000


def test_unbekannte_wertefolge():
    with pytest.raises(ValueError):
        werte("quer", 5)


def test_punkte_auf_einer_geraden_sind_keine_ecken():
    assert ecken([10, 20, 30, 40], [1, 3, 5, 7]) == [0, 3]
    assert ecken([10], [1]) == [0] and ecken([10, 20], [1, 3]) == [0, 1]


def test_preis_genau_an_der_umschaltstelle():
    # Werte 58, 82, 100: bei Preis 12 sind die nahe und die mittlere Station gleich gut
    v, t = [58, 82, 100], [1, 3, 5]
    station, dauer = np.array([0, 1, 2]), np.array([1, 3, 5])
    erg = E.preis_ergebnis(v, t, station, dauer, 12.0)
    assert erg["beste"] == 0 and erg["bester_nutzen"] == 46 and erg["verlust"] == 0


def test_ohne_gelerntes_fuehrt_keine_fahrt_ans_ziel():
    env = Lager(werte("steil", 4))
    station, dauer = A.Gewichte(env, A.preise_passend(env)).fahrten()
    assert set(station.tolist()) == {-1} and set(dauer.tolist()) == {C.T_MAX}
    assert A.Mengen(env).gefunden() == set()
    erg = E.preis_ergebnis([x / 10 for x in env.v], zeiten(4), station, dauer, 4.0)
    assert erg["station"] == -1 and erg["verlust"] > 0
    assert E.verdict_preis(4.0, erg)[0] == "warning"


def test_mischung_nur_unter_der_huelle():
    with pytest.raises(ValueError):
        E.mischung([11, 44, 100], [1, 3, 5], [0, 2], 0)


@pytest.mark.parametrize("form", C.FORMEN)
def test_mischung_ist_nie_schlechter_als_die_ersetzte_station(form):
    for k in range(C.K_MIN, C.K_MAX + 1):
        for seed in range(100 if form == "zufall" else 1):
            v, t = werte(form, k, seed), zeiten(k)
            eck = ecken(v, t)
            for i in range(k):
                if i not in eck:
                    a, b, q, wert = E.mischung(v, t, eck, i)
                    assert a < i < b and 0 < q < 1 and wert >= v[i] - 1e-9
                    assert (1 - q) * t[a] + q * t[b] == pytest.approx(t[i])


def test_steil_hat_nur_die_zwei_enden_und_sanft_alle():
    for k in range(C.K_MIN, C.K_MAX + 1):
        assert ecken(werte("steil", k), zeiten(k)) == [0, k - 1], k
        assert ecken(werte("sanft", k), zeiten(k)) == list(range(k)), k


@pytest.mark.parametrize("n", [11, C.N_PREISE])
def test_jede_ecke_bekommt_einen_preis(n):
    for k in range(C.K_MIN, C.K_MAX + 1):
        for form in C.FORMEN:
            for seed in range(400 if form == "zufall" else 1):
                env = Lager(werte(form, k, seed))
                preise, grenzen = A.preise_passend(env, n), [A.preis_oben(env), *A.umschaltpreise(env), 0.0]
                assert len(preise) == n and (np.diff(preise) >= 0).all()
                for unten, oben in zip(grenzen[1:], grenzen[:-1]):
                    assert ((preise > unten) & (preise < oben)).any(), (form, k, seed, unten, oben)


def test_schmaler_preisabschnitt_wird_getroffen():
    # zufällig, 5 Stationen, Seed 159: die mittlere Ecke ist nur für Preise 1,25 bis 1,5 die beste; das gleichmäßige Raster verfehlt sie
    env = Lager(werte("zufall", 5, 159))
    assert env.v == [240, 870, 900, 910, 950]
    drin = lambda p: ((p > 12.5) & (p < 15.0)).any()  # noqa: E731
    assert not drin(A.raster(env, C.N_PREISE)) and drin(A.preise_passend(env))
    gew, strom = A.Gewichte(env, A.preise_passend(env)), A.Erkunden(env, 159)
    for _ in range(30000):
        gew.lerne(*strom.schritt())
    assert A.stationen_der_gewichte(*gew.fahrten()) == set(ecken(env.v, zeiten(5)))

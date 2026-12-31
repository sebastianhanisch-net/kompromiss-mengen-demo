"""Jede Zahl im README steht in daten/messung.json; Stichproben davon werden hier neu gerechnet."""

import json
import math
from pathlib import Path

import numpy as np
import pytest

import kmm_algorithm as A
import kmm_evaluation as E
from kmm_scenario import Lager, ecken, werte, zeiten
from tools import zahlen

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
M = json.loads((ROOT / "daten" / "messung.json").read_text(encoding="utf-8"))


def pct(x):
    return E.zahl(100 * x)


def auf(x):
    return E.zahl(math.ceil(round(1000 * x, 6)) / 10)          # ein „höchstens“ wird aufgerundet


def zeile(anfang):
    treffer = [z for z in README.splitlines() if z.startswith("| " + anfang)]
    assert len(treffer) == 1, anfang
    return treffer[0]


def test_gefundene_stationen():
    z = zeile("Wie viele Stationen finden die Gewichte?")
    g = {f: M["gefunden"][f"{f}-10"] for f in ("steil", "zufall", "sanft")}
    assert f"steil **{E.zahl(g['steil']['gewichte']['30000'])}** von 10" in z
    assert f"**{E.zahl(g['zufall']['gewichte']['30000'])}**" in z and f"sanft **{E.zahl(g['sanft']['gewichte']['30000'])}**" in z
    assert all(x["mengen"]["30000"] == 10 for x in g.values()) and "**10** von 10" in zeile("Und die Mengen?")
    assert g["sanft"]["ecken"] == 10 and g["steil"]["ecken"] == 2 and g["zufall"]["ecken"] == g["zufall"]["gewichte"]["30000"]
    z = zeile("Sind die Gewichte dort")
    a, b = g["sanft"]["gewichte"]["10000"], g["sanft"]["mengen"]["10000"]
    assert a > b and f"{E.zahl(a)} (Gewichte) gegen {E.zahl(b)} (Mengen)" in z


def test_schritte_bis_voll():
    for k, anfang in ((8, "Schritte bis zu allen"), (10, "Dasselbe bei 10")):
        z, b = zeile(anfang), M["bis_voll"][f"steil-{k}"]
        assert f"**{E.zahl(b['mengen_alle'][0])}** / {E.zahl(b['mengen_alle'][1])}" in z
        assert f"{E.zahl(b['gewichte_ecken'][0])} / {E.zahl(b['gewichte_ecken'][1])}" in z
        assert b == M["bis_voll"][f"zufall-{k}"] == M["bis_voll"][f"sanft-{k}"]
        assert b["mengen_alle"][0] >= b["gewichte_ecken"][0]                              # die Mengen sind nicht schneller


def test_tschebyscheff():
    z = zeile("Gibt es eine Gewichtung")
    t, g = M["tschebyscheff"], M["gefunden"]
    assert f"2.000 Schritte: {E.zahl(t['steil-10']['2000'])} gegen {E.zahl(g['steil-10']['mengen']['2000'])} Stationen" in z
    for form in ("steil", "zufall", "sanft"):
        for marke, wert in t[f"{form}-10"].items():
            assert wert >= g[f"{form}-10"]["mengen"][marke], (form, marke)                 # „mindestens so schnell“
    assert t["steil-10"] == t["zufall-10"] == t["sanft-10"]                                # „dieselben Zahlen“
    assert g["steil-10"]["mengen"] == g["zufall-10"]["mengen"] == g["sanft-10"]["mengen"]


def test_preisbereich():
    p, z, v = M["preis"], zeile("Braucht man für neue Preise"), zeile("Wie viel geht dabei")
    for text in (f"**101** Preisen für {pct(p['sanft-101']['ohne_beste'])} % (sanft) bzw. {pct(p['zufall-101']['ohne_beste'])} %",
                 f"**5** Preisen für {pct(p['sanft-5']['ohne_beste'])} % bzw. {pct(p['zufall-5']['ohne_beste'])} %"):
        assert text in z, text
    assert f"101 Preise: {auf(p['sanft-101']['groesster_verlust'])} % bzw. {auf(p['zufall-101']['groesster_verlust'])} %" in v
    assert f"5 Preise: {auf(p['sanft-5']['groesster_verlust'])} % bzw. {auf(p['zufall-5']['groesster_verlust'])} %" in v


def test_ueber_dem_preisbereich_geht_nichts_verloren():
    """README „über alle Preise ab 0“: gerechnet ist bis `preis_oben`; darüber ist die nächste Station die beste, und jeder Lauf hat sie gelernt."""
    neu = zahlen.preis()
    for name, werte_je in neu.items():
        assert werte_je == pytest.approx(M["preis"][name]), name
        assert werte_je["nah_gelernt"] is True, name
    assert set(neu) == set(M["preis"]) and "jeder Lauf hat sie auf kürzestem Weg gelernt" in README


def test_stationen_mit_festem_preisbereich():
    assert f"im Mittel nur {E.zahl(M['preis']['sanft-101']['stationen'])} Stationen" in README
    assert M["gefunden"]["sanft-10"]["gewichte"]["30000"] == 10                      # mit geschenkten Preisen alle


def test_mehr_feste_preise_finden_alle_ecken():
    assert zahlen.preis(("sanft",), (501,))["sanft-501"]["stationen"] == 10           # „erst deutlich mehr Preise finden alle“


def test_bei_steil_kommen_die_uebrigen_stationen_mit_den_ecken():
    for k in (8, 10):
        b = M["bis_voll"][f"steil-{k}"]
        assert b["mengen_ecken"] == b["mengen_alle"]


def test_anteil_ohne_ecke():
    z = zeile("Wie oft ist bei zufälligen")
    assert f"4 Stationen {E.zahl(100 * M['ecken']['4'])}" in z or f"4 Stationen {100 * M['ecken']['4']:.1f}".replace(".", ",") in z
    for k in ("6", "8", "10"):
        assert f"{k}: {pct(M['ecken'][k])} %" in z


def test_neu_gerechnet_ecken_und_preis():
    assert zahlen.ecken_zufall() == pytest.approx(M["ecken"])
    assert zahlen.preis(("sanft",), (5,))["sanft-5"] == pytest.approx(M["preis"]["sanft-5"])


@pytest.mark.parametrize("form", ["steil", "zufall", "sanft"])
def test_neu_gerechnet_gefundene_stationen(form):
    marken = (2000, 10000)
    stand = []
    for seed in range(zahlen.LAEUFE):
        v = werte(form, 10, seed)
        stand.append((len(ecken(v, zeiten(10))), A.lerne(v, seed, max(marken), marken)))
    g = M["gefunden"][f"{form}-10"]
    assert np.mean([s[0] for s in stand]) == pytest.approx(g["ecken"])
    for m in marken:
        assert np.mean([len(s[1][m][0]) for s in stand]) == pytest.approx(g["mengen"][str(m)])
        assert np.mean([len(s[1][m][1]) for s in stand]) == pytest.approx(g["gewichte"][str(m)])


def test_neu_gerechnet_schritte_bis_voll_acht_stationen():
    bis = []
    for seed in range(zahlen.LAEUFE):
        env = Lager(werte("steil", 8, seed))
        mengen, strom, fertig = A.Mengen(env), A.Erkunden(env, seed), None
        for i in range(1, 20001):
            mengen.lerne(*strom.schritt())
            if i % zahlen.TAKT_BIS == 0 and len(mengen.gefunden()) == 8:
                fertig = i
                break
        bis.append(fertig)
    assert [int(np.median(bis)), max(bis)] == M["bis_voll"]["steil-8"]["mengen_alle"]


def test_neu_gerechnet_tschebyscheff_zwei_laeufe():
    je_lauf = M["tschebyscheff"]["je_lauf_erste_marke"]["steil"]
    assert len(je_lauf) == zahlen.LAEUFE and np.mean(je_lauf) == pytest.approx(M["tschebyscheff"]["steil-10"]["2000"])
    for seed in (0, 1):
        env = Lager(werte("steil", 10, seed))
        lerner, strom = zahlen.Tschebyscheff(env), A.Erkunden(env, seed)
        for _ in range(2000):
            lerner.lerne(*strom.schritt())
        assert len(lerner.gefunden()) == je_lauf[seed], seed

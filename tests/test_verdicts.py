"""Verdikte an von Hand gesetzten Werten: jeder Zweig, jede genannte Zahl."""

import kmm_evaluation as E


def test_mengen_noch_nicht_fertig():
    art, text = E.verdict_gefunden(3, 2, 2, 8, 500)
    assert art == "warning" and "Nach 500 Schritten" in text and "erst 3 von 8" in text


def test_alle_sind_ecken_und_beide_haben_alle():
    art, text = E.verdict_gefunden(8, 8, 8, 8, 20000)
    assert art == "info" and "Hier reichen sie" in text


def test_alle_sind_ecken_gewichte_noch_nicht_fertig():
    art, text = E.verdict_gefunden(8, 6, 8, 8, 10000)
    assert art == "info" and "fehlen noch 2" in text


def test_mengen_alle_gewichte_nur_ecken():
    art, text = E.verdict_gefunden(8, 2, 2, 8, 20000)
    assert art == "success" and "alle **8**" in text and "die Gewichte **2**" in text and "Nur 2 Stationen" in text
    assert "noch nicht fertig" not in text


def test_gewichte_ueber_der_eckenzahl_werden_erklaert():
    assert "noch nicht fertig gelernt" in E.verdict_gefunden(8, 3, 2, 8, 2000)[1]
    assert "noch nicht fertig gelernt" in E.verdict_gefunden(5, 3, 2, 8, 1000)[1]


def test_preis():
    erg = {"station": 2, "dauer": 5, "nutzen": 50.0, "beste": 2, "bester_nutzen": 50.0, "verlust": 0.0}
    art, text = E.verdict_preis(10.0, erg)
    assert art == "success" and "Station 3" in text and "Nutzen 50" in text and "**10**" in text
    erg = {"station": 0, "dauer": 1, "nutzen": 1.0, "beste": 2, "bester_nutzen": 50.0, "verlust": 49.0}
    art, text = E.verdict_preis(10.0, erg)
    assert art == "warning" and "Station 1" in text and "Station 3" in text and "Verlust 49" in text


def test_mischung():
    v, t = [11, 44, 100], [1, 3, 5]
    a, b, q, wert = E.mischung(v, t, [0, 2], 1)
    assert (a, b, q, wert) == (0, 2, 0.5, 55.5)
    art, text = E.verdict_mischung(v, t, 1, a, b, q, wert)
    assert art == "info" and "50 % Station 1" in text and "3 Schritte" in text and "**55,5** statt 44" in text
    art, text = E.verdict_mischung([10, 20, 30], t, 1, 0, 2, 0.5, 20.0)
    assert "genau auf der Strecke" in text


def test_zahl_deutsch():
    assert E.zahl(20000) == "20.000" and E.zahl(16.5) == "16,5" and E.zahl(2.0) == "2" and E.zahl(-9) == "−9"
    assert E.zahl(0.004, 2) == "0,00" and E.zahl(10.447761) == "10,4"

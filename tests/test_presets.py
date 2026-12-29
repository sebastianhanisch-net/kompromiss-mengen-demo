"""Presets: vollständig, Werte gültig, das erste entspricht den Voreinstellungen."""

import kmm_constants as C
import kmm_evaluation as E
import kmm_presets as P


def test_jedes_preset_hat_hilfe_und_alle_schluessel():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_werte_sind_gueltig():
    for preset in C.PRESETS.values():
        assert preset["form"] in C.FORMEN and C.K_MIN <= preset["k"] <= C.K_MAX
        assert preset["schritte"] in C.SCHRITT_STUFEN and 0 <= preset["seed"] <= C.SEED_MAX


def test_erstes_preset_ist_die_voreinstellung():
    assert E.Settings(**next(iter(C.PRESETS.values()))) == E.Settings()


def test_setting_specs_decken_jeden_schluessel():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_jede_stufe_ist_eine_marke_der_kurve():
    assert set(C.SCHRITT_STUFEN) <= set(E.MARKEN)


def test_jedes_preset_zeigt_was_sein_name_sagt():
    for name, preset in C.PRESETS.items():
        lauf = E.rechne(preset["form"], preset["k"], preset["seed"])
        mengen, gewichte, _ = lauf.stand[preset["schritte"]]
        assert len(mengen) == preset["k"], name
        if preset["form"] == "sanft":
            assert len(lauf.ecken) == preset["k"] == len(gewichte), name
        else:
            assert len(gewichte) <= len(lauf.ecken) < preset["k"], name

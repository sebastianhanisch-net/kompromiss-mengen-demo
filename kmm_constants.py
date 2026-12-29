"""Konstanten: Regler-Grenzen, feste Annahmen, Farben und Presets.

Stationswerte und Preise werden in Zehnteln als ganze Zahlen gerechnet, damit alle Vergleiche exakt bleiben; angezeigt werden ganze Einheiten."""

FORMEN = ("steil", "zufall", "sanft")
FORM_NAME = {"steil": "steil am Ende", "zufall": "zufällig", "sanft": "sanft steigend"}
DEFAULT_FORM = "steil"

K_MIN, K_MAX, DEFAULT_K = 4, 10, 8
SCHRITT_STUFEN = (500, 1000, 2000, 5000, 10000, 20000, 30000)
DEFAULT_SCHRITTE = 20000
TAKT = 500                      # so oft wird für die Kurve nachgesehen, was schon gefunden ist
SEED_MAX, DEFAULT_SEED = 999999, 1

T_MAX = 100                     # längste Fahrt
N_PREISE = 101                  # Zeitpreise der Gewichtstabellen
PREIS_MAX, PREIS_SCHRITT, DEFAULT_PREIS = 50.0, 0.5, 4.0

COLOR_GEWICHT = "#d9822b"
COLOR_MENGE = "#2F6B65"
COLOR_ECKE = "rgba(120,120,120,0.8)"
COLOR_FEHLT = "rgba(150,150,150,0.55)"
COLOR_PREIS = "#4c78a8"

PRESETS = {
    "Steil am Ende": {"form": "steil", "k": DEFAULT_K, "schritte": DEFAULT_SCHRITTE, "seed": DEFAULT_SEED},
    "Zufällige Werte": {"form": "zufall", "k": DEFAULT_K, "schritte": DEFAULT_SCHRITTE, "seed": DEFAULT_SEED},
    "Sanft: Gewichte reichen": {"form": "sanft", "k": DEFAULT_K, "schritte": DEFAULT_SCHRITTE, "seed": DEFAULT_SEED},
}
PRESET_HELP = {
    "Steil am Ende": "Die fernen Stationen sind viel mehr wert. Nur die nächste und die fernste sind Ecken.",
    "Zufällige Werte": "Stationswerte aus dem Zufalls-Seed, nach Entfernung sortiert.",
    "Sanft: Gewichte reichen": "Der Gegenfall: jede Station ist eine Ecke, die Gewichte können alle finden.",
}
